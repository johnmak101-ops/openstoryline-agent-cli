---
name: openstoryline-ecosystem
description: Use when a video task needs optional sticker generation, advanced overlays, reference-video analysis, specialist editing styles, or external render and quality-check capabilities.
---

# OpenStoryline Ecosystem

Choose the lightest capability that satisfies the current task. OpenStoryline owns the edit plan and built-in workflow; external projects are optional capabilities, never assumed dependencies.

## Discover before routing

Run:

```bash
openstoryline integrations list
openstoryline integrations doctor
```

An installed skill and an executable CLI are different capabilities. Read the reported paths and use only what is actually available. Never install, update, authenticate, or invoke a paid provider silently.

## Routing

| Need | Preferred route | Built-in fallback |
|---|---|---|
| Native video understanding | Agent's own video tools | None unless observed evidence exists |
| Image-only understanding | `watch` in `local` mode | `openstoryline frames` plus agent image inspection |
| Existing static sticker | Built-in overlays | Same |
| Animated sticker generation | `motion-sticker-pack` with `light-motion-local` | Use an existing Animated WebP/GIF or omit the sticker |
| Typed titles, lower thirds, logos, safe zones | `motion-graphics` with its local `ffmpeg-skill` checkout | Built-in overlays and subtitles |
| Story, art direction, motion parts, richer QC | `motion-pack` skills | Built-in demo brief, storyboard, audit, and preview |
| Specialist social/talking-head treatment | `open-edits` only when the user wants that style | Restrained built-in demo workflow |
| Specialist local media processing | `ffmpeg-skill` | Built-in FFmpeg/MoviePy commands |

For the external render backend, use `openstoryline render PLAN --backend motion-graphics`. Configure `MOTION_GRAPHICS_FFMPEG_SKILL_DIR` when the checkout is not discoverable. Unsupported rotation, animated overlays, or explicit z-order must use the built-in backend; never drop those features silently.

## Evidence boundaries

- Do not claim visual understanding without native video or inspected frames.
- For `native_video` or `extracted_frames`, set `understanding_status: observed` and include evidence paths.
- For user descriptions, use `user_supplied` with `user_confirmed` only after actual user confirmation.
- Use `metadata_only` or `unknown` when evidence is insufficient; the demo audit rejects it as visual proof.
- A transcript does not prove visual claims.
- A generated preview is not visually reviewed until the agent actually inspects it.

## Safety and quality

- Prefer local and keyless routes. Hosted generation, uploads, transcription, and paid attempts require explicit user authorization.
- Preserve source URLs, licences, asset hashes, and provenance where available.
- Review third-party licences before copying code or assets. Code licences do not automatically cover media.
- Do not execute external setup scripts merely because a skill suggests them.
- Use the fewest tools and visual elements that satisfy the evidence and creative direction.
