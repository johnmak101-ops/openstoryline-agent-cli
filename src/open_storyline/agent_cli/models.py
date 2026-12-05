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
    understanding_method: Literal[
        "native_video", "extracted_frames", "audio_transcript", "user_supplied", "metadata_only", "unknown"
    ] = "unknown"
    understanding_status: Literal["observed", "user_confirmed", "inferred", "unknown"] = "unknown"
    evidence: list[str] = Field(default_factory=list)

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


class OverlayPosition(CliModel):
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)


class OverlayPlan(CliModel):
    id: str = Field(min_length=1)
    source: str = Field(min_length=1)
    role: Literal["annotation", "branding", "decoration"] = "annotation"
    start_ms: int = Field(ge=0)
    end_ms: int = Field(gt=0)
    position: OverlayPosition = Field(default_factory=lambda: OverlayPosition(x=0.5, y=0.5))
    width_ratio: float = Field(default=0.15, gt=0, le=1)
    opacity: float = Field(default=1.0, gt=0, le=1)
    rotation: float = Field(default=0, ge=-360, le=360)
    z_index: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_overlay(self):
        if self.end_ms <= self.start_ms:
            raise ValueError("end_ms must be greater than start_ms")
        if Path(self.source).suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}:
            raise ValueError("overlays support still PNG, JPEG, WebP, BMP and animated WebP/GIF images")
        return self


class CreativeDirection(CliModel):
    audience: str = Field(min_length=1)
    viewer_context: str = Field(min_length=1)
    problem: str = Field(min_length=1)
    message: str = Field(min_length=1)
    use_cases: list[str] = Field(min_length=1, max_length=3)
    cta: str = Field(min_length=1)
    platform: str = Field(min_length=1)
    duration_s: int = Field(gt=0, le=600)
    aspect_ratio: str = Field(min_length=1)
    language: str = Field(min_length=1)
    tone: str = Field(min_length=1)
    references: list[str] = Field(default_factory=list)
    must_show: list[str] = Field(default_factory=list)
    must_avoid: list[str] = Field(default_factory=list)
    brand_constraints: list[str] = Field(default_factory=list)
    proof_available: list[str] = Field(default_factory=list)
    proof_missing: list[str] = Field(default_factory=list)
    success_criteria: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    user_confirmed: bool = False


class DemoBrief(CliModel):
    audience: str = Field(min_length=1)
    message: str = Field(min_length=1)
    cta: str = Field(min_length=1)
    use_cases: list[str] = Field(min_length=1, max_length=3)
    tone: str = "Clear, restrained, and benefit-led"
    references: list[str] = Field(default_factory=list)
    require_real_product: bool = True
    direction: CreativeDirection | None = None


class StoryboardScene(CliModel):
    scene_id: str = Field(min_length=1)
    purpose: Literal["hook", "problem", "use_case", "outcome", "cta"]
    clip_ids: list[str] = Field(default_factory=list)
    viewer_takeaway: str = ""
    visual_proof: str = ""
    narration: str = ""
    on_screen_text: str = ""


class EditPlan(CliModel):
    version: Literal[1] = 1
    title: str = "Untitled storyline"
    clips: list[ClipPlan] = Field(min_length=1)
    demo: DemoBrief | None = None
    storyboard: list[StoryboardScene] = Field(default_factory=list)
    overlays: list[OverlayPlan] = Field(default_factory=list)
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

        overlay_ids = [overlay.id for overlay in self.overlays]
        if len(overlay_ids) != len(set(overlay_ids)):
            raise ValueError("overlay IDs must be unique")

        scene_ids = [scene.scene_id for scene in self.storyboard]
        if len(scene_ids) != len(set(scene_ids)):
            raise ValueError("storyboard scene IDs must be unique")
        known_clip_ids = set(clip_ids)
        for scene in self.storyboard:
            for clip_id in scene.clip_ids:
                if clip_id not in known_clip_ids:
                    raise ValueError(f"storyboard scene {scene.scene_id} references unknown clip {clip_id}")

        total_duration = sum(clip.duration_ms for clip in self.clips)
        for overlay in self.overlays:
            if overlay.end_ms > total_duration:
                raise ValueError("overlay end_ms exceeds the video duration")
        for subtitle in self.subtitles:
            if subtitle.end_ms > total_duration:
                raise ValueError("subtitle end_ms exceeds the video duration")
        for audio in self.audio:
            if audio.end_ms > total_duration:
                raise ValueError("audio end_ms exceeds the video duration")
            if audio.kind == "bgm" and (audio.start_ms != 0 or audio.end_ms != total_duration):
                raise ValueError("background music must span the full video")
        return self


def load_direction(path: Path) -> CreativeDirection:
    path = path.expanduser().resolve()
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc.msg}") from exc
    return CreativeDirection.model_validate(payload)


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
    for overlay in plan.overlays:
        overlay.source = _resolve_source(overlay.source, base_dir)
    for clip in plan.clips:
        clip.evidence = [_resolve_source(evidence, base_dir) for evidence in clip.evidence]
    if plan.render.font_path:
        plan.render.font_path = _resolve_source(plan.render.font_path, base_dir)
    return plan
