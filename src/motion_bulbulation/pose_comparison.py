"""Frozen E1 development evaluation of complete pose routes, never primary GT accuracy."""

from collections import Counter, defaultdict
from copy import deepcopy
import html
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

import numpy as np

from .experiment_manifest import semantic_hash
from .features import extract_features
from .movement import MovementRecord
from .p2_adapter import ADAPTER_REVISION as P2_REVISION, DEFAULT_OPTIONS as P2_OPTIONS
from .p2_adapter import write_json
from .p2_smoke import ASSETS, sha256
from .pose_adapter import ADAPTER_REVISION as P1_REVISION, DEFAULT_OPTIONS as P1_OPTIONS
from .pose_smoke import MODEL_SHA256
from .reference_adapter import import_reference
from .video_reader import load_manifest

JOINTS = ("left_hip", "left_knee", "left_ankle", "right_hip", "right_knee", "right_ankle", "left_shoulder", "right_shoulder")
RULES = {"revision": "e1-development-1", "partition": "development", "participant": 4,
         "score_roles": ["query"], "infer_roles": ["query", "reference"],
         "joint_names": list(JOINTS), "feature_names": ["left_knee_flexion", "right_knee_flexion"],
         "indexing": "same original zero-based inclusive indices; no time shift or resampling",
         "image_agreement": "P1 normalized xy multiplied by original width,height; P2 native pixels; identical pair mask; Euclidean distance/image diagonal",
         "angle_diagnostic": "same three-way P1/P2/native-reference knee mask; mean absolute differences in degrees; native reference indexing and anatomy provisional",
         "shape_diagnostic": "per-frame proper similarity (translation, positive uniform scale, det(rotation)=+1), at least six common joints including both hip/knee/ankle chains, rank>=2; Euclidean residual/reference mean of four thigh/shank lengths; evaluation-only target alignment",
         "aggregation": "mean of available view-case means per performance, then mean across performances; report valid observation and performance counts; one participant only",
         "primary_gt_accuracy": "unavailable: synchronization, source units and anatomical correspondence unverified",
         "reference_image_accuracy": "unavailable: projection unverified, including Camera18 orientation",
         "route_identity": {"P1": {"revision": P1_REVISION, "options": P1_OPTIONS, "model_sha256": MODEL_SHA256, "device": "CPU"},
                            "P2": {"revision": P2_REVISION, "options": P2_OPTIONS, "assets": {k:v[2] for k,v in ASSETS.items()}, "device": "CUDA"}},
         "use": "descriptive diagnostics only; no threshold tuning, model selection or downstream fitting change"}


def freeze_protocol(manifest: dict, output: Path) -> dict:
    cases = [case for case in manifest["cases"] if case["partition"] == "development"]
    if not cases or any(case["person_id"] != 4 for case in cases):
        raise ValueError("E1 permits only participant 4 development cases")
    protocol = {"rules": deepcopy(RULES), "manifest_sha256": manifest["semantic_sha256"],
                "cases": [{k:c[k] for k in ("case_id","performance_id","role","scored","camera","person_id")} for c in cases]}
    protocol["semantic_sha256"] = semantic_hash(protocol)
    path = output / "protocol.json"
    if path.exists() and json.loads(path.read_text(encoding="utf-8")) != protocol:
        raise ValueError("Existing E1 protocol differs; use a new output directory")
    output.mkdir(parents=True, exist_ok=True)
    write_json(path, protocol)
    return protocol


def aligned_records(records: list[MovementRecord]) -> None:
    for record in records:
        record.validate()
        if not np.array_equal(record.frame_indices, records[0].frame_indices) or not np.array_equal(record.timestamps_s, records[0].timestamps_s):
            raise ValueError("E1 requires identical original frames and timestamps")


def select_joints(record: MovementRecord) -> tuple[np.ndarray, np.ndarray]:
    indices = [record.joint_index(name) for name in JOINTS]
    return record.positions[:, indices], record.valid[:, indices]


def statistics(values: np.ndarray, valid: np.ndarray) -> dict:
    values, valid = np.asarray(values, dtype=float), np.asarray(valid, dtype=bool)
    if values.shape != valid.shape or not np.isfinite(values[valid]).all():
        raise ValueError("Metric mask must identify finite matching observations")
    count, total = int(valid.sum()), valid.size
    nullable = values.astype(object)
    nullable[~valid] = None
    return {"available": count > 0, "mean": float(np.mean(values[valid])) if count else None,
            "count": count, "denominator": total, "withheld": total-count,
            "values": nullable.tolist(), "mask": valid.tolist(),
            "reason": None if count else "no_common_valid_observations"}


def image_agreement(p1: MovementRecord, p2: MovementRecord, image_size_hw) -> dict:
    aligned_records([p1,p2])
    if p1.units != "normalized" or p2.units != "px" or any(r.coordinate_frame["name"] != "image" for r in (p1,p2)):
        raise ValueError("Image agreement requires native P1 normalized and P2 pixel records")
    a, va = select_joints(p1)
    b, vb = select_joints(p2)
    height, width = image_size_hw
    if min(height,width) <= 0:
        raise ValueError("Invalid original image size")
    distance = np.linalg.norm(a * [width,height] - b, axis=2)
    mask = va & vb
    return {"kind": "cross_route_agreement_not_accuracy", "pixel_distance": statistics(distance,mask),
            "image_diagonal_fraction": statistics(distance/np.hypot(width,height),mask),
            "joint_names": list(JOINTS), "image_size_hw": list(image_size_hw)}


def angle_comparison(p1: MovementRecord, p2: MovementRecord, reference: MovementRecord) -> dict:
    aligned_records([p1,p2,reference])
    a,b,r = [extract_features(record) for record in (p1,p2,reference)]
    valid = a.valid[:,:2] & b.valid[:,:2] & r.valid[:,:2]
    return {"kind": "provisional_index_and_anatomy_assumptions", "feature_names": RULES["feature_names"],
            "common_mask": valid.tolist(), "p1_p2_agreement_deg": statistics(np.abs(a.values[:,:2]-b.values[:,:2]),valid),
            "p1_reference_diagnostic_deg": statistics(np.abs(a.values[:,:2]-r.values[:,:2]),valid),
            "p2_reference_diagnostic_deg": statistics(np.abs(b.values[:,:2]-r.values[:,:2]),valid)}


def proper_similarity(source: np.ndarray, target: np.ndarray) -> tuple[np.ndarray, dict]:
    """Least-squares evaluation transform. Never used for inference or body calibration."""
    source, target = np.asarray(source,dtype=float), np.asarray(target,dtype=float)
    if source.shape != target.shape or source.ndim != 2 or source.shape[1] != 3 or len(source) < 6 or not np.isfinite(source).all() or not np.isfinite(target).all():
        raise ValueError("Similarity needs six or more finite corresponding 3D points")
    a,b = source-source.mean(axis=0), target-target.mean(axis=0)
    if min(np.linalg.matrix_rank(a),np.linalg.matrix_rank(b)) < 2:
        raise ValueError("Degenerate similarity geometry")
    u,s,vt = np.linalg.svd(a.T @ b)
    correction = np.ones(3)
    correction[-1] = 1 if np.linalg.det(u @ vt) >= 0 else -1
    rotation = u @ np.diag(correction) @ vt
    scale = float(np.sum(s*correction)/np.sum(a*a))
    if scale <= 0:
        raise ValueError("Nonpositive similarity scale")
    translation = target.mean(axis=0)-scale*(source.mean(axis=0)@rotation)
    return scale*(source@rotation)+translation, {"scale":scale,"rotation":rotation.tolist(),"translation":translation.tolist(),"reflection_allowed":False}


def shape_comparison(p1: MovementRecord, p2: MovementRecord, reference: MovementRecord) -> dict:
    aligned_records([p1,p2,reference])
    (a,va),(b,vb),(r,vr) = [select_joints(record) for record in (p1,p2,reference)]
    common = va & vb & vr
    residuals = [np.full(common.shape,np.nan),np.full(common.shape,np.nan)]
    used = np.zeros(common.shape,bool)
    transforms, reasons, normalizers = [], [], []
    for i in range(len(a)):
        mask = common[i]
        reason, pair, denominator = None, None, None
        if not mask[:6].all() or mask.sum() < 6:
            reason = "incomplete_common_lower_body"
        else:
            denominator = float(np.mean([np.linalg.norm(r[i,x]-r[i,y]) for x,y in ((0,1),(1,2),(3,4),(4,5))]))
            try:
                if denominator <= np.finfo(float).eps:
                    raise ValueError("Degenerate reference leg-segment normalizer")
                fitted = [proper_similarity(points[i,mask],r[i,mask]) for points in (a,b)]
                for j,(positions,transform) in enumerate(fitted):
                    residuals[j][i,mask] = np.linalg.norm(positions-r[i,mask],axis=1)/denominator
                used[i] = mask
                pair = [entry[1] for entry in fitted]
            except ValueError as exc:
                reason = str(exc)
        transforms.append(pair)
        reasons.append(reason)
        normalizers.append(denominator)
    return {"kind":"separate_provisional_per_frame_similarity_diagnostic_not_accuracy", "units":"dimensionless_reference_leg_segment",
            "p1_reference":statistics(residuals[0],used),"p2_reference":statistics(residuals[1],used),
            "common_input_mask":common.tolist(),"normalizer_native_reference_units":normalizers,
            "transforms_p1_p2":transforms,"frame_withheld_reasons":reasons,"joint_names":list(JOINTS)}


def check_route_records(stage: dict, case: dict, manifest_hash: str, route: str) -> tuple[MovementRecord,MovementRecord]:
    world,image = [MovementRecord.load(Path(stage[name])) for name in ("world_record","image_record")]
    expected = RULES["route_identity"][route]
    for record in (world,image):
        p = record.source["provenance"]
        if (record.source["kind"] != "video_estimate" or record.source["id"] != case["case_id"] or p.get("case") != case
                or p.get("manifest_sha256") != manifest_hash or p.get("adapter_revision") != expected["revision"] or p.get("options") != expected["options"]):
            raise ValueError("Pose route differs from the frozen E1 identity")
        if route == "P1" and p.get("model_sha256") != expected["model_sha256"]:
            raise ValueError("P1 weights differ from frozen E1 model")
        if route == "P2" and p.get("asset_sha256") != expected["assets"]:
            raise ValueError("P2 assets differ from frozen E1 models")
    aligned_records([world,image])
    expected_indices = np.arange(case["first_frame"],case["last_frame"]+1)
    if not np.array_equal(world.frame_indices,expected_indices) or not np.array_equal(world.timestamps_s,expected_indices/case["fps"]):
        raise ValueError("Pose route timing differs from case")
    return world,image


def route_worker(request: dict) -> None:
    args = Path(request["dataset_root"]),Path(request["manifest"]),request["case_id"]
    if request["route"] == "P1":
        from .pose_adapter import export_pose
        result = export_pose(*args,Path(request["p1_model"]),Path(request["cache"]))
    else:
        from .p2_adapter import export_p2
        result = export_p2(*args,Path(request["cache"]),python=Path(request["p2_python"]))
    write_json(Path(request["result"]),result)


def run_route(request: dict, case: dict, directory: Path) -> dict:
    """One isolated case/route; preserve failures without aborting the other route."""
    request = {**request,"case_id":case["case_id"],"result":str(directory / f"{request['route']}-result.json")}
    path = directory / f"{request['route']}-request.json"
    is_p2 = request["route"] == "P2"
    timeout = min(1800,max(120,int(60+2.5*case["frame_count"]))) if is_p2 else min(1920,max(240,int(180+2.5*case["frame_count"])))
    request["timeout_seconds"] = timeout
    request["deadline_scope"] = "direct P2 GPU worker; asset/environment preflight bounded separately" if is_p2 else "P1 subprocess"
    write_json(path,request)
    started = perf_counter()
    try:
        if is_p2:
            # export_p2 owns the one GPU subprocess and kills it on its own timeout.
            # Do not wrap it in a second process whose timeout could orphan that child.
            from .p2_adapter import export_p2
            stage = export_p2(Path(request["dataset_root"]),Path(request["manifest"]),case["case_id"],
                              Path(request["cache"]),python=Path(request["p2_python"]))
            write_json(Path(request["result"]),stage)
            return {"status":"ok","stage":stage,"current_elapsed_seconds":perf_counter()-started,
                    "timeout_seconds":timeout,"deadline_scope":request["deadline_scope"]}
        env = os.environ.copy()
        env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1])
        with (directory / f"{request['route']}.log").open("w",encoding="utf-8") as log:
            process = subprocess.run([sys.executable,"-m","motion_bulbulation.pose_comparison",str(path)],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=timeout)
        if process.returncode:
            raise ValueError(f"Worker exit {process.returncode}; see {request['route']}.log")
        stage = json.loads(Path(request["result"]).read_text(encoding="utf-8"))
        return {"status":"ok","stage":stage,"current_elapsed_seconds":perf_counter()-started,"timeout_seconds":timeout}
    except (OSError,ValueError,subprocess.TimeoutExpired) as exc:
        return {"status":"failed","reason":str(exc),"current_elapsed_seconds":perf_counter()-started,"timeout_seconds":timeout}


def evaluate_case(case: dict, outcomes: dict, root: Path, manifest: Path, audit: Path, manifest_hash: str, directory: Path) -> dict:
    result = {"case_id":case["case_id"],"performance_id":case["performance_id"],"camera":case["camera"],"role":case["role"],
              "frame_count":case["frame_count"],"original_frame_indices":list(range(case["first_frame"],case["last_frame"]+1)),
              "routes":outcomes,"primary_gt_accuracy":{"available":False,"reason":RULES["primary_gt_accuracy"]},
              "reference_image_accuracy":{"available":False,"reason":RULES["reference_image_accuracy"]},"metrics":{},"evidence":{}}
    records = {}
    for route,outcome in outcomes.items():
        if outcome["status"] != "ok":
            continue
        try:
            records[route] = check_route_records(outcome["stage"],case,manifest_hash,route)
            world,image = records[route]
            positions,valid = select_joints(world)
            result["routes"][route]["coverage"] = {"shared_joint_observations":int(valid.sum()),"shared_joint_denominator":valid.size,
                "complete_shared_frames":int(valid.all(axis=1).sum()),"frame_denominator":len(valid),
                "native_units":world.units,"derived_joint_flags":world.extras.get("derived_joints"),
                "selection_counts":outcome["stage"].get("selection_counts",{})}
            for name in ("world_record","image_record","overlay"):
                path = Path(outcome["stage"][name])
                result["evidence"][str(path)] = sha256(path)
            elapsed = outcome["stage"].get("inference_seconds")
            if type(elapsed) not in (int,float) or not np.isfinite(elapsed) or elapsed < 0:
                raise ValueError("Invalid original inference timing")
        except (OSError,ValueError,KeyError) as exc:
            result["routes"][route] = {**outcome,"status":"failed","reason":str(exc)}
            records.pop(route,None)
    if len(records) != 2:
        result["unavailable_reason"] = "Both verified routes are required for common-mask E1 metrics"
        return result
    a,b = records["P1"],records["P2"]
    # Image dimensions are decoding metadata; no held-out target arrays are read.
    audit_data = json.loads(audit.read_text(encoding="utf-8"))
    video = audit_data["videos"][case["video_path"]]
    result["metrics"]["image"] = image_agreement(a[1],b[1],(video["height"],video["width"]))
    try:
        reference = import_reference(root,manifest,audit,case["case_id"],dimension=3)
        reference_path = directory / "evaluation-only-reference3d.json"
        reference.save(reference_path)
        result["evidence"][str(reference_path)] = sha256(reference_path)
        result["metrics"]["angles"] = angle_comparison(a[0],b[0],reference)
        result["metrics"]["similarity_shape"] = shape_comparison(a[0],b[0],reference)
        result["reference_assumptions"] = reference.metadata
    except (OSError,ValueError,KeyError) as exc:
        result["reference_diagnostics_unavailable_reason"] = str(exc)
    return result


METRIC_PATHS = {"image_agreement_diagonal_fraction":("image","image_diagonal_fraction"),
                "knee_route_agreement_deg":("angles","p1_p2_agreement_deg"),
                "P1_knee_reference_provisional_deg":("angles","p1_reference_diagnostic_deg"),
                "P2_knee_reference_provisional_deg":("angles","p2_reference_diagnostic_deg"),
                "P1_similarity_shape_provisional":("similarity_shape","p1_reference"),
                "P2_similarity_shape_provisional":("similarity_shape","p2_reference")}


def aggregate(cases: list[dict]) -> dict:
    queries = [row for row in cases if row["role"] == "query"]
    result = {}
    for name,(group,key) in METRIC_PATHS.items():
        performances = defaultdict(list)
        count = denominator = available_cases = 0
        for row in queries:
            metric = row.get("metrics",{}).get(group,{}).get(key)
            if metric is None:
                continue
            count += metric["count"]
            denominator += metric["denominator"]
            if metric["available"]:
                performances[row["performance_id"]].append(metric["mean"])
                available_cases += 1
        means = {key:float(np.mean(values)) for key,values in sorted(performances.items())}
        result[name] = {"performance_macro_mean":float(np.mean(list(means.values()))) if means else None,
                        "performance_means":means,"available_performances":len(means),"total_performances":len({c["performance_id"] for c in queries}),
                        "available_view_cases":available_cases,"total_view_cases":len(queries),"valid_observations":count,
                        "evaluated_observation_denominator":denominator,
                        "planned_observation_denominator":sum(row["frame_count"] for row in queries)*(2 if group=="angles" else len(JOINTS)),
                        "unavailable_view_cases":len(queries)-available_cases}
    return result


def render_index(summary: dict, output: Path) -> None:
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>E1 pose routes</title>',
             '<style>body{font:16px system-ui;max-width:1100px;margin:32px auto;padding:0 16px}table{border-collapse:collapse}td,th{padding:8px;border:1px solid #ccc}img{max-width:420px}</style>',
             '<h1>E1 complete pose-route comparison</h1><p>One development participant. Primary ground-truth accuracy unavailable. Angular/reference and similarity results are provisional diagnostics. CPU P1 versus CUDA P2 timings do not establish hardware-independent speed.</p>',
             '<p><a href="protocol.json">Frozen protocol</a> | <a href="summary.json">Summary and provenance</a></p><h2>Performance-level descriptive means</h2><table><tr><th>Metric</th><th>Mean</th><th>Performances</th><th>Valid / evaluated observations</th></tr>']
    for name,row in summary["metrics"].items():
        parts.append(f'<tr><td>{html.escape(name)}</td><td>{row["performance_macro_mean"]}</td><td>{row["available_performances"]}/{row["total_performances"]}</td><td>{row["valid_observations"]}/{row["evaluated_observation_denominator"]}</td></tr>')
    parts.append('</table><h2>Every development view</h2><table><tr><th>Case</th><th>Role</th><th>P1</th><th>P2</th></tr>')
    for row in summary["cases"]:
        parts.append(f'<tr><td><a href="cases/{row["case_id"]}/metrics.json">{row["case_id"]}</a></td><td>{row["role"]}</td>' + ''.join(f'<td>{html.escape(row.get("routes",{}).get(route,{}).get("status","excluded"))}</td>' for route in ("P1","P2")) + '</tr>')
    parts.append('</table><h2>Representative selected overlays</h2>')
    for row in summary["representative_overlays"]:
        parts.append(f'<figure><img src="{row["path"]}" alt="{row["route"]} {row["case_id"]}"><figcaption>{row["route"]} {row["case_id"]}</figcaption></figure>')
    parts.append('</html>')
    (output / "index.html").write_text('\n'.join(parts),encoding="utf-8")


def save_summary(summary: dict, output: Path) -> None:
    """Preserve each completed run's timing/cache evidence before a later rerun."""
    history = output / "history"
    history.mkdir(exist_ok=True)
    sequence = 1
    while (history / f"summary-{sequence:03d}.json").exists():
        sequence += 1
    summary["case_artifacts_sha256"] = {f"cases/{row['case_id']}/metrics.json":sha256(output / "cases" / row["case_id"] / "metrics.json") for row in summary["cases"]}
    summary["history_file"] = f"history/summary-{sequence:03d}.json"
    write_json(history / f"summary-{sequence:03d}.json",summary)
    write_json(output / "summary.json",summary)
    render_index(summary,output)


def run_pose_comparison(dataset_root: Path, manifest_path: Path, audit_path: Path, output: Path,
                        *, p1_cache=Path("data/poc/pose"),p2_cache=Path("data/poc/pose-p2"),
                        p1_model=Path("data/poc/models/pose_landmarker_full.task"),p2_python=Path(".venv-p2/Scripts/python.exe")) -> dict:
    root,output = dataset_root.resolve(),output.resolve()
    if output.is_relative_to(root):
        raise ValueError("E1 output must be outside the source dataset")
    manifest = load_manifest(manifest_path)
    protocol = freeze_protocol(manifest,output)  # Written before any inference or metrics.
    started = perf_counter()
    outcomes = []
    for case in [c for c in manifest["cases"] if c["partition"] == "development"]:
        directory = output / "cases" / case["case_id"]
        directory.mkdir(parents=True,exist_ok=True)
        if case["role"] == "excluded":
            row = {"case_id":case["case_id"],"performance_id":case["performance_id"],"role":"excluded","camera":case["camera"],"exclusion_reasons":case["exclusion_reasons"],"routes":{},"metrics":{}}
        else:
            routes = {}
            for route,cache in (("P1",p1_cache),("P2",p2_cache)):
                request = {"route":route,"dataset_root":str(root),"manifest":str(manifest_path.resolve()),"cache":str(cache.resolve()),
                           "p1_model":str(p1_model.resolve()),"p2_python":str(p2_python.resolve())}
                routes[route] = run_route(request,case,directory)
            try:
                row = evaluate_case(case,routes,root,manifest_path,audit_path,manifest["semantic_sha256"],directory)
            except (OSError,ValueError,KeyError) as exc:
                row = {"case_id":case["case_id"],"performance_id":case["performance_id"],"role":case["role"],"camera":case["camera"],"frame_count":case["frame_count"],"routes":routes,"metrics":{},"evaluation_failure":str(exc)}
        write_json(directory / "metrics.json",row)
        outcomes.append(row)
        write_json(output / "progress.json",{"completed":len(outcomes),"total":len(protocol["cases"]),"last_case":case["case_id"]})
    runtime = {}
    for route in ("P1","P2"):
        calls = [row["routes"][route] for row in outcomes if route in row.get("routes",{})]
        runtime[route] = {"device":RULES["route_identity"][route]["device"],"calls":len(calls),
                          "success":sum(c["status"]=="ok" for c in calls),"failed":sum(c["status"]!="ok" for c in calls),
                          "cache_hits":sum(c.get("stage",{}).get("cache_hit") is True for c in calls),
                          "current_elapsed_seconds":sum(c["current_elapsed_seconds"] for c in calls),
                          "original_inference_seconds":sum(c.get("stage",{}).get("inference_seconds",0) for c in calls)}
    overlays = []
    for camera in (17,18):
        candidate = next((row for row in outcomes if row["role"]=="query" and row["camera"]==camera and all(row["routes"].get(r,{}).get("status")=="ok" for r in ("P1","P2"))),None)
        if candidate:
            (output / "overlays").mkdir(exist_ok=True)
            for route in ("P1","P2"):
                name = f'overlays/{candidate["case_id"]}-{route}.jpg'
                (output / name).write_bytes(Path(candidate["routes"][route]["stage"]["overlay"]).read_bytes())
                overlays.append({"case_id":candidate["case_id"],"route":route,"path":name,"sha256":sha256(output/name)})
    summary = {"protocol_sha256":protocol["semantic_sha256"],"participant_ids":[4],"role_counts":dict(Counter(row["role"] for row in outcomes)),
               "scored_view_cases":sum(row["role"]=="query" for row in outcomes),"scored_performances":len({row["performance_id"] for row in outcomes if row["role"]=="query"}),
               "runtime":runtime,"elapsed_seconds":perf_counter()-started,"metrics":aggregate(outcomes),"cases":outcomes,"representative_overlays":overlays,
               "limitations":{k:RULES[k] for k in ("primary_gt_accuracy","reference_image_accuracy","use")}}
    save_summary(summary,output)
    return summary


if __name__ == "__main__":
    route_worker(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
