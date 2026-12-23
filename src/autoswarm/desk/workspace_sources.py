"""Read native project metadata; never launch an agent or load its messages.

Source locations and upstream format references: docs/agent-workspaces.md.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.request import url2pathname


def warning(warnings, provider):
    value = {"provider": provider, "code": "workspace_registry_unavailable"}
    if value not in warnings:
        warnings.append(value)


def home(variable, default):
    return Path(os.environ.get(variable) or default).expanduser()


def jsonc(text):
    # Preserve strings (URLs, escaped quotes and Windows paths) while removing
    # JSONC comments, then trailing commas. No evaluation of native config.
    tokens = r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/'
    text = re.sub(tokens, lambda m: m[0] if m[0].startswith('"') else ' ', text)
    return re.sub(r'("(?:\\.|[^"\\])*")|,\s*(?=[}\]])', lambda m: m[1] or '', text)


def read(path, provider, warnings, comments=False):
    try:
        with path.open(encoding="utf-8-sig") as stream:
            text = stream.read(8 * 1024 * 1024 + 1)
        if len(text) > 8 * 1024 * 1024:
            raise ValueError("Metadata too large")
        value = json.loads(jsonc(text) if comments else text)
        if not isinstance(value, dict):
            raise ValueError("Expected an object")
        return value
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        warning(warnings, provider)
        return {}


def rows(path, query):
    if not path.is_file():
        return []
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=0.2)) as db:
        db.execute("PRAGMA query_only=ON")
        return query(db)


def mapping(config):
    projects = config.get("projects")
    return [(path, None) for path in projects] if isinstance(projects, dict) else []


def local_uri(value):
    if not isinstance(value, str):
        return None
    # Some Antigravity builds write file://C:/... or file:///c%3A/... on Windows.
    if sys.platform == "win32":
        value = re.sub(r"^file:///?([a-zA-Z])(?::|%3[aA])/", r"file:///\1:/", value)
    try:
        uri = urlsplit(value)
    except ValueError:
        return None
    if uri.scheme != "file" or uri.netloc not in {"", "localhost"} or uri.query or uri.fragment:
        return None
    try:
        path = url2pathname(uri.path)
    except (OSError, ValueError):
        return None
    return None if path.startswith(("//", "\\\\")) else path


def antigravity(warnings):
    root = home("GEMINI_HOME", Path.home() / ".gemini")
    for path in sorted((root / "config/projects").glob("*.json")):
        project = read(path, "antigravity", warnings)
        resources = project.get("projectResources")
        items = resources.get("resources") if isinstance(resources, dict) else None
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict):
                continue
            folder = item.get("gitFolder", item)
            if isinstance(folder, dict):
                directory = local_uri(folder.get("folderUri"))
                name = project.get("name")
                yield directory, name if name != directory else None

    # The CLI also works in folders that were never registered as named projects.
    # Only project locations are needed, never titles, previews or transcripts.
    for app in ("antigravity-cli", "antigravity"):
        try:
            locations = rows(root / app / "conversation_summaries.db", lambda db: db.execute(
                "SELECT DISTINCT workspace_uris FROM conversation_summaries WHERE workspace_uris IS NOT NULL"
            ).fetchall())
        except (OSError, sqlite3.Error):
            warning(warnings, "antigravity")
            continue
        for (raw,) in locations:
            try:
                uris = json.loads(raw)
            except (TypeError, ValueError):
                continue
            if isinstance(uris, list):
                for uri in uris:
                    yield local_uri(uri), None


def cursor(warnings):
    base = (home("APPDATA", Path.home() / "AppData/Roaming") if sys.platform == "win32" else
            Path.home() / "Library/Application Support" if sys.platform == "darwin" else
            home("XDG_CONFIG_HOME", Path.home() / ".config"))
    for entry in sorted((base / "Cursor/User/workspaceStorage").glob("*/workspace.json")):
        state = read(entry, "cursor", warnings)
        folder = local_uri(state.get("folder"))
        if folder:
            yield folder, None
        workspace = local_uri(state.get("workspace"))
        if not workspace:
            continue
        config = Path(workspace)
        folders = read(config, "cursor", warnings, comments=True).get("folders")
        for item in folders if isinstance(folders, list) else []:
            if not isinstance(item, dict):
                continue
            path = item.get("path")
            if isinstance(path, str) and path and "\0" not in path and not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", path):
                yield str(config.parent / path), config.stem
            elif item.get("uri"):
                yield local_uri(item["uri"]), config.stem


def opencode(warnings):
    data = home("XDG_DATA_HOME", Path.home() / ".local/share") / "opencode"

    def query(db):
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        columns = {r[1] for r in db.execute("PRAGMA table_info(project)")}
        stamp = "time_updated" if "time_updated" in columns else "NULL"
        result = db.execute(f"SELECT worktree, name, {stamp} FROM project WHERE id != 'global'").fetchall()
        if "sandboxes" in columns:
            for raw, label in db.execute("SELECT sandboxes, name FROM project WHERE id != 'global'"):
                try:
                    values = json.loads(raw) if isinstance(raw, str) else []
                except ValueError:
                    continue
                if isinstance(values, list):
                    result.extend((path, label) for path in values)
        for table in ("worktree", "project_directory"):
            if table in tables:
                result += db.execute(f"SELECT d.directory, p.name FROM {table} d JOIN project p ON p.id=d.project_id WHERE p.id != 'global'").fetchall()
        for table in ("session", "session_v2"):
            if table in tables and any(r[1] == "directory" for r in db.execute(f"PRAGMA table_info({table})")):
                result += [(r[0], None) for r in db.execute(f"SELECT DISTINCT directory FROM {table}")]
        return result

    configured = os.environ.get("OPENCODE_DB")
    if configured == ":memory:":
        return
    database = data / (configured or "opencode.db")
    if database.is_file():
        yield from rows(database, query)
        return
    if configured:
        return  # An explicit database must not pick up another profile's JSON.
    # Before SQLite, each project had its own metadata JSON. Do not read sessions.
    for path in sorted((data / "storage/project").glob("*.json")):
        project = read(path, "opencode", warnings)
        if project.get("id") != "global":
            yield project.get("worktree"), project.get("name")
            for path in project.get("sandboxes", []) if isinstance(project.get("sandboxes"), list) else []:
                yield path, project.get("name")


def yaml_cwd(path):
    # Copilot writes cwd as a top-level YAML scalar. Read only that field;
    # unsupported YAML constructs are ignored, never evaluated.
    with path.open(encoding="utf-8-sig") as stream:
        for line in stream.read(128 * 1024).splitlines():
            if not line.startswith("cwd:"):
                continue
            value = line[4:].strip()
            if value.startswith('"'):
                return json.JSONDecoder().raw_decode(value)[0]
            if value.startswith("'"):
                match = re.fullmatch(r"'((?:[^']|'')*)'\s*(?:#.*)?", value)
                return match[1].replace("''", "'") if match else None
            if value and value[0] not in "!&*|>{[" and value not in {"null", "~"}:
                return re.split(r"\s+#", value, maxsplit=1)[0]
            return None


def copilot(warnings):
    root = home("COPILOT_HOME", Path.home() / ".copilot")
    try:
        yield from rows(root / "session-store.db", lambda db: [(r[0], None) for r in db.execute("SELECT DISTINCT cwd FROM sessions WHERE cwd IS NOT NULL")])
    except (OSError, sqlite3.Error):
        warning(warnings, "copilot")
    for path in sorted((root / "session-state").glob("*/workspace.yaml")):
        try:
            yield yaml_cwd(path), None
        except (OSError, ValueError):
            warning(warnings, "copilot")


def codebuddy(warnings):
    root = home("CODEBUDDY_CONFIG_DIR", Path.home())
    yield from mapping(read(root / ".codebuddy.json", "codebuddy", warnings, comments=True))


def muse(warnings):
    root = home("XDG_DATA_HOME", Path.home() / ".local/share") / "muse"
    yield from rows(root / "session-index.db", lambda db: [(r[0], None) for r in db.execute("SELECT DISTINCT workspace_root FROM sessions WHERE workspace_root IS NOT NULL")])


def hermes(warnings):
    default = (home("LOCALAPPDATA", Path.home() / "AppData/Local") / "hermes" if sys.platform == "win32" else Path.home() / ".hermes")
    root = home("HERMES_HOME", default)
    if sys.platform == "win32" and not os.environ.get("HERMES_HOME") and not (root / "state.db").is_file():
        root = Path.home() / ".hermes"  # Older Windows installations.
    yield from rows(root / "state.db", lambda db: [(r[0], None) for r in db.execute("SELECT DISTINCT cwd FROM sessions WHERE cwd IS NOT NULL")])


def nanobot(warnings):
    root = Path.home() / ".nanobot"
    config = read(root / "config.json", "nanobot", warnings)
    agents = config.get("agents")
    defaults = agents.get("defaults", {}) if isinstance(agents, dict) else {}
    if isinstance(defaults, dict) and defaults.get("workspace"):
        yield defaults["workspace"], None
    elif (root / "workspace").is_dir():
        yield str(root / "workspace"), None
    state = read(root / "webui/workspace-state.json", "nanobot", warnings)
    for key in ("favorite_projects", "recent_projects"):
        for path in state.get(key, []) if isinstance(state.get(key), list) else []:
            yield path, None


def dsh(warnings):
    state = read(home("DSH_HOME", Path.home() / ".dsh") / "storages/workspace.json", "dsh", warnings)
    tables = state.get("tables")
    projects = tables.get("workspaces") if isinstance(tables, dict) else None
    unit = state.get("unit")
    if isinstance(unit, dict) and unit.get("name") == "workspace" and isinstance(projects, dict):
        for item in projects.values():
            if isinstance(item, dict):
                yield item.get("path"), item.get("title")


def grok(warnings):
    # Grok's cwd directory names are reversibly URL-encoded; long paths have
    # a .cwd sidecar. Unlike lossy slugs, neither needs transcript inspection.
    for path in sorted((home("GROK_HOME", Path.home() / ".grok") / "sessions").glob("*")):
        if not path.is_dir():
            continue
        decoded = unquote(path.name)
        if Path(decoded).is_absolute():
            yield decoded, None
        elif (path / ".cwd").is_file():
            with (path / ".cwd").open(encoding="utf-8") as stream:
                yield stream.read(32768).strip(), None


def kimi(warnings):
    state = read(home("KIMI_SHARE_DIR", Path.home() / ".kimi") / "kimi.json", "kimi", warnings)
    entries = state.get("work_dirs")
    for entry in entries if isinstance(entries, list) else []:
        if isinstance(entry, dict) and entry.get("kaos", "local") == "local":
            yield entry.get("path"), None


def jiuwen(warnings):
    root = home("JIUWENSWARM_DATA_DIR", home("JIUWENSWARM_HOME", Path.home()) / ".jiuwenswarm")
    legacy = root / "agent/projects.json"
    current = root / "profile/agent/projects.json"
    path = legacy if os.environ.get("JIUWENSWARM_DATA_LAYOUT") == "legacy" or not current.is_file() else current
    projects = read(path, "jiuwen", warnings).get("projects")
    for project in projects if isinstance(projects, list) else []:
        if isinstance(project, dict) and not project.get("hidden"):
            yield project.get("project_dir"), project.get("name")


READERS = {"opencode": opencode, "cursor": cursor, "copilot": copilot,
           "muse": muse, "codebuddy": codebuddy, "hermes": hermes, "nanobot": nanobot,
           "dsh": dsh, "grok": grok, "kimi": kimi, "antigravity": antigravity, "jiuwen": jiuwen}


def sources(warnings):
    for provider, reader in READERS.items():
        try:
            yield provider, list(reader(warnings))
        except (OSError, ValueError, sqlite3.Error):
            warning(warnings, provider)
            yield provider, []
