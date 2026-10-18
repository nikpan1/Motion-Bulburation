"""Contract-checked observational evidence and controlled, non-diagnostic text."""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

from phaselens.contracts import AlignmentResult, DifferenceEvent, PairSpec
from phaselens.reproducibility import sha256_file


@dataclass(frozen=True)
class EvidenceRecord:
    record_id: str
    pair_id: str
    kind: str
    observation_type: str
    body_region: str
    reference_interval_s: tuple[float, float] | None
    execution_interval_s: tuple[float, float] | None
    reference_source_frames: tuple[int, ...]
    execution_source_frames: tuple[int, ...]
    magnitude: float
    magnitude_units: str
    support_count: int
    joint_coverage: float | None
    significance_status: str
    evidence_source: str
    correspondence_stability: str

    def __post_init__(self) -> None:
        if self.kind not in {"movement", "timing"} or self.significance_status != "unknown":
            raise ValueError("only unreviewed observational movement/timing evidence is supported")
        if self.observation_type not in {"regional_position_difference", "global_duration_difference",
                                         "longest_hold_duration_difference", "unmatched_interval"}:
            raise ValueError("unsupported observation subtype")
        if not self.evidence_source or not self.body_region or self.support_count < 1:
            raise ValueError("evidence needs a source, body region and supported cells")
        if (not math.isfinite(self.magnitude) or self.magnitude < 0 or
                (self.joint_coverage is not None and not 0 <= self.joint_coverage <= 1)):
            raise ValueError("invalid evidence magnitude or coverage")
        if not self.reference_source_frames and not self.execution_source_frames:
            raise ValueError("evidence must resolve to an actual source frame")
        for interval in (self.reference_interval_s, self.execution_interval_s):
            if interval is not None and not (interval[0] < interval[1] and all(map(math.isfinite, interval))):
                raise ValueError("evidence interval must have finite, increasing source seconds")


REGION_POLISH = {
    "trunk": "tułów", "left_upper_limb": "lewa kończyna górna",
    "right_upper_limb": "prawa kończyna górna", "left_lower_limb": "lewa kończyna dolna",
    "right_lower_limb": "prawa kończyna dolna", "whole_body": "cały ruch",
}


def render_record(record: EvidenceRecord) -> str:
    """Text is entirely determined by validated fields, never a quality rule."""
    region = REGION_POLISH.get(record.body_region, record.body_region.replace("_", " "))
    if record.kind == "movement":
        interval = record.reference_interval_s or record.execution_interval_s
        fact = (f"Zaobserwowano różnicę położenia punktów w obszarze: {region}, "
                f"w przedziale {interval[0]:.2f}–{interval[1]:.2f} s. "
                f"Średnia wielkość: {record.magnitude:.3f} {record.magnitude_units}; "
                f"liczba wspartych dopasowań: {record.support_count}.")
    elif record.observation_type == "unmatched_interval":
        side = "referencji" if record.reference_source_frames else "wykonaniu"
        fact = (f"Fragment bez dopasowania w {side}: "
                f"{record.support_count} {'klatka źródłowa' if record.support_count == 1 else 'klatek źródłowych'}.")
        if record.support_count == 1:
            fact += " Czasu trwania nie da się wyznaczyć z jednej próbki."
        else:
            fact += f" Odstęp między skrajnymi próbkami: {record.magnitude:.3f} s."
    else:
        fact = (f"Zaobserwowano różnicę czasu dotyczącą: {region}. "
                f"Wielkość: {record.magnitude:.3f} s; "
                f"liczba wspartych dopasowań: {record.support_count}.")
    return fact + " Znaczenie tej obserwacji dla ćwiczenia nie zostało ocenione."


def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def records_from_comparison(root: str | Path) -> tuple[str, list[EvidenceRecord]]:
    root = Path(root)
    comparison = _read(root / "comparison.json")
    if comparison["status"] != "ok":
        return comparison["status"], []
    signed = _read(root / "success.json")["file_sha256"]
    required = {"pair.json", "alignment.json", "comparison.json", "trace.json", "timing.json",
                "residual-map.json", "movement-events.json", "metadata.json"}
    if not required.issubset(signed):
        raise ValueError("source comparison lacks signed evidence files")
    if not all(sha256_file(root / name) == digest for name, digest in signed.items()):
        raise ValueError("source comparison artifact hash mismatch")
    pair = PairSpec.from_dict(_read(root / "pair.json"))
    alignment = AlignmentResult.from_dict(_read(root / "alignment.json"))
    alignment.validate_against(pair)
    trace = _read(root / "trace.json")
    timing = _read(root / "timing.json")
    residual = _read(root / "residual-map.json")
    metadata = _read(root / "metadata.json")
    if not trace or not trace["matches"] or timing["units"] != "original_source_seconds":
        raise ValueError("comparison lacks source-timestamped evidence")
    records = []
    for event_data in _read(root / "movement-events.json"):
        event = DifferenceEvent.from_dict(event_data)
        event.validate_against(alignment)
        if event.task_relevance != "unknown":
            raise ValueError("reviewed significance requires a separate expert provenance contract")
        interval = event.reference_interval_s
        cells = [match for match in trace["matches"]
                 if interval[0] <= match["reference_time_s"] <= interval[1]]
        values = [row["regions"][event.body_region]["mean_joint_distance"] for row in residual
                  if interval[0] <= row["reference_time_s"] <= interval[1]
                  and row["regions"][event.body_region]["mean_joint_distance"] is not None]
        if not cells or not values:
            raise ValueError("movement event has no supported residual cells")
        records.append(EvidenceRecord(
            event.event_id, pair.pair_id, "movement", "regional_position_difference", event.body_region,
            interval, event.execution_interval_s,
            tuple(sorted({cell["reference_source_index"] for cell in cells})),
            tuple(sorted({index for cell in cells for index in cell["execution_source_indices"]})),
            sum(values) / len(values), metadata["coordinate_units"], len(cells),
            sum(cell["joint_coverage"] for cell in cells) / len(cells),
            "unknown", "movement-events.json+residual-map.json+trace.json",
            "empirical_diagnostic_only"))
    for index, event in enumerate(timing["events"]):
        if event.get("task_relevance") != "unknown":
            raise ValueError("timing relevance requires a separate expert provenance contract")
        cells = trace["matches"]
        side = event.get("side")
        if event["kind"] == "unmatched_interval" and side:
            refs = (tuple(sorted({event["start_source_index"], event["end_source_index"]}))
                    if side == "reference" else ())
            exes = (tuple(sorted({event["start_source_index"], event["end_source_index"]}))
                    if side == "execution" else ())
            interval_ref = ((event["start_s"], event["end_s"])
                            if side == "reference" and event["end_s"] > event["start_s"] else None)
            interval_exe = ((event["start_s"], event["end_s"])
                            if side == "execution" and event["end_s"] > event["start_s"] else None)
        else:
            refs = (cells[0]["reference_source_index"], cells[-1]["reference_source_index"])
            exes = (cells[0]["execution_source_indices"][0],
                    cells[-1]["execution_source_indices"][-1])
            interval_ref, interval_exe = pair.reference_interval_s, pair.execution_interval_s
        magnitude = abs(event.get("difference_s", event.get("end_s", 0) - event.get("start_s", 0)))
        records.append(EvidenceRecord(
            f"{pair.pair_id}-timing-{index+1}", pair.pair_id, "timing", event["kind"], "whole_body",
            interval_ref, interval_exe, tuple(refs), tuple(exes), magnitude, "seconds",
            event["sample_count"] if event["kind"] == "unmatched_interval" else len(cells),
            None if event["kind"] == "unmatched_interval" else
            sum(cell["joint_coverage"] for cell in cells) / len(cells),
            "unknown", f"timing.json:event:{index}+trace.json", "empirical_diagnostic_only"))
    return "ok", records


def render_comparison_to_directory(run: str | Path, output_dir: str | Path) -> dict:
    out = Path(output_dir)
    if out.exists():
        raise FileExistsError(f"output exists: {out}")
    status, records = records_from_comparison(run)
    out.mkdir(parents=True)
    (out / "evidence.json").write_text(json.dumps({
        "schema_version": "phaselens.observational-evidence.v1", "source_status": status,
        "expert_validated": False, "records": [asdict(item) for item in records],
        "statements": [render_record(item) for item in records]},
        indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    return {"status": status, "records": len(records), "out": str(out),
            "expert_validated": False}
