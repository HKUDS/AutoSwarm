<div align="center">

<h1>
  <img src="docs/assets/autoswarm/AutoSwarm-logo.png" width="48" height="48" align="absmiddle" alt="AutoSwarm logo">
  AutoSwarm: Unify All Your Agents. Break Context Barriers.
</h1>

[简体中文](README.zh-CN.md)

[![Paper](https://img.shields.io/badge/Paper-arXiv-B31B1B?style=flat&logo=arxiv&logoColor=white)](https://arxiv.org/abs/2610.33048) [![Feishu](https://img.shields.io/badge/Feishu-Group-E9DBFC?style=flat)](./COMMUNICATION.md) [![WeChat](https://img.shields.io/badge/WeChat-Group-C5EAB4?style=flat&logo=wechat&logoColor=white)](./COMMUNICATION.md)

[![Download AutoSwarm for Windows](https://img.shields.io/badge/Download-AutoSwarm%20Desk%20for%20Windows-4176E6?style=for-the-badge)](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-Setup.exe) [![Download AutoSwarm for Mac (Apple silicon)](https://img.shields.io/badge/Download-macOS%20%28Apple%20silicon%29-4176E6?style=for-the-badge)](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-mac-arm64.dmg) [![Download AutoSwarm for Mac (Intel)](https://img.shields.io/badge/Download-macOS%20%28Intel%29-4176E6?style=for-the-badge)](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-mac-x64.dmg)

</div>

**New:** **AutoSwarm Desktop Released** — All Your Agents in One Private Workspace

One window to coordinate agents, share context, review approvals, and track progress.

Watch all your agents work together for you. [What AutoSwarm does](desktop/README.md)

<div align="center">

<a href="https://trendshift.io/repositories/82651?utm_source=repository-badge&amp;utm_medium=badge&amp;utm_campaign=badge-repository-82651" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/repositories/82651" alt="HKUDS%2FAutoSwarm | Trendshift" width="250" height="55"/></a>

</div>

<p align="center">
  <a href="docs/assets/autoswarm/community-warm-carbon.png"><img src="docs/assets/autoswarm/community-warm-carbon.png" width="900" alt="AutoSwarm was starred by people affiliated with the companies, universities and research institutes shown here."></a>
</p>

## Why AutoSwarm?
  
**No single agent can do everything. You don’t need another agent—you need all your agents working as one.**

Different agents come with different:
- 🛠️ **Capabilities** — coding, research, browsing, office work, writing, computer use, and social networking;
- 🧠 **Context and Memory** — each agent maintains its own context, with little or no sharing across agents;
- ⚙️ **Tools and Workflows** — each agent follows its own interaction patterns and execution process;
- 🌐 **Data and Application Ecosystems** — agents are connected to different platforms, services, files, and data.

Today, you are forced to switch interfaces, repeat information, coordinate subtasks, and manually combine results.

**AutoSwarm turns fragmented agents into one coordinated team.**

Give AutoSwarm a task once. It unifies all your agents into one coordinated team:
- **Selects the right agents** based on their capabilities;
- **Shares context and memory** across agents;
- **Connects complementary tools** and workflows;
- **Bridges data** and application ecosystems;
- **Runs tasks in parallel** for faster execution;
- **Coordinates agent collaboration** and keeps everyone aligned;
- **Verifies and synthesizes results** into one coherent answer.

<p align="center">
  <img
    src="docs/assets/desk/AutoSwarm_Desk.png"
    alt="AutoSwarm Desk"
    width="900"
  />
</p>

## 📰 News

- **2027-01-01** 🖥️ **[Desk 0.1.4](https://github.com/HKUDS/AutoSwarm/releases/tag/desk-v0.1.4)** — Desk now keeps same-name attachments, skips damaged records when listing tasks, and lets you load earlier steps past oversized events.
- **2026-12-30** 🛠️ **[Desk event history](https://github.com/HKUDS/AutoSwarm/pull/103)** — The source build keeps complete events at page boundaries and lets you load earlier steps past an oversized event, even while a task is running.
- **2026-12-29** 🛠️ **[Task history fix](https://github.com/HKUDS/AutoSwarm/pull/102)** — The source build skips damaged task records when listing calls or checking approvals. Opening a damaged record still reports the error.
- **2026-12-28** 📎 **[Attachment fix](https://github.com/HKUDS/AutoSwarm/pull/101)** — The source build now preserves all files when attachment names collide and cleans up incomplete batches after a copy error.
- **2026-12-24** 🖥️ **[Desk 0.1.3](https://github.com/HKUDS/AutoSwarm/releases/tag/desk-v0.1.3)** — Desk for Windows and macOS now finds projects across 14 agents, adds Antigravity, and fixes Codex shutdown delays.

<details>
<summary>Earlier news</summary>

- **2026-12-23** 📂 **[Projects from 14 agents](https://github.com/HKUDS/AutoSwarm/pull/95)** — Desk finds local projects from agents including Antigravity. Browse six at first, show 12 more at a time, or search the full list to start a new session.
- **2026-12-21** 🛠️ **[Codex shutdown fix](https://github.com/HKUDS/AutoSwarm/pull/96)** — If Codex stays open for five seconds after its final reply, AutoSwarm stops it and keeps the result. Unexpected nonzero exits still count as failures.
- **2026-12-18** 💬 **[Resume past conversations](https://github.com/HKUDS/AutoSwarm/pull/99)** — The AutoSwarm Skill now guides agents to find conversations by project and title or ID, then resume them using native tools.
- **2026-12-17** 🤖 **[Antigravity](https://github.com/HKUDS/AutoSwarm/pull/92)** — Our 14th agent is available from source. Sign in with `agy` to delegate tasks to Antigravity and follow up in the same session.
- **2026-12-14** 🛡️ **Desk security update** — Upgraded Electron to 45.7.0 and patched [dependencies flagged in #91](https://github.com/HKUDS/AutoSwarm/issues/91). The Send button now stays visible in narrow Mac windows.
- **2026-12-09** 🛠️ **Skill startup fix** — The [launcher command](https://github.com/HKUDS/AutoSwarm/commit/a341d06d782c8c73dacca9078b0e9e3c825747bb) now quotes paths with spaces so agents can run it as written.
- **2026-11-26** 🤖 **[Desk 0.1.2](https://github.com/HKUDS/AutoSwarm/releases/tag/desk-v0.1.2)** — Run WorkSwarm as one agent or a team. Turns no longer get stuck on “Stopping”, and the assistant remembers your scroll position.
- **2026-11-20** 🔎 **[Desk 0.1.1](https://github.com/HKUDS/AutoSwarm/releases/tag/desk-v0.1.1)** — Desk reads tool calls, replies and token usage directly from more agents’ session records.
- **2026-11-08** 🍎 **[Desk for macOS](desktop/README.md)** — Download Desk for [Apple silicon](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-mac-arm64.dmg) or [Intel](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-mac-x64.dmg) with Python included.
- **2026-11-06** 🖥️ **[Desk for Windows](https://github.com/HKUDS/AutoSwarm/releases/tag/desk-v0.1.0)** — Manage conversations and approvals in one window. The [installer](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-Setup.exe) includes Python and automatic updates.
- **2026-10-20** 🐝 **OpenOPC → AutoSwarm** — AutoSwarm v2 coordinates the agents you already use. The full [v1.0.0 source](autoswarm-v1.0.0/ARCHIVE.md) remains available.

</details>

<div align="center">

## 🤖 Agents AutoSwarm Can Call

<table width="100%">
  <tr>
    <td align="center" width="25%"><p><img src="docs/assets/agents/codex.svg" width="48" height="48" alt=""><br><strong>Codex</strong></p></td>
    <td align="center" width="25%"><p><img src="docs/assets/agents/claude-code.svg" width="48" height="48" alt=""><br><strong>Claude Code</strong></p></td>
    <td align="center" width="25%"><p><img src="docs/assets/agents/opencode.svg" width="48" height="48" alt=""><br><strong>OpenCode</strong></p></td>
    <td align="center" width="25%"><p><img src="docs/assets/agents/cursor.svg" width="48" height="48" alt=""><br><strong>Cursor</strong></p></td>
  </tr>
  <tr>
    <td align="center" width="25%"><p><img src="docs/assets/agents/copilot.svg" width="48" height="48" alt=""><br><strong>GitHub Copilot CLI</strong></p></td>
    <td align="center" width="25%"><p><img src="docs/assets/agents/muse.svg" width="48" height="48" alt=""><br><strong>Meta Muse Code</strong></p></td>
    <td align="center" width="25%"><p><img src="docs/assets/agents/codebuddy.svg" width="48" height="48" alt=""><br><strong>CodeBuddy</strong></p></td>
    <td align="center" width="25%"><p><img src="docs/assets/agents/hermes.svg" width="48" height="48" alt=""><br><strong>Hermes</strong></p></td>
  </tr>
  <tr>
    <td align="center" width="25%"><p><img src="docs/assets/agents/nanobot.png" width="48" height="48" alt=""><br><strong>Nanobot</strong></p></td>
    <td align="center" width="25%"><p><img src="docs/assets/agents/dsh.svg" width="48" height="48" alt=""><br><strong>DeepSeek Harness</strong></p></td>
    <td align="center" width="25%"><p><img src="docs/assets/agents/grok.svg" width="48" height="48" alt=""><br><strong>Grok Build</strong></p></td>
    <td align="center" width="25%"><p><img src="docs/assets/agents/kimi.png" width="48" height="48" alt="Kimi Code logo"><br><strong>Kimi Code</strong></p></td>
  </tr>
  <tr>
    <td align="center" width="25%"><p><img src="docs/assets/agents/jiuwen.svg" width="48" height="48" alt=""><br><strong>WorkSwarm</strong></p></td>
    <td align="center" width="25%"><p><img src="docs/assets/agents/antigravity.svg" width="48" height="48" alt=""><br><strong>Antigravity</strong></p></td>
  </tr>
</table>

</div>

AutoSwarm works across Windows, macOS, and Linux. Use AutoSwarm through:
- **Desktop apps** — [AutoSwarm Desk for Windows and macOS (private assistant and live collaboration)](desktop/README.md)
- **Command-line interfaces (CLI)**
- **IDE extensions**
- **Skill-enabled agent environments**

The main host needs Skill support and local command execution. Collaborators need compatible local CLIs; your assistant can help connect missing ones.

## 🖥️ AutoSwarm Desk App

<p align="center"><img src="docs/assets/desk/desk-en.png" width="880" alt="AutoSwarm Desk app"></p>

## 🚀 Easy to use

One Lightweight Plug-in. Any Agent as Your Entry Point. All Your Agent at Work.

### How to Use AutoSwarm

Give AutoSwarm to any agent you already use and ask:

```bash
Install or update AutoSwarm for this agent. Reuse my existing configuration and verify which locally installed agents are available.
```

Your assistant will report which collaborators are ready. To add another, tell it the agent's name; it will handle setup and verification.

Then start any task with:

```bash
Use AutoSwarm to read these 100 documents and summarize the key approaches and disagreements.
```

AutoSwarm selects, connects, and coordinates the right agents for every task.

## 🤖 AutoSwarm in Action

<div align="center">

<!-- GitHub-native video attachment, hosted in https://github.com/HKUDS/AutoSwarm/issues/67. -->
https://github.com/user-attachments/assets/89a077a9-168e-441f-8aac-48de321aa968

</div>

## 🗺️ Roadmap

-🔌 **Expand Integrations** — Support more agent products, models, tools, and native capabilities.<br>
-🤝 **Improve Coordination** — Strengthen context sharing, communication, task routing, and parallel execution.<br>
-🛡️ **Enhance Reliability** — Improve setup, monitoring, error recovery, verification, and overall user experience.

## 👥 Maintainers

<table>
  <tr>
    <td align="center"><a href="https://github.com/LZH-YS1998"><img src="https://avatars.githubusercontent.com/u/90381931?v=4&amp;s=80" width="80" height="80" alt="Zhonghang Li"><br><strong>Zhonghang Li</strong></a></td>
    <td align="center"><a href="https://github.com/Zongwei9888"><img src="https://avatars.githubusercontent.com/u/145887958?v=4&amp;s=80" width="80" height="80" alt="Zongwei Li"><br><strong>Zongwei Li</strong></a></td>
  </tr>
</table>

## 🤝 Contributors

<!-- contributors:start -->
<p>
<a href="https://github.com/chaohuang-ai" title="chaohuang-ai"><img src="https://avatars.githubusercontent.com/u/204865953?v=4&amp;s=48" width="48" height="48" alt="chaohuang-ai"></a>
<a href="https://github.com/cgycorey" title="cgycorey"><img src="https://avatars.githubusercontent.com/u/4724788?v=4&amp;s=48" width="48" height="48" alt="cgycorey"></a>
<a href="https://github.com/CatJuly" title="CatJuly"><img src="https://avatars.githubusercontent.com/u/83827003?v=4&amp;s=48" width="48" height="48" alt="CatJuly"></a>
<a href="https://github.com/candledragle" title="candledragle"><img src="https://avatars.githubusercontent.com/u/8554586?v=4&amp;s=48" width="48" height="48" alt="candledragle"></a>
<a href="https://github.com/pengpengyi92" title="pengpengyi92"><img src="https://avatars.githubusercontent.com/u/74917296?v=4&amp;s=48" width="48" height="48" alt="pengpengyi92"></a>
<a href="https://github.com/XuanTuWang" title="XuanTuWang"><img src="https://avatars.githubusercontent.com/u/147527217?v=4&amp;s=48" width="48" height="48" alt="XuanTuWang"></a>
<a href="https://github.com/amrsorne" title="amrsorne"><img src="https://avatars.githubusercontent.com/u/17487127?v=4&amp;s=48" width="48" height="48" alt="amrsorne"></a>
<a href="https://github.com/elsahafy" title="elsahafy"><img src="https://avatars.githubusercontent.com/u/90521032?v=4&amp;s=48" width="48" height="48" alt="elsahafy"></a>
<a href="https://github.com/RamanJamal1" title="RamanJamal1"><img src="https://avatars.githubusercontent.com/u/190144430?v=4&amp;s=48" width="48" height="48" alt="RamanJamal1"></a>
<a href="https://github.com/Zjt127128" title="Zjt127128"><img src="https://avatars.githubusercontent.com/u/77872034?v=4&amp;s=48" width="48" height="48" alt="Zjt127128"></a>
</p>
<!-- contributors:end -->

## 🌟 Citation

If you find this work helpful to your research, please kindly consider citing our paper.

```bibtex
@misc{li2026autoswarm,
      title={AutoSwarm: Automating Agent Swarms},
      author={Zhonghang Li and Zongwei Li and Chao Huang},
      year={2026},
      eprint={2610.33048}
}
```

## For agents: How to use AutoSwarm

<details>
<summary>Installation and updates — instructions for the configuring agent (click to expand)</summary>

### Install

1. Inspect the current host and existing Python 3.10+ / CLI installations. Reuse native models, credentials, proxy settings and project context. Ask before installing a missing provider CLI; configure only the agents needed.
2. For a first installation, use `git clone` to obtain the official repository, then install the package and Skill for the **current host**. Reuse an existing checkout when available. Example for Codex:

   ```bash
   git clone https://github.com/HKUDS/AutoSwarm.git
   cd AutoSwarm
   uv tool install --force .
   autoswarm setup --host codex
   ```

   Other host IDs: `claude-code`, `opencode`, `cursor`, `copilot`, `muse`, `codebuddy`, `hermes`, `nanobot`, `dsh`, `grok`, `kimi`, `jiuwen`, `antigravity`. Without uv, use a dedicated Python 3.10+ environment and `python -m pip install .`; keep its interpreter available. Do not reuse the archived v1 environment.
3. Read the installed `SKILL.md` at the path returned by setup. It contains the launcher argv and usage instructions. Use that exact launcher when the App cannot find `autoswarm`. Run `agents` in the actual host environment; if needed, merge an existing CLI's absolute argv into `providers.<provider>.command` in the reported AutoSwarm home/config.json, using a stable entry (the installer's shim or fixed binary), never a version-specific folder that the agent's own updates delete. Preserve unrelated settings.
4. Verify requested providers in the actual project, replacing the example provider and directory as appropriate:

   ```bash
   autoswarm doctor --agent codex --probe --cwd /path/to/project
   ```

   Repeat `--agent` for several providers. This spends model calls to check a reply and native resume; `verified: true` confirms the probe. Version checks only establish executable discovery. An empty native authentication list does not prove that login is required. Handle pending native approvals/questions under the installed Skill's rules, then finish verification.

Setup installs the Skill, its runtime and the host's integration. Follow the returned reload/trust instructions, then briefly name the verified collaborators and explain that the user can request others by name. If none are ready, propose connecting a suitable agent; obtain any missing installation authorization and handle configuration and verification. See [configuration and recovery](src/autoswarm/assets/references/setup.md) for native profiles, permissions and connection diagnostics.

### Update an existing installation

Obtain the requested revision from the original source. For an existing Git checkout, preserve local edits, collect active delegated work, then run on the intended branch:

```bash
git pull --ff-only
uv tool install --reinstall .
autoswarm setup --host codex
```

Use the actual host, existing AutoSwarm home and original installation destinations. Put `--home <existing-home>` before `setup` when needed; retain custom `--skill-dir`, `--settings-file` and `--plugin-dir` values. Refresh each host installation in use. For pip installations, use the existing dedicated interpreter to run `python -m pip install --force-reinstall .`, then `python -m autoswarm setup --host codex` with the same options.

Run setup **from the updated package**: the installed Skill has its own runtime copy, so updating the checkout or package alone is insufficient. The old Skill launcher cannot fetch a new version. Keep configuration, records and native authentication, reload the host as required, read the refreshed Skill and verify the needed providers. Finish with the same brief collaborator summary as installation. There is no automatic updater. See [upgrade details](src/autoswarm/assets/references/setup.md#upgrades).

### Use and recover

Follow the installed Skill to select agents, delegate ready work, collect results with `wait --any`, handle intermediate questions/approvals and verify deliverables before answering. Ordinary tasks use the current conversation; native wake-up is optional and needs a supported host binding.

Read only the relevant references: [capabilities and data scope](src/autoswarm/assets/references/agent-capabilities.md), [communication](src/autoswarm/assets/references/communication.md), [native interactions](src/autoswarm/assets/references/interactions.md), [model selection](src/autoswarm/assets/references/models.md). Diagnose retained calls and logs before retrying uncertain operations.

</details>

[Architecture](docs/architecture.md) · [Contributing and validation](CONTRIBUTING.md) · [MIT License](LICENSE)
