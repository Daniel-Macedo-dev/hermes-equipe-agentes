"""Volta o cartao estacionado para `ready` quando a rodada do OpenCode termina (U-CONDUTOR).

Cron `no_agent` (zero LLM), a cada 1 min, no perfil do lider (fora da cerca do worker):
o worker do cartao lanca o `oc_run.py` em background (persist_on_release=true) e chama
`kanban_schedule(reason="OC_RUN=<pasta .oc/<n> absoluta> ...")`. O run termina, o worker sai.
Este script le o board so-leitura, acha os cartoes `scheduled` com `OC_RUN=`, e:

  receipt.json existe              -> comenta `OC_RETORNO {resumo + handoff}` e `hermes kanban unblock`
  sem receipt, oc_run_pid morto    -> comenta `OC_PERDIDO {sessionID}` e unblock (passo 9 do contrato)
  sem started.json depois de 10min -> comenta `OC_NAO_INICIOU` e unblock
  oc_run vivo                      -> nada (o proximo tick confere de novo)

 (Gargalos item 3): `PRE_REVISAO=<recibo.json>` (pre_revisao.py --detached) segue a mesma forma:
recibo gravado -> PRE_REVISAO_RETORNO {ok, head, falhas}; pid do <recibo>.started.json morto -> PRE_REVISAO_PERDIDO;
sem started depois de 10 min -> PRE_REVISAO_NAO_INICIOU; pid vivo -> nada.

O dispatcher entao despacha um worker NOVO, que recebe o comentario no contexto (build_worker_context)
e segue do recibo, sem reler a sessao anterior. Mutacao so pela CLI (`hermes kanban --board`), nunca por SQL.
Uso: py -3.12 -I retorno_oc.py --board <b> [--board <b2>] [--hermes hermes] [--dry-run]
"""
import argparse
import ctypes
import json
import os
import re
import sqlite3
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402

MARK = re.compile(r"OC_RUN=(\S+)")
MARK_PRE_REVISAO = re.compile(r"PRE_REVISAO=(\S+\.json)") # receipt of pre_revisao.py --detached
NAO_INICIOU_S = 600
MAX_COMENTARIO = 1900  # bytes; _CTX_MAX_COMMENT_BYTES = 2 KiB (hermes_cli/kanban_db_context.py:27)


def pasta_rel(dados):
    return dados.get("dir") or ""


def kanban_home():
    h = os.environ.get("HERMES_KANBAN_HOME", "").strip()
    if h:
        return h
    return caminhos.hermes_root()


def board_db(board):
    root = kanban_home()
    if board == "default":
        return os.path.join(root, "kanban.db")
    return os.path.join(root, "kanban", "boards", board, "kanban.db")


def pid_vivo(pid):
    if not pid:
        return False
    if os.name != "nt":
        try:
            os.kill(int(pid), 0)
            return True
        except OSError:
            return False
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, int(pid))  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    code = ctypes.c_ulong()
    ok = k.GetExitCodeProcess(h, ctypes.byref(code))
    k.CloseHandle(h)
    return bool(ok) and code.value == 259  # STILL_ACTIVE


def ler_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def sessao_do_events(pasta):
    try:
        with open(os.path.join(pasta, "events.jsonl"), encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = re.search(r'"sessionID"\s*:\s*"([^"]+)"', line)
                if m:
                    return m.group(1)
    except OSError:
        pass
    return None


def resumo(rec):
    mc = rec.get("model_check") or {}
    return {
        "end_reason": rec.get("end_reason"), "exit_code": rec.get("exit_code"),
        "duration_s": rec.get("duration_s"), "oc_session": rec.get("session_id"),
        "model_check_ok": mc.get("ok"), "clean_tree": rec.get("clean_tree"),
        "diff_stat": (rec.get("git_diff_stat") or [""])[-1].strip(),
        "handoff": rec.get("handoff"),
        # (F spec 2.4): knowledge-reach proof next to the round. conv_ok: true = the AGENTS.md Conventions
        # nonce was echoed, false = evidence gap to record on the card, null = the checkout has no block yet.
        "conv_ok": (rec.get("conventions") or {}).get("ok"),
        **({"skills_missing": rec["skills"]["missing"]} if (rec.get("skills") or {}).get("missing") else {}),
        # "reject this run" nunca sai do comentario (o corte de tamanho so tira os outros avisos)
        "reject": [w[:200] for w in (rec.get("warnings") or []) if "reject this run" in w],
        "warnings": [w[:160] for w in (rec.get("warnings") or []) if "reject this run" not in w][:4],
        "claude_pids": [p.get("pid") for p in (rec.get("claude_processes_started") or []) if p.get("model")
                        and p.get("pid") not in (rec.get("claude_processes_killed") or [])],  # killed by oc_run
    }


def decidir(pasta, desde, agora):
    """(marca, dados) ou None se o run segue vivo."""
    rec = ler_json(os.path.join(pasta, "receipt.json"))
    if rec is not None:
        return "OC_RETORNO", dict(resumo(rec), dir=pasta)
    st = ler_json(os.path.join(pasta, "started.json"))
    if st is not None:
        if pid_vivo(st.get("oc_run_pid")):
            return None
        return "OC_PERDIDO", {"dir": pasta, "oc_session": sessao_do_events(pasta),
                              "oc_run_pid": st.get("oc_run_pid")}
    if agora - desde > NAO_INICIOU_S:
        return "OC_NAO_INICIOU", {"dir": pasta}
    return None


def decidir_pre_revisao(recibo, desde, agora):
    """PRE_REVISAO=<receipt> (pre_revisao.py --detached, Gargalos item 3), the same shape as OC_RUN=.
    (marca, dados) or None while the check is still running."""
    rec = ler_json(recibo)
    if rec is not None:
        return "PRE_REVISAO_RETORNO", {"recibo": recibo, "ok": rec.get("ok"), "head": rec.get("head"),
                                       "reaproveitado": bool(rec.get("reaproveitado")),
                                       "falhas": [str(f)[:200] for f in (rec.get("falhas") or [])][:5]}
    st = ler_json(recibo[:-len(".json")] + ".started.json")
    if st is not None:
        if pid_vivo(st.get("pid")):
            return None
        return "PRE_REVISAO_PERDIDO", {"recibo": recibo, "pid": st.get("pid")}
    if agora - desde > NAO_INICIOU_S:
        return "PRE_REVISAO_NAO_INICIOU", {"recibo": recibo}
    return None


def cli(hermes, board, *args):
    return subprocess.run([hermes, "kanban", "--board", board, *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=120)


COMENTARIO_ANTES_S = 120  # the executor comment may land slightly before the scheduled event


def reason_do_comentario(con, tid, desde):
    """: kanban_schedule sometimes arrives with empty arguments (reason null) and the executor writes
    `OC_RUN=<path> launched ...` only as a comment. Returns that marker text from the newest executor comment created
    at/after the last scheduled event (minus COMENTARIO_ANTES_S), or None. A hold scheduled later never matches."""
    if desde is None:
        return None
    try:
        rows = con.execute("SELECT body FROM task_comments WHERE task_id=? AND author LIKE 'executor-%' "
                           "AND created_at>=? ORDER BY created_at DESC, id DESC", (tid, desde - COMENTARIO_ANTES_S)).fetchall()
    except sqlite3.OperationalError:  # board without task_comments
        return None
    for (body,) in rows:
        m = MARK.search(body or "")
        if m:
            return m.group(0)
    return None


def _iniciado_em(started_json):
    """Start time of one round: started_at field if parseable, else the file mtime."""
    st = ler_json(started_json) or {}
    try:
        from datetime import datetime
        return datetime.fromisoformat(st["started_at"]).timestamp()
    except (KeyError, TypeError, ValueError):
        pass
    try:
        return os.path.getmtime(started_json)
    except OSError:
        return None


def reason_do_started(con, tid, desde):
    """, third fallback (only for a null/empty reason with no executor comment marker): the executor's
    kanban_schedule arrived empty and its retry was refused. Returns `OC_RUN=<worktree>/.oc/<n>` for the newest round
    whose start is at/after the last scheduled event (minus COMENTARIO_ANTES_S), or None."""
    if desde is None:
        return None
    try:
        row = con.execute("SELECT workspace_path FROM tasks WHERE id=?", (tid,)).fetchone()
    except sqlite3.OperationalError:  # board without workspace_path
        return None
    base = os.path.join(row[0], ".oc") if row and row[0] else None
    if not base or not os.path.isdir(base):
        return None
    melhor = None  # (start, n)
    for nome in os.listdir(base):
        if not nome.isdigit():
            continue
        t = _iniciado_em(os.path.join(base, nome, "started.json"))
        if t is not None and t >= desde - COMENTARIO_ANTES_S and (melhor is None or (t, int(nome)) > melhor):
            melhor = (t, int(nome))
    return None if melhor is None else "OC_RUN=" + os.path.join(base, str(melhor[1]))


def tick(board, hermes, dry):
    db = board_db(board)
    if not os.path.isfile(db):
        return []
    con = sqlite3.connect("file:" + db.replace("\\", "/") + "?mode=ro", uri=True)
    try:
        rows = con.execute(
            "SELECT t.id, (SELECT payload FROM task_events e WHERE e.task_id=t.id AND e.kind='scheduled' "
            "ORDER BY e.id DESC LIMIT 1), (SELECT created_at FROM task_events e WHERE e.task_id=t.id "
            "AND e.kind='scheduled' ORDER BY e.id DESC LIMIT 1) FROM tasks t WHERE t.status='scheduled'").fetchall()
        reasons = {}
        for tid, payload, desde in rows:
            reason = (json.loads(payload or "{}") or {}).get("reason") or ""
            if not MARK.search(reason) and not MARK_PRE_REVISAO.search(reason):
                reason = reason_do_comentario(con, tid, desde) or reason
                if not reason:  # null/empty only: a non-empty reason without marker is a deliberate hold
                    reason = reason_do_started(con, tid, desde) or reason
            reasons[tid] = reason
    finally:
        con.close()
    feitos, agora = [], time.time()
    for tid, payload, desde in rows:
        reason = reasons[tid]
        m = MARK.search(reason)
        mp = None if m else MARK_PRE_REVISAO.search(reason)
        if not m and not mp:
            continue  # outro uso de scheduled: nao e deste script
        if m:
            r = decidir(os.path.normpath(m.group(1)), desde or agora, agora)
        else:
            r = decidir_pre_revisao(os.path.normpath(mp.group(1)), desde or agora, agora)
        if r is None:
            continue
        marca, dados = r
        texto = marca + " " + json.dumps(dados, ensure_ascii=False)
        if len(texto.encode("utf-8")) > MAX_COMENTARIO:  # build_worker_context corta comentario em 2 KiB
            dados.pop("warnings", None)
            texto = marca + " " + json.dumps(dados, ensure_ascii=False)
        if len(texto.encode("utf-8")) > MAX_COMENTARIO:
            dados["handoff"] = "TRUNCADO: ler receipt.handoff em " + os.path.join(pasta_rel(dados), "receipt.json")
            texto = marca + " " + json.dumps(dados, ensure_ascii=False)
        if dry:
            feitos.append((tid, marca, "dry-run"))
            continue
        c = cli(hermes, board, "comment", "--author", "retorno_oc", tid, texto)
        if c.returncode != 0:
            # Keep the card scheduled so the next tick can post the receipt before resuming it.
            feitos.append((tid, marca, f"comment={c.returncode} unblock=skipped"))
            continue
        u = cli(hermes, board, "unblock", tid)
        feitos.append((tid, marca, f"comment={c.returncode} unblock={u.returncode} {u.stdout.strip()[:80]} {u.stderr.strip()[:200]}"))
    return feitos


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", action="append", required=True)
    ap.add_argument("--hermes", default="hermes")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    for b in a.board:
        for tid, marca, st in tick(b, a.hermes, a.dry_run):
            print(f"{time.strftime('%H:%M:%S')} {b} {tid} {marca} {st}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
