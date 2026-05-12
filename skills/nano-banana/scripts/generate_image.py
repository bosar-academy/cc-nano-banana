#!/usr/bin/env python3
"""
Generate an image using Gemini 3 Pro Image Preview (Nano Banana Pro).

General-purpose, supports any aspect ratio supported by the model. Headshot is
optional. Includes optional center-crop to a final WxH for platforms whose
aspect ratio is not natively supported (e.g. Facebook covers, X headers).

Usage:
    # Minimal - no headshot, square output
    python3 generate_image.py \
        --prompt "A premium dark cinematic image with the headline 'Scale Without Hiring'" \
        --output out.png

    # With aspect ratio
    python3 generate_image.py \
        --prompt "..." \
        --aspect-ratio 21:9 \
        --output out.png

    # With headshot
    python3 generate_image.py \
        --headshot face.png \
        --prompt "..." \
        --aspect-ratio 16:9 \
        --output out.png

    # With reference images and final crop (Facebook cover from 21:9 source)
    python3 generate_image.py \
        --reference logo.png \
        --prompt "..." \
        --aspect-ratio 21:9 \
        --crop-to 1640x624 \
        --output facebook-cover.png

Environment:
    GEMINI_API_KEY must be set, OR present in:
      - ~/.claude/skills/nano-banana/.env
      - ./.env
"""

import argparse
import io
import os
import sys
from pathlib import Path

from google import genai
from google.genai import types
from PIL import Image

try:
    import pillow_avif  # noqa: F401
except ImportError:
    pass


SUPPORTED_RATIOS = {"1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"}

ALIASES = {
    "square": "1:1",
    "post": "1:1",
    "portrait": "4:5",
    "landscape": "4:3",
    "widescreen": "16:9",
    "youtube": "16:9",
    "video": "16:9",
    "vertical": "9:16",
    "story": "9:16",
    "reel": "9:16",
    "short": "9:16",
    "tiktok": "9:16",
    "ultrawide": "21:9",
    "banner": "21:9",
    "hero": "21:9",
}


def parse_args():
    parser = argparse.ArgumentParser(description="Generate image via Gemini Nano Banana Pro")
    parser.add_argument("--prompt", required=True, help="Image prompt")
    parser.add_argument("--output", required=True, help="Output PNG path")
    parser.add_argument(
        "--aspect-ratio", default="1:1",
        help=f"Aspect ratio. Native: {sorted(SUPPORTED_RATIOS)}. Aliases: {sorted(ALIASES)}"
    )
    parser.add_argument(
        "--headshot", nargs="*", default=[],
        help="Optional path(s) to face reference image(s)"
    )
    parser.add_argument(
        "--reference", nargs="*", default=[],
        help="Optional path(s) to other reference images (logos, prior versions, etc.)"
    )
    parser.add_argument(
        "--examples", nargs="*", default=[],
        help="Optional path(s) to style example images"
    )
    parser.add_argument(
        "--crop-to", default=None,
        help="Optional final center-crop in WxH format (e.g., 1640x624)"
    )
    return parser.parse_args()


def resolve_aspect_ratio(value: str) -> str:
    v = value.strip().lower()
    if v in SUPPORTED_RATIOS:
        return v
    if v in ALIASES:
        return ALIASES[v]
    raise SystemExit(
        f"Error: aspect ratio '{value}' is not supported.\n"
        f"  Native ratios: {sorted(SUPPORTED_RATIOS)}\n"
        f"  Aliases: {sorted(ALIASES.keys())}"
    )


def parse_crop(value: str) -> tuple[int, int]:
    try:
        w, h = value.lower().split("x")
        return int(w), int(h)
    except Exception:
        raise SystemExit(f"Error: --crop-to must be WxH format, got '{value}'")


def validate_image_file(path: str) -> None:
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"Error: file not found: {path}")
    with open(p, "rb") as f:
        header = f.read(256)
    if b"<!DOCTYPE" in header or b"<html" in header or b"<HTML" in header:
        raise SystemExit(
            f"Error: '{path}' is HTML, not an image. "
            f"The download likely returned a web page. Try a different source."
        )
    if len(header) < 8:
        raise SystemExit(f"Error: '{path}' is too small to be a valid image.")


def resize_if_needed(img: Image.Image, max_edge: int = 2048) -> Image.Image:
    w, h = img.size
    if max(w, h) > max_edge:
        ratio = max_edge / max(w, h)
        return img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)
    return img


def center_crop(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        img = img.crop((left, 0, left + new_w, src_h))
    elif src_ratio < target_ratio:
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        img = img.crop((0, top, src_w, top + new_h))

    return img.resize((target_w, target_h), Image.LANCZOS)


def load_dotenv() -> None:
    candidates = [
        Path.home() / ".claude" / "skills" / "nano-banana" / ".env",
        Path.cwd() / ".env",
        Path(__file__).resolve().parent.parent / ".env",
    ]
    for env_path in candidates:
        if env_path.exists():
            with open(env_path) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, _, value = line.partition("=")
                        os.environ.setdefault(key.strip(), value.strip())
            return


def main() -> None:
    args = parse_args()
    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit(
            "Error: GEMINI_API_KEY not set.\n"
            "  Add it to ~/.claude/skills/nano-banana/.env or export it as an env var.\n"
            "  Get a free key at https://aistudio.google.com/apikey"
        )

    aspect_ratio = resolve_aspect_ratio(args.aspect_ratio)
    crop_dims = parse_crop(args.crop_to) if args.crop_to else None

    client = genai.Client(api_key=api_key)

    contents: list = [args.prompt]

    for headshot_path in args.headshot:
        validate_image_file(headshot_path)
        contents.append(resize_if_needed(Image.open(headshot_path)))

    for ref_path in args.reference:
        validate_image_file(ref_path)
        contents.append(resize_if_needed(Image.open(ref_path)))

    if args.examples:
        contents[0] += (
            "\n\nSTYLE EXAMPLES:\n"
            "The final attached images are style references. Study composition, color, "
            "and hierarchy. Do NOT copy them. Use them as inspiration for an ORIGINAL image."
        )
        for ex_path in args.examples:
            validate_image_file(ex_path)
            contents.append(resize_if_needed(Image.open(ex_path)))

    response = client.models.generate_content(
        model="gemini-3-pro-image-preview",
        contents=contents,
        config=types.GenerateContentConfig(
            response_modalities=["TEXT", "IMAGE"],
            image_config=types.ImageConfig(aspect_ratio=aspect_ratio),
        ),
    )

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    image_saved = False
    text_response = ""

    for part in response.candidates[0].content.parts:
        if hasattr(part, "inline_data") and part.inline_data is not None:
            img = Image.open(io.BytesIO(part.inline_data.data))
            if crop_dims is not None:
                img = center_crop(img, crop_dims[0], crop_dims[1])
            img.save(str(output_path))
            image_saved = True
            print(f"Image saved to: {output_path} ({img.size[0]}x{img.size[1]}, ratio {aspect_ratio})")
        elif hasattr(part, "text") and part.text is not None:
            text_response += part.text

    if text_response:
        print(f"\nModel notes: {text_response}")

    if not image_saved:
        msg = "Error: no image returned in response."
        if text_response:
            msg += f" Model said: {text_response}"
        raise SystemExit(msg)


if __name__ == "__main__":
    main()
