#!/usr/bin/env python
"""Onboarding de projeto novo: gera UM arquivo, projetos/<chave>.toml, e imprime os passos nativos do coordenador.

Python 3.12+, so stdlib. Fonte do toml: papeis/projeto_modelo.toml (as linhas `#@ ` sao ativadas, @CHAVE@ etc. trocados);
papeis, modelos, delegacao, fallback e deny vem de papeis/padrao.toml via `catalogo_por_papel.py --tudo`.
Nao gera lancador (use ferramentas/abrir_perfil.cmd), nao instala plugin portao-* e nao cria cron por lider: o laco
unico `retorno-oc` do coordenador le o `board` de projetos/*.toml.

  --dry-run (padrao)   valida o nome, confere colisoes (so leitura), IMPRIME o toml e os passos. Nao grava nem executa.
  --write-clone DIR    grava projetos/<chave>.toml SOMENTE no clone indicado (nunca no nucleo real; 'x': nao sobrescreve).

A conferencia de colisao consulta o Hermes so com `hermes profile list` e `hermes kanban boards list` (CONSULTAS);
sem ela o script recusa (falha fechada); para teste/ensaio use --perfis-de/--boards-de com a saida salva.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

sys.dont_write_bytecode = True

EQUIPE_REAL = Path(__file__).resolve().parents[1]   # o clone/worktree em que este arquivo vive
PROTEGIDOS: tuple = ()   # paths that --write-clone must never touch (for example your live team folder)
MODELO = 'papeis/projeto_modelo.toml'
CONSULTAS = {('profile', 'list'), ('kanban', 'boards', 'list')}  # unica leitura permitida ao Hermes
RESERVADOS = frozenset({'default', 'workshop', 'oficina', 'lider', 'revisor', 'executor', 'codex', 'kanban',
                        'hermes', 'profiles', 'current', 'root', 'orca'})
NOME_CHAVE = re.compile(r'^[a-z][a-z0-9]*(-[a-z0-9]+)*$')
NOME_EXIBIDO = re.compile(r'^\w[\w .()-]{0,59}$')
CAMINHO_ABS = re.compile(r'^(?:[A-Za-z]:[/\\]|/|~/|<[A-Z_]+>/)[^\x00-\x1f"%&^|]*$')   # absolute, ~/ or a <PLACEHOLDER>/ prefix
PERFIL_VALIDO = re.compile(r'^[a-z0-9][a-z0-9_-]*$')
EXTERNAL_DIRS_BASE = (  # igual aos lideres projeto-a/projeto-b
    '{local}/skills-compartilhadas', '{home}/.omh/skills', '<TEAM_REPO>/skills-base')


class ErroOnboarding(Exception):
    """Recusa com motivo; o script sai com codigo 2 sem gravar nada."""


@dataclass(frozen=True)
class Projeto:
    chave: str
    nome: str
    tracker: str
    checkout: str
    revisor: str
    raiz_hermes: str  # C:/.../hermes (raiz real; so usada para montar texto)
    equipe: Path

    @property
    def lider(self) -> str:
        return f'lider-{self.chave}'

    @property
    def executor(self) -> str:
        return f'executor-{self.chave}'

    @property
    def aba(self) -> str:
        return f'Hermes — {self.nome}'

    @property
    def revisor_novo(self) -> bool:
        return self.revisor == f'revisor-{self.chave}'


# ----------------------------------------------------------------------------- validacao

def validar_nome(chave: str) -> str:
    if not isinstance(chave, str) or not NOME_CHAVE.fullmatch(chave) or not 2 <= len(chave) <= 24:
        raise ErroOnboarding(f'nome invalido: {chave!r} (minusculas, digitos e hifen simples; '
                             'comeca por letra; 2 a 24 caracteres)')
    if chave in RESERVADOS:
        raise ErroOnboarding(f'nome reservado: {chave!r}')
    return chave


def validar_texto(valor: str, rotulo: str, padrao: re.Pattern) -> str:
    if not isinstance(valor, str) or not padrao.fullmatch(valor):
        raise ErroOnboarding(f'{rotulo} invalido: {valor!r}')
    return valor


def raiz_hermes_padrao() -> str:
    home = os.environ.get('HERMES_HOME')
    return (Path(home) if home else Path.home() / '.hermes').as_posix()


def construir_projeto(args: argparse.Namespace, equipe: Path) -> Projeto:
    chave = validar_nome(args.projeto)
    nome = validar_texto(args.nome or chave.capitalize(), 'nome exibido', NOME_EXIBIDO)
    tracker = validar_texto(args.tracker or chave.upper(), 'prefixo tracker', re.compile(r'^[A-Za-z0-9_-]{1,24}$'))
    checkout = validar_texto(args.checkout or f'<PROJECTS_ROOT>/{chave}',
                             'checkout', CAMINHO_ABS).replace('\\', '/')
    revisor = validar_texto(args.revisor or f'revisor-{chave}', 'revisor', PERFIL_VALIDO)
    raiz = validar_texto(args.hermes_root or raiz_hermes_padrao(), 'hermes-root', CAMINHO_ABS)
    if revisor.startswith(('lider-', 'executor-')):
        raise ErroOnboarding('o revisor nao pode ser lider nem executor (mesma familia e papel)')
    return Projeto(chave, nome, tracker, checkout, revisor, raiz.replace('\\', '/'), equipe)


# ----------------------------------------------------------------------------- leitura nativa

def consultar_hermes(exe: str, argv: tuple[str, ...], timeout: int = 300) -> str:
    """Executa SÓ as consultas de CONSULTAS. A primeira chamada do dia pode levar > 1 min."""
    if tuple(argv) not in CONSULTAS:
        raise ErroOnboarding(f'comando fora da lista de leitura: {argv!r}')
    try:
        done = subprocess.run([exe, *argv], capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL,
                              encoding='utf-8', errors='replace', check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ErroOnboarding(f'não consegui consultar `hermes {" ".join(argv)}` ({type(exc).__name__}); '
                             'recusado: sem a consulta não há como garantir ausência de colisão') from exc
    if done.returncode != 0:
        raise ErroOnboarding(f'`hermes {" ".join(argv)}` saiu com {done.returncode}; recusado')
    return done.stdout


def _tabela(texto: str, cabecalho: str, nome: str) -> set[str]:
    """Primeira coluna das linhas após o cabeçalho, até a primeira linha em branco."""
    achou, nomes = False, set()
    for linha in texto.replace('\r', '').split('\n'):
        if not achou:
            achou = linha.strip().lower().startswith(cabecalho)
            continue
        if not linha.strip():
            break
        if set(linha.strip()) <= set('─-═ '):
            continue
        token = re.sub(r'^[^\w]+', '', linha.strip()).split()
        if token and re.fullmatch(r'[\w.-]+', token[0]):
            nomes.add(token[0])
    if not achou or not nomes:
        raise ErroOnboarding(f'saída de {nome} não reconhecida (cabeçalho {cabecalho!r} ausente); recusado')
    return nomes


def ler_perfis(texto: str) -> set[str]:
    return _tabela(texto, 'profile', '`hermes profile list`')


def ler_boards(texto: str) -> set[str]:
    return _tabela(texto, 'slug', '`hermes kanban boards list`')


def achar_hermes(args: argparse.Namespace) -> str:
    if args.hermes_exe:
        return args.hermes_exe
    import shutil
    exe = shutil.which('hermes')
    if exe:
        return exe
    return 'hermes'   # from PATH (override with --hermes-exe)


def existentes(args: argparse.Namespace, consultar=consultar_hermes) -> tuple[set[str], set[str]]:
    if args.perfis_de:
        perfis = ler_perfis(Path(args.perfis_de).read_text(encoding='utf-8', errors='replace'))
    else:
        perfis = ler_perfis(consultar(achar_hermes(args), ('profile', 'list')))
    if args.boards_de:
        boards = ler_boards(Path(args.boards_de).read_text(encoding='utf-8', errors='replace'))
    else:
        boards = ler_boards(consultar(achar_hermes(args), ('kanban', 'boards', 'list')))
    return perfis, boards


def colisoes(p: Projeto, perfis: set[str], boards: set[str], equipe: Path) -> list[str]:
    achados = []
    novos = [p.lider] + ([p.revisor] if p.revisor_novo else [])
    for perfil in (*novos, p.chave):
        if perfil in perfis:
            achados.append(f'perfil já existe: {perfil}')
    if not p.revisor_novo and p.revisor not in perfis:
        achados.append(f'revisor informado não existe: {p.revisor} (perfis: {", ".join(sorted(perfis))})')
    if p.chave in boards:
        achados.append(f'board já existe: {p.chave}')
    projetos = equipe / 'projetos'
    if (projetos / f'{p.chave}.toml').exists():
        achados.append(f'cadastro já existe: projetos/{p.chave}.toml')
    if (equipe / p.lancador_rel).exists():
        achados.append(f'lançador já existe: {p.lancador_rel}')
    for toml in sorted(projetos.glob('*.toml')) if projetos.is_dir() else []:
        try:
            dados = tomllib.loads(toml.read_text(encoding='utf-8'))
        except (OSError, tomllib.TOMLDecodeError):
            continue
        usados = {dados.get('chave'), dados.get('board'), dados.get('responsavel', {}).get('perfil')}
        if usados & {p.chave, p.lider}:
            achados.append(f'{toml.name} já usa chave/board/perfil {p.chave}/{p.lider}')
    return achados


def colisoes(p: Projeto, perfis: set[str], boards: set[str], equipe: Path) -> list[str]:
    achados = []
    novos = [p.lider, p.executor] + ([p.revisor] if p.revisor_novo else [])
    for perfil in (*novos, p.chave):
        if perfil in perfis:
            achados.append(f'perfil ja existe: {perfil}')
    if not p.revisor_novo and p.revisor not in perfis:
        achados.append(f'revisor informado nao existe: {p.revisor} (perfis: {", ".join(sorted(perfis))})')
    if p.chave in boards:
        achados.append(f'board ja existe: {p.chave}')
    projetos = equipe / 'projetos'
    if (projetos / f'{p.chave}.toml').exists():
        achados.append(f'cadastro ja existe: projetos/{p.chave}.toml')
    for toml in sorted(projetos.glob('*.toml')) if projetos.is_dir() else []:
        try:
            dados = tomllib.loads(toml.read_text(encoding='utf-8'))
        except (OSError, tomllib.TOMLDecodeError):
            continue
        usados = {dados.get('chave'), dados.get('board'), dados.get('responsavel', {}).get('perfil')}
        if usados & {p.chave, p.lider}:
            achados.append(f'{toml.name} ja usa chave/board/perfil {p.chave}/{p.lider}')
    return achados


# ----------------------------------------------------------------------------- geracao

def gerar_toml(p: Projeto) -> str:
    """papeis/projeto_modelo.toml com as linhas `#@ ` ativadas e os @MARCADORES@ trocados."""
    modelo = p.equipe / MODELO
    try:
        texto = modelo.read_text(encoding='utf-8')
    except OSError as exc:
        raise ErroOnboarding(f'modelo ilegivel: {modelo} ({type(exc).__name__})') from exc
    troca = {'@CHAVE@': p.chave, '@NOME@': p.nome, '@TRACKER@': p.tracker, '@LIDER@': p.lider,
             '@EXECUTOR@': p.executor, '@REVISOR@': p.revisor, '@CHECKOUT@': p.checkout, '@ABA@': p.aba,
             '@STAGING@': f'<PROJECTS_ROOT>/_staging/{p.chave}'}
    saida = []
    for linha in texto.replace('\r\n', '\n').split('\n'):
        if linha.startswith('#@ '):
            linha = linha[3:]
        for k, v in troca.items():
            linha = linha.replace(k, v.replace('\\', '\\\\').replace('"', '\\"'))
        saida.append(linha)
    texto = '\n'.join(saida)
    try:
        dados = tomllib.loads(texto)
    except tomllib.TOMLDecodeError as exc:
        raise ErroOnboarding(f'o toml gerado nao le: {exc}') from exc
    if dados.get('chave') != p.chave or dados.get('board') != p.chave:
        raise ErroOnboarding('toml gerado sem `chave`/`board` do projeto')
    return texto


@dataclass(frozen=True)
class Passo:
    id: str
    dono: str       # Coordenador | responsavel
    titulo: str
    comandos: tuple[str, ...]
    readback: tuple[str, ...]


def passos(p: Projeto, clone: str = '<clone>') -> list[Passo]:
    r, c, ch = p.raiz_hermes, p.chave, p.checkout
    real = '<TEAM_REPO>'
    py = 'python -I -B'
    ext = '[' + ', '.join(f'"{d.format(local=r, home=Path.home().as_posix())}"' for d in EXTERNAL_DIRS_BASE) + ']'
    perfis = [p.lider, p.executor] + ([p.revisor] if p.revisor_novo else [])
    criar = tuple(f'hermes profile create {x} --no-alias --description "{x.split("-")[0].capitalize()} do projeto {p.nome}"'
                  for x in perfis)
    return [
        Passo('P00', 'responsavel', 'Aprovar nome, checkout e revisor',
              (f'{py} {real}/ferramentas/onboarding.py --dry-run {c} --nome "{p.nome}" --checkout {ch}',),
              ('exit 0; "colisoes: nenhuma"; toml impresso',)),
        Passo('P01', 'Coordenador', 'Cadastro: gravar no clone, revisar, commitar',
              (f'{py} <clone>/ferramentas/onboarding.py --write-clone {clone} {c} --nome "{p.nome}" --checkout {ch}',
               f'git -C {clone} add projetos/{c}.toml && git -C {clone} commit -m "Register the {c} project"'),
              ('git status clean; the new toml is the only change',)),
        Passo('P02', 'Coordenador', 'Checkout git local (pule se o repositorio ja existe)',
              (f'git init -b main {ch}',), (f'git -C {ch} status --short --branch',)),
        Passo('P03', 'Coordenador', 'Perfis (so o coordenador; cria no root real)',
              criar, ('hermes profile list   # perfis listados',)),
        Passo('P04', 'Coordenador', 'Base: external_dirs e omh_home do lider (executor so external_dirs)',
              (f'hermes -p {p.lider} config set skills.external_dirs \'{ext}\'',
               f'hermes -p {p.executor} config set skills.external_dirs \'{ext}\'',
               f'hermes -p {p.lider} config set plugins.entries.omh.settings.omh_home {r}/profiles/{p.lider}/omh_home'),
              (f'hermes -p {p.lider} config get skills.external_dirs   # 3 entradas, a ultima = equipe/skills-base',)),
        Passo('P05', 'Coordenador', 'Board proprio (o guard do Kanban recusa filho; sem --switch)',
              (f'hermes kanban boards create {c} --name "{p.nome}" --description "Board do {p.lider}"',),
              ('hermes kanban boards list   # board listado',)),
        Passo('P06', 'Coordenador', 'Render do papel e do elenco: dry-run, diff, depois aplicar (backup datado)',
              (f'{py} {real}/ferramentas/catalogo_por_papel.py --tudo --projeto {c} --diff',
               f'{py} {real}/ferramentas/catalogo_por_papel.py --perfis {",".join(perfis)} --aplicar   # skills.disabled do catalogo',
               f'{py} {real}/ferramentas/catalogo_por_papel.py --tudo --projeto {c} --aplicar'),
              ('0 ERRO na validacao do elenco; "desfazer: ... --desfazer <stamp>" impresso',)),
        Passo('P07', 'Coordenador', 'Registrar o checkout no Orca',
              (f'orca repo add --path {ch}', f'orca worktree set --worktree "path:{ch}" --display-name "{p.nome}"'),
              ('orca repo list   # projeto listado',)),
        Passo('P08', 'responsavel', 'Aba do lider no Orca (abre a 1a sessao real; usa modelo)',
              (f'orca terminal create --worktree "path:{ch}" --title "{p.aba}" --shell cmd.exe '
               f'--command "\\"{real}/ferramentas/abrir_perfil.cmd\\" {p.lider} {c} chat -c \\"Lider - {p.nome}\\" --create-if-missing" --json',),
              (f'the tab "{p.aba}" is open',)),
        Passo('P09', 'Coordenador', 'Nada a instalar para o retorno do OpenCode: sem plugin portao-*, sem cron retorno-oc por lider',
              (f'# o job unico `retorno-oc` do workshop le `board = "{c}"` de projetos/{c}.toml e pula os pausados',),
              ('apos o 1o cartao: hermes kanban --board ' + c + ' notify-list <id> --json   # notifier_profile = ' + p.lider,)),
    ]


def formatar_passos(lista: list[Passo]) -> str:
    saida = []
    for s in lista:
        saida.append(f'\n[{s.id}] dono: {s.dono}\n  {s.titulo}')
        saida.extend(f'  $ {cmd}' for cmd in s.comandos)
        saida.extend(f'  readback: {rb}' for rb in s.readback)
    return '\n'.join(saida) + '\n'


# ----------------------------------------------------------------------------- escrita no clone

def verificar_clone(destino: Path) -> Path:
    alvo = destino.resolve()
    for protegido in PROTEGIDOS:
        raiz = protegido.resolve()
        if alvo == raiz or raiz in alvo.parents:
            raise ErroOnboarding(f'recusado: {destino} esta em area protegida ({protegido})')
    if not (alvo / '.git').exists():
        raise ErroOnboarding(f'recusado: {destino} nao e um clone git (sem .git)')
    for rel in ('projetos', MODELO):
        if not (alvo / rel).exists():
            raise ErroOnboarding(f'recusado: {destino} nao parece o clone do nucleo (falta {rel})')
    return alvo


def gravar_novo(raiz: Path, rel: str, dados: bytes) -> Path:
    destino = (raiz / rel).resolve()
    if raiz not in destino.parents:
        raise ErroOnboarding(f'recusado: {rel} sai do clone')
    destino.parent.mkdir(parents=True, exist_ok=True)
    with open(destino, 'xb') as arquivo:  # 'x': nunca sobrescreve
        arquivo.write(dados)
    return destino


# ----------------------------------------------------------------------------- CLI

def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog='onboarding.py', description=__doc__.split('\n\n')[0])
    ap.add_argument('projeto', help='chave do projeto novo (ex.: gama)')
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument('--dry-run', action='store_true', help='padrao: gera e imprime; nao grava nem executa')
    modo.add_argument('--write-clone', metavar='DIR', help='grava o toml so neste clone do nucleo')
    ap.add_argument('--nome', help='nome exibido (padrao: chave capitalizada); vira o nome da aba "Hermes — <nome>"')
    ap.add_argument('--tracker', help='prefixo tracker (padrao: chave em maiusculas)')
    ap.add_argument('--checkout', help='checkout git do projeto (padrao: <PROJECTS_ROOT>/<chave>)')
    ap.add_argument('--revisor', help='perfil revisor (padrao: revisor-<chave>, a criar; ou um existente)')
    ap.add_argument('--equipe', type=Path, default=EQUIPE_REAL,
                    help='nucleo lido como modelo/colisao no --dry-run (somente leitura; padrao: este)')
    ap.add_argument('--hermes-root', help='raiz do Hermes (padrao: %%LOCALAPPDATA%%/hermes)')
    ap.add_argument('--hermes-exe', help='caminho do hermes (padrao: o do PATH)')
    ap.add_argument('--perfis-de', help='arquivo com a saida salva de `hermes profile list`')
    ap.add_argument('--boards-de', help='arquivo com a saida salva de `hermes kanban boards list`')
    return ap


def main(argv=None, consultar=consultar_hermes, saida=sys.stdout) -> int:
    args = parser().parse_args(argv)
    escrever = args.write_clone is not None

    def imprimir(texto=''):
        print(texto, file=saida)

    try:
        equipe = verificar_clone(Path(args.write_clone)) if escrever else args.equipe
        p = construir_projeto(args, equipe)
        perfis, boards = existentes(args, consultar)
        achados = colisoes(p, perfis, boards, equipe)
        if achados:
            raise ErroOnboarding('colisoes:\n  - ' + '\n  - '.join(achados))
        toml = gerar_toml(p)
        if escrever:
            gravar_novo(equipe.resolve(), f'projetos/{p.chave}.toml', toml.encode('utf-8'))
    except ErroOnboarding as exc:
        print(f'RECUSADO: {exc}', file=sys.stderr)
        return 2
    imprimir(f'{"GRAVADO em " + str(equipe) if escrever else "DRY-RUN: nada foi gravado nem executado"} (projeto {p.chave})')
    imprimir('colisoes: nenhuma')
    imprimir(f'--- projetos/{p.chave}.toml ---')
    imprimir(toml)
    imprimir(formatar_passos(passos(p, str(equipe))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
