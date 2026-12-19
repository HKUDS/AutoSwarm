# AutoSwarm Desk

[English](README.md) · 中文

AutoSwarm 的桌面应用（Windows 和 macOS）：在一个窗口里和私人助理对话、直接开主会话，看各个 Agent 如何分工协作，处理它们的审批和提问，并在需要你时收到通知。

![AutoSwarm Desk：Codex 主控一次发布，六个 Agent 分头处理](../docs/assets/desk/desk-zh.png)

Desk 只是 AutoSwarm CLI 的一个使用方。不装 Desk，AutoSwarm 照样以插件方式（Skill + CLI）在任意 Agent 里使用；两者的代码边界见 [docs/architecture.zh-CN.md](../docs/architecture.zh-CN.md) 的「插件核心与 Desk」。

## 开始使用

**安装**：下载 [AutoSwarm-Desk-Setup.exe](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-Setup.exe) 并运行。安装到当前用户，不需要管理员权限，会创建开始菜单和桌面快捷方式，装好后自动打开。自带 Python；各个 Agent 仍按原来的方式安装和登录。安装程序没有代码签名，Windows SmartScreen 第一次可能拦截：点「更多信息 → 仍要运行」。默认读取 AutoSwarm 的记录目录（`%LOCALAPPDATA%\autoswarm`，或 `AUTOSWARM_HOME`），可在设置里换。

**更新**：Desk 启动时和之后每六小时检查一次新版本，在后台下载，退出 Desk 时自动安装；也可以点侧栏的「重启并更新」立即安装。Agent 的会话运行在 Desk 自带的 Python 上，安装会中断它们，所以有 Agent 在运行时，更新等到之后再退出时安装。检查、下载和是否安装都记在 Desk 数据目录的 `updates.log` 里。卸载在 Windows「设置 → 应用」里，记录和设置会保留。Desk 为各 Agent 安装的 AutoSwarm 技能使用 Desk 自带的 Python，卸载后如果还要在这些 Agent 里用 AutoSwarm，请按主 README 以插件方式重新安装。

**macOS**：Apple 芯片（M1 及以后）下载 [AutoSwarm-Desk-mac-arm64.dmg](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-mac-arm64.dmg)，Intel 芯片下载 [AutoSwarm-Desk-mac-x64.dmg](https://github.com/HKUDS/AutoSwarm/releases/latest/download/AutoSwarm-Desk-mac-x64.dmg)，打开后把 AutoSwarm Desk 拖进「应用程序」。自带 Python。Desk 没有使用 Apple 开发者证书签名，第一次打开时 macOS 会提示无法验证：点「完成」，打开「系统设置 → 隐私与安全性」，在「安全性」下“AutoSwarm Desk”已被阻止的提示旁点「仍要打开」，再用密码或触控 ID 确认即可。第一次发通知时 macOS 会询问是否允许 Desk 发送通知，选「允许」才能收到审批和提问的提醒。从访达或 Dock 打开时，Desk 也能和终端里一样找到各个 Agent 以及 shell 配置里导出的 API 密钥。记录目录是 `~/Library/Application Support/autoswarm`（或 `AUTOSWARM_HOME`）。关闭窗口后 Desk 留在菜单栏，点 Dock 图标可重新打开。Mac 版不会自动更新，有新版本时侧栏会给出下载链接。

**免安装**：每个版本也提供 `AutoSwarm-Desk-<版本>-win-x64.zip`，解压后运行 `AutoSwarm Desk.exe`。这种方式不会自动更新，有新版本时侧栏会给出下载链接。

**从源码运行**（Node.js 22.12.0+、Python 3.10+）：

```powershell
cd desktop
npm ci
npm start                                  # 或 npm start -- --home="D:\AutoSwarm records"
npm run demo                               # 演示数据，不连接真实 Agent
```

源码运行时依次尝试 `AUTOSWARM_DESK_PYTHON`、`python`、`py -3`、uv 的 Python（macOS 上是 `python3`、`python`、uv 的 Python，并跳过低于 3.10 的版本）；也可在设置里选择。只想看界面时，先运行 `npm run build`，再用浏览器打开 `renderer/index.html`（示例数据）。

## 主要功能

- **私人助理**：可随时换 Agent。每个 Agent 各有一个助理会话，换回来接着聊；新换的 Agent 能看到之前各会话的标题和会话 ID，需要时读取它们最近的内容。
- **新会话**：选择主 Agent、工作目录、模型和思考强度（列表由各 Agent 自己报告，打开菜单即显示上次的列表并在后台刷新，也可手动刷新）、权限级别（默认跟随 Agent 自己的设置，也可以选它自己的某个模式，用各家自己的名称；有权限开关的 Agent 都能设：Claude Code、Codex、Cursor、CodeBuddy、Kimi、Copilot、Hermes、DSH、Grok、OpenCode、Antigravity），以及 AutoSwarm 开关（第一次选中某个 Agent 时自动为它安装 Skill）。
- **图片和文件**：在任何输入框里粘贴、拖入或点回形针添加。附件随记录保存；能直接看图的 Agent 直接看到图片，其他 Agent 会被告知保存位置。主 Agent 在派活时写上附件路径，就能把它交给子 Agent。
- **会话与子任务**：侧栏列出主会话，子任务在所属会话的子任务栏里。运行中显示 Agent 的文字，工具调用折叠成一行；结束后只留最终回复。回复里的链接（网页、Markdown、HTML、PDF、文件）在右侧面板的标签页里打开。
- **审批与提问**：卡片写清要运行的命令或要改的文件。子 Agent 的请求先由派它的主 Agent 决定，拿不准时才问你；Desk 不会替你批准。
- **直接对话**：给主会话或任一子任务发消息，运行中也可以插话，或停止整个会话。
- **托盘与通知**：有事等你、会话完成或失败时通知；可开机启动到托盘。macOS 上图标在菜单栏，待处理数量显示在 Dock 图标上。
- **触发规则**：在设置里创建 `triggers.json`，按「什么时候 + 做什么」写规则，例如 Codex 等你批准时弹出写清会话的通知、外部会话完成时不弹通知、会话失败时请私人助理查明原因。
- **设置**：中文/英文、缩放（Ctrl + = / −，macOS 上用 ⌘）、深浅色、过程记录另存、Python 解释器、演示空间（横幅或右上角可随时退出）。

侧栏「工作区」会自动读取全部 13 款受支持 Agent 的项目注册表或目录索引，列出本地项目目录，
包括从未在 AutoSwarm 中使用过的项目；相同路径与已有 Desk 工作区合并。
点项目或旁边的「+」即可用任意主 Agent 新建会话，无需导出或导入。
搜索旁可按 Agent 筛选，搜索也匹配项目名和路径。连接、窗口重新获得焦点时以及
可见期间每 30 秒自动刷新，也可手动刷新；新会话的工作目录菜单仍保留这些项目。
具体来源及限制见 [项目发现说明](../docs/agent-workspaces.md)；可读取的元数据因 Agent 和版本而异。

## 支持的 Agent

Claude Code、Codex、Cursor、OpenCode、Copilot CLI、Muse、CodeBuddy、Hermes、Nanobot、DeepSeek Harness、Grok Build、Kimi Code、Antigravity、JiuwenSwarm。

- 模型列表向各 Agent 询问，不调用模型：官方登录列出账号下的模型，自己配了 API 的列出配置的模型。Muse 没有列表，可直接填写。
- 首次读取较慢的 Agent（CodeBuddy 约一分钟）之后会缓存。
- 每个 Agent 默认跟随它自己的设置；在设置 → Agent 权限里可以给每个 Agent 选它自己的模式，或一键全部设为自动（用各家自己的自动审核；Cursor、DSH、Hermes、Copilot、Grok、OpenCode 在 Desk 里没有自动审核，会设为不询问）。Nanobot 和 Muse 沿用自己的设置。
- Codex 使用 Windows 沙箱时，派子任务的命令需要在沙箱外运行，会经它自己的提权流程询问你。

## 数据与安全

- Desk 不复制各 Agent 的完整历史：每次调用的过程直接读取该 Agent 自己的会话记录。只有读不了的调用（OpenCode 1；用低于 3.14、没有 zstd 的 Python 时的 DeepSeek Harness）由 AutoSwarm 在运行时保存到 `calls/<id>/events.jsonl`（单个调用超过 64 MB 后不再保存）。
- 偏好和 `triggers.json` 保存在 Desk 的数据目录（路径显示在设置的「触发规则」里）；记录目录只由 AutoSwarm 写入。
- 界面进程没有 Node 权限，只能调用固定的几个操作；回复内容经过清理后显示；右侧面板里的网页没有任何权限；Desk 不会自动批准任何请求。
- 在 Windows 上，Desk 启动 Agent 时会补上注册表里当前的用户环境，所以之后才装的 Agent、之后才设置的 API 密钥不需要重新登录就能用。
- 在 macOS 上，Desk 启动 Agent 时会读取登录 shell 的环境：以它的 PATH 为准，并补上 Desk 没有的变量（例如配置文件里导出的 API 密钥）。

## 工作方式

`electron/main.cjs` 启动 `python -m autoswarm.desk.watch`，按行接收记录快照交给界面；新建会话、发消息、审批等所有操作都通过 AutoSwarm CLI（`autoswarm desk …` 等命令）完成，Desk 不直接写记录目录。没有 HTTP 服务或数据库，关闭窗口即结束监听进程。

## 开发与测试

```powershell
npm test                 # 单元测试
npm run test:ui          # 其余 Electron 测试：browser visual theme assistant settings preview demo models p2 p3 p4 swarm
npm run pack             # dist/win-unpacked/AutoSwarm Desk.exe
npm run dist             # dist/ 里的安装程序和 ZIP
npm run release          # 先 dist，再把一次 GitHub Release 要上传的文件放进 dist/release
npm run pack:mac         # 在 Mac 上：dist/mac-arm64 和 dist/mac（Intel）里的 AutoSwarm Desk.app
npm run dist:mac         # 在 Mac 上：dist/ 里 Apple 芯片和 Intel 的 dmg 与 ZIP（只要一种：npm run dist:mac -- arm64）
npm run release:mac      # 先 dist:mac，再把同一个版本的 Mac 文件放进 dist/release-mac
npm run screenshots      # 生成 docs/assets/desk 里的 README 截图（场景在 scripts/readme-scene.mjs）
```

- 发布：把 `package.json` 的 `version` 调高，推送标签 `desk-v<版本>`。`Desk release` 工作流会在 Windows 上构建，并把文件附到一个草稿 Release；检查后发布，并设为最新版本（latest）。也可以用 `dist/release` 里的文件手动发布。一共五个文件：给用户下载的 `AutoSwarm-Desk-Setup.exe`、ZIP，以及只供 Desk 自动更新读取的 `AutoSwarm-Desk-Update.exe`、它的 `.blockmap` 和 `latest.yml`。安装程序分成两份，是为了让[下载统计](../docs/download-statistics.md)把用户下载和自动更新分开计数。

- Mac 文件：在 Mac 上对同一版本运行 `npm run release:mac`，在发布前把 `dist/release-mac` 里的文件加到同一个草稿 Release（`gh release upload desk-v<版本> dist/release-mac/*`）。设为最新版本的 Release 必须保留 Windows 的文件，README 的下载链接和 Windows 的自动更新都从那里读取；Mac 版只会提示带有 `.dmg` 的版本。Mac 应用使用 ad-hoc 签名，不是 Apple 开发者证书。`npx electron scripts/make-mac-icons.cjs` 会从 logo 重新生成菜单栏图标和 `packaging/icon.icns`。

- 修改 `renderer/*.mjs` 后 `npm run build`（启动、测试、打包会自动执行）。
- 设置 `DESK_EXECUTABLE` 指向打包后的 exe（macOS 上是 `AutoSwarm Desk.app/Contents/MacOS/AutoSwarm Desk`），可用同一套 Electron 测试验证安装包；测试使用临时的记录目录和偏好目录。
- Desk 正从 `dist/win-unpacked` 运行时不要打包，否则会清空正在使用的文件夹。
- Desk 后端的 Python 测试在仓库的 `tests/desk/`，随 `python -m unittest discover -s tests` 一起运行。
- 厂商图标的来源与许可见 [docs/assets/agents/NOTICE.md](../docs/assets/agents/NOTICE.md)，打包时放在 `resources/third-party/agent-icons/`。本项目使用仓库根目录的 MIT License。
