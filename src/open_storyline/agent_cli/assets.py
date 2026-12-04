from __future__ import annotations

import json
import os
import re
from pathlib import Path

from PIL import Image

from open_storyline.agent_cli.visuals import save_contact_sheet

ASSET_KINDS = {"sticker", "element", "image", "video", "font", "music"}
ASSET_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


def _load(path: Path) -> dict:
    if not path.exists():
        return {"version": 1, "assets": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("version") != 1 or not isinstance(data.get("assets"), list):
        raise ValueError(f"Unsupported asset registry: {path}")
    return data


def _save(path: Path, data: dict) -> None:
    path = path.expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def _terms(value: str) -> list[str]:
    return [term.strip().lower() for term in value.split(",") if term.strip()]


def _image_metadata(path: Path) -> dict:
    try:
        with Image.open(path) as image:
            return {
                "width": image.width,
                "height": image.height,
                "has_alpha": image.mode in {"RGBA", "LA"} or "transparency" in image.info,
            }
    except Exception:
        return {}


def add_asset(registry: Path, source: Path, args) -> dict:
    source = source.expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Asset not found: {source}")
    if not ASSET_ID.match(args.id):
        raise ValueError("asset ID must contain only letters, numbers, underscores, and hyphens")

    data = _load(registry)
    if any(asset.get("id") == args.id for asset in data["assets"]):
        raise ValueError(f"Asset ID already exists: {args.id}")

    asset = {
        "id": args.id,
        "path": str(source),
        "kind": args.kind,
        "tags": _terms(args.tags),
        "style": _terms(args.style),
        "license": args.license,
        "source_url": args.source_url,
        **_image_metadata(source),
    }
    data["assets"].append(asset)
    data["assets"].sort(key=lambda item: item["id"])
    _save(registry, data)
    return asset


def search_assets(registry: Path, query: str = "", kind: str | None = None, tag: str | None = None, style: str | None = None) -> list[dict]:
    query_terms = query.lower().split()
    results = []
    for asset in _load(registry)["assets"]:
        if kind and asset.get("kind") != kind:
            continue
        if tag and tag.lower() not in asset.get("tags", []):
            continue
        if style and style.lower() not in asset.get("style", []):
            continue

        score = 0
        for term in query_terms:
            term_score = 0
            if term in asset.get("id", "").lower():
                term_score += 4
            if any(term in value for value in asset.get("tags", [])):
                term_score += 3
            if any(term in value for value in asset.get("style", [])):
                term_score += 2
            if term in asset.get("kind", "").lower():
                term_score += 1
            if not term_score:
                score = 0
                break
            score += term_score
        if query_terms and score == 0:
            continue
        results.append({**asset, "score": score})
    return sorted(results, key=lambda item: (-item["score"], item["id"]))


def run_assets(args) -> dict:
    registry = args.registry.expanduser().resolve()
    if args.assets_command == "add":
        return {"asset": add_asset(registry, args.source, args)}

    assets = search_assets(
        registry,
        query=getattr(args, "query", "") or "",
        kind=getattr(args, "kind", None),
        tag=getattr(args, "tag", None),
        style=getattr(args, "style", None),
    )
    if args.assets_command == "contact-sheet":
        visual_assets = [asset for asset in assets if asset.get("kind") in {"sticker", "element", "image"}]
        if not visual_assets:
            raise ValueError("No visual assets matched the contact-sheet selection")
        output = args.output.expanduser().resolve()
        save_contact_sheet(
            [(Path(asset["path"]), asset["id"]) for asset in visual_assets],
            output,
            columns=args.columns,
        )
        return {
            "output_path": str(output),
            "count": len(visual_assets),
            "skipped": [asset["id"] for asset in assets if asset not in visual_assets],
        }
    return {"assets": assets, "count": len(assets)}
