"""Regenerate versioned synthetic Plan 3 figures from one raw evaluation run."""

from __future__ import annotations

import argparse
import json
from html import escape
from pathlib import Path

from phaselens.comparison_visualization import write_comparison_svg
from phaselens.fixture_adapter import fixture_features
from phaselens.fixtures import generate_fixture


COLORS = {"resample": "#b75c45", "dtw": "#087f8c", "constrained-dtw": "#7770ac"}


def _frame(parts: list[str], title: str, subtitle: str, *, width=1000, height=490) -> None:
    parts.extend([f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
                  '<rect width="100%" height="100%" fill="#f5f9fb"/>',
                  '<style>text{font-family:system-ui,Arial,sans-serif;fill:#17334a}.small{font-size:13px}.label{font-size:17px;font-weight:600}</style>',
                  f'<text x="30" y="40" font-size="24" font-weight="700">{escape(title)}</text>',
                  f'<text x="30" y="64" class="small">{escape(subtitle)}</text>'])


def _save(path: Path, parts: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts + ["</svg>"]) + "\n", encoding="utf-8")


def feature_plot(output: Path) -> None:
    payload = generate_fixture("occlusion", samples_per_sequence=61, seed=20261018)
    seq = fixture_features(payload, "execution")
    joint = seq.joint_names.index("right_upper_limb")
    parts = []
    _frame(parts, "Masked features stay unknown", "Synthetic P1 occlusion fixture · arbitrary units · seed 20261018")
    for top, key, ylim, color in ((110, "position x", 1.0, "#087f8c"),
                                  (290, "velocity x / s", .5, "#b75c45")):
        parts.append(f'<rect x="105" y="{top}" width="830" height="125" fill="white" stroke="#c9d8df"/>')
        parts.append(f'<text x="105" y="{top-12}" class="label">{key}</text>')
        segment = []
        for i, (t, frame) in enumerate(zip(seq.times_s, seq.frames)):
            point = frame.positions[joint] if key == "position x" else frame.velocities[joint]
            if point is None:
                if len(segment) >= 2:
                    parts.append(f'<polyline points="{" ".join(segment)}" fill="none" stroke="{color}" stroke-width="3"/>')
                segment = []
                continue
            value = point[0]
            x = 105 + t / seq.times_s[-1] * 830
            fraction = ((value / ylim + 1) / 2) if key != "position x" else value / ylim
            y = top + 125 * (1 - fraction)
            segment.append(f"{x:.1f},{y:.1f}")
        if len(segment) >= 2:
            parts.append(f'<polyline points="{" ".join(segment)}" fill="none" stroke="{color}" stroke-width="3"/>')
    missing = [t for t, frame in zip(seq.times_s, seq.frames) if frame.positions[joint] is None]
    left, right = min(missing), max(missing)
    x1, x2 = 105 + left / seq.times_s[-1] * 830, 105 + right / seq.times_s[-1] * 830
    parts.append(f'<rect x="{x1:.1f}" y="110" width="{x2-x1:.1f}" height="305" fill="#df9d8060"/>')
    parts.append(f'<text x="105" y="456" class="small">Source seconds →  Null position and null velocity in shaded gap; no zero-value evidence.</text>')
    _save(output, parts)


def residual_heatmap(raw: dict, output: Path) -> None:
    rows = raw["residual_map"]
    regions = list(rows[0]["regions"])
    n, m = len(rows), len(regions)
    parts = []
    _frame(parts, "Localized residual map", "Synthetic local-deviation fixture · DTW · threshold selected on separate synthetic seeds")
    x0, y0, width, cell_h = 170, 110, 790, 46
    values = [r["regions"][name]["mean_joint_distance"] for r in rows for name in regions
              if r["regions"][name]["mean_joint_distance"] is not None]
    vmax = max(values) if values else 1
    for j, region in enumerate(regions):
        parts.append(f'<text x="18" y="{y0+j*cell_h+28}" class="small">{escape(region)}</text>')
        for i, row in enumerate(rows):
            value = row["regions"][region]["mean_joint_distance"]
            if value is None:
                color = "#b9c7d1"
            else:
                f = min(1.0, value / vmax)
                color = f"rgb({round(242-40*f)},{round(247-155*f)},{round(248-170*f)})"
            parts.append(f'<rect x="{x0+i*width/n:.2f}" y="{y0+j*cell_h}" width="{width/n+.2:.2f}" height="{cell_h-2}" fill="{color}"/>')
    parts.append(f'<text x="170" y="{y0+m*cell_h+28}" class="small">Reference source time → · gray = unavailable · max {vmax:.3f} arbitrary units</text>')
    parts.append('<text x="170" y="452" class="small">Raw residuals and per-cell support are saved; the visible hot interval is not an expert technique label.</text>')
    _save(output, parts)


def alternative_paths(raw: dict, output: Path) -> None:
    trace = raw["trace"]
    alt = raw["ambiguity"]["alternative_mean_mappings_s"]
    parts = []
    _frame(parts, "Repeated poses permit multiple correspondences",
           "Synthetic repeated-cycle fixture · DTW · near-optimal perturbations, not probabilities")
    x0, y0, w, h = 95, 105, 800, 320
    parts.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="white" stroke="#c9d8df"/>')
    groups = {}
    for match in trace["matches"]:
        groups.setdefault(match["reference_index"], []).append(match["execution_time_s"])
    baseline = [(i, sum(times)/len(times)) for i, times in sorted(groups.items())]
    series = [(baseline, "#087f8c", 3)] + [(mapping, "#bf8571", 1.4) for mapping in alt]
    for mapping, color, stroke in series:
        if len(mapping) < 2:
            continue
        points = " ".join(f"{x0+i/(len(groups)-1)*w:.2f},{y0+h-t/4*h:.2f}" for i, t in mapping)
        parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="{stroke}" opacity=".85"/>')
    parts.append('<text x="95" y="453" class="small">Reference sample → · execution source second ↑ · teal: selected path; copper: near-optimal alternatives</text>')
    _save(output, parts)


def stability_scatter(matrix: dict, output: Path) -> None:
    parts = []
    _frame(parts, "Stability and correspondence error are different",
           "P1 synthetic generator oracle · seven labeled cases per method; ambiguous repeated case has no correspondence truth")
    x0, y0, w, h = 95, 105, 800, 320
    parts.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="white" stroke="#c9d8df"/>')
    rows = [r for r in matrix["synthetic_rows"] if r["correspondence"]["mae_s"] is not None]
    xmax = max(r["max_alternative_mapping_range_s"] or 0 for r in rows) * 1.1 or 1
    ymax = max(r["correspondence"]["mae_s"] for r in rows) * 1.1 or 1
    for row in rows:
        x = x0 + (row["max_alternative_mapping_range_s"] or 0) / xmax * w
        y = y0 + h - row["correspondence"]["mae_s"] / ymax * h
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="7" fill="{COLORS[row["method"]]}" opacity=".72"/>')
    parts.append(f'<text x="95" y="453" class="small">Maximum alternative mapping spread (s) → · correspondence MAE (s) ↑ · axes max {xmax:.2f}/{ymax:.2f}</text>')
    _save(output, parts)


def timing_plot(raw_speed: dict, raw_hold: dict, output: Path) -> None:
    parts = []
    _frame(parts, "Timing survives spatial warping",
           "Synthetic DTW: global speed-only versus shortened hold · original source seconds")
    for row, (label, raw) in enumerate((("global speed", raw_speed), ("shortened hold", raw_hold))):
        t = raw["timing"]
        y = 132 + row * 150
        parts.append(f'<text x="45" y="{y-23}" class="label">{escape(label)}</text>')
        for k, (name, value, color) in enumerate((("reference duration", t["reference_duration_s"], "#087f8c"),
                                                   ("execution duration", t["execution_duration_s"], "#b75c45"))):
            yy = y + k * 46
            parts.append(f'<rect x="210" y="{yy}" width="{value/4*600:.1f}" height="28" fill="{color}" rx="4"/>')
            parts.append(f'<text x="215" y="{yy+20}" fill="white" class="small">{escape(name)} {value:.2f} s</text>')
        ref_hold = max((x["duration_s"] for x in t["reference_holds"]), default=0)
        exe_hold = max((x["duration_s"] for x in t["execution_holds"]), default=0)
        parts.append(f'<text x="210" y="{y+110}" class="small">Longest detected hold: {ref_hold:.2f} s → {exe_hold:.2f} s</text>')
    parts.append('<text x="45" y="465" class="small">A duration/hold difference is observable; whether it matters requires a task prescription.</text>')
    _save(output, parts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluation", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("docs/phaselens/figures"))
    args = parser.parse_args()
    if not (args.evaluation / "success.json").is_file():
        parser.error("provide a complete evaluation bundle")
    args.out.mkdir(parents=True, exist_ok=True)
    def raw(method: str, case: str) -> dict:
        return json.loads((args.evaluation / "raw" / "synthetic" / f"{method}-{case}.json").read_text())
    feature_plot(args.out / "P3-01-masked-features.svg")
    for method, case, filename in (("resample", "start_offset", "P3-02-resampling.svg"),
                                   ("dtw", "start_offset", "P3-03-dtw.svg"),
                                   ("constrained-dtw", "omitted_phase", "P3-04-unmatched.svg")):
        item = raw(method, case)
        item["feature_units"] = "arbitrary normalized units"
        write_comparison_svg(item, args.out / filename, title=f"{method} · {case} · synthetic")
    residual_heatmap(raw("dtw", "local_deviation"), args.out / "P3-06-residual-heatmap.svg")
    timing_plot(raw("dtw", "global_speed"), raw("dtw", "shortened_hold"),
                args.out / "P3-07-timing.svg")
    alternative_paths(raw("dtw", "repeated_ambiguous_pose"), args.out / "P3-08-alternative-paths.svg")
    stability_scatter(json.loads((args.evaluation / "matrix.json").read_text()),
                      args.out / "P3-08-stability-vs-error.svg")
    print("\n".join(str(path) for path in sorted(args.out.glob("P3-*.svg"))))


if __name__ == "__main__":
    main()
