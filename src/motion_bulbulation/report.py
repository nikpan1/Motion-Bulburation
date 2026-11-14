"""Portable static case reports with verified evidence and original video frames."""

import html
import json
from pathlib import Path
from urllib.parse import quote, urlsplit

import cv2
import numpy as np

from .alignment import align_linear
from .comparison import load_protocol
from .corrections import generate_candidates
from .dtw import align_dtw
from .features import FeatureRecord
from .feedback import render_feedback
from .video_reader import get_case, iter_repetition, load_manifest


def local_file(value: str, base: Path) -> Path:
    """Resolve a local input only, never a remote URL or the author-only tree."""
    if not isinstance(value, str) or not value or "\x00" in value:
        raise ValueError("Report inputs require local file paths")
    path = Path(value)
    if (urlsplit(value).scheme and not path.is_absolute()) or value.startswith(("//", "\\\\")):
        raise ValueError("Report inputs must be local files, not URLs")
    path = (base / path).resolve()
    if "papers" in (part.lower() for part in path.parts) or not path.is_file():
        raise ValueError(f"Report input is unavailable or reserved: {path}")
    return path


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _source(record: FeatureRecord, case: dict, manifest: dict, variant: str) -> None:
    source = record.source
    if source["id"] != case["case_id"]:
        raise ValueError("Feature source case differs from the report case")
    if variant != "B0":
        if source["kind"] not in ("model_reconstruction", "biomechanical_reconstruction"):
            raise ValueError("B1/B2 require reconstructed features")
        source = source["provenance"].get("observation_source", {})
    if source.get("kind") not in ("video_estimate", "video_pose"):
        raise ValueError("Video report requires video sources; reference trajectories need a separate diagnostic")
    provenance = source.get("provenance", {})
    if source.get("id") != case["case_id"] or provenance.get("case") != case or provenance.get("manifest_sha256") != manifest["semantic_sha256"]:
        raise ValueError("Feature source disagrees with the frozen manifest")
    if (np.any(record.frame_indices < case["first_frame"]) or np.any(record.frame_indices > case["last_frame"])
            or not np.allclose(record.timestamps_s, record.frame_indices / case["fps"], atol=1e-10, rtol=0)):
        raise ValueError("Feature frames or timestamps disagree with the manifest")


def load_variant(paths: dict, base: Path, variant: str, query: dict, reference: dict, manifest: dict) -> dict:
    required = {"query_features", "reference_features", "alignment", "protocol", "candidates", "feedback"}
    if variant == "B2":
        required.add("validation")
    if set(paths) != required:
        raise ValueError(f"{variant} report payload requires exactly {sorted(required)}")
    files = {name: local_file(value, base) for name, value in paths.items()}
    data = {name: _read(path) for name, path in files.items()}
    q, r = (FeatureRecord.from_dict(data[name]) for name in ("query_features", "reference_features"))
    _source(q, query, manifest, variant); _source(r, reference, manifest, variant)
    alignment = data["alignment"]
    if alignment.get("method") == "linear":
        expected = align_linear(q, r, alignment["samples"])
    elif alignment.get("method") == "dtw":
        expected = align_dtw(q, r, alignment["samples"], alignment["radius"])
    else:
        raise ValueError("Unsupported report alignment")
    # Controlled-comparison metadata is additional; every computed mapping must agree.
    if any(alignment.get(key) != value for key, value in expected.items()):
        raise ValueError("Stored alignment differs from its feature evidence")
    candidates = generate_candidates(q, r, alignment, load_protocol(files["protocol"]), tolerance_deg=data["candidates"]["tolerance_deg"])
    if candidates != data["candidates"]:
        raise ValueError("Stored candidates differ from their feature/alignment evidence")
    feedback = render_feedback(candidates, variant, data.get("validation"))
    saved = {key: value for key, value in data["feedback"].items() if key != "source_artifacts"}
    if saved != feedback:
        raise ValueError("Stored feedback differs from its candidate/validation evidence")
    return {"data": data, "files": files, "query": q, "reference": r, "feedback": feedback}


def _escape(value) -> str:
    return html.escape(str(value), quote=True)


def _link(relative: str) -> str:
    path = Path(relative)
    if path.is_absolute() or relative.startswith("/") or ".." in path.parts or urlsplit(relative).scheme or "\\" in relative:
        raise ValueError("Report links must stay inside the exported report")
    return quote(relative, safe="/")


def feature_plot(query: FeatureRecord, reference: FeatureRecord, name: str, language: str) -> str:
    """Separate original-progress series; break paths at invalid values or frame gaps."""
    label = name.replace("_", " ")
    parts = [f'<svg viewBox="0 0 680 260" role="img" aria-label="{_escape(label)}"><title>{_escape(label)}</title>']
    for angle in (0, 45, 90, 135, 180):
        y = 215 - angle
        parts.append(f'<path d="M50 {y} H650" stroke="#d7e0e5"/><text x="8" y="{y+5}">{angle}°</text>')
    for progress in (0, 25, 50, 75, 100):
        parts.append(f'<text x="{50+6*progress}" y="240" text-anchor="middle">{progress}%</text>')
    for record, color in ((query, "#006b8f"), (reference, "#bc5a1c")):
        if name not in record.feature_names:
            continue
        column, commands, connected = record.feature_index(name), [], False
        times = record.timestamps_s
        duration = times[-1] - times[0]
        for i, value in enumerate(record.values[:, column]):
            if not record.valid[i, column]:
                connected = False
                continue
            if i and record.frame_indices[i] - record.frame_indices[i-1] != 1:
                connected = False
            x, y = 50 + 600 * (times[i] - times[0]) / duration, 215 - value
            commands.append(f'{"L" if connected else "M"}{x:.2f},{y:.2f}')
            parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.5" fill="{color}"/>')
            connected = True
        parts.append(f'<path d="{" ".join(commands)}" fill="none" stroke="{color}" stroke-width="2"/>')
    parts.append('</svg>')
    return "".join(parts)


def feedback_html(feedback: dict, language: str, suggestions: bool) -> str:
    parts = []
    for record in feedback["records"]:
        actionable = record["status"] in ("proposed", "accepted_by_model") and record["display_as_suggestion"] is True
        if actionable != suggestions:
            continue
        parts.append(f'<li><span class="badge">{_escape(record["status"])}</span> {_escape(record["text"][language])}</li>')
    return '<ul>' + "".join(parts) + '</ul>' if parts else '<p>' + ("None." if language == "en" else "Brak.") + '</p>'


def _moments(payload: dict) -> list[dict]:
    candidates = payload["data"]["candidates"]
    if candidates["candidates"]:
        return [{"query_frame": sample["query_frame"], "query_timestamp_s": sample["query_timestamp_s"],
                 "reference": {key: sample["reference"][key] for key in ("timestamp_s", "left_frame", "right_frame", "right_weight")}}
                for sample in candidates["candidates"][0]["evidence"]["samples"]]
    # No suggestion: use actual alignment pairs at start, midpoint and end.
    alignment = payload["data"]["alignment"]
    result = []
    for pair_index in (0, len(alignment["pairs"]) // 2, len(alignment["pairs"]) - 1):
        qi, ri = alignment["pairs"][pair_index]
        qm, rm = alignment["query"]["mapping"], alignment["reference"]["mapping"]
        frame = qm["right_frame_indices"][qi] if qm["right_weights"][qi] > .5 else qm["left_frame_indices"][qi]
        row = list(payload["query"].frame_indices).index(frame)
        result.append({"query_frame": frame, "query_timestamp_s": float(payload["query"].timestamps_s[row]),
                       "query_grid_timestamp_s": qm["timestamps_s"][qi], "alignment_pair_index": pair_index,
                       "reference": {"timestamp_s": rm["timestamps_s"][ri], "left_frame": rm["left_frame_indices"][ri],
                                     "right_frame": rm["right_frame_indices"][ri], "right_weight": rm["right_weights"][ri]}})
    return result


WORDS = {
    "en": {"title": "Movement case report", "query": "Input", "reference": "Reference", "moments": "Matched original frames", "suggestions": "Suggestions", "diagnostics": "Withheld / rejected / within tolerance", "absent": "Not included in this report.", "plots": "Feature trajectories", "evidence": "Evidence", "frame": "frame", "note": "Original video frames, not corrected images. Reference values interpolate the labeled brackets; images show real decoded frames. Zero-based inclusive indices at 30 FPS. Motion-capture synchronization is unverified.", "axis": "Each series uses its own normalized elapsed time (0-100%). Blue: input. Orange: reference. Gaps remain missing; these plots do not imply DTW correspondence.", "weight": "right weight"},
    "pl": {"title": "Raport przypadku ruchu", "query": "Próba", "reference": "Wzorzec", "moments": "Dopasowane oryginalne klatki", "suggestions": "Sugestie", "diagnostics": "Wstrzymane / odrzucone / w tolerancji", "absent": "Nie uwzględniono w tym raporcie.", "plots": "Przebiegi cech", "evidence": "Dowody", "frame": "klatka", "note": "Oryginalne klatki wideo, bez naniesionej korekty. Wartości wzorca interpolują podane klatki graniczne; obrazy przedstawiają rzeczywiste odczytane klatki. Indeksy od zera, granice włącznie, 30 FPS. Synchronizacja z przechwytywaniem ruchu jest niezweryfikowana.", "axis": "Każda seria ma własny znormalizowany czas (0-100%). Niebieski: próba. Pomarańczowy: wzorzec. Braki pozostają przerwami; wykresy nie przedstawiają dopasowania DTW.", "weight": "waga prawej klatki"}}

LABELS = {
    "en": {"B0": "Direct geometric analysis", "B1": "Biomechanical reconstruction", "B2": "Reconstruction with candidate validation",
           "left_knee_flexion": "Left knee flexion", "right_knee_flexion": "Right knee flexion", "trunk_inclination": "Trunk inclination",
           "unavailable": "Unavailable: no valid observations.", "up_axis_unverified": "upward axis unverified",
           "source": "Source", "alignment": "Alignment", "grid": "nearest original frame; alignment grid time"},
    "pl": {"B0": "Bezpośrednia analiza geometryczna", "B1": "Rekonstrukcja biomechaniczna", "B2": "Rekonstrukcja z walidacją propozycji",
           "left_knee_flexion": "Zgięcie lewego kolana", "right_knee_flexion": "Zgięcie prawego kolana", "trunk_inclination": "Pochylenie tułowia",
           "unavailable": "Niedostępne: brak wiarygodnych obserwacji.", "up_axis_unverified": "niezweryfikowana oś pionowa",
           "source": "Źródło", "alignment": "Dopasowanie", "grid": "najbliższa oryginalna klatka; czas siatki dopasowania"}}


def export_report(dataset_root: Path, manifest_path: Path, descriptor_path: Path, output: Path, *, allow_held_out: bool = False) -> dict:
    """Export both languages; descriptor paths resolve relative to its directory."""
    descriptor_path = local_file(str(descriptor_path.resolve()), Path.cwd())
    descriptor, manifest = _read(descriptor_path), load_manifest(manifest_path)
    if descriptor.get("schema_version") != 1 or not descriptor.get("variants") or set(descriptor["variants"]) - {"B0", "B1", "B2"}:
        raise ValueError("Report descriptor requires schema_version 1 and B0/B1/B2 payloads")
    query = get_case(manifest, descriptor["case_id"], allow_held_out=allow_held_out)
    reference = get_case(manifest, query["reference_case_id"], allow_held_out=allow_held_out)
    payloads = {variant: load_variant(paths, descriptor_path.parent, variant, query, reference, manifest)
                for variant, paths in descriptor["variants"].items()}
    output = output.resolve()
    inputs = {descriptor_path.resolve(), manifest_path.resolve()} | {p for payload in payloads.values() for p in payload["files"].values()}
    if "papers" in (p.lower() for p in output.parts) or output.is_relative_to(dataset_root.resolve()) or any(p.is_relative_to(output) for p in inputs):
        raise ValueError("Report output must be outside the dataset and input artifact directories")
    moments = {variant: _moments(payload) for variant, payload in payloads.items()}
    images = []
    for role, case in (("query", query), ("reference", reference)):
        wanted = {moment["query_frame"] for group in moments.values() for moment in group} if role == "query" else {moment["reference"][side] for group in moments.values() for moment in group for side in ("left_frame", "right_frame")}
        (output / "images").mkdir(parents=True, exist_ok=True)
        for frame in iter_repetition(dataset_root, case):
            if frame.index not in wanted:
                continue
            name = f"images/{role}-{frame.index}.png"
            if not cv2.imwrite(str(output / name), frame.bgr):
                raise ValueError(f"Could not export frame {frame.index}")
            images.append({"path": name, "case_id": case["case_id"], "role": role, "original_frame": frame.index,
                           "timestamp_s": frame.timestamp_s, "video_sha256": case["video_sha256"]})
        if wanted != {image["original_frame"] for image in images if image["role"] == role}:
            raise ValueError("Matched frames are outside the manifest repetition")
    (output / "evidence").mkdir(exist_ok=True)
    evidence = {"manifest": manifest, "descriptor": descriptor}
    for variant, payload in payloads.items():
        evidence.update({f"{variant}-{name}": value for name, value in payload["data"].items()})
    summary = {"schema_version": 1, "case_id": query["case_id"], "reference_case_id": reference["case_id"], "source_kind": "video",
               "included_variants": list(payloads), "missing_variants": [v for v in ("B0", "B1", "B2") if v not in payloads],
               "moments": moments, "images": images, "manifest_sha256": manifest["semantic_sha256"]}
    evidence["report"] = summary
    for name, data in evidence.items():
        (output / "evidence" / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    for language, words in WORDS.items():
        labels = LABELS[language]
        parts = [f'<!doctype html><html lang="{language}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{words["title"]}</title>',
                 '<style>body{font:16px/1.55 system-ui,sans-serif;background:#edf2f4;color:#183440;margin:0}main{max-width:1100px;margin:auto;padding:30px}section,header{background:white;padding:24px;margin:18px 0;border-radius:12px}h1,h2,h3{line-height:1.2}a{color:#006b8f}figure{margin:0}img{display:block;width:100%;height:auto}figcaption{padding:8px 0}.frames{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.badge{background:#e3eef2;padding:3px 8px;border-radius:5px;font-size:13px}li{margin:12px 0}svg{width:100%;height:auto;max-height:300px}svg text{font:14px system-ui}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:6px;border-bottom:1px solid #ddd;text-align:left}.scroll{overflow:auto}.notice{border-left:4px solid #bc5a1c;padding-left:14px}code{overflow-wrap:anywhere}@media(max-width:650px){main{padding:10px}.frames{grid-template-columns:1fr}section,header{padding:16px}}</style><main>',
                 f'<nav><a href="report.en.html">English</a> | <a href="report.pl.html">Polski</a></nav><header><h1>{words["title"]}</h1><p>{words["query"]}: <strong>{_escape(query["case_id"])}</strong><br>{words["reference"]}: {_escape(reference["case_id"])}</p><p class="notice">{words["note"]}</p></header>']
        for variant in ("B0", "B1", "B2"):
            parts.append(f'<section><h2>{variant}: {labels[variant]}</h2>')
            if variant not in payloads:
                parts.append(f'<p>{words["absent"]}</p></section>'); continue
            payload, group = payloads[variant], moments[variant]
            feedback = payload["feedback"]
            parts.append(f'<p>{labels["source"]}: <code>{_escape(payload["query"].source["kind"])}</code> | {labels["alignment"]}: {_escape(payload["data"]["alignment"]["method"])}</p><p class="notice">{_escape(feedback["scope_note"][language])}</p>')
            if feedback["phase_note"]:
                parts.append(f'<p>{_escape(feedback["phase_note"][language])}</p>')
            parts.append(f'<h3>{words["suggestions"]}</h3>{feedback_html(feedback, language, True)}<h3>{words["diagnostics"]}</h3>{feedback_html(feedback, language, False)}<h3>{words["moments"]}</h3>')
            center = group[len(group)//2]
            parts.append('<div class="frames">')
            for role, frame in (("query", center["query_frame"]), ("reference", center["reference"]["left_frame"]), ("reference", center["reference"]["right_frame"])):
                image = next(i for i in images if i["role"] == role and i["original_frame"] == frame)
                caption = f'{words[role]}: {words["frame"]} {frame}, {image["timestamp_s"]:.6f} s'
                parts.append(f'<figure><a href="{_link(image["path"])}"><img src="{_link(image["path"])}" alt="{_escape(caption)}"></a><figcaption>{caption}</figcaption></figure>')
            parts.append(f'</div><div class="scroll"><table><thead><tr><th>{words["query"]}: {words["frame"]} / s</th><th>{words["reference"]}: {words["frame"]}</th><th>{words["reference"]}: s</th><th>{words["weight"]}</th></tr></thead><tbody>')
            for moment in group:
                ref = moment["reference"]
                grid_note = f'<br>{labels["grid"]}: {moment["query_grid_timestamp_s"]:.6f} s' if "query_grid_timestamp_s" in moment else ""
                parts.append(f'<tr><td><a href="images/query-{moment["query_frame"]}.png">{moment["query_frame"]}</a> / {moment["query_timestamp_s"]:.6f}{grid_note}</td><td><a href="images/reference-{ref["left_frame"]}.png">{ref["left_frame"]}</a> / <a href="images/reference-{ref["right_frame"]}.png">{ref["right_frame"]}</a></td><td>{ref["timestamp_s"]:.6f}</td><td>{ref["right_weight"]:.6f}</td></tr>')
            parts.append(f'</tbody></table></div><h3>{words["plots"]}</h3><p>{words["axis"]}</p>')
            for name in payload["query"].feature_names:
                available = any(name in payload[role].feature_names and payload[role].valid[:, payload[role].feature_index(name)].any() for role in ("query", "reference"))
                parts.append(f'<h4>{_escape(labels.get(name, name))}</h4>')
                parts.append(feature_plot(payload["query"], payload["reference"], name, language) if available else f'<p>{labels["unavailable"]}</p>')
                for role in ("query", "reference"):
                    record = payload[role]
                    if name in record.feature_names:
                        column = record.feature_index(name)
                        reasons = [labels.get(reason, reason) for reason in sorted(set(record.reasons[:, column]) - {""})]
                        parts.append(f'<p>{words[role]}: {int(record.valid[:, column].sum())}/{len(record.frame_indices)}' + (f' ({_escape(", ".join(reasons))})' if reasons else '') + '</p>')
            parts.append('</section>')
        parts.append(f'<section><h2>{words["evidence"]}</h2><ul>')
        parts.extend(f'<li><a href="{_link(f"evidence/{name}.json")}">{_escape(name)}</a></li>' for name in evidence)
        parts.append('</ul></section></main></html>')
        (output / f"report.{language}.html").write_text("\n".join(parts), encoding="utf-8")
    return summary
