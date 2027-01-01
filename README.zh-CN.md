<div align="center">

<h1>
  <img src="docs/assets/autoswarm/AutoSwarm-logo.png" width="48" height="48" align="absmiddle" alt="AutoSwarm logo">
  AutoSwarm: All Your Agents. One AI Swarm
</h1>

<!-- GitHub-native video attachment, hosted in https://github.com/HKUDS/AutoSwarm/issues/67. -->
https://github.com/user-attachments/assets/89a077a9-168e-441f-8aac-48de321aa968

[English](README.md)

**让你常用的 agent，带领多个 agent 协作。**

将 AutoSwarm 作为轻量插件接入正在使用的 agent，由它按需组织本地多个 agent 产品协作，负责分工、沟通与结果整合。你只需像往常一样提出任务。

[![Paper](https://img.shields.io/badge/Paper-arXiv-B31B1B?style=flat&logo=arxiv&logoColor=white)](https://arxiv.org/abs/2610.33048) [![Feishu](https://img.shields.io/badge/Feishu-Group-E9DBFC?style=flat)](./COMMUNICATION.md) [![WeChat](https://img.shields.io/badge/WeChat-Group-C5EAB4?style=flat&logo=wechat&logoColor=white)](./COMMUNICATION.md)

[![下载 AutoSwarm Desk Windows 版](https://img.shields.io/badge/%E4%B8%8B%E8%BD%BD-AutoSwarm%20Desk%20Windows%20%E7%89%88-4176E6?style=for-the-badge)](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-Setup.exe) [![下载 AutoSwarm Desk macOS 版（Apple 芯片）](https://img.shields.io/badge/%E4%B8%8B%E8%BD%BD-macOS%20%E7%89%88%EF%BC%88Apple%20%E8%8A%AF%E7%89%87%EF%BC%89-4176E6?style=for-the-badge)](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-mac-arm64.dmg) [![下载 AutoSwarm Desk macOS 版（Intel）](https://img.shields.io/badge/%E4%B8%8B%E8%BD%BD-macOS%20%E7%89%88%EF%BC%88Intel%EF%BC%89-4176E6?style=for-the-badge)](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-mac-x64.dmg)

**新：AutoSwarm Desk 桌面版（Windows 和 macOS）。** 私人助理、所有 Agent、它们的工作进展和审批，都在一个窗口里。<br>
运行安装程序即可开始：自带 Python，Windows 版会自动更新。[了解功能](desktop/README.zh-CN.md)

<a href="https://trendshift.io/repositories/82651?utm_source=repository-badge&amp;utm_medium=badge&amp;utm_campaign=badge-repository-82651" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/repositories/82651" alt="AutoSwarm 的 Trendshift 趋势徽章" width="250" height="55"/></a>

</div>

<p align="center">
  <a href="docs/assets/autoswarm/community-warm-carbon.png"><img src="docs/assets/autoswarm/community-warm-carbon.png" width="900" alt="为 AutoSwarm 点过 Star 的用户所关联的公司、高校和研究机构"></a>
</p>

## ✨ 三个适合 AutoSwarm 的场景

- **🧩 跨产品能力互补**：任务需要不同 agent 或模型的优势、工具与数据入口时，组织合适的 agent 协作完成。
- **⚡ 大量任务并行处理**：例如快速阅读 100 份资料，让多个 agent 并行提炼，再由主 agent 统一汇总；也支持同时调用多个同款 agent。
- **🔍 重要任务一做一审**：例如关键代码开发，由一个 agent 实现，另一个独立审查与验证，提高交付质量。

## 🚀 开始使用

把本仓库地址发给你正在使用的 agent，直接说：

> 请为当前 agent 安装或更新 AutoSwarm，复用已有配置，验证本地已有 agent 的可用性。

配置完成后，主 agent 会告诉你哪些助手已经可以协作。想加入其他助手，直接告诉它名称，它会负责配置和验证。

日常需要 swarm 时，在任务前加上 **“使用 autoswarm”**，例如：

> 使用 autoswarm，阅读这 100 份资料，归纳技术路线与主要分歧。

由主 agent 自行选择协作者、灵活安排串并行。

<p align="center"><img src="docs/assets/desk/AutoSwarm_Desk.png" width="900" alt="AutoSwarm Desk 产品图"></p>

## 📰 最新动态

- **2027-01-01** 🖥️ **[Desk 0.1.4](https://github.com/HKUDS/AutoSwarm/releases/tag/desk-v0.1.4)** — 同批次的同名附件不再相互覆盖，任务列表会跳过损坏的记录，遇到超大事件也能继续查看更早的执行过程。
- **2026-12-30** 🛠️ **[修复 Desk 事件翻页](https://github.com/HKUDS/AutoSwarm/pull/103)** — 源码版修复了翻页时遗漏完整事件的问题。任务运行中遇到超大事件，也能点击提示旁的按钮查看更早的执行过程。
- **2026-12-29** 🛠️ **[修复任务历史读取](https://github.com/HKUDS/AutoSwarm/pull/102)** — 源码版在列出任务、查询审批时会跳过损坏的任务记录，直接读取该记录时仍会提示错误。
- **2026-12-28** 📎 **[修复附件重名覆盖](https://github.com/HKUDS/AutoSwarm/pull/101)** — 源码版会保留同一批次中的所有重名附件，复制失败时只清理本批次的文件。
- **2026-12-24** 🖥️ **[Desk 0.1.3](https://github.com/HKUDS/AutoSwarm/releases/tag/desk-v0.1.3)** — Windows 和 macOS 版现已支持 Antigravity，可发现 14 个 Agent 的本地项目，并修复了 Codex 退出卡顿问题。

<details>
<summary>更早的动态</summary>

- **2026-12-23** 📂 **[跨 Agent 发现项目](https://github.com/HKUDS/AutoSwarm/pull/95)** — Desk 可发现包括 Antigravity 在内的 14 个 Agent 保存的本地项目。默认展示 6 个，每次可再展开 12 个，也可搜索全部项目并新建会话。
- **2026-12-21** 🛠️ **[修复 Codex 退出卡顿](https://github.com/HKUDS/AutoSwarm/pull/96)** — 如果 Codex 返回最终结果后 5 秒仍未退出，AutoSwarm 会结束该进程并保留结果。Codex 自行异常退出仍按失败处理。
- **2026-12-18** 💬 **[续接历史会话](https://github.com/HKUDS/AutoSwarm/pull/99)** — AutoSwarm Skill 现在会引导 agent 按项目和标题或会话 ID 查找对话，再用原生工具在原会话中继续工作。
- **2026-12-17** 🤖 **[Antigravity](https://github.com/HKUDS/AutoSwarm/pull/92)** — 源码版支持第 14 个 agent。登录 `agy` 后，即可把任务交给 Antigravity，后续还能在同一会话中继续。
- **2026-12-14** 🛡️ **Desk 安全更新** — Electron 升级至 45.7.0，修复了 [#91](https://github.com/HKUDS/AutoSwarm/issues/91) 中的依赖安全问题。Mac 窗口缩窄时，发送按钮也能完整显示。
- **2026-12-09** 🛠️ **Skill 启动修复** — [启动命令](https://github.com/HKUDS/AutoSwarm/commit/a341d06d782c8c73dacca9078b0e9e3c825747bb)会自动为含空格的路径加上引号，agent 可以直接执行。
- **2026-11-26** 🤖 **[Desk 0.1.2](https://github.com/HKUDS/AutoSwarm/releases/tag/desk-v0.1.2)** — 支持调用单个 WorkSwarm agent 或整个团队。会话不再卡在「正在停止」，私人助理会记住上次的阅读位置。
- **2026-11-20** 🔎 **[Desk 0.1.1](https://github.com/HKUDS/AutoSwarm/releases/tag/desk-v0.1.1)** — Desk 可以直接从更多 agent 的会话记录中读取工具调用、回复和 token 用量。
- **2026-11-08** 🍎 **[Desk macOS 版](desktop/README.zh-CN.md)** — 提供 [Apple 芯片版](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-mac-arm64.dmg)和 [Intel 版](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-mac-x64.dmg)，均自带 Python。
- **2026-11-06** 🖥️ **[Desk Windows 版](https://github.com/HKUDS/AutoSwarm/releases/tag/desk-v0.1.0)** — 在同一个窗口管理会话和审批。[安装包](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-Setup.exe)自带 Python，支持自动更新。
- **2026-10-20** 🐝 **OpenOPC → AutoSwarm** — AutoSwarm v2 让你已有的 agent 协同工作，完整保留了 [v1.0.0 源码](autoswarm-v1.0.0/ARCHIVE.md)。

</details>

## 🤖 支持的 agent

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

支持 Windows、macOS、Linux。可在支持 Skill 和本地命令执行的 App、CLI 或 IDE 扩展中使用；被调用的 agent 需有可用的本地 CLI。

## 🖥️ AutoSwarm Desk 应用界面

<p align="center"><img src="docs/assets/desk/desk-zh.png" width="880" alt="AutoSwarm Desk 应用界面"></p>

## 后续计划

- 接入更多 agent 产品及原生能力。
- 持续完善协作、通信、可靠性与安装使用体验。

## 👥 维护者

<table>
  <tr>
    <td align="center"><a href="https://github.com/LZH-YS1998"><img src="https://avatars.githubusercontent.com/u/90381931?v=4&amp;s=80" width="80" height="80" alt="Zhonghang Li"><br><strong>Zhonghang Li</strong></a></td>
    <td align="center"><a href="https://github.com/Zongwei9888"><img src="https://avatars.githubusercontent.com/u/145887958?v=4&amp;s=80" width="80" height="80" alt="Zongwei Li"><br><strong>Zongwei Li</strong></a></td>
  </tr>
</table>

## 🤝 贡献者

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

## 给 agent 的说明

<details>
<summary>安装与更新指南——供负责配置的 agent 阅读（点击展开）</summary>

### 安装

1. 确认当前宿主及已有 Python 3.10+、CLI 安装，复用原生模型、认证、代理和项目上下文。确实缺少所需 CLI 才询问是否安装，只配置需要的 agent。
2. 首次安装使用 `git clone` 获取官方仓库，再安装包并为**当前宿主**安装 Skill；已有仓库时直接复用。以 Codex 为例：

   ```bash
   git clone https://github.com/HKUDS/AutoSwarm.git
   cd AutoSwarm
   uv tool install --force .
   autoswarm setup --host codex
   ```

   其他宿主标识：`claude-code`、`opencode`、`cursor`、`copilot`、`muse`、`codebuddy`、`hermes`、`nanobot`、`dsh`、`grok`、`kimi`、`jiuwen`、`antigravity`。没有 uv 时，在专用 Python 3.10+ 环境执行 `python -m pip install .`，保留该解释器，不复用归档 v1 环境。
3. 读取 setup 返回路径下的 `SKILL.md`，其中包含完整启动参数与使用方法。App 找不到 `autoswarm` 时使用该启动器。在实际宿主环境运行 `agents`；已有 CLI 不在 PATH 时，将其绝对 argv 合并到返回的 AutoSwarm home/config.json 的 `providers.<provider>.command`，用安装程序自己的稳定入口（shim 或固定的可执行文件），不要指向某个版本的文件夹，Agent 自己更新时会删除旧版本；保留无关配置。
4. 在实际项目中验证所需 agent，按实际情况替换示例产品与目录：

   ```bash
   autoswarm doctor --agent codex --probe --cwd /项目路径
   ```

   可重复 `--agent` 选择多个产品。该操作消耗模型调用，检查回复和原生续接；`verified: true` 才确认本次验证通过。版本检查仅发现可执行文件，原生认证列表为空不代表必须登录。遇到原生批准或提问，按已安装 Skill 的规则处理后完成验证。

Setup 安装 Skill、运行时与宿主集成；按返回说明完成重载和信任操作，再简要列出已验证可协作的助手，并说明用户可以直接提出想接入的助手名称。如果暂时没有可用协作者，提出合适的接入建议；补齐必要安装授权后，由主 agent 配置并验证。原生配置、权限及连接排障见[配置与恢复指引](src/autoswarm/assets/references/setup.md)。

### 更新已有安装

从原来源获取所需版本。使用 Git 仓库时，先保留本地修改、收齐正在执行的子任务，再在目标分支执行：

```bash
git pull --ff-only
uv tool install --reinstall .
autoswarm setup --host codex
```

替换为实际宿主，沿用原 AutoSwarm home 和安装位置。需要时在 `setup` 前保留 `--home <原home>`，并保留自定义 `--skill-dir`、`--settings-file`、`--plugin-dir`；分别刷新使用中的宿主安装。使用 pip 时，在原专用环境执行 `python -m pip install --force-reinstall .`，再用 `python -m autoswarm setup --host codex` 携带相同选项更新。

必须**从新版包运行 setup**：已安装 Skill 自带运行时副本，只更新仓库或 Python 包不会刷新它；旧 Skill 启动器不能自行获取新版。保留配置、记录和原生认证，按宿主要求重载，读取新版 Skill 并验证所需 agent，最后提供与首次安装相同的简短协作者说明。当前不自动更新。详见[更新指引](src/autoswarm/assets/references/setup.md#upgrades)。

### 使用与恢复

按已安装 Skill 选择 agent、分派已就绪的工作、用 `wait --any` 收集结果，处理中途提问与批准，并在交付前核验产物。普通任务在当前会话收齐结果即可；原生唤醒是可选能力，需要对应宿主接口。

按需读取[能力与数据范围](src/autoswarm/assets/references/agent-capabilities.md)、[通信](src/autoswarm/assets/references/communication.md)、[原生交互](src/autoswarm/assets/references/interactions.md)、[模型选择](src/autoswarm/assets/references/models.md)。遇到不确定的执行结果，先检查保留的调用记录与日志，再决定如何恢复。

</details>

[实现架构](docs/architecture.zh-CN.md) · [贡献与验证](CONTRIBUTING.md) · [MIT 许可证](LICENSE)
