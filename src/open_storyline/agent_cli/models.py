from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CliModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ClipPlan(CliModel):
    id: str = Field(min_length=1)
    source: str = Field(min_length=1)
    kind: Literal["video", "image"]
    source_start_ms: int = Field(default=0, ge=0)
    source_end_ms: int | None = Field(default=None, ge=0)
    duration_ms: int = Field(gt=0)
    caption: str = ""
    width: int = Field(default=576, gt=0)
    height: int = Field(default=1024, gt=0)
    fps: float | None = Field(default=None, ge=0)
    source_duration_ms: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_source_window(self):
        if self.kind == "video":
            if self.source_end_ms is None:
                raise ValueError("video clips require source_end_ms")
            if self.source_end_ms <= self.source_start_ms:
                raise ValueError("source_end_ms must be greater than source_start_ms")
            if self.source_duration_ms and self.source_end_ms > self.source_duration_ms:
                raise ValueError("source_end_ms exceeds source_duration_ms")
        return self


class SubtitlePlan(CliModel):
    text: str = Field(min_length=1)
    start_ms: int = Field(ge=0)
    end_ms: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_timeline_window(self):
        if self.end_ms <= self.start_ms:
            raise ValueError("end_ms must be greater than start_ms")
        return self


class AudioPlan(CliModel):
    id: str = Field(min_length=1)
    kind: Literal["bgm", "voiceover"]
    source: str = Field(min_length=1)
    source_start_ms: int = Field(default=0, ge=0)
    source_end_ms: int = Field(gt=0)
    start_ms: int = Field(default=0, ge=0)
    end_ms: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_windows(self):
        if self.source_end_ms <= self.source_start_ms:
            raise ValueError("source_end_ms must be greater than source_start_ms")
        if self.end_ms <= self.start_ms:
            raise ValueError("end_ms must be greater than start_ms")
        return self


class RenderSettings(CliModel):
    aspect_ratio: str | None = None
    output_max_dimension_px: int = Field(default=1080, ge=2, le=4096)
    clip_compose_mode: Literal["padding", "crop"] = "padding"
    bg_color: tuple[int, int, int] = (0, 0, 0)
    crf: int = Field(default=23, ge=10, le=30)
    fps: int | None = Field(default=None, gt=0)
    font_path: str | None = None
    font_color: tuple[int, int, int, int] = (255, 255, 255, 255)
    font_size: int = Field(default=40, ge=1)
    margin_bottom: int = Field(default=270, ge=0)
    stroke_width: int = Field(default=2, ge=0)
    stroke_color: tuple[int, int, int, int] = (0, 0, 0, 255)
    bgm_volume_scale: float = Field(default=0.25, ge=0, le=3)
    tts_volume_scale: float = Field(default=2.0, ge=0, le=3)
    include_video_audio: bool = False
    video_volume_scale: float = Field(default=1.0, ge=0, le=3)


class EditPlan(CliModel):
    version: Literal[1] = 1
    title: str = "Untitled storyline"
    clips: list[ClipPlan] = Field(min_length=1)
    subtitles: list[SubtitlePlan] = Field(default_factory=list)
    audio: list[AudioPlan] = Field(default_factory=list)
    render: RenderSettings = Field(default_factory=RenderSettings)

    @model_validator(mode="after")
    def validate_unique_ids(self):
        clip_ids = [clip.id for clip in self.clips]
        if len(clip_ids) != len(set(clip_ids)):
            raise ValueError("clip IDs must be unique")
        audio_ids = [audio.id for audio in self.audio]
        if len(audio_ids) != len(set(audio_ids)):
            raise ValueError("audio IDs must be unique")

        total_duration = sum(clip.duration_ms for clip in self.clips)
        for subtitle in self.subtitles:
            if subtitle.end_ms > total_duration:
                raise ValueError("subtitle end_ms exceeds the video duration")
        for audio in self.audio:
            if audio.end_ms > total_duration:
                raise ValueError("audio end_ms exceeds the video duration")
            if audio.kind == "bgm" and (audio.start_ms != 0 or audio.end_ms != total_duration):
                raise ValueError("background music must span the full video")
        return self


def _resolve_source(value: str, base_dir: Path) -> str:
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = base_dir / path
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Media file not found: {path}")
    return str(path)


def load_plan(path: Path) -> EditPlan:
    path = path.expanduser().resolve()
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc.msg}") from exc

    plan = EditPlan.model_validate(payload)
    base_dir = path.parent
    for clip in plan.clips:
        clip.source = _resolve_source(clip.source, base_dir)
    for audio in plan.audio:
        audio.source = _resolve_source(audio.source, base_dir)
    if plan.render.font_path:
        plan.render.font_path = _resolve_source(plan.render.font_path, base_dir)
    return plan
