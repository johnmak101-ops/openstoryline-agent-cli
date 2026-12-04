from __future__ import annotations

import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

from open_storyline.agent_cli.models import ClipPlan, EditPlan

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def _ffprobe() -> str:
    executable = shutil.which("ffprobe")
    if not executable:
        raise RuntimeError("ffprobe was not found on PATH. Install FFmpeg before inspecting media.")
    return executable


def _frame_rate(value: str | None) -> float:
    if not value or value == "0/0":
        return 0.0
    try:
        return float(Fraction(value))
    except (ValueError, ZeroDivisionError):
        return 0.0


def _probe(path: Path, media_id: str) -> dict:
    path = path.expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Media file not found: {path}")

    suffix = path.suffix.lower()
    if suffix in VIDEO_EXTENSIONS:
        kind = "video"
    elif suffix in IMAGE_EXTENSIONS:
        kind = "image"
    else:
        raise ValueError(f"Unsupported media type: {path.suffix} ({path})")

    completed = subprocess.run(
        [
            _ffprobe(),
            "-v", "error",
            "-show_entries", "format=duration:stream=codec_type,width,height,avg_frame_rate,sample_rate",
            "-of", "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if completed.returncode:
        raise RuntimeError(f"ffprobe failed for {path}: {completed.stderr.strip()}")

    data = json.loads(completed.stdout)
    streams = data.get("streams", [])
    video_stream = next((stream for stream in streams if stream.get("codec_type") == "video"), None)
    audio_stream = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
    if video_stream is None:
        raise ValueError(f"No video or image stream found: {path}")

    try:
        duration_ms = round(float(data.get("format", {}).get("duration", 0)) * 1000)
    except (TypeError, ValueError):
        duration_ms = 0
    if kind == "video" and duration_ms <= 0:
        raise ValueError(f"Could not determine video duration: {path}")

    return {
        "media_id": media_id,
        "path": str(path),
        "kind": kind,
        "duration_ms": duration_ms,
        "width": int(video_stream.get("width") or 0),
        "height": int(video_stream.get("height") or 0),
        "fps": _frame_rate(video_stream.get("avg_frame_rate")),
        "has_audio": audio_stream is not None,
        "audio_sample_rate_hz": int(audio_stream.get("sample_rate") or 0) if audio_stream else 0,
    }


def probe_media(paths: list[Path]) -> list[dict]:
    return [_probe(path, f"media_{index:04d}") for index, path in enumerate(paths, start=1)]


def make_plan(paths: list[Path], image_duration_ms: int = 3000) -> EditPlan:
    if image_duration_ms <= 0:
        raise ValueError("image_duration_ms must be greater than zero")

    clips = []
    for index, media in enumerate(probe_media(paths), start=1):
        is_video = media["kind"] == "video"
        clips.append(
            ClipPlan(
                id=f"clip_{index:04d}",
                source=media["path"],
                kind=media["kind"],
                source_start_ms=0,
                source_end_ms=media["duration_ms"] if is_video else None,
                duration_ms=media["duration_ms"] if is_video else image_duration_ms,
                width=media["width"],
                height=media["height"],
                fps=media["fps"] or None,
                source_duration_ms=media["duration_ms"],
            )
        )
    return EditPlan(clips=clips)
