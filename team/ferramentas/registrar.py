"""Acrescenta uma linha datada no FIM de uma nota de registro do cofre, sem ler a nota (U-CONTEXTO item 9).

Uso: py -3.12 -I -X utf8 <TEAM_REPO>/ferramentas/registrar.py [--nota <caminho>] "<texto>"
Sem --nota: <VAULT_ROOT>/InfraestruturaAgentes/Registro.md. Grava "- **dd/mm HHhMM:** <texto>" (hora local)
com uma linha vazia antes, como os itens atuais. Lê só o último byte, para não colar na linha anterior.
Nota inexistente ou texto vazio: sai com 2 e não grava nada.
"""
import argparse, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I removes the script dir from sys.path
import caminhos  # noqa: E402

PADRAO = caminhos.lab_root() + "/docs/InfraestruturaAgentes/Registro.md"


def linha(texto, agora=None):
    t = time.localtime(agora)
    return f"- **{t.tm_mday:02d}/{t.tm_mon:02d} {t.tm_hour:02d}h{t.tm_min:02d}:** {' '.join(texto.split())}\n"


def registrar(nota, texto, agora=None):
    if not texto.strip():
        raise ValueError("texto vazio")
    if not os.path.isfile(nota):
        raise FileNotFoundError(nota)
    with open(nota, "rb") as f:
        f.seek(0, 2)
        n = f.tell()
        ultimo = b""
        if n:
            f.seek(n - 1)
            ultimo = f.read(1)
    sep = "" if n == 0 else ("\n" if ultimo == b"\n" else "\n\n")
    with open(nota, "a", encoding="utf-8", newline="\n") as f:
        f.write(sep + linha(texto, agora))
    return os.path.getsize(nota)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--nota", default=PADRAO)
    ap.add_argument("texto")
    a = ap.parse_args(argv)
    try:
        total = registrar(a.nota, a.texto)
    except (ValueError, FileNotFoundError) as e:
        print(f"registrar: não gravei ({e})", file=sys.stderr)
        return 2
    print(f"ok {a.nota} {total} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
