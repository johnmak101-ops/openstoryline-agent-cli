---
name: openstoryline-ecosystem
description: Route OpenStoryline video tasks to VLM inspection bridges (Composio OpenRouter qwen/qwen4-max, OOMOL, or degraded OCR/contact-sheet fallbacks) and optional local renderers, stickers, or specialist video skills. Use when an agent lacks native vision, needs external VLM frame/video review, or needs optional rendering/media tools. Do not use for standalone non-video scripting or silent paid API calls without authorization.
---

# OpenStoryline Ecosystem

Choose the lightest capability that satisfies the current task. OpenStoryline owns the edit plan and built-in keyless workflow; external tools and VLM bridges are optional capabilities, never assumed dependencies.

## 1. Visual Capability Preflight (Run First)

Before claiming you can see or judge any video or image, verify your actual perception mode:

1. **Native vision:** Confirm the host runtime can truly perceive pixels (if reading a `.png`/`.jpg` returns raw bytes or hex instead of visual content, `host_vision` is **false**).
2. **External VLM bridge:** If `host_vision` is false, check whether an authorized bridge exists before touching the timeline:
   - **Composio OpenRouter (Primary):** `composio link openrouter --list` (`ACTIVE`) → call `composio proxy` (OpenRouter `/chat/completions`, supports `image_url` + `video_url`) or `composio execute OPENROUTER_CREATE_MESSAGE` (`-d @payload.json`), using `qwen/qwen4-35b-a3b` for bulk scan and `qwen/qwen4-max` (`max_tokens >= 4096`) for aesthetics/QC. For local `.mp4` or zero-base64 frames, stage via `oo file upload "<file>" --json` first.
   - **OOMOL LLM Gateway:** `oo llm config --json` with vision model override (`gemini-3.8-flash`, `qwen3.8-flash`, `gpt-6.1-sol`) — never use default text-only `oomol-chat`.
   - **Other VLM / OCR:** Composio `OPENAI_CREATE_CHAT_COMPLETION` / `MINIMAX_GENERATE_TEXT` (`MiniMax-M3`), or DeepSeek `deepseek-flash` (images only).
3. **Degraded No-VLM Mode:** If neither native vision nor an authorized VLM bridge is available, declare Degraded Mode upfront and route to ROI-cropped change-triggered OCR (for burned-in labels) + deterministic quality signals + Human Contact-Sheet Picker. **Never guess visual contents.**

Read [references/vlm-bridges.md](references/vlm-bridges.md) for exact `-d @payload.json` contracts, cost tiers, and verified Composio/OpenRouter traps before invoking any VLM bridge.

## 2. Discover local integrations

Run:

```bash
openstoryline integrations list
openstoryline integrations doctor
```

An installed skill and an executable CLI are different capabilities. Read the reported paths and use only what is actually available. Never install, update, authenticate, or invoke a paid provider silently.

## 3. Routing

| Need | Preferred route | Built-in / Degraded fallback |
|---|---|---|
| Native video understanding | Host native video tools → `composio proxy` with `video_url` (`qwen/qwen4-max` / `qwen/qwen4-35b-a3b`; for local `.mp4`, stage via `oo file upload "<clip.mp4>" --json`, never Composio `--file` staging) or Composio `MINIMAX_GENERATE_TEXT` (`MiniMax-M3`) | Extract keyframes via `openstoryline frames` and inspect images |
| Image / keyframe understanding (text-only agent) | `composio proxy` / `OPENROUTER_CREATE_MESSAGE` with `-d @payload.json` (`qwen/qwen4-35b-a3b` for bulk sync; `qwen/qwen4-max` for money shots & `preview.jpg` QC) | OOMOL `gemini-3.8-flash` via `oo llm config --json`, or Human Contact-Sheet Picker |
| Burned-in label / chyron sync without VLM | ROI-cropped change-triggered OCR → `label -> [start_ms, end_ms]` sync table + deterministic sync check | Human verification on candidate contact sheet |
| Technical quality (blur / exposure / cuts) without VLM | `PySceneDetect` / FFmpeg `scdet`, Laplacian sharpness, histogram exposure, optical flow | Ask user via contact sheet |
| Existing static sticker | Built-in overlays | Same |
| Animated sticker generation | `motion-sticker-pack` with `light-motion-local` | Use an existing Animated WebP/GIF or omit the sticker |
| Typed titles, lower thirds, logos, safe zones | `motion-graphics` with its local `ffmpeg-skill` checkout | Built-in overlays and subtitles |
| Story, art direction, motion parts, richer QC | `motion-pack` skills | Built-in demo brief, storyboard, audit, and preview |
| Specialist social/talking-head treatment | `open-edits` only when the user wants that style | Restrained built-in demo workflow |
| Specialist local media processing | `ffmpeg-skill` | Built-in FFmpeg/MoviePy commands |

For the external render backend, use `openstoryline render PLAN --backend motion-graphics`. Configure `MOTION_GRAPHICS_FFMPEG_SKILL_DIR` when the checkout is not discoverable. Unsupported rotation, animated overlays, or explicit z-order must use the built-in backend; never drop those features silently.

## 4. Evidence boundaries

- Do not claim visual understanding without native video or inspected frames (either directly or via an authorized VLM bridge).
- For `native_video` or `extracted_frames` (including VLM-bridge inspections), save and cite the inspected frame paths in `evidence` and set `understanding_status: observed`.
- For user descriptions or contact-sheet picks, use `user_supplied` with `user_confirmed` only after actual user confirmation.
- Use `metadata_only` or `unknown` when evidence is insufficient; the demo audit rejects it as visual proof.
- A transcript or filename does not prove visual claims.
- A generated `preview.jpg` is not visually reviewed until inspected by native vision, a VLM bridge (`composio proxy` / `OPENROUTER_CREATE_MESSAGE` with `qwen/qwen4-max`), or the user.

## 5. Safety and quality

- Prefer local and keyless routes first. External VLM API calls, hosted generation, uploads, and paid operations require already-configured user credentials or explicit user authorization; state the provider/model before running bulk paid scans.
- Never print, log, or commit API keys (`oo llm config` `apiKey` must stay strictly in memory), and never print full temporary signed `downloadUrl` values from `oo file upload` in logs or final user responses.
- Preserve source URLs, licences, asset hashes, and provenance where available.
- Review third-party licences before copying code or assets. Code licences do not automatically cover media.
- Do not execute external setup scripts merely because a skill suggests them.
- Use the fewest tools and visual elements that satisfy the evidence and creative direction.
