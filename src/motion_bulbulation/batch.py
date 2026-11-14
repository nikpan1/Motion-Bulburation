"""Reproducible development batch with independent case and variant outcomes."""
from collections import Counter
from hashlib import sha256
from html import escape
import json
import math
from pathlib import Path
import subprocess
import sys
import time

from .comparison import export_comparison, load_protocol, person_model_identity
from .experiment_manifest import semantic_hash
from .video_reader import get_case, load_manifest

REVISION = "development-batch-1"


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return sha256(stream.read()).hexdigest()


def failure(exc: Exception) -> dict:
    return {"type": type(exc).__name__, "message": str(exc)}


def _budget(cache: Path, model_hash: str, cases: list[dict], previous: dict | None) -> dict:
    if previous is not None:
        for source in previous["smoke_sources"]:
            if digest(Path(source["path"])) != source["sha256"]:
                raise ValueError("Frozen timeout smoke evidence changed")
        return previous
    measurements = []
    for path in sorted(cache.glob("*/cache.json")):
        entry = read(path)
        descriptor, summary = entry.get("descriptor", {}), entry.get("summary", {})
        if descriptor.get("case", {}).get("partition") != "development" or descriptor.get("model_sha256") != model_hash:
            continue
        seconds, frames = summary.get("inference_seconds", 0), summary.get("frame_count", 0)
        if seconds > 0 and frames > 0:
            measurements.append((seconds / frames, path, seconds, frames))
    if not measurements:
        raise ValueError("Run a development estimate-pose smoke first to derive the batch timeout")
    rate, path, seconds, frames = max(measurements, key=lambda item: item[0])
    max_pair_frames = 2 * max(case["frame_count"] for case in cases)
    return {"case_timeout_seconds": max(120, math.ceil(20 * rate * max_pair_frames)),
            "policy": "20 times worst cached development pose seconds/frame times maximum pair frames; 120-second floor covers IK, validation and report overhead. Subprocess termination enforces the whole video-case deadline.",
            "smoke_sources": [{"path": str(path.resolve()), "sha256": digest(path), "seconds": seconds, "frames": frames}],
            "maximum_pair_frames": max_pair_frames}


def _execute_case(context: dict, case: dict, output: Path) -> dict:
    request = output / "worker-request.json"
    write(request, {"context": {key: str(value) if isinstance(value, Path) else value for key, value in context.items()}, "case": case})
    with (output / "worker.log").open("w", encoding="utf-8") as log:
        completed = subprocess.run([sys.executable, "-m", "motion_bulbulation.batch", str(request)],
                                   stdout=log, stderr=subprocess.STDOUT, timeout=context["case_timeout_seconds"], check=False)
    if completed.returncode:
        raise RuntimeError(f"Case worker exited {completed.returncode}; inspect {output / 'worker.log'}")
    return read(output / "worker-result.json")


def _validation(paths: dict, observations: Path, reconstruction: Path, person: Path, output: Path) -> dict:
    from .validation import REVISION as validation_revision, POLICY, export_validation
    sources = {name: digest(Path(paths[name])) for name in ("candidates", "reference_features", "alignment", "protocol")}
    sources.update(observations=digest(observations), reconstruction=digest(reconstruction))
    identity = {"sources": sources, "person": person_model_identity(person), "revision": validation_revision, "policy": POLICY}
    cache = output.with_name("validation-cache.json")
    if cache.exists():
        saved = read(cache)
        if saved["identity"] != identity or digest(output) != saved["output_sha256"]:
            raise ValueError("Validation cache changed; preserve it and use a new run directory")
        return {"cache_hit": True, "artifact": str(output)}
    export_validation(Path(paths["candidates"]), observations, reconstruction, Path(paths["reference_features"]),
                      Path(paths["alignment"]), Path(paths["protocol"]), person, output)
    write(cache, {"identity": identity, "output_sha256": digest(output)})
    return {"cache_hit": False, "artifact": str(output)}


def _diagnostic(context: dict, case: dict, output: Path) -> dict:
    from .reference_adapter import import_reference
    from .features import extract_features
    from .alignment import align_linear
    records = {}
    for role, case_id in (("query", case["case_id"]), ("reference", case["reference_case_id"])):
        movement = import_reference(context["dataset_root"], context["manifest_path"], context["audit_path"], case_id)
        movement.save(output / f"{role}-movement.json")
        records[role] = extract_features(movement)
        records[role].save(output / f"{role}-features.json")
    aligned = align_linear(records["query"], records["reference"], samples=101)
    write(output / "alignment.json", aligned)
    result = {"status": "diagnostic_only", "source_kind": "reference", "case_id": case["case_id"],
              "absolute_ground_truth_error": None, "reference_metrics_ready": False,
              "reason": "Source units, synchronization and anatomical mapping remain unverified. Native geometric angles only; no video accuracy or calibration claim.",
              "alignment": str(output / "alignment.json"), "feature_hashes": {role: semantic_hash(record.to_dict()) for role, record in records.items()}}
    write(output / "summary.json", result)
    return result


def _process_case(context: dict, case: dict, output: Path) -> dict:
    # Imports stay lazy so listing/filtering and failure-isolation tests need no native engine.
    from .pose_adapter import export_pose
    from .opensim_ik import export_fit
    from .corrections import export_candidates
    from .feedback import export_feedback
    from .report import export_report
    result = {"source_kind": "video", "variants": {}, "stages": {}, "timings_s": {}}
    timings, stages, variants = result["timings_s"], result["stages"], result["variants"]
    poses, fits = {}, {}
    for role, case_id in (("query", case["case_id"]), ("reference", case["reference_case_id"])):
        start = time.perf_counter()
        if "frozen_pose_sources" in context:
            from .model_comparison import frozen_pose
            poses[role] = frozen_pose(context["frozen_pose_sources"][case_id])
        else:
            poses[role] = export_pose(context["dataset_root"], context["manifest_path"], case_id,
                                     context["model"], context["pose_cache"])
        timings[f"pose_{role}"] = time.perf_counter() - start
        stages[f"pose_{role}"] = poses[role]
    for role in ("query", "reference"):
        start = time.perf_counter()
        try:
            fits[role] = export_fit(Path(poses[role]["world_record"]), context["person_directory"], context["fit_cache"])
            stages[f"fit_{role}"] = fits[role]
        except Exception as exc:
            stages[f"fit_{role}"] = {"status": "failed", "failure": failure(exc)}
        timings[f"fit_{role}"] = time.perf_counter() - start
    descriptor = {"schema_version": 1, "case_id": case["case_id"], "variants": {}}
    # Separate controlled output directories preserve usable B0 even if B1 fails.
    for variant in ("B0", "B1"):
        start = time.perf_counter()
        try:
            if variant == "B1" and len(fits) != 2:
                raise ValueError("B1 unavailable because query or reference fitting failed")
            directory = output / variant / "comparison"
            kwargs = {} if variant == "B0" else {
                "query_reconstruction_path": Path(fits["query"]["movement_record"]),
                "reference_reconstruction_path": Path(fits["reference"]["movement_record"]),
                "query_person_directory": context["person_directory"], "reference_person_directory": context["person_directory"]}
            export_comparison(Path(poses["query"]["world_record"]), Path(poses["reference"]["world_record"]),
                              context["protocol_path"], directory, variants=(variant,), alignments=("linear",), **kwargs)
            paths = {"query_features": str(directory / f"{variant}-query-features.json"),
                     "reference_features": str(directory / f"{variant}-reference-features.json"),
                     "alignment": str(directory / f"{variant}-linear.json"), "protocol": str(directory / "protocol.json"),
                     "candidates": str(output / variant / "candidates.json"), "feedback": str(output / variant / "feedback" / "feedback.json")}
            alignment = read(Path(paths["alignment"]))
            if alignment["status"] != "ok":
                raise ValueError(f"Alignment unavailable: {alignment.get('failure')}")
            export_candidates(Path(paths["query_features"]), Path(paths["reference_features"]), Path(paths["alignment"]),
                              Path(paths["protocol"]), Path(paths["candidates"]))
            export_feedback(Path(paths["candidates"]), Path(paths["feedback"]).parent, variant)
            descriptor["variants"][variant] = paths
            feedback = read(Path(paths["feedback"]))
            variants[variant] = {"status": "complete", "feedback_statuses": dict(Counter(r["status"] for r in feedback["records"])),
                                 "suggestion_count": feedback["suggestion_count"], "candidates_sha256": digest(Path(paths["candidates"]))}
        except Exception as exc:
            variants[variant] = {"status": "failed", "failure": failure(exc)}
        timings[variant] = time.perf_counter() - start
    start = time.perf_counter()
    try:
        if "B1" not in descriptor["variants"]:
            raise ValueError("B2 unavailable because unchanged B1 candidates are unavailable")
        paths = {**descriptor["variants"]["B1"], "validation": str(output / "B2" / "validation.json"),
                 "feedback": str(output / "B2" / "feedback" / "feedback.json")}
        stages["validation"] = _validation(paths, Path(poses["query"]["world_record"]), Path(fits["query"]["movement_record"]),
                                            context["person_directory"], Path(paths["validation"]))
        export_feedback(Path(paths["candidates"]), Path(paths["feedback"]).parent, "B2", Path(paths["validation"]))
        feedback = read(Path(paths["feedback"]))
        variants["B2"] = {"status": "complete", "feedback_statuses": dict(Counter(r["status"] for r in feedback["records"])),
                          "suggestion_count": feedback["suggestion_count"], "candidates_sha256": digest(Path(paths["candidates"]))}
        descriptor["variants"]["B2"] = paths
    except Exception as exc:
        variants["B2"] = {"status": "failed", "failure": failure(exc)}
    timings["B2"] = time.perf_counter() - start
    start = time.perf_counter()
    if descriptor["variants"]:
        try:
            descriptor_path = output / "report-input.json"
            write(descriptor_path, descriptor)
            result["report"] = export_report(context["dataset_root"], context["manifest_path"], descriptor_path, output / "report")
            result["report_directory"] = str(output / "report")
        except Exception as exc:
            result["report_failure"] = failure(exc)
    timings["report"] = time.perf_counter() - start
    result["status"] = "complete" if all(v["status"] == "complete" for v in variants.values()) and "report" in result else "partial" if descriptor["variants"] else "failed"
    return result


def _index(output: Path, summary: dict) -> None:
    write(output / "summary.json", summary)
    for lang, title, notice in (("en", "Development batch", "Video outcomes and reference-only diagnostics are separate. Missing results are not evidence of correct movement."),
                                ("pl", "Seria rozwojowa", "Wyniki analizy wideo i diagnostyka danych referencyjnych są rozdzielone. Brak wyniku nie dowodzi poprawności ruchu.")):
        rows = []
        for item in summary["outcomes"]:
            case = escape(item["case_id"])
            if item.get("report_directory"):
                relative = Path(item["report_directory"]).relative_to(output).as_posix()
                case = f'<a href="{escape(relative)}/report.{lang}.html">{case}</a>'
            states = " / ".join(f'{v}: {escape(str(item.get("variants", {}).get(v, {}).get("status", "not_requested")))}' for v in ("B0", "B1", "B2"))
            details = escape(json.dumps(item.get("failure", item.get("exclusion_reasons", [])), ensure_ascii=False))
            evidence = f'<a href="cases/{escape(item["case_id"])}/outcome.json">JSON</a>'
            rows.append(f'<tr><td>{case}</td><td>{escape(item["role"])}</td><td>{escape(item["status"])}</td><td>{states}</td><td>{details} {evidence}</td></tr>')
        labels = ("Configuration", "Case", "Role", "Status", "Evidence") if lang == "en" else ("Konfiguracja", "Próba", "Rola", "Stan", "Dowody")
        html = f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><title>{title}</title><style>body{{font:15px system-ui;margin:30px;color:#173848}}table{{border-collapse:collapse}}td,th{{padding:9px;border-bottom:1px solid #ccd;text-align:left}}a{{color:#006b8f}}</style><h1>{title}</h1><p>{notice}</p><p><a href="index.en.html">English</a> | <a href="index.pl.html">Polski</a> | <a href="summary.json">JSON</a> | <a href="batch-config.json">{labels[0]}</a></p><p>{escape(str(summary["counts"]))}</p><table><tr><th>{labels[1]}</th><th>{labels[2]}</th><th>{labels[3]}</th><th>B0 / B1 / B2</th><th>{labels[4]}</th></tr>{"".join(rows)}</table></html>'
        (output / f"index.{lang}.html").write_text(html, encoding="utf-8")


def run_batch(dataset_root: Path, manifest_path: Path, protocol_path: Path, person_directory: Path,
              output: Path, *, partition: str, model: Path, pose_cache: Path, fit_cache: Path, audit_path: Path) -> dict:
    """Run all cases in an explicit partition; S2.19 only authorizes development."""
    if partition != "development":
        raise ValueError("This development runner does not read held-out targets; reserve final evaluation for S2.26")
    paths = {name: path.resolve() for name, path in locals().copy().items() if isinstance(path, Path)}
    output = paths["output"]
    if "papers" in (p.lower() for path in paths.values() for p in path.parts) or output.is_relative_to(paths["dataset_root"]):
        raise ValueError("Batch paths must exclude papers and output must be outside the dataset")
    manifest, protocol = load_manifest(manifest_path), load_protocol(protocol_path)
    identity = person_model_identity(person_directory)
    cases = [case for case in manifest["cases"] if case["partition"] == partition]
    if not cases:
        raise ValueError("Requested partition has no cases")
    for case in cases:
        if case["scored"]:
            reference = get_case(manifest, case["reference_case_id"])
            if reference["partition"] != partition or case["person_id"] != identity["person_id"] or reference["person_id"] != identity["person_id"]:
                raise ValueError("Selected case/reference does not match partition and fixed person model")
    config = {"schema_version": 1, "revision": REVISION, "partition": partition, "manifest_sha256": manifest["semantic_sha256"],
              "protocol_sha256": protocol["semantic_sha256"], "model_sha256": digest(model), "person_model": identity,
              "primary_alignment": "linear", "samples": 101, "variants": ["B0", "B1", "B2"],
              "paths": {name: str(path) for name, path in paths.items()}, "case_ids": [case["case_id"] for case in cases],
              "held_out_targets_read": False}
    config_path = output / "batch-config.json"
    previous = read(config_path) if config_path.exists() else None
    config["timeout"] = _budget(paths["pose_cache"], config["model_sha256"], cases, previous.get("timeout") if previous else None)
    config["semantic_sha256"] = semantic_hash({key: value for key, value in config.items() if key != "semantic_sha256"})
    if config_path.exists() and read(config_path) != config:
        raise ValueError("Frozen batch configuration changed; use a new experiment directory")
    write(config_path, config)
    if (output / "summary.json").exists():
        history = output / "history"
        write(history / f"summary-{len(list(history.glob('summary-*.json'))) + 1:03d}.json", read(output / "summary.json"))
    context = {**paths, "partition": partition, "case_timeout_seconds": config["timeout"]["case_timeout_seconds"]}
    start = time.perf_counter()
    summary = {"schema_version": 1, "configuration": config, "outcomes": [], "reference_input_diagnostics": [],
               "absolute_ground_truth_error": None, "metric_unavailability": "Unverified source units, synchronization and anatomical mapping", "counts": {}}
    for case in cases:
        case_start = time.perf_counter()
        outcome = {"case_id": case["case_id"], "role": case["role"], "partition": partition,
                   "source_kind": "video" if case["scored"] else "manifest_metadata",
                   "reference_case_id": case["reference_case_id"], "video_sha256": case["video_sha256"], "exclusion_reasons": case["exclusion_reasons"]}
        directory = output / "cases" / case["case_id"]
        if not case["scored"]:
            outcome["status"] = "excluded" if case["exclusion_reasons"] else "reference_metadata"
        else:
            try:
                outcome.update(_execute_case(context, case, directory))
            except Exception as exc:
                outcome.update(status="failed", failure=failure(exc), variants={v: {"status": "failed", "reason": "case_pipeline_failed"} for v in ("B0", "B1", "B2")})
            try:
                diagnostic = _diagnostic(context, case, output / "reference-diagnostic" / case["case_id"])
            except Exception as exc:
                diagnostic = {"case_id": case["case_id"], "status": "failed", "source_kind": "reference", "failure": failure(exc)}
            summary["reference_input_diagnostics"].append(diagnostic)
        outcome["elapsed_seconds"] = time.perf_counter() - case_start
        write(directory / "outcome.json", outcome)
        summary["outcomes"].append(outcome)
        summary["counts"] = dict(Counter(item["status"] for item in summary["outcomes"]))
        summary["elapsed_seconds"] = time.perf_counter() - start
        summary["finished"] = len(summary["outcomes"]) == len(cases)
        _index(output, summary)
    return summary


if __name__ == "__main__":
    request = Path(sys.argv[1]).resolve()
    payload = read(request)
    path_keys = {"dataset_root", "manifest_path", "protocol_path", "person_directory", "output", "model", "pose_cache", "fit_cache", "audit_path"}
    context = {key: Path(value) if key in path_keys else value for key, value in payload["context"].items()}
    write(request.parent / "worker-result.json", _process_case(context, payload["case"], request.parent))
