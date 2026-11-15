"""Export the S5 architecture walkthrough from the frozen S4 video cases."""

import argparse
import json
from pathlib import Path
import shutil

from .coaching import cue_lines, feedback_path, localized, save_feedback
from .config import load_config
from .experiment_manifest import semantic_hash
from .s3_protocol import read_json, write_json
from .viewer import digest, export_s3_viewer, read_s3_run, safe_path

DEMO_REVISION = "motion-lab-s5-3"


def collect_demo_outcomes(demo, protocol_sha256):
    """Join recorded variants only when they share the frozen comparison protocol."""
    gathered, sources = {}, []
    for group in demo["runs"]:
        directory = Path(group["directory"]).resolve()
        summary, protocol_path = read_s3_run(directory)
        if (summary["protocol_sha256"] != protocol_sha256
                or digest(protocol_path) != group["protocol_sha256"]
                or digest(directory / "summary.json") != group["summary_sha256"]):
            raise ValueError(f"Frozen demo source changed: {directory}")
        sources.append(directory)
        for condition in group["conditions"]:
            case_id, variant = condition["case"], condition["variant"]
            matches = [row for row in summary["cases"] if row["case_id"] == case_id and
                       "-".join(row[key] for key in ("route", "model", "method")) == variant]
            if len(matches) != 1 or (case_id, variant) in gathered:
                raise ValueError(f"Demo condition is missing or duplicated: {case_id}/{variant}")
            outcome = matches[0]
            if condition["records"] != {key: outcome["checksums"][path]
                                        for key, path in outcome["artifacts"].items()}:
                raise ValueError(f"Frozen case evidence changed: {case_id}/{variant}")
            for path in outcome["artifacts"].values():
                safe_path(path, (directory,))
            gathered[case_id, variant] = outcome
    if {case for case, _ in gathered} != set(demo["cases"]):
        raise ValueError("Demo case metadata and recorded conditions differ")
    for case_id, presentation in demo["cases"].items():
        if (case_id, presentation["preferred_variant"]) not in gathered:
            raise ValueError(f"Demo default variant is missing: {case_id}")
    return [row for case in demo["cases"] for (case_id, _), row in gathered.items() if case_id == case], sources


def stabilized_run_groups(directories, cases):
    """Pin regenerated analyses before export and keep the prior demo separate."""
    groups = []
    for directory in directories:
        directory = Path(directory).resolve()
        summary, protocol = read_s3_run(directory)
        if "stabilization" not in read_json(protocol) or summary["analytical_stages"] == ["alignment"]:
            raise ValueError("The stabilized demo requires completed analyses from the stabilized protocol")
        conditions = [{
            "case": outcome["case_id"],
            "variant": "-".join(outcome[key] for key in ("route", "model", "method")),
            "records": {name: outcome["checksums"][path] for name, path in outcome["artifacts"].items()},
        } for outcome in summary["cases"] if outcome["case_id"] in cases]
        if not conditions:
            raise ValueError(f"No demo cases in {directory}")
        groups.append({"directory": str(directory), "protocol_sha256": digest(protocol),
                       "summary_sha256": digest(directory / "summary.json"), "conditions": conditions})
    return groups


def descriptive_result(coaching):
    """Produce a bilingual, standalone message independent of any animation."""
    episode = next(iter(coaching["episodes"]), None)
    text = coaching["text"]
    cue, reason = None, None
    status = coaching["status"]
    if episode:
        side, phase = (episode[key] for key in ("side", "phase"))
        pl_side = "lewe" if side == "left" else "prawe"
        comparison = episode["measurements"]["recording_deg"] - episode["measurements"]["reference_deg"]
        if not episode["measurements"]["closer"] or abs(comparison) <= 1e-9:
            status = "insufficient_improvement"
            text = localized((
                "Sprawdzona zmiana poprawiła łączny wynik modelu, ale nie zbliżyła średniego zgięcia kolana do wzorca. Brak wskazówki.",
                "The tested change improved the overall model score but did not bring average knee bend closer to the reference. No cue was issued.",
            ))
            episode = None
        else:
            cue_pl, cue_en = cue_lines(episode)
            compared_pl = "bardziej" if comparison > 0 else "mniej"
            compared_en = "more" if comparison > 0 else "less"
            phase_pl = "w tym fragmencie" if phase else "w ocenionym fragmencie powtórzenia"
            phase_en = "in this part of the squat" if phase else "in the part of the repetition assessed"
            cue = localized((cue_pl, cue_en))
            reason = localized((
                f"Model oszacował, że {phase_pl} {pl_side} kolano było zgięte {compared_pl} niż we wzorcu.",
                f"The model estimated your {side} knee was bent {compared_en} than in the reference {phase_en}.",
            ))
            text = {lang: f"{cue[lang]} {reason[lang]}" for lang in cue}
    return {
        "schema_version": 1, "revision": DEMO_REVISION, "case_id": coaching["case_id"],
        "reference_case_id": coaching["reference_case_id"], "variant": coaching["variant"],
        "status": status, "text": text, "cue": cue, "reason": reason,
        "episode_id": episode["episode_id"] if episode else None,
        "proposal_id": episode["proposal_id"] if episode else None,
        "coaching_sha256": semantic_hash(coaching),
    }


def model_animation(result, coaching, variant):
    """Use only scene frames reproduced by the same OpenSim model during export."""
    if result["status"] != "selected":
        return None
    episode = next(e for e in coaching["episodes"] if e["episode_id"] == result["episode_id"])
    frame_indices = episode["interval"]["frames"]
    scene = variant["scenes"].get("query", {})
    original = scene.get("frames", {})
    corrected = scene.get("corrections", {}).get(result["episode_id"], {}).get(result["proposal_id"], {})
    names = variant["records"]["interpretation-query"]["payload"]["joint_names"]
    if not all(str(frame) in original and str(frame) in corrected for frame in frame_indices):
        return None
    return {
        "kind": "evaluated_model_replay", "episode_id": result["episode_id"],
        "proposal_id": result["proposal_id"], "side": episode["side"], "joint_names": names,
        "frame_indices": frame_indices, "query_elapsed_start_s": episode["interval"]["query_elapsed_s"][0],
        "model_sha256": scene["scaled_model_sha256"], "units": scene["units"],
    }


def prepare_diffusion_replay(demo, output):
    """Export the independent upstream test video when its local copy is available."""
    report = demo.get("diffusion")
    if report is None:
        return None
    metadata = {**report["official_demo"]}
    root = Path(demo["diffusion_directory"])
    expected = metadata.pop("video_sha256")
    source = (root / metadata.pop("video_path")).resolve()
    if not source.is_relative_to(root) or "papers" in map(str.lower, source.parts):
        raise ValueError("Diffusion video is outside the local experiment directory")
    if source.is_file():
        if digest(source) != expected:
            raise ValueError("The recorded DNO demo video checksum differs")
        name = Path("media") / (expected + ".mp4")
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.is_file() or digest(target) != expected:
            shutil.copyfile(source, target)
        metadata["video_url"] = name.as_posix()
    return {"model": report["model"], "source": report["source"], "official_demo": metadata}


def diffusion_outcome(report, result, variant):
    if result["status"] != "selected":
        return {"status": "no_cue"}
    files = variant["evidence"]
    key = "-".join(result["variant"][field] for field in ("route", "model", "method"))
    for check in report["checks"]:
        if (check["case_id"] == result["case_id"] and check["variant"] == key
                and check["proposal_id"] == result["proposal_id"]
                and check["proposals_sha256"] == files.get("proposals", {}).get("sha256")
                and check["interpretation_sha256"] == files.get("interpretation-query", {}).get("sha256")):
            return check
    return {"status": "not_validated"}


def prepare_demo_variant(demo, variant, outcome, evidence):
    coaching = variant["coaching"]
    result = descriptive_result(coaching)
    if "diffusion" in demo:
        result["diffusion"] = diffusion_outcome(demo["diffusion"], result, variant)
    variant["result"] = result
    variant["model_animation"] = model_animation(result, coaching, variant)
    path = feedback_path(demo["results_directory"], outcome)
    if path.resolve().parent.parent != Path(demo["results_directory"]):
        raise ValueError("Unexpected descriptive result destination")
    write_json(path, result)
    _, link = evidence.read(path)
    variant["evidence"]["result"] = link

    # All candidate frames and native diagnostics remain downloadable at the evidence URL.
    proposals = variant["records"].get("proposals")
    if proposals:
        episodes = []
        for episode in proposals["payload"]["episodes"]:
            alternatives = [
                alternate if alternate["alternative_id"] == episode["selected_alternative_id"] else
                {key: value for key, value in alternate.items() if key != "frames"}
                for alternate in episode["alternatives"]
            ]
            episodes.append({**episode, "alternatives": alternatives})
        variant["records"]["proposals"] = {
            **proposals, "payload": {**proposals["payload"], "episodes": episodes}
        }


def main(argv=None):
    parser = argparse.ArgumentParser(prog="motion-bulbulation build-demo", description=__doc__)
    parser.add_argument("--demo", type=Path, default=Path("configs/s5/demo.json"))
    parser.add_argument("--config", type=Path, default=Path("configs/poc.toml"))
    parser.add_argument("--manifest", type=Path, default=Path("data/poc/manifest.json"))
    parser.add_argument("--coaching-dir", type=Path)
    parser.add_argument("--results-dir", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("data/poc/motion-lab"))
    parser.add_argument("--diffusion-dir", type=Path, default=Path("data/poc/runs/s5/dno"),
                        help="Local directory for the optional verified DNO demo video")
    parser.add_argument("--stabilized-run", type=Path, action="append", help="Include a finished stabilized run instead of the archived S3 runs")
    args = parser.parse_args(argv)
    try:
        demo = read_json(args.demo)
        baseline = read_json(Path(demo["baseline"]))
        if demo.get("schema_version") != 1 or baseline.get("schema_version") != 1:
            raise ValueError("Unsupported demonstration or baseline configuration")
        demo["runs"] = baseline["runs"]
        if args.stabilized_run:
            demo["title"] = "Przysiad · stabilizacja i wyrównanie faz"
            demo["runs"] = stabilized_run_groups(args.stabilized_run, demo["cases"])
            for case in demo["cases"].values():
                case.update(preferred_variant="P1-K1-phase-dtw", phase_replay=True)
        if args.coaching_dir is None:
            args.coaching_dir = Path("data/poc/runs/s4/stabilized" if args.stabilized_run else "data/poc/runs/s4")
        if args.results_dir is None:
            args.results_dir = Path("data/poc/runs/s5/stabilized-results" if args.stabilized_run
                                    else "data/poc/runs/s5/results")
        demo["clips"] = baseline["clips"]
        demo["revision"] = DEMO_REVISION
        if "diffusion_report" in demo:
            report = read_json(Path(demo.pop("diffusion_report")))
            if report.get("schema_version") != 1:
                raise ValueError("Unsupported diffusion experiment report")
            demo["diffusion"] = report
            demo["diffusion_directory"] = str(args.diffusion_dir.resolve())
        demo["results_directory"] = str(args.results_dir.resolve())
        config = load_config(args.config, args.output_dir)
        primary = Path(demo["runs"][0]["directory"])
        summary, _ = read_s3_run(primary.resolve())
        # Verify the entire source set before touching generated products.
        collect_demo_outcomes(demo, summary["protocol_sha256"])
        for group in demo["runs"]:
            cases = sorted({condition["case"] for condition in group["conditions"]})
            save_feedback(group["directory"], args.coaching_dir, cases)
        exported = export_s3_viewer(config.dataset_root, args.manifest, primary, args.output_dir,
                                    coaching_directory=args.coaching_dir, demo=demo)
        print(json.dumps(exported, ensure_ascii=False))
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        parser.exit(2, f"{exc}\n")
    return 0
