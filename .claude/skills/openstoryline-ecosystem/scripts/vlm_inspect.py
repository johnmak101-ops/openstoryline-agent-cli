#!/usr/bin/env python3
"""Inspect images or video URLs via external VLM bridges for text-only agents."""

from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

OPENROUTER_CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"

DEFAULT_MODELS = {
    ("composio-proxy", "review"): "qwen/qwen4-max",
    ("composio-proxy", "scan"): "qwen/qwen4-35b-a3b",
    ("composio-messages", "review"): "qwen/qwen4-max",
    ("composio-messages", "scan"): "qwen/qwen4-35b-a3b",
    ("oomol", "review"): "gemini-3.8-flash",
    ("oomol", "scan"): "gemini-3.8-flash",
}

EXT_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


def detect_mime(path: Path, raw: bytes) -> str:
    """Detect image MIME type from magic bytes with extension fallback."""
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if raw.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "image/webp"
    ext = path.suffix.lower()
    if ext in EXT_MIME:
        return EXT_MIME[ext]
    raise ValueError(f"Unsupported or unrecognized image format: {path}")


def load_images(image_paths: list[str]) -> list[dict[str, str]]:
    """Read local images and return MIME type, base64 payload, and byte size."""
    loaded: list[dict[str, str | int]] = []
    for raw_path in image_paths:
        path = Path(raw_path).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Image file not found: {path}")
        raw = path.read_bytes()
        mime = detect_mime(path, raw)
        b64 = base64.b64encode(raw).decode("ascii")
        loaded.append(
            {
                "path": str(path),
                "mime": mime,
                "b64": b64,
                "bytes": str(len(raw)),
            }
        )
    return loaded  # type: ignore[return-value]


def resolve_prompt(args: argparse.Namespace) -> str:
    """Load prompt text from --prompt or --prompt-file."""
    if args.prompt_file:
        p = Path(args.prompt_file).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Prompt file not found: {p}")
        text = p.read_text(encoding="utf-8").strip()
        if not text:
            raise ValueError(f"Prompt file is empty: {p}")
        return text
    if args.prompt and args.prompt.strip():
        return args.prompt.strip()
    raise ValueError("Provide --prompt or --prompt-file.")


def build_openai_payload(
    *,
    model: str,
    prompt: str,
    system: str | None,
    images: list[dict[str, str]],
    video_url: str | None,
    max_tokens: int,
    json_mode: bool,
    redact: bool = False,
) -> dict[str, Any]:
    """Build an OpenAI-compatible multimodal chat completions payload."""
    user_parts: list[dict[str, Any]] = []
    text_prompt = prompt
    if json_mode:
        text_prompt = f"{prompt}\n\nReturn valid JSON only."
    user_parts.append({"type": "text", "text": text_prompt})

    if video_url:
        user_parts.append({"type": "video_url", "video_url": {"url": video_url}})

    for img in images:
        b64_repr = f"<base64:{img['bytes']}_bytes>" if redact else img["b64"]
        user_parts.append(
            {
                "type": "image_url",
                "image_url": {"url": f"data:{img['mime']};base64,{b64_repr}"},
            }
        )

    messages: list[dict[str, Any]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": user_parts})

    payload: dict[str, Any] = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": messages,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    return payload


def build_anthropic_payload(
    *,
    model: str,
    prompt: str,
    system: str | None,
    images: list[dict[str, str]],
    max_tokens: int,
    json_mode: bool,
    redact: bool = False,
) -> dict[str, Any]:
    """Build an Anthropic Messages API payload for OPENROUTER_CREATE_MESSAGE."""
    content: list[dict[str, Any]] = []
    for img in images:
        b64_repr = f"<base64:{img['bytes']}_bytes>" if redact else img["b64"]
        content.append(
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": img["mime"],
                    "data": b64_repr,
                },
            }
        )

    text_prompt = prompt
    if json_mode:
        text_prompt = f"{prompt}\n\nReturn a single valid JSON object only, with no markdown fences."
    content.append({"type": "text", "text": text_prompt})

    payload: dict[str, Any] = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": content}],
    }
    if system:
        payload["system"] = system
    return payload


def run_composio_with_file(cmd_prefix: list[str], payload: dict[str, Any]) -> dict[str, Any]:
    """Write payload to a temporary JSON file and invoke composio with -d @file."""
    tmp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".json",
            delete=False,
        ) as tmp:
            json.dump(payload, tmp, ensure_ascii=False)
            tmp_path = tmp.name

        cmd = [*cmd_prefix, "-d", f"@{tmp_path}"]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or "").strip()
            raise RuntimeError(f"Composio command failed (exit {proc.returncode}): {detail}")

        raw_out = proc.stdout.strip()
        if not raw_out:
            raise RuntimeError("Composio returned empty stdout.")
        try:
            return json.loads(raw_out)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Composio returned non-JSON output: {raw_out[:400]}") from exc
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def fetch_oomol_config() -> dict[str, str]:
    """Read OOMOL OpenAI-compatible config in memory without exposing secrets."""
    proc = subprocess.run(
        ["oo", "llm", "config", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(f"`oo llm config --json` failed (exit {proc.returncode}): {detail}")
    try:
        cfg = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("`oo llm config --json` returned invalid JSON.") from exc

    url = cfg.get("chatCompletionsUrl")
    if not url and cfg.get("baseUrl"):
        url = cfg["baseUrl"].rstrip("/") + "/chat/completions"
    api_key = cfg.get("apiKey")
    if not url or not api_key:
        raise RuntimeError("OOMOL LLM config missing chatCompletionsUrl or apiKey.")
    return {"url": str(url), "apiKey": str(api_key)}


def call_oomol(payload: dict[str, Any]) -> dict[str, Any]:
    """Call OOMOL OpenAI-compatible chat completions endpoint without leaking apiKey."""
    cfg = fetch_oomol_config()
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        cfg["url"],
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {cfg['apiKey']}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"OOMOL HTTP {exc.code}: {err_body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"OOMOL connection error: {exc.reason}") from exc


def parse_openai_response(raw: dict[str, Any]) -> tuple[str, str | None, str | None]:
    """Extract (text, reasoning, finish_reason) from OpenAI/OpenRouter responses."""
    if raw.get("error"):
        raise RuntimeError(f"Provider error: {json.dumps(raw['error'], ensure_ascii=False)}")
    choices = raw.get("choices") or []
    if not choices:
        raise RuntimeError(f"Response missing choices: {json.dumps(raw, ensure_ascii=False)[:500]}")
    first = choices[0] or {}
    finish_reason = first.get("finish_reason")
    msg = first.get("message") or {}
    content = msg.get("content")
    if isinstance(content, list):
        text = "\n".join(
            str(part.get("text", ""))
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        ).strip()
    else:
        text = (content or "").strip()
    reasoning = msg.get("reasoning")
    if isinstance(reasoning, str):
        reasoning = reasoning.strip() or None
    elif reasoning is not None:
        reasoning = json.dumps(reasoning, ensure_ascii=False)
    return text, reasoning, finish_reason


def parse_composio_messages_response(raw: dict[str, Any]) -> tuple[str, str | None, str | None]:
    """Extract (text, reasoning, stop_reason) from OPENROUTER_CREATE_MESSAGE output."""
    if raw.get("successful") is False or raw.get("error"):
        raise RuntimeError(f"OPENROUTER_CREATE_MESSAGE failed: {raw.get('error') or raw}")
    data = raw.get("data") if isinstance(raw.get("data"), dict) else raw
    blocks = data.get("content") or []
    text_parts: list[str] = []
    thinking_parts: list[str] = []
    for block in blocks:
        if not isinstance(block, dict):
            continue
        btype = block.get("type")
        if btype == "text" and block.get("text"):
            text_parts.append(str(block["text"]))
        elif btype == "thinking" and block.get("thinking"):
            thinking_parts.append(str(block["thinking"]))
    text = "\n".join(text_parts).strip()
    reasoning = "\n".join(thinking_parts).strip() or None
    stop_reason = data.get("stop_reason")
    return text, reasoning, stop_reason


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect frames, contact sheets, or video URLs via external VLM bridges."
    )
    parser.add_argument(
        "--provider",
        choices=("composio-proxy", "composio-messages", "oomol"),
        default="composio-proxy",
        help="VLM bridge backend (default: composio-proxy).",
    )
    parser.add_argument(
        "--preset",
        choices=("review", "scan"),
        default="review",
        help="review = high-quality QC/money shots; scan = low-cost bulk tagging.",
    )
    parser.add_argument("--model", help="Override model ID.")
    parser.add_argument("--images", nargs="*", default=[], help="Local image paths (PNG/JPG/WebP/GIF).")
    parser.add_argument(
        "--video-url",
        help="Public HTTPS video URL (supported only with --provider composio-proxy).",
    )
    parser.add_argument("--prompt", help="Inspection prompt.")
    parser.add_argument("--prompt-file", help="Read inspection prompt from UTF-8 text file.")
    parser.add_argument("--system", help="Optional system instruction.")
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=4096,
        help="Completion token limit (default: 4096 so reasoning does not starve output).",
    )
    parser.add_argument(
        "--json-mode",
        action="store_true",
        help="Request valid JSON output from the model.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print redacted command and payload without making network calls.",
    )
    args = parser.parse_args()

    try:
        if not args.images and not args.video_url:
            raise ValueError("Provide at least one --images path or --video-url.")
        if args.video_url and args.provider != "composio-proxy":
            raise ValueError(
                "--video-url is only supported with --provider composio-proxy "
                "(e.g. qwen/qwen4-max or qwen/qwen4-35b-a3b). "
                "For image-only providers, extract keyframes via `openstoryline frames` and pass --images."
            )
        if args.max_tokens < 1:
            raise ValueError("--max-tokens must be positive.")
        if args.max_tokens < 1024:
            print(
                "Warning: --max-tokens < 1024 risks reasoning token starvation on reasoning VLMs like qwen/qwen4-max.",
                file=sys.stderr,
            )

        prompt = resolve_prompt(args)
        images = load_images(args.images)
        model = args.model or DEFAULT_MODELS[(args.provider, args.preset)]

        if args.provider == "composio-messages":
            payload_builder = lambda redact: build_anthropic_payload(
                model=model,
                prompt=prompt,
                system=args.system,
                images=images,
                max_tokens=args.max_tokens,
                json_mode=args.json_mode,
                redact=redact,
            )
        else:
            payload_builder = lambda redact: build_openai_payload(
                model=model,
                prompt=prompt,
                system=args.system,
                images=images,
                video_url=args.video_url,
                max_tokens=args.max_tokens,
                json_mode=args.json_mode,
                redact=redact,
            )

        if args.dry_run:
            if args.provider == "composio-proxy":
                cmd = [
                    "composio",
                    "proxy",
                    OPENROUTER_CHAT_URL,
                    "--toolkit",
                    "openrouter",
                    "-X",
                    "POST",
                    "-H",
                    "content-type: application/json",
                    "-d",
                    "@<temp_payload.json>",
                ]
            elif args.provider == "composio-messages":
                cmd = ["composio", "execute", "OPENROUTER_CREATE_MESSAGE", "-d", "@<temp_payload.json>"]
            else:
                cmd = ["POST", "<oomol_chatCompletionsUrl_from_oo_llm_config>"]

            out = {
                "dry_run": True,
                "provider": args.provider,
                "preset": args.preset,
                "model": model,
                "command": cmd,
                "payload": payload_builder(True),
            }
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 0

        payload = payload_builder(False)
        if args.provider == "composio-proxy":
            raw = run_composio_with_file(
                [
                    "composio",
                    "proxy",
                    OPENROUTER_CHAT_URL,
                    "--toolkit",
                    "openrouter",
                    "-X",
                    "POST",
                    "-H",
                    "content-type: application/json",
                ],
                payload,
            )
            text, reasoning, finish_reason = parse_openai_response(raw)
        elif args.provider == "composio-messages":
            raw = run_composio_with_file(
                ["composio", "execute", "OPENROUTER_CREATE_MESSAGE"],
                payload,
            )
            text, reasoning, finish_reason = parse_composio_messages_response(raw)
        else:
            raw = call_oomol(payload)
            text, reasoning, finish_reason = parse_openai_response(raw)

        if not text:
            if reasoning:
                raise RuntimeError(
                    f"Model returned empty text (finish_reason={finish_reason}); "
                    "reasoning consumed the token budget. Retry with higher --max-tokens (e.g. 4096+)."
                )
            raise RuntimeError(f"Model returned empty text (finish_reason={finish_reason}).")

        result: dict[str, Any] = {
            "provider": args.provider,
            "model": model,
            "text": text,
            "finish_reason": finish_reason,
            "images": [img["path"] for img in images],
        }
        if args.video_url:
            result["video_url"] = args.video_url
        if reasoning:
            result["reasoning"] = reasoning
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
