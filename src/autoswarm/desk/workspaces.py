"""Discover saved local projects for Desk without reading native conversations.

These are project registries, not a claim that an agent process is running.
Keep native schema handling here, outside the plugin core and the renderer.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from .workspace_sources import sources as native_sources


def _object(path, provider, warnings):
    try:
        with path.open(encoding="utf-8-sig") as stream:
            value = json.load(stream)
        if not isinstance(value, dict):
            raise ValueError("Expected an object")
        return value
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        # Native config can contain credentials; never return its contents or
        # a JSON decoder's diagnostic to the renderer.
        warnings.append({"provider": provider, "code": "workspace_registry_unavailable"})
        return {}


def _codex_database(home, warnings):
    """Current Codex owns a project registry in its versioned state database.

    A recognized empty table is authoritative: falling back would resurrect
    projects the user removed after migrating from the old JSON state.
    """
    try:
        databases = [(int(match[1]), path) for path in home.glob("state_*.sqlite")
                     if (match := re.fullmatch(r"state_(\d+)\.sqlite", path.name))]
        if not databases:
            return None
        path = max(databases)[1]
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=0.2)) as db:
            db.execute("PRAGMA query_only=ON")
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {"projects", "project_roots"} <= tables:
                return None
            columns = {row[1] for row in db.execute("PRAGMA table_info(projects)")}
            stamp = "p.updated_at_ms" if "updated_at_ms" in columns else "NULL"
            return db.execute(f"SELECT r.path, p.name, {stamp} FROM projects p JOIN project_roots r ON r.project_id=p.id "
                              "ORDER BY p.position, r.position").fetchall()
    except (OSError, sqlite3.Error):
        warnings.append({"provider": "codex", "code": "workspace_registry_unavailable"})
        return None


def _codex(state):
    projects = state.get("local-projects")
    has_projects = isinstance(projects, (dict, list))
    if isinstance(projects, dict):
        projects = projects.values()
    elif not isinstance(projects, list):
        projects = []
    for project in projects:
        if not isinstance(project, dict):
            continue
        roots = project.get("rootPaths")
        if isinstance(roots, list):
            for root in roots:
                yield root, project.get("name")
    if has_projects:
        return
    # Older Codex Desktop versions keep workspace roots instead of projects.
    roots = state.get("electron-saved-workspace-roots")
    labels = state.get("electron-workspace-root-labels")
    if isinstance(roots, list):
        for root in roots:
            yield root, labels.get(root) if isinstance(labels, dict) and isinstance(root, str) else None


def discover():
    """All registered folders, deduplicated by local path, with source agents.

    Custom homes select one profile; do not mix in the user's default profile.
    Missing directories stay visible but cannot be selected in Desk.
    """
    warnings, found, updated = [], {}, {}
    codex = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    claude = Path(os.environ["CLAUDE_CONFIG_DIR"]).expanduser() if os.environ.get("CLAUDE_CONFIG_DIR") else Path.home()
    codex_projects = _codex_database(codex, warnings)
    if codex_projects is None:
        codex_projects = _codex(_object(codex / ".codex-global-state.json", "codex", warnings))
    config = _object(claude / ".claude.json", "claude-code", warnings)
    projects = config.get("projects")
    sources = [("codex", codex_projects),
               ("claude-code", ((root, None) for root in projects) if isinstance(projects, dict) else [])]
    sources.extend(native_sources(warnings))
    for provider, entries in sources:
        for raw, label, *stamp in entries:
            if not isinstance(raw, str) or not raw.strip() or "\0" in raw:
                continue
            try:
                if os.name == "nt" and re.match(r"^\\\\\?\\[a-zA-Z]:\\", raw):
                    raw = raw[4:]  # Extended-length Windows drive path, not a network share.
                path = Path(raw).expanduser()
                if not path.is_absolute() or (os.name == "nt" and path.drive.startswith("\\\\")):
                    continue
                path = path.resolve()
                key = os.path.normcase(str(path))
                available = path.is_dir()
            except (OSError, ValueError, RuntimeError):
                continue
            title = label.strip() if isinstance(label, str) else ""
            row = found.setdefault(key, {"path": str(path), "name": title or path.name or str(path),
                                         "names": {}, "providers": [], "available": available})
            if title:
                row["names"].setdefault(provider, title)
                # A recorded project name wins over a directory-name fallback.
                row["name"] = next(iter(row["names"].values()))
            if provider not in row["providers"]:
                row["providers"].append(provider)
            # Use registry timestamps when present, never directory mtimes or chat history.
            if stamp and isinstance(stamp[0], int):
                updated[key] = max(updated.get(key, 0), stamp[0])

    def order(row):
        return (not row["available"], -updated.get(os.path.normcase(row["path"]), 0), row["name"].casefold(), row["path"])

    return {"workspaces": sorted(found.values(), key=order), "warnings": warnings}
