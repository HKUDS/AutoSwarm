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

export function workspaceGroups(workspaces, sessions, { windows = false, search = '', provider = '', mainProvider = '' } = {}) {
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
  // Keep active/recent Desk groups first, then the sorted native catalog.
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
  for (const group of groups.values()) group.name = group.names[group.sessions[0]?.provider || mainProvider] || group.name;
  return [...groups.values()].filter(group => !provider || group.providers.includes(provider)).flatMap(group => {
    if (!query || [group.path, group.name, ...Object.values(group.names), ...group.providers].join(' ').toLowerCase().includes(query)) return [group];
    const matched = group.sessions.filter(session => session.name.toLowerCase().includes(query));
    return matched.length ? [{ ...group, sessions: matched }] : [];
  });
}
