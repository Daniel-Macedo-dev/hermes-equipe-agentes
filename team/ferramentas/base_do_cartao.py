"""The card's branch at its `## BASE` sha, with no blocked/branch/unblock dance (, S1 follow-up (b)).

The dispatcher checks out an existing card branch as it is and creates a missing one from the checkout's HEAD
(hermes_cli/kanban_db_workspace.py:696-699); nothing reads the body's `## BASE`. In S1 the leader pre-created
`wt/<id>` by hand. The leader-profile plugin `base-do-cartao` (reconstruir/estado/patches/p2-compl/base-do-cartao)
calls the three hooks below:

  antes_de_criar  (pre_tool_call kanban_create): a worktree card whose body carries `## BASE ... sha: <sha>` and would
                  land dispatchable is created `initial_status="blocked"`, so no dispatcher tick can claim it before
                  its branch exists;
  depois_de_criar (post_tool_call kanban_create): `git branch <branch> <sha>` in the card's repository (branch =
                  the card's `branch_name`, empty = `wt/<id>`), then unblock the card if antes_de_criar blocked it;
                  on any failure the card stays blocked with a `BASE-BRANCH FAILED` comment (the leader fixes it);
  antes_de_desbloquear (pre_tool_call kanban_unblock): a card that waited blocked (e.g. for its parent's integrated
                  sha, now written in its body) gets the missing branch at that sha; an existing branch that does not
                  contain the BASE sha refuses the unblock with the two shas, before any claim.
Never touches a card without a worktree workspace or without a BASE sha in its body. Board always explicit.
"""
import json
import os
import re
import subprocess

BASE_RE = re.compile(r"^##\s*BASE\s*$(.*?)(?=^##\s|\Z)", re.M | re.S | re.I)
SHA_RE = re.compile(r"\bsha\s*[:=]\s*`?([0-9a-fA-F]{7,40})\b")
DESPACHAVEL = ("", "running", "ready")   # kanban_create initial_status that lets the dispatcher claim it


def sha_da_base(body):
    """The sha of the body's `## BASE` section, or None."""
    m = BASE_RE.search(body or "")
    s = SHA_RE.search(m.group(1)) if m else None
    return s.group(1).lower() if s else None


def git(repo, *a):
    p = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, timeout=60)
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def repo_de(path):
    rc, top, _ = git(path, "rev-parse", "--show-toplevel") if path and os.path.isdir(path) else (1, "", "")
    return top if rc == 0 and top else None


def preparar_ramo(repo, ramo, sha):
    """-> {"ok", "acao": created|exists, "sha"} or {"ok": False, "erro"}. An existing branch must contain `sha`."""
    rc, cheio, err = git(repo, "rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}")
    if rc != 0 or not cheio:
        return {"ok": False, "erro": f"BASE sha {sha} is not a commit in {repo}"}
    rc, ponta, _ = git(repo, "rev-parse", "--verify", "--quiet", f"refs/heads/{ramo}")
    if rc == 0 and ponta:
        if ponta == cheio or git(repo, "merge-base", "--is-ancestor", cheio, ponta)[0] == 0:
            return {"ok": True, "acao": "exists", "sha": cheio, "ponta": ponta}
        return {"ok": False, "erro": f"branch {ramo} exists at {ponta[:12]}, which does not contain BASE {cheio[:12]}"}
    rc, _, err = git(repo, "branch", ramo, cheio)
    if rc != 0:
        return {"ok": False, "erro": f"git branch {ramo} {cheio[:12]} failed: {err[:300]}"}
    return {"ok": True, "acao": "created", "sha": cheio}


def antes_de_criar(args):
    """-> {"initial_status": "blocked"} (the pre_tool_call `modify` partial) or None."""
    a = args or {}
    if a.get("workspace_kind") != "worktree" or a.get("triage") in (True, "true", "1"):
        return None
    if str(a.get("initial_status") or "").strip().lower() not in DESPACHAVEL or not sha_da_base(a.get("body")):
        return None
    return {"initial_status": "blocked"}


def _id_criado(result):
    try:
        r = json.loads(result) if isinstance(result, str) else (result or {})
    except ValueError:
        return None
    return r.get("task_id") if isinstance(r, dict) else None


def depois_de_criar(args, result, kb, conn, bloqueado_por_nos):
    """Create the branch for the card just created; -> a short status dict (for the plugin's trace)."""
    tid, sha = _id_criado(result), sha_da_base((args or {}).get("body"))
    if not tid or not sha or (args or {}).get("workspace_kind") != "worktree":
        return {"pulado": "not a worktree card with a BASE sha"}
    t = kb.get_task(conn, tid)
    ramo = (getattr(t, "branch_name", None) or "").strip() or f"wt/{tid}"
    repo = repo_de(getattr(t, "workspace_path", None) or (args or {}).get("workspace_path"))
    if not repo:   # e.g. a project card with no workspace_path yet: native behaviour, never a card left blocked
        if bloqueado_por_nos:
            kb.unblock_task(conn, tid)
        kb.add_comment(conn, tid, "base-do-cartao", f"BASE-BRANCH skipped: no git repository for the card's "
                       f"workspace; {ramo} will be born from the checkout's HEAD unless it exists at claim")
        return {"ok": False, "pulado": "no repository", "task_id": tid, "ramo": ramo}
    r = preparar_ramo(repo, ramo, sha)
    if not r["ok"]:
        kb.add_comment(conn, tid, "base-do-cartao", f"BASE-BRANCH FAILED: {r['erro']}. The card stays blocked: create "
                       f"`git -C <checkout> branch {ramo} <BASE sha>` and unblock it.")
        return dict(r, task_id=tid, ramo=ramo)
    if bloqueado_por_nos:
        kb.unblock_task(conn, tid)
    kb.add_comment(conn, tid, "base-do-cartao", f"BASE-BRANCH {ramo} {r['acao']} at {r['sha'][:12]} (## BASE)")
    return dict(r, task_id=tid, ramo=ramo, desbloqueado=bool(bloqueado_por_nos))


def antes_de_desbloquear(args, kb, conn):
    """-> a refusal message (pre_tool_call block) or None; creates the missing branch on the way."""
    tid = (args or {}).get("task_id")
    t = kb.get_task(conn, str(tid)) if tid else None
    if t is None or getattr(t, "workspace_kind", None) != "worktree":
        return None
    sha = sha_da_base(getattr(t, "body", None))
    repo = repo_de(getattr(t, "workspace_path", None))
    if not sha or not repo:
        return None
    ramo = (getattr(t, "branch_name", None) or "").strip() or f"wt/{t.id}"
    r = preparar_ramo(repo, ramo, sha)
    if r["ok"]:
        if r["acao"] == "created":
            kb.add_comment(conn, t.id, "base-do-cartao", f"BASE-BRANCH {ramo} created at {r['sha'][:12]} (## BASE)")
        return None
    return f"BASE-BRANCH: {r['erro']}. Fix the branch (or the card's ## BASE) before unblocking {t.id}."
