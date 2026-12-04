# OpenStoryline Agent CLI

这是 [FireRedTeam/FireRed-OpenStoryline](https://github.com/FireRedTeam/FireRed-OpenStoryline) 的免 API Key、CLI 优先定制版本。

外部 Agent 负责视频理解与创作决策；OpenStoryline 负责媒体信息读取、JSON 剪辑计划校验和本地 MP4 渲染。此 CLI 不包含交互式聊天，也不会验证 LLM/VLM API Key。

## 安装

需要 Python 3.11+，并将 FFmpeg 和 FFprobe 加入 `PATH`。

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
```

## 使用流程

```bash
openstoryline --help
openstoryline inspect video.mp4 image.jpg --output inventory.json
openstoryline init video.mp4 image.jpg --output storyline.json
openstoryline schema
```

Agent 使用自己的视频识别或 MCP 工具读取源文件，然后编辑 `storyline.json`：填写画面描述、排序和裁剪片段、设置时长、添加字幕及本地音频。

```bash
openstoryline validate storyline.json
openstoryline render storyline.json --output outputs/final.mp4
```

成功时 stdout 输出 JSON；错误写入 stderr 并返回非零退出码。无需任何模型 API Key。

完整说明请参阅 [Agent CLI 指南](docs/agent-cli.md)。原始 Web/MCP/LangChain 应用仍保留在仓库中，但其依赖和 API Key 要求不适用于此 CLI。

许可证：Apache License 2.0。详见 [LICENSE](LICENSE)。
