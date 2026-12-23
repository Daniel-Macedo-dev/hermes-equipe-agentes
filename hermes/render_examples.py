#!/usr/bin/env python3
"""Render the example profile sets (projeto-a, projeto-b) from hermes/templates/ into hermes/profiles/.

This is the SIMPLE, literal renderer: it only substitutes placeholders. The real pipeline of the team
(team/ferramentas/render_papel.py) does the same job from the TOML registry and writes leaves with
`hermes config set`, but you do not need it to start: copy the rendered folder of one profile into
<HERMES_HOME>/profiles/<name>/ and replace the <PLACEHOLDERS> that are left (paths, language).

Usage:  python hermes/render_examples.py            (stdlib only, Python 3.9+)
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, "templates")
OUT = os.path.join(HERE, "profiles")

PROJECTS = [
    {
        "PROJECT": "projeto-a",
        "PROJECT_NAME": "Project A",
        "BOARD": "projeto-a",
        "REPO_PATH": "<PROJECTS_ROOT>/projeto-a",
        "REVIEWER_MODEL": "gpt-6.3-astra",
        "DELEGATION_MODEL": "claude-sonnet-5-6",
        "PROJECT_SPECIFIC_FENCES": "",
    },
    {
        "PROJECT": "projeto-b",
        "PROJECT_NAME": "Project B",
        "BOARD": "projeto-b",
        "REPO_PATH": "<PROJECTS_ROOT>/projeto-b",
        "REVIEWER_MODEL": "gpt-6.3-astra",
        "DELEGATION_MODEL": "claude-sonnet-5-6",
        # Example of a project-specific fence: a project that owns a real local database or service.
        "PROJECT_SPECIFIC_FENCES": (
            "- Project B keeps a real local database (the project's `projeto-b-db` container): never `docker compose up/start/run/down`,\n"
            "  never touch that container or its port. Use an isolated test database only, as in `projetos/projeto-b.toml [validacao].banco`."
        ),
    },
]

ROLES = {"lider": "lider", "executor": "executor", "revisor": "revisor"}


def fill(text, values):
    for k, v in values.items():
        text = text.replace("<" + k + ">", v)
    return text


def main():
    n = 0
    for p in PROJECTS:
        for role in ROLES:
            name = f"{role}-{p['PROJECT']}"
            d = os.path.join(OUT, name)
            os.makedirs(d, exist_ok=True)
            for src, dst in ((f"{role}.config.yaml", "config.yaml"), (f"SOUL.{role}.md", "SOUL.md")):
                with open(os.path.join(TPL, src), encoding="utf-8") as f:
                    text = f.read()
                text = fill(text, p)
                with open(os.path.join(d, dst), "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
                n += 1
    print("rendered", n, "files into", OUT)


if __name__ == "__main__":
    main()
