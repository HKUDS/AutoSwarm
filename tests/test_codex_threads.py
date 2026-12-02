import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from autoswarm import cli, codex_threads
from autoswarm.codex_threads import find
from autoswarm.records import Records, SwarmError, read_json, write_json


# This peer deliberately ignores all filters so the tests can also exercise
# local directory, title and authorization checks without consulting a real account.
PEER = """
import json, os, sys
from pathlib import Path

assert sys.argv[1:] == ["app-server", "--test-config"]
root = Path(os.environ["THREAD_TEST_DIR"])
fixture = json.loads((root / "fixture.json").read_text(encoding="utf-8"))
for line in sys.stdin:
    value = json.loads(line)
    method = value["method"]
    with (root / "requests.jsonl").open("a", encoding="utf-8") as out:
        out.write(json.dumps(value) + "\\n")
    if method == "initialize":
        result = {"userAgent": fixture.get("client", "autoswarm") + "/" + fixture["version"] + " (test)"}
    elif method == "initialized":
        continue
    elif method == "thread/list":
        if fixture.get("error") is not None:
            print(json.dumps({"id": value["id"], "error": fixture["error"]}), flush=True)
            continue
        result = fixture["pages"][value["params"].get("cursor", "first")]
    else:
        raise AssertionError(method)
    print(json.dumps({"id": value["id"], "result": result}), flush=True)
"""


class CodexThreadTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.workspace = self.root / "demo"
        self.workspace.mkdir()
        self.records = Records(self.root / "records")
        peer = self.root / "peer.py"
        peer.write_text(PEER, encoding="utf-8")
        write_json(self.records.home / "config.json",
                   {"providers": {"codex": {"command": [sys.executable, str(peer)], "args": ["--test-config"]}}})
        environment = patch.dict(os.environ, {"THREAD_TEST_DIR": str(self.root), "AUTOSWARM_CALL_ID": "",
                                               "AUTOSWARM_PARENT": "", "CODEX_THREAD_ID": "", "CLAUDE_SESSION_ID": ""})
        environment.start()
        self.addCleanup(environment.stop)

    def pages(self, pages, version="0.171.0", client="autoswarm", *, error=None):
        write_json(self.root / "fixture.json", {"version": version, "client": client, "pages": pages, "error": error})

    def row(self, id, title, workspace=None):
        return {"id": id, "name": title, "cwd": str(workspace or self.workspace), "updatedAt": 123,
                "preview": "private message", "turns": [{"text": "private message"}], "path": "native data"}

    def requests(self):
        return [json.loads(line) for line in (self.root / "requests.jsonl").read_text(encoding="utf-8").splitlines()]

    def test_project_and_title_search_keeps_duplicates_and_returns_only_metadata(self):
        self.pages({"first": {"data": [self.row("other", "Billing", self.workspace / "nested"),
                                       self.row("wrong", "Archive")], "nextCursor": "offset"},
                    "offset": {"data": [self.row("a", "Billing"), self.row("b", "Billing")], "nextCursor": "last"},
                    "last": {"data": [self.row("c", "Billing follow-up"), self.row("d", None)], "nextCursor": None}})
        result = find(self.records, self.workspace, "bill")
        self.assertEqual(result, {"provider": "codex", "workspace": str(self.workspace),
                                  "threads": [{"id": id, "title": "Billing", "workspace": str(self.workspace),
                                                "updated_at": 123} for id in ("a", "b")], "next_cursor": "last"})
        next_page = find(self.records, self.workspace, "bill", result["next_cursor"])
        self.assertEqual([row["id"] for row in next_page["threads"]], ["c"])
        self.assertIsNone(next_page["next_cursor"])
        queries = [r["params"] for r in self.requests() if r["method"] == "thread/list"]
        self.assertEqual([q.get("cursor") for q in queries], [None, "offset", "last"])
        self.assertTrue(all(q["currentAccountOnly"] and "useStateDbOnly" not in q and q["archived"] is False
                            and q["cwd"] == str(self.workspace) and "searchTerm" not in q
                            and q["modelProviders"] == [] for q in queries))

    def test_directory_alias_matches_the_same_workspace_and_excludes_its_children(self):
        alias = self.root / "alias"
        try:
            alias.symlink_to(self.workspace, target_is_directory=True)
        except OSError as error:
            self.skipTest("Directory symlinks are unavailable: " + str(error))
        self.pages({"first": {"data": [self.row("one", "First", alias), self.row("two", "Second"),
                                       self.row("three", "Third", alias / "child")], "nextCursor": None}})
        found = find(self.records, alias, "")["threads"]
        self.assertEqual([(row["id"], row["workspace"]) for row in found],
                         [("one", str(self.workspace)), ("two", str(self.workspace))])
        thread_list = next(r for r in self.requests() if r["method"] == "thread/list")
        self.assertIn(str(self.workspace), thread_list["params"]["cwd"])

    def test_server_without_account_scoping_is_never_asked_for_history(self):
        self.pages({}, "0.167.0")
        with self.assertRaises(SwarmError) as unsupported:
            find(self.records, self.workspace, "")
        self.assertEqual(unsupported.exception.code, "codex_threads_unsupported")
        self.assertEqual([r["method"] for r in self.requests() if "id" in r], ["initialize"])

    def test_thread_list_auth_error_keeps_native_diagnostic_private(self):
        native = "auth failed for private-thread-marker"
        self.pages({}, error={"code": -32001, "message": native})
        with self.assertRaises(SwarmError) as error:
            find(self.records, self.workspace)
        self.assertEqual(error.exception.code, "codex_threads_auth_required")
        self.assertEqual(str(error.exception), "Codex is not signed in. Ask the user to sign in to Codex, then retry.")
        self.assertNotIn("private-thread-marker", str(error.exception))

    def test_thread_list_other_error_keeps_native_diagnostic_private(self):
        native = "unexpected failure while listing private-thread-marker"
        self.pages({}, error={"code": -32603, "message": native})
        with self.assertRaises(SwarmError) as error:
            find(self.records, self.workspace)
        self.assertEqual(error.exception.code, "codex_threads_unavailable")
        self.assertEqual(str(error.exception), "Codex could not list this account's conversations. "
                         "Check that Codex starts, is signed in and is up to date, then retry.")
        self.assertNotIn("private-thread-marker", str(error.exception))

    def command(self, *args, **env):
        return subprocess.run([sys.executable, "-m", "autoswarm", "--home", str(self.records.home), *args],
                              env=dict(os.environ, PYTHONPATH=str(Path(cli.__file__).resolve().parents[1]), **env),
                              cwd=self.root, capture_output=True, text=True, timeout=12)

    def test_cli_lists_untitled_and_excludes_archived_and_child_threads(self):
        self.pages({"first": {"data": [self.row("untitled", None),
                    {**self.row("archived", "Old"), "archived": True},
                    {**self.row("child", "Internal"), "parentThreadId": "untitled"},
                    {**self.row("worker", "Internal"), "source": {"subAgent": {"review": {}}}}]}},
                   version="0.171.0-alpha.13.2", client="Codex Desktop")
        args = ["handoff", "find", "--provider", "codex", "--cwd", str(self.workspace)]
        result = self.command(*args, "--list")
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)["data"]
        self.assertEqual(value["threads"], [{"id": "untitled", "title": "", "updated_at": 123,
                                            "workspace": str(self.workspace)}])
        self.assertNotIn("private message", result.stdout)
        self.assertEqual(self.command(*args, "--title", "").returncode, 1)
        self.assertNotEqual(self.command(*args, "--list", "--title", "x").returncode, 0)
        self.assertEqual([p.name for p in self.records.home.iterdir()], ["config.json"])

    def managed(self, digit, native_id, owner, name=None, peers=()):
        agent_id = "call_" + digit * 32
        write_json(self.records.call(agent_id) / "task.json",
                   {"call_id": agent_id, "agent_id": agent_id, "controller_id": owner, "provider": "codex",
                    "workspace": str(self.workspace), "native_session_id": native_id})
        write_json(self.records.home / "agents" / agent_id / "agent.json",
                   {"agent_id": agent_id, "call_id": agent_id, "owner_id": owner, "name": name, "peers": list(peers)})
        return agent_id

    def test_worker_sees_only_authorized_unique_threads_in_its_project(self):
        owner = self.managed("1", "parent", "main_" + "0" * 32)
        caller = self.managed("2", "source", owner, peers=["editor"])
        self.managed("3", "permitted-peer", owner, name="editor")
        self.managed("4", "hidden-peer", owner)
        self.managed("5", "child", caller)
        self.managed("6", "ambiguous", caller)
        self.managed("7", "ambiguous", owner)
        self.managed("8", "bound-elsewhere", caller)
        bound = "main_" + "9" * 32
        write_json(self.records.home / "agents" / bound / "agent.json",
                   {"agent_id": bound, "owner_id": owner, "parent": {"host": "codex", "session_id": "bound-elsewhere"}})
        self.pages({"first": {"data": [self.row("private", "Other")], "nextCursor": "later"},
                    "later": {"data": [self.row(i, i) for i in
                        ("child", "permitted-peer", "parent", "source", "ambiguous", "hidden-peer", "bound-elsewhere")]}})
        args = ["handoff", "find", "--provider", "codex", "--list", "--cwd"]
        result = self.command(*args, str(self.workspace), AUTOSWARM_CALL_ID=caller)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([r["id"] for r in json.loads(result.stdout)["data"]["threads"]],
                         ["child", "permitted-peer", "parent"])
        for r in self.requests():
            if r["method"] == "thread/list":
                self.assertEqual(r["params"]["includedThreadIds"], ["child", "parent", "permitted-peer"])
        count = len(self.requests())
        outside = self.command(*args, str(self.root), AUTOSWARM_CALL_ID=caller)
        self.assertEqual(json.loads(outside.stdout)["error"]["code"], "handoff_workspace_mismatch")
        spoof = self.command("--controller", owner, *args, str(self.workspace), AUTOSWARM_CALL_ID=caller)
        self.assertEqual(json.loads(spoof.stdout)["error"]["code"], "handoff_sender_invalid")
        self.assertEqual(len(self.requests()), count)

    def test_native_host_id_keeps_an_unreachable_worker_scoped_and_rejects_ambiguous_calls(self):
        caller = self.managed("1", "managed-session", "main_" + "a" * 32)
        self.managed("2", "child", caller)
        self.pages({"first": {"data": [self.row("child", "Child"), self.row("private", "Private")]}})
        with patch.dict(os.environ, {"CODEX_THREAD_ID": "managed-session"}):
            self.assertEqual([r["id"] for r in find(self.records, self.workspace)["threads"]], ["child"])
            self.managed("3", "managed-session", "main_" + "b" * 32)
            count = len(self.requests())
            with self.assertRaises(SwarmError) as error:
                find(self.records, self.workspace)
            self.assertEqual(error.exception.code, "handoff_sender_invalid")
            self.assertEqual(len(self.requests()), count)
        with patch.dict(os.environ, {"CODEX_THREAD_ID": "ordinary-desktop-session"}):
            self.assertEqual(len(find(self.records, self.workspace)["threads"]), 2)

    def test_worker_can_discover_native_codex_parent_with_no_managed_call(self):
        owner = "main_" + "a" * 32
        caller = self.managed("1", "claude-worker", owner)
        path = self.records.call(caller) / "task.json"
        write_json(path, {**read_json(path), "provider": "claude-code"})
        binding = {"host": "codex", "session_id": "native-parent"}
        parent = self.records.home / "agents" / owner / "agent.json"
        self.pages({"first": {"data": [self.row("private", "Private"), self.row("native-parent", "Review")]}})
        with patch.dict(os.environ, {"CLAUDE_SESSION_ID": "claude-worker"}):
            for metadata, expected in [(binding, ["native-parent"]),
                    ({**binding, "workspace": str(self.workspace)}, ["native-parent"]),
                    ({**binding, "workspace": str(self.root)}, []), ({**binding, "host":"dsh"}, [])]:
                write_json(parent, {"agent_id": owner, "owner_id": None, "call_id": None, "parent": metadata})
                self.assertEqual([r["id"] for r in find(self.records, self.workspace)["threads"]], expected)
            write_json(parent, {"agent_id": owner, "parent": binding})
            self.managed("2", "native-parent", "main_" + "c" * 32)
            self.assertEqual(find(self.records, self.workspace)["threads"], [])

    def test_unrelated_project_handles_are_skipped_and_permission_errors_are_private(self):
        caller = self.managed("1", "worker", "main_" + "a" * 32)
        child = self.managed("2", "child", caller)
        foreign = self.managed("3", "other", caller)
        foreign_task = self.records.call(foreign) / "task.json"
        write_json(foreign_task, {**read_json(foreign_task), "workspace": str(self.root)})
        self.pages({"first": {"data": [self.row("child", "Visible")]}})
        blocked = {self.records.call(foreign)}
        def guarded(path, *args):
            if path.parent in blocked and path.name in {"handle.json", "result.json"}:
                raise PermissionError("private-diagnostic-path")
            return read_json(path, *args)
        with patch.dict(os.environ, {"AUTOSWARM_CALL_ID":caller}), patch.object(codex_threads, "read_json", side_effect=guarded):
            self.assertEqual([r["id"] for r in find(self.records, self.workspace)["threads"]], ["child"])
            blocked.add(self.records.call(child))
            with self.assertRaises(SwarmError) as error:
                find(self.records, self.workspace)
            self.assertEqual(error.exception.code, "handoff_scope_unavailable")
            self.assertNotIn("private-diagnostic-path", str(error.exception))

    def test_repeated_cursor_and_unavailable_provider_report_an_error(self):
        self.pages({"first": {"data": [], "nextCursor": "loop"}, "loop": {"data": [], "nextCursor": "loop"}})
        with self.assertRaises(SwarmError) as loop:
            find(self.records, self.workspace, "absent")
        self.assertEqual(loop.exception.code, "invalid_thread_list")
        write_json(self.records.home / "config.json", {"providers": {"codex": {"command": [str(self.root / "missing")]}}})
        with self.assertRaises(SwarmError) as blocked:
            find(self.records, self.workspace, "absent")
        self.assertEqual(blocked.exception.code, "provider_unavailable")
