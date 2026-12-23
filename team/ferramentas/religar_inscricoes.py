"""Religa inscricoes abertas de uma sessao local ao sucessor no mesmo perfil.

Uso: py -3.12 -I -X utf8 religar_inscricoes.py --board <b> --perfil lider-<p> --antiga <sessao> [--nova <sessao>] [--seco]
Sem --nova, usa a sessao local mais recente do perfil (diferente da antiga).
Le SQLite em modo somente leitura; confirma todos os destinos antes de remover originais por CLI.
Uma inscricao nova comeca no cursor da CLI; eventos antigos nao sao reexecutados.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I removes the script dir from sys.path
import caminhos  # noqa: E402

H = caminhos.hermes_home()
LOCAL_ID = re.compile(r"local-[0-9a-f]{64}")
TERMINAL = {"done", "archived"}
WORKERS = 6  # one CLI start per card takes seconds; in series both sessions got notices for ~4 minutes


def ro(path):
    conn = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def hermes(board, profile, verb, task, *args):
    command = ["hermes", "-p", profile, "kanban", "--board", board, verb, task, *args]
    try:
        r = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError(f"{task}: {verb} falhou ({type(exc).__name__})") from exc
    if r.returncode:
        raise ValueError(f"{task}: {verb}={r.returncode}: {(r.stdout + r.stderr).strip()}")


def subscriptions(db, chat_id, key=None):
    where = "s.chat_id=?"
    args = (chat_id,)
    if key is not None:
        where += " AND s.task_id=? AND s.platform=? AND s.thread_id=?"
        args += key
    rows = db.execute(f"SELECT s.*, t.status FROM kanban_notify_subs s JOIN tasks t ON t.id=s.task_id "
                      f"WHERE {where} ORDER BY s.task_id, s.platform, s.thread_id", args)
    return {(r["task_id"], r["platform"], r["thread_id"]): r for r in rows}


def cli_key(platform, chat_id, thread):
    # Native CLI infers a thread if omitted. Always supply the exact lane, even root.
    return (f"--platform={platform}", f"--chat-id={chat_id}", f"--thread-id={thread}")


def route_flags(row, profile):
    """Validate and represent the route as native flags, excluding the primary key."""
    task, kind, mode = row["task_id"], row["chat_type"], row["delivery_mode"]
    if row["platform"] != "local" or row["notifier_profile"] != profile:
        raise ValueError(f"{task}: rota fora da sessao local do perfil {profile}")
    if kind not in ("dm", "group", "channel", "thread") or mode not in ("notify", "notify+wake", "wake"):
        raise ValueError(f"{task}: chat_type ou delivery_mode nao reproduzivel")
    if mode != "notify" and (kind != "dm" or row["thread_id"]):
        raise ValueError(f"{task}: wake de sessao local requer DM sem thread")

    raw = row["delivery_metadata"]
    try:
        metadata = {} if raw is None else json.loads(raw)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{task}: delivery_metadata invalido") from exc
    if not isinstance(metadata, dict):
        raise ValueError(f"{task}: delivery_metadata nao e objeto")
    # The notifier restores a missing metadata thread from the row's key.
    if "thread_id" in metadata and metadata["thread_id"] == row["thread_id"]:
        del metadata["thread_id"]
    for name, value in metadata.items():
        if name not in ("chat_type", "parent_chat_id", "guild_id") or not isinstance(value, str) or not value:
            raise ValueError(f"{task}: metadado de rota nao suportado: {name}")
    # Explicit chat_type writes provenance metadata; native inserts already default to DM.
    if metadata.get("chat_type", "dm") != kind:
        raise ValueError(f"{task}: CLI nao reproduz chat_type e metadado de origem")
    fields = {name: row[name] for name in ("user_id", "user_id_alt", "notifier_profile", "delivery_mode")}
    fields.update(metadata)
    return tuple(f"--{name.replace('_', '-')}={value}" for name, value in sorted(fields.items()) if value is not None)


def migrate(db, a, old, new, originals):
    dest = subscriptions(db, new)
    expected = {key: route_flags(row, a.perfil) for key, row in originals.items()}

    def verify(key, rows):
        if key not in rows or route_flags(rows[key], a.perfil) != expected[key]:
            raise ValueError(f"{key[0]}: rota de destino ausente ou diferente")

    for key, original in originals.items():
        if key in dest:
            verify(key, dest)
        # Native CLI may stamp the caller's sender IDs on a new row on that same route.
        elif (not (original["user_id"] or original["user_id_alt"])
              and os.environ.get("HERMES_SESSION_PLATFORM", "").lower() == key[1]
              and os.environ.get("HERMES_SESSION_CHAT_ID") == new
              and os.environ.get("HERMES_SESSION_THREAD_ID", "") == key[2]
              and any(original[name] is not None or os.environ.get(f"HERMES_SESSION_{name.upper()}")
                      for name in ("user_id", "user_id_alt"))):
            raise ValueError(f"{key[0]}: CLI substituiria IDs de usuario pelos da sessao chamadora")

    if a.seco:
        for task, _, thread in originals:
            print(f"  seco {task} thread={thread!r}")
        return len(originals)

    missing = [(key, flags) for key, flags in expected.items() if key not in dest]
    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(lambda item: hermes(a.board, a.perfil, "notify-subscribe", item[0][0],
                                          *cli_key(item[0][1], new, item[0][2]), *item[1]), missing))
    # Check the whole batch, not just the last command's result.
    dest = subscriptions(db, new)
    for key in expected:
        verify(key, dest)

    removed, drop = set(), []
    for key, flags in expected.items():
        task = key[0]
        current = subscriptions(db, old, key).get(key)
        if current is None or current["status"] in TERMINAL:
            continue
        if route_flags(current, a.perfil) != flags:
            raise ValueError(f"{task}: rota original mudou durante a copia")
        verify(key, subscriptions(db, new, key))
        drop.append(key)

    def unsubscribe(key):
        task, platform, thread = key
        try:
            hermes(a.board, a.perfil, "notify-unsubscribe", task, *cli_key(platform, old, thread))
        except ValueError as exc:
            # The native CLI may already have dropped the row (card closed meanwhile): skip, keep going.
            if "no such subscription" not in str(exc):
                raise
            print(f"religar: {task}: old row already gone, skipped")
        removed.add(key)

    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(unsubscribe, drop))

    remaining = subscriptions(db, old)
    dest = subscriptions(db, new)
    for key in expected:
        verify(key, dest)
    return sum(key in removed or row["status"] not in TERMINAL for key, row in remaining.items())


def target_session(profile, old, requested):
    home = Path(H) if profile == "default" else Path(H) / "profiles" / profile
    with closing(ro(home / "state.db")) as db:
        if requested is not None:
            return db.execute("SELECT id FROM sessions WHERE id=? AND source IN ('local','cli')",
                              (requested,)).fetchone()
        return db.execute("SELECT id FROM sessions WHERE id LIKE 'local-%' AND id<>? "
                          "AND source IN ('local','cli') ORDER BY started_at DESC, id DESC LIMIT 1", (old,)).fetchone()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", required=True)
    ap.add_argument("--perfil", required=True)
    ap.add_argument("--antiga", required=True)
    ap.add_argument("--nova")
    ap.add_argument("--seco", action="store_true")
    a = ap.parse_args(argv)
    try:
        if not all(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", name) for name in (a.board, a.perfil)):
            raise ValueError("--board/--perfil invalidos")
        if not re.fullmatch(r"local-[0-9a-f]{1,64}", a.antiga):
            raise ValueError("--antiga deve ser um ID local ou prefixo literal")
        if a.nova is not None and not LOCAL_ID.fullmatch(a.nova):
            raise ValueError("--nova deve ser um ID local completo")
        root = Path(os.environ.get("HERMES_KANBAN_HOME", "").strip() or H).expanduser()
        board_db = root / "kanban.db" if a.board == "default" else root / "kanban" / "boards" / a.board / "kanban.db"
        pin = os.environ.get("HERMES_KANBAN_DB", "").strip()
        if pin and Path(pin).expanduser().resolve() != board_db.resolve():
            raise ValueError("HERMES_KANBAN_DB nao corresponde ao board informado")
        with closing(ro(board_db)) as db:
            old = a.antiga
            if not LOCAL_ID.fullmatch(old):
                ids = db.execute("SELECT DISTINCT chat_id FROM kanban_notify_subs "
                                 "WHERE substr(chat_id,1,length(?))=? LIMIT 2", (old, old)).fetchall()
                if len(ids) != 1 or not LOCAL_ID.fullmatch(ids[0][0]):
                    print("religar: --antiga ambigua ou sem correspondencia; use o ID completo")
                    return 4
                old = ids[0][0]
                print(f"religar: --antiga resolvida para {old}")
            if old == a.nova:
                raise ValueError("--antiga e --nova sao a mesma sessao")
            originals = {key: row for key, row in subscriptions(db, old).items() if row["status"] not in TERMINAL}
            if not originals:
                print("religar: nenhuma inscricao aberta na antiga; restam_na_antiga=0 falhas=0")
                return 0
            target = target_session(a.perfil, old, a.nova)
            if target is None or not LOCAL_ID.fullmatch(target[0]):
                print("religar: sessao local nova nao encontrada no perfil")
                return 3
            new = target[0]
            print(f"religar: {len(originals)} inscricoes abertas de {old[:16]} -> {new[:16]}")
            remaining = migrate(db, a, old, new, originals)
            failures = int(bool(remaining) and not a.seco)
            print(f"religar: nova={new} restam_na_antiga={remaining} falhas={failures}")
            return failures
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"religar: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
