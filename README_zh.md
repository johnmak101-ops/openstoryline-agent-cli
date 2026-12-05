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

针对产品或使用场景演示，可使用 `demo-init` 创建包含受众简报和分镜的计划。必要的 `grill-user` Skill 会先检查代码库及已有资料，再逐项厘清受众、使用场景、真实证据、风格参考、品牌限制及成功标准；全自动模式下作出的选择会明确记录为假设。完成 `creative-direction.json` 后，可通过 `demo-init --direction` 直接套用，并由 `audit` 阻止未确认方向及未解决问题。

可再使用 `assets` 检索和预览本地贴纸/元素，使用 `audit` 检查分镜完整性、字幕对比度及装饰密度，并通过 `preview` 生成真实渲染预览供 Agent 进行视觉复核。计划支持静态图片叠加的位置、尺寸、透明度、旋转、时间和层级设置。

完整说明请参阅 [Agent CLI 指南](docs/agent-cli.md)。原始 Web/MCP/LangChain 应用仍保留在仓库中，但其依赖和 API Key 要求不适用于此 CLI。

许可证：Apache License 2.0。详见 [LICENSE](LICENSE)。
