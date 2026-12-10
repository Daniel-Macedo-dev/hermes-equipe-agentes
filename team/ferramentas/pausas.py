"""Projetos pausados pelo responsavel: fonte unica = equipe/projetos/*.toml.

Um projeto esta pausado quando o toml tem, no topo, `pausado = "<razao>"` (texto nao vazio; a razao aparece nos
monitores). Para retomar, apague a linha. Quem usa: estacionado (PAUSADOS_BOARD), contexto_sessoes (PERFIS_PAUSADOS),
fila_owner, oc_status, lote_host, despertador_lider (e o laco unico retorno_oc). toml ilegivel ou sem o campo conta como ativo; nunca levanta excecao.
"""
import glob
import os
import sys
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I removes the script dir from sys.path
import caminhos  # noqa: E402

PROJETOS_DIR = caminhos.equipe_root() + "/projetos"


def carregar(diretorio=None):
    """[{chave, nome, board, perfil, pausado}] dos projetos pausados, em ordem de nome de arquivo."""
    out = []
    for f in sorted(glob.glob(f"{diretorio or PROJETOS_DIR}/*.toml")):
        try:
            with open(f, "rb") as fh:
                t = tomllib.load(fh)
        except (OSError, ValueError):
            continue
        razao = t.get("pausado")
        if not isinstance(razao, str) or not razao.strip():
            continue
        chave = str(t.get("chave") or os.path.basename(f)[:-5])
        out.append({"chave": chave, "nome": str(t.get("nome") or chave), "board": str(t.get("board") or ""),
                    "perfil": str((t.get("responsavel") or {}).get("perfil") or ""), "pausado": razao.strip()})
    return out


def boards(diretorio=None):
    """{board: razao} dos projetos pausados."""
    return {p["board"]: p["pausado"] for p in carregar(diretorio) if p["board"]}


def perfis(diretorio=None):
    """{perfil do lider: razao} dos projetos pausados."""
    return {p["perfil"]: p["pausado"] for p in carregar(diretorio) if p["perfil"]}


def nomes(diretorio=None):
    """Nomes de exibicao dos projetos pausados, em ordem alfabetica."""
    return sorted(p["nome"] for p in carregar(diretorio))
