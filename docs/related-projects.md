# Related Open-Source Video Projects

Reviewed as design research for the keyless agent CLI. These projects are not bundled or executed by OpenStoryline. No new runtime dependency was added from this research. Review each project's current license before copying code or assets.

## Primary repositories reviewed

| Project | Relevant pattern | How this repository uses the idea |
|---|---|---|
| [mattpocock/skills](https://github.com/mattpocock/skills) — `grill-me` | Resolve a design as a dependency-ordered decision tree; inspect available context instead of asking answerable questions | `grill-user` adapts the interview pattern for creative direction, evidence, brand constraints, and full-auto assumptions |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Agent-native HTML-to-video, deterministic seeking, reusable catalog blocks, design contracts, preview/lint/render loop | Future optional high-motion backend and design-system inspiration; current MoviePy CLI remains unchanged |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion) | Video as React components, reusable animated assets, programmatic rendering, agent skills | Possible future backend for advanced motion; not integrated. Remotion has a special license and company-license conditions |
| [joeseesun/qiaomu-cut-skill](https://github.com/joeseesun/qiaomu-cut-skill) | Intermediate representation, visual bible, source/license provenance, preview-before-final, deterministic checks | Creative-direction JSON, evidence gates, asset provenance, audit, and preview workflow |
| [op7418/guizang-product-video-skill](https://github.com/op7418/guizang-product-video-skill) | Product-derived visual direction, real components/UI, distinct style choices, key-frame review before completion | `grill-user` asks for product traits and references; demo skill prioritizes real UI and explicit direction. Repository uses AGPL plus separately licensed material; no code was copied |
| [eternityspring/reelbench-skills](https://github.com/eternityspring/reelbench-skills) | FFmpeg-measured shot breakdown, keyframes, quality gates, and machine/model responsibility boundaries | Preview and audit keep deterministic checks separate from agent visual judgment |

## Ecosystem index

[tentenco/awesome-video-agent-skills](https://github.com/tentenco/awesome-video-agent-skills) provided a broad map of agent studios, rendering engines, timeline editors, director skills, storyboards, and QC tools. Its claims and rankings were used only as discovery leads; the table above links primary repositories inspected directly.

## Research-phase non-changes

- Did not replace MoviePy with a browser/React renderer.
- Did not install external skills or execute their setup scripts.
- Did not add hosted model, stock-media, or TTS credentials.
- Did not copy third-party components, visual assets, prompts, or tests.
- Did not claim compatibility with another project's project format.

## Future evaluation candidates

1. **HyperFrames** for pixel-precise branded motion and editable HTML scenes.
2. **Remotion** when React component reuse justifies its build and licensing requirements.
3. **Shot-level QC** inspired by reelbench for cut detection, per-shot frames, and richer machine evidence.
4. **Real product component mounting** for teams whose repositories can support isolated rendering without inventing UI.

## Adoption update

The project now includes read-only integration discovery, an optional typed `motion-graphics` backend, animated WebP/GIF overlays, frame extraction, and explicit evidence provenance. External projects remain optional and are not bundled. The `openstoryline-ecosystem` skill routes between them and built-in fallbacks.

The real `motion-graphics` backend has been verified locally on Windows using its primary repository and a local `ffmpeg-skill` checkout. No hosted provider or API key was used.
