from __future__ import annotations

import argparse
import asyncio
from contextlib import redirect_stdout
import io
import json
import sys
from pathlib import Path

from open_storyline.agent_cli.media import make_plan, probe_media
from open_storyline.agent_cli.models import EditPlan, load_plan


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

    subparsers.add_parser("schema", help="Print the JSON Schema for an edit plan.")

    validate_parser = subparsers.add_parser(
        "validate", help="Validate a plan, resolve its paths, and print the normalized JSON."
    )
    validate_parser.add_argument("plan", type=Path, help="Edit plan JSON file.")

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
        elif args.command == "init":
            if args.output.exists() and not args.force:
                raise FileExistsError(f"Plan already exists: {args.output}. Use --force to replace it.")
            plan = make_plan(args.media, image_duration_ms=args.image_duration_ms)
            _write_json(plan.model_dump(mode="json"), args.output)
        elif args.command == "schema":
            _write_json(EditPlan.model_json_schema())
        elif args.command == "validate":
            _write_json(load_plan(args.plan).model_dump(mode="json"))
        elif args.command == "render":
            from open_storyline.agent_cli.render import render_plan

            plan = load_plan(args.plan)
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
