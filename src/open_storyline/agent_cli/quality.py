from __future__ import annotations

from open_storyline.agent_cli.models import EditPlan


def _luminance(color: tuple[int, int, int]) -> float:
    channels = []
    for value in color:
        normalized = value / 255.0
        channels.append(normalized / 12.92 if normalized <= 0.04045 else ((normalized + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(first: tuple[int, int, int], second: tuple[int, int, int]) -> float:
    lighter, darker = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def _check(checks: list[dict], check_id: str, status: str, message: str) -> None:
    checks.append({"id": check_id, "status": status, "message": message})


def audit_plan(plan: EditPlan) -> dict:
    checks = []

    if plan.subtitles:
        ratio = contrast_ratio(plan.render.font_color[:3], plan.render.stroke_color[:3])
        _check(
            checks,
            "subtitle_contrast",
            "pass" if ratio >= 4.5 else "fail",
            f"Subtitle text/stroke contrast is {ratio:.2f}:1; target at least 4.5:1 (W3C baseline).",
        )
        long_subtitles = [subtitle.text for subtitle in plan.subtitles if len(subtitle.text) > 80]
        _check(
            checks,
            "subtitle_density",
            "warn" if long_subtitles else "pass",
            f"{len(long_subtitles)} subtitle(s) exceed 80 characters; shorten them for phone viewing.",
        )
    else:
        _check(checks, "subtitle_contrast", "not_applicable", "No subtitles are configured.")

    decorations = [overlay for overlay in plan.overlays if overlay.role == "decoration"]
    crowded = any(
        first.start_ms < second.end_ms and second.start_ms < first.end_ms
        for index, first in enumerate(decorations)
        for second in decorations[index + 1:]
    )
    _check(
        checks,
        "decorative_overlay_density",
        "fail" if crowded else "pass",
        "Decorative overlays must not overlap in time; use at most one at once.",
    )

    if plan.demo:
        direction = plan.demo.direction
        if direction:
            _check(
                checks,
                "direction_not_confirmed",
                "pass" if direction.user_confirmed else "fail",
                "Creative direction must be explicitly confirmed or deliberately delegated by the user.",
            )
            _check(
                checks,
                "direction_open_questions",
                "fail" if direction.open_questions else "pass",
                f"Unresolved creative-direction questions: {', '.join(direction.open_questions) or 'none'}.",
            )
            _check(
                checks,
                "direction_product_proof",
                "pass" if direction.proof_available else "fail",
                "Creative direction must identify available real product evidence.",
            )
            _check(
                checks,
                "direction_success_criteria",
                "pass" if direction.success_criteria else "fail",
                "Creative direction must define observable success criteria.",
            )
            actual_duration_s = sum(clip.duration_ms for clip in plan.clips) / 1000
            duration_delta = abs(actual_duration_s - direction.duration_s)
            _check(
                checks,
                "direction_target_duration",
                "pass" if duration_delta <= 1 else "warn",
                f"Current timeline is {actual_duration_s:.1f}s; target is {direction.duration_s}s.",
            )

        scenes = plan.storyboard
        incomplete = [
            scene.scene_id
            for scene in scenes
            if not scene.clip_ids or not scene.viewer_takeaway.strip() or not scene.visual_proof.strip()
        ]
        _check(
            checks,
            "storyboard_incomplete",
            "fail" if incomplete else "pass",
            f"Scenes need clip IDs, viewer takeaway, and visual proof: {', '.join(incomplete) or 'complete'}.",
        )

        use_case_scenes = [scene for scene in scenes if scene.purpose == "use_case"]
        actual_use_cases = [scene.viewer_takeaway for scene in use_case_scenes]
        _check(
            checks,
            "demo_use_case_mapping",
            "pass" if actual_use_cases == plan.demo.use_cases else "fail",
            "Use-case scene order and viewer takeaways must exactly match demo.use_cases.",
        )

        uncaptioned = [clip.id for clip in plan.clips if not clip.caption.strip()]
        _check(
            checks,
            "demo_clip_understanding",
            "fail" if uncaptioned else "pass",
            f"Clips need agent-written visual observations: {', '.join(uncaptioned) or 'complete'}.",
        )

        evidence_problems = []
        for clip in plan.clips:
            if clip.understanding_method == "unknown" or clip.understanding_status == "unknown":
                evidence_problems.append(f"{clip.id}(missing method/status)")
            elif clip.understanding_method in {"metadata_only", "audio_transcript"}:
                evidence_problems.append(f"{clip.id}({clip.understanding_method} cannot prove visual claims)")
            elif clip.understanding_status == "inferred":
                evidence_problems.append(f"{clip.id}(inferred rather than observed or user-confirmed)")
            elif clip.understanding_method in {"native_video", "extracted_frames"} and not clip.evidence:
                evidence_problems.append(f"{clip.id}(missing evidence paths)")
            elif clip.understanding_method == "user_supplied" and clip.understanding_status != "user_confirmed":
                evidence_problems.append(f"{clip.id}(user-supplied evidence is not user-confirmed)")
        _check(
            checks,
            "demo_evidence_provenance",
            "fail" if evidence_problems else "pass",
            f"Clip evidence validation: {', '.join(evidence_problems) or 'all clips have explicit evidence provenance'}.",
        )
        _check(
            checks,
            "real_product_evidence",
            "pass" if all(scene.visual_proof.strip() for scene in use_case_scenes) else "fail",
            "Use-case scenes must name real product evidence; semantic accuracy still requires agent visual review.",
        )

    return {
        "status": "fail" if any(check["status"] == "fail" for check in checks) else "pass",
        "checks": checks,
        "visual_review_required": True,
        "note": "Automated checks do not prove aesthetic quality; inspect the rendered preview with agent vision.",
    }
