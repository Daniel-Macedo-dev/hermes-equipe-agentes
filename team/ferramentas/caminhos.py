"""Where things live: one resolver for every tool of the team folder (stdlib only, no side effects).

The original of this module (ours) had Windows-specific workarounds for a redirected LOCALAPPDATA. This public version keeps
only the interface the other tools use, driven by environment variables so it works on Windows, Linux and macOS:

  ORCH_LAB        folder that holds the team repo, the vaults and the exports (default: parent of the repo root)
  ORCH_TEAM       the `team/` folder of this repo, with nucleo/ papeis/ projetos/ ferramentas/ (default: auto)
  ORCH_PROJECTS   folder with the project checkouts (default: ~/projects)
  HERMES_HOME     the Hermes home (default: ~/.hermes); a profile folder is accepted and the root is derived from it
  ORCH_ABAS       the tab manifest `abas.json` (session ids of the persistent tabs); default: <TEAM_REPO>/estado/abas.json
                  (keep it OUT of version control: it holds live session ids, see the repo .gitignore)
"""
import os
import tomllib

IS_WIN = os.name == "nt"


def _env(name):
    return os.environ.get(name, "").strip().replace("\\", "/").rstrip("/")


def _home():
    return os.path.expanduser("~").replace("\\", "/").rstrip("/")


def equipe_root():
    """The team/ folder (nucleo, papeis, projetos, ferramentas)."""
    return _env("ORCH_TEAM") or os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")


def lab_root():
    return _env("ORCH_LAB") or os.path.dirname(os.path.dirname(equipe_root())).replace("\\", "/")


def abas_json():
    """Tab manifest (`abas.json`): env ORCH_ABAS or <team folder>/estado/abas.json."""
    return _env("ORCH_ABAS") or equipe_root() + "/estado/abas.json"


def projects_root():
    return _env("ORCH_PROJECTS") or _home() + "/projects"


def hermes_root():
    hh = _env("HERMES_HOME")
    if not hh:
        return _home() + "/.hermes"
    parts = hh.split("/")
    if len(parts) >= 3 and parts[-2] == "profiles":   # a profile home: the root is two levels up
        return "/".join(parts[:-2])
    return hh


def hermes_home():
    return hermes_root()


def local_appdata():
    return _env("LOCALAPPDATA") or _home()


def kanban_boards():
    return hermes_root() + "/kanban/boards"


def kanban_db_template():
    return hermes_root() + "/kanban/boards/{b}/kanban.db"


def exe(name):
    """`opencode` -> `opencode.exe` on Windows, unchanged elsewhere."""
    return name + ".exe" if IS_WIN else name


def carregar_toml(path):
    with open(path, "rb") as fh:
        return tomllib.load(fh)
