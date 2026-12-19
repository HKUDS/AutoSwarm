import test from 'node:test';
import assert from 'node:assert/strict';
import { workspaceGroups, workspaceName } from '../renderer/workspace-view.mjs';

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
