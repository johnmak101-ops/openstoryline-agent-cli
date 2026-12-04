from __future__ import annotations

import argparse
import asyncio
from contextlib import redirect_stdout
import io
import json
import sys
from pathlib import Path

from open_storyline.agent_cli.media import make_plan, probe_media
from open_storyline.agent_cli.models import DemoBrief, EditPlan, StoryboardScene, load_plan


def _write_json(payload: dict, output: Path | None = None) -> None:
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if output:
        output = output.expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + "\n", encoding="utf-8")
    print(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="openstoryline",
        description=(
            "Keyless video editing for external agents. Inspect media, create a JSON edit plan, "
            "use your own video-understanding tools, then validate and render the plan."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    inspect_parser = subparsers.add_parser(
        "inspect", help="Read local media metadata with ffprobe; performs no AI analysis."
    )
    inspect_parser.add_argument("media", nargs="+", type=Path, help="Video or image paths.")
    inspect_parser.add_argument("--output", type=Path, help="Also write the JSON inventory here.")

    init_parser = subparsers.add_parser(
        "init", help="Create a sequential JSON edit plan from local videos and images."
    )
    init_parser.add_argument("media", nargs="+", type=Path, help="Video or image paths in initial order.")
    init_parser.add_argument("--output", type=Path, required=True, help="Plan JSON file to create.")
    init_parser.add_argument(
        "--image-duration-ms", type=int, default=3000, help="Display duration per image (default: 3000)."
    )
    init_parser.add_argument("--force", action="store_true", help="Replace an existing plan file.")

    demo_parser = subparsers.add_parser(
        "demo-init", help="Create a use-case demo plan with a brief and storyboard skeleton."
    )
    demo_parser.add_argument("media", nargs="+", type=Path, help="Real product recordings and supporting media.")
    demo_parser.add_argument("--output", type=Path, required=True, help="Demo plan JSON file to create.")
    demo_parser.add_argument("--image-duration-ms", type=int, default=3000)
    demo_parser.add_argument("--force", action="store_true", help="Replace an existing plan file.")
    demo_parser.add_argument("--audience", required=True, help="Specific target viewer.")
    demo_parser.add_argument("--message", required=True, help="Single benefit the viewer should remember.")
    demo_parser.add_argument("--cta", required=True, help="One clear call to action.")
    demo_parser.add_argument("--use-case", action="append", required=True, help="Use case to demonstrate; repeat up to three times.")
    demo_parser.add_argument("--tone", default="Clear, restrained, and benefit-led")
    demo_parser.add_argument("--reference", action="append", default=[], help="Reference demo URL or local path; repeatable.")

    assets_parser = subparsers.add_parser(
        "assets", help="Register, search, and visually compare local media elements and stickers."
    )
    assets_subparsers = assets_parser.add_subparsers(dest="assets_command", required=True)

    def add_registry_argument(command_parser):
        command_parser.add_argument("--registry", type=Path, default=Path("assets.json"))

    add_asset_parser = assets_subparsers.add_parser("add", help="Register a local asset without copying it.")
    add_registry_argument(add_asset_parser)
    add_asset_parser.add_argument("source", type=Path)
    add_asset_parser.add_argument("--id", required=True)
    add_asset_parser.add_argument("--kind", required=True, choices=sorted(["sticker", "element", "image", "video", "font", "music"]))
    add_asset_parser.add_argument("--tags", default="", help="Comma-separated descriptive tags.")
    add_asset_parser.add_argument("--style", default="", help="Comma-separated visual-style tags.")
    add_asset_parser.add_argument("--license", default="unspecified")
    add_asset_parser.add_argument("--source-url", default="")

    for name in ("list", "search"):
        command_parser = assets_subparsers.add_parser(name, help=f"{name.capitalize} registered assets.")
        add_registry_argument(command_parser)
        command_parser.add_argument("--kind", choices=sorted(["sticker", "element", "image", "video", "font", "music"]))
        command_parser.add_argument("--tag")
        command_parser.add_argument("--style")
        if name == "search":
            command_parser.add_argument("query")

    contact_parser = assets_subparsers.add_parser("contact-sheet", help="Create a labeled visual grid of matching assets.")
    add_registry_argument(contact_parser)
    contact_parser.add_argument("--query", default="")
    contact_parser.add_argument("--kind", choices=["sticker", "element", "image"])
    contact_parser.add_argument("--tag")
    contact_parser.add_argument("--style")
    contact_parser.add_argument("--columns", type=int, default=4)
    contact_parser.add_argument("--output", type=Path, required=True)

    subparsers.add_parser("schema", help="Print the JSON Schema for an edit plan.")

    validate_parser = subparsers.add_parser(
        "validate", help="Validate a plan, resolve its paths, and print the normalized JSON."
    )
    validate_parser.add_argument("plan", type=Path, help="Edit plan JSON file.")

    preview_parser = subparsers.add_parser(
        "preview", help="Render a lightweight draft and create a timestamped contact sheet for agent vision review."
    )
    preview_parser.add_argument("plan", type=Path, help="Edit plan JSON file.")
    preview_parser.add_argument("--output", type=Path, required=True, help="Preview JPEG or PNG path.")
    preview_parser.add_argument("--at", help="Comma-separated timestamps in milliseconds; defaults to quartiles.")
    preview_parser.add_argument("--force", action="store_true", help="Replace an existing preview.")

    audit_parser = subparsers.add_parser(
        "audit", help="Check storyboard completeness, text contrast, subtitle density, and overlay restraint."
    )
    audit_parser.add_argument("plan", type=Path, help="Edit plan JSON file.")

    render_parser = subparsers.add_parser(
        "render", help="Render an edit plan to MP4 locally without model API keys."
    )
    render_parser.add_argument("plan", type=Path, help="Validated edit plan JSON file.")
    render_parser.add_argument("--output", type=Path, required=True, help="Destination MP4 path.")
    render_parser.add_argument("--force", action="store_true", help="Replace an existing output file.")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "inspect":
            _write_json({"media": probe_media(args.media)}, args.output)
        elif args.command in {"init", "demo-init"}:
            if args.output.exists() and not args.force:
                raise FileExistsError(f"Plan already exists: {args.output}. Use --force to replace it.")
            plan = make_plan(args.media, image_duration_ms=args.image_duration_ms)
            if args.command == "demo-init":
                plan.demo = DemoBrief(
                    audience=args.audience,
                    message=args.message,
                    cta=args.cta,
                    use_cases=args.use_case,
                    tone=args.tone,
                    references=args.reference,
                )
                scenes = [StoryboardScene(scene_id="scene_0001", purpose="hook", viewer_takeaway=args.message)]
                scenes.extend(
                    StoryboardScene(scene_id=f"scene_{index:04d}", purpose="use_case", viewer_takeaway=use_case)
                    for index, use_case in enumerate(args.use_case, start=2)
                )
                scenes.append(StoryboardScene(
                    scene_id=f"scene_{len(scenes) + 1:04d}", purpose="cta", viewer_takeaway=args.cta
                ))
                plan.storyboard = scenes
            _write_json(plan.model_dump(mode="json"), args.output)
        elif args.command == "assets":
            from open_storyline.agent_cli.assets import run_assets

            _write_json(run_assets(args))
        elif args.command == "schema":
            _write_json(EditPlan.model_json_schema())
        elif args.command == "validate":
            _write_json(load_plan(args.plan).model_dump(mode="json"))
        elif args.command == "preview":
            from open_storyline.agent_cli.preview import parse_timestamps, preview_plan
            from open_storyline.agent_cli.quality import audit_plan

            plan = load_plan(args.plan)
            report = audit_plan(plan)
            if report["status"] == "fail":
                raise ValueError("Quality audit failed; run openstoryline audit before preview.")
            duration_ms = sum(clip.duration_ms for clip in plan.clips)
            timestamps = parse_timestamps(args.at, duration_ms)
            with redirect_stdout(io.StringIO()):
                result = asyncio.run(preview_plan(plan, args.output, timestamps, force=args.force))
            _write_json(result)
        elif args.command == "audit":
            from open_storyline.agent_cli.quality import audit_plan

            report = audit_plan(load_plan(args.plan))
            _write_json(report)
            return 1 if report["status"] == "fail" else 0
        elif args.command == "render":
            from open_storyline.agent_cli.quality import audit_plan
            from open_storyline.agent_cli.render import render_plan

            plan = load_plan(args.plan)
            report = audit_plan(plan)
            if report["status"] == "fail":
                failed = ", ".join(check["id"] for check in report["checks"] if check["status"] == "fail")
                raise ValueError(f"Quality audit failed: {failed}. Run openstoryline audit for details.")
            with redirect_stdout(io.StringIO()):
                result = asyncio.run(render_plan(plan, args.output, force=args.force))
            _write_json(result)
        return 0
    except Exception as exc:
        print(
            json.dumps({"error": {"type": type(exc).__name__, "message": str(exc)}}, ensure_ascii=False),
            file=sys.stderr,
        )
        return 1


def entrypoint() -> None:
    raise SystemExit(main())
