"""Dependency-free, source-time-labeled SVG diagnostics for the comparator."""

from __future__ import annotations

from html import escape
from pathlib import Path


def _color(value: float | None, maximum: float) -> str:
    if value is None:
        return "#d4dbe3"
    fraction = min(1.0, value / maximum) if maximum > 0 else 0.0
    return f"rgb({round(236 - 30 * fraction)},{round(244 - 135 * fraction)},{round(248 - 161 * fraction)})"


def write_comparison_svg(result: dict, path: Path, *, title: str) -> None:
    width, height = 1120, 570
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#f4f8fa"/>',
             '<style>text{font-family:system-ui,Arial,sans-serif;fill:#17334a}.small{font-size:12px}.label{font-size:15px;font-weight:600}</style>',
             f'<text x="32" y="40" font-size="23" font-weight="700">{escape(title)}</text>',
             f'<text x="32" y="64" class="small">Status: {escape(result["status"])} · source-time seconds · observed 2D units</text>']
    trace = result.get("trace")
    if trace is None:
        reason = ", ".join(result.get("reason_codes", []))
        parts.append('<rect x="32" y="98" width="1056" height="370" rx="15" fill="#e8eff5"/>')
        parts.append(f'<text x="54" y="146" class="label">No supported alignment: {escape(reason)}</text>')
        parts.append('<text x="54" y="180" class="small">The run contains a diagnostic result, not movement feedback.</text>')
    else:
        matrix = trace["cost_matrix"]
        n, m = len(matrix), len(matrix[0])
        x0, y0, cw, ch = 42, 105, 475, 390
        values = sorted(value for row in matrix for value in row if value is not None)
        ceiling = values[min(len(values) - 1, int(.95 * (len(values) - 1)))] if values else 1.0
        for i, row in enumerate(matrix):
            for j, value in enumerate(row):
                x = x0 + j * cw / m
                y = y0 + (n - 1 - i) * ch / n
                parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{cw/m+.1:.2f}" height="{ch/n+.1:.2f}" fill="{_color(value, ceiling)}"/>')
        pairs = [(match["execution_index"], match["reference_index"])
                 for match in trace["matches"] if match["execution_index"] is not None]
        if pairs:
            points = " ".join(f"{x0+(j+.5)*cw/m:.2f},{y0+(n-i-.5)*ch/n:.2f}" for j, i in pairs)
            parts.append(f'<polyline points="{points}" fill="none" stroke="#087f8c" stroke-width="2.2"/>')
        parts.extend([
            '<text x="42" y="521" class="small">Execution source-frame index →</text>',
            '<text x="42" y="541" class="small">Reference frames ↑; gray = insufficient joint overlap</text>',
            '<text x="42" y="90" class="label">Alignment cost and path</text>',
        ])
        residuals = result.get("residual_map", [])
        regions = sorted(residuals[0]["regions"]) if residuals else []
        bx, by, bw, bh = 590, 130, 470, 310
        parts.extend([f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#fff" stroke="#c6d5de"/>',
                      '<text x="590" y="90" class="label">Regional residuals along reference source time</text>'])
        colors = ("#d56549", "#098f9d", "#8f69a9", "#617c38", "#c99a26", "#537ec7")
        observed = [item["mean_joint_distance"] for row in residuals for item in row["regions"].values()
                    if item["mean_joint_distance"] is not None]
        ymax = max(max(observed, default=0.1) * 1.1, 0.1)
        for k, region in enumerate(regions):
            points = []
            for i, row in enumerate(residuals):
                value = row["regions"][region]["mean_joint_distance"]
                if value is None:
                    if len(points) > 1:
                        parts.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{colors[k%len(colors)]}" stroke-width="2"/>')
                    points = []
                    continue
                points.append(f"{bx+i*bw/max(1,len(residuals)-1):.2f},{by+bh-value*bh/ymax:.2f}")
            if len(points) > 1:
                parts.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{colors[k%len(colors)]}" stroke-width="2"/>')
            ly = 462 + (k // 3) * 25
            lx = 590 + (k % 3) * 155
            parts.append(f'<circle cx="{lx+5}" cy="{ly-4}" r="5" fill="{colors[k%len(colors)]}"/>')
            parts.append(f'<text x="{lx+16}" y="{ly}" class="small">{escape(region)}</text>')
        parts.append(f'<text x="590" y="521" class="small">Source-time order; raw map retained · chart max {ymax:.3f} {escape(result.get("feature_units", "declared units"))}</text>')
    parts.append('</svg>')
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")
