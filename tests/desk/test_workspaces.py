"""Project discovery uses only native registries and never changes them."""
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from autoswarm.desk.workspaces import discover
from autoswarm.desk.workspace_sources import READERS
from autoswarm.providers import BINARIES


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.codex = self.root / "codex"
        self.claude = self.root / "claude"
        env = patch.dict(os.environ, {"CODEX_HOME": str(self.codex), "CLAUDE_CONFIG_DIR": str(self.claude),
            "HOME": str(self.root), "USERPROFILE": str(self.root),
            "APPDATA": str(self.root / "roaming"), "LOCALAPPDATA": str(self.root / "local"),
            "XDG_CONFIG_HOME": str(self.root / "config"), "XDG_DATA_HOME": str(self.root / "data"),
            "OPENCODE_DB": "", "JIUWENSWARM_DATA_LAYOUT": "", "GEMINI_HOME": "",
            "COPILOT_HOME": str(self.root / "copilot"), "HERMES_HOME": str(self.root / "hermes"),
            "CODEBUDDY_CONFIG_DIR": str(self.root / "codebuddy"), "KIMI_SHARE_DIR": str(self.root / "kimi"),
            "DSH_HOME": str(self.root / "dsh"), "GROK_HOME": str(self.root / "grok"),
            "JIUWENSWARM_DATA_DIR": str(self.root / "jiuwen")})
        env.start()
        self.addCleanup(env.stop)

    def write(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")

    def project(self, name):
        path = self.root / name
        path.mkdir()
        return str(path)

    def sqlite(self, path, sql, values=()):
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(path)) as db:
            db.executescript(sql)
            for query, parameters in values:
                db.execute(query, parameters)
            db.commit()

    def test_every_supported_provider_has_a_discovery_reader(self):
        self.assertEqual(set(BINARIES), set(READERS) | {"codex", "claude-code"})

    def test_all_agents_share_one_project_without_importing_conversations(self):
        from urllib.parse import quote
        path = self.project("shared")
        self.write(self.codex / ".codex-global-state.json", {"local-projects": [{"name": "Shared Codex", "rootPaths": [path]}]})
        self.write(self.claude / ".claude.json", {"projects": {path: {"history": "private-marker"}}})
        self.write(self.root / "codebuddy/.codebuddy.json", {"projects": {path: {}}})
        self.write(self.root / "kimi/kimi.json", {"work_dirs": [{"path": path}]})
        self.write(self.root / ".nanobot/webui/workspace-state.json", {"favorite_projects": [path]})
        self.write(self.root / ".gemini/config/projects/shared.json", {
            "projectResources": {"resources": [{"folderUri": Path(path).as_uri()}]}})
        self.write(self.root / "dsh/storages/workspace.json", {"unit": {"name": "workspace", "version": 2}, "tables": {"workspaces": {"a": {"path": path, "title": "Shared DSH"}}}})
        self.write(self.root / "jiuwen/profile/agent/projects.json", {"projects": [{"project_dir": path, "name": "Shared Jiuwen"}]})
        grok = self.root / "grok/sessions" / quote(path, safe="")
        grok.mkdir(parents=True)
        self.write(self.root / "roaming/Cursor/User/workspaceStorage/a/workspace.json", {"folder": Path(path).as_uri()})
        if sys.platform != "win32":
            base = self.root / ("Library/Application Support" if sys.platform == "darwin" else "config")
            self.write(base / "Cursor/User/workspaceStorage/a/workspace.json", {"folder": Path(path).as_uri()})
        for source, relative, column in [("copilot", "copilot/session-store.db", "cwd"), ("hermes", "hermes/state.db", "cwd"), ("muse", "data/muse/session-index.db", "workspace_root")]:
            self.sqlite(self.root / relative, f"CREATE TABLE sessions ({column} TEXT, private_text TEXT);", [(f"INSERT INTO sessions VALUES (?, 'private-marker')", (path,))])
        self.sqlite(self.root / "data/opencode/opencode.db", "CREATE TABLE project (id TEXT, worktree TEXT, name TEXT);", [("INSERT INTO project VALUES ('one', ?, 'Shared OpenCode')", (path,))])
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.root.rglob("*") if p.is_file()}
        with patch("subprocess.Popen", side_effect=AssertionError("Discovery must not launch anything")):
            value = discover()
        self.assertEqual(value["warnings"], [])
        self.assertEqual(len(value["workspaces"]), 1)
        row = value["workspaces"][0]
        self.assertEqual(set(row["providers"]), set(BINARIES))
        self.assertEqual(row["names"], {"codex": "Shared Codex", "opencode": "Shared OpenCode", "dsh": "Shared DSH", "jiuwen": "Shared Jiuwen"})
        self.assertNotIn("private-marker", json.dumps(value))
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.root.rglob("*") if p.is_file()})

    def test_antigravity_projects_and_indexes_are_local_and_read_only(self):
        root = self.root / ".gemini"
        a, b, c = [Path(self.project(name)) for name in ("one & two", "资料", "cli only")]
        self.write(root / "config/projects/example.json", {"name": "Two roots", "projectResources": {"resources": [
            {"folderUri": a.as_uri()}, {"gitFolder": {"folderUri": b.as_uri()}},
            {"folderUri": "file://server/path"}, {"folderUri": "file:////server/share"},
            {"folderUri": "vscode-remote://server/project"}, 42, {"gitFolder": None}]}})
        for app in ("antigravity-cli", "antigravity"):
            self.sqlite(root / app / "conversation_summaries.db",
                        "CREATE TABLE conversation_summaries (workspace_uris TEXT, title TEXT, preview TEXT);",
                        [("INSERT INTO conversation_summaries VALUES (?, 'private-title', 'private-text')", (value,))
                         for value in ("{broken", "null", json.dumps([a.as_uri(), c.as_uri(), "ssh://remote/path"]))])
        before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
        result = discover()
        by_path = {row["path"]: row for row in result["workspaces"]}
        self.assertEqual(set(by_path), {str(a), str(b), str(c)})
        for path in (a, b):
            self.assertEqual(by_path[str(path)]["names"], {"antigravity": "Two roots"})
        self.assertEqual(by_path[str(c)]["name"], c.name)
        self.assertNotIn("private-", json.dumps(result))
        self.assertEqual(before, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})
        custom = self.root / "custom"
        self.write(custom / "config/projects/one.json", {"projectResources": {"resources": [{"folderUri": b.as_uri()}]}})
        (custom / "antigravity-cli").mkdir()
        (custom / "antigravity-cli/conversation_summaries.db").write_bytes(b"invalid")
        with patch.dict(os.environ, {"GEMINI_HOME": str(custom)}):
            result = discover()
            self.assertEqual([w["path"] for w in result["workspaces"]], [str(b)])
            self.assertEqual(result["warnings"], [{"provider": "antigravity", "code": "workspace_registry_unavailable"}])

    @unittest.skipUnless(os.name == "nt", "Windows drive letter variants")
    def test_antigravity_windows_drive_uris(self):
        path = Path(self.project("with space"))
        self.write(self.claude / ".claude.json", {"projects": {"\\\\?\\" + str(path): {}, r"\\host\share": {}}})
        uri = path.as_uri()
        for variant in (uri.replace("file:///", "file://"), uri.replace(path.drive, path.drive[0] + "%3A")):
            self.write(self.root / ".gemini/config/projects/windows.json", {
                "projectResources": {"resources": [{"folderUri": variant}]}})
            rows = discover()["workspaces"]
            self.assertEqual([r["path"] for r in rows], [str(path)])
            self.assertEqual(rows[0]["providers"], ["claude-code", "antigravity"])

    def test_native_project_timestamps_precede_alphabetical_fallback(self):
        a, b, c = [self.project(name) for name in ("a", "b", "c")]
        self.sqlite(self.codex / "state_5.sqlite",
                    "CREATE TABLE projects(id TEXT,name TEXT,position INTEGER,updated_at_ms INTEGER);"
                    "CREATE TABLE project_roots(project_id TEXT,position INTEGER,path TEXT);"
                    "INSERT INTO projects VALUES ('c','C',0,300);",
                    [("INSERT INTO project_roots VALUES ('c',0,?)", (c,))])
        self.sqlite(self.root / "data/opencode/opencode.db",
                    "CREATE TABLE project(id TEXT, worktree TEXT, name TEXT, time_updated INTEGER);"
                    "CREATE TABLE session_v2(directory TEXT);",
                    [("INSERT INTO project VALUES ('b',?, 'B',200)", (b,)),
                     ("INSERT INTO session_v2 VALUES (?)", (a,))])
        self.assertEqual([w["path"] for w in discover()["workspaces"]], [c, b, a])

    def test_cursor_platform_paths_multi_root_jsonc_and_remote_exclusion(self):
        path, other = self.project("uri # & 空格"), self.project("other")
        workspace = self.root / "Named project.code-workspace"
        workspace.write_text('// comment\n' + json.dumps({"folders": [{"path": "other"}, {"uri": Path(path).as_uri()}, {"uri": "vscode-remote://ssh-remote/x"}]}).replace(']}', '],}'), encoding="utf-8")
        for platform, base in [("win32", "roaming"), ("darwin", "Library/Application Support"), ("linux", "config")]:
            self.write(self.root / base / "Cursor/User/workspaceStorage/a/workspace.json", {"folder": Path(path).as_uri()})
            self.write(self.root / base / "Cursor/User/workspaceStorage/b/workspace.json", {"workspace": workspace.as_uri()})
            self.write(self.root / base / "Cursor/User/workspaceStorage/c/workspace.json", {"folder": "vscode-remote://ssh-remote/project"})
            with patch("autoswarm.desk.workspace_sources.sys.platform", platform):
                value = discover()
            self.assertEqual({r["path"] for r in value["workspaces"]}, {path, other})
            self.assertTrue(all(r["name"] == "Named project" for r in value["workspaces"]))

    def test_opencode_project_worktrees_and_legacy_metadata(self):
        main, branch = self.project("main"), self.project("branch")
        root = self.root / "data/opencode"
        self.write(root / "storage/project/one.json", {"id": "one", "worktree": main, "name": "Native title", "sandboxes": [branch]})
        self.assertEqual({r["path"] for r in discover()["workspaces"]}, {main, branch})
        self.sqlite(root / "opencode.db", "CREATE TABLE project (id TEXT, worktree TEXT, name TEXT); CREATE TABLE worktree (project_id TEXT, directory TEXT);", [
            ("INSERT INTO project VALUES ('one', ?, 'Current title')", (main,)),
            ("INSERT INTO project VALUES ('global', ?, NULL)", (str(self.root),)),
            ("INSERT INTO worktree VALUES ('one', ?)", (branch,))])
        value = discover()
        self.assertEqual(len(value["workspaces"]), 2)
        self.assertTrue(all(r["name"] == "Current title" for r in value["workspaces"]))
        with closing(sqlite3.connect(root / "opencode.db")) as db:
            db.execute("DELETE FROM project")
            db.commit()
        self.assertEqual(discover()["workspaces"], [], 'empty current DB does not resurrect legacy projects')

    def test_opencode_custom_database_is_isolated_and_non_git_directories_survive(self):
        path = self.project("non-git")
        self.write(self.root / "data/opencode/storage/project/other.json", {"id": "other", "worktree": str(self.root)})
        self.sqlite(self.root / "data/opencode/custom.db", "CREATE TABLE project (id TEXT, worktree TEXT, name TEXT, sandboxes TEXT); CREATE TABLE session (directory TEXT, private_text TEXT);", [
            ("INSERT INTO project VALUES ('global', ?, NULL, '[]')", (str(self.root),)),
            ("INSERT INTO session VALUES (?, 'private-marker')", (path,))])
        with patch.dict(os.environ, {"OPENCODE_DB": "custom.db"}):
            self.assertEqual([r["path"] for r in discover()["workspaces"]], [path])
        with patch.dict(os.environ, {"OPENCODE_DB": ":memory:"}):
            self.assertEqual(discover()["workspaces"], [])
        with patch.dict(os.environ, {"OPENCODE_DB": "absent.db"}):
            self.assertEqual(discover()["workspaces"], [])

    def test_hermes_windows_current_and_legacy_homes(self):
        current, legacy = self.project("current-home"), self.project("legacy-home")
        self.sqlite(self.root / ".hermes/state.db", "CREATE TABLE sessions (cwd TEXT);", [("INSERT INTO sessions VALUES (?)", (legacy,))])
        with patch.dict(os.environ, {"HERMES_HOME": ""}), patch("autoswarm.desk.workspace_sources.sys.platform", "win32"):
            self.assertEqual([r["path"] for r in discover()["workspaces"]], [legacy])
            self.sqlite(self.root / "local/hermes/state.db", "CREATE TABLE sessions (cwd TEXT);", [("INSERT INTO sessions VALUES (?)", (current,))])
            self.assertEqual([r["path"] for r in discover()["workspaces"]], [current])
        with patch.dict(os.environ, {"HERMES_HOME": str(self.root / "absent-profile")}):
            self.assertEqual(discover()["workspaces"], [])

    def test_copilot_yaml_covers_missing_index_rows_and_is_not_executed(self):
        path = self.project("it's # a project")
        root = self.root / "copilot/session-state"
        for name, value in [("plain", path), ("double", json.dumps(path)), ("single", "'" + path.replace("'", "''") + "'")]:
            directory = root / name
            directory.mkdir(parents=True)
            (directory / "workspace.yaml").write_text(f"cwd: {value}\nsummary: private-marker\n", encoding="utf-8")
        # A literal # after whitespace in YAML must be quoted to be a path.
        (root / "plain/workspace.yaml").write_text("cwd: " + json.dumps(path) + " # metadata\n", encoding="utf-8")
        self.sqlite(self.root / "copilot/session-store.db", "CREATE TABLE sessions (cwd TEXT); INSERT INTO sessions VALUES (NULL);")
        value = discover()
        self.assertEqual([r["path"] for r in value["workspaces"]], [path])
        (root / "unsafe").mkdir()
        (root / "unsafe/workspace.yaml").write_text('cwd: !!python/object/apply:os.system ["bad"]', encoding="utf-8")
        self.assertEqual(discover(), value)

    def test_kimi_remote_scopes_are_excluded_and_grok_hash_paths_are_supported(self):
        path = self.project("original path")
        self.write(self.root / "kimi/kimi.json", {"work_dirs": [{"path": path, "kaos": "local"}, {"path": str(self.root / "remote"), "kaos": "ssh"}, None]})
        directory = self.root / "grok/sessions/long-path-hash"
        directory.mkdir(parents=True)
        (directory / ".cwd").write_text(path, encoding="utf-8")
        value = discover()
        self.assertEqual(len(value["workspaces"]), 1)
        self.assertEqual(value["workspaces"][0]["providers"], ["grok", "kimi"])

    def test_nanobot_config_and_recent_favorite_projects(self):
        main, recent = self.project("configured"), self.project("recent")
        self.write(self.root / ".nanobot/config.json", {"agents": {"defaults": {"workspace": main}}, "providers": {"secret": "private-marker"}})
        self.write(self.root / ".nanobot/webui/workspace-state.json", {"recent_projects": [main, recent], "favorite_projects": [recent]})
        value = discover()
        self.assertEqual({r["path"] for r in value["workspaces"]}, {main, recent})
        self.assertNotIn("private-marker", json.dumps(value))

    def test_jiuwen_current_registry_is_authoritative_and_hidden_projects_skipped(self):
        path = self.project("legacy")
        self.write(self.root / "jiuwen/agent/projects.json", {"projects": [{"name": "Legacy", "project_dir": path}]})
        self.assertEqual(discover()["workspaces"][0]["name"], "Legacy")
        self.write(self.root / "jiuwen/profile/agent/projects.json", {"projects": [{"name": "Hidden", "project_dir": path, "hidden": True}]})
        self.assertEqual(discover()["workspaces"], [])
        with patch.dict(os.environ, {"JIUWENSWARM_DATA_LAYOUT": "legacy"}):
            self.assertEqual(discover()["workspaces"][0]["name"], "Legacy")

    def test_bad_extra_sources_do_not_hide_valid_projects(self):
        path = self.project("valid")
        self.write(self.root / "kimi/kimi.json", {"work_dirs": [{"path": path}]})
        for relative in ["data/muse/session-index.db", "data/opencode/opencode.db", "hermes/state.db"]:
            file = self.root / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("private-marker", encoding="utf-8")
        self.write(self.root / "dsh/storages/workspace.json", {"unit": [], "tables": {"workspaces": []}})
        value = discover()
        self.assertEqual([r["path"] for r in value["workspaces"]], [path])
        self.assertEqual({w["provider"] for w in value["warnings"]}, {"opencode", "muse", "hermes"})
        self.assertNotIn("private-marker", json.dumps(value))

    def test_codebuddy_jsonc_keeps_strings_intact(self):
        path = self.project("quoted project")
        config = self.root / "codebuddy/.codebuddy.json"
        config.parent.mkdir()
        config.write_text('/* native config */' + json.dumps({"projects": {path: {"url": "https://example.com/a,}"}}}).replace('}}}', '},},}'), encoding="utf-8")
        value = discover()
        self.assertEqual([r["path"] for r in value["workspaces"]], [path])
        self.assertEqual(value["warnings"], [])

    def test_named_multi_root_projects_merge_sources_without_reading_history(self):
        extension = self.project("扩展 & tools")
        nested = self.project("webpage")
        self.write(self.codex / ".codex-global-state.json", {"local-projects": {
            "one": {"name": "Reading extension", "rootPaths": [extension, nested], "secret": "not returned"}},
            "thread-project-assignments": {"private": "not returned"}})
        self.write(self.claude / ".claude.json", {"projects": {extension: {"history": "not returned"}}, "oauthToken": "not returned"})
        # No transcripts are needed; even invalid history must be left alone.
        history = self.codex / "sessions" / "private.jsonl"
        history.parent.mkdir()
        history.write_text("not JSON", encoding="utf-8")
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.root.rglob("*") if p.is_file()}
        value = discover()
        rows = {row["path"]: row for row in value["workspaces"]}
        self.assertEqual(set(rows), {extension, nested})
        self.assertEqual(rows[extension], {"path": extension, "name": "Reading extension", "names": {"codex": "Reading extension"}, "providers": ["codex", "claude-code"], "available": True})
        self.assertNotIn("not returned", json.dumps(value))
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.root.rglob("*") if p.is_file()})

    def test_legacy_roots_and_labels_have_no_eight_project_limit(self):
        paths = [self.project(f"project-{n}") for n in range(12)]
        self.write(self.codex / ".codex-global-state.json", {"electron-saved-workspace-roots": paths + [paths[0]],
                   "electron-workspace-root-labels": {paths[0]: "Custom title"}})
        value = discover()
        self.assertEqual(len(value["workspaces"]), 12)
        self.assertEqual(value["workspaces"][0]["name"], "Custom title")
        self.write(self.codex / ".codex-global-state.json", {"local-projects": {}, "electron-saved-workspace-roots": paths})
        self.assertEqual(discover()["workspaces"], [])

    def database(self, version=5):
        self.codex.mkdir(exist_ok=True)
        db = sqlite3.connect(self.codex / f"state_{version}.sqlite")
        self.addCleanup(db.close)
        db.executescript("CREATE TABLE projects (id TEXT PRIMARY KEY, name TEXT, position INTEGER);"
                         "CREATE TABLE project_roots (project_id TEXT, path TEXT, position INTEGER);")
        return db

    def test_current_database_supersedes_stale_json_and_returns_only_project_columns(self):
        path, second = self.project("current"), self.project("second")
        self.write(self.codex / ".codex-global-state.json", {"electron-saved-workspace-roots": [self.project("removed")]})
        db = self.database()
        db.execute("INSERT INTO projects VALUES ('p', 'Current project', 0)")
        db.executemany("INSERT INTO project_roots VALUES ('p', ?, ?)", [(path, 0), (second, 1)])
        db.execute("CREATE TABLE threads (private_text TEXT)")
        db.execute("INSERT INTO threads VALUES ('private marker')")
        db.commit()
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.codex.iterdir() if p.is_file()}
        value = discover()
        self.assertEqual({row["path"] for row in value["workspaces"]}, {path, second})
        self.assertTrue(all(row["name"] == "Current project" for row in value["workspaces"]))
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.codex.iterdir() if p.is_file()})
        self.assertNotIn("private marker", json.dumps(value))
        db.execute("DELETE FROM project_roots")
        db.commit()
        self.assertEqual(discover()["workspaces"], [], 'an empty registry must not resurrect removed projects')

    def test_newest_database_and_unsupported_or_damaged_schema(self):
        self.database(5)
        self.database(10)
        path = self.project("legacy")
        self.write(self.codex / ".codex-global-state.json", {"electron-saved-workspace-roots": [path]})
        self.assertEqual(discover()["workspaces"], [])
        # A newer state version without project tables uses legacy JSON.
        with sqlite3.connect(self.codex / 'state_11.sqlite') as db:
            db.execute('CREATE TABLE unrelated (value TEXT)')
        db.close()
        self.assertEqual(discover()["workspaces"][0]["path"], path)
        (self.codex / 'state_12.sqlite').write_bytes(b'not a database')
        self.assertEqual(discover()["warnings"], [{"provider": "codex", "code": "workspace_registry_unavailable"}])

    def test_live_wal_projects_are_visible_without_changing_database_or_wal(self):
        path = self.project("live")
        db = self.database()
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA wal_autocheckpoint=0")
        db.execute("INSERT INTO projects VALUES ('p', 'Live project', 0)")
        db.execute("INSERT INTO project_roots VALUES ('p', ?, 0)", (path,))
        db.commit()
        files = [self.codex / "state_5.sqlite", self.codex / "state_5.sqlite-wal"]
        before = [(p.read_bytes(), p.stat().st_mtime_ns) for p in files]
        self.assertEqual(discover()["workspaces"][0]["path"], path)
        self.assertEqual(before, [(p.read_bytes(), p.stat().st_mtime_ns) for p in files])

    def test_missing_folders_visible_but_relative_and_remote_paths_excluded(self):
        missing = str(self.root / "gone")
        self.write(self.codex / ".codex-global-state.json", {"local-projects": [{"name": "Moved", "rootPaths": [missing, "relative/path", "ssh://host/project", 123, None, "bad\0path"]}]})
        self.assertEqual(discover()["workspaces"], [{"path": missing, "name": "Moved", "names": {"codex": "Moved"}, "providers": ["codex"], "available": False}])

    def test_bad_source_does_not_hide_other_agents_or_expose_diagnostics(self):
        path = self.project("good")
        self.codex.mkdir()
        (self.codex / ".codex-global-state.json").write_text('{"private": bad-secret}', encoding="utf-8")
        self.write(self.claude / ".claude.json", {"projects": {path: {}}})
        value = discover()
        self.assertEqual(value["workspaces"][0]["path"], path)
        self.assertEqual(value["warnings"], [{"provider": "codex", "code": "workspace_registry_unavailable"}])
        self.assertNotIn("secret", json.dumps(value))

    def test_missing_registries_create_nothing(self):
        self.assertEqual(discover(), {"workspaces": [], "warnings": []})
        self.assertEqual(list(self.root.iterdir()), [])

    def test_default_homes_and_custom_homes_are_kept_separate(self):
        default, custom = self.project("default"), self.project("custom")
        self.write(self.root / ".codex/.codex-global-state.json", {"local-projects": {"one": {"rootPaths": [default]}}})
        self.write(self.root / ".claude.json", {"projects": {default: {}}})
        self.write(self.codex / ".codex-global-state.json", {"local-projects": {"one": {"rootPaths": [custom]}}})
        with patch("autoswarm.desk.workspaces.Path.home", return_value=self.root):
            self.assertEqual([r["path"] for r in discover()["workspaces"]], [custom])
            with patch.dict(os.environ, {"CODEX_HOME": "", "CLAUDE_CONFIG_DIR": ""}):
                rows = discover()["workspaces"]
                self.assertEqual([r["path"] for r in rows], [default])
                self.assertEqual(rows[0]["providers"], ["codex", "claude-code"])

    def test_unknown_shapes_are_ignored_and_bom_is_supported(self):
        for state in ({"local-projects": [None, 4, {"rootPaths": "bad"}], "electron-saved-workspace-roots": {}},
                      {"local-projects": None, "electron-saved-workspace-roots": [None, {}], "electron-workspace-root-labels": []}):
            self.write(self.codex / ".codex-global-state.json", state)
            self.write(self.claude / ".claude.json", {"projects": []})
            self.assertEqual(discover()["workspaces"], [])
        path = self.project("bom")
        (self.claude / ".claude.json").write_text(json.dumps({"projects": {path: {}}}), encoding="utf-8-sig")
        self.assertEqual(discover()["workspaces"][0]["path"], path)

    def test_directory_aliases_merge(self):
        target = self.project("target")
        alias = self.root / "alias"
        try:
            alias.symlink_to(target, target_is_directory=True)
        except OSError:
            self.skipTest("Directory symlinks unavailable")
        self.write(self.codex / ".codex-global-state.json", {"electron-saved-workspace-roots": [target, str(alias)]})
        self.assertEqual(len(discover()["workspaces"]), 1)

    def test_cli_is_read_only_and_does_not_need_an_agent_executable(self):
        path = self.project("cli")
        self.write(self.claude / ".claude.json", {"projects": {path: {}}})
        home = self.root / "absent-records"
        result = subprocess.run([sys.executable, "-m", "autoswarm", "--home", str(home), "desk", "workspaces"],
                                capture_output=True, text=True, encoding="utf-8", timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["data"]["workspaces"][0]["path"], path)
        self.assertFalse(home.exists())
