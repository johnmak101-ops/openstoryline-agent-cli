# OpenStoryline Agent CLI Guide

## Responsibility boundary

OpenStoryline probes files, validates edit plans, and renders video. The calling agent understands media and makes creative decisions. The CLI never invokes an LLM or VLM and never reads `config.toml`.

An agent should start with:

```bash
openstoryline --help
openstoryline inspect --help
openstoryline init --help
openstoryline schema
openstoryline validate --help
openstoryline render --help
```

Use `python cli.py` in place of `openstoryline` when running directly from a source checkout without installation.

## 1. Inspect media

```bash
openstoryline inspect first.mp4 second.jpg --output inventory.json
```

Each result includes a media ID, absolute path, kind, duration in milliseconds, width, height, FPS, and audio metadata. Inspection uses FFprobe; it does not describe visual content.

## 2. Create the initial plan

```bash
openstoryline init first.mp4 second.jpg --output storyline.json --image-duration-ms 3000
```

Videos initially use their complete duration. Images default to 3000 ms each. Clips appear in input order. To replace an existing plan, pass `--force`; otherwise `init` leaves it untouched.

## 3. Understand and edit with the agent

The agent passes the returned source paths to its own video-recognition tools or MCP servers. It can then:

- Write an observation into each clip's `caption`.
- Remove or reorder clips and change their IDs, provided IDs remain unique.
- Trim videos with `source_start_ms` and `source_end_ms`.
- Change `duration_ms` to alter playback duration. Video playback rate is derived from source duration divided by output duration.
- Add subtitles with explicit timeline ranges.
- Add local voiceover or background-music files.
- Set canvas, font, audio, FPS, and quality options under `render`.

Run `openstoryline schema` for the complete machine-readable contract. Unknown fields are rejected so mistakes do not pass silently.

### Audio examples

Voiceover:

```json
{
  "id": "narration_0001",
  "kind": "voiceover",
  "source": "audio/narration.mp3",
  "source_start_ms": 0,
  "source_end_ms": 4000,
  "start_ms": 0,
  "end_ms": 4000
}
```

Background music for a video whose clips total 12000 ms:

```json
{
  "id": "music_0001",
  "kind": "bgm",
  "source": "audio/music.mp3",
  "source_start_ms": 0,
  "source_end_ms": 30000,
  "start_ms": 0,
  "end_ms": 12000
}
```

Background music must start at zero and span the complete video timeline. The renderer loops or trims it to fit. Voiceover can use explicit source and timeline windows. The CLI does not synthesize speech.

## 4. Validate

```bash
openstoryline validate storyline.json
```

Validation rejects unknown fields, duplicate IDs, missing files, invalid durations, reversed source ranges, source ranges beyond known media duration, and subtitle/audio ranges beyond the final video duration. Relative media and font paths resolve from the plan directory. The normalized plan is printed as JSON.

## 5. Render

```bash
openstoryline render storyline.json --output outputs/final.mp4
```

The destination must end in `.mp4`. Existing files are preserved unless `--force` is supplied:

```bash
openstoryline render storyline.json --output outputs/final.mp4 --force
```

The result includes the absolute output path, basename, duration in seconds, and output dimensions.

## Render defaults

| Field | Default | Meaning |
|---|---:|---|
| `aspect_ratio` | `null` | Infer from clips; accepts values such as `16:9` or `9:16` |
| `output_max_dimension_px` | `1080` | Longest output side, from 2 to 4096 |
| `clip_compose_mode` | `padding` | `padding` preserves the image; `crop` center-crops |
| `fps` | `null` | Infer from clips, otherwise 25 |
| `crf` | `23` | H.264 quality; lower means higher quality and larger files |
| `include_video_audio` | `false` | Include original source audio |
| `font_path` | `null` | Optional local font; otherwise Pillow's default font |
| `font_size` | `40` | Base subtitle font size |
| `margin_bottom` | `270` | Base subtitle bottom margin |
| `stroke_width` | `2` | Subtitle outline width |
| `bgm_volume_scale` | `0.25` | Background-music multiplier |
| `tts_volume_scale` | `2.0` | Voiceover multiplier |
| `video_volume_scale` | `1.0` | Original-audio multiplier |

Colors are JSON arrays: background `[R,G,B]`; subtitle and stroke colors `[R,G,B,A]`.

## Errors and automation

- Success: exit `0`, one JSON document on stdout.
- Runtime or validation failure: nonzero exit and `{"error":{"type":"...","message":"..."}}` on stderr.
- Argument-parser errors use argparse's normal help/error output.
- MoviePy and registry logging are kept away from the render command's JSON stdout.

## Hosted features

The upstream repository also contains a web/MCP/LangChain application. That separate workflow can use hosted LLM, VLM, Pexels, TTS, and AI-transition providers. None is started or configured by this CLI. For the original application, use `requirements.txt` and the upstream documentation instead of the CLI-only installation.
