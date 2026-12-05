from __future__ import annotations

import asyncio
import json
import os
import subprocess
import tempfile
from pathlib import Path

from open_storyline.agent_cli.integrations import find_integration_executable
from open_storyline.agent_cli.models import EditPlan


def _color(value: tuple[int, ...] | list[int]) -> str:
    color = "".join(f"{int(channel):02X}" for channel in value[:3]).upper()
    if len(value) > 3 and value[3] < 255:
        color += f"@{value[3] / 255:.3f}".rstrip("0").rstrip(".")
    return color


def _position(x: float, y: float, warnings: list[str], overlay_id: str) -> str:
    names = (
        ("top-left", "top", "top-right"),
        ("left", "center", "right"),
        ("bottom-left", "bottom", "bottom-right"),
    )
    grid_x, grid_y = round(x * 2), round(y * 2)
    if x * 2 != grid_x or y * 2 != grid_y:
        warnings.append(f"overlay {overlay_id} position approximated to {names[grid_y][grid_x]}")
    return names[grid_y][grid_x]


def _ffmpeg_skill_directory() -> Path:
    configured = os.environ.get("MOTION_GRAPHICS_FFMPEG_SKILL_DIR")
    candidates = [
        Path(configured) if configured else None,
        Path.cwd() / "ffmpeg-skill",
        Path.cwd().parent / "ffmpeg-skill",
    ]
    for candidate in candidates:
        if candidate and (candidate / "SKILL.md").is_file():
            return candidate.resolve()
    raise RuntimeError(
        "motion-graphics requires an ffmpeg-skill checkout. Set MOTION_GRAPHICS_FFMPEG_SKILL_DIR to its directory."
    )


def _elements(plan: EditPlan, canvas_width: int) -> tuple[list[dict], list[str]]:
    elements = []
    warnings = []
    for overlay in plan.overlays:
        if Path(overlay.source).suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            raise ValueError("motion-graphics backend supports only still PNG/JPEG overlays; use the built-in backend")
        if overlay.rotation:
            raise ValueError("motion-graphics backend does not support overlay rotation; use the built-in backend")
        if overlay.z_index:
            raise ValueError("motion-graphics backend does not support explicit z_index; use the built-in backend")
        elements.append({
            "id": overlay.id,
            "type": "image_overlay",
            "start": overlay.start_ms / 1000,
            "end": overlay.end_ms / 1000,
            "parameters": {
                "image_path": overlay.source,
                "position": _position(overlay.position.x, overlay.position.y, warnings, overlay.id),
                "scale_width": max(1, round(canvas_width * overlay.width_ratio)),
                "opacity": overlay.opacity,
            },
        })

    for index, subtitle in enumerate(plan.subtitles, start=1):
        parameters = {
            "text": subtitle.text,
            "position": "bottom",
            "margin": min(plan.render.margin_bottom, 2000),
            "font_size": plan.render.font_size,
            "font_color": _color(plan.render.font_color),
            "border_width": plan.render.stroke_width,
            "border_color": _color(plan.render.stroke_color),
        }
        if plan.render.font_path:
            parameters["font"] = {"font_file": plan.render.font_path}
        elements.append({
            "id": f"subtitle_{index:04d}",
            "type": "text_overlay",
            "start": subtitle.start_ms / 1000,
            "end": subtitle.end_ms / 1000,
            "parameters": parameters,
        })
    return elements, warnings


async def render_with_motion_graphics(plan: EditPlan, output: Path, force: bool = False) -> dict:
    from open_storyline.agent_cli.render import render_plan

    executable = find_integration_executable("motion-graphics")
    if not executable:
        raise RuntimeError("motion-graphics is not installed. Use --backend builtin or install motion-graphics-skill.")

    output = output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    base_plan = plan.model_copy(deep=True)
    base_plan.overlays = []
    base_plan.subtitles = []

    with tempfile.TemporaryDirectory(prefix=".openstoryline-motion-", dir=output.parent) as temp_dir:
        workspace = Path(temp_dir)
        base_path = workspace / "base.mp4"
        base_result = await render_plan(base_plan, base_path, force=True, backend="builtin")
        elements, warnings = _elements(plan, base_result["output_size"]["width"])
        request = {
            "schema": "motion-graphics/request@1",
            "video": {"path": str(base_path)},
            "output": {"path": str(output), "overwrite": force},
            "elements": elements,
        }
        request_path = workspace / "graphics.json"
        request_path.write_text(json.dumps(request, ensure_ascii=False), encoding="utf-8")
        env = dict(os.environ)
        env["MOTION_GRAPHICS_FFMPEG_SKILL_DIR"] = str(_ffmpeg_skill_directory())
        completed = await asyncio.to_thread(
            subprocess.run,
            [
                executable, "run", str(request_path), "--json",
                "--workspace", str(output.parent),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            check=False,
        )
        if completed.returncode:
            raise RuntimeError(f"motion-graphics failed: {(completed.stderr or completed.stdout).strip()[-2000:]}")
        external = json.loads(completed.stdout)

    return {
        **base_result,
        "output_path": str(output),
        "output_basename": output.name,
        "backend": "motion-graphics",
        "warnings": warnings,
        "external": external,
    }
