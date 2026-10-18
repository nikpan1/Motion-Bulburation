"""Render a factual, silent PhaseLens demonstration from synthetic pipeline runs.

No third-party frame is copied into the output. The animation shows five
abstract channels, their actual DTW correspondence, and retained P3/P4
diagnostic measurements. It deliberately never draws an anatomical skeleton.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from phaselens.alignment import AlignmentConfig, align_dtw
from phaselens.fixture_adapter import fixture_features
from phaselens.fixtures import generate_fixture


WIDTH, HEIGHT, FPS, DURATION = 960, 540, 20, 32
BG, PANEL, WHITE, MUTED = "#101b2b", "#1b2c40", "#eef7fb", "#a9c1ce"
TEAL, COPPER, VIOLET, GREEN = "#38c5bf", "#ffab77", "#b5a6ff", "#92dfa9"
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
REGIONS = ("trunk", "left_upper_limb", "right_upper_limb", "left_lower_limb", "right_lower_limb")
COLORS = ("#b5a6ff", "#81b2f4", COPPER, "#92dfa9", "#55c7a5")


def font(size: int, *, bold: bool = False) -> ImageFont.FreeTypeFont:
    target = FONT_PATH.replace(".ttf", "-Bold.ttf") if bold else FONT_PATH
    return ImageFont.truetype(target, size)


def base_frame(time_s: float, section: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, WIDTH, 7), fill=TEAL)
    draw.text((44, 28), "PHASELENS", font=font(27, bold=True), fill=WHITE)
    draw.text((WIDTH - 305, 37), "DEMO · DANE SYNTETYCZNE", font=font(15), fill=MUTED)
    draw.text((45, HEIGHT - 35), section, font=font(14), fill=MUTED)
    draw.rectangle((0, HEIGHT - 7, int(WIDTH * time_s / DURATION), HEIGHT), fill=TEAL)
    return im, draw


def box(draw: ImageDraw.ImageDraw, xy: tuple[int, int, int, int], *,
        fill: str = PANEL, outline: str | None = None, radius: int = 15) -> None:
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=2)


def lines(draw: ImageDraw.ImageDraw, content: list[str], xy: tuple[int, int],
          *, size: int = 21, fill: str = WHITE, gap: int = 11, bold: bool = False) -> None:
    x, y = xy
    line_height = size + gap
    for line in content:
        draw.text((x, y), line, font=font(size, bold=bold), fill=fill)
        y += line_height


def intro(t: float) -> Image.Image:
    im, d = base_frame(t, "01 / WEJŚCIE → OBSERWACJA → DOPASOWANIE → DOWÓD")
    d.text((48, 92), "Porównanie ćwiczenia z referencją", font=font(35, bold=True), fill=WHITE)
    lines(d, ["Film trenera + wykonanie użytkownika", "Oryginalne klatki, maski braków, faza i czas",
              "Zasada: obserwacja nie jest diagnozą"], (50, 154), size=21, fill=MUTED)
    names = [("DANE", "dwa filmy / czasy"), ("POZA", "punkty 2D / maski"),
             ("FAZA", "wspólna ścieżka"), ("WYNIK", "ruch + czas + status")]
    for index, (title, detail) in enumerate(names):
        left = 50 + index * 222
        active = t > 0.5 + index * 0.65
        box(d, (left, 319, left + 202, 430), fill="#21475a" if active else PANEL,
            outline=TEAL if active else "#3a5267")
        d.text((left + 18, 336), title, font=font(21, bold=True), fill=WHITE)
        d.text((left + 18, 378), detail, font=font(14), fill=MUTED)
        if index < len(names) - 1:
            d.text((left + 204, 358), "→", font=font(21), fill=TEAL)
    return im


def _xy(point: tuple[float, float], panel: tuple[int, int, int, int]) -> tuple[int, int]:
    x0, y0, x1, y1 = panel
    return (int(x0 + 24 + point[0] * (x1 - x0 - 48)),
            int(y0 + 25 + point[1] * (y1 - y0 - 50)))


def motion_panel(draw: ImageDraw.ImageDraw, seq, index: int, panel: tuple[int, int, int, int],
                 label: str, accent: str) -> None:
    box(draw, panel, outline="#38536b")
    x0, y0, x1, y1 = panel
    draw.text((x0 + 18, y0 + 12), label, font=font(21, bold=True), fill=accent)
    draw.text((x0 + 18, y1 - 30), f"t = {seq.times_s[index]:.2f} s · próbka {index}", font=font(14), fill=MUTED)
    grid = (x0 + 25, y0 + 50, x1 - 25, y1 - 55)
    draw.rectangle(grid, outline="#365168", width=1)
    for joint in range(len(seq.joint_names)):
        history = []
        for past in range(max(0, index - 18), index + 1):
            point = seq.frames[past].positions[joint]
            if point is not None:
                history.append(_xy(point, grid))
        if len(history) >= 2:
            draw.line(history, fill=COLORS[joint], width=2)
        point = seq.frames[index].positions[joint]
        if point is not None:
            x, y = _xy(point, grid)
            radius = 7 if joint == 2 else 5
            draw.ellipse((x - radius, y - radius, x + radius, y + radius),
                         fill=COLORS[joint], outline=WHITE, width=1)


def motion(t: float, ref, exe, mapping: dict[int, int]) -> Image.Image:
    im, d = base_frame(t, "02 / RZECZYWISTE WYWOŁANIE GENERATORA I KLASYCZNEGO DTW")
    d.text((48, 90), "Jedno dopasowanie faz dla wszystkich regionów", font=font(28, bold=True), fill=WHITE)
    d.text((48, 132), "Pięć kanałów abstrakcyjnych · lokalna zmiana w prawym górnym regionie",
           font=font(17), fill=MUTED)
    fraction = max(0, min(1, (t - 4) / 11))
    ref_i = min(len(ref.frames) - 1, round(fraction * (len(ref.frames) - 1)))
    exe_i = mapping[ref_i]
    motion_panel(d, ref, ref_i, (45, 183, 470, 452), "REFERENCJA", TEAL)
    motion_panel(d, exe, exe_i, (490, 183, 915, 452), "WYKONANIE", COPPER)
    r = ref.frames[ref_i].positions[2]
    e = exe.frames[exe_i].positions[2]
    difference = math.dist(r, e) if r is not None and e is not None else None
    label = (f"Obserwowana odległość regionu: {difference:.3f} jednostki umownej"
             if difference is not None else "Region niedostępny")
    d.text((52, 463), label, font=font(18), fill=COPPER)
    return im


def alignment(t: float, trace, ref, exe) -> Image.Image:
    im, d = base_frame(t, "03 / ŚCIEŻKA KORESPONDENCJI I ORYGINALNY CZAS")
    d.text((48, 90), "DTW łączy fazy, nie utożsamia sekund", font=font(29, bold=True), fill=WHITE)
    d.text((48, 132), "Ruch i czas pozostają osobnymi wynikami.", font=font(18), fill=MUTED)
    rect = (60, 190, 540, 452)
    box(d, rect, outline="#38536b")
    matrix = trace.cost_matrix
    n, m = len(matrix), len(matrix[0])
    x0, y0, x1, y1 = 78, 208, 517, 430
    size_x, size_y = (x1 - x0) / m, (y1 - y0) / n
    vmax = max(value for row in matrix for value in row if value is not None)
    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            shade = int(30 + 75 * min(1, (value or 0) / vmax))
            d.rectangle((int(x0 + j * size_x), int(y0 + i * size_y),
                         int(x0 + (j + 1) * size_x), int(y0 + (i + 1) * size_y)),
                        fill=(shade // 2, shade, shade + 17))
    progress = max(1, int(min(1, (t - 15) / 7) * len(trace.matches)))
    points = [(int(x0 + (match.execution_index + .5) * size_x),
               int(y0 + (match.reference_index + .5) * size_y))
              for match in trace.matches[:progress]]
    if len(points) > 1:
        d.line(points, fill=WHITE, width=3)
    cx, cy = points[-1]
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=COPPER)
    d.text((170, 440), "czas wykonania →", font=font(14), fill=MUTED)
    d.text((555, 210), "Zapisany ślad", font=font(22, bold=True), fill=TEAL)
    current = trace.matches[progress - 1]
    lines(d, [f"Klatki: {current.reference_source_index} → {current.execution_source_indices[0]}",
              f"PTS: {current.reference_time_s:.2f} → {current.execution_time_s:.2f} s",
              f"Pokrycie: {current.joint_coverage:.0%}"],
          (555, 258), size=18)
    return im


def results(t: float) -> Image.Image:
    im, d = base_frame(t, "04 / WYNIKI ROZWOJOWE · NIE KLINICZNE")
    d.text((48, 88), "Kontrola metod na generatorze P1", font=font(29, bold=True), fill=WHITE)
    rows = [("Liniowy czas", .2174, COPPER), ("DTW", .1203, VIOLET),
            ("DTW z ograniczeniami", .1047, TEAL)]
    for i, (label, mae, color) in enumerate(rows):
        y = 176 + 75 * i
        d.text((55, y), label, font=font(18), fill=WHITE)
        box(d, (295, y - 2, 795, y + 30), fill="#273c50", radius=5)
        d.rounded_rectangle((295, y - 2, int(295 + mae / .25 * 500), y + 30),
                            radius=5, fill=color)
        d.text((815, y), f"{mae:.4f} s", font=font(17), fill=WHITE)
    box(d, (55, 414, 905, 482), fill="#4b2d2b", outline=COPPER)
    d.text((72, 426), "Wynik negatywny: lokalny IoU 0,267 < wymagane 0,30",
           font=font(20, bold=True), fill=WHITE)
    return im


def learned(t: float, cards: list[dict], summary: dict) -> Image.Image:
    im, d = base_frame(t, "05 / MODEL UCZONY · OGRANICZENIE DANYCH")
    d.text((48, 88), "Dwie głowice: faza + różnica ruchu", font=font(29, bold=True), fill=WHITE)
    d.text((50, 134), "Walidacja tylko na sygnałach proceduralnych", font=font(18), fill=MUTED)
    for i, card in enumerate(cards):
        x = 55 + i * 292
        box(d, (x, 185, x + 265, 298), outline=TEAL if i < 2 else COPPER)
        d.text((x + 15, 199), f"seed {card['seed']}", font=font(18, bold=True), fill=WHITE)
        before = card["untrained_validation"]["phase_mae_s"]
        after = card["best_validation"]["phase_mae_s"]
        d.text((x + 15, 239), f"{before:.3f} → {after:.3f} s",
               font=font(18), fill=TEAL if after < before else COPPER)
    d.text((55, 328),
           f"Interwencja referencyjna > losowa: {summary['repair_beats_random_fixed']}/{summary['completed']} par",
           font=font(21), fill=WHITE)
    box(d, (55, 389, 905, 483), fill="#4b2d2b", outline=COPPER)
    lines(d, ["Rzeczywiste wideo: trening 0 par · etykiety ekspertów 0",
              "Feedback dla pacjenta: ZABLOKOWANY"], (72, 402), size=19, fill=WHITE)
    return im


def render(output: Path, model_root: Path, intervention_root: Path) -> dict:
    suffix = "20261018"
    if not model_root.name.endswith(suffix):
        raise ValueError(f"--model must point to a seed-{suffix} run")
    prefix = model_root.name[:-len(suffix)]
    card_paths = [model_root.parent / f"{prefix}{seed}" / "model-card.json"
                  for seed in (20261018, 20261019, 20261020)]
    cards = [json.loads(path.read_text()) for path in card_paths]
    summary_path = intervention_root / "summary.json"
    summary = json.loads(summary_path.read_text())
    if any(card["real_training_pairs"] != 0 or card["expert_labels"] != 0 for card in cards):
        raise ValueError("video script expects synthetic-only model cards")
    if summary["completed"] != 12 or summary["repair_beats_random_fixed"] != 11:
        raise ValueError("intervention summary differs from the thesis evidence")
    payload = generate_fixture("local_deviation", samples_per_sequence=61, seed=20261018)
    ref = fixture_features(payload, "reference")
    exe = fixture_features(payload, "execution")
    trace = align_dtw(ref, exe, AlignmentConfig())
    if trace.status != "ok":
        raise ValueError(f"synthetic local-deviation alignment failed: {trace.status}")
    mapping: dict[int, int] = {}
    for match in trace.matches:
        mapping.setdefault(match.reference_index, match.execution_index)
    if len(mapping) != len(ref.frames):
        raise ValueError("DTW did not cover every reference sample")
    output.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
               "-pixel_format", "rgb24", "-video_size", f"{WIDTH}x{HEIGHT}", "-framerate",
               str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)]
    process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdin is not None
    try:
        for frame in range(DURATION * FPS):
            t = frame / FPS
            if t < 4:
                im = intro(t)
            elif t < 15:
                im = motion(t, ref, exe, mapping)
            elif t < 22:
                im = alignment(t, trace, ref, exe)
            elif t < 27:
                im = results(t)
            else:
                im = learned(t, cards, summary)
            process.stdin.write(im.tobytes())
    finally:
        process.stdin.close()
    stderr = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""
    if process.wait() != 0:
        raise RuntimeError(f"ffmpeg failed: {stderr[-2000:]}")
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    provenance = {"schema_version": "phaselens.synthetic-visualization.v1",
                  "output": str(output), "sha256": digest, "seconds": DURATION, "fps": FPS,
                  "resolution": [WIDTH, HEIGHT], "audio": False, "source_fixture": "local_deviation",
                  "fixture_seed": 20261018, "alignment_method": trace.method,
                  "alignment_path_cells": len(trace.matches),
                  "model_weight_sha256": {str(card["seed"]): card["weights_sha256"] for card in cards},
                  "model_cards_sha256": {str(card["seed"]): hashlib.sha256(path.read_bytes()).hexdigest()
                                         for card, path in zip(cards, card_paths)},
                  "intervention_summary_sha256": hashlib.sha256(summary_path.read_bytes()).hexdigest(),
                  "render_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "intervention_completed": summary["completed"],
                  "intervention_wins": summary["repair_beats_random_fixed"],
                  "real_person_frames_included": False,
                  "clinical_validation": False}
    output.with_suffix(".provenance.json").write_text(json.dumps(provenance, indent=2,
                                                                 ensure_ascii=False) + "\n",
                                                     encoding="utf-8")
    return provenance


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("docs/phaselens/visualization/phaselens-demo.mp4"))
    parser.add_argument("--model", type=Path,
                        default=Path(".artifacts/phaselens/learning/p4-final-seed-20261018"))
    parser.add_argument("--interventions", type=Path,
                        default=Path(".artifacts/phaselens/learning/p4-final-interventions"))
    args = parser.parse_args()
    print(json.dumps(render(args.out, args.model, args.interventions), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
