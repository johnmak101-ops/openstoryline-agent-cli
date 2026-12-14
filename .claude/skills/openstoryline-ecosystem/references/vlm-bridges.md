# VLM Bridges & Degraded-Vision Fallbacks

Use this reference when the host agent cannot inspect images or video natively (for example, `read` on a PNG returns raw bytes instead of visual perception).

`openstoryline` itself stays 100% keyless. These bridges run strictly in the agent layer to produce grounded `caption`, `understanding_method`, `understanding_status`, and `evidence` fields before `validate` and `audit`.

---

## 1. Primary Bridge: Composio OpenRouter (`qwen/qwen4-max` & `qwen/qwen4-35b-a3b`)

Link your OpenRouter BYOK key once via `composio link openrouter` (or Composio dashboard).

### Two-Pass Cost Strategy

| Pass | Model | Input Modalities | Pricing (OpenRouter) | Use For |
|---|---|---|---|---|
| **Pass 1 — Bulk Scan** | `qwen/qwen4-35b-a3b` | `text + image + video` | \$0.024 / 1M in | Bulk 1 fps keyframe tagging, scene/room labeling, narration-visual sync indexing |
| **Pass 2 — Review & QC** | `qwen/qwen4-max` | `text + image + video` | \$1.425 / 1M in | Aesthetic scoring, "money shot" selection, framing/lighting judgment, final `preview.jpg` QC |

Prefer the stdlib helper [scripts/vlm_inspect.py](../scripts/vlm_inspect.py) over hand-rolled shell JSON:

```bash
# Pass 1: cheap scan on extracted frames
python .claude/skills/openstoryline-ecosystem/scripts/vlm_inspect.py \
  --provider composio-proxy --preset scan --json-mode \
  --images frames/frame_0001_00000000ms.png frames/frame_0002_00001000ms.png \
  --prompt "Label each frame in JSON: frame_index, scene_label, shot_scale, quality_issues."

# Pass 2: high-accuracy review of candidate money shots or preview contact sheet
python .claude/skills/openstoryline-ecosystem/scripts/vlm_inspect.py \
  --provider composio-proxy --preset review --json-mode \
  --images preview.jpg \
  --prompt "Check subtitle legibility, framing, collisions, and pick the strongest hero shot."
```

### Route A vs. Route B in Composio

- **Route A (`composio-proxy`, recommended for BYOK):** Calls `https://openrouter.ai/api/v1/chat/completions` through `composio proxy --toolkit openrouter`. Supports `image_url` (base64 or HTTPS), `video_url` (public HTTPS video URL), and `response_format: {"type": "json_object"}`.
- **Route B (`composio-messages`):** Calls `composio execute OPENROUTER_CREATE_MESSAGE` using Anthropic `/messages` format (`{"type": "image", "source": {"type": "base64", ...}}`). Works on both Instant and BYOK accounts, supports images and PDFs (no `video_url`), and caps `max_tokens` at `1024` on Instant accounts.

### Zero-Base64 Route for Local `.mp4` Videos & Frames (`oo file upload` → `composio proxy`)

When you want to pass a **local `.mp4` video clip** as `video_url` (or avoid base64 for local images), stage the file temporarily through OOMOL:

1. Upload locally (up to 500 MiB; expires after 7 days):
   ```bash
   oo file upload "clip.mp4" --json
   ```
2. Pass the returned `downloadUrl` straight into `composio-proxy` (zero base64):
   ```bash
   python .claude/skills/openstoryline-ecosystem/scripts/vlm_inspect.py \
     --provider composio-proxy --preset scan --json-mode \
     --video-url "<downloadUrl>" \
     --prompt "List shots with timestamps, scene labels, and quality issues."
   ```
3. Treat `downloadUrl` as sensitive—keep it in memory/temp payloads only, and never print full signed URLs in logs or final user responses.

### Verified Pitfalls (Do Not Hit)

1. **Never use `OPENROUTER_CREATE_CHAT_COMPLETION` in Composio:** Its Composio tool schema locks `messages[].content` to `type: "string"`, so multimodal arrays fail validation.
2. **Never use `GEMINI_GENERATE_CONTENT` in Composio:** Its schema only accepts `prompt: string` (text/TTS only, no image or video input).
3. **`qwen/qwen4-max` reasoning starvation:** Reasoning is enabled by default and shares `max_tokens` with the final answer. Always set `max_tokens >= 4096` (default in `vlm_inspect.py`), otherwise reasoning can exhaust the budget and return empty `content`.
4. **Anthropic `/messages` contract (`OPENROUTER_CREATE_MESSAGE`):** `max_tokens` is mandatory; `system` must be a top-level field (not `{"role": "system"}` inside `messages`); omit custom `temperature` if a reasoning model rejects values other than `1.0`.
5. **Windows PowerShell quoting & CLI limits:** Never pass base64 JSON inline on the command line. Always write JSON to a file and pass `-d @payload.json` (handled automatically by `vlm_inspect.py`).
6. **Composio 24h S3 staging (`--file` / `POST /api/v3.1/files/upload/request`) does NOT work for OpenRouter:** `/api/v3.1/files/upload/request` returns a `PUT`-only upload URL and an internal S3 `key` that Composio only resolves for schema fields marked `file_uploadable` (such as Slack/Gmail/Drive uploads). Neither `OPENROUTER_CREATE_MESSAGE` nor `composio proxy` has a `file_uploadable` parameter, so local files must use either inline base64 (for PNG/JPG frames) or `oo file upload` (for a readable `GET` `downloadUrl` for images or local `.mp4` clips).

---

## 2. Qwen-VL Input Strategy & Structured Shot Prompt

Choose the lightest input format that proves the claim:

| Input Mode | How | Best For | Tradeoff |
|---|---|---|---|
| **Native `video_url`** | `--provider composio-proxy --video-url https://...` | Motion smoothness, transitions, pacing, exact event timing (M-RoPE native temporal encoding) | Requires public/presigned HTTPS URL; higher token cost |
| **Discrete Keyframes** | `openstoryline frames clip.mp4 --output frames/ --fps 1 --width 640` → `--images ...` | Timestamped shot-by-shot selection, room/step identification, narration-visual sync | Misses micro-motion between sampled frames |
| **Contact Sheet** | `openstoryline preview plan.json --output preview.jpg` → `--images preview.jpg` | Subtitle legibility, overlay collisions, visual consistency, or human money-shot pick | Lower per-frame resolution; spatial grid order |

### Structured JSON Shot-Analysis Prompt Template

```text
Inspect these timestamped frames in order. Return a single JSON object with key "shots":
[
  {
    "frame_index": 0,
    "scene_label": "short concrete description of what is visible",
    "shot_scale": "wide_establishing | medium | closeup | ui_screen",
    "aesthetic_score_1_10": 8,
    "issues": ["blur | overexposed | dark | clutter | subtitle_collision | none"],
    "money_shot_candidate": true
  }
]
Base every field strictly on what is visible. Do not invent off-screen details.
```

---

## 3. Alternative VLM Bridges

Use these when Composio OpenRouter is unavailable or the user explicitly prefers another provider:

1. **OOMOL LLM Gateway (`--provider oomol`):**
   - **Pitfall:** `oo search` only exposes media generation and OCR connectors, and `oo llm config --json` defaults to `oomol-chat` (text-only).
   - **Fix:** `vlm_inspect.py --provider oomol` calls `oo llm config --json` in memory, keeps `apiKey` strictly in memory (never print or commit it), and overrides the model to a vision-capable gateway model such as `gemini-3.8-flash` (fast default), `gpt-6.1-sol`, `qwen3.8-flash`, or `deepseek-flash`.
2. **Composio OpenAI / MiniMax:**
   - `OPENAI_CREATE_CHAT_COMPLETION` accepts OpenAI `image_url` content parts.
   - `MINIMAX_GENERATE_TEXT` with `MiniMax-M3` / `MiniMax-M3.1-Flash-Preview` accepts `text`, `image_url`, and `video_url` (may require `composio link minimax` if Instant restricts it; `MiniMax-M2*` models are text-only).
3. **DeepSeek Direct API (`deepseek-flash`):**
   - Only `deepseek-flash` supports vision (`deepseek-v4-flash-vision-exp` is a legacy alias; `deepseek-chat` is text-only).
   - Images only (JPEG/PNG/GIF/WebP), up to 600 images/request, max 1,024 tokens/image at full detail, or pass `"detail": "low"` (512×512) for fast bulk scanning. Strong at UI/screenshots/OCR; use `qwen/qwen4-max` or `gemini-3.8-flash` for photo/video aesthetics.

---

## 4. Degraded No-VLM Mode (When No VLM Is Authorized or Available)

Never guess visual content or pretend frames were inspected. When both native host vision and external VLM bridges are unavailable:

### A. Burned-In Label / Chyron ROI-OCR Indexing
For real estate tours, broadcasts, slides, or UI recordings with burned-in section labels (e.g., `"窗外景觀 - 海景"`, `"單位外部 - 露台"`):
1. **Locate and crop the fixed label ROI** rather than OCRing the full frame (prevents background signage false positives).
2. **Trigger OCR only on change:** Run local shot-boundary detection (`PySceneDetect` / FFmpeg `scdet`) or pixel-diff/SSIM on the cropped ROI, and invoke OCR only when the ROI changes (reduces ~90 frames in a 90s clip to ~10–15 calls).
3. **Smooth transitions:** Collapse frame-level OCR reads across fades into clean `[label, start_ms, end_ms]` intervals, discarding 1-frame transition artifacts.
4. **Enforce deterministic sync:** Cross-check every narration/subtitle `[start_ms, end_ms]` window against the active label interval before `render`. Fail the audit if narration mentions a room/step whose label is not active on screen.

### B. Deterministic Local Signal Filtering (Keyless)
- **Shot cuts:** `PySceneDetect` or FFmpeg `scdet` to avoid mid-transition trims.
- **Sharpness / blur:** OpenCV Laplacian variance per sampled frame.
- **Exposure:** Grayscale luminance histogram spread (drop black/blown-out frames).
- **Camera stability:** Dense optical flow magnitude to separate steady pans from shake.

### C. Human Contact-Sheet Money-Shot Picker
Generate numbered candidate frames per scene/room (`openstoryline frames` + contact sheet or `openstoryline preview`) and ask the user **one** focused question (e.g., *"Which hero shot for Sea View: #2 or #5?"*) instead of guessing aesthetics blindly or forcing full-video re-renders.
