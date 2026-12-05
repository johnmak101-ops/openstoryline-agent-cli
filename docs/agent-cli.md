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

## Optional ecosystem integrations

Use `integrations list` and `integrations doctor` to discover optional local renderers and agent skills. See [integration setup, external backend limits, frame evidence, and capability routing](integrations.md).

## Hosted features

The upstream repository also contains a web/MCP/LangChain application. That separate workflow can use hosted LLM, VLM, Pexels, TTS, and AI-transition providers. None is started or configured by this CLI. For the original application, use `requirements.txt` and the upstream documentation instead of the CLI-only installation.

## Use-case demos

`demo-init` extends a normal plan with a `demo` brief and a `storyboard` skeleton:

```bash
openstoryline demo-init product.mp4 --output demo.json \
  --audience "Operations managers" \
  --message "Reports without manual setup" \
  --cta "Try the sample project" \
  --use-case "Create report" \
  --use-case "Share result" \
  --reference "https://example.com/reference-demo"
```

A demo brief accepts at most three use cases and defaults to `require_real_product: true`. Complete each storyboard scene with existing `clip_ids`, a `viewer_takeaway`, and concrete `visual_proof`. Add agent-written visual observations to every clip's `caption`.

Use-case scenes must remain in the same order as `demo.use_cases`, with matching viewer takeaways. `audit` rejects incomplete scenes and uncaptioned clips. These checks support, but cannot prove, semantic accuracy; the agent must inspect the actual product and preview.

The repository includes `.claude/skills/openstoryline-use-case-demo/SKILL.md`, which provides the complete agent workflow and editorial constraints. It uses real product evidence and restrained visuals rather than generic stock-footage proof.

## Asset registry

The registry is a local JSON file, defaulting to `assets.json`. Registration does not copy or upload the source.

```bash
openstoryline assets add arrow.png --registry assets.json --id arrow_red \
  --kind sticker --tags arrow,pointer --style minimal,flat \
  --license CC0 --source-url "https://example.com/arrow"

openstoryline assets list --registry assets.json --kind sticker
openstoryline assets search arrow --registry assets.json --style minimal
openstoryline assets contact-sheet --registry assets.json --query arrow --output assets.jpg
```

Kinds are `sticker`, `element`, `image`, `video`, `font`, and `music`. Search is deterministic: IDs, tags, styles, and kinds receive different match weights, and every query word must match. No match returns an empty list; the CLI never substitutes random assets.

Contact sheets support visual `sticker`, `element`, and `image` assets. The agent should inspect the sheet with its own visual tools before choosing an asset. Record source URLs and licenses for externally discovered assets.

## Still-image overlays

Add `overlays` to a plan for stickers, callouts, or logos:

```json
{
  "id": "focus_arrow",
  "source": "assets/arrow.png",
  "role": "annotation",
  "start_ms": 1000,
  "end_ms": 3000,
  "position": {"x": 0.75, "y": 0.30},
  "width_ratio": 0.12,
  "opacity": 0.95,
  "rotation": -10,
  "z_index": 2
}
```

PNG, JPEG, WebP, BMP, and animated WebP/GIF are supported. Position coordinates are normalized to the output canvas and identify the overlay's center. Width is relative to canvas width. Overlays must remain within the canvas and video duration. Layers are sorted by `z_index`; subtitles remain above overlays.

Roles are `annotation`, `branding`, and `decoration`. Overlapping decorative overlays fail the audit. Use annotations to direct attention and omit decoration that does not improve comprehension.

## Quality audit

```bash
openstoryline audit demo.json
```

The JSON report contains `status`, individual `checks`, and `visual_review_required`. A failed audit returns exit code 1 and blocks preview/render. Checks cover:

- Subtitle text/stroke contrast against the 4.5:1 W3C normal-text baseline
- Subtitles longer than 80 characters
- Overlapping decorative overlays
- Storyboard scenes missing clip IDs, takeaways, or visual proof
- Use-case/storyboard order mapping
- Missing agent-written clip observations

These are deterministic editorial safeguards, not a claim of aesthetic quality or full accessibility compliance. Real video backgrounds and composition still require visual inspection.

## Rendered visual preview

```bash
openstoryline preview demo.json --output preview.jpg
openstoryline preview demo.json --output preview.jpg --at 0,1500,3000 --force
```

Preview renders a temporary draft at up to 640 pixels on the longest side, without audio, then creates a labeled contact sheet. `--at` accepts comma-separated millisecond timestamps within the video. Without `--at`, it samples the start and quartiles.

The agent must open the preview with its visual tools and check product evidence, UI recognizability, text readability, collisions, consistency, pacing, and unnecessary decoration. A successful preview command only means the images were generated; it does not mean they were reviewed.

## Grilled creative direction

The `grill-user` skill is required by `openstoryline-use-case-demo`. It inspects available context before asking, resolves one decision at a time, challenges vague adjectives and conflicting requirements, and identifies real product proof. It also supports explicit full-auto delegation by recording consequential choices as assumptions instead of presenting them as user preferences.

Get the machine-readable contract:

```bash
openstoryline direction-schema
```

After confirmation or deliberate delegation, save `creative-direction.json`:

```json
{
  "audience": "Operations managers evaluating automation",
  "viewer_context": "Watching a muted product-page video on a laptop",
  "problem": "Weekly reports require repetitive manual setup",
  "message": "Create a reliable report without repeating setup",
  "use_cases": ["Create report", "Share result"],
  "cta": "Open the sample project",
  "platform": "Product landing page",
  "duration_s": 45,
  "aspect_ratio": "16:9",
  "language": "English",
  "tone": "Quietly confident and concrete",
  "references": ["https://example.com/reference"],
  "must_show": ["The saved configuration", "The finished report"],
  "must_avoid": ["Generic office stock footage", "Long logo intro"],
  "brand_constraints": ["Use product UI colors"],
  "proof_available": ["product.mp4 shows the complete workflow"],
  "proof_missing": [],
  "success_criteria": ["A viewer can repeat both demonstrated outcomes"],
  "assumptions": [],
  "open_questions": [],
  "user_confirmed": true
}
```

Initialize directly from the direction instead of repeating brief flags:

```bash
openstoryline demo-init product.mp4 --direction creative-direction.json --output demo.json
```

The direction is embedded in `demo.direction`, and its aspect ratio becomes the plan's initial render aspect ratio. The audit rejects unconfirmed direction, unresolved questions, missing available-proof declarations, and missing success criteria. A timeline that differs from the target duration produces a warning so the agent can adjust pacing without being forced to pad the content.

See [related open-source projects](related-projects.md) for the reviewed GitHub repositories and their influence.
