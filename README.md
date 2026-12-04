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

## Keyless scope

The CLI supports local video/images, trimming and ordering, playback-duration changes, subtitles, source audio, local voiceover files, and background music. Background music must span the full video and is looped or trimmed to fit.

Hosted script generation, Pexels search, cloud speech synthesis, and AI-generated transitions are intentionally outside the keyless CLI. Supply any needed media or audio as local files. The upstream web/MCP application remains in the repository for users who want the original hosted-model workflow; its dependencies and API-key requirements do not apply to this CLI.

See [the complete CLI guide](docs/agent-cli.md) for all plan fields and audio examples.

## License and attribution

Apache License 2.0, matching upstream. See [LICENSE](LICENSE). Original project: [FireRedTeam/FireRed-OpenStoryline](https://github.com/FireRedTeam/FireRed-OpenStoryline).
