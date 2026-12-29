import json
import threading
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from autoswarm import engine, messages
from autoswarm.records import Records, SwarmError, _open_record, _replace_record, read_json, write_json


class AtomicRecordTests(unittest.TestCase):
    def test_optional_scan_skips_damaged_tasks_without_hiding_direct_read_errors(self):
        with tempfile.TemporaryDirectory() as temporary:
            records = Records(temporary)
            damaged = records.call("call_01") / "task.json"
            damaged.parent.mkdir(parents=True)
            readable = records.call("call_02")
            task = {"call_id": "call_02", "provider": "codex", "workspace": temporary, "parent": {"session_id": "mine"}}
            write_json(readable / "task.json", task)
            for data, error in [(b'{"call_id":', json.JSONDecodeError), (b'\xff', UnicodeDecodeError)]:
                with self.subTest(data=data):
                    damaged.write_bytes(data)
                    self.assertEqual(list(records.calls(skip_unreadable=True)), [(readable, task)])
                    with self.assertRaises(error):
                        list(records.calls())
                    with self.assertRaises(error):
                        records.require("call_01")
            for invalid in (None, ["not a task"], {"parent": task["parent"]}, task):
                with self.subTest(invalid=invalid):
                    write_json(damaged, invalid)
                    self.assertEqual(list(records.calls(skip_unreadable=True)), [(readable, task)])
                    self.assertEqual(list(records.calls(task["parent"], skip_unreadable=True)), [(readable, task)])
                    with self.assertRaises(SwarmError) as raised:
                        records.require("call_01")
                    self.assertEqual(raised.exception.code, "invalid_task_record")

    def test_bad_fields_do_not_break_listing_approvals_or_parent_hooks(self):
        from autoswarm import cli
        from autoswarm.hooks import pending_calls
        with tempfile.TemporaryDirectory() as temporary:
            records = Records(temporary)
            mine = records.call("call_02")
            task = {"call_id": "call_02", "provider": "codex", "workspace": temporary,
                    "parent": {"host": "claude-code", "session_id": "mine"}}
            write_json(mine / "task.json", task)
            broken = records.call("call_01") / "task.json"
            invalid = [
                ("provider", None), ("provider", 5), ("provider", " "), ("workspace", None),
                ("workspace", []), ("workspace", ""), ("parent", "bad"), ("parent", []),
                ("agent_id", {}), ("controller_id", []), ("native_session_id", {}), ("created_at", 7)
            ]
            for field, value in invalid:
                with self.subTest(field=field, value=value):
                    entry = dict(task, call_id="call_01")
                    if value is None:
                        del entry[field]
                    else:
                        entry[field] = value
                    write_json(broken, entry)
                    self.assertEqual(list(records.calls(skip_unreadable=True)), [(mine, task)])
                    self.assertEqual([d for d, _ in pending_calls(records, "mine")], [mine])
                    self.assertEqual([c["call_id"] for c in cli.dispatch(cli.parse_args(["calls"]), records)], ["call_02"])
                    self.assertEqual(cli.dispatch(cli.parse_args(["approvals"]), records), [])
                    with self.assertRaisesRegex(SwarmError, field):
                        list(records.calls())
                    with self.assertRaisesRegex(SwarmError, field):
                        cli.dispatch(cli.parse_args(["inspect", "call_01"]), records)

    def test_invalid_directory_is_skipped_before_read_and_missing_task_is_not_corruption(self):
        with tempfile.TemporaryDirectory() as temporary:
            records = Records(temporary)
            pending = records.call("call_01")
            pending.mkdir(parents=True)
            backup = pending.parent / "call_backup" / "task.json"
            write_json(backup, {"call_id": "call_backup", "provider": "codex", "workspace": temporary})
            warnings = []
            with patch("autoswarm.records.read_json", wraps=read_json) as reader:
                self.assertEqual(list(records.calls(skip_unreadable=True, on_error=lambda path, e: warnings.append((path, e.code)))), [])
                self.assertEqual([call.args[0] for call in reader.call_args_list], [pending / "task.json"])
            self.assertEqual(warnings, [(backup, "invalid_call_id")])
            for call_id, code in (("call_backup", "invalid_call_id"), ("call_01", "call_not_found")):
                with self.assertRaises(SwarmError) as raised:
                    records.require(call_id)
                self.assertEqual(raised.exception.code, code)

    def test_optional_history_scan_skips_unreadable_records_but_direct_access_fails(self):
        with tempfile.TemporaryDirectory() as temporary:
            records = Records(temporary)
            private = records.call("call_01")
            readable = records.call("call_02")
            write_json(private / "task.json", {"call_id": "call_01"})
            valid = {"call_id": "call_02", "provider": "codex", "workspace": temporary}
            write_json(readable / "task.json", valid)
            original = read_json
            def read_with_private_history(path, default=None):
                if path.parent == private:
                    raise PermissionError("Private history from another security context")
                return original(path, default)
            with patch("autoswarm.records.read_json", side_effect=read_with_private_history):
                self.assertEqual(list(records.calls(skip_unreadable=True)), [(readable, valid)])
                with self.assertRaises(PermissionError):
                    list(records.calls())
                with self.assertRaises(PermissionError):
                    records.require("call_01")

    def test_hook_pending_scan_skips_unreadable_unrelated_history(self):
        from autoswarm.hooks import pending_calls
        with tempfile.TemporaryDirectory() as temporary:
            records = Records(temporary)
            private = records.call("call_01")
            mine = records.call("call_02")
            parent = {"host": "claude-code", "session_id": "session-a"}
            write_json(private / "task.json", {"call_id": "call_01"})
            write_json(mine / "task.json", {"call_id": "call_02", "provider": "codex", "workspace": temporary, "parent": parent})
            original = read_json
            def read_with_private_history(path, default=None):
                if path.parent == private:
                    raise PermissionError("[WinError 5] Access is denied")
                return original(path, default)
            with patch("autoswarm.records.read_json", side_effect=read_with_private_history):
                self.assertEqual([d for d, _ in pending_calls(records, "session-a", include_submitted=True)], [mine])

    def test_receive_collects_completed_call_despite_unreadable_unrelated_history(self):
        with tempfile.TemporaryDirectory() as temporary:
            records = Records(temporary)
            controller = "main_" + "a" * 32
            write_json(messages.agent_path(records, controller) / "agent.json", {"agent_id": controller})
            private = records.call("call_01")
            directory = records.call("call_02")
            write_json(private / "task.json", {"call_id": "call_01"})
            write_json(directory / "task.json", {"call_id": "call_02", "provider": "codex", "workspace": temporary})
            result = {"call_id": "call_02", "outcome": "completed", "content": "collected"}
            write_json(directory / "result.json", result)
            original = read_json
            def read_with_private_history(path, default=None):
                if path.parent == private:
                    raise PermissionError("Private history from another security context")
                return original(path, default)
            with patch("autoswarm.records.read_json", side_effect=read_with_private_history):
                self.assertEqual(engine.receive(records, ["call_02"], controller=controller), [result])
            self.assertTrue((directory / "received.json").exists())

    def test_listing_and_peer_wait_skip_unreadable_unrelated_history(self):
        from autoswarm import cli
        with tempfile.TemporaryDirectory() as temporary:
            records = Records(temporary)
            controller = "main_" + "a" * 32
            write_json(messages.agent_path(records, controller) / "agent.json", {"agent_id": controller})
            peer, message_id = "main_" + "c" * 32, "msg_" + "b" * 32
            sent = {"kind": "agent_message", "message_id": message_id, "from": controller, "to": peer, "content": "question", "interrupt": False, "reply_to": None, "created_at": "2026-11-18T00:00:00+00:00"}
            write_json(messages.agent_path(records, peer) / "messages" / message_id / "message.json", sent)
            private = records.call("call_01")
            directory = records.call("call_02")
            write_json(private / "task.json", {"call_id": "call_01"})
            write_json(directory / "task.json", {"call_id": "call_02", "provider": "codex", "workspace": temporary, "controller_id": controller})
            write_json(directory / "result.json", {"call_id": "call_02", "outcome": "completed", "content": "listed"})
            original = read_json
            def read_with_private_history(path, default=None):
                if path.parent == private:
                    raise PermissionError("[WinError 5] Access is denied")
                return original(path, default)
            with patch("autoswarm.records.read_json", side_effect=read_with_private_history):
                self.assertEqual([value["call_id"] for value in cli.dispatch(cli.parse_args(["calls"]), records)], ["call_02"])
                self.assertEqual(cli.dispatch(cli.parse_args(["approvals"]), records), [])
                self.assertEqual(messages.wait(records, message_id, sender=controller, block=False), [])
                with self.assertRaises(PermissionError):
                    cli.dispatch(cli.parse_args(["approvals", "call_01"]), records)

    def test_open_reader_keeps_snapshot_without_blocking_atomic_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "结果🐝.json"
            write_json(path, {"content": "previous"})
            failures = []
            def publish():
                try:
                    write_json(path, {"content": "完整结果🐝"})
                except BaseException as error:
                    failures.append(error)
            writer = threading.Thread(target=publish, daemon=True)
            try:
                with _open_record(path) as snapshot:
                    writer.start()
                    writer.join(10)  # Test harness only.
                    self.assertFalse(writer.is_alive(), "A record reader blocked atomic publication")
                    self.assertEqual(json.load(snapshot), {"content": "previous"})
            finally:
                writer.join(10)
            self.assertEqual(failures, [])
            self.assertEqual(read_json(path), {"content": "完整结果🐝"})

    def test_read_retries_native_sharing_conflict(self):
        import io
        error = PermissionError("Windows sharing violation")
        error.winerror = 32
        with patch("autoswarm.records._open_record", side_effect=[error, io.StringIO('{"content":"完整结果🐝"}')]) as opener:
            self.assertEqual(read_json(Path("decision.json")), {"content": "完整结果🐝"})
            self.assertEqual(opener.call_count, 2)

    def test_read_does_not_retry_real_access_denial(self):
        error = PermissionError("Access denied")
        error.winerror = 5
        with patch("autoswarm.records._open_record", side_effect=error) as opener:
            with self.assertRaises(PermissionError):
                read_json(Path("decision.json"))
            self.assertEqual(opener.call_count, 1)

    def test_windows_reader_conflict_retries_without_publishing_partial_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "result.json"
            write_json(path, {"content": "previous"})
            attempts = []
            def conflict_once(source, destination):
                attempts.append(source)
                if len(attempts) == 1:
                    self.assertEqual(read_json(path), {"content": "previous"})
                    error = PermissionError("Windows sharing violation")
                    error.winerror = 32
                    raise error
                return _replace_record(source, destination)
            with patch("autoswarm.records._replace_record", side_effect=conflict_once):
                write_json(path, {"content": "完整结果🐝"})
            self.assertEqual(read_json(path), {"content": "完整结果🐝"})
            self.assertEqual(len(attempts), 2)
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_real_access_denial_does_not_loop_or_replace_the_previous_result(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "result.json"
            write_json(path, {"content": "previous"})
            error = PermissionError("Access denied")
            error.winerror = 5
            with patch("autoswarm.records._replace_record", side_effect=error) as replace:
                with self.assertRaises(PermissionError):
                    write_json(path, {"content": "new"})
                self.assertEqual(replace.call_count, 1)
            self.assertEqual(read_json(path), {"content": "previous"})
            self.assertEqual(list(path.parent.iterdir()), [path])
