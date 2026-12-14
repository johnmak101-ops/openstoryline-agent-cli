---
name: grill-user
description: Use when a video, product demo, campaign, or creative brief is vague, contradictory, missing evidence, or needs explicit user direction before storyboarding and production.
---

# Grill User

Turn a vague creative request into confirmed direction. Challenge assumptions without being hostile; the goal is alignment, not an interrogation performance. Inspired by [mattpocock/skills `grill-me`](https://github.com/mattpocock/skills) (MIT).

## Explore before asking

Read the product codebase and repository, existing brand files, available media, prior conversation, and referenced demos. If a question is answerable from those sources, record the answer instead of asking it. Never ask for information already supplied.

## Interview the decision tree

Ask **one question at a time**. Resolve each parent decision before dependent details:

1. Audience and viewing context: who watches, where, with sound or muted?
2. Outcome: what should viewers understand, believe, or do?
3. Scope: which one to three use cases matter, and what is explicitly excluded?
4. Evidence: what real product action and visible result proves each claim? What proof is missing?
5. Direction & editorial structure: what should the video feel like, which reference scenes demonstrate that, and what is the **opening title card/hook, shot or room/section order, section headers, and hero/money-shot priority**?
6. Constraints: brand tokens, fonts, logo, language, duration, aspect ratio, platform, must-show and must-avoid items.
7. Success and CTA: what observable result makes the demo successful, and what is the single next action?

Press vague adjectives for evidence. “Modern,” “premium,” “minimal,” and “feature-rich” are not direction until tied to a reference, product trait, or concrete choice. When requirements conflict, ask which priority wins. Prefer concrete scenes over adjective lists.

Do not invent product capabilities or proof. If real evidence is missing, record it in `proof_missing` and plan a capture or remove the claim.

## Delegated and full-auto requests

If the user explicitly says “you decide,” “full auto,” or equivalent, make restrained choices and list every consequential choice in `assumptions`. Record that delegation in the direction. Do not silently convert guesses into user preferences.

## Finish with a durable contract

Run `openstoryline direction-schema` for the exact schema. Write `creative-direction.json` with:

- Audience, context, problem, message, use cases, CTA, platform, duration, aspect ratio, language, and tone
- References, must-show, must-avoid, and brand constraints
- Available and missing proof
- Observable success criteria
- Assumptions and open questions
- `user_confirmed`

If the agent lacks native vision and no VLM bridge is authorized, record that upfront in `assumptions` / `open_questions` and plan one human contact-sheet review checkpoint for hero/money-shot selection and final composition sign-off.

Before writing, present a concise direction summary and obtain confirmation. Set `user_confirmed: true` only after explicit confirmation or explicit delegation of the decisions. Otherwise leave it false; the demo audit will block production.

Pass the result directly into `openstoryline demo-init MEDIA... --direction creative-direction.json --output demo.json`.

## Common mistakes

| Failure | Correction |
|---|---|
| Asking a questionnaire all at once | Resolve one dependency at a time |
| Accepting “make it good” | Ask for a reference, tradeoff, or observable outcome |
| Choosing a template before inspecting the product | Derive direction from product traits and evidence |
| Hiding uncertainty | Put it in `assumptions`, `open_questions`, or `proof_missing` |
| Treating delegated choices as user tastes | Record them explicitly as assumptions |
