"""Coordinator -> profile session message through a completed Kanban card with a wake subscription.

Merges resposta_lider.py and fechar_resposta.py. Steps: create -> subscribe (wake) -> complete, each one checked
on kanban.db (mode=ro) before it runs, so `--retomar <t_id>` finishes a half-delivered card without repeating a step.
Usage: py -3.12 -I -X utf8 avisar_sessao.py --para lider-projeto-c "<title>" "<text in English>"
       py -3.12 -I -X utf8 avisar_sessao.py --para lider-projeto-c --retomar t_xxxxxxxx
Exit 0 = delivered to the notifier; 3 = target session not found; 4 = Kanban failure (stdout says which step).
"""
import argparse, glob, json, os, re, sqlite3, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caminhos  # noqa: E402

ABAS = caminhos.abas_json()  # env ORCH_ABAS, default <TEAM_REPO>/estado/abas.json
BOARD = os.environ.get("ORCH_INFRA_BOARD", "infra")  # board of the coordinator (env ORCH_INFRA_BOARD)


def hermes(*args):
    r = subprocess.run(["hermes", "kanban", "--board", BOARD, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def ro(db):
    return sqlite3.connect(f"file:{db}?mode=ro", uri=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--para", required=True)
    ap.add_argument("--retomar")
    ap.add_argument("titulo", nargs="?")
    ap.add_argument("texto", nargs="?")
    a = ap.parse_args(argv)
    with open(ABAS, encoding="utf-8") as f:
        abas = json.load(f)["abas"]
    sid = next((x["sessao"] for x in abas if x.get("perfil") == a.para and x.get("sessao")), None)
    if not sid:
        print(f"no session for {a.para} in abas.json"); return 3
    boards = caminhos.kanban_boards()
    uid = None
    for db in glob.glob(os.path.join(boards, "*", "kanban.db")):
        c = ro(db)
        try:
            row = c.execute("select user_id from kanban_notify_subs where platform='local' and chat_id=? "
                            "and user_id is not null limit 1", (sid,)).fetchone()
        except sqlite3.Error:
            continue  # a board without the notify table cannot hold the uid
        finally:
            c.close()
        if row:
            uid = row[0]; break
    kdb = os.path.join(boards, BOARD, "kanban.db")
    tid = a.retomar
    if not tid:
        if not (a.titulo and a.texto):
            ap.error("title and text are required without --retomar")
        rc, out = hermes("create", f"[resposta] coordinator -> {a.para}: {a.titulo[:80]}", "--body", a.texto, "--json")
        m = re.search(r"\bt_[0-9a-f]{8}\b", out)
        if rc or not m:
            print(f"create failed: {out[:300]}"); return 4
        tid = m.group(0)
    c = ro(kdb)
    row = c.execute("select status, body from tasks where id=?", (tid,)).fetchone()
    if not row:
        print(f"{tid}: not found on board {BOARD}"); return 4
    status, body = row
    subs = c.execute("select count(*) from kanban_notify_subs where task_id=? and chat_id=?", (tid, sid)).fetchone()[0]
    c.close()
    if not subs:
        rc, out = hermes("notify-subscribe", tid, "--platform", "local", "--chat-id", sid,
                         *(["--user-id", uid] if uid else []), "--chat-type", "dm",
                         "--notifier-profile", a.para, "--delivery-mode", "wake")
        if rc:
            print(f"{tid}: subscribe failed: {out[:300]}"); return 4
    if status != "done":
        texto = a.texto or body or ""
        rc, out = hermes("complete", tid, "--summary", texto[:1500], "--result", texto[:1500])
        if rc:
            print(f"{tid}: complete failed: {out[:300]}"); return 4
    print(f"delivered {tid} -> {sid[:20]} (uid={'yes' if uid else 'no'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
