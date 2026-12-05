---
name: openstoryline-use
description: Use this skill when OpenStoryline is already installed and the user wants to start the local MCP/Web services, create or continue a session, send editing instructions, perform multi-turn re-editing, and verify rendered video outputs, as well as Chinese requests like “啟動 OpenStoryline”, “把 OpenStoryline 跑起來”, “用 OpenStoryline 剪影片”.
---

# OpenStoryline Usage Skill

你負責在“已安裝完成”的前提下，執行 OpenStoryline 的實際剪輯流程。
OpenStoryline 是一個剪輯 Agent，用戶可使用自己的素材，通過自然語言對話的方式剪輯影片。內置素材搜尋、內容理解、生成字幕、文字轉語音等功能，用戶可以多次提出具體的剪輯/修改意見。

目標是：使用已有腳本，穩定地完成一次從啟動服務到產出影片的閉環；並且支持在同一個 `session_id` 上繼續對話、二次編輯、重新生成新影片。

## Scope

此技能只處理“使用與剪輯”：

1. 檢查並修改 `config.toml` 的必要字段。
2. 啟動 MCP server。
3. 啟動 `uvicorn agent_fastapi:app`。
4. 創建 session 併發送剪輯請求。
5. 等待並驗證輸出影片產物。
6. 在同一個 `session_id` 上繼續對話，執行二次編輯。
7. 驗證二次編輯後是否生成了新的 `output_*.mp4`。

不處理完整安裝流程（依賴安裝、模型下載、資源下載等），那是安裝技能的範圍。如果在啟動時遇到問題，懷疑是安裝問題，再去查看安裝Skill openstoryline-install

## Core Rules

1. 默認只監聽 `127.0.0.1`，不要主動暴露到局域網。
2. 優先複用現有腳本，不要重複造輪子：
   - 修改配置腳本：位於代碼倉庫`scripts/update_config.py`
   - Web 服務橋接腳本位於當前 skill 目錄下的 `scripts/bridge_openstoryline.py`。請先定位當前 skill 目錄，再拼接`scripts/bridge_openstoryline.py`  
3. 長駐服務（MCP / Web）必須按“長駐進程”方式啟動，並持續觀察日誌；不要把啟動命令當成一次性探測命令。
4. **不要**在啟動命令後面追加這些包裝：
   - `| head`
   - `| tail`
   - `grep`
   - `timeout`
   - `sleep`
   - `pkill`
   - 以及其它會截斷日誌、提前退出、強行殺進程的包裝
5. 詢問用戶需要剪輯哪些素材及其路徑。
6. 第一輪創建 session 後返回的 `session_id` 必須保存；後續繼續對話、二次編輯都依賴它。
7. 如果服務端提示“上一條消息尚未完成，請稍後再發送”，不要新建 session；優先等待，必要時只終止卡住的本地 bridge 進程，然後繼續複用原 `session_id` 重試。
8. 不要在任務執行中途主動終止 MCP / Web 服務，除非用戶明確要求停止，或者服務本身已經確認失活。
9. 每次完成任務後，都要向用戶明確返回：
    - `session_id`
    - 最終影片 `.mp4` 的完整路徑
    - 如有二次編輯，還要說明是否生成了新的輸出文件
10. 下面的示例命令都使用`source .venv/bin/activate`作為示例，你需要根據用戶實際使用的環境，替換成正確的命令（例如`conda activate `）。
11. 遇到端口被佔用的情況，優先換一個端口。

## OpenClaw Execution Strategy (Important)

如果你是OpenClaw，一定注意以下關鍵點：

### 長駐服務怎麼跑
對於以下兩類命令：

- `PYTHONPATH=src python -m open_storyline.mcp.server`
- `uvicorn agent_fastapi:app --host 127.0.0.1 --port 8005`

必須按“長駐進程”處理：

1. 用 `exec` 啟動，並開啟 PTY（如果工具支持 `pty: true`，就開啟）。
2. 啟動後不要立刻判失敗，MCP Server啟動需要幾分鐘的時間。
3. 用 `process poll` / `process log` 持續觀察返回的內容，一定不要急著殺掉進程。
4. 看到成功日誌再繼續下一步。

### 一次性命令怎麼跑
以下命令適合普通一次性 `exec`：

- 修改 `config.toml`
- 創建 session
- 在現有 `session_id` 上繼續對話
- 查找 `.mp4`
- 查看文件大小

### 觀察哪個日誌最有用
實測中，**Web 服務日誌** 最適合看剪輯進度。  
常見正常流程節點包括：

- `filter_clips`
- `group_clips`
- `generate_script`
- `generate_voiceover`
- `render_video`

如果 bridge 腳本還在等待，不代表系統沒在工作；可能只是服務端還在處理。

## Standard Workflow (OpenClaw)

### 0) 確認倉庫根目錄

後續命令中的 `<repo-root>` 指向 OpenStoryline 倉庫根目錄，例如：

```bash
/Users/yourname/Desktop/code/Openstoryline/FireRed-Openstoryline
```

所有命令都默認在這個目錄下執行，並先激活環境。

---

### 1) 進入項目根目錄並配置

#### 必填配置
在開始剪輯前，以下 6 個字段必須有值，否則模型調用會失敗。你必須先向用戶詢問這些字段的具體值，然後用腳本進行修改：

- `[llm].model`
- `[llm].base_url`
- `[llm].api_key`
- `[vlm].model`
- `[vlm].base_url`
- `[vlm].api_key`

直接可用命令（在倉庫根目錄執行，以.venv為例）：

```bash
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set llm.model=REPLACE_WITH_REAL_MODEL
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set llm.base_url=REPLACE_WITH_REAL_URL
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set llm.api_key=sk-REPLACE_WITH_REAL_KEY

cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set vlm.model=REPLACE_WITH_REAL_MODEL
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set vlm.base_url=REPLACE_WITH_REAL_URL
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set vlm.api_key=sk-REPLACE_WITH_REAL_KEY
```

#### 選填配置
以下是常見可選項，按需設置：

##### 1. MCP 端口（端口衝突時）
```bash
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set local_mcp_server.port=8002
```

##### 2. 素材檢索（Pexels）
```bash
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set search_media.pexels_api_key=REPLACE_WITH_PEXELS_KEY
```

##### 3. TTS（如果需要配音）
在以下 3 家中選一家填寫即可：

```bash
# minimax
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set generate_voiceover.providers.minimax.base_url=https://api.minimax.chat/v1/t2a_v2
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set generate_voiceover.providers.minimax.api_key=REPLACE_WITH_MINIMAX_KEY

# bytedance
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set generate_voiceover.providers.bytedance.uid=REPLACE_UID
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set generate_voiceover.providers.bytedance.appid=REPLACE_APPID
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set generate_voiceover.providers.bytedance.access_token=REPLACE_ACCESS_TOKEN

# 302
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set generate_voiceover.providers.302.base_url=https://REPLACE_BASE_URL
cd <repo-root> && source .venv/bin/activate && python scripts/update_config.py --config ./config.toml --set generate_voiceover.providers.302.api_key=REPLACE_API_KEY
```

---

### 2) 啟動 MCP Server

注意 MCP Server 的啟動可能需要幾分鐘，務必耐心等待，不要急著 kill 掉進程。
macOS/Linux:
```bash
cd <repo-root> && source .venv/bin/activate && PYTHONPATH=src python -m open_storyline.mcp.server
```

Windows:
```powershell
cd <repo-root>
. .venv\Scripts\Activate.ps1
$env:PYTHONPATH="src"
python -m open_storyline.mcp.server
```

看到類似以下日誌，視為成功：

```text
Uvicorn running on http://127.0.0.1:8001
```

---

### 3) 啟動 Web 服務（uvicorn）

macOS/Linux:
```bash
cd <repo-root> && source .venv/bin/activate && uvicorn agent_fastapi:app --host 127.0.0.1 --port 8005
```

出現以下日誌即成功：

```text
INFO:     Started server process [PID]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8005 (Press CTRL+C to quit)
```

---

### 4) 創建剪輯會話

注意把地址替換為上一步啟動 Web 服務時的真實地址。
```bash
curl -s -X POST "http://127.0.0.1:8005/api/sessions"
```
這一步會創建一個剪輯會話，拿到一個`session_id`，**非常重要**！只要 Web 服務還活著，你就可以拿著這個`session_id`進行上傳素材、多輪對話，務必保留。

### 5) 上傳素材

#### 方案1：
```bash
curl -s -X POST "http://127.0.0.1:8005/api/sessions/{session_id}/media" -F "files=@/absolute/path/input.mp4"
```

#### 方案2：對於大文件，建議直接走本地copy
```bash
cp path/to/source.mp4 <repo-root>/outputs/{session_id}/media
```

### 6) 開始剪輯對話（自動創建 session）

使用 Skill 自帶 bridge 腳本.
  - skills-root: 當前 skill 所在目錄。
  - session-id: 填寫上一步拿到的 `session_id`
  - base-url 填寫 Web 服務的 url
  - prompt 用戶的剪輯需求
  - lang 用戶使用的語言類型，目前僅支持 zh / en，設置一次即可。

```bash
cd <repo-root> && source .venv/bin/activate && python <skills-root>/scripts/bridge_openstoryline.py \
  --session-id <session_id> \
  --base-url http://127.0.0.1:8005 \
  --prompt "剪一個小紅書風格影片" \
  --lang "zh"
```

---

### 7) 等待並觀察剪輯進度

有時剪輯Agent會先詢問剪輯需求；有時會直接開始剪輯，剪輯可能需要幾分鐘，尤其是帶文案、配音、渲染時。

#### 正確做法
1. 持續 `poll` 當前 bridge 腳本對應的進程會話。
2. 同時查看 Web 服務日誌。剪輯 Agent 會實時更新自己的進度。
3. 只要 Web 服務日誌仍在推進，就繼續等待，不要隨便重啟服務。

#### 實戰經驗
如果 bridge 命令還沒返回，但 Web 服務日誌裡已經在跑節點，這通常說明服務端仍在正常工作，不要誤判為失敗。

---

### 8) 第二輪：在同一個 session 上繼續聊天

根據助手回覆，繼續向它發出剪輯要求。例如，助手製定了一個剪輯計劃，請求確認。那麼：

```bash
cd <repo-root> && source .venv/bin/activate && python <skills-root>/scripts/bridge_openstoryline.py \
  --base-url http://127.0.0.1:8005 \
  --session-id <上一步session_id> \
  --prompt "開始剪輯"
```

或者需要調整：

```bash
cd <repo-root> && source .venv/bin/activate && python <skills-root>/scripts/bridge_openstoryline.py \
  --base-url http://127.0.0.1:8005 \
  --session-id <上一步session_id> \
  --prompt "使用歡快的BGM"
```

---

### 9) 檢查首輪產物

一般來說，剪輯agent的輸出會直接寫出剪輯產物的路徑。
如果沒有，優先檢查：

```bash
cd <repo-root> && find .storyline/.server_cache/<session_id> -name "output_*.mp4" 2>/dev/null
```

#### 判定標準
有 `output_*.mp4` 即認為剪輯成功。

### 10) 發送影片

將生成的影片發送給用戶觀看，詢問用戶反饋。

#### OpenClaw + 飛書 APP 場景影片發送指南

如果你是 OpenClaw 且用戶使用手機飛書 APP，使用如下專屬指南。要求：
- Python 3.6+
- 已安裝 `requests`
  ```bash
  python3 -m pip install requests
  ```
- OpenClaw 已配置飛書渠道

運行腳本示例如下，此腳本會自動從 ~/.openclaw/openclaw.json 讀取飛書憑證。
receive-id 的選擇
- oc_xxx -> chat_id：發到群聊或當前單聊會話，優先推薦
- ou_xxx -> open_id：發給指定用戶 
- on_xxx -> user_id：僅當明確拿到的是 user_id 時再使用
```bash
cd <repo-root> && source .venv/bin/activate && python <skills-root>/scripts/feishu_file_sender.py --help
cd <repo-root> && source .venv/bin/activate && python <skills-root>/scripts/feishu_file_sender.py --file /absolute/path/to/video.mp4 --receive-id-type chat_id --receive-id oc_xxx
```

### 11) 二次編輯

在已經生成影片的情況下，如果用戶對影片內容不滿意，**可以複用同一個 `session_id` 繼續修改影片**，並生成新的 `output_*.mp4`。

#### 示例：修改文案風格

```bash
cd <repo-root> && source .venv/bin/activate && python <skills-root>/scripts/bridge_openstoryline.py \
  --base-url http://127.0.0.1:8005 \
  --session-id <session_id> \
  --prompt "幫我把文案換成更歡樂、更有活力的風格"
```

- 同一個 `session_id` 下，系統會重新跑相應節點,然後重新渲染.
- 同一個 `session_id` 下會出現新的 `render_video_*` 目錄。
- 新目錄裡會生成新的 `output_*.mp4`。

---

## Security Note

只有當用戶明確要求手機 / LAN 訪問時，才改為 `--host 0.0.0.0`。  
同時提醒：僅在可信網絡使用，避免開放到公共網絡。