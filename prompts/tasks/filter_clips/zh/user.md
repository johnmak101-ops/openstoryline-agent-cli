用戶要求: {{user_request}}
請根據用戶要求，判斷下面所有 clips 是否保留
{{clip_captions}}
輸出格式如下：
注意:只輸出以下要求格式的內容，嚴格禁止輸出其他內容
```json
{
  "results": [
    {"clip_id": "clip_0001", "keep": true},
    {"clip_id": "clip_0002", "keep": false}
  ]
}
```