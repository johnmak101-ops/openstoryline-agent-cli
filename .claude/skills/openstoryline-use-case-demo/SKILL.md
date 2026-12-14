---
name: openstoryline-use-case-demo
description: Create restrained, evidence-led product demos, walkthroughs, property/location tours, and structured showcase videos with the keyless OpenStoryline CLI. Use for SaaS demos, feature launches, product walkthroughs, guided tours, app showcases, and requests to demonstrate use cases. Do not use for unscripted raw footage dumps without a confirmed creative plan.
---

# Use-case demo direction

Use the keyless `openstoryline` CLI directly. Do not start the legacy MCP/Web services and do not ask the CLI for LLM, VLM, Pexels, TTS, or transition API keys. The agent supplies media understanding (via native vision, an authorized VLM bridge, or explicit degraded-mode fallbacks), creative judgment, and visual review.

**REQUIRED SUB-SKILL:** Use `grill-user` before storyboarding or trimming any clip. Reuse existing answers and explicitly delegated/full-auto decisions; do not repeat questions unnecessarily. Produce `creative-direction.json` and run `openstoryline direction-schema` when the contract is needed.

**RELATED SKILL:** Use `openstoryline-ecosystem` for visual capability preflight, VLM inspection bridges (such as Composio OpenRouter `qwen/qwen4-max` / `qwen/qwen4-35b-a3b`), degraded OCR/contact-sheet fallbacks, external renderers, sticker generation, or specialist video skills. Run discovery before routing and retain built-in fallbacks when unavailable.

Research basis: Atlassian recommends audience-specific use cases, simple storytelling, storyboards, and a clear call to action (https://www.atlassian.com/blog/loom/product-demonstration). Use W3C's 4.5:1 normal-text contrast ratio as the default legibility baseline (https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html).

## Required workflow

0. **Visual Capability Preflight:** Verify whether you can natively inspect images/video (if `read` on a PNG returns raw bytes, you are in blind/text-only mode). When native vision is unavailable, immediately load `openstoryline-ecosystem` and select either an authorized VLM bridge (`composio proxy` / `OPENROUTER_CREATE_MESSAGE` with `qwen/qwen4-max`, or OOMOL) OR Degraded Mode (ROI-cropped change-triggered OCR for burned-in labels + Human Contact-Sheet Money-Shot Picker). Never guess visual contents.
1. Read `openstoryline --help` and the relevant subcommand help.
2. Use `grill-user` to establish the target viewer, viewing context, one remembered benefit, at most three use cases (or tour sections), available and missing proof, **editorial sequence (opening title card/hook, shot or room/section order, chapter headers, hero/money-shot priorities, and end CTA)**, success criteria, duration, aspect ratio, brand assets, and reference demos. Planning sequence and structure does not require VLM—never skip it. Record assumptions and unresolved questions explicitly and save the confirmed or deliberately delegated result as `creative-direction.json`.
3. Inspect the actual product or source subject. Capture real screens, actions, and outputs with the agent's available browser/desktop tools when recording software demos. Use clean, realistic, anonymized demo data.
4. Inspect source media with `openstoryline inspect`. For visual understanding, use native video tools, or run `openstoryline frames` and inspect keyframes via native vision or an authorized VLM bridge (`composio proxy` / `OPENROUTER_CREATE_MESSAGE`: `qwen/qwen4-35b-a3b` for bulk scan, `qwen/qwen4-max` for aesthetic/money-shot review; or `oo file upload` + `composio proxy` `video_url` for local `.mp4` clips). In Degraded No-VLM Mode, build a `label -> [start_ms, end_ms]` timeline from burned-in label ROI-OCR (if present) and ask the user to pick hero frames from a contact sheet. Record grounded observations in clip `caption` fields and set `understanding_method`, `understanding_status`, and `evidence`. Use method IDs `native_video`, `extracted_frames`, `audio_transcript`, `user_supplied`, `metadata_only`, or `unknown`. Native video and extracted frames require `observed` evidence paths; user descriptions require `user_supplied` plus actual `user_confirmed` confirmation. Never invent UI, scenes, results, or evidence.
5. Create the plan with `demo-init MEDIA... --direction creative-direction.json --output demo.json`, then complete every storyboard scene before rendering.
6. Find supporting elements through `openstoryline assets`. Use local assets first. When external assets are needed, use the agent's own search/browser tools, record source and license, download them locally, and register them.
7. Run `validate`, `audit`, and a **Narration-to-Visual Sync Verification Gate**: cross-check every narration/subtitle `[start_ms, end_ms]` window against the active clip's observed `caption` (and any burned-in OCR `label -> [start_ms, end_ms]` table). Block rendering on any semantic mismatch (e.g., narration describing a room, screen, or step not shown in that time window) until fixed. Fix every failed check.
8. Run `preview` and inspect the contact sheet (`preview.jpg`) via native vision, an authorized VLM bridge (`qwen/qwen4-max` via `composio proxy` or `OPENROUTER_CREATE_MESSAGE`), or explicit human visual review in Degraded Mode. Check actual composition, not only JSON. Revise once, regenerate the preview, then render.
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
