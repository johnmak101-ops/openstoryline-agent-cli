# Optional Video Ecosystem Integrations

OpenStoryline uses an adapter model: the edit plan and built-in renderer remain authoritative, while external projects provide optional capabilities. Nothing external is required for the built-in keyless workflow, and no third-party code is bundled into this repository.

## Discover integrations

```bash
openstoryline integrations list
openstoryline integrations doctor
```

`list` shows the supported catalog and fallbacks. `doctor` reads `PATH`, the active Python environment, project skill folders, and standard user skill folders. It does not execute an integration or contact a provider.

An `available` result can mean an executable, an installed agent skill, or both. Inspect `executable` and `skill_paths` to distinguish them.

## Supported projects

| Integration | Purpose | Keyless route |
|---|---|---|
| [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | Local media processing, verification, safe-area and review workflows | Local FFmpeg |
| [motion-graphics-skill](https://github.com/kajisho5/motion-graphics-skill) | Typed graphics execution, titles, lower thirds, image overlays, subtitles and provenance | Local ffmpeg-skill checkout |
| [motion-sticker-pack](https://github.com/kobingogo/motion-sticker-pack) | Transparent and animated character stickers with approval and provenance | `light-motion-local` |
| [motion-pack](https://github.com/ANVEAI/motion-pack) | Story, frame design, motion parts, storyboards, visual and audio QC | Local skills and parts |
| [watch](https://github.com/bradautomates/claude-video) | Timestamped frame and transcript evidence, reference analysis | `local` engine |
| [open-edits](https://github.com/kevinbadi/open-edits) | Specialist talking-head, social, reaction-asset and reference-style workflows | Local Python where supported by the selected skill |

Use the primary repository's current installation instructions and review its licence before installing. Hosted generation, uploads, transcription, and paid operations are not implied by these integrations and require separate explicit authorization.

## Motion-graphics render backend

Install `motion-graphics-skill` and make its `motion-graphics` command available. Provide the matching `ffmpeg-skill` checkout:

```bash
export MOTION_GRAPHICS_FFMPEG_SKILL_DIR=/absolute/path/to/ffmpeg-skill
```

Windows PowerShell:

```powershell
$env:MOTION_GRAPHICS_FFMPEG_SKILL_DIR="C:\path\to\ffmpeg-skill"
```

Render explicitly through the external backend:

```bash
openstoryline render storyline.json --output final.mp4 --backend motion-graphics
```

OpenStoryline first renders the base clips and audio using the built-in renderer, then delegates a typed graphics document to `motion-graphics`. The external result and provenance are included under `external` in the JSON response.

The adapter currently supports:

- Still PNG/JPEG overlays
- Text subtitles
- Opacity and static overlay width
- Explicit fonts
- Approximation of normalized overlay positions to the external nine-position grid, reported as warnings

It rejects animated overlays, rotation, and explicit `z_index`; use the built-in backend for those features. No arbitrary FFmpeg filter, shell command, or executable is accepted through the edit plan.

## Animated WebP and GIF overlays

The built-in backend supports still PNG/JPEG/WebP/BMP and animated WebP/GIF. Animated assets are decoded locally with Pillow, looped over the overlay window, and composited with an alpha mask.

```json
{
  "id": "animated_focus",
  "source": "assets/focus.webp",
  "role": "annotation",
  "start_ms": 1000,
  "end_ms": 3000,
  "position": {"x": 0.75, "y": 0.30},
  "width_ratio": 0.12
}
```

For sticker generation, `motion-sticker-pack` is optional. Existing animated assets can be used without it.

## Frame evidence without native video understanding

```bash
openstoryline frames input.mp4 --output frames/ --at 0,1500,3000
openstoryline frames input.mp4 --output frames/ --fps 1 --max-frames 20 --width 640
```

The JSON result contains source paths, exact timestamps, and `status: unreviewed`. The CLI performs extraction only; an image-capable agent must inspect the frames before claiming understanding.

Clips support explicit evidence provenance:

```json
{
  "caption": "The report appears after Generate is clicked.",
  "understanding_method": "extracted_frames",
  "understanding_status": "observed",
  "evidence": ["frames/frame_0001_00000000ms.png"]
}
```

Methods are `native_video`, `extracted_frames`, `audio_transcript`, `user_supplied`, `metadata_only`, and `unknown`. Statuses are `observed`, `user_confirmed`, `inferred`, and `unknown`.

For demo audits, native-video/frame claims need observed evidence paths. User-supplied claims need explicit user confirmation. Transcripts and metadata alone do not prove visual claims. Unknown or inferred evidence fails as real product proof.

### External VLM bridges and degraded-mode fallbacks (optional agent layer)

The `openstoryline` CLI itself stays 100% keyless and never invokes external models. When a text-only host agent cannot perceive images or video directly, see [`.claude/skills/openstoryline-ecosystem/references/vlm-bridges.md`](../.claude/skills/openstoryline-ecosystem/references/vlm-bridges.md) and its stdlib helper [`.claude/skills/openstoryline-ecosystem/scripts/vlm_inspect.py`](../.claude/skills/openstoryline-ecosystem/scripts/vlm_inspect.py):

- **Composio OpenRouter bridge (authorized BYOK/Instant):** Two-pass workflow using `qwen/qwen4-35b-a3b` for low-cost bulk keyframe scanning and `qwen/qwen4-max` for aesthetic/money-shot selection and `preview.jpg` QC (via `composio proxy` or `OPENROUTER_CREATE_MESSAGE`). For local `.mp4` clips without base64, temporarily stage via `oo file upload` to get a readable `downloadUrl` for `video_url` (Composio's `--file` S3 staging only applies to `file_uploadable` tools, not OpenRouter).
- **OOMOL LLM gateway:** Run `oo llm config --json` in memory and override the text-only `oomol-chat` default with a vision model such as `gemini-3.8-flash`.
- **Degraded No-VLM Mode:** When no VLM is authorized, combine ROI-cropped change-triggered OCR (for videos with burned-in room/section labels) with a deterministic narration-to-visual sync check and a human contact-sheet money-shot pick.

## Agent routing

The `.claude/skills/openstoryline-ecosystem` skill routes tasks to available external capabilities and built-in fallbacks. The use-case-demo skill loads it when specialist capabilities are relevant.

## Debian setup

Install the core prerequisites:

```bash
sudo apt update
sudo apt install python3 python3-venv ffmpeg git
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

For CJK subtitles:

```bash
sudo apt install fonts-noto-cjk fontconfig
fc-list :lang=zh file
```

Set the selected font in `render.font_path`. A common Noto path is `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc`, but the output of `fc-list` is authoritative.

For the optional motion-graphics backend, install `motion-graphics-skill`, clone `ffmpeg-skill`, then configure:

```bash
export MOTION_GRAPHICS_FFMPEG_SKILL_DIR=/absolute/path/to/ffmpeg-skill
motion-graphics doctor --json --ffmpeg-skill "$MOTION_GRAPHICS_FFMPEG_SKILL_DIR"
```

The core CLI is headless and does not require a VLM or API key. The current verification evidence is Windows-only; run a clean Debian installation, real render, animated-overlay test, and external-backend doctor before treating a Debian deployment as verified. Optional motion-pack/HyperFrames components may require Node.js, Chrome/Chromium, or a GPU.
