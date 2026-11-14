"""Local S3 runner backed by read-only S2 observation and calibration artifacts."""

import argparse
from pathlib import Path

from .data_audit import digest
from .experiment_manifest import semantic_hash
from .s3_alignment import align_observations, cached_observation_features
from .s3_benchmark import checked_observation
from .s3_protocol import (
    CONFIG_ROOT, RUN_ROOT, checkpoint_key, load_s3_protocol, output_directory, read_json,
    verify_baseline, write_json,
)
from .s3_records import load_record, save_record

BASELINE = RUN_ROOT.parent / "s2-26"
STAGE_REVISION = "s3-alignment-checkpoint-1"


def baseline_cases(baseline: Path, selected: list[str] | None) -> list[dict]:
    verify_baseline(baseline)
    cases = {case["case_id"]: case for case in read_json(baseline / "summary.json")["cases"]
             if case["partition"] == "development"}
    if selected is None:
        return list(cases.values())
    return [cases.get(case, {"case_id": case, "failure": "case_unavailable_in_development_baseline"})
            for case in dict.fromkeys(selected)]


def verified_inputs(baseline, case, route):
    inputs = {}
    for role, name in (("query", "case_id"), ("reference", "reference_case_id")):
        _, outcome = checked_observation(baseline, case[name], route)
        if (outcome["case_id"] != case[name] or outcome["route"] != route
                or outcome["protocol_sha256"] != case["protocol_sha256"]):
            raise ValueError(f"{role} pose artifact differs from the baseline selection")
        stage = outcome["stage"]
        world = Path(stage["world_record"]).resolve()
        image = Path(stage["image_record"]).resolve() if stage.get("image_record") else None
        if image is not None:
            cache = read_json(world.parent / "cache.json")
            if digest(image) != cache["checksums"][image.name]:
                raise ValueError(f"{role} pose image checksum differs")
        inputs[role] = {"world": str(world), "image": str(image) if image else None,
                        "person_model": None}
    return inputs


def write_artifact(report, directory, name, record):
    path = directory / f"{name}.json"
    save_record(path, record)
    report["artifacts"][name] = str(path)
    report["checksums"][str(path)] = digest(path)


def run_alignment(case, baseline, output, protocol, route, model, method):
    case_id = case["case_id"]
    report = {"case_id": case_id, "reference_case_id": case.get("reference_case_id"),
              "performance_id": case.get("performance_id"), "route": route, "model": model,
              "method": method, "status": "failed", "reasons": [], "artifacts": {},
              "checksums": {}, "inputs": {}}
    if "failure" in case:
        report["reasons"] = [case["failure"]]
        return report, None
    try:
        report["inputs"] = verified_inputs(baseline, case, route)
        source_hashes = {}
        observations = {}
        for role, source in report["inputs"].items():
            for path in (source["world"], source["image"]):
                if path:
                    report["checksums"][path] = digest(Path(path))
            _, record = cached_observation_features(Path(source["world"]), protocol, output)
            observations[role] = record
            source_hashes[role] = semantic_hash(record)
        key = checkpoint_key(protocol, STAGE_REVISION, {**source_hashes, "method": method})
        # Both model routes reuse the same observation alignment.
        cached = output / "alignment-cache" / key / "checkpoint.json"
        if cached.is_file():
            checkpoint = read_json(cached)
            alignment = checkpoint["record"]
            if (semantic_hash(alignment) != checkpoint["sha256"]
                    or alignment["sources"] != {f"{role}_features": sha for role, sha in source_hashes.items()}):
                raise ValueError("Alignment checkpoint checksum or sources differ")
        else:
            alignment = align_observations(observations["query"], observations["reference"], protocol,
                                           method=method)
            write_json(cached, {"record": alignment, "sha256": semantic_hash(alignment)})
        directory = output / "cases" / case_id / f"{route}-{model}" / method / key
        for role, record in observations.items():
            write_artifact(report, directory, f"observations-{role}", record)
        write_artifact(report, directory, "alignment", alignment)
        load_record(Path(report["artifacts"]["alignment"]), kind="alignment",
                    protocol_sha256=semantic_hash(protocol))
        report["status"], report["reasons"] = alignment["status"], alignment["reasons"]
        return report, alignment
    except (OSError, ValueError, KeyError) as exc:
        report["reasons"] = [str(exc)]
        return report, None


def run_s3(output, protocol, *, selected=None, route="P1", model="K1", methods=("dtw",),
           baseline=BASELINE):
    output = output_directory(output)
    if route not in ("P1", "P2") or model not in ("K1", "K2"):
        raise ValueError("Unknown S3 pose route or body model")
    if not methods or set(methods) - {"dtw", "linear"}:
        raise ValueError("S3 requires explicit dtw or linear methods")
    summary = {"schema_version": 1, "kind": "s3-run", "protocol_sha256": semantic_hash(protocol),
               "baseline_protocol_sha256": protocol["baseline_protocol_sha256"],
               "cases": []}
    cases = baseline_cases(baseline, selected)
    for case in cases:
        for method in dict.fromkeys(methods):
            report, _ = run_alignment(case, baseline, output, protocol, route, model, method)
            summary["cases"].append(report)
    write_json(output / "summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RUN_ROOT / "local")
    parser.add_argument("--protocol", type=Path, default=CONFIG_ROOT / "draft.json")
    parser.add_argument("--case", action="append", dest="cases")
    parser.add_argument("--route", choices=["P1", "P2"], default="P1")
    parser.add_argument("--model", choices=["K1", "K2"], default="K1")
    parser.add_argument("--method", action="append", choices=["dtw", "linear"])
    args = parser.parse_args()
    protocol = load_s3_protocol(args.protocol)
    summary = run_s3(args.output, protocol, selected=args.cases, route=args.route, model=args.model,
                     methods=args.method or ("dtw",))
    for case in summary["cases"]:
        print(case["case_id"], case["method"], case["status"], case["reasons"])


if __name__ == "__main__":
    main()
