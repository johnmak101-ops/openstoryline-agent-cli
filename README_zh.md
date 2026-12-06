# OpenStoryline Agent CLI

這是 [FireRedTeam/FireRed-OpenStoryline](https://github.com/FireRedTeam/FireRed-OpenStoryline) 的免 API Key、CLI 優先定製版本。

外部 Agent 負責影片理解與創作決策；OpenStoryline 負責媒體資訊讀取、JSON 剪輯計劃校驗和本地 MP4 渲染。此 CLI 不包含交互式聊天，也不會驗證 LLM/VLM API Key。

## 安裝

需要 Python 3.11+，並將 FFmpeg 和 FFprobe 加入 `PATH`。

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
```

Debian 可安裝核心依賴：

```bash
sudo apt update
sudo apt install python3 python3-venv ffmpeg git
```

中文字幕可額外安裝 `fonts-noto-cjk` 及 `fontconfig`，使用 `fc-list :lang=zh file` 找出字體，並在 `render.font_path` 設定實際路徑。核心 CLI 無需 VLM、API Key 或桌面環境；目前已在 Windows 驗證，Debian 仍需進行一次乾淨環境驗證。外部整合可能另有 Node.js、Chrome/Chromium 或 GPU 依賴。

## 使用流程

```bash
openstoryline --help
openstoryline inspect video.mp4 image.jpg --output inventory.json
openstoryline init video.mp4 image.jpg --output storyline.json
openstoryline schema
```

Agent 使用自己的影片識別或 MCP 工具讀取源文件，然後編輯 `storyline.json`：填寫畫面描述、排序和裁剪片段、設置時長、添加字幕及本地音頻。

```bash
openstoryline validate storyline.json
openstoryline render storyline.json --output outputs/final.mp4
```

成功時 stdout 輸出 JSON；錯誤寫入 stderr 並返回非零退出碼。無需任何模型 API Key。

針對產品或使用場景演示，可使用 `demo-init` 創建包含受眾簡報和分鏡的計劃。必要的 `grill-user` Skill 會先檢查代碼庫及已有資料，再逐項釐清受眾、使用場景、真實證據、風格參考、品牌限制及成功標準；全自動模式下作出的選擇會明確記錄為假設。完成 `creative-direction.json` 後，可通過 `demo-init --direction` 直接套用，並由 `audit` 阻止未確認方向及未解決問題。

可再使用 `assets` 檢索和預覽本地貼紙/元素，使用 `audit` 檢查分鏡完整性、字幕對比度及裝飾密度，並通過 `preview` 生成真實渲染預覽供 Agent 進行視覺複核。計劃支援靜態圖片及 Animated WebP/GIF 疊加的位置、尺寸、透明度、旋轉、時間和層級設定。

`integrations list` 及 `integrations doctor` 可探索可選的 FFmpeg、動態圖形、貼紙、影片理解及品質檢查工具。`frames` 可為只有圖片理解能力的 Agent 抽取具時間戳的畫面，並以 `understanding_method`、`understanding_status` 及 `evidence` 記錄證據來源。外部專案不作捆綁，本地及免 API Key 路徑仍是預設選擇。

完整說明請參閱 [Agent CLI 指南](docs/agent-cli.md)。原始 Web/MCP/LangChain 應用仍保留在倉庫中，但其依賴和 API Key 要求不適用於此 CLI。

許可證：Apache License 2.0。詳見 [LICENSE](LICENSE)。
