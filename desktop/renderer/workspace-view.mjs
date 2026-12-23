// Merge the native project catalog with Desk sessions before searching or filtering.
export function workspaceKey(path, windows = false) {
  let value = String(path || '');
  if (windows) value = value.replaceAll('\\', '/').toLowerCase();
  return value.replace(/\/+$/, '') || (value.startsWith('/') ? '/' : '');
}

export function workspaceName(workspaces, path, provider, windows = false) {
  const row = workspaces.find(workspace => workspaceKey(workspace.path, windows) === workspaceKey(path, windows));
  return row?.names?.[provider] || row?.name || String(path || '').replace(/[\\/]+$/, '').split(/[\\/]/).pop() || path;
}

// Distinguish same-named roots with the shortest unambiguous path suffix.
function labelRoots(groups) {
  const byName = new Map();
  for (const group of groups) {
    const name = group.name.toLowerCase();
    if (!name) continue;
    if (!byName.has(name)) byName.set(name, []);
    byName.get(name).push(group);
  }
  for (const roots of byName.values()) {
    if (roots.length < 2) continue;
    const parts = roots.map(g => g.path.split(/[\\/]/).filter(Boolean));
    for (let depth = 1; ; depth++) {
      const hints = parts.map(p => p.slice(-depth).join('/'));
      if (new Set(hints).size === roots.length || parts.every(p => p.length <= depth)) {
        roots.forEach((g, i) => { g.hint = hints[i] || g.path; });
        break;
      }
    }
  }
}

export function workspaceGroups(workspaces, sessions, { windows = false, search = '', provider = '', mainProvider = '', recent = [], agentNames = {} } = {}) {
  const key = path => workspaceKey(path, windows);
  const groups = new Map();
  const get = path => {
    const id = key(path);
    if (!groups.has(id)) groups.set(id, { path, name: '', names: {}, providers: [], available: true, sessions: [] });
    return groups.get(id);
  };
  const addProviders = (group, values) => {
    for (const value of values) if (value && !group.providers.includes(value)) group.providers.push(value);
  };
  // Desk sessions and recent directories already arrive newest first.
  for (const path of recent) get(path).recent = true;
  for (const session of sessions) {
    const group = get((session.external ? session.binding?.workspace : session.latest?.task.workspace) || '');
    group.sessions.push(session);
    addProviders(group, [session.provider, ...session.members.map(member => member.provider)]);
  }
  for (const workspace of workspaces) {
    const group = get(workspace.path);
    group.name ||= workspace.name;
    for (const [agent, title] of Object.entries(workspace.names || {})) group.names[agent] ||= title;
    group.available = workspace.available;
    addProviders(group, workspace.providers);
  }
  const query = search.trim().toLowerCase();
  for (const group of groups.values()) {
    group.name = group.names[group.sessions[0]?.provider || mainProvider] || group.name || group.path.split(/[\\/]/).filter(Boolean).at(-1) || group.path;
  }
  labelRoots(groups.values());
  return [...groups.values()].filter(group => !provider || group.providers.includes(provider)).flatMap(group => {
    if (!query || [group.path, group.name, ...Object.values(group.names), ...group.providers, ...group.providers.map(p => agentNames[p])].join(' ').toLowerCase().includes(query)) return [group];
    const matched = group.sessions.filter(session => session.name.toLowerCase().includes(query));
    return matched.length ? [{ ...group, sessions: matched }] : [];
  });
}

// Page only after matching the complete catalog. Never hide a live or selected session.
export function workspacePage(groups, expansions = 0, selected = null) {
  const pinned = [], rest = [];
  for (const group of groups) {
    const active = group.sessions.some(s => s.done === false || (selected && s.id === selected));
    (active ? pinned : rest).push(group);
  }
  const initial = Math.max(6, pinned.length);
  const limit = initial + 12 * expansions;
  return {
    items: pinned.concat(rest.slice(0, limit - pinned.length)),
    more: Math.min(12, Math.max(0, groups.length - limit)),
    collapsible: expansions > 0 && groups.length > initial
  };
}
