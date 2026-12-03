# Vibe Desktop Assistant

Vibe Desktop Assistant 是 Windows 10/11 x64 上的语音桌面助手。按住 **F9** 说话，或用 **“小助手”** 唤醒它。你可以口述文字、打开程序、在当前微信聊天发消息，也可以把问题直接发到眼前的 Codex 或 ChatGPT 对话。它从 Vibe Voice Lite 独立运行，两者各自保存设置；原版默认用右 Ctrl，本项目默认用 F9。

## 第一次使用

1. **下载程序。** 在 Releases 的 Assets 里选择 `vibe-desktop-assistant-windows-x64.zip`，完整解压到可写的文件夹。`.sha256` 用于校验下载，`notices.zip` 包含许可证，`Source code` 用于源码开发。[Windows 预览版下载页](https://github.com/UtenKekkoDev/vibe-desktop-assistant/releases)
2. **启动并选择识别方式。** 双击解压目录中的 `vibe-desktop-assistant.exe`，之后可以从系统托盘打开设置。选择「本地 SenseVoice」时，先下载并解压模型，点「浏览模型目录…」，选中直接包含 `model.int8.onnx` 和 `tokens.txt` 的那层文件夹。也可以选「在线 Qwen-ASR」并填写自己的 DashScope API Key。选好后点击 **「检查模型」**。[下载 SenseVoice INT8 模型](https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17.tar.bz2)
3. **先试一句听写。** 选择「1 · 语音听写」，开启自动粘贴，在记事本里点一下空白处。按住 F9 说“明天下午三点开会”，松开后查看正文。使用本地识别并关闭 AI 整理时，这一步只需麦克风和本地模型。
4. **再启用桌面操作。** 安装 Node.js 24 和 uv，重新打开 PowerShell，在解压目录运行下面三行。最后一行会安装项目专用的 Python 3.14 和 Windows-MCP 0.8.9，首次安装需要联网。[Node.js 下载](https://nodejs.org/en/download) · [uv 安装说明](https://docs.astral.sh/uv/getting-started/installation/)

   ```powershell
   node --version
   uv --version
   .\setup-mcp.ps1
   ```

5. **试开一个程序。** 重启助手，让它读到新安装的 Node.js。在设置中选「4 · 桌面助手」，AI 服务选 DeepSeek，保留官方接口地址并填写自己的 DeepSeek API Key。也可以在启动助手前设置环境变量 `DEEPSEEK_API_KEY`。关闭设置，按住 F9 说 **“打开计算器”**，松开后应看到计算器打开或切到前台。

## 四种模式怎么选

| 想做的事 | 选择的模式 | 可以这样说 |
| --- | --- | --- |
| 把说的话写进当前输入框 | 1 · 语音听写 | “他说让我打开微信。” |
| 把口述的改动整理成开发指令 | 2 · 开发指令 | “把登录页面的错误提示改成中文。” |
| 让助手逐个追问，最后汇总需求 | 3 · 需求问答 | “我想做一个报销页面。” |
| 让助手操作前台应用 | 4 · 桌面助手 | “打开微信。” |

## 在微信当前聊天里发送

先打开要发送的聊天，再开始录音。说 **“帮我发一句，我到了”** 可以直接发给当前会话。想先看文字，可以说 **“先写下我到了，别发”**，核对后再单独说 **“发出去”**。输入框已有自己写的正文时，新口述会接在原文后面一起发送。

微信适配使用回车发送。若提示文字还在输入框，检查微信的发送快捷键；若提示无法确认是否发出，先查看聊天记录，再决定是否重试。

## 用语音操作当前软件

切到目标窗口，在桌面助手模式说“列出当前窗口的控件”，可以看到 Windows 辅助功能接口提供的具名按钮、输入框和选项卡等。再说“把焦点移到刷新按钮”或“点击刷新按钮”。控件重名、窗口切换或无法核对焦点时，悬浮条会说明情况。按钮调用回执表示软件接受了调用，业务结果需要另行核对。

## 向当前 Codex 或 ChatGPT 对话提问

在当前 Codex 对话（展开侧栏）或 Chrome、Edge 打开的 ChatGPT 官方网页中，说“帮我问一下，这段代码为什么报错？”会尝试提交到当前对话。说“先写个提示词，别发：检查这段代码”只写草稿。自动提交需要唯一可调用的发送按钮，助手通过对话中新出现的同文用户消息核对结果。如果没有核对到回执，请先看聊天记录。指定其他项目或聊天时需先切到目标。

## 用语音切换 Codex 会话和设置

在第四模式下让 Codex 桌面窗口保持在前台，并展开侧栏。可以在按住 F9 时说下面的指令，也可以先用唤醒词开始录音。

| 目的 | 示例 |
| --- | --- |
| 按侧栏顺序切换 | “切到置顶里的第二个”“切到最近会话中的第一个对话” |
| 按侧栏标题切换 | “切到对话《开发计划》”。标题重名时，按提示回答“选第二个”。 |
| 切换当前对话的模型 | “把模型切到 GPT-6.2 Sol”。使用当前 Codex 菜单列出的完整名称。 |
| 调整思考程度 | “把思考程度调高”“把思考程度设为极高”。“调高”升一档，“设为”指定档位。 |

置顶和最近各自从第一项计数，标题匹配范围是侧栏已展开并加载的会话。助手读取所选会话或模型按钮后给出回执。模型和档位的可用范围取决于当前 Codex 对话。

## 在 Steam 客户端搜索

在第四种“桌面助手”模式按住录音键，说“在 Steam 商店搜星露谷物语”，松开后助手会切到 Steam，定位商店搜索框、填写关键词并提交。悬浮条在提交后显示“已提交搜索”，核对到匹配的商店结果页后显示游戏名。设置中的“本次运行耗时”可以查看从松键到首次窗口切换或搜索框点击回执的时间。

此功能需要本机安装 Steam。Steam 搜索额外使用微软 UFO 的本地窗口工具。在程序目录运行 `.\setup-ufo.ps1`，需要 Git 和 uv。中文和英文商店的搜索框名称已配置，本机验收使用中文版客户端。

## 用唤醒词开始录音

原生桌面助手在「设置 → 输入模式 → 桌面助手」下提供「语音待机」。开启并关闭设置后，悬浮条显示绿色空心圆。单独说“小助手”（可自定义），听到双音提示或看到“已唤醒 · 请说指令”后开口。停顿约 0.9 秒自动提交，每条指令结束后回到待机。七秒内没有说话会取消本次录音。待机使用本地 SenseVoice，指令沿用现有识别与执行设置。按键录音仍然可用。命令行语音实验可用 `node voice.mjs --help` 查看参数。

## 常见问题

| 现象 | 怎么检查 |
| --- | --- |
| 双击程序提示缺少 VC 运行库 | 安装 [Microsoft Visual C++ x64 运行库](https://aka.ms/vs/17/release/vc_redist.x64.exe)，然后重开程序。 |
| F9 听写正常，说“打开微信”只输入文字 | 从托盘切到「4 · 桌面助手」。能听写说明录音和识别已经跑通。 |
| 提示找不到桌面后端 | 确认 `native-backend.mjs` 和 EXE 在同一目录，PowerShell 能运行 `node --version`，并且 `.runtime/venv/Scripts/python.exe` 已由安装脚本生成。 |
| Qwen 能识别语音，执行指令却提示缺少密钥 | 在线转写用 DashScope 密钥；桌面指令判断用 DeepSeek 密钥。检查第 5 步的服务和凭据。 |
| 提示目标或草稿已变化 | 回到要操作的窗口和输入框，核对会话。确实要操作眼前草稿时，单独说“使用当前窗口”，然后再说指令。 |
| 能看到发送回执，想让助手读出来 | 配置可选的 V5 Turbo 或 Qwen3-TTS 后，在设置中试听。唤醒时的双音提示可以独立于 TTS 使用。[语音播报配置](https://github.com/UtenKekkoDev/vibe-desktop-assistant/blob/main/native/docs/TTS.md) |

## 数据与设置

本地 SenseVoice 在设备上处理音频；在线 Qwen-ASR 会把本次录音发送给配置的识别服务。桌面助手需要模型判断时，会将口述指令、目标窗口标题和草稿状态等上下文发送到官方 DeepSeek 接口（请求的模型名为 `deepseek-flash`）。输入框中的草稿正文由本机核对。设置保存在 `%LOCALAPPDATA%/VibeDesktopAssistant/settings.json`，界面保存的 AI 服务密钥通过 Windows 当前用户加密。

## 开发与诊断：文字会话

完成「第一次使用」中的桌面依赖安装后，在配置了 `DEEPSEEK_API_KEY` 的 PowerShell 中运行：

```powershell
node assistant.mjs --target '目标窗口的完整标题'
```

逐行输入“在当前输入框写下：周五交付”“把周五改成周四”“先别发”“读一下草稿”。每句话输入后按回车。替换片段在草稿中必须唯一。用 `:target 完整标题` 重新选择窗口，`:status` 查询状态。输入“停一下”或 `:stop` 可以取消等待中的操作。已经发起的桌面动作仍会核对结果。`:quit` 结束会话。

发送依赖可核验的对话身份。微信回车后输入框已空、Codex 或 ChatGPT 中出现新消息时，助手提示“已发送。”。其他软件只确认点击了发送按钮时，会提醒查看窗口。去重与任务状态只在本次进程内有效。

## 用一句话比较本地预算

```powershell
node assistant.mjs --before '上期预算.csv' --after '本期预算.csv'
```

两份 UTF-8 CSV 各含“项目、金额”列；要按分类筛选时两份都添加“分类”列。项目名在每份文件中唯一。说“比较两份预算变化最大的三项”，接着输入“只看人工成本”。结果给出两期金额、有符号差额和文件行号。文件内容由本机读取；发布给模型的是用户输入及任务上下文。此用法只需 Node.js 及 DeepSeek 凭据。

## 桌面依赖与单句入口

先完成上面的桌面依赖安装，并在运行命令的终端配置 `DEEPSEEK_API_KEY`。安装脚本支持用 `-Uv` 指定 uv 的路径。

```powershell
$python = '.\.runtime\venv\Scripts\python.exe'
& $python -X utf8 desktop.py '帮我打开计算器'
& $python -X utf8 desktop.py '我晚十分钟到' --target '完整窗口标题'
& $python -X utf8 desktop.py '把这段发出去' --target '完整窗口标题'
& $python -X utf8 desktop.py '在当前对话输入「明天见」并立即发送' --target '完整窗口标题'
```

把示例标题换成实际窗口标题。助手优先按完整标题匹配，省略时使用启动命令时的前台窗口。从终端使用时建议指定目标。多个可写输入框中若已有焦点就选择它，也可以用 `--field` 指定辅助功能名称或 AutomationId。可用 `--send-button` 指定按钮。

## 实现与适配范围

- 应用控制通过本地标准输入输出连接 Windows-MCP，按应用名调用 App 工具。已存在同标题窗口时切换到该窗口。
- 填写和发送复用 Windows-MCP 的 UI Automation 库，绑定到具体控件。填写会在原有正文末尾追加内容并回读核对。发送会再次核对窗口及草稿，再调用可访问的发送按钮。在当前输入框要求填写并发送时，会追加到原文后一起发送。
- 桌面入口向 DeepSeek 提交用户指令、已绑定的窗口标题和是否有草稿，草稿正文在本机核对。操作依赖应用暴露可写的 Edit 控件和可调用的 Button。已实测本地 Windows Forms 测试窗体。微信、Codex 和 ChatGPT 各自核对当前会话。
- 两个独立项目分别构建和运行。桌面助手没有占用 Vibe Voice Lite 的快捷键。

## 仅查看意图

```powershell
node intent.mjs '他说让我打开微信'
node verify-intent.mjs
```

这两个入口仅输出判断结果。第二条命令使用虚构输入向真实 DeepSeek API 验证意图区分。

[Windows-MCP 项目](https://github.com/CursorTouch/Windows-MCP)

## 从源码构建

在安装了 Rust stable、Visual Studio C++ Build Tools 和 Windows SDK 的 Windows x64 环境中，从仓库根目录打开 Developer PowerShell，运行以下命令。首次构建需要联网下载依赖。打包使用 Microsoft.AI.DirectML 1.15.4 的 `bin/x64-win/DirectML.dll`；如果构建输出里没有这份 DLL，请从官方包取出它，放到 `native/target/release/`。[DirectML 官方包](https://www.nuget.org/packages/Microsoft.AI.DirectML/1.15.4)

```powershell
cd native
cargo build --release --locked --bin vibe-desktop-assistant
.\scripts\package.ps1
```

产物在 `native/dist/`，包括 Windows x64 ZIP 和 SHA-256 校验文件。程序包中的模型指南和播报指南位于 `docs/`。[产品需求](PRD.md) · [开发路线](开发路线.md)

## 许可证

本项目基于 Vibe Voice Lite 开发，项目源码采用 MIT 许可证，版权署名为 Yuxuan Sun。第三方组件遵循各自的许可条款。[MIT 许可证](LICENSE) · [第三方声明](https://github.com/UtenKekkoDev/vibe-desktop-assistant/blob/main/native/THIRD_PARTY_NOTICES.md)

解压 Windows 发行包后，可在根目录阅读 `LICENSE` 和 `THIRD_PARTY_NOTICES.md`。语音模型需另行下载，使用和分发条件见各模型的许可证。
