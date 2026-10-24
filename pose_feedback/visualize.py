"""SVG side-by-side view for a reference, observed and proposed pose."""

from __future__ import annotations

from html import escape
from typing import Any


def _project(frame: dict[str, Any], names: list[str], panel: tuple[float, float, float, float]) -> dict[str, tuple[float, float]]:
    x0, y0, width, height = panel
    points = {name: frame["keypoints"][name]["xyz"] for name in names if name in frame.get("keypoints", {})}
    if not points:
        return {}
    dims = len(next(iter(points.values())))
    xs = [float(point[0]) for point in points.values()]
    ys = [float(point[1]) for point in points.values()]
    low_x, high_x = min(xs), max(xs)
    low_y, high_y = min(ys), max(ys)
    span_x, span_y = max(high_x - low_x, 1e-6), max(high_y - low_y, 1e-6)
    scale = min((width - 30) / span_x, (height - 50) / span_y)
    used_width, used_height = span_x * scale, span_y * scale
    offset_x = x0 + (width - used_width) / 2
    offset_y = y0 + 30 + (height - 50 - used_height) / 2
    return {name: (offset_x + (float(point[0]) - low_x) * scale, offset_y + used_height - (float(point[1]) - low_y) * scale) for name, point in points.items()}


def render_svg(reference: dict[str, Any], user: dict[str, Any], report: dict[str, Any]) -> str:
    parents = user["parents"]
    names = [joint["name"] for joint in user["joints"]]
    alignment = report.get("alignment", {})
    feedback = report.get("method_b", {})
    frame_index = int(feedback.get("frame", 0))
    reference_index = 0
    path = alignment.get("path", [])
    for ref_i, user_i in path:
        if user_i == frame_index:
            reference_index = ref_i
            break
    reference_frame = reference["frames"][reference_index]
    user_frame = user["frames"][min(frame_index, len(user["frames"]) - 1)]
    corrected_frame = feedback.get("corrected_frame", user_frame)
    panels = [(20, 30, 300, 300), (330, 30, 300, 300), (640, 30, 300, 300)]
    titles = ["Wzorzec", "Wykonanie", "Proponowana korekta"]
    frames = [reference_frame, user_frame, corrected_frame]
    colors = ["#3273a8", "#d27b2c", "#27845d"]
    pieces = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="390" viewBox="0 0 960 390">',
              '<rect width="100%" height="100%" fill="#ffffff"/>',
              '<style>text{font-family:Arial,sans-serif;fill:#253449}.title{font-size:18px;font-weight:bold}.joint{font-size:12px}</style>']
    for i, (panel, frame, title, color) in enumerate(zip(panels, frames, titles, colors)):
        x0, y0, width, height = panel
        pieces.append(f'<rect x="{x0}" y="{y0}" width="{width}" height="{height}" rx="8" fill="#f7f9fc" stroke="#d6deea"/>')
        pieces.append(f'<text class="title" x="{x0 + 14}" y="{y0 + 23}">{escape(title)}</text>')
        positions = _project(frame, names, panel)
        for child, parent in parents.items():
            if parent is not None and child in positions and parent in positions:
                x1, y1 = positions[parent]
                x2, y2 = positions[child]
                pieces.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="5" stroke-linecap="round"/>')
        for name, (x, y) in positions.items():
            pieces.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{color}"/>')
            pieces.append(f'<text class="joint" x="{x + 8:.1f}" y="{y - 7:.1f}">{escape(name)}</text>')
    label = feedback.get("text", report.get("baseline_a", {}).get("text", "Brak wskazówki"))
    pieces.append(f'<text x="20" y="365" font-size="14">{escape(label)}</text>')
    pieces.append('</svg>')
    return "\n".join(pieces)
