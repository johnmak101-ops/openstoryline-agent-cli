---
name: openstoryline-use-case-demo
description: Create restrained, evidence-led product and use-case demo videos with the keyless OpenStoryline CLI. Use for SaaS demos, feature launches, product walkthroughs, app showcases, and requests to demonstrate use cases.
---

# Use-case demo direction

Use the keyless `openstoryline` CLI directly. Do not start the legacy MCP/Web services and do not request LLM, VLM, Pexels, TTS, or transition API keys. The agent supplies product understanding, creative judgment, and visual review.

**REQUIRED SUB-SKILL:** Use `grill-user` before storyboarding. Reuse existing answers and explicitly delegated/full-auto decisions; do not repeat questions unnecessarily. Produce `creative-direction.json` and run `openstoryline direction-schema` when the contract is needed.

**RELATED SKILL:** Use `openstoryline-ecosystem` when external renderers, sticker generation, reference-video analysis, or specialist video skills could improve the task. Run integration discovery before using them and retain the built-in fallbacks when unavailable.

Research basis: Atlassian recommends audience-specific use cases, simple storytelling, storyboards, and a clear call to action (https://www.atlassian.com/blog/loom/product-demonstration). Use W3C's 4.5:1 normal-text contrast ratio as the default legibility baseline (https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html).

## Required workflow

1. Read `openstoryline --help` and the relevant subcommand help.
2. Use `grill-user` to establish the target viewer, viewing context, one remembered benefit, at most three use cases, available and missing product proof, one CTA, success criteria, duration, aspect ratio, brand assets, and reference demos. Record assumptions and unresolved questions explicitly. Save the confirmed or deliberately delegated result as `creative-direction.json`.
3. Inspect the actual product. Capture real screens, actions, and outputs with the agent's available browser/desktop tools. Use clean, realistic, anonymized demo data.
4. Inspect source media with `openstoryline inspect`. Use the agent's own video-recognition/MCP tools for visual understanding. If native video is unavailable, run `openstoryline frames` and inspect the images. Record grounded observations in clip `caption` fields and set `understanding_method`, `understanding_status`, and `evidence`. Use method IDs `native_video`, `extracted_frames`, `audio_transcript`, `user_supplied`, `metadata_only`, or `unknown`. Native video and extracted frames require `observed` evidence paths; user descriptions require `user_supplied` plus actual `user_confirmed` confirmation. Never invent UI, results, or evidence.
5. Create the plan with `demo-init MEDIA... --direction creative-direction.json --output demo.json`, then complete every storyboard scene before rendering.
6. Find supporting elements through `openstoryline assets`. Use local assets first. When external assets are needed, use the agent's own search/browser tools, record source and license, download them locally, and register them.
7. Run `validate` and `audit`. Fix every failed check.
8. Run `preview` and inspect the contact sheet with the agent's visual tools. Check actual composition, not only JSON. Revise once, regenerate the preview, then render.
9. Return the final MP4 path and any remaining visual limitations.

## Editorial rules

- Lead with a viewer problem or concrete outcome, not a slow logo introduction.
- Show the real product and actual result for every claimed use case. Generic stock footage is never product proof.
- Make the viewer the protagonist; features support the viewer's goal.
- Communicate one idea per scene and one benefit per use case.
- Prefer three or fewer use cases. Do not turn the demo into a feature inventory.
- Keep the real UI recognizable. Crop or zoom only to direct attention to the current step.
- Separate narration subtitles at the bottom from short UI callouts.
- Use clean cuts or subtle fades by default. Avoid decorative transitions that interrupt comprehension.
- Use at most two font families and one decorative overlay at a time.
- Add a sticker only to direct attention, communicate state, or support the story. Otherwise omit it.
- Keep important UI, faces, captions, and results unobstructed.
- End with one clear CTA.

## Storyboard contract

Complete each scene's `viewer_takeaway`, `visual_proof`, `clip_ids`, `narration`, and optional `on_screen_text`.

- `hook`: the audience problem or desirable outcome.
- `problem`: the current friction, if it needs separate treatment.
- `use_case`: one real workflow and its visible result. The number and order must match `demo.use_cases`.
- `outcome`: the measurable or visible improvement.
- `cta`: the single next action.

Every scene must map to existing clip IDs. Every use-case scene must identify real product evidence in `visual_proof`. Reject interchangeable scenery, unsupported claims, and text that merely repeats a feature name.

## Visual review

At preview time, reject or repair:

- Missing real-product evidence
- Illegible or low-contrast text
- Caption, sticker, logo, or UI collisions
- Tiny or unrecognizable product screens
- Inconsistent colors, typography, or asset styles
- Generic clips that could be swapped without changing the meaning
- Excessive overlays, motion, or narration density

Do not describe the demo as visually reviewed until the generated preview has actually been inspected.
