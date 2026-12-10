#!/usr/bin/env python3
"""Entry point of the role/project renderer (public, SIMPLIFIED version).

What it does: reads team/papeis/padrao.toml (role defaults), team/papeis/elenco_padrao.toml (cast) and
team/projetos/<p>.toml (the project), and writes into the three profiles of the project (lider-<p>, executor-<p>, revisor-<p>):
  - the config.yaml leaves: model, delegation, fallback, approvals.deny, plugins, skills.external_dirs (via `hermes config set`)
  - the SOUL.md cast block between `<!-- elenco:inicio -->` and `<!-- elenco:fim -->` (text outside the block is never touched)
A dry run is the default; --diff writes <TEAM_REPO>/estado/render_<date>/<profile>.diff (env RENDER_DIFF_DIR); --aplicar backs the files up first
(<TEAM_REPO>/estado/backup_render/<stamp>/, env RENDER_BACKUP) and --desfazer <stamp> restores them. The real work is in render_papel.py.

Differences from the version we run (kept out on purpose): the per-project skill catalog allow-lists (which skills each role may see,
used to hide the rest with skills.disabled) were specific to our projects. Add yours as sets here if you need that level of control.

Usage:
  python catalogo_por_papel.py --tudo --projeto projeto-a              # dry run, prints the plan
  python catalogo_por_papel.py --tudo --projeto projeto-a --diff       # + writes the diffs
  python catalogo_por_papel.py --tudo --projeto projeto-a --aplicar    # writes (backup first)
  python catalogo_por_papel.py --tudo --desfazer <STAMP>              # restore a backup
Environment: HERMES_HOME (or SONDA_HERMES_HOME for a rehearsal on a copy), ORCH_LAB, ORCH_TEAM (see caminhos.py).
"""
import argparse
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import caminhos  # noqa: E402

H = (os.environ.get("SONDA_HERMES_HOME") or caminhos.hermes_root()).replace("\\", "/")

# Skills every profile of a role is expected to load (the validator checks that each one is visible in the profile).
AUTO_LOAD_LIDER = ["regras-da-equipe", "mapa-lider", "kanban-leader-cycle"]
AUTO_LOAD_EXECUTOR = ["regras-da-equipe", "before-you-code"]
AUTO_LOAD_REVISOR = ["regras-da-equipe", "before-you-code"]


def cfg_path(p):
    return f"{H}/profiles/{p}/config.yaml"


def raizes(p):
    """(local skills folder of the profile, [skills.external_dirs])."""
    t = open(cfg_path(p), encoding="utf-8").read()
    ext = []
    m = re.search(r"^skills:\n((?:[ \t].*\n|\n)*)", t, re.M)
    if m:
        e = re.search(r"external_dirs:\n((?:[ \t]+- .*\n)*)", m.group(1))
        if e:
            ext = [os.path.expanduser(x.strip()[2:].split("#")[0].strip().strip("'\"")) for x in e.group(1).splitlines()]
    return f"{H}/profiles/{p}/skills", ext


def visiveis_caminhos(p, escopo="todas", extra=()):
    """{skill name: SKILL.md} that the profile can see; scope = todas | local (profiles/<p>/skills) | externas."""
    local, ext = raizes(p)
    ext = ext + [d for d in extra if d not in ext]
    dirs = {"todas": [local] + ext, "local": [local], "externas": ext}[escopo]
    out = {}
    for d in dirs:
        for f in glob.glob(f"{d}/**/SKILL.md", recursive=True):
            f = f.replace("\\", "/")
            if "/.archive/" in f or "/.hub/" in f:
                continue
            try:
                n = re.search(r"^name:\s*(\S+)", open(f, encoding="utf-8").read(800), re.M)
            except OSError:
                continue
            out.setdefault((n.group(1) if n else f.split("/")[-2]).strip("'\""), f)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--perfis", default="", help="comma list of profiles (default: the three of --projeto)")
    ap.add_argument("--projeto", help="key of team/projetos/<p>.toml")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--desfazer", nargs="?", const=True, default=False, help="with --tudo and a <YYYYMMDD_HHMM>: restore that backup")
    ap.add_argument("--tudo", action="store_true", help="render everything (dry run without --aplicar)")
    ap.add_argument("--diff", action="store_true")
    ap.add_argument("--campos", default="", help="only these key prefixes (e.g. delegation,SOUL)")
    ap.add_argument("--pausas", action="store_true", help="with --tudo --aplicar: pause cron and drop paused projects from dispatch_profiles")
    a = ap.parse_args(argv)
    if not a.tudo:
        sys.exit("use --tudo (this public version only has the full render)")
    import render_papel
    return render_papel.main_tudo(a)


if __name__ == "__main__":
    sys.exit(main())
