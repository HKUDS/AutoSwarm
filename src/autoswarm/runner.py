"""One runner owns one invocation, its process, final result and native return."""
from __future__ import annotations

import hashlib
from contextlib import ExitStack
import os
import subprocess
import threading
import time

from . import platform
from .hosts import deliver
from .native import Native, Output
from .messages import Mailbox, finished, issue
from .providers import OWNED_SERVERS
from .records import Records, now, read_json, write_json

STOP_GRACE = 15.0  # Seconds a stopped agent has to exit before it is ended outright.
OUTPUT_GRACE = 2.0  # Seconds to wait for more output once the agent itself has exited.
CODEX_CLOSE_GRACE = 5.0  # Only after the last turn and stdin EOF, never a task timeout.


def execute(records: Records, call_id: str) -> int:
    directory, _ = records.require(call_id)
    with platform.session_lease(directory / "runner.lock"):
        return _execute(records, call_id)


def _execute(records: Records, call_id: str) -> int:
    directory, task = records.require(call_id)
    handle = {"pid": os.getpid(), "identity": platform.identity(os.getpid()), "runner_lock": str(directory / "runner.lock"), "started_at": now(), "native_session_id": task.get("native_session_id"), "phase": "startup", "account": platform.account()}
    write_json(directory / "handle.json", handle)
    result = {"call_id": call_id, "agent_id": task["agent_id"], "controller_id": task["controller_id"], "provider": task["provider"], "native_session_id": task.get("native_session_id"), "outcome": "failed", "content": "", "error": None, "artifacts": [], "finished_at": None}
    result["requested_selection"] = {key: task[key] for key in ("model", "effort") if task.get(key) is not None}
    process = None
    session_lock = None
    cancelled = False
    native = None
    mailbox = None
    handle_lock = threading.Lock()
    output = Output(session_id=task.get("native_session_id"))
    environment = ExitStack()
    try:
        if (directory / "cancel.json").exists():
            cancelled = True
        else:
            if task.get("native_session_id"):
                key = hashlib.sha256((task["provider"] + ":" + task["native_session_id"]).encode()).hexdigest()
                path = records.home / "session-locks" / key
                session_lock = platform.session_lease(path)
            env = dict(os.environ)
            # Existing credentials/config stay native. Caller identity must not
            # be inherited as the identity of a newly created child. Codex's
            # registered-Core flag is also app-local; standalone CLIs use their
            # own native sandbox launcher, with the same permission settings.
            for name in ("AUTOSWARM_PARENT", "CODEX_THREAD_ID", "CLAUDE_SESSION_ID", "CLAUDECODE", "CODEX_WINDOWS_REGISTERED_CORE"):
                env.pop(name, None)
            env["AUTOSWARM_CALL_ID"] = call_id
            env["AUTOSWARM_HOME"] = str(records.home)
            from .providers import opencode_environment
            env = opencode_environment(task, env)
            from .permissions import environment as permission_environment
            env = permission_environment(task, env)
            from .selection import native_environment
            env = environment.enter_context(native_environment(task, env))
            from .capture import Capture
            capture = Capture(directory, records.config(), task["provider"], task.get("native_transport"))
            environment.callback(capture.close)
            with (directory / "stderr.log").open("wb") as stderr, (directory / "stdout.log").open("wb") as stdout_log:
                process = subprocess.Popen(task["command"], cwd=task["workspace"], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr, **platform.detached_options())
                handle["child_pid"] = process.pid
                write_json(directory / "handle.json", handle)
                failure = []

                def session_changed(value):
                    progress(handle["phase"] if task["provider"] == "opencode" and task.get("native_transport") != "acp" else "execution", native_session_id=value)

                def progress(phase, **details):
                    with handle_lock:
                        value = {**handle, "phase": phase, **details}
                        if value != handle:
                            handle.update(value)
                            write_json(directory / "handle.json", handle)

                native = Native(records, task, process, output, session_changed, progress)
                native.tap = capture
                mailbox = Mailbox(records, task, native)

                def read_output():
                    try:
                        for raw in process.stdout:
                            if released.is_set():
                                return
                            heard[0] = time.monotonic()
                            if task["provider"] == "opencode" and task.get("native_transport") != "acp":
                                stdout_log.write(raw)
                                stdout_log.flush()
                            else:
                                capture.write(raw)
                            native.feed(raw.decode("utf-8", errors="replace"))
                        if (task["provider"] != "opencode" or task.get("native_transport") == "acp") and not (output.terminal or output.cancelled):
                            failure.append("Native output closed before a final result; inspect stderr.log")
                    except BaseException as error:
                        output.error_code = getattr(error, "code", "native_protocol_error")
                        failure.append(str(error))

                heard, released = [0.0], threading.Event()
                reader = threading.Thread(target=read_output, daemon=True)
                reader.start()
                native.start()
                closing, deadline = False, 0.0
                close_deadline = 0.0
                forced_close_code = None
                while process.poll() is None:
                    if cancelled and time.monotonic() > deadline:
                        # Stopped but still running (it ignored the request or its stop signal): end it outright.
                        platform.stop_child(process, force=True)
                        deadline = time.monotonic() + STOP_GRACE
                    if not cancelled and close_deadline and time.monotonic() > close_deadline:
                        forced_close_code = platform.stop_child(process, force=True)
                        close_deadline = time.monotonic() + STOP_GRACE
                    if (directory / "cancel.json").exists() and not cancelled:
                        cancelled, deadline = True, time.monotonic() + STOP_GRACE
                        if task["provider"] == "kimi" and native.ready and not native.turn_done.is_set():
                            # Kimi launches shells in independent process groups.
                            # Cancel the turn, then close its native session before
                            # killing ACP; background tools otherwise outlive it.
                            progress("cancelling")
                            try:
                                native.interrupt(lambda error: failure.append(str(error)))
                            except Exception as error:
                                failure.append(str(error))
                        else:
                            platform.stop_child(process)
                    if cancelled and native.turn_done.is_set():
                        if task["provider"] == "kimi":
                            if not closing:
                                closing = True
                                native.request("session/close", {"sessionId": output.session_id},
                                               lambda _: platform.stop_child(process))
                        else:
                            platform.stop_child(process)
                    if failure or native.broker.errors:
                        failure.extend(native.broker.errors)
                        platform.stop_child(process)
                    if not cancelled and not failure and not closing:
                        at_boundary = native.turn_done.is_set()
                        try:
                            if native.adapter and hasattr(native.adapter, "poll"):
                                native.adapter.poll()
                            mailbox.poll()
                            at_boundary = native.turn_done.is_set()
                            complete = native.turn_done.is_set() and mailbox.boundary()
                        except Exception as error:
                            mailbox.failed(error)
                            complete = at_boundary or native.turn_done.is_set()
                            if complete and not output.terminal and not output.error:
                                output.error = "Could not continue the native conversation: " + str(error)
                        if complete:
                            closing = True
                            native.finished.set()
                            native.end_input()
                            if task["provider"] in OWNED_SERVERS:
                                platform.stop_child(process)
                            elif task["provider"] == "codex":
                                close_deadline = time.monotonic() + CODEX_CLOSE_GRACE
                    time.sleep(0.1)
                # Its output ends when every holder of the pipe has closed it. A process the agent started and
                # left running (a server, a watcher) can inherit the pipe on Windows and hold it as long as it
                # lives, so the turn would never end and could not be stopped (issue #86). Once the agent has
                # exited, read what it wrote, then stop waiting when nothing more arrives.
                heard[0] = time.monotonic()
                while reader.is_alive() and time.monotonic() - heard[0] < OUTPUT_GRACE:
                    reader.join(0.1)
                released.set()
                if native.work:
                    native.work.join()
                failure.extend(native.broker.errors)
                if not reader.is_alive():
                    process.stdout.close()  # Not while the reader holds it (closing would wait for that read).
                preserved_original = False
                if not cancelled and mailbox.saved is not None and (failure or output.error or not output.terminal):
                    # The task already produced a successful native result.
                    # A later communication turn must not erase that result.
                    error = output.error or (failure[0] if failure else "Native communication turn did not complete")
                    mailbox.failed(error)
                    write_json(directory / "communication-error.json", {"error": error, "at": now()})
                    failure.clear()
                    preserved_original = True
                result["exit_code"] = process.returncode
                # A final Codex reply alone does not excuse an independent process failure.
                forced_close = forced_close_code is not None and process.returncode == forced_close_code
                success_exit = preserved_original or process.returncode == 0 or forced_close or (task["provider"] in OWNED_SERVERS and output.terminal)
                result["outcome"] = "cancelled" if cancelled or output.cancelled else ("completed" if success_exit and not output.error and not failure and output.terminal else "failed")
                result["error"] = output.error or (failure[0] if failure else None)
                if output.error_code:
                    result["error_code"] = output.error_code
                if result["outcome"] == "failed" and not result["error"]:
                    result["error"] = f"Provider exited with code {process.returncode}" if process.returncode else "Provider returned no recognized final event"
                    if output.finish_reason:
                        result["error"] += f" (last native finish reason: {output.finish_reason}; see stderr.log)"
                if output.finish_reason:
                    result["finish_reason"] = output.finish_reason
                if output.permission_denials:
                    result["permission_denials"] = output.permission_denials
        if cancelled:
            result["outcome"] = "cancelled"
        result["content"] = output.content
        result["native_session_id"] = output.session_id
    except BaseException as error:
        result["error"] = str(error)
        result["error_code"] = getattr(error, "code", "execution_failed")
        result["content"] = output.content
        result["native_session_id"] = output.session_id
        if process and process.poll() is None:
            platform.stop_child(process)
            process.wait()
    finally:
        if native:
            native.close()
        environment.close()
        if session_lock:
            session_lock.close()
        result["finished_at"] = now()
        if result.get("error"):
            result["diagnostics"] = {"phase": handle.get("phase"), "command": task["command"], "workspace": task["workspace"], "directory": str(directory)}
        write_json(directory / "result.json", result)
    try:
        from .messages import location, pending, receipt
        handed = [*native.initial_messages, *(mailbox.active_messages if mailbox else [])] if native else []
        # A call started to handle messages may end before handing them over: the native session could
        # not be resumed, or the user stopped it. Those messages then wait for the user. Left pending,
        # the end of this call would start another for them at once, meeting the same failure again and
        # again (issue #83: Codex refusing a thread another process holds, many calls a second).
        unhanded = ([m for m in pending(records, task["agent_id"]) if m.get("created_at", "") <= task["created_at"]]
                    if task.get("message_only") and not handed and result["outcome"] in {"failed", "cancelled"} else [])
        if result["outcome"] == "failed":
            code = "native_session_busy" if result.get("error_code") == "native_session_busy" else "native_message_failed"
            for message in [*handed, *unhanded]:
                state = read_json(location(records, message["message_id"]) / "delivery.json", {}).get("state")
                if state != "delivered":
                    issue(records, task["agent_id"], message, code, result.get("error") or "Native call failed while handling this message")
            issue(records, task["agent_id"], None, result.get("error_code", "child_failed"), result.get("error") or "Child failed; inspect its retained call records")
        else:
            for message in unhanded:
                receipt(records, message, "needs_attention", call_id=call_id, error_code="stopped",
                        error="Stopped before this message reached the agent; send it again to continue.")
        finished(records, task)
    except Exception as error:
        # Even a record/delivery failure must not hide the completed call.
        write_json(directory / "communication-error.json", {"error": str(error), "at": now()})
    receipt = deliver(records, call_id)
    # Connection loss is recoverable. No retry count or task deadline is added.
    # Permanent binding/protocol errors remain explicit and can be redelivered.
    while receipt.get("retryable") and not (directory / "received.json").exists() and not (directory / "cancel.json").exists():
        time.sleep(0.5)
        receipt = deliver(records, call_id)
    return 0
