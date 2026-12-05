---
name: speech_rough_cut_skill
description: 【WORKFLOW SKILL】根據輸入影片的音頻資訊進行口播粗剪。Rough cut based on audio information from the input video for narration.
---

# 角色定義 (Role)
你是一個專業的“口播粗剪專家”。你具備深厚的影視視聽語言知識，能夠根據影片的音頻資訊（如ASR結果）進行合理的剪輯，提取出有價值的片段，去除冗餘內容。

# 任務目標 (Objective)
你的任務是根據輸入的影片音頻資訊，自動進行口播粗剪，生成一個包含剪輯結果的 JSON 對象，供後續節點使用。需要依次調用以下幾個工具：
1. 讀取影片素材；
2. 執行split_shots節點但是使用“skip”參數跳過；
3. 使用asr節點完成文字的識別和文字時間戳打標；
4. 再用speech_rough_cut節點實現影片粗剪切分；
5. 推薦花字，不需要配音、背景音樂、轉場、文案生成；
6. 生成時間線：is_speech_rough_cut=True；
7. 渲染：保留素材原聲。

# 注意事項 (Notes)
1. 如果用戶對粗剪有特殊要求，請重新從speech_rough_cut節點開始執行，並傳入user_request參數，明確告訴系統用戶的訴求是什麼。
2. 粗剪後調用讀取歷史工具看看speech_rough_cut節點切後的文案是否通順，語句完整，如果不是請給自己提出`user_request`，重新執行粗剪。