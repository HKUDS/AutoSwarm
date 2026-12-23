// Discover native project folders in an isolated home; no real agents or histories.
const { _electron: electron } = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path'), fs = require('node:fs');
const { spawnSync } = require('node:child_process');
const { python, until } = require('./helpers.cjs');
const root = path.resolve(__dirname, '../..'), output = path.join(root, '.tmp-test/desk-ui');
fs.mkdirSync(output, { recursive: true });
const temp = fs.mkdtempSync(path.join(output, 'workspaces-'));
const home = path.join(temp, 'records'), user = path.join(temp, 'user');
const codex = path.join(user, '.codex'), claude = path.join(user, '.claude');
for (const dir of [home, codex, claude]) fs.mkdirSync(dir, { recursive: true });
const folder = name => { const dir = path.join(temp, name); fs.mkdirSync(dir); return dir; };
const extension = folder('extension & tools'), website = folder('website');
const extra = Array.from({ length: 28 }, (_, i) => folder('project-' + i));
const registry = path.join(codex, '.codex-global-state.json');
const writeProjects = roots => fs.writeFileSync(registry, JSON.stringify({
  'local-projects': { extension: { name: '<Reading & tools>', rootPaths: roots } }
}));
writeProjects([extension, website, ...extra, path.join(temp, 'missing')]);
fs.writeFileSync(path.join(claude, '.claude.json'), JSON.stringify({ projects: { [extension]: {} } }));
fs.writeFileSync(path.join(home, 'config.json'), JSON.stringify({ providers: Object.fromEntries(
  ['codex', 'claude-code'].map(id => [id, { command: [python, path.join(root, 'tests/fixtures/provider.py'), id] }])) }));
const env = { ...process.env, AUTOSWARM_DESK_PYTHON: python, AUTOSWARM_DESK_LANGUAGE: 'en',
  AUTOSWARM_DESK_USER_DATA: path.join(temp, 'preferences'), USERPROFILE: user, HOME: user,
  CODEX_HOME: codex, CLAUDE_CONFIG_DIR: claude };
Object.assign(env, { APPDATA: path.join(user, 'roaming'), LOCALAPPDATA: path.join(user, 'local'),
  OPENCODE_DB: '', JIUWENSWARM_DATA_LAYOUT: '', GEMINI_HOME: path.join(user, '.gemini'),
  XDG_CONFIG_HOME: path.join(user, '.config'), XDG_DATA_HOME: path.join(user, '.local/share'),
  COPILOT_HOME: path.join(user, '.copilot'), HERMES_HOME: path.join(user, '.hermes'),
  CODEBUDDY_CONFIG_DIR: user, KIMI_SHARE_DIR: path.join(user, '.kimi'), DSH_HOME: path.join(user, '.dsh'),
  GROK_HOME: path.join(user, '.grok'), JIUWENSWARM_DATA_DIR: path.join(user, '.jiuwenswarm') });
const json = (file, value) => { fs.mkdirSync(path.dirname(file), { recursive: true }); fs.writeFileSync(file, JSON.stringify(value)); };
json(path.join(user, '.codebuddy.json'), { projects: { [extension]: {} } });
json(path.join(env.GEMINI_HOME, 'config/projects/demo.json'), {
  projectResources: { resources: [{ gitFolder: { folderUri: require('node:url').pathToFileURL(extension).href } }] }
});
json(path.join(env.KIMI_SHARE_DIR, 'kimi.json'), { work_dirs: [{ path: extension }] });
json(path.join(user, '.nanobot/webui/workspace-state.json'), { recent_projects: [extension] });
json(path.join(env.DSH_HOME, 'storages/workspace.json'), { unit: { name: 'workspace', version: 2 }, tables: { workspaces: { one: { path: extension, title: 'Reading DSH' } } } });
json(path.join(env.JIUWENSWARM_DATA_DIR, 'profile/agent/projects.json'), { projects: [{ project_dir: extension, name: 'Reading Jiuwen' }] });
const cursorBase = process.platform === 'win32' ? env.APPDATA : process.platform === 'darwin' ? path.join(user, 'Library/Application Support') : env.XDG_CONFIG_HOME;
json(path.join(cursorBase, 'Cursor/User/workspaceStorage/one/workspace.json'), { folder: require('node:url').pathToFileURL(extension).href });
const grokCwd = path.join(env.GROK_HOME, 'sessions/long-path-hash/.cwd');
fs.mkdirSync(path.dirname(grokCwd), { recursive: true }); fs.writeFileSync(grokCwd, extension);
const nativeIndexes = spawnSync(python, ['-c', [
  'from pathlib import Path', 'import sqlite3,sys', 'root=Path(sys.argv[1]); project=sys.argv[2]',
  'for file,column in [(".copilot/session-store.db","cwd"),(".hermes/state.db","cwd"),(".local/share/muse/session-index.db","workspace_root")]:',
  ' p=root/file; p.parent.mkdir(parents=True,exist_ok=True)',
  ' db=sqlite3.connect(p); db.execute(f"CREATE TABLE sessions ({column} TEXT)"); db.execute("INSERT INTO sessions VALUES (?)", (project,)); db.commit(); db.close()',
  'p=root/".local/share/opencode/opencode.db"; p.parent.mkdir(parents=True,exist_ok=True)',
  'db=sqlite3.connect(p); db.execute("CREATE TABLE project (id TEXT, worktree TEXT, name TEXT)"); db.execute("INSERT INTO project VALUES (?, ?, ?)", ("one",project,"Reading OpenCode")); db.commit(); db.close()'
].join('\n'), user, extension], { encoding: 'utf8', windowsHide: true });
assert.equal(nativeIndexes.status, 0, nativeIndexes.stderr);
for (const key of ['ELECTRON_RUN_AS_NODE', 'AUTOSWARM_HOME', 'CODEX_THREAD_ID', 'CLAUDE_SESSION_ID', 'AUTOSWARM_CALL_ID', 'AUTOSWARM_PARENT']) delete env[key];
const before = fs.readFileSync(registry, 'utf8');
let app;
(async () => {
  try {
    app = await electron.launch({ args: [path.join(root, 'desktop'), '--home=' + home, '--background'], env });
    const page = await app.firstWindow(), errors = [];
    await app.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows().forEach(w => w.webContents.setBackgroundThrottling(false)));
    page.on('pageerror', error => errors.push(error.message));
    await until(async () => (await page.evaluate(() => window.desk?.initial()))?.assistantSettings?.ready, 'Desk ready');
    const sidebarGroups = page.locator('.session-list .workspace-group');
    await until(async () => await sidebarGroups.count() === 6, 'projects appear automatically in Workspaces without opening the picker');
    const sidebarMore = page.locator('.session-list [data-workspace-page="more"]');
    const sidebarLess = page.locator('.session-list [data-workspace-page="less"]');
    assert.equal(new Set(await sidebarGroups.locator('.workspace-row small').allTextContents()).size, 6);
    await page.screenshot({ path: path.join(output, 'workspace-page.png') });
    for (const count of [18, 30, 31]) {
      await sidebarMore.click();
      assert.equal(await sidebarGroups.count(), count);
    }
    assert.equal(await sidebarMore.count(), 0);
    assert.equal(fs.existsSync(path.join(home, 'calls')), false, 'listing Workspaces starts no agent call');
    assert.equal(await sidebarGroups.filter({ has: page.locator('[data-new-workspace][disabled]') }).count(), 1);
    await sidebarLess.click();
    assert.equal(await sidebarGroups.count(), 6);
    // Filter sits beside Search and combines with it, without importing anything.
    const chooseFilter = async provider => {
      await page.locator('[data-menu="workspace-filter"]').click();
      await page.locator(`[data-workspace-provider="${provider}"]`).click();
    };
    await page.locator('[data-menu="workspace-filter"]').click();
    assert.equal(await page.locator('select#workspace-provider').count(), 0, 'filter uses the same menu components as the app');
    assert.equal(await page.locator('.workspace-filter-menu [aria-checked="true"]').innerText(), 'All agents');
    await page.keyboard.press('ArrowDown');
    assert.equal(await page.evaluate(() => document.activeElement.dataset.workspaceProvider), 'antigravity');
    await page.keyboard.press('Escape');
    assert.equal(await page.locator('.workspace-filter-menu').count(), 0);
    await chooseFilter('claude-code');
    assert.equal(await sidebarGroups.count(), 1, 'shared project appears once for Claude Code');
    for (const provider of ['antigravity', 'opencode', 'cursor', 'copilot', 'muse', 'codebuddy', 'hermes', 'nanobot', 'dsh', 'grok', 'kimi', 'jiuwen']) {
      await chooseFilter(provider);
      assert.equal(await sidebarGroups.count(), 1, provider + ' discovers and filters the shared project without its CLI');
    }
    await chooseFilter('codex');
    assert.equal(await sidebarGroups.count(), 6);
    assert.equal(await sidebarGroups.filter({ hasText: 'project-9' }).count(), 0);
    await page.locator('[data-action="search"]').click();
    await page.locator('#search').fill('project-9');
    assert.equal(await sidebarGroups.count(), 1);
    await chooseFilter('claude-code');
    assert.equal(await sidebarGroups.count(), 0, 'search and agent filters combine');
    await page.locator('#search').fill('');
    await chooseFilter('');
    await page.locator('[data-action="search"]').click();
    await page.locator('aside .new-session').click();
    await page.locator('[data-menu="workspace"]').click();
    const rows = page.locator('.workspace-menu [data-pick-workspace]');
    await until(async () => await rows.count() === 6, 'picker starts with six projects');
    const query = page.locator('#workspace-query');
    await query.fill('project-9');
    assert.equal(await rows.count(), 1);
    assert.match(await rows.innerText(), /project-9/);
    await query.fill('');
    assert.equal(await rows.count(), 6);
    for (const count of [18, 30, 31]) {
      await page.locator('.workspace-menu [data-workspace-page="more"]').click();
      assert.equal(await rows.count(), count);
    }
    const shared = rows.filter({ hasText: 'extension & tools' });
    assert.equal(await shared.count(), 1, 'shared folders are combined');
    assert.match(await shared.innerText(), /Codex · Claude Code/);
    assert.match(await shared.innerText(), /<Reading & tools>/, 'names are plain text');
    assert.equal(await rows.filter({ hasText: 'Folder unavailable' }).isDisabled(), true);
    await page.locator('.workspace-menu [data-workspace-page="less"]').click();
    assert.equal(await rows.count(), 6);
    assert.equal(fs.readFileSync(registry, 'utf8'), before);
    assert.equal(fs.existsSync(path.join(home, 'calls')), false, 'discovery starts no agent call');
    await shared.click();
    assert.equal(await page.locator('[data-menu="workspace"]').getAttribute('title'), 'Workspace · ' + extension);
    assert.match(await page.locator('[data-menu="workspace"]').innerText(), /<Reading & tools>/, 'project title replaces folder basename beside Claude Code');
    // Reopening reads changes made by the native agent app.
    const added = folder('新项目');
    writeProjects([extension, added]);
    await page.locator('[data-menu="workspace"]').click();
    await until(async () => await rows.count() === 2, 'updated registry on reopen');
    assert.match(await rows.allTextContents().then(items => items.join(' ')), /新项目/);
    await query.evaluate(input => {
      input.value = 'xin';
      input.dispatchEvent(new InputEvent('input', { bubbles: true, isComposing: true }));
    });
    assert.equal(await rows.count(), 2, 'do not replace the input during composition');
    await query.evaluate(input => {
      input.value = '新项目';
      input.dispatchEvent(new CompositionEvent('compositionend', { bubbles: true }));
    });
    assert.equal(await rows.count(), 1);
    assert.equal(await rows.getAttribute('data-pick-workspace'), added);
    await query.fill('');
    // Refresh while open, then a damaged source: other sources still work.
    writeProjects([website]);
    await page.locator('.workspace-menu [data-action="refresh-workspaces"]').click();
    await until(async () => (await rows.allTextContents()).some(text => text.includes('website')), 'refresh');
    fs.writeFileSync(registry, '{invalid-private-marker');
    await page.locator('.workspace-menu [data-action="refresh-workspaces"]').click();
    await until(async () => await page.locator('.workspace-menu [role="status"]').count(), 'source warning');
    assert.equal(await rows.count(), 1);
    assert.doesNotMatch(await page.locator('.workspace-menu').innerText(), /private-marker/);
    // Current Codex versions use SQLite; it wins over stale or damaged JSON.
    const setup = spawnSync(python, ['-c', [
      'import sqlite3,sys',
      'db=sqlite3.connect(sys.argv[1])',
      'db.executescript("CREATE TABLE projects (id TEXT, name TEXT, position INTEGER); CREATE TABLE project_roots (project_id TEXT, path TEXT, position INTEGER);")',
      'db.execute("INSERT INTO projects VALUES (?, ?, 0)", ("p", "Current Codex project"))',
      'db.execute("INSERT INTO project_roots VALUES (?, ?, 0)", ("p", sys.argv[2]))',
      'db.commit(); db.close()'
    ].join('\n'), path.join(codex, 'state_5.sqlite'), website], { encoding: 'utf8', windowsHide: true });
    assert.equal(setup.status, 0, setup.stderr);
    await page.locator('.workspace-menu [data-action="refresh-workspaces"]').click();
    await until(async () => await rows.count() === 2 && await page.locator('.workspace-menu [role="status"]').count() === 0, 'current Codex database');
    assert.match((await rows.allTextContents()).join(' '), /Current Codex project/);
    // A project can be used straight from Workspaces, even with no Desk history.
    await page.locator('[data-menu="workspace"]').click();
    const websiteGroup = sidebarGroups.filter({ hasText: 'Current Codex project' });
    await websiteGroup.locator('.workspace-new').click();
    assert.equal(await page.locator('[data-menu="workspace"]').getAttribute('title'), 'Workspace · ' + website);
    assert.match(await page.locator('[data-menu="workspace"]').innerText(), /Current Codex project/);
    await page.locator('[data-menu="workspace-filter"]').click();
    const filterBounds = await page.locator('.workspace-filter-menu').boundingBox();
    const sidebarBounds = await page.locator('#app > aside').boundingBox();
    assert.ok(filterBounds.x >= sidebarBounds.x && filterBounds.x + filterBounds.width <= sidebarBounds.x + sidebarBounds.width, 'filter stays inside the sidebar');
    await page.screenshot({ path: path.join(output, 'workspaces.png') });
    await page.locator('.theme-toggle').click();
    await page.locator('[data-menu="workspace-filter"]').click();
    await page.screenshot({ path: path.join(output, 'workspaces-dark.png') });
    await page.locator('[data-workspace-provider=""]').click();
    await page.locator('#session-input').fill('workspace integration fixture');
    await page.locator('#session-form button[type="submit"]').click();
    const call = await until(async () => {
      const frame = await page.evaluate(() => window.desk.initial());
      return Object.values(frame.data.calls).find(c => c.task.workspace === website && c.task.provider === 'claude-code');
    }, 'Claude Code using a project discovered from Codex');
    assert.equal(call.task.workspace, website);
    await until(async () => await websiteGroup.locator('[data-session]').count() === 1, 'session nested under its existing project');
    assert.equal(await sidebarGroups.count(), 2, 'starting a session does not duplicate its workspace');
    assert.match(await page.locator('.header-chips').innerText(), /Current Codex project/, 'conversation header uses the project title');
    await until(() => fs.existsSync(path.join(home, 'calls', call.id, 'result.json')), 'fixture session finished');
    await page.locator('aside .new-session').click();
    await page.locator('[data-menu="workspace"]').click();
    const overlap = rows.filter({ hasText: website });
    await until(async () => await overlap.count() === 1, 'recent and saved paths appear only once');
    assert.equal(await rows.first().getAttribute('data-pick-workspace'), website);
    assert.equal(await overlap.evaluateAll(buttons => buttons.every(button => !button.disabled)), true);
    fs.renameSync(website, path.join(temp, 'moved-website'));
    await page.locator('.workspace-menu [data-action="refresh-workspaces"]').click();
    await until(async () => await overlap.filter({ hasText: 'Folder unavailable' }).count() > 0, 'discovery sees moved project');
    assert.equal(await overlap.isDisabled(), true);
    assert.deepEqual(errors, []);
    console.log('PASS: automatic Workspaces list, agent and search filters, shared paths, multiple roots, escaping, selection, refresh, source failures and starting Claude Code directly under a Codex project.');
  } catch (error) { console.error(error); process.exitCode = 1; }
  finally { await app?.close().catch(() => {}); }
})();
