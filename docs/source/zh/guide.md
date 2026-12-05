# OpenStoryline 使用教程
---
## 0. 環境安裝

參見[README](https://github.com/FireRedTeam/FireRed-OpenStoryline/blob/main/README_zh.md)部分

## 1. 基礎使用教程

### 1.1. 開始
你可以用兩種方式開始創作：

1. 有素材  
    - 點擊對話框左側文件上傳按鈕，選擇你的圖片/影片素材
    - 然後在輸入框寫下剪輯目標，例如：用我的素材剪一條新年全家歡 vlog，節奏輕快

2. 沒素材  
    - 直接描述主題/氛圍即可
    - 例如：幫我剪一個夏日海灘旅行 vlog，陽光、清爽、歡快

自動素材檢索來自 [Pexels](https://www.pexels.com/zh-cn/)，請在網頁側邊欄填寫 Pexels API Key。  

免責聲明：我們只提供工具，所有通過本工具下載和使用的素材（如 Pexels 圖像）都由用戶自行通過 API 獲取，我們不對用戶生成的影片內容、素材的合法性或因使用本工具導致的任何版權/肖像權糾紛承擔責任。使用時請遵循 Pexels 的許可協議：[https://www.pexels.com/zh-cn/license](https://www.pexels.com/zh-cn/license)  
[https://www.pexels.com/terms-of-service](https://www.pexels.com/terms-of-service)

如果你只是想先了解它，也可以當作普通對話模型使用，例如：

- “介紹一下你自己”  
<img src="https://github.com/user-attachments/assets/a7c102a0-299d-4fcb-a890-0bcb165867d2" alt="demo" width="500">

### 1.2. 編輯

OpenStoryline 支持在任意階段進行意圖干預與局部重做：當某一步驟完成後，你可以直接用一句話提出修改要求，Agent會定位到需要重跑的步驟，而無需從流程起點重新開始。例如
- 幫我去掉那個拍攝天空的片段。
- 換一個歡快一點的背景音樂。
- 字幕換成更符合夕陽主題的顏色  
<img src="https://github.com/user-attachments/assets/18c1ac82-873d-4ced-beb3-443d0fc9192c" alt="demo" width="500">

### 1.3. 仿寫
依靠仿寫Skill復刻任意文風生成文案。例如：
- 用文言文為我進行古風混剪。
- 模仿魯迅風格生成文案。
- 模仿我發朋友圈的語氣。  
<img src="https://github.com/user-attachments/assets/67edcb95-a71d-447c-ac13-ae28d0bbd698" alt="demo" width="500">

### 1.4. 中斷
在 Agent 執行的任意時刻，如果行為不符合預期，你可以隨時：

- 點擊輸入框右側的中止按鈕：停止大模型回覆與工具調用
- 或者直接按 Enter 發送新 prompt：系統會自動打斷並執行你的新指令

中斷不會清空當前進度，已生成的回覆與已執行的工具結果都會保留，你可以基於現有結果繼續提出指令。  

### 1.5. 切換語言

在網頁右上角點擊語言按鈕可切換中/英文：
- 側邊欄與工具調用卡片的展示語言會同步切換
- 工具內部使用的 prompt 語言也會切換
- 已經發生的歷史對話不會自動翻譯  

### 1.6. 保存

當你打磨出一條滿意的影片後，可以一鍵讓 Agent 總結其中的剪輯邏輯（節奏、色調、轉場習慣），並保存為你的專屬 "Editing Skill"。  
下次剪輯類似內容時，只需告訴Agent調用這個 Skill，即可實現風格復刻。  
<img src="https://github.com/user-attachments/assets/d99faca2-233c-49d0-829e-336b2b76a46d" alt="demo" width="500">

### 1.7 移動端使用
**注意：下列命令會將你的服務暴露到局域網/公網，請僅在可信網絡使用，不要在公用網絡執行以下命令！！！**  
如果你的素材在手機上，不方便傳輸，可以使用下面的步驟，在手機上使用剪輯Agent。  
1. 在 config.toml 中填寫LLM/VLM/Pexels/TTS 配置  
2. 將網頁啟動命令改為：
    ```bash
    # 再次提醒： --host 0.0.0.0 命令會將服務暴露到局域網/公網。請僅在可信網絡使用。
    uvicorn agent_fastapi:app --host 0.0.0.0 --port 7860
    ```
3. 查看本機ip地址：
    - Windows: 在命令提示符（cmd）中輸入 ipconfig，找到 IPv4 地址
    - Mac: 按住 option，點擊 WI-FI 圖標
    - Linux: 在終端中輸入 ifconfig 命令  

4. 在手機瀏覽器中輸入以下地址即可訪問。
    ```
    {本機ip地址}:7860
    ```


## 2. 高級使用教程

受限於版權和分發協議，開源的資源不足以滿足廣大用戶的剪輯需求，因此我們提供私有元素庫的添加和構建方法。

### 2.1. 自定義音樂庫


將私有音樂文件放到目錄：`./resource/bgms`下，然後給音樂打標籤寫入`./resouce/bgms/meta.json`，重啟mcp服務即可。

【標籤維度】
- scene（場景）：Vlog, Travel, Relaxing, Emotion, Transition, Outdoor, Cafe, Evening, Scenery, Food, Date, Club
- genre（曲風）：Pop, BGM, Electronic, R&B/Soul, Hip Hop/Rap, Rock, Jazz, Folk, Classical, Chinese Style
- mood（情緒）：Dynamic, Chill, Happy, Sorrow, Romantic, Calm, Excited, Healing, Inspirational
- lang（語言）：bgm, en, zh, ko, ja

【打標方式】
- 手動打標：模仿meta.json中的其他item添加對應標籤即可。注意：description字段是必須的；
- 自動打標：使用qwen3-omni-flash進行自動打標，需要依賴qwen大模型的API-KEY
qwen3-omni打標腳本：
```
export QWEN_API_KEY="you_api_key"
python -m scripts.omni_bgm_label
```
自動打標籤不一定完全準確，如果需要強推薦的場景，建議人工再check一遍。

### 2.2. 自定義字體庫

將私有字體文件放到目錄：`./resource/fonts`下，然後給字體打標籤寫入`./resource/fonts/font_info.json`，重啟mcp服務即可。

【標籤維度】
- class（分類）：Creative, Handwriting, Calligraphy, Basic
- lang（語言）：zh, en

【打標方式】
目前僅支持手動打標，直接編輯`./resource/fonts/font_info.json`。


### 2.3. 自定義文案模板庫

將私有文案模板放到目錄：`./resource/script_templates`下，然後給字體打標籤寫入`./resource/fonts/meta.json`，重啟mcp服務即可。
【標籤維度】
- tags：Life, Food, Beauty, Entertainment, Travel, Tech, Business, Vehicle, Health, Family, Pets, Knowledge

【打標方式】
- 手動打標：模仿meta.json中的其他item添加對應標籤即可。注意：description字段是必須的；
- 自動打標：使用deepseek進行自動打標，需要依賴qwen大模型的API-KEY
deepseek打標腳本：
```
export DEEPSEEK_API_KEY="you_api_key"
python -m scripts.llm_script_template_label
```
自動打標籤不一定完全準確，如果需要強推薦的場景，建議人工再check一遍。


### 2.4. 自定義技能庫

倉庫自帶兩款Skills，一個用於文風仿寫，另一個用於保存剪輯流程。如果用戶有更多自定義的skill可以按照以下方法添加：

在`.storyline/skills`下創建一個新的文件夾，文件夾內新建`SKILL.md`文件；
SKILL內必須以：
```markdown
---
name: yous_skill_folder_name
description: your_skill_function_description
---
```
的形式開頭，其中name和文件夾名字保持一致。
接著文件內寫技能的具體內容，比如它的工作設定，需要調用哪些工具，輸出格式等等。
完成後重啟mcp服務即可