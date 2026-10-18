"""Render the PhaseLens COCO-17 canonical order as a standalone SVG."""

from __future__ import annotations

from html import escape
from pathlib import Path

from phaselens.skeleton import EDGES, JOINT_NAMES


POINTS = {
    "nose": (245, 70), "left_eye": (228, 63), "right_eye": (262, 63),
    "left_ear": (205, 72), "right_ear": (285, 72),
    "left_shoulder": (180, 155), "right_shoulder": (310, 155),
    "left_elbow": (150, 250), "right_elbow": (340, 250),
    "left_wrist": (130, 345), "right_wrist": (360, 345),
    "left_hip": (205, 290), "right_hip": (285, 290),
    "left_knee": (200, 390), "right_knee": (290, 390),
    "left_ankle": (195, 490), "right_ankle": (295, 490),
}


def main() -> None:
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 560" role="img" aria-label="COCO-17 named landmark skeleton">',
             '<rect width="980" height="560" fill="#101827"/>',
             '<text x="44" y="38" fill="#f2f6ff" font-family="Arial,sans-serif" font-size="23" font-weight="700">PhaseLens · COCO-17 observation skeleton</text>',
             '<text x="44" y="59" fill="#9eb3c9" font-family="Arial,sans-serif" font-size="12">Image landmarks only · left/right are anatomical labels · no inferred depth</text>',
             '<rect x="42" y="78" width="440" height="448" rx="16" fill="#192438"/>',
             '<rect x="505" y="78" width="430" height="448" rx="16" fill="#192438"/>']
    for a, b in EDGES:
        x1, y1 = POINTS[a]; x2, y2 = POINTS[b]
        lines.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#4edbb2" stroke-width="5" stroke-linecap="round"/>')
    for index, name in enumerate(JOINT_NAMES):
        x, y = POINTS[name]
        color = "#72bbff" if name.startswith("left_") else "#ffbf72" if name.startswith("right_") else "#faf0a5"
        lines.append(f'<circle cx="{x}" cy="{y}" r="11" fill="{color}" stroke="#0a111e" stroke-width="2"/>')
        lines.append(f'<text x="{x}" y="{y+4}" text-anchor="middle" fill="#0c1422" font-family="Arial,sans-serif" font-size="10" font-weight="700">{index}</text>')
        col = 0 if index < 9 else 1
        row = index if index < 9 else index - 9
        tx = 526 + col * 205; ty = 115 + row * 42
        lines.append(f'<circle cx="{tx}" cy="{ty-4}" r="7" fill="{color}"/>')
        lines.append(f'<text x="{tx+15}" y="{ty}" fill="#eaf1fa" font-family="Arial,sans-serif" font-size="12">{index:02d}  {escape(name)}</text>')
    lines.append('<text x="525" y="501" fill="#9eb3c9" font-family="Arial,sans-serif" font-size="12">Unsupported: hands, toes, spine depth, contact, physical joint centers.</text>')
    lines.append('</svg>')
    target = Path(__file__).resolve().parents[1] / "docs/phaselens/coco17-skeleton.svg"
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
