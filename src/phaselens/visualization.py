"""Local-only inspection overlays for source-frame pose observations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from phaselens.ingestion import SampledFrame
from phaselens.skeleton import EDGES, JOINT_NAMES


def write_contact_sheet(previews: tuple[tuple[SampledFrame, tuple], ...], path: str | Path,
                        *, columns: int = 5, thumb_width: int = 240) -> Path:
    from PIL import Image, ImageDraw, ImageFont

    if not previews:
        raise ValueError("at least one source frame is needed for the preview")
    thumbs: list[Any] = []
    for frame, positions in previews:
        image = Image.frombytes("RGB", (frame.display_width, frame.display_height), frame.rgb)
        draw = ImageDraw.Draw(image)
        name_to_index = {name: index for index, name in enumerate(JOINT_NAMES)}
        for a, b in EDGES:
            left, right = positions[name_to_index[a]], positions[name_to_index[b]]
            if left is not None and right is not None:
                draw.line((left[0] * image.width, left[1] * image.height,
                           right[0] * image.width, right[1] * image.height), fill="#00e8b2", width=3)
        for point in positions:
            if point is not None:
                x, y = point[0] * image.width, point[1] * image.height
                draw.ellipse((x-3, y-3, x+3, y+3), fill="#ffdc5d")
        thumb_height = round(image.height * thumb_width / image.width)
        image = image.resize((thumb_width, thumb_height))
        tile = Image.new("RGB", (thumb_width, thumb_height + 28), "#101a27")
        tile.paste(image, (0, 28))
        ImageDraw.Draw(tile).text((7, 7), f"t={frame.source_timestamp_s:.2f}s  frame={frame.source_index}",
                                  fill="white", font=ImageFont.load_default())
        thumbs.append(tile)
    rows = (len(thumbs) + columns - 1) // columns
    tile_height = max(tile.height for tile in thumbs)
    sheet = Image.new("RGB", (columns * thumb_width, rows * tile_height), "#0b111b")
    for index, tile in enumerate(thumbs):
        sheet.paste(tile, ((index % columns) * thumb_width, (index // columns) * tile_height))
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(destination)
    return destination
