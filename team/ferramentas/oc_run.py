#!/usr/bin/env python3
"""Envelope for a headless `opencode run`: hard timeout, loop guard, per-run receipt.

Why: a bare `opencode run` gives only an exit code, which is not proof (it can be 1 on
success, and a repeated tool error can burn dozens of turns). This wrapper
  * runs `opencode run -m claude-agent/<alias>#<effort> --format json` with the lab env,
  * streams the JSONL to events.jsonl and watches it,
  * kills the whole process tree on timeout or on N identical tool errors in a row,
  * FAILS CLOSED (exit 4) unless the target is a linked git worktree under a `.worktrees/` folder, `preparar_oc.py` is
    importable, and the worktree root has an `opencode.json` with an explicit `permission` block that restricts `edit` and
    `bash` (see `validar_permissoes`); it then copies that file to the out-dir,
  * writes started.json right after launch, so an interrupted run can be found and resumed,
  * writes receipt.json: timing, exit code, end reason, model/effort observed (Claude Code
    transcript) and checked against the request, tools called/denied, final text, git status/HEAD
    before and after,
  * writes the reviewer's receipt next to events.jsonl: RECEIPT.md + review_receipt.json (files
    changed with the full `git diff --stat`, commands with exit and pass/fail counts, errors, each with its
    events.jsonl line) and run.diff (the whole diff). Nothing is cut; the receipt only points. Rebuild for an
    existing run with --receipt-from <.oc/<n>>.

RAW OUTPUTS ARE NOT PUBLISH-SAFE: events.jsonl, stderr.txt, run.diff and --evidencia-sha bundles are unredacted; never publish them.

NOT A SANDBOX: this wrapper checks the permission file and watches the run; it does not isolate the process. The checks stop an
unconfigured launch, not a hostile agent. Run it as a user or in a container that cannot reach what matters (docs/seguranca.md).

Stdlib only. Run with: py -3.12 -I <TEAM_REPO>/ferramentas/oc_run.py --help
Exit code: 0 ok, 1 erro, 2 timeout, 3 loop, 4 bad usage/setup (no opencode.json, no restrictive permission block, not a
`.worktrees/` git worktree, or `preparar_oc.py` missing).
"""
from __future__ import annotations

import argparse
import ctypes
import glob
import hashlib
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I removes the script dir from sys.path
import caminhos  # noqa: E402

LAB = caminhos.lab_root() + "/lab/opencode-claude"
DEFAULT_BIN = LAB + "/bin/" + caminhos.exe("opencode")
SCHEMA = "oc_run/receipt/v1"
STARTED_SCHEMA = "oc_run/started/v1"
EXIT_CODES = {"ok": 0, "erro": 1, "timeout": 2, "loop": 3}
MAX_TEXT = 4000
# Cartao de tela (--screen): o OpenCode tem de carregar a skill de polimento E uma skill de UI da stack
# (opencode-executor/references/instrucoes-executor.md: no maximo 2); a falta vira "reject this run".
SCREEN_SKILLS = ("make-interfaces-feel-better",)
SCREEN_STACK_SKILLS = ("ui-ux-pro-max-local-web", "ui-ux-pro-max-local-javafx", "frontend-design")
# (S1 Project C, rounds 1 and 3 rejected with 0 PNGs): a resumed screen round (-s) gets a prompt with
# only the finding, so OpenCode trusted the captures of an earlier round and read no image in this one. oc_run adds
# the same look step the 1st round's prompt carries (contrato_cartao.md step 2), so the round looks at its own screen.
SCREEN_RESUME_LINE = ("Screen card, resumed session: images read in an earlier round do not count for this one. "
                      "Before the CONVENTIONS_ACK and OC_HANDOFF lines, on the current code: capture "
                      "the project's screen sizes (AGENTS.md or the card; a website that names none: 390 and 1440) "
                      "in each theme, read the PNGs, compare with the reference, fix; list the images you read in this round.")


def round_prompt(prompt: str, screen: bool, session) -> tuple:
    """(prompt to send, whether the screen look step was added): a resumed screen round gets SCREEN_RESUME_LINE."""
    if screen and session:
        return prompt.rstrip("\n") + "\n\n" + SCREEN_RESUME_LINE + "\n", True
    return prompt, False


def skills_from_instructions(worktree):
    """Skills postas como `instructions` nativas no opencode.json do cartao (preparar_oc --tela): sempre no contexto."""
    try:
        with open(os.path.join(worktree, "opencode.json"), encoding="utf-8") as fh:
            ins = json.load(fh).get("instructions") or []
    except (OSError, ValueError):
        return []
    return skills_from_instructions_list(ins)


def skills_from_instructions_list(ins):
    nomes = set()
    for p in ins:
        p = p.replace("\\", "/")
        if p.endswith("/SKILL.md"):
            nomes.add(os.path.basename(os.path.dirname(p)))
            continue
        #: extrato compacto (nucleo/extratos/*.md) declara as skills na 1a linha: <!-- skills: a, b -->
        try:
            with open(p, encoding="utf-8") as fh:
                m = re.match(r"\s*<!--\s*skills:\s*(.+?)\s*-->", fh.readline())
        except OSError:
            continue
        if m:
            nomes.update(s.strip() for s in m.group(1).split(",") if s.strip())
    return sorted(nomes)


def _skill_name(s):
    return str(s).replace("\\", "/").rstrip("/").split("/")[-1]


def skills_proof(rel, in_instructions, loaded):
    """C3 (F spec 2.4): what reached the harness vs. what the card pinned. `rel` is preparar_oc.reinstruir()'s report.
    missing = pins - conductor-only - (delivered as instructions | loaded by the skill tool). None when the pins are
    unknown (reinstruir failed). Pins that are deliberately conductor-only are listed, never counted as missing."""
    if not isinstance(rel, dict) or not isinstance(rel.get("pins"), list):
        return {"pins": None, "conductor_only": None, "in_instructions": sorted(in_instructions or []),
                "loaded": sorted(loaded or []), "missing": None, "ok": None}
    pins = list(rel["pins"])
    only = set(rel.get("so_condutor") or [])
    got = {_skill_name(s) for s in (in_instructions or [])} | {_skill_name(s) for s in (loaded or [])}
    got |= {_skill_name(s) for s in (rel.get("entregue") or {})}
    missing = [p for p in pins if p not in only and _skill_name(p) not in got]
    return {"pins": pins, "conductor_only": sorted(only & set(pins)), "in_instructions": sorted(in_instructions or []),
            "loaded": sorted(loaded or []), "missing": missing, "ok": not missing}


# C2 (spec 2.2/2.4): a product checkout's AGENTS.md carries `## Conventions (conv-id: <id>)`; the harness must end
# with `CONVENTIONS_ACK <id>`. The nonce exists only in that file, so echoing it proves the file was in its context.
CONV_HEAD_RE = re.compile(r"^#{1,6}[ \t]*Conventions[ \t]*\(conv-id:[ \t]*([A-Za-z0-9][A-Za-z0-9_-]*)[ \t]*\)", re.M)
CONV_ACK_RE = re.compile(r"CONVENTIONS_ACK[ \t]+([A-Za-z0-9][A-Za-z0-9_-]*)")


def conventions_expected(worktree, head=None):
    """(conv-id, source) from AGENTS.md at the run's base commit (`git show <head>:AGENTS.md`), else the file in the
    worktree; (None, None) when there is no Conventions block (nothing to prove yet)."""
    texts = []
    if head:
        rc, out = git(worktree, "show", "%s:AGENTS.md" % head)
        if rc == 0:
            texts.append((out, "git:%s:AGENTS.md" % head[:7]))
    try:
        with open(os.path.join(worktree, "AGENTS.md"), encoding="utf-8", errors="replace") as fh:
            texts.append((fh.read(), "file:AGENTS.md"))
    except OSError:
        pass
    for text, source in texts:
        m = CONV_HEAD_RE.search(text)
        if m:
            return m.group(1), source
    return None, None


def conventions_proof(expected, source, final_text, handoff):
    """receipt.conventions = {expected, acked, ok, source}: ok is None when the checkout has no block."""
    acked = None
    found = CONV_ACK_RE.findall((final_text or "").replace("`", " "))
    if found:
        acked = found[-1]
    elif isinstance(handoff, dict) and isinstance(handoff.get("conventions_ack"), str):
        acked = handoff["conventions_ack"].strip() or None
    ok = None if expected is None else (acked == expected)
    return {"expected": expected, "acked": acked, "ok": ok, "source": source}


def info_ready(rc, out):
    """`opencode api GET /api/info` answers 200 with {"version": ...}; a booting service answers 503 (no such body)."""
    if rc != 0:
        return False
    try:
        data = json.loads(out)
    except ValueError:
        return False
    return isinstance(data, dict) and bool(data.get("version"))


SERVICE_POLL_S = 2.0


def wait_service_ready(api, wait_s, poll_s=None, sleep=time.sleep, clock=time.monotonic):
    """Poll /api/info until it answers 200 (F spec 2.3 gap 3: a request sent while the shared service boots can miss
    its skill registry). Never restarts anything. Returns {ready, attempts, waited_s}; a service that never answers
    in `wait_s` is reported, and the run goes on as before (the receipt carries the warning)."""
    poll_s = SERVICE_POLL_S if poll_s is None else poll_s
    t0, attempts = clock(), 0
    while True:
        attempts += 1
        rc, out = api()
        if info_ready(rc, out):
            return {"ready": True, "attempts": attempts, "waited_s": round(clock() - t0, 1)}
        if clock() - t0 >= wait_s:
            return {"ready": False, "attempts": attempts, "waited_s": round(clock() - t0, 1)}
        sleep(poll_s)


def screen_skills_missing(loaded):
    falta = [s for s in SCREEN_SKILLS if s not in loaded]
    if not any(s in loaded for s in SCREEN_STACK_SKILLS):
        falta.append(" or ".join(SCREEN_STACK_SKILLS))
    return falta
MAX_ERR = 300

_SECRET_RES = [
    re.compile(r"s[k]-[A-Za-z0-9_\-]{16,}"),  # API-key shaped token
    re.compile(r"(?i)bearer\s+[A-Za-z0-9._\-]{16,}"),
    re.compile(r"(?i)\b(password|passwd|token|secret|api[_-]?key)\b\s*[=:]\s*\S+"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
]



def parse_handoff(text: str):
    """Last line `OC_HANDOFF {json}` of OpenCode's final text: structured handoff to the
    conductor (changed, deleted, tests with result, out_of_scope, open). None when missing or invalid."""
    for line in reversed((text or "").splitlines()):
        line = line.strip().strip("`")
        if line.startswith("OC_HANDOFF"):
            try:
                data = json.loads(line[len("OC_HANDOFF"):].strip())
            except ValueError:
                return None
            return data if isinstance(data, dict) else None
    return None

def redact(text: str) -> str:
    """Mask obvious secret shapes before anything is written to the receipt."""
    for rx in _SECRET_RES:
        text = rx.sub("[REDACTED]", text)
    return text


def clip(text, limit: int) -> str:
    text = redact(str(text))
    return text if len(text) <= limit else text[:limit] + "...[+%d chars]" % (len(text) - limit)


# --------------------------------------------------------------------------- parser

def parse_line(line: str):
    """Return the event dict for one JSONL line, or None if it is not a JSON object."""
    line = line.strip()
    if not line:
        return None
    try:
        obj = json.loads(line)
    except ValueError:
        return None
    return obj if isinstance(obj, dict) else None


def as_dict(value) -> dict:
    return value if isinstance(value, dict) else {}


def error_text(err) -> str:
    """Flatten the payload of an `error` event (string or nested dict) to one line."""
    if err is None:
        return ""
    if isinstance(err, str):
        return err
    if isinstance(err, dict):
        parts = []
        for key in ("name", "type", "code"):
            if isinstance(err.get(key), str):
                parts.append(err[key])
        data = as_dict(err.get("data"))
        for src in (err, data):
            msg = src.get("message")
            if isinstance(msg, str):
                parts.append(msg)
                break
        return ": ".join(parts) if parts else json.dumps(err, sort_keys=True)[:MAX_ERR]
    return str(err)


def error_signature(text: str) -> str:
    """Normalise an error so 'the same error' compares equal across retries."""
    text = re.sub(r"(ses|msg|prt|toolu)_[A-Za-z0-9]+", r"\1_*", text)
    text = re.sub(r"\b[0-9a-f]{8}-[0-9a-f-]{27}\b", "<uuid>", text)
    text = re.sub(r"\d+", "N", text)
    return re.sub(r"\s+", " ", text).strip()[:MAX_ERR]


def is_denied(err_text: str) -> bool:
    low = err_text.lower()
    return "permission denied" in low or "denied" in low or "rejected" in low


IMAGE_RE = re.compile(r"\.(png|jpe?g|webp|gif)$", re.I)


def tool_input_summary(tool: str, inp) -> str:
    if not isinstance(inp, dict):
        return ""
    for key in ("command", "filePath", "file_path", "path", "pattern", "url", "id", "name"):
        if isinstance(inp.get(key), str):
            return clip(inp[key], 200)
    return clip(",".join(sorted(inp.keys())), 100)


class RunState:
    """Accumulates the facts of one run from its JSONL events."""

    def __init__(self, max_repeat_errors: int = 3):
        self.max_repeat = max_repeat_errors
        self.session_id = None
        self.events = 0
        self.non_json_lines = 0
        self.by_type = {}
        self.tools = []            # {tool, status, input, error?}
        self.errors = []           # error events: {text}
        self.tokens = {"input": 0, "output": 0, "reasoning": 0, "cache_read": 0, "cache_write": 0}
        self.cost = 0.0
        self.steps_finished = 0
        self.last_finish_reason = None
        self.step_texts = []       # text parts of the current step
        self.final_text = ""       # text of the last step that produced any
        self.first_ts = None
        self.last_ts = None
        self._streak_sig = None
        self._streak = 0
        self.loop = None           # {signature, count} once the guard fires

    # -- feeding
    def feed_line(self, line: str):
        ev = parse_line(line)
        if ev is None:
            if line.strip():
                self.non_json_lines += 1
            return None
        self.feed(ev)
        return ev

    def feed(self, ev: dict):
        self.events += 1
        etype = ev.get("type")
        self.by_type[etype] = self.by_type.get(etype, 0) + 1
        if self.session_id is None and isinstance(ev.get("sessionID"), str):
            self.session_id = ev["sessionID"]
        ts = ev.get("timestamp")
        if isinstance(ts, (int, float)):
            self.first_ts = ts if self.first_ts is None else self.first_ts
            self.last_ts = ts
        part = as_dict(ev.get("part"))

        if etype == "step_start":
            self.step_texts = []
        elif etype == "text":
            if isinstance(part.get("text"), str):
                self.step_texts.append(part["text"])
                self.final_text = "".join(self.step_texts)
        elif etype == "step_finish":
            self.steps_finished += 1
            self.last_finish_reason = part.get("reason")
            tok = as_dict(part.get("tokens"))
            cache = as_dict(tok.get("cache"))
            self.tokens["input"] += int(tok.get("input") or 0)
            self.tokens["output"] += int(tok.get("output") or 0)
            self.tokens["reasoning"] += int(tok.get("reasoning") or 0)
            self.tokens["cache_read"] += int(cache.get("read") or 0)
            self.tokens["cache_write"] += int(cache.get("write") or 0)
            self.cost += float(part.get("cost") or 0)
        elif etype == "tool_use":
            self._feed_tool(part)
        elif etype == "error":
            text = error_text(ev.get("error", ev.get("part")))
            self.errors.append({"text": clip(text, MAX_ERR)})
            self._streak_step(("error-event", error_signature(text)))

    def _feed_tool(self, part: dict):
        state = as_dict(part.get("state"))
        tool = part.get("tool") or "?"
        status = state.get("status") or "?"
        rec = {"tool": tool, "status": status, "input": tool_input_summary(tool, state.get("input"))}
        if status == "error":
            etext = error_text(state.get("error"))
            rec["error"] = clip(etext, MAX_ERR)
            rec["denied"] = is_denied(etext)
            self._streak_step((tool, error_signature(etext)))
        elif status == "completed":
            self._streak_sig, self._streak = None, 0
        self.tools.append(rec)

    def _streak_step(self, sig):
        if sig == self._streak_sig:
            self._streak += 1
        else:
            self._streak_sig, self._streak = sig, 1
        if self.loop is None and self.max_repeat > 0 and self._streak >= self.max_repeat:
            self.loop = {"signature": "%s | %s" % sig, "count": self._streak}

    # -- derived
    @property
    def clean_stop(self) -> bool:
        """The run ended by its own decision: last step finished with reason 'stop', no error event."""
        return self.last_finish_reason == "stop" and not self.errors

    def tools_summary(self) -> dict:
        called = {}
        for t in self.tools:
            called[t["tool"]] = called.get(t["tool"], 0) + 1
        denied = [t for t in self.tools if t.get("denied")]
        failed = [t for t in self.tools if t["status"] == "error" and not t.get("denied")]
        ok = [t for t in self.tools if t["status"] == "completed"]
        #: screen cards are accepted only if the writer looked at its own screen
        # (DIAG_UI_PROJECT-C: 3 PNG in 17 runs, 0 in 10). Exposed so the worker can reject.
        images = sorted({t["input"] for t in ok if t["tool"] == "read"
                         and IMAGE_RE.search(t["input"] or "")})
        skills = sorted({t["input"] for t in ok if t["tool"] == "skill" and t["input"]})
        return {
            "called": called,
            "images_read": images,
            "skills_loaded": skills,
            "total": len(self.tools),
            "denied": [{"tool": t["tool"], "input": t["input"], "error": t["error"]} for t in denied],
            "failed": [{"tool": t["tool"], "input": t["input"], "error": t["error"]} for t in failed],
        }


# ----------------------------------------------------------------- Claude transcript

def claude_slug(path: str) -> str:
    """Claude Code names its per-cwd transcript folder by replacing non-alphanumerics with '-'."""
    return re.sub(r"[^A-Za-z0-9]", "-", os.path.normpath(os.path.abspath(path)))


def read_transcript_records(paths):
    """Yield (name, record) for every JSONL record in the transcript files."""
    for p in paths:
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                for raw in fh:
                    rec = parse_line(raw)
                    if rec is not None:
                        yield os.path.basename(p), rec
        except OSError:
            continue


def summarize_transcripts(records) -> dict:
    """Model/effort actually used by Claude Code (fields only; no message content)."""
    models, requested, efforts, per_turn, versions, files = set(), set(), set(), set(), set(), set()
    for name, rec in records:
        msg = as_dict(rec.get("message"))
        model = msg.get("model")
        if not model or str(model).startswith("<"):   # '<synthetic>' placeholders
            continue
        files.add(name)
        models.add(model)
        for target, key in ((requested, "requestedModel"), (efforts, "effort"),
                            (per_turn, "perTurnEffort"), (versions, "version")):
            if isinstance(rec.get(key), str):
                target.add(rec[key])
    return {
        "found": bool(models),
        "models": sorted(models),
        "requested_models": sorted(requested),
        "effort": sorted(efforts),
        "per_turn_effort": sorted(per_turn),
        "claude_code_versions": sorted(versions),
        "transcript_files": sorted(files),
    }


def find_transcripts(cwd: str, since_epoch: float, home: str | None = None):
    base = os.path.join(home or os.path.expanduser("~"), ".claude", "projects", claude_slug(cwd))
    out = []
    for p in glob.glob(os.path.join(base, "*.jsonl")):
        try:
            if os.path.getmtime(p) >= since_epoch:
                out.append(p)
        except OSError:
            pass
    return sorted(out, key=os.path.getmtime)


def parse_model_arg(model: str) -> dict:
    """'claude-agent/sonnet#low' -> provider, alias, effort (None when '#' is missing)."""
    base, _, effort = model.partition("#")
    provider, _, alias = base.partition("/")
    return {"arg": model, "provider": provider, "alias": alias, "effort": effort or None}


def model_is_alias(model: str, alias: str) -> bool:
    """Claude Code resolves the alias 'sonnet' to 'claude-sonnet-<version>'; a full id must match exactly."""
    return bool(alias) and (model == alias or model.startswith("claude-%s-" % alias))


def model_check(mdl: dict, observed: dict) -> dict:
    found = observed["found"]
    effort = (observed["effort"] == [mdl["effort"]]) if (found and mdl["effort"]) else None
    single = (len(observed["models"]) == 1) if found else None
    model = (single and model_is_alias(observed["models"][0], mdl["alias"])) if found else None
    return {"effort_requested": mdl["effort"], "effort_matches": effort, "single_model": single,
            "alias_requested": mdl["alias"], "model_matches": model,
            "ok": effort is True and single is True and model is True}


# --------------------------------------------------------------------------- helpers

def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha256_file(path: str) -> str | None:
    try:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def git(worktree: str, *args, timeout=60):
    try:
        r = subprocess.run(["git", "-C", worktree, *args], capture_output=True, timeout=timeout)
        return r.returncode, r.stdout.decode("utf-8", "replace").strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 255, "git failed: %s" % exc


def git_snapshot(worktree: str) -> dict:
    _, head = git(worktree, "rev-parse", "HEAD")
    _, branch = git(worktree, "rev-parse", "--abbrev-ref", "HEAD")
    _, status = git(worktree, "status", "--porcelain=v1", "-uall")
    return {"head": head, "branch": branch, "status": [l for l in status.splitlines() if l]}


def kill_tree(pid: int):
    """Kill pid and its children. Windows: taskkill /T /F."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    else:
        try:
            os.killpg(pid, 9)
        except OSError:
            os.kill(pid, 9)


def _procs_posix(start_epoch: float) -> list:
    """/proc rows (encerrar_processos schema) of the processes created since start_epoch."""
    import encerrar_processos  # noqa: PLC0415  (same folder)
    return [p for p in encerrar_processos.processos() if p.get("CreationEpoch", 0) >= int(start_epoch) - 2]


def _proc_dict(p: dict, with_args: bool = False) -> dict:
    d = {"pid": p["ProcessId"], "ppid": p["ParentProcessId"], "created": int(p["CreationEpoch"])}
    if with_args:   # same fields the PowerShell query reads from the command line
        d["effort"] = (re.search(r"--effort=(\S+)", p["CommandLine"]) or [None, ""])[1]
        d["model"] = (re.search(r"--model=(\S+)", p["CommandLine"]) or [None, ""])[1]
    else:
        d["name"] = p["Name"]
    return d


def claude_procs_since(start_epoch: float) -> list:
    """claude.exe processes created since start_epoch (Windows). The shared OpenCode service keeps the
    session's `claude -p` alive after the run, and it holds the worktree as cwd, so `git worktree remove`
    fails with 'Permission denied'. Report only; a person kills the exact PID after checking it."""
    if os.name != "nt":
        return [_proc_dict(p, with_args=True) for p in _procs_posix(start_epoch) if p["Name"] == "claude.exe"]
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='claude.exe'\" | ForEach-Object { "
          "$m = [regex]::Match([string]$_.CommandLine, '--effort=(\\S+)'); "
          "$mm = [regex]::Match([string]$_.CommandLine, '--model=(\\S+)'); "
          "[pscustomobject]@{pid=$_.ProcessId; ppid=$_.ParentProcessId; "
          "created=[DateTimeOffset]::new($_.CreationDate).ToUnixTimeSeconds(); "
          "effort=$m.Groups[1].Value; model=$mm.Groups[1].Value} } | ConvertTo-Json -Compress")
    try:
        r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, timeout=30)
        data = json.loads(r.stdout.decode("utf-8", "replace") or "[]")
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return []
    if isinstance(data, dict):
        data = [data]
    return [d for d in data if isinstance(d, dict) and d.get("created", 0) >= int(start_epoch) - 2]


def proc_cwd(pid: int):
    """Current directory of a live process: Windows from its PEB (x64 offsets), Linux from /proc/<pid>/cwd; None if it
    cannot be read."""
    if os.name != "nt":
        try:
            return os.readlink(f"/proc/{int(pid)}/cwd")
        except (OSError, ValueError):
            return None
    if ctypes.sizeof(ctypes.c_void_p) != 8:
        return None
    from ctypes import wintypes  # noqa: PLC0415
    k32, ntdll = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("ntdll")
    k32.OpenProcess.restype = wintypes.HANDLE
    k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    k32.ReadProcessMemory.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t,
                                      ctypes.POINTER(ctypes.c_size_t)]
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    k32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    ntdll.NtQueryInformationProcess.argtypes = [wintypes.HANDLE, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong,
                                                ctypes.POINTER(ctypes.c_ulong)]
    h = k32.OpenProcess(0x0400 | 0x0010, False, int(pid))  # PROCESS_QUERY_INFORMATION | PROCESS_VM_READ
    if not h:
        return None
    try:
        code = wintypes.DWORD()
        if not k32.GetExitCodeProcess(h, ctypes.byref(code)) or code.value != 259:  # STILL_ACTIVE
            return None
        pbi = (ctypes.c_void_p * 6)()  # PROCESS_BASIC_INFORMATION; [1] = PebBaseAddress
        if ntdll.NtQueryInformationProcess(h, 0, pbi, ctypes.sizeof(pbi), ctypes.byref(ctypes.c_ulong())) != 0:
            return None

        def read(addr, n):
            buf, got = ctypes.create_string_buffer(n), ctypes.c_size_t()
            if not k32.ReadProcessMemory(h, ctypes.c_void_p(addr), buf, n, ctypes.byref(got)) or got.value != n:
                raise OSError("ReadProcessMemory")
            return buf.raw
        params = int.from_bytes(read(pbi[1] + 0x20, 8), "little")  # PEB.ProcessParameters
        cur = read(params + 0x38, 16)  # RTL_USER_PROCESS_PARAMETERS.CurrentDirectory.DosPath (UNICODE_STRING)
        return read(int.from_bytes(cur[8:16], "little"), int.from_bytes(cur[0:2], "little")).decode("utf-16-le")
    except (OSError, TypeError):
        return None
    finally:
        k32.CloseHandle(h)


def kill_own_lingering(procs: list, worktree: str) -> list:
    """Kill the OpenCode claude.exe left by THIS run (Gargalos s.5: 83 of 126 receipts; they hold the worktree
    and block its removal). `procs` comes from claude_procs_since and holds every claude.exe of the host started
    during the run, other cards' and Hermes' included. Only an entry with --model= (OpenCode's claude-agent sets it;
    Hermes' claude does not) whose current directory is this worktree or inside it is killed, tree included.
    Unreadable cwd = not ours. Returns the killed PIDs."""
    raiz = os.path.normcase(os.path.realpath(worktree)).rstrip("\\/")
    mortos = []
    for d in procs:
        if not d.get("model") or not d.get("pid"):
            continue
        cwd = proc_cwd(d["pid"])
        if not cwd:
            continue
        c = os.path.normcase(os.path.realpath(cwd)).rstrip("\\/")
        if c == raiz or c.startswith(raiz + os.sep):
            kill_tree(int(d["pid"]))
            mortos.append(d["pid"])
    return mortos


def procs_since(start_epoch: float) -> list:
    """Every process created since start_epoch: pid, ppid, name (Windows: one CIM query; Linux: /proc)."""
    if os.name != "nt":
        return [_proc_dict(p) for p in _procs_posix(start_epoch)]
    ps = ("Get-CimInstance Win32_Process | ForEach-Object { [pscustomobject]@{pid=$_.ProcessId; ppid=$_.ParentProcessId; "
          "name=[string]$_.Name; created=[DateTimeOffset]::new($_.CreationDate).ToUnixTimeSeconds()} } | ConvertTo-Json -Compress")
    try:
        r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, timeout=60)
        data = json.loads(r.stdout.decode("utf-8", "replace") or "[]")
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return []
    if isinstance(data, dict):
        data = [data]
    return [d for d in data if isinstance(d, dict)]


def own_service_shells(procs: list, start_epoch: float, worktree: str, cwd_of=None) -> list:
    """Roots of the shell trees the shared OpenCode service started for THIS run and left alive.
    Since OpenCode 2.3.1 a shell command past the 120 s tool timeout moves to the background inside the service;
    killing the client does not end it, and when it finishes the service wakes the session for one more model
    turn after the receipt. A process counts when it was created during the run, its cwd is this worktree (or
    inside it), its ancestor chain reaches an opencode.exe, and it is not opencode.exe or claude.exe itself
    (claude.exe goes through kill_own_lingering). Only the topmost matching process of each chain is returned."""
    cwd_of = cwd_of or proc_cwd
    raiz = os.path.normcase(os.path.realpath(worktree)).rstrip("\\/")
    by_pid = {d.get("pid"): d for d in procs if d.get("pid")}

    def under_opencode(d):
        seen, cur = set(), by_pid.get(d.get("ppid"))
        while cur and cur.get("pid") not in seen:
            if (cur.get("name") or "").lower() == "opencode.exe":
                return True
            seen.add(cur.get("pid"))
            cur = by_pid.get(cur.get("ppid"))
        return False

    def ours(d):
        if (d.get("name") or "").lower() in ("opencode.exe", "claude.exe") or d.get("created", 0) < int(start_epoch) - 2:
            return False
        if not under_opencode(d):
            return False
        cwd = cwd_of(d["pid"])
        if not cwd:
            return False
        c = os.path.normcase(os.path.realpath(cwd)).rstrip("\\/")
        return c == raiz or c.startswith(raiz + os.sep)

    match = {d["pid"] for d in by_pid.values() if ours(d)}
    return sorted(pid for pid in match if by_pid[pid].get("ppid") not in match)


def _api(binary: str, env: dict, worktree: str, *args, timeout=15):
    """One `opencode api` call to the shared service; (returncode, stdout) or (None, "") on failure."""
    try:
        proc = subprocess.Popen([binary, "api", *args], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                stdin=subprocess.DEVNULL, env=env, cwd=worktree)
    except OSError:
        return None, ""
    try:
        out, _ = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        kill_tree(proc.pid)
        return None, ""
    return proc.returncode, out.decode("utf-8", "replace")


def abort_session(binary: str, env: dict, worktree: str, session_id) -> dict:
    """End the run's session inside the shared service before the receipt (, OpenCode 2.3.1+): cancel
    its background jobs (a shell moved there at 120 s would otherwise wake the session for a late model turn when
    it finishes) and interrupt any active execution. Native service API; best effort, never raises."""
    done = {"jobs_cancelled": [], "interrupted": None}
    if not session_id:
        return done
    rc, out = _api(binary, env, worktree, "GET", "/api/experimental/job?sessionID=%s&descendants=true" % session_id)
    try:
        jobs = json.loads(out).get("data", []) if rc == 0 else []
    except (ValueError, AttributeError):
        jobs = []
    for job in jobs if isinstance(jobs, list) else []:
        jid = job.get("id") if isinstance(job, dict) else None
        if jid and _api(binary, env, worktree, "POST", "/api/experimental/job/%s/cancel" % jid)[0] == 0:
            done["jobs_cancelled"].append(jid)
    rc, out = _api(binary, env, worktree, "POST", "/api/session/%s/interrupt" % session_id)
    done["interrupted"] = (rc == 0) and ("true" in out)
    return done


def write_json(path: str, data: dict):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def build_env(worktree_win: str) -> dict:
    env = dict(os.environ)
    for key in [k for k in env if k.startswith("OPENCODE_")]:
        env.pop(key)
    env.update({
        "XDG_CONFIG_HOME": os.path.normpath(LAB + "/xdg/config"),
        "XDG_DATA_HOME": os.path.normpath(LAB + "/xdg/data"),
        "XDG_STATE_HOME": os.path.normpath(LAB + "/xdg/state"),
        "XDG_CACHE_HOME": os.path.normpath(LAB + "/xdg/cache"),
        "OPENCODE_DISABLE_AUTOUPDATE": "1",
        "OPENCODE_DISABLE_SHARE": "1",
        "OPENCODE_DISABLE_CLAUDE_CODE_PROMPT": "1",  # v2.3.1+ would inject ~/.claude/CLAUDE.md otherwise
        "PWD": worktree_win,   # must be a Windows path; an MSYS /c/... path fails "Failed to change directory"
    })
    claude = os.environ.get("OPENCODE_CLAUDE_PATH") or os.path.expanduser("~/.local/bin/" + caminhos.exe("claude"))
    if os.path.exists(claude):
        env["OPENCODE_CLAUDE_PATH"] = claude
    return env


# ------------------------------------------------------------------------------ run

def run(args) -> dict:
    worktree = os.path.normpath(os.path.abspath(args.worktree))
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    with open(args.prompt_file, "rb") as fh:
        prompt_bytes = fh.read()
    prompt, screen_resume = round_prompt(prompt_bytes.decode("utf-8"), args.screen, args.session)
    mdl = parse_model_arg(args.model)

    receipt = {
        "schema": SCHEMA,
        "worktree": worktree,
        "out_dir": out_dir,
        "model_requested": mdl,
        "prompt": {"file": os.path.abspath(args.prompt_file), "bytes": len(prompt_bytes),
                   "sha256": hashlib.sha256(prompt_bytes).hexdigest(), "screen_resume_line": screen_resume},
        "limits": {"timeout_s": args.timeout_s, "max_repeat_errors": args.max_repeat_errors},
        "warnings": [],
    }
    if mdl["effort"] is None:
        receipt["warnings"].append("model has no '#<effort>': the run falls back to Claude Code's default (medium)")
    if len(prompt.encode("utf-8")) > 8000:
        receipt["warnings"].append("prompt > 8000 bytes passed as argv: not proven by the contract")
    oc_json = os.path.join(worktree, "opencode.json")
    oc_copy = os.path.join(out_dir, "opencode.json")
    # (ajuste 4b itens 1 e 2): toda rodada refaz as instructions pelas regras atuais (extrato do tipo +
    # skills do cartao), mesmo com opencode.json antigo ou feito a mao. Falha aqui nunca impede a rodada.
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import preparar_oc  # noqa: PLC0415
        receipt["skills_instructions"] = preparar_oc.reinstruir(worktree)
    except ImportError as exc:
        raise SystemExit("oc_run: refusing to run: preparar_oc is not importable (%s)" % exc)
    except Exception as exc:  # noqa: BLE001
        receipt["warnings"].append("reinstruir falhou: %s" % clip(repr(exc), 200))
    erro = validar_permissoes(worktree)       # the preparer may have rewritten opencode.json: check what will really run
    if erro:
        raise SystemExit("oc_run: refusing to run: %s" % erro)
    shutil.copyfile(oc_json, oc_copy)       # main() refused the run without it (exit 4)
    receipt["task_opencode_json"] = {"present": True, "sha256": sha256_file(oc_json), "copy": oc_copy}

    binary = os.path.normpath(args.opencode_bin)
    env = build_env(worktree)
    try:
        v = subprocess.run([binary, "--version"], capture_output=True, timeout=60, env=env, cwd=worktree)
        version = v.stdout.decode("utf-8", "replace").strip() or v.stderr.decode("utf-8", "replace").strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        version = "unknown (%s)" % exc
    receipt["opencode"] = {"binary": binary, "version": clip(version, 80), "binary_sha256": sha256_file(binary)}

    if args.service_wait_s > 0:
        receipt["service"] = wait_service_ready(lambda: _api(binary, env, worktree, "GET", "/api/info"),
                                                args.service_wait_s)
        if not receipt["service"]["ready"]:
            receipt["warnings"].append("OpenCode service did not answer /api/info 200 in %ss: the run went ahead, so its "
                                       "skill registry may be partial (check skills.missing)" % args.service_wait_s)

    before = git_snapshot(worktree)
    receipt["git_before"] = before

    cmd = [binary, "run", "-m", args.model, "--agent", args.agent, "--format", "json"]
    if args.title:
        cmd += ["--title", args.title]
    if args.session:
        cmd += ["-s", args.session]
    cmd.append(prompt)

    events_path = os.path.join(out_dir, "events.jsonl")
    stderr_path = os.path.join(out_dir, "stderr.txt")
    state = RunState(args.max_repeat_errors)
    started_epoch = time.time()
    t0 = time.monotonic()
    receipt["started_at"] = now_iso()
    reason, exit_code, pid = None, None, None
    q: "queue.Queue" = queue.Queue()

    try:
        with open(events_path, "wb") as events_fh, open(stderr_path, "wb") as err_fh:
            proc = subprocess.Popen(cmd, cwd=worktree, env=env, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=err_fh)
            pid = proc.pid
            write_json(os.path.join(out_dir, "started.json"), {
                "schema": STARTED_SCHEMA, "started_at": receipt["started_at"], "oc_run_pid": os.getpid(),
                "opencode_pid": pid, "deadline_epoch": started_epoch + args.timeout_s,
                "session_requested": args.session, "prompt_sha256": receipt["prompt"]["sha256"]})

            stdout = proc.stdout
            assert stdout is not None

            def pump():
                #: disco cheio (ENOSPC) no flush matava esta thread sem o None final; o laco principal
                # esperava ate o deadline sem gravar recibo e o cartao ficava parado. Erro de escrita so para
                # de gravar o events.jsonl; a leitura e o fim do laco continuam.
                try:
                    for raw in iter(stdout.readline, b""):
                        if gravar_eventos[0]:
                            try:
                                events_fh.write(raw)
                                events_fh.flush()
                            except OSError as exc:
                                gravar_eventos[0] = False
                                receipt["warnings"].append("events.jsonl write failed (%s): kept reading the run" % clip(exc, 120))
                        q.put(raw.decode("utf-8", "replace"))
                finally:
                    q.put(None)

            gravar_eventos = [True]

            reader = threading.Thread(target=pump, daemon=True)
            reader.start()
            deadline = t0 + args.timeout_s
            eof = False
            while not eof:
                try:
                    item = q.get(timeout=0.5)
                except queue.Empty:
                    item = ""
                if item is None:
                    eof = True
                elif item:
                    state.feed_line(item)
                if state.loop is not None:
                    reason = "loop"
                    break
                if time.monotonic() > deadline:
                    reason = "timeout"
                    break
            if reason:
                kill_tree(pid)
            try:
                exit_code = proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                kill_tree(pid)
                exit_code = proc.wait(timeout=15)
            reader.join(timeout=5)
            stdout.close()
            while True:          # drain what the reader queued before the kill
                try:
                    item = q.get_nowait()
                except queue.Empty:
                    break
                if item:
                    state.feed_line(item)
    except OSError as exc:
        receipt["warnings"].append("could not launch opencode: %s" % clip(exc, 200))
        reason = "erro"

    duration = time.monotonic() - t0
    if reason is None:
        reason = "ok" if state.clean_stop else "erro"
    receipt["ended_at"] = now_iso()
    receipt["duration_s"] = round(duration, 1)
    receipt["exit_code"] = exit_code
    receipt["end_reason"] = reason
    if reason == "ok" and exit_code not in (0, None):
        receipt["warnings"].append("exit code %s but the events show a clean stop; trusting the events" % exit_code)
    if reason in ("timeout", "loop"):
        receipt["warnings"].append("client process tree was killed; the shared OpenCode service may still be running "
                                   "session %s: check it before reusing the worktree" % state.session_id)
    if reason == "erro" and any("no-route" in e["text"] or "Model unavailable" in e["text"] for e in state.errors):
        receipt["warnings"].append("service seems down: `opencode service start`, wait ~30 s, retry once (CONTRATO_V2 s.6)")

    receipt["session_id"] = state.session_id
    receipt["events"] = {"total": state.events, "by_type": state.by_type, "non_json_lines": state.non_json_lines,
                         "steps_finished": state.steps_finished, "last_finish_reason": state.last_finish_reason}
    receipt["tokens"] = state.tokens
    receipt["cost_reported"] = state.cost
    receipt["tools"] = state.tools_summary()
    receipt["screen_card"] = bool(args.screen)
    if len(receipt["tools"]["images_read"]) > 30:
        # opencode#47487: >50 images in one session makes every later request fail; resume in a NEW session
        receipt["warnings"].append("%d images read in this run: do not resume this session (-s); start a new one"
                                   % len(receipt["tools"]["images_read"]))
    if args.screen and not receipt["tools"]["images_read"]:
        receipt["warnings"].append("screen card but OpenCode read no image of its own screen: reject this run "
                                   "(capture, read the PNGs, compare with the reference, then finish)")
    via_cfg = skills_from_instructions(args.worktree)
    receipt["tools"]["skills_in_instructions"] = via_cfg
    faltam = screen_skills_missing(receipt["tools"].get("skills_loaded", []) + via_cfg) if args.screen else []
    if faltam:
        # (regra: skills por mecanismo): o polimento so conta se a skill foi carregada de fato
        receipt["warnings"].append("screen card but OpenCode did not load the skill(s) %s: reject this run "
                                   "(resume the same session: load them, apply their checklist, then finish)"
                                   % ", ".join(faltam))
    receipt["skills"] = skills_proof(receipt.get("skills_instructions"), via_cfg, receipt["tools"].get("skills_loaded", []))
    if receipt["skills"]["missing"]:
        receipt["warnings"].append("pinned skill(s) %s reached OpenCode neither as instructions nor through the skill tool"
                                   % ", ".join(receipt["skills"]["missing"]))
    receipt["errors"] = state.errors
    receipt["repeated_error"] = state.loop
    receipt["final_text"] = clip(state.final_text, MAX_TEXT)
    receipt["handoff"] = parse_handoff(state.final_text)
    expected, source = conventions_expected(worktree, before.get("head"))
    receipt["conventions"] = conventions_proof(expected, source, state.final_text, receipt["handoff"])
    if receipt["conventions"]["ok"] is False:
        receipt["warnings"].append("AGENTS.md Conventions block %s was not acknowledged (got %s): record an evidence gap on "
                                   "the card; it does not block the run" % (expected, receipt["conventions"]["acked"] or "nothing"))
    if receipt["handoff"] is None:
        receipt["warnings"].append("no OC_HANDOFF line in the final text: ask for it in the same session instead of re-reading the code")
    try:
        with open(stderr_path, "rb") as fh:
            receipt["stderr_tail"] = clip(fh.read()[-600:].decode("utf-8", "replace"), 600)
    except OSError:
        receipt["stderr_tail"] = ""

    # observed model/effort: the JSONL does not carry them; Claude Code's transcript does
    transcripts = find_transcripts(worktree, started_epoch - 5)
    observed = summarize_transcripts(read_transcript_records(transcripts))
    receipt["model_observed"] = observed
    check = model_check(mdl, observed)
    receipt["model_check"] = check
    if check["effort_matches"] is False:
        receipt["warnings"].append("observed effort %s differs from requested %s: reject this run"
                                   % (observed["effort"], mdl["effort"]))
    if check["model_matches"] is False:
        receipt["warnings"].append("observed models %s do not resolve from alias %r: reject this run"
                                   % (observed["models"], mdl["alias"]))
    if not observed["found"]:
        receipt["warnings"].append("no Claude Code transcript found for this cwd since the start: model/effort unverified")

    try: #: OpenCode 2.3.1+ backgrounds a shell past 120 s; end it and the session before the receipt
        if reason in ("timeout", "loop"):  # cancel the service's jobs first, so their end cannot wake the session
            receipt["session_aborted"] = abort_session(binary, env, worktree, state.session_id)
        shells = own_service_shells(procs_since(started_epoch), started_epoch, worktree)
        for spid in shells:
            kill_tree(int(spid))
        receipt["service_shells_killed"] = shells
        if shells:
            time.sleep(5)  # a wake started by the killed shell shows up as a claude.exe caught just below
    except Exception as exc:  # noqa: BLE001  (cleanup never fails the run)
        receipt["warnings"].append("service shell cleanup failed: %s" % clip(repr(exc), 200))
    lingering = claude_procs_since(started_epoch)
    receipt["claude_processes_started"] = lingering
    try: # (Gargalos s.5): the run kills its own leftover claude.exe tree (cwd = this worktree), no other
        killed = kill_own_lingering(lingering, worktree)
    except Exception as exc:  # noqa: BLE001  (cleanup never fails the run)
        killed = []
        receipt["warnings"].append("claude.exe cleanup failed: %s" % clip(repr(exc), 200))
    receipt["claude_processes_killed"] = killed
    rest = [d for d in lingering if d.get("pid") not in killed]
    if rest:
        receipt["warnings"].append(
            "claude.exe PIDs %s were started during the run and may still hold the worktree as cwd "
            "(shared service keeps them): verify each PID, taskkill /PID <pid> /F, then remove the worktree"
            % [d.get("pid") for d in rest])
    try: # (S1 Project C): dev servers left in this worktree locked node_modules (`npm ci` EPERM)
        import encerrar_processos  # noqa: PLC0415  (same folder; sys.path set above)
        stopped = encerrar_processos.encerrar_worktree(worktree, cwd_of=proc_cwd)
    except Exception as exc:  # noqa: BLE001  (cleanup never fails the run)
        stopped = []
        receipt["warnings"].append("worktree process cleanup failed: %s" % clip(repr(exc), 200))
    receipt["worktree_processes_stopped"] = stopped
    for d in stopped:
        print("oc_run: stopped %s pid %s (%s in the worktree), tree %s" % (d["name"], d["pid"], d["via"], d["tree"]))

    after = git_snapshot(worktree)
    receipt["git_after"] = after
    _, stat = git(worktree, "diff", "--stat", "HEAD")
    receipt["git_diff_stat"] = stat.splitlines()[-10:]
    receipt["clean_tree"] = len(after["status"]) == 0
    receipt["tree_unchanged"] = after["status"] == before["status"] and after["head"] == before["head"]
    return receipt


def write_receipt(receipt: dict, out_dir: str):
    path = os.path.join(out_dir, "receipt.json")
    write_json(path, receipt)
    return path


# ------------------------------------------------------------------ review receipt
#: the reviewer used to open events.jsonl raw (~36k tokens per session). rule: no cap on
# what the reviewer reads. So this receipt cuts nothing: it orders the evidence and points at event lines and diff
# ranges; events.jsonl and the full diff (run.diff) stay whole next to it, linked by absolute path.

REVIEW_SCHEMA = "oc_run/review_receipt/v1"
REVIEW_MD, REVIEW_JSON, REVIEW_DIFF = "RECEIPT.md", "review_receipt.json", "run.diff"
EDIT_TOOLS = {"edit", "write", "patch", "apply_patch", "multiedit"}
SHELL_TOOLS = {"shell", "bash", "execute"}
CHECK_RE = re.compile(r"\b(test|tests|vitest|jest|pytest|pytest_seguro|unittest|mvn|mvnw|gradle|gradlew|lint|"
                      r"eslint|typecheck|tsc|build|check|verificar)\b", re.I)
FULL_OUTPUT_RE = re.compile(r"full output saved to ([^\]\r\n]+)\]")


def _counts(pairs) -> dict:
    out = {}
    for n, k in pairs:
        k = k.lower().rstrip("s") if k.lower() in ("errors", "warnings") else k.lower()
        out[k] = out.get(k, 0) + int(n)
    return out


def parse_test_counts(output):
    """Pass/fail counts from a test runner's output; None when no known summary is found.
    Vitest (`Tests  2 failed | 10 passed (12)`), Jest (`Tests: 1 failed, 5 passed, 6 total`), pytest
    (`3 passed, 1 failed in 0.2s`), unittest (`Ran 5 tests` + `OK`/`FAILED (...)`), node --test (`# pass 5`),
    Maven/Surefire (`Tests run: 5, Failures: 1, Errors: 0, Skipped: 0`)."""
    out = output or ""
    m = list(re.finditer(r"^[ \t]*Tests[ \t]+(.*?)\((\d+)\)[ \t]*$", out, re.M))
    if m:
        c = dict(_counts(re.findall(r"(\d+) (passed|failed|skipped|todo)", m[-1].group(1))),
                 total=int(m[-1].group(2)), runner="vitest")
        f = list(re.finditer(r"^[ \t]*Test Files[ \t]+(.*?)\((\d+)\)[ \t]*$", out, re.M))
        if f:
            c["files"] = dict(_counts(re.findall(r"(\d+) (passed|failed|skipped)", f[-1].group(1))),
                              total=int(f[-1].group(2)))
        return c
    m = list(re.finditer(r"^Tests:[ \t]+(.*\d+ total)", out, re.M))
    if m:
        return dict(_counts(re.findall(r"(\d+) (passed|failed|skipped|todo|total)", m[-1].group(1))), runner="jest")
    m = list(re.finditer(r"^[= \t]*((?:\d+ (?:passed|failed|errors?|skipped|xfailed|xpassed|deselected|warnings?)"
                         r"(?:, )?)+) in [\d.]+s", out, re.M))
    if m:
        c = _counts(re.findall(r"(\d+) (passed|failed|errors?|skipped|xfailed|xpassed|deselected|warnings?)",
                               m[-1].group(1)))
        return dict(c, runner="pytest")
    m = list(re.finditer(r"^Ran (\d+) tests? in", out, re.M))
    if m:
        c = {"total": int(m[-1].group(1)), "runner": "unittest"}
        v = list(re.finditer(r"^(OK|FAILED)(?: \(([^)]*)\))?[ \t]*$", out, re.M))
        if v:
            det = dict((k, int(n)) for k, n in re.findall(r"(\w+)=(\d+)", v[-1].group(2) or ""))
            c["failed"] = det.get("failures", 0) + det.get("errors", 0)
            c["skipped"] = det.get("skipped", 0)
            c["passed"] = c["total"] - c["failed"] - c["skipped"]
        return c
    m = re.findall(r"^(?:#|\u2139) (tests|pass|fail|skipped|cancelled) (\d+)[ \t]*$", out, re.M)
    if m:
        c = {}
        for k, n in m:
            c[{"pass": "passed", "fail": "failed", "tests": "total"}.get(k, k)] = int(n)
        return dict(c, runner="node --test")
    m = re.findall(r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)", out)
    if m:
        t, f, e, s = (int(x) for x in m[-1])
        return {"total": t, "failed": f + e, "skipped": s, "passed": t - f - e - s, "runner": "maven"}
    return None


def _one_line(text) -> str:
    return redact(re.sub(r"\s+", " ", str(text or "")).strip())


def _rel(path: str, worktree: str | None) -> str:
    p = os.path.normpath(path)
    if worktree:
        w = os.path.normpath(worktree)
        if os.path.normcase(p).startswith(os.path.normcase(w) + os.sep):
            p = p[len(w) + 1:]
    return p.replace("\\", "/")


def _lines(nums) -> str:
    """[3,4,5,9] -> '3-5, 9' (every line kept, consecutive ones joined)."""
    out, nums = [], sorted(set(nums))
    i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else "%d-%d" % (nums[i], nums[j]))
        i = j + 1
    return ", ".join(out)


def scan_events(events_path: str, worktree: str | None = None) -> dict:
    """Walk events.jsonl once, keeping 1-based line numbers: edits per file, commands with exit and counts,
    errors, skills, images, final text and the OC_HANDOFF line."""
    files, commands, errors, skills, images, waits = {}, [], [], [], [], []
    final_line = handoff_line = None
    total = 0
    with open(events_path, encoding="utf-8", errors="replace") as fh:
        for n, raw in enumerate(fh, 1):
            total = n
            ev = parse_line(raw)
            if ev is None:
                continue
            etype = ev.get("type")
            part = as_dict(ev.get("part"))
            if etype == "text" and isinstance(part.get("text"), str) and part["text"].strip():
                final_line = n
                if "OC_HANDOFF" in part["text"]:
                    handoff_line = n
            elif etype == "error":
                errors.append({"line": n, "kind": "error-event", "what": "",
                               "message": _one_line(error_text(ev.get("error", ev.get("part"))))})
            elif etype == "background_wait":
                waits.append({"line": n, "jobs": [_one_line(as_dict(j).get("title")) for j in ev.get("jobs") or []]})
            if etype != "tool_use":
                continue
            tool = part.get("tool") or "?"
            st = as_dict(part.get("state"))
            status = st.get("status")
            inp = as_dict(st.get("input"))
            md = as_dict(st.get("metadata"))
            mdm = as_dict(md.get("metadata"))
            if status == "error":
                etext = _one_line(error_text(st.get("error")))
                errors.append({"line": n, "kind": "denied" if is_denied(etext) else "tool-error", "what": tool,
                               "input": _one_line(tool_input_summary(tool, inp)), "message": etext})
            if tool in EDIT_TOOLS:
                touched = [(as_dict(f).get("file"), as_dict(f)) for f in (mdm.get("files") or [])
                           if as_dict(f).get("file")]
                if not touched:
                    p = inp.get("filePath") or inp.get("file_path") or inp.get("path")
                    touched = [(p, {})] if isinstance(p, str) else []
                for p, meta in touched:
                    rec = files.setdefault(_rel(p, worktree), {"lines": [], "failed_lines": [], "tool": set()})
                    (rec["lines"] if status == "completed" else rec["failed_lines"]).append(n)
                    rec["tool"].add(tool)
            elif tool in SHELL_TOOLS:
                cmd = inp.get("command") if isinstance(inp.get("command"), str) else tool_input_summary(tool, inp)
                out = st.get("output") if isinstance(st.get("output"), str) else ""
                code = mdm.get("exit", md.get("exit"))
                counts = parse_test_counts(out) if status == "completed" else None
                if status == "error":
                    result = "denied" if is_denied(error_text(st.get("error"))) else "error"
                elif code == 75 and "vaga_suite: host ocupado" in out:
                    result = "host-busy"  # vaga_suite.py esgotou a espera: o host estava ocupado, nao e teste vermelho
                elif counts and counts.get("failed"):
                    result = "fail"
                elif isinstance(code, int):
                    result = "pass" if code == 0 else "fail"
                else:
                    result = "no exit code"
                full = FULL_OUTPUT_RE.search(out)
                c = {"line": n, "command": redact(cmd), "exit": code, "result": result, "counts": counts,
                     "check": bool(CHECK_RE.search(cmd or "")), "output_truncated_by_opencode": bool(mdm.get("truncated")),
                     "full_output": full.group(1).strip() if full else None}
                commands.append(c)
                if result == "host-busy":
                    errors.append({"line": n, "kind": "host-busy", "what": redact(cmd),
                                   "message": "exit 75: no suite slot free for 45 min (host busy, not a test failure): rerun later"})
                if result == "fail":
                    errors.append({"line": n, "kind": "command-failed", "what": redact(cmd),
                                   "message": "exit %s%s" % (code, "; %s" % json.dumps(counts) if counts else "")})
            elif tool == "skill" and status == "completed":
                skills.append({"line": n, "skill": tool_input_summary(tool, inp)})
            elif tool == "read" and status == "completed":
                p = tool_input_summary(tool, inp)
                if IMAGE_RE.search(p or ""):
                    images.append({"line": n, "path": p})
    for rec in files.values():
        rec["tool"] = sorted(rec["tool"])
    errors.sort(key=lambda e: e["line"])
    return {"lines": total, "files": files, "commands": commands, "errors": errors, "skills": skills,
            "images": images, "background_waits": waits, "final_text_line": final_line, "handoff_line": handoff_line}


def _git_bytes(worktree: str, *args, timeout=120):
    try:
        r = subprocess.run(["git", "-C", worktree, *args], capture_output=True, timeout=timeout)
        return r.returncode, r.stdout
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 255, ("git failed: %s\n" % exc).encode()


def write_run_diff(worktree: str, base: str, path: str) -> dict:
    """Full `git diff <base>` of the worktree plus every untracked file as a new-file diff, written whole to
    `path`; returns stat/numstat/untracked and the line range of each file inside the diff."""
    _, stat_b = _git_bytes(worktree, "diff", "--stat=1000", base)
    stat = stat_b.decode("utf-8", "replace").rstrip()
    _, numstat = git(worktree, "diff", "--numstat", base)
    _, status = git(worktree, "status", "--porcelain=v1", "-uall")
    untracked = [l[3:].strip().strip('"') for l in status.splitlines() if l.startswith("?? ")]
    rc, body = _git_bytes(worktree, "diff", base)
    chunks = [body if rc == 0 else b""]
    for u in untracked:
        _, b = _git_bytes(worktree, "diff", "--no-index", "--", "/dev/null", u)   # exit 1 = there is a difference
        chunks.append(b)
    data = b"".join(c if c.endswith(b"\n") or not c else c + b"\n" for c in chunks)
    with open(path, "wb") as fh:
        fh.write(data)
    ranges, cur = {}, None
    text = data.decode("utf-8", "replace").splitlines()
    for i, line in enumerate(text, 1):
        m = re.match(r"^diff --git a/(.*?) b/(.*)$", line)
        if m:
            cur = m.group(2).strip('"')
            ranges[cur] = [i, i]
        elif cur:
            ranges[cur][1] = i
    num = {}
    for l in numstat.splitlines():
        a, d, p = (l.split("\t", 2) + ["", ""])[:3]
        if p:
            num[p] = {"added": a, "deleted": d}
    return {"base": base, "diff_ok": rc == 0, "stat": stat.splitlines(), "numstat": num, "untracked": untracked,
            "status": [l for l in status.splitlines() if l], "lines": len(text), "bytes": len(data), "ranges": ranges}


def build_review_receipt(out_dir: str, receipt: dict, dest: str | None = None, regenerated: bool = False) -> dict:
    dest = os.path.abspath(dest or out_dir)
    os.makedirs(dest, exist_ok=True)
    events_path = os.path.join(os.path.abspath(out_dir), "events.jsonl")
    worktree = receipt.get("worktree")
    ev = scan_events(events_path, worktree)
    before = as_dict(receipt.get("git_before"))
    base = before.get("head")
    git_part = None
    if worktree and base and os.path.isdir(worktree):
        git_part = write_run_diff(worktree, base, os.path.join(dest, REVIEW_DIFF))
        git_part["read_at"] = now_iso()
        git_part["read_at_run_end"] = not regenerated
        git_part["dirty_before_run"] = [l[3:].strip() for l in before.get("status") or []]
    paths = set(ev["files"]) | set((git_part or {}).get("ranges", {}))
    where = []
    for p in sorted(paths):
        f = ev["files"].get(p, {})
        where.append({"path": p, "diff_lines": (git_part or {}).get("ranges", {}).get(p),
                      "numstat": (git_part or {}).get("numstat", {}).get(p),
                      "untracked": p in (git_part or {}).get("untracked", []),
                      "dirty_before_run": any(p == d or d.endswith(" " + p) for d in (git_part or {}).get("dirty_before_run", [])),
                      "edit_event_lines": f.get("lines", []), "failed_edit_event_lines": f.get("failed_lines", [])})
    return {
        "schema": REVIEW_SCHEMA, "generated_at": now_iso(), "regenerated_after_run": regenerated,
        "session_id": receipt.get("session_id"), "end_reason": receipt.get("end_reason"),
        "exit_code": receipt.get("exit_code"), "duration_s": receipt.get("duration_s"),
        "model_check_ok": as_dict(receipt.get("model_check")).get("ok"), "worktree": worktree,
        "sources": {"events_jsonl": events_path, "events_lines": ev["lines"], "events_bytes": os.path.getsize(events_path),
                    "receipt_json": os.path.join(os.path.abspath(out_dir), "receipt.json"),
                    "run_diff": os.path.join(dest, REVIEW_DIFF) if git_part else None,
                    "prompt": as_dict(receipt.get("prompt")).get("file"),
                    "stderr": os.path.join(os.path.abspath(out_dir), "stderr.txt")},
        "warnings": receipt.get("warnings") or [], "handoff": receipt.get("handoff"),
        "files": where, "git": git_part, "commands": ev["commands"], "errors": ev["errors"],
        "skills_loaded": ev["skills"], "images_read": ev["images"], "background_waits": ev["background_waits"],
        # (S1): an empty skills_loaded read as "no skill reached OpenCode" while the pins came as extracts
        "skills_in_instructions": as_dict(receipt.get("tools")).get("skills_in_instructions") or [],
        "skills_missing": as_dict(receipt.get("skills")).get("missing"),
        "final_text_line": ev["final_text_line"], "handoff_line": ev["handoff_line"],
    }


def render_review_md(r: dict) -> str:
    s, g = r["sources"], r.get("git") or {}
    ev = "`%s`" % s["events_jsonl"]
    L = ["# OpenCode run receipt: %s (%s)" % (r.get("session_id"), r.get("end_reason")), "",
         "Read this first, then open whatever you need. Nothing here is cut: the sources below are whole, "
         "and every pointer is a line number into them.", "",
         "- Full event log: %s (%s lines, %s bytes). Line N = event N; open one with "
         "`read_file(path, offset=N, limit=1)`." % (ev, s["events_lines"], s["events_bytes"]),
         "- Full diff: `%s` (%s lines): `git diff %s` plus each untracked file as a new file."
         % (s["run_diff"], g.get("lines"), g.get("base")) if s["run_diff"] else "- Full diff: not available (no git worktree)",
         "- Envelope receipt: `%s`; prompt: `%s`; stderr: `%s`." % (s["receipt_json"], s["prompt"], s["stderr"]),
         "- end_reason=%s exit_code=%s duration_s=%s model_check_ok=%s session=%s" % (
             r.get("end_reason"), r.get("exit_code"), r.get("duration_s"), r.get("model_check_ok"), r.get("session_id"))]
    if r.get("regenerated_after_run") and g:
        L.append("- Git state read at %s, after the run (not at its end): later rounds or commits in this worktree "
                 "may show in the diff." % g.get("read_at"))
    if r["warnings"]:
        L += ["", "## Warnings (receipt.json)", ""] + ["- %s" % w for w in r["warnings"]]
    L += ["", "## Files changed", ""]
    if g:
        L += ["`git diff --stat %s` (full):" % g.get("base"), "", "```"] + (g.get("stat") or ["(no tracked change)"]) + ["```"]
        if g.get("untracked"):
            L += ["", "Untracked (new) files, not in the stat above but in run.diff:"] + ["- %s" % u for u in g["untracked"]]
        if g.get("dirty_before_run"):
            L += ["", "Already changed before this run started (the diff includes them):"] + \
                 ["- %s" % d for d in g["dirty_before_run"]]
    L += ["", "## Where to look", "", "| File | run.diff lines | +/- | edited at events.jsonl lines |", "|---|---|---|---|"]
    for f in r["files"]:
        dl = "%d-%d" % tuple(f["diff_lines"]) if f["diff_lines"] else ("not in diff" if g else "-")
        ns = f.get("numstat") or {}
        pm = "+%s/-%s" % (ns.get("added"), ns.get("deleted")) if ns else ("new" if f["untracked"] else "")
        el = _lines(f["edit_event_lines"]) or "-"
        if f["failed_edit_event_lines"]:
            el += " (failed: %s)" % _lines(f["failed_edit_event_lines"])
        flags = [x for x, on in (("untracked", f["untracked"]), ("dirty before run", f["dirty_before_run"])) if on]
        L.append("| `%s`%s | %s | %s | %s |" % (f["path"], " (%s)" % ", ".join(flags) if flags else "", dl, pm, el))
    L += ["", "## Tests and commands", ""]
    if r["commands"]:
        L += ["| events line | command | exit | result | counts | full output |", "|---|---|---|---|---|---|"]
        for c in r["commands"]:
            cnt = c["counts"]
            ctext = ", ".join("%s=%s" % (k, v) for k, v in cnt.items() if k != "files") if cnt else ""
            if cnt and cnt.get("files"):
                ctext += "; files: " + ", ".join("%s=%s" % kv for kv in cnt["files"].items())
            L.append("| %d | `%s` | %s | %s | %s | %s |" % (
                c["line"], c["command"].replace("|", "\\|"), c["exit"], c["result"], ctext,
                "`%s`" % c["full_output"] if c["full_output"] else ("truncated by OpenCode" if c["output_truncated_by_opencode"] else "in the event")))
    else:
        L.append("No shell command in this run.")
    if r["background_waits"]:
        L += ["", "Background jobs waited on (their output is not in the event): " +
              "; ".join("line %d: %s" % (w["line"], ", ".join(w["jobs"])) for w in r["background_waits"])]
    L += ["", "## Errors and failures", ""]
    if r["errors"]:
        L += ["| events line | kind | tool / command | message |", "|---|---|---|---|"]
        for e in r["errors"]:
            what = e.get("what") or ""
            if e.get("input"):
                what += " `%s`" % e["input"]
            L.append("| %d | %s | %s | %s |" % (e["line"], e["kind"], what.replace("|", "\\|"), e["message"].replace("|", "\\|")))
    else:
        L.append("None in the event log.")
    L += ["", "## Other pointers", "",
          "- Final text: events.jsonl line %s; OC_HANDOFF line: %s" % (r.get("final_text_line"), r.get("handoff_line")),
          "- Skills in instructions (compact extracts, in context from the start): %s"
          % (", ".join(r.get("skills_in_instructions") or []) or "none"),
          "- Skills loaded with the skill tool: %s" % ("; ".join("%s (line %d)" % (k["skill"], k["line"]) for k in r["skills_loaded"]) or "none"),
          "- Pinned skills that reached neither: %s" % (", ".join(r["skills_missing"]) if r.get("skills_missing")
                                                        else "unknown" if r.get("skills_missing") is None else "none"),
          "- Images read: %s" % ("; ".join("`%s` (line %d)" % (i["path"], i["line"]) for i in r["images_read"]) or "none")]
    if r.get("handoff") is not None:
        L += ["", "OC_HANDOFF (as parsed into receipt.json):", "", "```json", json.dumps(r["handoff"], ensure_ascii=False, indent=1), "```"]
    return "\n".join(L) + "\n"


def write_review_receipt(out_dir: str, receipt: dict, dest: str | None = None, regenerated: bool = False) -> dict:
    """Write RECEIPT.md, review_receipt.json and run.diff (in `dest`, default next to events.jsonl)."""
    r = build_review_receipt(out_dir, receipt, dest, regenerated)
    dest = os.path.abspath(dest or out_dir)
    jpath, mpath = os.path.join(dest, REVIEW_JSON), os.path.join(dest, REVIEW_MD)
    write_json(jpath, r)
    with open(mpath, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_review_md(r))
    return {"md": mpath, "json": jpath, "diff": r["sources"]["run_diff"]}


# ---- (e) earlier captures stand for a round that cannot change the render (, S1 follow-up) ----------------
# A resumed screen round that read no PNG is a reject (main: "read no image of its own screen"). It is waived ONLY with
# a proof from this round's own receipt: the round started on a clean tree (no `dirty_before_run`, so `files` is this
# round's change alone: edit events + full diff + untracked) and every changed path is a test or a doc; and the round
# right before it in the same `.oc/` read images (or itself reused them). Anything else (css/tsx/ts/assets/content/json,
# a dirty start, no git part) keeps capture + read. S1's 0-PNG rounds 1 and 3 both changed render files: still rejected.
SEM_IMAGENS = "screen card but OpenCode read no image of its own screen"
NAO_RENDER = re.compile(r"(^|/)(__tests__|tests?|teste|\.oc)/|\.(test|spec)\.[^/]+$|^[^/]+\.md$|^docs/", re.I)


def _ler(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def capturas_anteriores(out_dir: str, started_at) -> str | None:
    """The `.oc/<n>` whose captures stand for the round in `out_dir`: the newest sibling round started before it, if it
    read images (its review_receipt.json) or reused another's (receipt.json `captures_reused_from`); else None."""
    pai, meu = os.path.dirname(os.path.abspath(out_dir)), os.path.normcase(os.path.abspath(out_dir))
    antes = []
    for d in glob.glob(os.path.join(pai, "*", "receipt.json")):
        r = _ler(d) or {}
        dd = os.path.dirname(d)
        if os.path.normcase(dd) != meu and str(r.get("started_at") or "") < str(started_at or ""):
            antes.append((str(r.get("started_at")), dd, r))
    if not antes:
        return None
    _, dd, r = max(antes)
    if (_ler(os.path.join(dd, REVIEW_JSON)) or {}).get("images_read"):
        return dd
    return r.get("captures_reused_from") or None


def reaproveitar_capturas(receipt: dict, out_dir: str) -> bool:
    """Waive the no-image reject of this screen round when the proof above holds; True when the receipt changed."""
    if not any(str(w).startswith(SEM_IMAGENS) for w in receipt.get("warnings") or []):
        return False
    rr = _ler((receipt.get("review_receipt") or {}).get("json") or "") or {}
    g = rr.get("git")
    if not g or g.get("dirty_before_run"):
        return False
    paths = [f.get("path") or "" for f in rr.get("files") or []]
    if not all(NAO_RENDER.search(p.replace("\\", "/")) for p in paths):
        return False
    src = capturas_anteriores(out_dir, receipt.get("started_at"))
    if not src:
        return False
    receipt["warnings"] = [w for w in receipt["warnings"] if not str(w).startswith(SEM_IMAGENS)]
    receipt["warnings"].append("no image read in this screen round, but it changed only test/doc files (%s) from a "
                               "clean tree: the captures of %s stand (not a reject)" % (", ".join(paths) or "none", src))
    receipt["captures_reused_from"] = src
    return True


# ---- (d) per-SHA review evidence that outlives the worktree (, S1 follow-up) -----------------------------
# Hermes removes a done card's worktree with its ignored `.oc/` (contrato_cartao.md Rules). pre_revisao.py, the one run
# on the final commit (= the reviewed SHA), copies a SMALL set to <staging_raiz>/evidencias/<sha>/: the last round's
# RECEIPT.md, review_receipt.json, run.diff and receipt.json, the PNGs of the newest round that read images (capped),
# the extra files it passes (pre_revisao.json/.log) and SHA256SUMS. Never events.jsonl, node_modules or galleries.
EVID_MAX_PNG, EVID_MAX_PNG_BYTES, EVID_MAX_BYTES = 12, 5 * 1024 * 1024, 25 * 1024 * 1024
EVID_RONDA = ("RECEIPT.md", REVIEW_JSON, REVIEW_DIFF, "receipt.json")


def _rodadas(worktree: str):
    """[(started_at, dir, review_receipt)] of `.oc/<n>` rounds with a review receipt, oldest first."""
    out = []
    for j in glob.glob(os.path.join(worktree, ".oc", "*", REVIEW_JSON)):
        d = os.path.dirname(j)
        out.append((str((_ler(os.path.join(d, "receipt.json")) or {}).get("started_at") or ""), d, _ler(j) or {}))
    return sorted(out, key=lambda x: (x[0], x[1]))


def guardar_evidencia(worktree: str, sha: str, raiz: str, extras=()) -> dict:
    """Copy the per-SHA evidence set into <raiz>/<sha>/ (rewritten in place on a rerun at the same SHA) and return
    {dir, files, bytes, skipped}. Missing sources are skipped, never fatal."""
    dest = os.path.join(raiz, sha)
    os.makedirs(dest, exist_ok=True)
    copiados, pulados, total = [], [], 0

    def copiar(src, nome):
        nonlocal total
        shutil.copyfile(src, os.path.join(dest, nome))
        total += os.path.getsize(src)
        copiados.append(nome)

    rodadas = _rodadas(worktree)
    if rodadas:
        ultima = rodadas[-1][1]
        for nome in EVID_RONDA:
            if os.path.isfile(os.path.join(ultima, nome)):
                copiar(os.path.join(ultima, nome), nome)
    for e in extras:
        if os.path.isfile(e):
            copiar(e, os.path.basename(e))
    com_img = [r for r in rodadas if r[2].get("images_read")]
    usados = set()
    for i in (com_img[-1][2]["images_read"] if com_img else []):
        p = str(i.get("path") or "")
        p = p if os.path.isabs(p) else os.path.join(worktree, p)
        nome = os.path.basename(p)
        if not os.path.isfile(p):
            pulados.append({"path": p, "why": "missing"})
            continue
        if nome in usados:   # the same PNG read twice is copied once
            continue
        tam = os.path.getsize(p)
        if len(usados) >= EVID_MAX_PNG or tam > EVID_MAX_PNG_BYTES or total + tam > EVID_MAX_BYTES:
            pulados.append({"path": p, "why": "cap (%d PNGs, %d MB each, %d MB total)" % (
                EVID_MAX_PNG, EVID_MAX_PNG_BYTES >> 20, EVID_MAX_BYTES >> 20), "bytes": tam})
            continue
        os.makedirs(os.path.join(dest, "img"), exist_ok=True)
        usados.add(nome)
        copiar(p, "img/" + nome)
    todos = sorted(os.path.relpath(os.path.join(r, f), dest).replace("\\", "/") for r, _, fs in os.walk(dest)
                   for f in fs if f not in ("SHA256SUMS", "manifesto.json"))   # a reviewer's later --extra adds
    with open(os.path.join(dest, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as fh:
        for nome in todos:
            fh.write("%s  %s\n" % (sha256_file(os.path.join(dest, nome)), nome))
    write_json(os.path.join(dest, "manifesto.json"), {
        "sha": sha, "worktree": worktree, "written_at": now_iso(), "files": todos, "bytes": total,
        "skipped": pulados, "rounds": [d for _, d, _ in rodadas],
        "images_from": com_img[-1][1] if com_img else None})
    return {"dir": dest, "files": len(copiados), "bytes": total, "skipped": pulados}


def evidencia_main(argv) -> int:
    ap = argparse.ArgumentParser(description="Copy the per-SHA review evidence set (see guardar_evidencia); the "
                                             "reviewer adds the PNGs it cites with --extra before kanban_complete")
    ap.add_argument("--evidencia-sha", required=True, help="the reviewed commit SHA (full)")
    ap.add_argument("--worktree", required=True)
    ap.add_argument("--raiz", required=True, help="<staging_raiz>/evidencias")
    ap.add_argument("--extra", action="append", default=[], help="another file to keep (repeatable)")
    a = ap.parse_args(argv)
    r = guardar_evidencia(os.path.abspath(a.worktree), a.evidencia_sha, a.raiz, a.extra)
    print(json.dumps(r, ensure_ascii=False))
    return 0


def receipt_from_main(argv) -> int:
    ap = argparse.ArgumentParser(description="Rebuild RECEIPT.md, review_receipt.json and run.diff from an existing "
                                             "run dir (reads events.jsonl and receipt.json; starts no OpenCode run)")
    ap.add_argument("--receipt-from", required=True, help="the run's .oc/<n> dir")
    ap.add_argument("--receipt-out", default=None, help="write the files here instead of next to events.jsonl")
    ap.add_argument("--worktree", default=None, help="override the worktree recorded in receipt.json")
    a = ap.parse_args(argv)
    src = os.path.abspath(a.receipt_from)
    try:
        with open(os.path.join(src, "receipt.json"), encoding="utf-8") as fh:
            receipt = json.load(fh)
    except (OSError, ValueError):
        receipt = {}
    if not os.path.isfile(os.path.join(src, "events.jsonl")):
        print("oc_run: no events.jsonl in %s" % src, file=sys.stderr)
        return 4
    if a.worktree:
        receipt["worktree"] = os.path.normpath(os.path.abspath(a.worktree))
    paths = write_review_receipt(src, receipt, a.receipt_out, regenerated=True)
    print("review_receipt=%s json=%s diff=%s" % (paths["md"], paths["json"], paths["diff"]))
    return 0


def validar_permissoes(worktree: str) -> str | None:
    """Fail closed: return an error message (None = ok) unless `worktree` is a linked git worktree under `.worktrees/`
    and its `opencode.json` has an explicit `permission` block that restricts `edit` and `bash`.

    A restriction is `"deny"`/`"ask"`, or a map whose `"*"` entry is `"deny"`/`"ask"` (allow-lists then name the exceptions).
    A missing key, a bare `"allow"` or a map without a restrictive `"*"` is refused."""
    wt = os.path.abspath(worktree).replace("\\", "/")
    if ".worktrees" not in wt.split("/")[:-1]:
        return "the target is not under a `.worktrees/` folder (run only in a disposable card worktree): %s" % wt
    if not os.path.isfile(os.path.join(worktree, ".git")):
        return "the target is not a linked git worktree (no `.git` file): %s" % wt
    path = os.path.join(worktree, "opencode.json")
    if not os.path.isfile(path):
        return "no opencode.json at the worktree root: the run would use the global permissions"
    try:
        with open(path, encoding="utf-8") as fh:
            cfg = json.load(fh)
    except (OSError, ValueError) as exc:
        return "opencode.json is not valid JSON (%s)" % clip(repr(exc), 120)
    perm = cfg.get("permission") if isinstance(cfg, dict) else None
    if not isinstance(perm, dict):
        return "opencode.json has no `permission` block: refusing to run without explicit restrictions"
    for key in ("edit", "bash"):
        rule = perm.get(key)
        star = rule if isinstance(rule, str) else (rule.get("*") if isinstance(rule, dict) else None)
        if star not in ("deny", "ask"):
            return ("opencode.json permission.%s is missing or not restrictive (need \"deny\"/\"ask\" or a map with "
                    "\"*\": \"deny\"/\"ask\"): refusing to run" % key)
    return None


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if "--receipt-from" in argv:
        return receipt_from_main(argv)
    if "--evidencia-sha" in argv:
        return evidencia_main(argv)
    ap = argparse.ArgumentParser(description="Run `opencode run` headless with a hard timeout, loop guard and receipt.json",
                                 epilog="Each run also writes RECEIPT.md, review_receipt.json and run.diff next to "
                                        "events.jsonl. To rebuild them for an existing run: --receipt-from <.oc/<n>> "
                                        "[--receipt-out <dir>] [--worktree <wt>]")
    ap.add_argument("--worktree", required=True, help="disposable worktree (cwd of the run)")
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--model", required=True, help="claude-agent/<alias>#<effort>, e.g. 'claude-agent/sonnet#low'")
    ap.add_argument("--timeout-s", type=int, default=1800)
    ap.add_argument("--max-repeat-errors", type=int, default=3, help="abort after N identical tool errors in a row (0 = off)")
    ap.add_argument("--out-dir", required=True, help="receives events.jsonl, stderr.txt, receipt.json")
    ap.add_argument("--agent", default="build")
    ap.add_argument("--screen", action="store_true",
                    help="card changes a screen: warn (reject) when no image of the screen was read")
    ap.add_argument("--title", default=None)
    ap.add_argument("--session", default=None, help="resume this sessionID (-s)")
    ap.add_argument("--opencode-bin", default=DEFAULT_BIN)
    ap.add_argument("--service-wait-s", type=int, default=90,
                    help="wait up to N s for the service's /api/info to answer 200 before sending the prompt (0 = off)")
    args = ap.parse_args(argv)

    if not os.path.isdir(args.worktree) or not os.path.isfile(args.prompt_file) or not os.path.isfile(args.opencode_bin):
        print("oc_run: worktree, prompt file or opencode binary not found", file=sys.stderr)
        return 4
    erro = validar_permissoes(args.worktree)
    if erro:
        print("oc_run: refusing to run: %s" % erro, file=sys.stderr)
        return 4
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import preparar_oc  # noqa: F401, PLC0415
    except ImportError as exc:
        print("oc_run: refusing to run: `preparar_oc.py` is not importable (%s). It writes and refreshes the per-card "
              "opencode.json and is NOT shipped in this public export: provide your own preparer that exposes "
              "`reinstruir(worktree)` next to this script (see nucleo/contrato_cartao_detalhe.md, step 1)." % exc,
              file=sys.stderr)
        return 4
    receipt = run(args)
    out = os.path.abspath(args.out_dir)
    #: every run (ok or not) also leaves RECEIPT.md + review_receipt.json + run.diff for the reviewer
    try:
        receipt["review_receipt"] = write_review_receipt(out, receipt)
        if args.screen and reaproveitar_capturas(receipt, out):   # (e): rewrite with the waived warning
            receipt["review_receipt"] = write_review_receipt(out, receipt)
    except Exception as exc:  # noqa: BLE001 - the envelope receipt must still be written
        receipt["review_receipt"] = None
        receipt["warnings"].append("review receipt failed: %s" % clip(repr(exc), 200))
    path = write_receipt(receipt, out)
    print("%s end_reason=%s exit_code=%s duration_s=%s clean_tree=%s receipt=%s review_receipt=%s" % (
        receipt["session_id"], receipt["end_reason"], receipt["exit_code"], receipt["duration_s"],
        receipt["clean_tree"], path, (receipt["review_receipt"] or {}).get("md")))
    return EXIT_CODES.get(receipt["end_reason"], 1)


if __name__ == "__main__":
    sys.exit(main())
