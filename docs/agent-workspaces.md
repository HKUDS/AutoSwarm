# Projects from agents in AutoSwarm Desk

The sidebar's **Workspaces** list automatically includes local projects registered
by all 14 supported agents, even when they have no AutoSwarm sessions yet:
Codex, Claude Code, OpenCode, Cursor, Copilot CLI, Muse Code, CodeBuddy, Hermes,
nanobot, DeepSeek Harness, Grok Build, Kimi Code, Antigravity and JiuwenSwarm.
Each folder in a project is listed separately. Identical paths and directory
aliases are combined, including folders already used by Desk sessions. Different
folders with the same project name show a short path to distinguish them. Hover a project to see its path
and source agents. Missing folders remain visible but cannot start a session.
Project chips and conversation headers use the recorded project name rather than
the folder basename. When agents record different titles for the same folder, the
main agent's title wins; a source without a recorded title keeps the available
project title. The path remains available on hover.

Click an unused project, or the **+** beside any project, to open a new-session
draft with that folder selected. Choose any main agent and send the first message
to start a new session there. The session appears under the same workspace.
There is no export, import or registration step.

The filter button beside Search opens a themed menu with agent icons and a check
beside the current selection, using the same controls as the main-agent menu.
**All agents** shows
everything; choosing an agent shows workspaces discovered from that agent or used
by its Desk sessions. Search also matches project names and paths and combines
with the agent filter. Sessions from other agents in a matching workspace remain
visible. The new-session picker merges these projects with recent directories.

Both lists start with six projects. **Show more** adds up to 12 at a time.
**Show less** restores the initial list. The sidebar keeps all matching running
and selected projects visible, even if there are more than six. Both searches
filter the full catalog before pagination. Desk activity sets the order of
recent workspaces. Other folders use native project update times when available,
then project name and path. Unavailable folders sort last in the native catalog.

The list is read when Desk connects, when its window regains focus, and every
30 seconds while visible. **Refresh projects** beside Search reads it immediately;
opening the directory menu or its **Refresh** button also reads it again.

## Sources and scope

`autoswarm desk workspaces` returns the same read-only catalog for Desk:

- Codex Desktop: the newest numbered `$CODEX_HOME/state_*.sqlite` (default home
  `~/.codex`), opened in read-only mode. Reads names, paths and optional
  `updated_at_ms` from the `projects` and `project_roots` tables. A recognized empty registry remains empty.
  Older versions without these tables fall back to `.codex-global-state.json`:
  `local-projects` entries (`name` and `rootPaths`), and
  `electron-saved-workspace-roots` with optional `electron-workspace-root-labels`.
- Claude Code: `$CLAUDE_CONFIG_DIR/.claude.json`, or `~/.claude.json` when the
  variable is unset. Reads only paths from the `projects` mapping. Claude Code's
  [configuration documentation](https://code.claude.com/docs/en/settings)
  describes its per-project state and custom config directory.
- CodeBuddy: `$CODEBUDDY_CONFIG_DIR/.codebuddy.json`, or `~/.codebuddy.json`.
  Reads the `projects` keys; JSON comments and trailing commas are supported.
  See the official [local configuration format](https://www.codebuddy.ai/docs/cli/mcp)
  and [project-state description](https://www.codebuddy.ai/docs/cli/cli-reference).
- Cursor: `User/workspaceStorage/*/workspace.json` below `%APPDATA%/Cursor`
  on Windows, `~/Library/Application Support/Cursor` on macOS, or
  `$XDG_CONFIG_HOME/Cursor` (default `~/.config/Cursor`) on Linux. Reads local
  `folder` URIs and `.code-workspace` references, including their relative folders
  and JSON comments. Remote URIs are excluded. These are editor workspaces, not
  proof that Cursor Agent has run there. The descriptor format follows
  [VS Code's workspace storage](https://github.com/microsoft/vscode/blob/main/src/vs/platform/storage/electron-main/storageMain.ts).
- OpenCode: `$XDG_DATA_HOME/opencode/opencode.db` (default data root
  `~/.local/share`, including on Windows). Honors `OPENCODE_DB`; `:memory:`
  yields no saved projects. Reads project names/worktrees, worktree and older
  project-directory records, sandbox directories, optional `time_updated`
  and directory metadata in `session` or `session_v2`.
  Without the database, reads older `storage/project/*.json` project metadata.
  Channel-specific databases require `OPENCODE_DB`; other channels are not mixed.
  See [data roots](https://github.com/anomalyco/opencode/blob/dev/packages/util/src/global-roots.ts),
  [database selection](https://github.com/anomalyco/opencode/blob/dev/packages/cli/src/database-path.ts)
  and [project schema](https://github.com/anomalyco/opencode/blob/dev/packages/core/src/project/sql.ts).
- Copilot CLI: `$COPILOT_HOME` (default `~/.copilot`), reading only distinct
  `sessions.cwd` values in `session-store.db` and top-level `cwd` scalars in
  `session-state/*/workspace.yaml`. The metadata files also cover sessions not
  indexed yet. No event logs or conversation titles are read. See GitHub's
  [configuration-directory reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference).
  YAML tags, aliases and block scalars are ignored; no YAML is executed.
- Muse Code: `$XDG_DATA_HOME/muse/session-index.db` (default
  `~/.local/share/muse/session-index.db`), reading only distinct
  `sessions.workspace_root` values. Uses the existing index without rebuilding
  it or scanning session logs. The location and field were verified against the
  official `1.4.25-R9361.1` Windows artifact from Meta's
  [published launcher](https://dev.meta.ai/install.ps1); the
  [changelog](https://dev.meta.ai/docs/muse-code/changelog) describes the native
  session index. This private schema may change.
- Hermes: `$HERMES_HOME/state.db`, otherwise `%LOCALAPPDATA%/hermes/state.db`
  on Windows or `~/.hermes/state.db` elsewhere; older Windows `~/.hermes` is
  used only when the current default database is absent. Reads only distinct
  `sessions.cwd` values. See [home/profile resolution](https://github.com/NousResearch/hermes-agent/blob/main/hermes_constants.py)
  and [session schema](https://github.com/NousResearch/hermes-agent/blob/main/persistence/sqlite/_schema_ddl.py).
- nanobot: `~/.nanobot/config.json` (`agents.defaults.workspace`, otherwise an
  existing `~/.nanobot/workspace`) and `~/.nanobot/webui/workspace-state.json`
  (`recent_projects` and `favorite_projects`). CLI-selected instance homes and
  separate Nanobot Desktop runtimes are not inferred. See the
  [workspace registry](https://github.com/HKUDS/nanobot/blob/main/nanobot/webui/workspaces.py).
- DeepSeek Harness: `$DSH_HOME/storages/workspace.json` (default `~/.dsh`),
  reading `path` and `title` from `tables.workspaces` in the `workspace` unit.
  Uses the shipped JSON backend; custom backend/config overlays are not evaluated.
  See [default storage configuration](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/bundle/base/cordis.patch.yml)
  and [workspace schema](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/workspace/workspace/src/spec.ts).
- Grok Build: `$GROK_HOME/sessions/*` (default `~/.grok`). Decodes native
  URL-encoded cwd directory names, or reads the `.cwd` metadata sidecar for
  long paths; lossy slugs are never guessed. See the
  [native path encoding](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-config/src/paths.rs).
- Kimi Code: `$KIMI_SHARE_DIR/kimi.json` (default `~/.kimi/kimi.json`), reading
  `work_dirs[].path` only for the local `kaos` scope. See
  [directory metadata](https://github.com/MoonshotAI/kimi-cli/blob/main/src/kimi_cli/metadata.py).
- Antigravity uses `$GEMINI_HOME` (default `~/.gemini`). Desk reads named roots
  from `config/projects/*.json`, including [multiple folders](https://github.com/google-antigravity/antigravity-cli/issues/1108)
  and [Git folders](https://github.com/google-antigravity/antigravity-cli/issues/309).
  For folders used without a named project, Desk reads only the distinct
  [workspace URIs](https://github.com/google-antigravity/antigravity-cli/issues/1006)
  in the `conversation_summaries` table of `antigravity-cli/conversation_summaries.db`
  and `antigravity/conversation_summaries.db`. Only local file URIs are accepted.
- JiuwenSwarm: `$JIUWENSWARM_DATA_DIR/profile/agent/projects.json`, default
  `~/.jiuwenswarm/profile/agent/projects.json` (`JIUWENSWARM_HOME` selects the
  parent of `.jiuwenswarm`). Reads visible `projects[].project_dir` and `name`.
  Falls back to the older `agent/projects.json` only when the current file is
  absent; `JIUWENSWARM_DATA_LAYOUT=legacy` selects it explicitly. Enterprise
  tenant directories are not enumerated. See the
  [project store](https://github.com/openJiuwen-ai/jiuwenswarm/blob/main/jiuwenswarm/server/runtime/session/project_store.py)
  and [layout](https://github.com/openJiuwen-ai/jiuwenswarm/blob/main/jiuwenswarm/common/paths.py).

Custom environment directories select that profile only. No other profiles,
remote machines or WSL installations are searched. Agent-specific CLI arguments,
custom editor user-data directories and unlisted storage layouts are not inferred.
An agent with no recorded local project metadata contributes no folders; a
discovery reader does not guarantee that every native session has an index entry.
These registries are
native implementation details and can change; unknown entries are skipped.
Missing registries are normal for an uninstalled agent. An unreadable or malformed
registry produces a source warning while other sources remain available.

This catalog describes saved local projects, including projects visible in an
agent's project list. It does not infer which windows or agent processes are
currently running. It does not enumerate arbitrary folders on disk, read
conversation transcripts, execute agents, spend model calls, import sessions or
modify native configuration. Only names, paths, source agents and directory
availability are returned. Other fields in native configuration never reach the
renderer. Discovery does not grant filesystem access; starting a conversation
keeps the agent's existing permission behavior.

## Implementation and validation

`src/autoswarm/desk/workspaces.py` merges discovery, with agent-specific readers
in `workspace_sources.py`. The Desk CLI exposes it;
Electron calls the CLI through a fixed IPC operation. The renderer receives the
catalog automatically for the sidebar and on demand for the directory menu. Demo and browser
preview do not access native projects. Reconnecting or changing record profiles
discards the in-memory list and any outstanding discovery response.

Backend regression tests are in `tests/desk/test_workspaces.py`, including an
all-provider coverage check and a shared-folder fixture for all 14 sources. The Electron
scenario `desktop/tests/workspaces.cjs` uses isolated native registries, tests the
automatic sidebar list, combined filters, selection and refresh, and verifies that
viewing projects starts no agent calls. `desktop/tests/workspace-view.test.mjs`
covers merging native projects with Desk sessions and path identity.

## Related upstream work

[PR #93](https://github.com/HKUDS/AutoSwarm/pull/93) proposes finding Codex
conversations by a known project path and title. This catalog adds project-folder
selection in Desk and does not add conversation lookup or continuation.
