"""Leva um pedido do lider ao coordenador da infra, sem o responsável como correio.

Antes, o lider escrevia "bloqueio com voce, coordenador" na propria aba e esperava: o coordenador so
via quando lia a aba .

Canal: a campainha Kanban do despertador_lider.py (provada em), NUNCA digitacao na aba.
Digitar com `orca terminal send` na aba do coordenador misturou o texto com o que a pessoa estava
escrevendo e enviou a mensagem pela metade.
O script cria no board do coordenador (env ORCH_INFRA_BOARD, padrao `infra`) um cartao sem dono "[pedido] <de>: ...", inscreve a sessao
do coordenador (campo "sessao" da aba "Infra — coordenador" no abas.json) em modo wake e conclui o
cartao com o pedido; o notificador do Kanban acorda o coordenador com o texto.

Uso: py -3.12 -I -X utf8 <TEAM_REPO>/ferramentas/avisar_coordenador.py --de lider-projeto-c "texto do pedido"
Saida 0 = entregue ao notificador; 3 = sessao do coordenador nao encontrada; 4 = falha no Kanban.
Nos casos 3/4, registre o pedido no PENDENCIAS.md como [D coordenador]. Depois de avisar, siga com outro item.
"""
import argparse
import glob
import json
import re
import sqlite3
import subprocess
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I removes the script dir from sys.path
import caminhos  # noqa: E402

ABAS = caminhos.abas_json()  # env ORCH_ABAS, default <TEAM_REPO>/estado/abas.json
TITULO = "Infra — coordenador"  # tab renamed "Hermes — coordenador"; perfil "workshop" also matches
BOARD = os.environ.get("ORCH_INFRA_BOARD", "infra")  # board of the coordinator (env ORCH_INFRA_BOARD)
BOARDS = caminhos.hermes_home() + "/kanban/boards"


def hermes(*args):
    r = subprocess.run(["hermes", "kanban", "--board", BOARD, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.returncode, (r.stdout + r.stderr).strip()


def sessao_coordenador():
    abas = json.load(open(ABAS, encoding="utf-8"))["abas"]
    return next((a.get("sessao") for a in abas if a.get("sessao") and (a.get("titulo") == TITULO or a.get("perfil") == "workshop")), None)


def user_id():
    """Mesmo user_id das inscricoes locais existentes; vazio se nao houver."""
    for db in glob.glob(f"{BOARDS}/*/kanban.db"):
        try:
            c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            r = c.execute("select user_id from kanban_notify_subs where platform='local' "
                          "and coalesce(user_id,'')<>'' limit 1").fetchone()
            c.close()
            if r:
                return r[0]
        except sqlite3.Error:
            continue
    return ""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--de", required=True, help="perfil que pede (ex.: lider-projeto-c)")
    ap.add_argument("texto")
    a = ap.parse_args(argv)
    sid = sessao_coordenador()
    if not sid:
        print("avisar_coordenador: sessao do coordenador nao encontrada no abas.json; registre como [D coordenador]")
        return 3
    texto = " ".join(a.texto.split())[:1500]
    rc, out = hermes("create", f"[pedido] {a.de}: {texto[:80]}", "--body",
                     f"Request from {a.de} to the infra coordinator (avisar_coordenador.py). Closed by the script.", "--json")
    m = re.search(r"\bt_[0-9a-f]{8}\b", out)
    if rc or not m:
        print(f"avisar_coordenador: falha ao criar o cartao: {out[:200]}")
        return 4
    tid = m.group(0)
    uid = user_id()
    rc, out = hermes("notify-subscribe", tid, "--platform", "local", "--chat-id", sid,
                     *(["--user-id", uid] if uid else []), "--chat-type", "dm",
                     "--notifier-profile", "workshop", "--delivery-mode", "wake")
    if rc:
        print(f"avisar_coordenador: falha ao inscrever {tid}: {out[:200]}")
        return 4
    resumo = f"PEDIDO de {a.de}: {texto}"
    rc, out = hermes("complete", tid, "--summary", resumo, "--result", resumo)
    if rc:
        print(f"avisar_coordenador: falha ao concluir {tid}: {out[:200]}")
        return 4
    print(f"avisar_coordenador: entregue ({tid} -> {sid[:20]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
