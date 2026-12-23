import test from 'node:test';
import assert from 'node:assert/strict';
import { workspaceGroups, workspaceName, workspacePage } from '../renderer/workspace-view.mjs';

const project = (path, name, providers = ['codex'], available = true) => ({ path, name, providers, available });
const session = (path, provider = 'claude-code', name = 'Fix highlighting') => ({
  name, provider, members: [{ provider }], latest: { task: { workspace: path } }
});

test('native projects appear without Desk sessions; shared paths and existing sessions merge', () => {
  const groups = workspaceGroups([
    project('D:\\Extension', 'Reading extension'),
    project('d:/extension/', 'Same folder', ['claude-code']),
    project('D:\\Other', 'Other project', ['codex'], false)
  ], [session('d:/EXTENSION')], { windows: true });
  assert.equal(groups.length, 2);
  assert.equal(groups[0].name, 'Reading extension');
  assert.equal(groups[0].sessions.length, 1);
  assert.deepEqual(groups[0].providers.sort(), ['claude-code', 'codex']);
  assert.equal(groups[1].available, false);
  assert.deepEqual(groups[1].sessions, []);
});

test('agent and text filters compose across project names, paths, sources and session titles', () => {
  const projects = [project('/ext', 'Reading extension'), project('/site', 'Website', ['claude-code']), project('/shared', 'Shared', ['codex', 'claude-code'])];
  assert.deepEqual(workspaceGroups(projects, [], { provider: 'codex' }).map(g => g.path), ['/ext', '/shared']);
  assert.deepEqual(workspaceGroups(projects, [], { provider: 'claude-code', search: 'web' }).map(g => g.path), ['/site']);
  assert.deepEqual(workspaceGroups(projects, [], { provider: 'codex', search: 'web' }), []);
  const groups = workspaceGroups(projects, [session('/ext')], { search: 'highlight' });
  assert.equal(groups.length, 1);
  assert.equal(groups[0].path, '/ext');
  assert.equal(groups[0].sessions.length, 1);
  assert.equal(workspaceGroups(projects, [session('/else')], { provider: 'claude-code' }).length, 3);
});

test('case-sensitive paths and same-named folders remain distinct; unknown workspace differs from root', () => {
  const projects = [project('/a/Project', 'Same'), project('/a/project', 'Same')];
  assert.equal(workspaceGroups(projects, []).length, 2);
  const external = { ...session('unused'), external: true, binding: { workspace: '/' } };
  assert.deepEqual(workspaceGroups([], [external, session('')]).map(g => g.path), ['/', '']);
});

test('use project names, preferring the main agent when names conflict', () => {
  const projects = [{ ...project('D:\\website', 'Reading extension', ['codex', 'claude-code']),
    names: { codex: 'Reading extension', 'claude-code': 'Browser reader' } }];
  assert.equal(workspaceName(projects, 'd:/WEBSITE/', 'codex', true), 'Reading extension');
  assert.equal(workspaceName(projects, 'D:\\website', 'claude-code', true), 'Browser reader');
  assert.equal(workspaceName(projects, 'D:\\website', 'cursor', true), 'Reading extension');
  assert.equal(workspaceName(projects, 'D:\\unknown', 'codex', true), 'unknown');
  assert.equal(workspaceGroups(projects, [], { mainProvider: 'claude-code' })[0].name, 'Browser reader');
  assert.equal(workspaceGroups(projects, [session('D:\\website', 'codex')], { mainProvider: 'claude-code' })[0].name, 'Reading extension');
  assert.equal(workspaceGroups(projects, [], { search: 'browser' }).length, 1, 'alternate names are searchable');
  const noClaudeTitle = [{ ...projects[0], names: { codex: 'Reading extension' } }];
  assert.equal(workspaceName(noClaudeTitle, 'D:\\website', 'claude-code'), 'Reading extension', 'an unnamed source does not replace a recorded title with website');
});

test('page distinct folders six at first and twelve more at a time, after search and provider filtering', () => {
  const catalog = Array.from({length: 500}, (_, i) => project('/src/' + i, 'Demo ' + i, [i === 499 ? 'antigravity' : 'codex']));
  const groups = workspaceGroups(catalog, []);
  for (const [expansions, count, more] of [[0, 6, 12], [1, 18, 12], [2, 30, 12], [41, 498, 2], [42, 500, 0]]) {
    const page = workspacePage(groups, expansions);
    assert.equal(page.items.length, count);
    assert.equal(page.more, more);
    assert.equal(page.collapsible, expansions > 0);
    assert.deepEqual(page.items, groups.slice(0, count));
  }
  for (const filters of [{search: '/src/499'}, {search: 'demo 499'}, {provider: 'antigravity'}]) {
    const page = workspacePage(workspaceGroups(catalog, [], filters));
    assert.deepEqual(page.items.map(g => g.path), ['/src/499']);
    assert.equal(page.more, 0);
  }
  assert.equal(workspacePage(workspaceGroups([], [])).items.length, 0);
  assert.equal(workspacePage(groups.slice(0, 6)).more, 0);
});

test('keep current and running Desk workspaces visible even beyond the first page', () => {
  const recent = Array.from({length: 12}, (_, i) => ({...session('/' + i), id: 's' + i, done: i < 10}));
  const groups = workspaceGroups([project('/0', 'Shared')], recent);
  assert.deepEqual(workspacePage(groups, 0, 's9').items.map(g => g.path), ['/9', '/10', '/11', '/0', '/1', '/2']);
  const busy = workspaceGroups([], recent.map(s => ({...s, done: false})));
  assert.equal(workspacePage(busy).items.length, 12);
  assert.equal(workspacePage(busy).more, 0);
});

test('picker preserves recent order, deduplicates paths and labels matching roots before filtering', () => {
  const projects = [project('/a/ui', 'Web'), project('/b/ui', 'Web'), project('/b/api', 'Web')];
  const recent = ['/b/api', '/folder', '/b/api/'];
  const rows = workspaceGroups(projects, [], {recent});
  assert.deepEqual(rows.map(w => w.path), ['/b/api','/folder','/a/ui','/b/ui']);
  assert.equal(rows[0].recent, true);
  assert.deepEqual(rows[0].providers, ['codex']);
  assert.equal(rows[2].hint, 'a/ui');
  assert.equal(rows[3].hint, 'b/ui');
  assert.equal(workspaceGroups(projects, [], {recent, search: 'a/ui'})[0].hint, 'a/ui');
  assert.equal(workspaceGroups(projects, [], {recent, search: 'folder'})[0].name, 'folder');
});
