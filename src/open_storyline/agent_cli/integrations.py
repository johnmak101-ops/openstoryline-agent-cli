from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


_CATALOG = [
    {
        "id": "ffmpeg-skill",
        "source": "https://github.com/kajisho5/ffmpeg-skill",
        "execution": "cli-or-skill",
        "executables": ["ffmpeg-skill"],
        "skills": ["ffmpeg-skill"],
        "capabilities": ["local editing", "verification", "safe-area review", "platform exports"],
        "keyless_route": "local-ffmpeg",
        "fallback": "Built-in MoviePy renderer and FFprobe inspection",
        "install": "npx ffmpeg-skill",
    },
    {
        "id": "motion-graphics",
        "source": "https://github.com/kajisho5/motion-graphics-skill",
        "execution": "cli",
        "executables": ["motion-graphics"],
        "skills": ["motion-graphics"],
        "capabilities": ["typed overlays", "titles", "lower thirds", "stickers", "brand kits", "safe zones"],
        "keyless_route": "local-ffmpeg",
        "fallback": "Built-in still-image overlays and subtitles",
        "install": "Install from the primary repository and configure an ffmpeg-skill checkout",
    },
    {
        "id": "motion-sticker-pack",
        "source": "https://github.com/kobingogo/motion-sticker-pack",
        "execution": "agent-skill",
        "executables": [],
        "skills": ["motion-sticker-pack"],
        "capabilities": ["animated WebP", "GIF", "transparent PNG", "sticker provenance", "static approval"],
        "keyless_route": "light-motion-local",
        "fallback": "Built-in static and animated image overlays; skip sticker generation",
        "install": "Install the motion-sticker-pack skill from its primary repository",
    },
    {
        "id": "motion-pack",
        "source": "https://github.com/ANVEAI/motion-pack",
        "execution": "agent-skill",
        "executables": ["mp"],
        "skills": ["story-script", "frame-design", "motion-pack", "motion-stack"],
        "capabilities": ["story design", "frame design", "storyboards", "motion parts", "visual and audio QC"],
        "keyless_route": "local-parts-and-skills",
        "fallback": "Built-in demo brief, storyboard, audit, and preview",
        "install": "Install selected motion-pack skills from its primary repository",
    },
    {
        "id": "watch",
        "source": "https://github.com/bradautomates/claude-video",
        "execution": "agent-skill",
        "executables": [],
        "skills": ["watch"],
        "capabilities": ["timestamped frames", "reference-video analysis", "optional transcription"],
        "keyless_route": "local",
        "fallback": "Built-in frame extraction and explicit evidence labels",
        "install": "Install the watch skill from bradautomates/claude-video",
    },
    {
        "id": "open-edits",
        "source": "https://github.com/kevinbadi/open-edits",
        "execution": "agent-skill",
        "executables": [],
        "skills": ["split-animated-talking-head", "fireship-style-edit", "reverse-engineer"],
        "capabilities": ["animated captions", "reaction assets", "talking-head layouts", "reference-style analysis"],
        "keyless_route": "local-python",
        "fallback": "Built-in restrained demo workflow; do not imitate high-density styles by default",
        "install": "Install selected open-edits skills from its primary repository",
    },
]


def find_integration_executable(name: str, env: dict[str, str] | None = None) -> str | None:
    explicit_environment = env is not None
    env = dict(os.environ) if env is None else env
    resolved = shutil.which(name, path=env.get("PATH"))
    if resolved:
        return resolved
    if explicit_environment:
        return None
    for suffix in (".exe", ".cmd", ""):
        candidate = Path(sys.executable).parent / f"{name}{suffix}"
        if candidate.is_file():
            return str(candidate)
    return None


def integration_catalog() -> list[dict]:
    return [dict(item) for item in _CATALOG]


def _skill_roots(env: dict[str, str], cwd: Path) -> list[Path]:
    home = Path(env.get("HOME") or env.get("USERPROFILE") or str(Path.home()))
    return [
        cwd / ".claude/skills",
        cwd / ".agents/skills",
        home / ".claude/skills",
        home / ".agents/skills",
        home / ".codex/skills",
        home / ".pi/skills",
    ]


def discover_integrations(env: dict[str, str] | None = None, cwd: Path | None = None) -> list[dict]:
    env = dict(os.environ) if env is None else env
    cwd = (cwd or Path.cwd()).resolve()
    roots = _skill_roots(env, cwd)
    results = []

    for spec in _CATALOG:
        executable = next(
            (resolved for name in spec["executables"] if (resolved := find_integration_executable(name, env))),
            None,
        )
        skill_paths = []
        for name in spec["skills"]:
            for root in roots:
                candidate = root / name
                if candidate.is_dir() and (candidate / "SKILL.md").is_file():
                    skill_paths.append(str(candidate))
        skill_paths = sorted(set(skill_paths))
        results.append({
            **{key: value for key, value in spec.items() if key not in {"executables", "skills"}},
            "available": bool(executable or skill_paths),
            "executable": executable,
            "skill_paths": skill_paths,
        })
    return results
