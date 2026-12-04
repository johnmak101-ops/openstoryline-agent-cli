# Agent-Driven Keyless CLI Design

## Intent

Turn OpenStoryline into a tool an external agent can discover and operate through a command-line interface. The agent, not a hosted LLM configured by this repository, understands media and makes editorial decisions. OpenStoryline remains responsible for deterministic inspection, plan validation, and video rendering.

## Goals

- Provide a non-interactive CLI with useful `--help` output and JSON results.
- Require no LLM, VLM, Pexels, TTS, or AI-transition API keys.
- Let agents inspect media paths and metadata, then use their own video-recognition or MCP tools.
- Represent editorial decisions in a versioned JSON plan that agents can read and edit.
- Support clip selection, ordering, trimming, duration changes, subtitles, source audio, voiceover, background music, canvas settings, and final MP4 rendering.
- Reuse the existing `RenderVideoPipeline` rather than maintain a second renderer.

## Non-goals

- Reimplementing video recognition, script generation, stock-media search, speech synthesis, or AI transition generation.
- Removing the upstream web and MCP applications or their optional hosted-model integrations.
- Building an interactive chat loop.

## CLI contract

The executable is `openstoryline`, with `python cli.py` as an equivalent source-tree entry point.

- `openstoryline inspect MEDIA... [--output inventory.json]`: probe local media with FFprobe and return JSON metadata.
- `openstoryline init MEDIA... --output storyline.json [--image-duration-ms 3000]`: create a sequential plan containing every input.
- `openstoryline schema`: print the JSON Schema for a plan.
- `openstoryline validate PLAN`: validate and print the normalized plan with resolved source paths.
- `openstoryline render PLAN --output video.mp4 [--force]`: validate, render, and return output metadata as JSON.

The plan contains clips, agent-written captions, subtitles, audio tracks, and render settings. Captions are editorial metadata for the agent; the deterministic renderer does not interpret them. Source paths in hand-written plans resolve relative to the plan file.

## Implementation choices

- Use `argparse` for discoverable commands and Pydantic for strict plan parsing and JSON Schema generation.
- Use FFprobe for media metadata so inspection does not import the upstream agent stack.
- Adapt validated plans to the existing render pipeline in one module.
- Add direct output-path, FPS, and font-path inputs to the existing pipeline. Permit Pillow's default font and absent upstream font metadata so CLI rendering does not require downloaded resources.
- Send machine-readable results to stdout and diagnostics to stderr. Return nonzero on invalid input or render failure without a traceback by default.
- Keep all CLI defaults keyless. Do not read `config.toml` in the new CLI.

## Verification

- Check root and subcommand help without installed AI provider credentials.
- Exercise schema generation and strict validation, including bad time ranges and missing files.
- Generate a short local video with FFmpeg, inspect it, initialize a plan, add agent-supplied captions/subtitles, validate it, and render an MP4.
- Probe the rendered output to verify its duration, dimensions, and video stream.
- Confirm no LLM/VLM configuration or network validation is invoked.

## Repository publishing

Create a new private repository preserving upstream history. Requested owner: `johnmak101`. The available GitHub CLI identity is `johnmak101-ops`; the requested owner returned HTTP 404 during initial checks. Publishing must not silently substitute a different owner.
