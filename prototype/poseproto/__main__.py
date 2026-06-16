"""python -m poseproto demo | calibrate | run | import-motionbert"""
import argparse
from dataclasses import asdict
import csv
import hashlib
import json
from pathlib import Path
import platform
import re

import numpy as np
import scipy

from . import __version__
from .data import Sequence, load_sequence, save_sequence
from .correction import Config
from .uncertainty import WeightCalibration, AngleCalibration
from .pipeline import METHODS, process, fit_calibration, explain
from .evaluation import evaluate, evaluate_uncertainty


def write_json(path,value):
    Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()


def fresh(path):
    path = Path(path)
    if path.exists() and any(path.iterdir()):
        raise ValueError(f"Output directory is not empty: {path}; choose a new directory")
    path.mkdir(parents=True,exist_ok=True)
    return path


def load_many(paths):
    return [load_sequence(path) for path in paths]


def aggregate_rows(rows):
    fields = ("knee_mae_deg","sn_mpjpe","rom_absolute_error_deg","asymmetry_mae_deg","knee_prediction_coverage")
    per_subject, overall = {},{}
    for method in METHODS:
        selected = [r for r in rows if r["method"]==method]
        participants = {}
        for subject in sorted({r["subject_id"] for r in selected}):
            group = [r for r in selected if r["subject_id"]==subject]
            participants[subject] = {k: float(np.mean(values)) if (values := [r[k] for r in group if r.get(k) is not None]) else None for k in fields}
        per_subject[method] = participants
        overall[method] = {k: float(np.mean(values)) if (values := [v[k] for v in participants.values() if v[k] is not None]) else None for k in fields}
    return per_subject,overall


def run_batch(paths,bundle,out,explanations=False,animation=False):
    from .report import plot_sequence, animate, write_report
    config = Config(**bundle["config"]).validate()
    weights = WeightCalibration(**bundle["weights"])
    calibrators = {m:AngleCalibration(**bundle["angles"][m]) for m in METHODS}
    calibration_subjects = set(weights.subjects)
    for cal in calibrators.values():
        calibration_subjects.update(cal.subjects)
    sequences = load_many(paths)
    if not sequences:
        raise ValueError("No input sequences")
    identifiers = [s.metadata["sequence_id"] for s in sequences]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("sequence_id must be unique across inputs")
    for sequence in sequences:
        if sequence.metadata["subject_id"] in calibration_subjects:
            raise ValueError("Evaluation participant appears in calibration; refusing leakage")
        if sequence.metadata["split"] not in ("test","inference"):
            raise ValueError("run expects split=test or inference")
        if not re.fullmatch(r"[A-Za-z0-9_-]+",sequence.metadata["sequence_id"]):
            raise ValueError("sequence_id must contain only letters, digits, underscore or hyphen")
        if bool(sequence.metadata.get("synthetic",False)) != bool(bundle["synthetic"]):
            raise ValueError("Synthetic/real calibration mismatch; fit calibration on appropriate data")
    out = fresh(out)
    write_json(out/"calibration.json",bundle)
    write_json(out/"manifest.json",{
        "prototype_version":__version__,"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__,
        "config":asdict(config),"inputs":[{"path":str(Path(p).resolve()),"sha256":sha256(p)} for p in paths],
        "code_hashes":{p.name:sha256(p) for p in sorted(Path(__file__).parent.glob("*.py"))},
        "calibration_sha256":sha256(out/"calibration.json"),
        "selection":"Fixed demo settings; no test-driven tuning", "synthetic":bundle["synthetic"]})
    rows, uncertainty = [],{}
    for sequence in sequences:
        identifier = sequence.metadata["sequence_id"]
        folder = out/identifier
        folder.mkdir()
        result = process(sequence,config,weights)
        arrays = {"original":sequence.positions,"prepared":result["prepared"],"confidence":result["confidence"],
                  "imputed":result["imputed"],"timestamps":sequence.timestamps,
                  "metadata_json":np.array(json.dumps(sequence.metadata)),**result["outputs"]}
        arrays.update({f"{m}_accepted":result["accepted"][m] for m in METHODS})
        np.savez_compressed(folder/"poses.npz",**arrays)
        write_json(folder/"diagnostics.json",result["diagnostics"])
        intervals, uncertainty[identifier] = {},{}
        for method in METHODS:
            positions, accepted = result["outputs"][method],result["accepted"][method]
            metrics = evaluate(sequence,result["prepared"],positions) or {}
            rows.append({"subject_id":sequence.metadata["subject_id"],"sequence_id":identifier,"method":method,
                         **metrics,"fallback_frames":result["diagnostics"][method].get("fallback_frames",0)})
            low,high,retained = calibrators[method].intervals(positions,result["confidence"],accepted)
            intervals.update({f"{method}_low":low,f"{method}_high":high,f"{method}_retained":retained})
            uncertainty[identifier][method] = evaluate_uncertainty(sequence,positions,result["confidence"],accepted,calibrators[method])
        np.savez_compressed(folder/"intervals.npz",**intervals)
        plot_sequence(sequence,result,(intervals["adaptive_low"],intervals["adaptive_high"]),folder/"comparison.png")
        if explanations:
            records,intervention_arrays = explain(sequence,result,config,weights)
            write_json(folder/"explanations.json",records)
            from .evidence import reference_audit
            write_json(folder/"correction_reference_audit.json",reference_audit(sequence,result))
            lines = ['# Wyjaśnienia korekty', '', 'To opis zachowania solvera, nie ocena poprawności ćwiczenia.', '']
            for record in records['constraints']:
                evidence = record['local_evidence']
                lines += [f"## {record['constraint']}", '', str(evidence['counts_joint_frames']), '']
                # JSON retains all events; Markdown shows the largest supported/ambiguous changes.
                events = sorted((e for e in evidence['events'] if e['status']!='no_effect'),
                                key=lambda e:e['peak_influence_shank'] or 0,reverse=True)
                lines += [f"- {e['message']} Wpływ: {e['peak_influence_shank']} długości podudzia." for e in events[:12]]
                lines += ['', 'Pełny zapis: [explanations.json](explanations.json).', '']
            (folder/'explanations.md').write_text('\n'.join(lines),encoding='utf-8')
            np.savez_compressed(folder/"interventions.npz",**intervention_arrays)
        if animation and identifier == identifiers[0]:
            animate(sequence,result,folder/"stickman.gif")
        print(f"Processed {identifier}; adaptive fallback frames: {result['diagnostics']['adaptive']['fallback_frames']}",flush=True)
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with (out/"metrics.csv").open("w",encoding="utf-8",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    participants,aggregate = aggregate_rows(rows)
    write_json(out/"summary.json",{"by_participant":participants,"aggregate":aggregate,"uncertainty":uncertainty})
    write_report(out,rows,aggregate,bundle["synthetic"],identifiers)
    print(f"Report: {(out/'report.md').resolve()}",flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command",required=True)
    demo = sub.add_parser("demo",help="generate disjoint synthetic calibration/test data and run the prototype")
    demo.add_argument("--out",default="outputs/demo")
    demo.add_argument("--seed",type=int,default=20261003)
    demo.add_argument("--animate",action="store_true")
    cal = sub.add_parser("calibrate",help="fit only on explicitly separated calibration participants")
    cal.add_argument("--cal-weight",nargs="+",required=True)
    cal.add_argument("--cal-output",nargs="+",required=True)
    cal.add_argument("--out",required=True)
    cal.add_argument("--config",help="JSON object of Config fields; default demo settings otherwise")
    run = sub.add_parser("run",help="process NPZ sequences using a frozen calibration bundle")
    run.add_argument("--input",nargs="+",required=True)
    run.add_argument("--calibration",required=True)
    run.add_argument("--out",required=True)
    run.add_argument("--explain",action="store_true")
    run.add_argument("--animate",action="store_true")
    imp = sub.add_parser("import-motionbert",help="package aligned arrays; no RGB inference, mapping or invented timestamps")
    for name in ("positions","confidence","timestamps","metadata","out"):
        imp.add_argument("--"+name,required=True)
    imp.add_argument("--reference")
    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            from .synthetic import squat
            root = fresh(args.out)
            data = root/"data"
            data.mkdir()
            sequence_specs = [("synthetic_cal_w","cal_weight"),("synthetic_cal_o","cal_output"),
                              ("synthetic_test_1","test"),("synthetic_test_2","test")]
            paths = []
            for i,(subject,split) in enumerate(sequence_specs):
                path = data/f"{subject}.npz"
                save_sequence(path,squat(subject,split,args.seed+i,missing=i==3))
                paths.append(path)
            bundle = fit_calibration(load_many(paths[:1]),load_many(paths[1:2]),Config())
            bundle["input_hashes"] = {str(p.resolve()):sha256(p) for p in paths[:2]}
            bundle["demo_seed"] = args.seed
            run_batch(paths[2:],bundle,root/"results",explanations=True,animation=args.animate)
        elif args.command == "calibrate":
            destination = Path(args.out)
            if destination.exists():
                raise ValueError("Calibration output already exists; choose a new file")
            config = Config(**json.loads(Path(args.config).read_text(encoding="utf-8"))) if args.config else Config()
            bundle = fit_calibration(load_many(args.cal_weight),load_many(args.cal_output),config.validate())
            bundle["input_hashes"] = {str(Path(p).resolve()):sha256(p) for p in args.cal_weight+args.cal_output}
            destination.parent.mkdir(parents=True,exist_ok=True)
            write_json(destination,bundle)
            print(f"Saved calibration: {destination.resolve()}")
        elif args.command == "run":
            bundle = json.loads(Path(args.calibration).read_text(encoding="utf-8"))
            if bundle.get("schema_version") != 1:
                raise ValueError("Unsupported calibration schema")
            run_batch(args.input,bundle,args.out,args.explain,args.animate)
        else:
            destination = Path(args.out)
            if destination.suffix != ".npz" or destination.exists():
                raise ValueError("Use a new output path ending in .npz")
            metadata = json.loads(Path(args.metadata).read_text(encoding="utf-8"))
            sequence = Sequence(np.load(args.positions,allow_pickle=False),np.load(args.confidence,allow_pickle=False),
                                np.load(args.timestamps,allow_pickle=False),metadata,
                                np.load(args.reference,allow_pickle=False) if args.reference else None).validate()
            destination.parent.mkdir(parents=True,exist_ok=True)
            save_sequence(destination,sequence)
            print(f"Saved sequence: {destination.resolve()}")
    except (ValueError,KeyError,OSError) as error:
        parser.exit(2,f"Error: {error}\n")


if __name__ == "__main__":
    main()
