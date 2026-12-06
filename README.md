# OpenStoryline Agent CLI

A keyless, CLI-first customization of [FireRedTeam/FireRed-OpenStoryline](https://github.com/FireRedTeam/FireRed-OpenStoryline).

An external agent supplies video understanding and editorial judgment. OpenStoryline supplies deterministic media inspection, strict JSON plan validation, and local MP4 rendering. There is no interactive chat loop and no LLM/VLM API-key validation in this CLI.

## Requirements

- Python 3.11 or newer
- FFmpeg and FFprobe on `PATH`
- Windows, macOS, or Linux

## Install

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

macOS or Linux:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

From a source checkout, `python cli.py` is equivalent to `openstoryline`.

### Debian

Debian 12 provides Python 3.11, which matches the minimum requirement. Install the core dependencies:

```bash
sudo apt update
sudo apt install python3 python3-venv ffmpeg git
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

For Chinese subtitles, install a CJK-capable font and set its path under `render.font_path`:

```bash
sudo apt install fonts-noto-cjk fontconfig
fc-list :lang=zh file
```

A typical path is `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc`; use the actual path returned by `fc-list`.

The core CLI is headless and needs no VLM, API key, or desktop session. It is currently verified on Windows; Debian support is designed for portability but still needs a clean Debian verification run. Optional external integrations have separate dependencies. HyperFrames/motion-pack components may additionally require Node.js, Chrome/Chromium, or a GPU.

## Agent workflow

```bash
# Discover every command and option.
openstoryline --help
openstoryline render --help

# Read source metadata. No recognition or hosted model call occurs.
openstoryline inspect video.mp4 image.jpg --output inventory.json

# Create an initial sequential edit plan.
openstoryline init video.mp4 image.jpg --output storyline.json

# Inspect the plan contract before editing it.
openstoryline schema > plan.schema.json
```

The agent then uses **its own video-recognition or MCP tools** on the source paths. It edits `storyline.json` to record captions, select and reorder clips, trim source ranges, adjust durations, and add subtitles or local audio files.

```bash
# Resolve paths and reject malformed plans.
openstoryline validate storyline.json

# Render locally without API keys.
openstoryline render storyline.json --output outputs/final.mp4

# Explicitly allow replacement when rendering again.
openstoryline render storyline.json --output outputs/final.mp4 --force

# Likewise, init requires --force before replacing an existing plan.
openstoryline init video.mp4 image.jpg --output storyline.json --force
```

Successful commands print JSON to stdout. Diagnostics go to stderr, and failures return a nonzero exit code.

## Plan example

```json
{
  "version": 1,
  "title": "My travel story",
  "clips": [
    {
      "id": "clip_0001",
      "source": "media/beach.mp4",
      "kind": "video",
      "source_start_ms": 1000,
      "source_end_ms": 5000,
      "duration_ms": 4000,
      "caption": "Waves roll onto a quiet beach; good opening shot.",
      "width": 1920,
      "height": 1080,
      "fps": 30,
      "source_duration_ms": 12000
    }
  ],
  "subtitles": [
    {"text": "A quiet beginning", "start_ms": 0, "end_ms": 2500}
  ],
  "audio": [],
  "render": {
    "aspect_ratio": "16:9",
    "output_max_dimension_px": 1080,
    "clip_compose_mode": "crop",
    "include_video_audio": true
  }
}
```

Relative source paths resolve from the plan file's directory. Captions are agent-supplied metadata; the renderer does not send them to a model.

## Use-case demos and visual quality

Use `demo-init` when the goal is a product or feature demo. It adds an audience brief and a storyboard skeleton to the plan. The included `.claude/skills/openstoryline-use-case-demo` skill directs the agent to capture real product evidence, complete the storyboard, review assets visually, and inspect a rendered preview.

For stronger creative alignment, the required `.claude/skills/grill-user` skill interviews the user one decision at a time, challenges vague style words, checks available product proof, and records full-auto choices as explicit assumptions. Its output is a reusable `creative-direction.json`; use `direction-schema` for the contract and pass it to `demo-init --direction`. The audit blocks unconfirmed direction and unresolved questions.

```bash
openstoryline demo-init product-recording.mp4 --output demo.json \
  --audience "Operations managers" \
  --message "Reports without manual setup" \
  --cta "Try the sample project" \
  --use-case "Create report" \
  --use-case "Share result"

# Register and visually compare local stickers/elements.
openstoryline assets add arrow.png --id arrow_red --kind sticker \
  --tags arrow,pointer --style minimal --license CC0
openstoryline assets search arrow
openstoryline assets contact-sheet --query arrow --output assets.jpg

# Complete demo.json, then run automated checks and generate a visual preview.
openstoryline audit demo.json
openstoryline preview demo.json --output preview.jpg
openstoryline render demo.json --output demo.mp4
```

Plans support still-image and Animated WebP/GIF overlays with normalized position, width, opacity, rotation, timing, role, and stacking order. The audit checks storyboard completeness, evidence provenance, real clip observations, subtitle contrast and density, and overlapping decorative overlays. Automated checks do not replace the agent's visual preview review.

## Optional ecosystem integrations

Discover local video tools and agent skills without executing them:

```bash
openstoryline integrations list
openstoryline integrations doctor
```

Optional adapters cover `ffmpeg-skill`, `motion-graphics-skill`, `motion-sticker-pack`, `motion-pack`, `watch`, and `open-edits`. The CLI also provides frame extraction for image-only agents and an explicit `render --backend motion-graphics` route with a typed graphics contract.

See [integration setup and capability boundaries](docs/integrations.md). External projects are optional and are not bundled; local/keyless routes remain the default.

Guidance is informed by [Atlassian's product-demo practices](https://www.atlassian.com/blog/loom/product-demonstration) and the [W3C text-contrast baseline](https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html). See [related open-source video projects](docs/related-projects.md) for the GitHub research behind the director, deterministic rendering, and QC patterns.

## Keyless scope

The CLI supports local video/images, trimming and ordering, playback-duration changes, subtitles, still-image stickers/overlays, source audio, local voiceover files, background music, asset search, and rendered contact-sheet previews. Background music must span the full video and is looped or trimmed to fit.

Hosted script generation, Pexels search, cloud speech synthesis, and AI-generated transitions are intentionally outside the keyless CLI. Supply any needed media or audio as local files. The upstream web/MCP application remains in the repository for users who want the original hosted-model workflow; its dependencies and API-key requirements do not apply to this CLI.

See [the complete CLI guide](docs/agent-cli.md) for all plan fields and audio examples.

## License and attribution

Apache License 2.0, matching upstream. See [LICENSE](LICENSE). Original project: [FireRedTeam/FireRed-OpenStoryline](https://github.com/FireRedTeam/FireRed-OpenStoryline).
