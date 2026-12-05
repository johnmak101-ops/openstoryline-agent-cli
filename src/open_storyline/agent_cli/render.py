from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

from open_storyline.agent_cli.models import EditPlan


class _Summary:
    def info_for_user(self, *args, **kwargs):
        pass

    def info_for_llm(self, *args, **kwargs):
        pass

    def add_error(self, *args, **kwargs):
        pass

    def add_warning(self, *args, **kwargs):
        pass


class _ProgressContext:
    async def report_progress(self, progress: float, total: float | None, message: str | None):
        if message:
            print(message, file=sys.stderr)


def _tracks(plan: EditPlan) -> dict:
    video = []
    timeline_start = 0
    for clip in plan.clips:
        source_end = clip.source_end_ms if clip.kind == "video" else 0
        source_duration = max(0, (source_end or 0) - clip.source_start_ms)
        playback_rate = source_duration / clip.duration_ms if source_duration and clip.duration_ms else 1.0
        video.append({
            "clip_id": clip.id,
            "kind": clip.kind,
            "fps": clip.fps,
            "size": [clip.width, clip.height],
            "source_path": clip.source,
            "source_window": {
                "start": clip.source_start_ms,
                "end": source_end,
                "duration": source_duration,
            },
            "timeline_window": {
                "start": timeline_start,
                "end": timeline_start + clip.duration_ms,
                "duration": clip.duration_ms,
            },
            "playback_rate": playback_rate,
        })
        timeline_start += clip.duration_ms

    subtitles = [
        {
            "text": subtitle.text,
            "timeline_window": {"start": subtitle.start_ms, "end": subtitle.end_ms},
        }
        for subtitle in plan.subtitles
    ]

    voiceover = []
    bgm = []
    for audio in plan.audio:
        source_duration = audio.source_end_ms - audio.source_start_ms
        item = {
            "source_window": {
                "start": audio.source_start_ms,
                "end": audio.source_end_ms,
                "duration": source_duration,
            },
            "timeline_window": {
                "start": audio.start_ms,
                "end": audio.end_ms,
                "duration": audio.end_ms - audio.start_ms,
            },
            "path": audio.source,
        }
        if audio.kind == "voiceover":
            voiceover.append({
                **item,
                "group_id": audio.id,
                "voiceover_id": audio.id,
            })
        else:
            if audio.start_ms != 0 or audio.end_ms != timeline_start:
                raise ValueError("background music must span the full video; it is looped or trimmed to fit")
            bgm.append({**item, "bgm_id": audio.id})

    return {"video": video, "subtitles": subtitles, "voiceover": voiceover, "bgm": bgm}


async def render_plan(plan: EditPlan, output: Path, force: bool = False, backend: str = "builtin") -> dict:
    output = output.expanduser().resolve()
    if output.suffix.lower() != ".mp4":
        raise ValueError("output must use the .mp4 extension")
    if output.exists() and not force:
        raise FileExistsError(f"Output already exists: {output}. Use --force to replace it.")
    if backend == "motion-graphics":
        from open_storyline.agent_cli.external_backend import render_with_motion_graphics

        return await render_with_motion_graphics(plan, output, force=force)
    if backend != "builtin":
        raise ValueError(f"Unknown render backend: {backend}")

    from open_storyline.nodes.core_nodes.render_video import RenderVideoPipeline

    output = output.expanduser().resolve()

    settings = plan.render
    inputs = {
        "load_media": {"videos": [], "images": []},
        "plan_timeline": {"tracks": _tracks(plan)},
        "overlays": [overlay.model_dump(mode="json") for overlay in plan.overlays],
        "transition_rec": [],
        "text_rec": [],
        "allow_default_font": True,
        "output_path": str(output),
        **settings.model_dump(mode="json"),
    }

    with tempfile.TemporaryDirectory(prefix="openstoryline-render-") as temp_dir:
        state = SimpleNamespace(
            session_id="cli",
            artifact_id="render",
            node_summary=_Summary(),
            mcp_ctx=_ProgressContext(),
        )
        pipeline = RenderVideoPipeline(
            server_cache_dir=Path(temp_dir),
            font_info_path=Path("resource/fonts/font_info.json"),
        )
        return await pipeline.render(node_state=state, inputs=inputs)
