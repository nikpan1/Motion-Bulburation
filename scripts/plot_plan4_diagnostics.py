"""Render synthetic-only Plan 4 curves from retained raw diagnostic runs."""

from __future__ import annotations

import argparse
import json
from html import escape
from pathlib import Path


COLORS = ("#087f8c", "#b65f48", "#755da6")


def _head(title: str, subtitle: str) -> list[str]:
    return ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 530">',
            '<rect width="1000" height="530" fill="#f3f8fb"/>',
            '<style>text{font-family:system-ui,Arial,sans-serif;fill:#17334a}</style>',
            f'<text x="55" y="52" font-size="25" font-weight="700">{escape(title)}</text>',
            f'<text x="55" y="80" font-size="14">{escape(subtitle)}</text>',
            '<rect x="100" y="115" width="800" height="320" fill="white" stroke="#c2d5de"/>']


def _save(path: Path, parts: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts + ["</svg>"]) + "\n", encoding="utf-8")


def learning_curves(roots: list[Path], out: Path) -> None:
    cards = [json.loads((root / "model-card.json").read_text()) for root in roots]
    histories = [json.loads((root / "history.json").read_text()) for root in roots]
    if len({card["data_seed"] for card in cards}) != 1:
        raise ValueError("learning curves require a common synthetic data seed")
    ymax = max([card["untrained_validation"]["phase_mae_s"] for card in cards] +
               [row["validation"]["phase_mae_s"] for history in histories for row in history]) * 1.15
    xmax = max(len(history) for history in histories)
    parts = _head("Phase correspondence across three model seeds",
                  "Synthetic source-group validation only · fixed generated pairs · lower MAE is better")
    for tick in range(5):
        value = ymax * tick / 4
        y = 435 - 320 * tick / 4
        parts += [f'<line x1="100" x2="900" y1="{y:.1f}" y2="{y:.1f}" stroke="#e7eff2"/>',
                  f'<text x="45" y="{y+5:.1f}" font-size="13">{value:.2f}</text>']
    for i, (card, history) in enumerate(zip(cards, histories)):
        color = COLORS[i % len(COLORS)]
        series = [(0, card["untrained_validation"]["phase_mae_s"])] + [
            (row["epoch"], row["validation"]["phase_mae_s"]) for row in history]
        points = " ".join(f"{100+epoch/xmax*800:.1f},{435-value/ymax*320:.1f}"
                          for epoch, value in series)
        parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3"/>')
        parts.append(f'<text x="{114+i*275}" y="475" font-size="14" fill="{color}">'
                     f'Seed {card["seed"]}: best {card["best_validation"]["phase_mae_s"]:.3f} s</text>')
    parts.append(f'<text x="400" y="510" font-size="14">Training epoch (0 = untrained), up to {xmax}</text>')
    _save(out, parts)


def intervention_effects(run: Path, out: Path) -> None:
    raw = json.loads((run / "interventions.json").read_text())
    rows = [row for row in raw["cases"] if row["status"] == "synthetic_model_diagnostic_only"]
    ymax = max(abs(row[key]) for row in rows
               for key in ("effect_fixed_path", "random_effect_fixed_path")) * 1.2
    parts = _head("Reference-derived vs matched random edit",
                  "Same region, time, and step magnitude · synthetic validation · raw logit reduction, not patient benefit")
    zero = 292
    parts.append(f'<line x1="100" x2="900" y1="{zero}" y2="{zero}" stroke="#334e60" stroke-width="1.5"/>')
    parts.append('<text x="56" y="296" font-size="13">0</text>')
    for index, row in enumerate(rows):
        x = 122 + index * 64
        for offset, key, color in ((0, "effect_fixed_path", COLORS[0]),
                                   (21, "random_effect_fixed_path", COLORS[1])):
            value = row[key]
            y = zero - value / ymax * 155
            parts.append(f'<rect x="{x+offset}" y="{min(y, zero):.1f}" width="18" '
                         f'height="{abs(y-zero):.1f}" fill="{color}"/>')
        parts.append(f'<text x="{x+8}" y="455" font-size="12">{index+1}</text>')
    parts += ['<text x="100" y="486" font-size="14">Teal: reference-derived edit · copper: random-direction control</text>',
              '<text x="100" y="511" font-size="13">One reference-derived effect loses to the random control; model randomization also retains a tiny effect.</text>']
    _save(out, parts)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", nargs=3, required=True, type=Path)
    parser.add_argument("--interventions", required=True, type=Path)
    parser.add_argument("--out", default="docs/phaselens/figures", type=Path)
    args = parser.parse_args()
    learning_curves(args.models, args.out / "P4-03-learning-curves.svg")
    intervention_effects(args.interventions, args.out / "P4-08-interventions.svg")


if __name__ == "__main__":
    main()
