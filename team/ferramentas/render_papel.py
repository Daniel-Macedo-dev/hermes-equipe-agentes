"""Renderiza a configuracao compartilhada por papel e por projeto (, F_BASE_COMPARTILHADA_ESPEC secoes 1 e 5).

Fonte unica: equipe/papeis/padrao.toml (modelo, esforco, delegacao, fallback, deny, plugins por papel),
equipe/papeis/elenco_padrao.toml (papeis do elenco) e equipe/projetos/<p>.toml (`[perfis.<perfil>.config]`
sobrescreve, `[permissoes].deny` soma, `[[elenco.papel]]`, `[excecao]`). Este modulo e importado por
catalogo_por_papel.py (`--tudo`); as listas BASE_*/DOMINIO/AUTO_LOAD_* continuam la.

Escrita: folhas do config.yaml por `hermes config set` (HERMES_HOME = pasta do perfil; preserva comentarios e CRLF);
bloco de SOUL.md entre `<!-- elenco:inicio -->` e `<!-- elenco:fim -->` (o texto fora do bloco fica intacto).
Antes de escrever, copia config.yaml e SOUL.md para <TEAM_REPO>/estado/backup_render/<STAMP>/<perfil>/ (env RENDER_BACKUP) (fora do
perfil e do git). --desfazer <stamp> restaura e confere por sha256. Sem --aplicar nada e escrito.
So stdlib + tomllib. Sem PyYAML: `ler()` entende o subconjunto de YAML que o Hermes grava (mapas, listas de escalares
e de mapas planos).
"""
import datetime
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import caminhos  # noqa: E402
import catalogo_por_papel as cp  # noqa: E402

EQUIPE = os.path.dirname(HERE)
PAPEIS_DIR = os.path.join(EQUIPE, "papeis")
PROJETOS_DIR = os.path.join(EQUIPE, "projetos")
LAB = os.environ.get("RENDER_LAB", caminhos.lab_root()).replace("\\", "/")
CATEGORIAS = {"architect", "artistry", "capable", "deep", "deep-work", "forensics", "quick", "review", "simple-work",
              "synthesize", "ultrabrain", "unspecified-high", "unspecified-low", "visual-engineering", "writing"}
ESFORCOS = {"low", "medium", "high", "xhigh", "max"}
CLASSES = {"direto", "pin", "cartao", "filho", "revisao"}
OBRIGATORIOS = ("id", "responsabilidade", "artefato", "classe", "perfil", "skills", "rota", "gatilho", "nao_para", "ativo")
LIMITE_SOUL = 1536          # bytes do ELENCO ativo no SOUL do lider (F 1.2: <= 1.5 KB); o esqueleto fixo vem a parte
LIMITE_SKILL = 15 * 1024    # SKILL.md maior que isso: aviso (risco de carga inline)
SOUL_INI, SOUL_FIM = "<!-- elenco:inicio -->", "<!-- elenco:fim -->"
PAPEIS = ("lider", "executor", "revisor")


# ----------------------------------------------------------------------------- leitura do config.yaml
def _recuo(l):
    return len(l) - len(l.lstrip(" "))


def _sem_comentario(s):
    q = None
    for i, ch in enumerate(s):
        if q:
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch == "#" and (i == 0 or s[i - 1] in " \t"):
            return s[:i].rstrip()
    return s.rstrip()


def _escalar(s):
    s = s.strip()
    if s.startswith("[") and s.endswith("]"):
        dentro = s[1:-1].strip()
        return [] if not dentro else [_escalar(x) for x in dentro.split(",")]
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1].replace("''", "'") if s[0] == "'" else s[1:-1].replace('\\"', '"')
    return s


def _util(l):
    return bool(l.strip()) and not l.lstrip().startswith("#")


def _achar(L, caminho):
    """(indice da chave, inicio dos filhos, fim, recuo) da chave aninhada `caminho`, ou None."""
    ini, fim, ind = 0, len(L), -1
    idx = None
    for chave in caminho:
        idx, filho = None, None
        for i in range(ini, fim):
            l = L[i]
            if not _util(l):
                continue
            r = _recuo(l)
            if filho is None:
                filho = r
            if r == filho and not l.lstrip().startswith("- ") and re.match(rf"\s*['\"]?{re.escape(chave)}['\"]?\s*:(\s|$)", l):
                idx = i
                break
        if idx is None:
            return None
        r = _recuo(L[idx])
        ini = idx + 1
        j = ini
        while j < len(L):
            if _util(L[j]) and (_recuo(L[j]) < r or (_recuo(L[j]) == r and not L[j].lstrip().startswith("- "))):
                break
            j += 1
        fim, ind = j, r
    return idx, ini, fim, ind


def ler(texto, caminho):
    """Valor em `caminho` (lista de chaves): str, list[str], list[dict] (itens de mapa plano), dict (mapa) ou None."""
    L = texto.replace("\r\n", "\n").split("\n")
    a = _achar(L, caminho)
    if a is None:
        return None
    idx, ini, fim, _ = a
    resto = _sem_comentario(L[idx].split(":", 1)[1])
    if resto.strip():
        return _escalar(resto)
    filhos = [l for l in L[ini:fim] if _util(l)]
    if not filhos:
        return ""
    if filhos[0].lstrip().startswith("- "):
        base, itens = _recuo(filhos[0]), []
        for l in filhos:
            corpo = _sem_comentario(l.lstrip()[2:]) if _recuo(l) == base and l.lstrip().startswith("- ") else None
            if corpo is not None:
                m = re.match(r"([\w.-]+):(?:\s+(.*))?$", corpo)
                itens.append({m.group(1): _escalar(m.group(2) or "")} if m else _escalar(corpo))
            elif isinstance(itens[-1], dict):
                m = re.match(r"\s*([\w.-]+):(?:\s+(.*))?$", _sem_comentario(l))
                if m:
                    itens[-1][m.group(1)] = _escalar(m.group(2) or "")
        return itens
    return {re.match(r"\s*['\"]?([^'\":]+)", l).group(1): True for l in filhos if _recuo(l) == _recuo(filhos[0])}


def norm(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return [norm(x) for x in v]
    if isinstance(v, dict):
        return {str(k): norm(x) for k, x in v.items()}
    return str(v)


# ----------------------------------------------------------------------------- fontes (toml)
def _toml(caminho):
    return caminhos.carregar_toml(caminho)


def carregar_padrao():
    return _toml(os.path.join(PAPEIS_DIR, "padrao.toml")), _toml(os.path.join(PAPEIS_DIR, "elenco_padrao.toml"))


def projetos():
    """{chave: toml} de projetos/*.toml (o modelo fica em papeis/projeto_modelo.toml)."""
    out = {}
    for f in sorted(os.listdir(PROJETOS_DIR)):
        if f.endswith(".toml") and not f.startswith("_"):
            t = _toml(os.path.join(PROJETOS_DIR, f))
            out[str(t.get("chave") or f[:-5])] = t
    return out


def perfis_do_projeto(t):
    """Perfis que o projeto usa: lider (responsavel), revisor e executor proprios (nao o lider que acumula)."""
    cand = [(t.get("responsavel") or {}).get("perfil"), ((t.get("papeis") or {}).get("revisor") or {}).get("perfil"),
            (t.get("elenco") or {}).get("revisor"), ((t.get("papeis") or {}).get("executor") or {}).get("perfil")]
    out = []
    for p in cand:
        if p and p.split("-", 1)[0] in PAPEIS and p not in out:
            out.append(p)
    return out


def projeto_do_perfil(perfil, todos):
    for chave, t in todos.items():
        if perfil in perfis_do_projeto(t):
            return chave
    return None


def elenco(t, ed):
    """Elenco resolvido: padrao por id + entradas do projeto (a entrada do projeto vence chave a chave)."""
    padroes = {r["id"]: r for r in ed.get("papel", [])}
    return [{**padroes.get(e.get("id"), {}), **e} for e in (t.get("elenco") or {}).get("papel", [])]


# ----------------------------------------------------------------------------- perfil: arquivos e skills
def pasta(perfil, home=None):
    return f"{home or cp.H}/profiles/{perfil}"


def _txt(caminho):
    with open(caminho, encoding="utf-8", newline="") as fh:
        return fh.read()


def dirs_a_acrescentar(perfil, t, pd):
    """Raizes de skills que o render vai acrescentar (`skills.external_dirs+`): contam para a validacao."""
    return [x.replace("\\", "/") for x in config_alvo(perfil, t, pd).get("skills.external_dirs+", [])]


def carregaveis(perfil, cache=None, extra=()):
    """{skill: SKILL.md} que o perfil carrega: catalogo visivel (com as raizes que o render acrescenta) menos skills.disabled."""
    if cache is not None and perfil in cache:
        return cache[perfil]
    cfg = f"{pasta(perfil)}/config.yaml"
    vis = cp.visiveis_caminhos(perfil, extra=extra)
    desab = set(ler(_txt(cfg), ["skills", "disabled"]) or []) if os.path.isfile(cfg) else set()
    out = {n: f for n, f in vis.items() if n not in desab}
    if cache is not None:
        cache[perfil] = out
    return out


def sombras(perfil):
    """Skills em profiles/<p>/skills E numa raiz de skills.external_dirs com SKILL.md DIFERENTE: a local ganha e esconde
    a compartilhada. Copia identica (instalada do hub) nao conta, porque nao muda o que o perfil carrega."""
    if not os.path.isfile(f"{pasta(perfil)}/config.yaml"):
        return []
    local, fora = cp.visiveis_caminhos(perfil, "local"), cp.visiveis_caminhos(perfil, "externas")
    return sorted(n for n in set(local) & set(fora) if sha(local[n]) != sha(fora[n]))


# ----------------------------------------------------------------------------- validacao
def validar_elenco(chave, t, ed, cache=None, pd=None, extras_para=None):
    """(erros, avisos) do elenco do projeto. A carga das skills so e exigida de papel ativo. As raizes que o render
    ainda vai acrescentar (`skills.external_dirs+`) contam para os perfis em `extras_para` (None = todos): a sonda
    passa so os perfis ainda nao renderizados, para medir o que carrega de fato hoje."""
    erros, avisos = [], []
    cache = {} if cache is None else cache
    for e in elenco(t, ed):
        rid = f"{chave}:{e.get('id', '?')}"
        for k in OBRIGATORIOS:
            if k not in e:
                erros.append(f"{rid}: falta a chave `{k}`")
        if e.get("classe") not in CLASSES:
            erros.append(f"{rid}: classe `{e.get('classe')}` fora de {sorted(CLASSES)}")
        if e.get("classe") == "cartao" and not e.get("prefixo"):
            erros.append(f"{rid}: classe cartao exige `prefixo`")
        rota = e.get("rota") or {}
        if rota.get("categoria") != "perfil" and rota.get("categoria") not in CATEGORIAS:
            erros.append(f"{rid}: rota.categoria `{rota.get('categoria')}` nao e categoria OMH nem `perfil`")
        if rota.get("esforco") not in ESFORCOS:
            erros.append(f"{rid}: rota.esforco `{rota.get('esforco')}` fora de {sorted(ESFORCOS)}")
        for k in ("gatilho", "nao_para"):
            if k in e and not str(e[k]).strip():
                erros.append(f"{rid}: `{k}` vazio")
        skills = e.get("skills") or []
        if len(skills) > 3:
            avisos.append(f"{rid}: {len(skills)} skills (referencia 1-3; 4 ou mais pedem uma linha de motivo no cartao)")
        if not e.get("ativo") or not e.get("perfil"):
            continue
        if not os.path.isfile(f"{pasta(e['perfil'])}/config.yaml"):
            erros.append(f"{rid}: perfil `{e['perfil']}` nao existe em {cp.H}")
            continue
        extra = dirs_a_acrescentar(e["perfil"], t, pd or {}) if extras_para is None or e["perfil"] in extras_para else []
        ok = carregaveis(e["perfil"], cache, extra)
        for s in skills:
            if s not in ok:
                erros.append(f"{rid}: skill `{s}` nao carrega no perfil `{e['perfil']}` (ausente ou em skills.disabled)")
            elif os.path.getsize(ok[s]) > LIMITE_SKILL:
                avisos.append(f"{rid}: skill `{s}` tem {os.path.getsize(ok[s]) // 1024} KB (>15 KB, risco de carga inline)")
    return erros, sorted(set(avisos))


def validar_excecao(chave, t, hoje=None):
    ex = t.get("excecao")
    if not ex:
        return []
    ate = str(ex.get("ate") or "")
    if not ex.get("motivo") or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ate):
        return [f"{chave}: [excecao] exige motivo e ate = \"AAAA-MM-DD\""]
    if ate < (hoje or datetime.date.today()).isoformat():
        return [f"{chave}: [excecao] venceu em {ate} ({ex['motivo']})"]
    return []


# ----------------------------------------------------------------------------- plano
def _sufixos(chave):
    m = re.match(r"^(.*?)([+?]*)$", chave)
    return m.group(1), set(m.group(2))


def fluxo_pr_revisor(perfil, t):
    """True when `perfil` is the project's reviewer and the project declares [repositorio].fluxo_integracao = "pr"."""
    if str((t.get("repositorio") or {}).get("fluxo_integracao") or "").strip().lower() != "pr":
        return False
    rev = ((t.get("papeis") or {}).get("revisor") or {}).get("perfil")
    return rev in (None, perfil)


def config_alvo(perfil, t, pd):
    """{chave-com-sufixos: valor}: padrao do papel, sobrescrito por [perfis.<perfil>.config], deny do projeto somado."""
    papel = perfil.split("-", 1)[0]
    alvo = dict((pd.get("papel", {}).get(papel) or {}).get("config", {}))
    explicito = ((t.get("perfis") or {}).get(perfil) or {}).get("config", {})
    mais = []
    if papel == "revisor" and fluxo_pr_revisor(perfil, t): #: the PR flow is a shared default (papeis/padrao.toml [fluxo_pr.revisor.config])
        pr = dict((pd.get("fluxo_pr", {}).get("revisor") or {}).get("config", {}))
        mais = list(pr.pop("approvals.deny+", []))
        ramo = str((t.get("repositorio") or {}).get("ramo_integracao") or "")
        if ramo and ramo not in ("main", "master"):   # the reviewer never pushes the project's integration branch either
            mais += [f"*git* push*origin {ramo}*", f"*git* push*HEAD:{ramo}*", f"*git* push*:refs/heads/{ramo}*"]
        alvo.update(pr)
    alvo.update(explicito)
    sem = alvo.pop("approvals.deny-", None) #: lift entries of the role list for one profile (reviewer push in the PR flow)
    if sem and "approvals.deny" not in explicito:
        alvo["approvals.deny"] = [x for x in alvo.get("approvals.deny", []) if x not in sem]
    extra = (t.get("permissoes") or {}).get("deny")
    if extra and "approvals.deny" not in explicito: # a profile that lists its own approvals.deny replaces the role + project lists
        base = list(alvo.get("approvals.deny", []))
        alvo["approvals.deny"] = base + [x for x in extra if x not in base]
    if mais and "approvals.deny" not in explicito:   # PR-flow fence goes last, so a project fence that already lists it keeps its order
        base = list(alvo.get("approvals.deny", []))
        alvo["approvals.deny"] = base + [x for x in mais if x not in base]
    return alvo


def campos(perfil, t, pd, texto):
    """Lista de {caminho, alvo, atual, mudar, pular} para as folhas do config.yaml do perfil."""
    out = []
    for k, v in sorted(config_alvo(perfil, t, pd).items()):
        caminho, suf = _sufixos(k)
        chaves = caminho.split(".")
        atual = ler(texto, chaves)
        c = {"caminho": caminho, "alvo": v, "atual": atual, "mudar": False, "pular": ""}
        if "?" in suf and len(chaves) > 1 and ler(texto, chaves[:-1]) is None:
            c["pular"] = f"`{'.'.join(chaves[:-1])}` nao existe neste perfil"
        else:
            if "+" in suf and isinstance(atual, list):
                v = list(atual) + [x for x in v if norm(x) not in norm(atual)]
            c["alvo"] = v
            c["mudar"] = norm(v) != norm(atual)
        out.append(c)
    return out


def linha_elenco(e):
    cat = ""
    if e["classe"] == "filho":
        cat = f"[{e['rota']['categoria']}/{e['rota']['esforco']}]"
    elif e["classe"] == "cartao":
        cat = f" {e.get('prefixo')}@{e.get('perfil')}" + (f" {e['forma']}" if e.get("forma") else "")
    sk = ",".join(e.get("skills") or []) or "-"
    return f"- {e['id']}->{e['classe']}{cat}: {sk} | {e['gatilho']} | nao: {e['nao_para']}"


def linhas_ativas(t, ed):
    return "\n".join(linha_elenco(e) for e in elenco(t, ed) if e.get("ativo"))


CADEIAS_OMH = os.path.join(os.path.expanduser("~"), ".omh", "routing", "model-chains.json")


def _modelo_perfil(perfil):
    """'modelo/esforco' do config.yaml do perfil, com o fallback nativo; '' se o perfil nao existe."""
    cfg = f"{pasta(perfil)}/config.yaml"
    if not os.path.isfile(cfg):
        return ""
    tx = _txt(cfg)
    m, ef = ler(tx, ["model", "default"]), ler(tx, ["agent", "reasoning_effort"])
    fb = ler(tx, ["fallback_providers"]) or []
    s = f"{m}/{ef}" if ef else str(m)
    if fb and isinstance(fb[0], dict) and fb[0].get("model"):
        s += f" (fallback {fb[0]['model']})"
    return s


def _cadeia_omh(categoria, cadeias):
    ch = (cadeias.get("categories", cadeias).get(categoria) or {}) if isinstance(cadeias, dict) else {}
    ch = ch.get("chain", ch) if isinstance(ch, dict) else ch
    return ">".join(f"{x.get('model')}/{x.get('reasoning_effort') or x.get('effort')}"
                    for x in (ch if isinstance(ch, list) else []) if isinstance(x, dict))


def linha_modelos(perfil_lider, t, ed, cadeias=None):
    """Modelos reais por tras do elenco ativo (config dos perfis + cadeias OMH das rotas), para o lider nao adivinhar."""
    if cadeias is None:
        try:
            cadeias = json.load(open(CADEIAS_OMH, encoding="utf-8"))
        except (OSError, ValueError):
            cadeias = {}
    partes, vistos = [], set()
    for e in elenco(t, ed):
        if not e.get("ativo"):
            continue
        p = e.get("perfil") or ""
        if e.get("classe") == "filho":
            cat = (e.get("rota") or {}).get("categoria")
            chave = f"rota {cat}"
            if cat and chave not in vistos and _cadeia_omh(cat, cadeias):
                vistos.add(chave); partes.append(f"{chave}={_cadeia_omh(cat, cadeias)}")
        elif p and p != perfil_lider and p not in vistos and _modelo_perfil(p):
            vistos.add(p); partes.append(f"{p}={_modelo_perfil(p)}")
    tx = _txt(f"{pasta(perfil_lider)}/config.yaml") if os.path.isfile(f"{pasta(perfil_lider)}/config.yaml") else ""
    dm, de = ler(tx, ["delegation", "model"]), ler(tx, ["delegation", "reasoning_effort"])
    if dm:
        partes.append(f"delegate_task sem rota={dm}/{de}" if de else f"delegate_task sem rota={dm}")
    return "Modelos (do config real): " + "; ".join(partes) if partes else ""


def bloco_soul(perfil, t, ed):
    papel = perfil.split("-", 1)[0]
    corpo = _txt(os.path.join(PAPEIS_DIR, "soul", f"{papel}.md")).replace("\r\n", "\n").strip()
    if papel == "lider":
        corpo += "\nElenco ativo (id->classe: skills | gatilho | nao para):\n" + linhas_ativas(t, ed)
        lm = linha_modelos(perfil, t, ed)
        if lm:
            corpo += "\n" + lm
    return f"{SOUL_INI}\n{corpo}\n{SOUL_FIM}"


def soul_alvo(texto, bloco):
    """SOUL.md com o bloco entre as marcas (troca ou anexa); o resto do texto fica como esta."""
    nl = "\r\n" if "\r\n" in texto else "\n"
    t = texto.replace("\r\n", "\n")
    novo = re.sub(rf"{re.escape(SOUL_INI)}.*?{re.escape(SOUL_FIM)}", lambda m: bloco, t, count=1, flags=re.S) \
        if SOUL_INI in t else t.rstrip("\n") + "\n\n" + bloco + "\n"
    return novo.replace("\n", nl)


def plano_perfil(perfil, chave, t, pd, ed):
    cfg, soul = f"{pasta(perfil)}/config.yaml", f"{pasta(perfil)}/SOUL.md"
    if not os.path.isfile(cfg):
        return {"perfil": perfil, "projeto": chave, "erros": [f"{perfil}: sem {cfg}"], "campos": [], "soul": None}
    bloco = bloco_soul(perfil, t, ed)
    erros = []
    if perfil.startswith("lider-") and len(linhas_ativas(t, ed).encode("utf-8")) > LIMITE_SOUL:
        erros.append(f"{perfil}: elenco ativo no SOUL com {len(linhas_ativas(t, ed).encode('utf-8'))} bytes (>{LIMITE_SOUL})")
    atual = _txt(soul) if os.path.isfile(soul) else ""
    alvo = soul_alvo(atual, bloco)
    return {"perfil": perfil, "projeto": chave, "erros": erros, "campos": campos(perfil, t, pd, _txt(cfg)),
            "soul": {"arquivo": soul, "atual": atual, "alvo": alvo, "mudar": alvo != atual, "bytes": len(bloco.encode("utf-8"))}}


def pausa_do_projeto(t):
    """Itens da pausa (toml `pausado`) que o host ainda nao cumpre: perfis no kanban.dispatch_profiles e cron nao pausado."""
    if not str(t.get("pausado") or "").strip():
        return []
    if t.get("excecao") and not validar_excecao("x", t):   # [excecao] valida: o desvio e declarado
        return []
    raiz = _txt(f"{cp.H}/config.yaml") if os.path.isfile(f"{cp.H}/config.yaml") else ""
    despacho = ler(raiz, ["kanban", "dispatch_profiles"]) or []
    out = []
    for p in perfis_do_projeto(t):
        if p in despacho:
            out.append({"tipo": "dispatch", "perfil": p})
        jobs = f"{pasta(p)}/cron/jobs.json"
        if os.path.isfile(jobs):
            d = json.loads(_txt(jobs) or "[]")
            for j in (d.get("jobs", []) if isinstance(d, dict) else d):
                if j.get("enabled") and j.get("state") != "paused":
                    out.append({"tipo": "cron", "perfil": p, "id": j.get("id"), "nome": j.get("name")})
    return out


def plano(perfis=None, projeto=None, todos=None, cache=None):
    """Plano completo: {perfis: [plano_perfil], erros, avisos, pausas}. `perfis`/`projeto` escolhem o alcance."""
    pd, ed = carregar_padrao()
    todos = todos if todos is not None else projetos()
    cache = {} if cache is None else cache
    alvos = []   # (perfil, chave)
    if projeto:
        if projeto not in todos:
            raise SystemExit(f"projeto `{projeto}` sem projetos/{projeto}.toml")
        alvos = [(p, projeto) for p in perfis_do_projeto(todos[projeto]) if not perfis or p in perfis]
    for p in perfis or []:
        if not projeto:
            c = projeto_do_perfil(p, todos)
            if not c:
                raise SystemExit(f"perfil `{p}` nao pertence a nenhum projetos/*.toml (use --projeto)")
            alvos.append((p, c))
    erros, avisos, pausas, vistos = [], [], {}, set()
    for _, chave in alvos:
        if chave in vistos:
            continue
        vistos.add(chave)
        e, a = validar_elenco(chave, todos[chave], ed, cache, pd)
        erros += e + validar_excecao(chave, todos[chave])
        avisos += a
        pausas[chave] = pausa_do_projeto(todos[chave])
    ps = [plano_perfil(p, c, todos[c], pd, ed) for p, c in alvos]
    for pp in ps:
        erros += pp["erros"]
    return {"perfis": ps, "erros": erros, "avisos": avisos, "pausas": pausas}


# ----------------------------------------------------------------------------- escrita
def hermes_exe():
    if not caminhos.IS_WIN:   # the official installer puts `hermes` on PATH
        return shutil.which("hermes") or "hermes"
    return os.path.join(caminhos.local_appdata(), "hermes", "hermes-agent", ".hermes", "bin", "hermes.exe")


def config_set(raiz, perfil, caminho, valor):
    """Escreve uma folha com `hermes -p <perfil> config set` sob HERMES_HOME=<raiz> (lista e mapa vao como JSON)."""
    arg = json.dumps(valor, ensure_ascii=False) if isinstance(valor, (list, dict)) else norm(valor)   # bool as true/false: a key whose default is text keeps the word
    r = subprocess.run([hermes_exe(), "-p", perfil, "config", "set", caminho, arg], env={**os.environ, "HERMES_HOME": raiz},
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
                       stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode:
        raise RuntimeError(f"config set {caminho} em {perfil}: rc={r.returncode} {r.stdout[-200:]}{r.stderr[-200:]}")


def aplicar_em(raiz, pp, escritor=None):
    """Aplica o plano do perfil sob a raiz Hermes (config.yaml por config set + SOUL.md). Devolve o que escreveu."""
    escritor = escritor or config_set
    perfil, feitos = pp["perfil"], []
    for c in pp["campos"]:
        if c["mudar"]:
            escritor(raiz, perfil, c["caminho"], c["alvo"])
            feitos.append(c["caminho"])
    s = pp["soul"]
    if s and s["mudar"]:
        with open(f"{raiz}/profiles/{perfil}/SOUL.md", "w", encoding="utf-8", newline="") as fh:
            fh.write(s["alvo"])
        feitos.append("SOUL.md")
    return feitos


def conferir(raiz, pp):
    """Relê o perfil e devolve o que nao bate com o plano (lista vazia = igual)."""
    pasta_perfil = f"{raiz}/profiles/{pp['perfil']}"
    t = _txt(f"{pasta_perfil}/config.yaml")
    dif = [c["caminho"] for c in pp["campos"] if not c["pular"] and norm(ler(t, c["caminho"].split("."))) != norm(c["alvo"])]
    s = pp["soul"]
    if s and _txt(f"{pasta_perfil}/SOUL.md") != s["alvo"]:
        dif.append("SOUL.md")
    return dif


def sha(caminho):
    with open(caminho, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def backup_dir():
    return os.environ.get("RENDER_BACKUP", f"{EQUIPE}/estado/backup_render").replace("\\", "/")


def guardar_backup(perfis, stamp):
    """Copia config.yaml e SOUL.md dos perfis para backup_render/<stamp>/<perfil>/ com manifest sha256."""
    raiz = f"{backup_dir()}/{stamp}"
    for p in perfis:
        os.makedirs(f"{raiz}/{p}", exist_ok=True)
        man = {}
        for nome in ("config.yaml", "SOUL.md"):
            origem = f"{pasta(p)}/{nome}"
            if os.path.isfile(origem):
                shutil.copy2(origem, f"{raiz}/{p}/{nome}")
                man[nome] = sha(origem)
        with open(f"{raiz}/{p}/manifest.json", "w", encoding="utf-8") as fh:
            json.dump(man, fh, indent=1)
    return raiz


def desfazer(stamp, perfis=None):
    """Restaura os arquivos do backup e confere por sha256. Devolve as linhas do relatorio; levanta se divergir."""
    raiz = f"{backup_dir()}/{stamp}"
    if not os.path.isdir(raiz):
        raise SystemExit(f"backup {raiz} nao existe")
    out = []
    for p in sorted(os.listdir(raiz)):
        if perfis and p not in perfis:
            continue
        with open(f"{raiz}/{p}/manifest.json", encoding="utf-8") as fh:
            man = json.load(fh)
        for nome, h in man.items():
            shutil.copy2(f"{raiz}/{p}/{nome}", f"{pasta(p)}/{nome}")
            if sha(f"{pasta(p)}/{nome}") != h:
                raise RuntimeError(f"{p}/{nome}: sha256 depois de restaurar nao bate com o backup")
            out.append(f"{p}/{nome}: restaurado (sha256 {h[:12]})")
    return out


def diffs(plan):
    """{perfil: unified diff} aplicando o plano numa raiz Hermes temporaria (mesmo caminho do --aplicar)."""
    out = {}
    base = os.environ.get("RENDER_TMP") or None
    for pp in plan["perfis"]:
        perfil = pp["perfil"]
        with tempfile.TemporaryDirectory(dir=base, ignore_cleanup_errors=True) as tmp:
            tmp = tmp.replace("\\", "/")
            os.makedirs(f"{tmp}/profiles/{perfil}")
            for nome in ("config.yaml", "SOUL.md"):
                if os.path.isfile(f"{pasta(perfil)}/{nome}"):
                    shutil.copy2(f"{pasta(perfil)}/{nome}", f"{tmp}/profiles/{perfil}/{nome}")
            aplicar_em(tmp, pp)
            partes = []
            for nome in ("config.yaml", "SOUL.md"):
                # fim de linha normalizado so no diff: `hermes config set` de lista regrava o arquivo com LF
                a = _txt(f"{pasta(perfil)}/{nome}").replace("\r\n", "\n").splitlines(keepends=True) if os.path.isfile(f"{pasta(perfil)}/{nome}") else []
                nov = f"{tmp}/profiles/{perfil}/{nome}"
                b = _txt(nov).replace("\r\n", "\n").splitlines(keepends=True) if os.path.isfile(nov) else []
                partes += list(difflib.unified_diff(a, b, f"a/{perfil}/{nome}", f"b/{perfil}/{nome}"))
            out[perfil] = "".join(partes)
    return out


def aplicar_pausas(plan):
    """Pausa o cron ainda ativo dos perfis de projeto pausado e tira os perfis do kanban.dispatch_profiles raiz."""
    feitos, tirar = [], set()
    for itens in plan["pausas"].values():
        for i in itens:
            if i["tipo"] == "cron":
                subprocess.run([hermes_exe(), "-p", i["perfil"], "cron", "pause", i["id"]], check=True,
                               stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
                feitos.append(f"cron {i['perfil']}/{i['nome']} pausado")
            else:
                tirar.add(i["perfil"])
    if tirar:
        atual = ler(_txt(f"{cp.H}/config.yaml"), ["kanban", "dispatch_profiles"]) or []
        config_set(cp.H, "default", "kanban.dispatch_profiles", [p for p in atual if p not in tirar])
        feitos.append("dispatch_profiles sem " + ", ".join(sorted(tirar)))
    return feitos


# ----------------------------------------------------------------------------- CLI
def _mostra(v):
    s = json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else str(v)
    return s if len(s) <= 90 else s[:87] + "..."


def relatorio(plan, filtro=None):
    linhas = []
    for pp in plan["perfis"]:
        mud = [c for c in pp["campos"] if c["mudar"] and (not filtro or any(c["caminho"].startswith(f) for f in filtro))]
        pul = [c for c in pp["campos"] if c["pular"]]
        s = pp["soul"]
        linhas.append(f"{pp['perfil']} ({pp['projeto']}): {len(mud)} folha(s) mudam; SOUL: "
                      f"{'bloco novo/atualizado, ' + str(s['bytes']) + ' B' if s and s['mudar'] else 'igual'}")
        linhas += [f"   {c['caminho']}: {_mostra(c['atual'])} -> {_mostra(c['alvo'])}" for c in mud]
        linhas += [f"   (pulado {c['caminho']}: {c['pular']})" for c in pul]
    for chave, itens in plan["pausas"].items():
        for i in itens:
            linhas.append(f"PAUSA {chave}: {i['tipo']} ainda ativo em {i['perfil']}" + (f" ({i['nome']})" if i.get("nome") else ""))
    linhas += [f"AVISO {a}" for a in plan["avisos"]] + [f"ERRO {e}" for e in plan["erros"]]
    return linhas


def main_tudo(a):
    """`catalogo_por_papel.py --tudo`: dry-run por padrao; --diff, --aplicar, --desfazer <stamp>, --pausas."""
    perfis = [x for x in (a.perfis or "").split(",") if x]
    if isinstance(a.desfazer, str):
        for l in desfazer(a.desfazer, perfis or None):
            print(l)
        return 0
    if not perfis and not a.projeto:
        raise SystemExit("--tudo exige --perfis a,b ou --projeto p")
    filtro = [x for x in (a.campos or "").split(",") if x]
    plan = plano(perfis or None, a.projeto)
    if filtro:
        for pp in plan["perfis"]:
            for c in pp["campos"]:
                if not any(c["caminho"].startswith(f) for f in filtro):
                    c["mudar"] = False
            if "SOUL" not in filtro and pp["soul"]:
                pp["soul"]["mudar"] = False
    print("\n".join(relatorio(plan, filtro)))
    if a.diff:
        d = os.environ.get("RENDER_DIFF_DIR") or f"{EQUIPE}/estado/render_{datetime.date.today():%Y%m%d}"   # env RENDER_DIFF_DIR; keep it out of Git
        os.makedirs(d, exist_ok=True)
        for p, txt in diffs(plan).items():
            open(f"{d}/{p}.diff", "w", encoding="utf-8", newline="").write(txt)
            print(f"diff: {d}/{p}.diff ({txt.count(chr(10))} linhas)")
    if not a.aplicar:
        return 2 if plan["erros"] else 0
    if plan["erros"]:
        print("nada escrito: ha ERRO na validacao")
        return 2
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    print(f"backup: {guardar_backup([pp['perfil'] for pp in plan['perfis']], stamp)}")
    ruim = []
    for pp in plan["perfis"]:
        feitos = aplicar_em(cp.H, pp)
        dif = conferir(cp.H, pp) if not filtro else []
        print(f"{pp['perfil']}: aplicado ({', '.join(feitos) or 'nada a mudar'})" + (f"; DIVERGE {dif}" if dif else ""))
        ruim += dif
    if a.pausas:
        print("; ".join(aplicar_pausas(plan)) or "pausas: nada a fazer")
    if ruim:
        print(f"FALHA: o arquivo relido nao bate com o plano. Desfazer: --tudo --desfazer {stamp}")
        return 1
    print(f"desfazer: catalogo_por_papel.py --tudo --desfazer {stamp}")
    return 0
