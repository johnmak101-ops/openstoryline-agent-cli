from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from open_storyline.agent_cli.models import EditPlan
from open_storyline.agent_cli.render import render_plan
from open_storyline.agent_cli.visuals import save_contact_sheet


def parse_timestamps(value: str | None, duration_ms: int) -> list[int]:
    if value:
        try:
            timestamps = sorted({int(part.strip()) for part in value.split(",") if part.strip()})
        except ValueError as exc:
            raise ValueError("--at must be comma-separated integer millisecond timestamps") from exc
    else:
        timestamps = sorted({0, duration_ms // 4, duration_ms // 2, duration_ms * 3 // 4})
    if not timestamps or any(timestamp < 0 or timestamp >= duration_ms for timestamp in timestamps):
        raise ValueError(f"preview timestamps must be between 0 and {duration_ms - 1} ms")
    return timestamps


async def preview_plan(plan: EditPlan, output: Path, timestamps: list[int], force: bool = False) -> dict:
    output = output.expanduser().resolve()
    if output.exists() and not force:
        raise FileExistsError(f"Preview already exists: {output}. Use --force to replace it.")

    preview_settings = plan.model_copy(deep=True)
    preview_settings.render.output_max_dimension_px = min(preview_settings.render.output_max_dimension_px, 640)
    preview_settings.render.include_video_audio = False
    preview_settings.audio = []

    with tempfile.TemporaryDirectory(prefix="openstoryline-preview-") as temp_dir:
        draft = Path(temp_dir) / "draft.mp4"
        rendered = await render_plan(preview_settings, draft, force=True)
        frames = []
        for timestamp in timestamps:
            frame_path = Path(temp_dir) / f"frame_{timestamp}.png"
            completed = subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-ss", f"{timestamp / 1000:.3f}",
                    "-i", str(draft), "-frames:v", "1", "-y", str(frame_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if completed.returncode or not frame_path.is_file():
                raise RuntimeError(f"Could not extract preview frame at {timestamp} ms: {completed.stderr.strip()}")
            frames.append((frame_path, f"{timestamp} ms"))

        save_contact_sheet(frames, output, columns=2)

    return {
        "output_path": str(output),
        "timestamps_ms": timestamps,
        "frame_count": len(frames),
        "rendered_size": rendered["output_size"],
        "visual_review_required": True,
    }
