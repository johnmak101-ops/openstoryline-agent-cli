from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def save_contact_sheet(items: list[tuple[Path, str]], output: Path, columns: int = 4) -> None:
    if not items:
        raise ValueError("A contact sheet requires at least one image")
    columns = max(1, columns)
    tile_width = 260
    image_height = 180
    label_height = 42
    tile_height = image_height + label_height
    rows = (len(items) + columns - 1) // columns

    sheet = Image.new("RGB", (columns * tile_width, rows * tile_height), (238, 240, 243))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for index, (path, label) in enumerate(items):
        x = (index % columns) * tile_width
        y = (index // columns) * tile_height
        with Image.open(path) as source:
            source = source.convert("RGBA")
            source.thumbnail((tile_width - 20, image_height - 20), Image.Resampling.LANCZOS)
            background = Image.new("RGBA", source.size, (255, 255, 255, 255))
            background = Image.alpha_composite(background, source).convert("RGB")
            paste_x = x + (tile_width - source.width) // 2
            paste_y = y + (image_height - source.height) // 2
            sheet.paste(background, (paste_x, paste_y))

        draw.rectangle((x, y + image_height, x + tile_width, y + tile_height), fill=(255, 255, 255))
        draw.text((x + 10, y + image_height + 12), label, fill=(24, 28, 34), font=font)

    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, quality=92)
