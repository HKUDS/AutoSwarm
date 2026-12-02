"""Read project conversation metadata from the current Codex account's native thread list."""
import os
import re
from pathlib import Path

from . import __version__, hosts, messages
from .models import _Lines, _rpc
from .providers import canonical, invocation
from .records import SwarmError, read_json


def _bound_call(records, parent):
    """An unfinished managed call stays managed even if its runner is temporarily unreachable."""
    native_id = parent.get("session_id")
    if not isinstance(native_id, str) or not native_id:
        return None
    try:
        provider = canonical(parent.get("host") or "")
    except SwarmError:
        return None  # A top-level command binding has no corresponding native agent provider.
    matches = []
    for directory, task in records.calls(skip_unreadable=True):
        if task.get("provider") != provider:
            continue
        recorded = task.get("native_session_id")
        if (recorded and recorded != native_id) or (directory / "result.json").is_file():
            continue
        if recorded != native_id:
            handle = read_json(directory / "handle.json") or {}
            if handle.get("native_session_id") != native_id:
                continue
        matches.append((directory.name, task.get("agent_id") or directory.name))
    if not matches:
        return None
    if len(matches) == 1:
        call_id, agent_id = matches[0]
        source = messages.agent(records, agent_id)
        if source.get("call_id") == call_id:
            return source
    raise SwarmError("handoff_sender_invalid", "Cannot uniquely associate this native session with its managed call")


def _caller(records, workspace):
    """Identify a managed caller without creating a host or touching a conversation."""
    call_id = os.environ.get("AUTOSWARM_CALL_ID")
    bound_workspace = None
    source = None
    if call_id:
        _, task = records.require(call_id)
        if not task.get("workspace") or Path(task["workspace"]).resolve() != workspace:
            raise SwarmError("handoff_workspace_mismatch", "This agent can search only its own project; ask from a session opened in that project")
        source = messages.agent(records, task.get("agent_id", call_id))
    else:
        parent = hosts.detect_parent()
        if not parent and os.environ.get("CLAUDE_SESSION_ID"):
            parent = {"host": "claude-code", "session_id": os.environ["CLAUDE_SESSION_ID"]}
        if parent:
            if not isinstance(parent, dict):
                raise SwarmError("handoff_sender_invalid", "Invalid calling host binding")
            bound_workspace = parent.get("workspace")
            source = _bound_call(records, parent)
    if source is not None:
        if not source.get("call_id"):
            raise SwarmError("handoff_sender_invalid", "Cannot verify the calling agent's current call")
        _, task = records.require(source["call_id"])
        if (source["agent_id"] != (task.get("agent_id") or source["call_id"])
                or source.get("owner_id") != task.get("controller_id")):
            raise SwarmError("handoff_sender_invalid", "The calling agent and its retained owner differ")
        bound_workspace = task.get("workspace")
        if not bound_workspace:
            raise SwarmError("handoff_workspace_mismatch", "The calling agent has no recorded project")
    if bound_workspace is not None and (not isinstance(bound_workspace, str)
            or not Path(bound_workspace).is_absolute() or Path(bound_workspace).resolve() != workspace):
        raise SwarmError("handoff_workspace_mismatch", "This session can search only its own project; ask from a session opened in that project")
    return source


def _addressable(records, source, workspace):
    """A worker can discover only exact native IDs of its currently addressable conversations."""
    claims, allowed = {}, set()
    for path in (records.home / "agents").glob("*/agent.json"):
        agent = read_json(path) or {}
        parent = agent.get("parent") or {}
        native_id = parent.get("session_id")
        if parent.get("host") == "codex" and isinstance(native_id, str) and native_id:
            claims.setdefault(native_id, set()).add(path.parent.name)
            # A top-level native parent has no AutoSwarm call of its own.
            # Its child's stored owner and the native account/cwd-filtered row establish the address.
            bound = parent.get("workspace")
            same_workspace = bound is None or (
                isinstance(bound, str) and Path(bound).is_absolute() and Path(bound).resolve() == workspace)
            if (path.parent.name == agent.get("agent_id") == source.get("owner_id") and same_workspace
                    and not agent.get("call_id") and messages.can_send(source, agent)):
                allowed.add(native_id)
    for directory, task in records.calls(skip_unreadable=True):
        if task.get("provider") != "codex":
            continue
        call_id = directory.name
        agent_id = task.get("agent_id") or call_id
        if not task.get("workspace") or Path(task["workspace"]).resolve() != workspace:
            native_id = task.get("native_session_id")
            if isinstance(native_id, str) and native_id:
                claims.setdefault(native_id, set()).add(agent_id)
            continue
        handle = read_json(directory / "handle.json") or {}
        result = read_json(directory / "result.json") or {}
        ids = {s for record in (task, handle, result) if isinstance(s := record.get("native_session_id"), str) and s}
        for native_id in ids:
            claims.setdefault(native_id, set()).add(agent_id)
        if len(ids) != 1:
            continue
        target = read_json(messages.agent_path(records, agent_id) / "agent.json") or {}
        if (target.get("agent_id") == agent_id and target.get("call_id") == call_id
                and target.get("owner_id") == task.get("controller_id") and messages.can_send(source, target)):
            allowed.update(ids)
    return {native_id for native_id in allowed if len(claims[native_id]) == 1}


def _release(init):
    # Older app-servers ignore unknown fields. Do not ask for history unless
    # this release implements currentAccountOnly (first stable release 0.168.0).
    agent = init.get("userAgent") if isinstance(init, dict) else None
    match = None
    if isinstance(agent, str):
        match = re.fullmatch(r"[^/\r\n]+/(\d+)\.(\d+)\.(\d+)(-[\w.-]+)?(?:\+[\w.-]+)?(?:\s.*)?", agent)
    if match:
        version = tuple(map(int, match.group(1, 2, 3)))
        if version > (0, 168, 0) or (version == (0, 168, 0) and not match[4]):
            return version
    raise SwarmError("codex_threads_unsupported", "Account-scoped thread discovery requires Codex 0.168.0 or newer")


def _metadata(item, workspace, title, allowed):
    if not isinstance(item, dict) or not isinstance(item.get("cwd"), str):
        return None
    if (item.get("archived") or item.get("parentThreadId") or item.get("source") == "subAgent"
            or (isinstance(item.get("source"), dict) and "subAgent" in item["source"])):
        return None
    path = Path(item["cwd"])
    try:
        if not path.is_absolute() or (path != workspace and path.resolve() != workspace):
            return None
    except (OSError, RuntimeError, ValueError):
        return None
    native_id = item.get("id")
    if not isinstance(native_id, str) or not native_id or (allowed is not None and native_id not in allowed):
        return None
    name = item.get("name") or ""
    if not isinstance(name, str) or title not in name.casefold():
        return None
    updated = item.get("updatedAt")
    return {"id": native_id, "title": name, "workspace": str(workspace),
            "updated_at": updated if type(updated) is int else None}


def find(records, workspace, title="", cursor=None):
    """Return a page of interactive thread titles and IDs, without opening a thread."""
    if cursor is not None and (not isinstance(cursor, str) or not cursor):
        raise SwarmError("invalid_input", "Provide the next_cursor from this search")
    if not isinstance(title, str) or not workspace:
        raise SwarmError("invalid_input", "Provide a project directory and a title string")
    selected = Path(workspace).expanduser().absolute()
    workspace = selected.resolve()
    if not workspace.is_dir():
        raise SwarmError("workspace_not_found", "The selected project directory does not exist")
    try:
        source = _caller(records, workspace)
        allowed = _addressable(records, source, workspace) if source else None
    except (OSError, ValueError) as error:
        raise SwarmError("handoff_scope_unavailable", "Cannot verify the caller's recorded project permissions") from error
    command = invocation({"provider": "codex"}, records.config())
    page = {"provider": "codex", "workspace": str(workspace), "threads": [], "next_cursor": None}
    if allowed == set():
        return page
    params = {"currentAccountOnly": True, "archived": False, "modelProviders": [], "sortKey": "updated_at",
              "cwd": str(workspace) if selected == workspace else [str(selected), str(workspace)], "limit": 50}
    # The native searchTerm can discard case-insensitive title matches. Apply
    # the literal title filter only after account- and project-scoped pagination.
    title_term = title.casefold()
    try:
        with _Lines(command, cwd=workspace) as peer:
            init = _rpc(peer, 1, "initialize", {"clientInfo": {"name": "autoswarm", "version": __version__}})
            peer.send({"method": "initialized", "params": {}})
            version = _release(init)
            if allowed is not None and version >= (0, 171, 0):
                params["includedThreadIds"] = sorted(allowed)
            seen, request_id = set(), 2
            while True:
                if cursor is not None:
                    seen.add(cursor)
                    params["cursor"] = cursor
                result = _rpc(peer, request_id, "thread/list", params)
                if not isinstance(result, dict) or not isinstance(result.get("data"), list):
                    raise SwarmError("invalid_thread_list", "Codex returned an invalid thread list")
                cursor = result.get("nextCursor")
                if cursor is not None and (not isinstance(cursor, str) or not cursor or cursor in seen):
                    raise SwarmError("invalid_thread_list", "Codex returned an invalid pagination cursor")
                rows = [row for item in result["data"] if (row := _metadata(item, workspace, title_term, allowed))]
                if rows or cursor is None:
                    return {**page, "threads": rows, "next_cursor": cursor}
                request_id += 1
    except (SwarmError, OSError) as error:
        # A native diagnostic (including stderr) can quote transcript text.
        if isinstance(error, SwarmError):
            if error.code == "native_auth_required":
                raise SwarmError("codex_threads_auth_required", "Codex is not signed in. Ask the user to sign in to Codex, then retry.") from error
            if error.code != "catalog_unavailable":
                raise
        raise SwarmError("codex_threads_unavailable",
                         "Codex could not list this account's conversations. Check that Codex starts, is signed in and is up to date, then retry.") from error
