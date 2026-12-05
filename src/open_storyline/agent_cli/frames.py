from __future__ import annotations

import subprocess
from pathlib import Path

from open_storyline.agent_cli.media import probe_media
from open_storyline.agent_cli.preview import parse_timestamps


def extract_frames(source: Path, output: Path, at: str | None = None, fps: float | None = None, max_frames: int = 24, width: int = 640, force: bool = False) -> dict:
    media = probe_media([source])[0]
    if media["kind"] != "video":
        raise ValueError("frame extraction currently requires a video source")
    if max_frames <= 0 or width <= 0:
        raise ValueError("max_frames and width must be positive")

    duration_ms = media["duration_ms"]
    if fps is not None:
        if fps <= 0:
            raise ValueError("fps must be positive")
        interval = max(1, round(1000 / fps))
        timestamps = list(range(0, duration_ms, interval))[:max_frames]
    else:
        timestamps = parse_timestamps(at, duration_ms)[:max_frames]
    if not timestamps:
        raise ValueError("no frames selected")

    output = output.expanduser().resolve()
    if output.exists() and any(output.iterdir()) and not force:
        raise FileExistsError(f"Frame output is not empty: {output}. Use --force to replace generated frames.")
    output.mkdir(parents=True, exist_ok=True)

    frames = []
    for index, timestamp in enumerate(timestamps, start=1):
        path = output / f"frame_{index:04d}_{timestamp:08d}ms.png"
        completed = subprocess.run(
            [
                "ffmpeg", "-v", "error", "-ss", f"{timestamp / 1000:.3f}", "-i", media["path"],
                "-frames:v", "1", "-vf", f"scale={width}:-2", "-y", str(path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if completed.returncode or not path.is_file():
            raise RuntimeError(f"Could not extract frame at {timestamp} ms: {completed.stderr.strip()}")
        frames.append({
            "path": str(path),
            "timestamp_ms": timestamp,
            "source": media["path"],
            "status": "unreviewed",
        })

    return {
        "source": media["path"],
        "output_dir": str(output),
        "frame_count": len(frames),
        "frames": frames,
        "visual_review_required": True,
    }
