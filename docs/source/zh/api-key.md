# API-Key 配置指南

## 一、大語言模型 (LLM)

### 以 DeepSeek 為例

**官方文檔**：https://api-docs.deepseek.com/zh-cn/

提示: 對於中國以外用戶建議使用 Gemini、Claude、ChatGPT 等主流大語言模型以獲得最佳體驗。

### 配置步驟

1. **申請 API Key**
   - 訪問平臺：https://platform.deepseek.com/usage
   - 登錄後申請 API Key
   - ⚠️ **重要**：妥善保存獲取的 API Key

2. **配置參數**
   - **模型名稱**：`deepseek-chat`
   - **Base URL**：`https://api.deepseek.com/v1`
   - **API Key**：填寫上一步獲取的 Key

3. **API填寫**
   - **Web使用**: 
      - 在LLM模型下拉框中選擇使用自定義模型，模型按照配置參數進行填寫
      - 或是在`config.toml`中 找到`[llm]`並配置model、base_url、api_key。Web頁面下拉框會出現你填寫的模型。
   - **CLI**：
      - 如果你偏好 CLI 入口，需要在`config.toml`中找到`[llm]`並配置model、base_url、api_key。

## 二、多模態大模型 (VLM)

### 2.1 使用GLM-4.6V

**API Key 管理**：https://open.bigmodel.cn/usercenter/proj-mgmt/apikeys

### 配置參數

- **模型名稱**：`glm-4.6v`
- **Base URL**：`https://open.bigmodel.cn/api/paas/v4/`

### 2.2 使用Qwen3-VL

**API Key管理**：進入阿里雲百鍊平臺申請API Key https://bailian.console.aliyun.com/cn-beijing/?apiKey=1&tab=globalset#/efm/api_key

 - **模型名稱**：`qwen3-vl-8b-instruct`
 - **Base URL**：`https://dashscope.aliyuncs.com/compatible-mode/v1`

 - **參數填寫**：
    - **Web使用**: 
      - 在VLM模型下拉框中選擇使用自定義模型，模型按照配置參數進行填寫。
      - 或是在`config.toml`中 找到`[vlm]`並配置model、base_url、api_key。Web頁面下拉框會出現你填寫的模型。
   - **CLI**：
      - 如果你偏好 CLI 入口，需要在`config.toml`中找到`[vlm]`並配置model、base_url、api_key。


### 2.3 使用Qwen3-Omni

Qwen3-Omni同樣可以在阿里雲百鍊平臺進行申請，具體參數如下，可用於omni_bgm_label.py的音頻自動標註
- **模型名稱**：`qwen3-omni-flash-2025-12-01`
- **Base URL**：`https://dashscope.aliyuncs.com/compatible-mode/v1`

詳細文檔參考：https://bailian.console.aliyun.com/cn-beijing/?tab=doc#/doc

阿里雲模型列表：https://help.aliyun.com/zh/model-studio/models

計費看板：https://billing-cost.console.aliyun.com/home

## 三、Pexels 圖像和影片下載API密鑰配置

1. 打開Pexels網站，註冊賬號，申請API https://www.pexels.com/zh-cn/api/key/ 
<div align="center">
  <img src="https://image-url-2-feature-1251524319.cos.ap-shanghai.myqcloud.com/openstoryline/docs/resource/pexels_api.png" alt="pexels下載圖像和影片API申請" width="70%">
  <p><em>圖1: Pexels API申請頁面</em></p>
</div>

2. 網頁使用：找到Pexels配置，選擇使用自定義key，將API key填入表單中。
<div align="center">
  <img src="https://image-url-2-feature-1251524319.cos.ap-shanghai.myqcloud.com/openstoryline/docs/resource/use_pexels_api_zh.png" alt="pexels API填寫" width="70%">
  <p><em>圖2: Pexels API 使用</em></p>
</div>

3. 本地部署的項目：我們將API填寫在config.toml中的pexels_api_key字段中。作為項目的默認配置

## 四、TTS (文本轉語音) 配置

### 方案一：MiniMax（推薦使用）

- **服務地址**：https://platform.minimaxi.com/docs/api-reference/speech-t2a-http
- **API Key Base url**：https://api.minimax.chat/v1/t2a_v2

**配置步驟**：
1. 創建 API Key
2. 訪問：https://platform.minimax.io/user-center/basic-information/interface-key
3. 獲取並保存 API Key

### 方案二：bytedance（推薦使用）
1. 步驟1：開通音影片字幕生成服務
   使用舊版頁面，找到音影片字幕生成服務：
   - 訪問：https://console.volcengine.com/speech/service/9?AppID=8782592131

2. 步驟2：獲取認證資訊
   查看賬號基本資訊頁面：
   - 訪問：https://console.volcengine.com/user/basics/

<div align="center">
  <img src="https://image-url-2-feature-1251524319.cos.ap-shanghai.myqcloud.com/openstoryline/docs/resource/use_bytedance_tts_zh.png" alt="Bytedance TTS API填寫" width="70%">
  <p><em>圖3: Bytedance TTS API 使用</em></p>
</div>

   需要獲取以下資訊：
   - **UID**: 主賬號資訊中的 ID
   - **APP ID**: 服務接口認證資訊中的 APP ID
   - **Access Token**: 服務接口認證資訊中的 Access Token
   
   本地部署使用修改config.toml中
   ```
   [generate_voiceover.providers.bytedance]
   uid = ""
   appid = ""
   access_token = ""
   ```
   或直接在前端網頁側邊欄填寫。

### 方案三：302.ai （備選方案）

- **服務地址**：https://302.ai/product/detail/302ai-mmaudio-text-to-speech
- **API Key Base url**：https://api.302.ai

詳細文檔請參考：https://www.volcengine.com/docs/6561/80909?lang=zh

## 五： AI 轉場配置

**使用前說明**：AI 轉場會額外觸發模型調用，轉場是在相鄰片段之間逐段生成，片段越多、切分越細，調用次數通常越高，因此資源消耗通常**顯著高於**常規文案或配音流程。

**效果說明**：當前轉場描述由視覺模型基於片段首尾幀自動生成，片段銜接順序由語言模型綜合判斷，因此最終效果受首尾幀內容、提示詞、模型版本和服務波動影響，存在一定隨機性，不保證每次都完全符合預期。

**使用建議**：建議先使用少量片段試跑，確認效果與成本後再批量生成，並提前關注**賬戶餘額**與**計費規則**。

### 方案一：Minimax 海螺
1. Minimax 的 LLM / TTS 服務的API key 通常同樣適用於海螺影片生成服務。如果你已申請過，可直接使用；如果你還沒有申請過，可以前往<a href="https://platform.minimaxi.com/user-center/basic-information" target="_blank">用戶中心</a>申請。

2. 模型名可選擇 `MiniMax-Hailuo-02`，或<a href="https://platform.minimaxi.com/docs/api-reference/video-generation-fl2v" target="_blank">查閱文檔</a>獲取最新支持的模型名。

### 方案二： 阿里通義萬相 Wan
1. 阿里百鍊大模型的 LLM 服務的API key 通常同樣適用於 Wan 影片生成服務。如果你已申請過，可直接使用；如果你還沒有申請過，可以前往<a href="https://bailian.console.aliyun.com/cn-beijing?tab=globalset#/efm/api_key" target="_blank">百鍊控制檯</a>申請。

2. 模型名推薦選擇 wan2.2-kf2v-flash，或<a href="https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide" target="_blank">查閱文檔</a>獲取最新支持的模型名。

## 注意事項

- 所有 API Key 均需妥善保管，避免洩露
- 使用前請確認賬戶餘額充足
- 建議定期檢查 API 調用量和費用
