from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote

import cv2
import numpy as np
import pytest

from motion_bulbulation.alignment import align_linear
from motion_bulbulation.comparison import load_protocol
from motion_bulbulation.corrections import generate_candidates
from motion_bulbulation.data_audit import digest
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.features import FeatureRecord
from motion_bulbulation.feedback import render_feedback
from motion_bulbulation.report import export_report, feature_plot, feedback_html, local_file, _link
from motion_bulbulation.video_reader import iter_repetition


def save(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


@pytest.fixture
def case_report(tmp_path):
    root = tmp_path / "dataset"
    root.mkdir()
    video = root / "sample.mp4"
    writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*"mp4v"), 30, (64, 48))
    assert writer.isOpened()
    for index in range(20):
        writer.write(np.full((48, 64, 3), index * 10, dtype=np.uint8))
    writer.release()
    cases = [dict(case_id=name, role=role, partition="development", video_path="sample.mp4",
                  video_sha256=digest(video), first_frame=first, last_frame=first+8,
                  frame_count=9, fps=30, reference_case_id="reference")
             for name, role, first in (("query", "query", 10), ("reference", "reference", 0))]
    manifest = {"schema_version": 1, "cases": cases,
                "selection_policy": {"reader": {"index_base": 0, "end_inclusive": True}}}
    manifest["semantic_sha256"] = semantic_hash(manifest)
    save(tmp_path / "manifest.json", manifest)
    records = []
    for case, offset in zip(cases, (20, 0)):
        values = np.array([20, 30, 40, 60, 80, 60, 40, 30, 20], dtype=float) + offset
        indices = np.arange(case["first_frame"], case["last_frame"] + 1)
        records.append(FeatureRecord(values=np.column_stack((values, values)), valid=np.ones((9, 2), bool),
            reasons=np.full((9, 2), "", dtype=object), feature_names=("left_knee_flexion", "right_knee_flexion"),
            timestamps_s=indices / 30, frame_indices=indices,
            source={"kind": "video_estimate", "id": case["case_id"],
                    "provenance": {"manifest_sha256": manifest["semantic_sha256"], "case": case}}))
    alignment = align_linear(*records)
    protocol = load_protocol(Path("configs/comparison.json"))
    candidates = generate_candidates(*records, alignment, protocol)
    values = {"query_features": records[0].to_dict(), "reference_features": records[1].to_dict(),
              "alignment": alignment, "protocol": protocol, "candidates": candidates,
              "feedback": render_feedback(candidates, "B0")}
    for name, value in values.items():
        save(tmp_path / f"{name}.json", value)
    descriptor = {"schema_version": 1, "case_id": "query",
                  "variants": {"B0": {name: f"{name}.json" for name in values}}}
    save(tmp_path / "descriptor.json", descriptor)
    return root, tmp_path / "manifest.json", tmp_path / "descriptor.json", tmp_path / "report"


class Links(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.links = []
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        self.links.extend(value for name, value in attrs if name in ("src", "href"))


def test_export_links_and_exact_decoded_frame_labels(case_report):
    root, manifest_path, descriptor, output = case_report
    result = export_report(*case_report)
    manifest = json.loads(manifest_path.read_text())
    for image in result["images"]:
        case = next(c for c in manifest["cases"] if c["case_id"] == image["case_id"])
        decoded = next(f for f in iter_repetition(root, case) if f.index == image["original_frame"])
        assert image["timestamp_s"] == decoded.timestamp_s
        assert np.array_equal(cv2.imread(str(output / image["path"])), decoded.bgr)
    for language in ("en", "pl"):
        content = (output / f"report.{language}.html").read_text(encoding="utf-8")
        for link in Links(content).links:
            target = (output / unquote(link)).resolve()
            assert target.is_relative_to(output) and target.is_file()
        feedback = json.loads((descriptor.parent / "feedback.json").read_text())
        assert all(record["text"][language] in content for record in feedback["records"])
    assert result["missing_variants"] == ["B1", "B2"]
    assert (output / "report.en.html").read_text().count("Not included in this report.") == 2


@pytest.mark.parametrize("mutation,error", [
    ("reference", "case"), ("manifest", "manifest"), ("mocap", "video sources"),
    ("timestamp", "timestamps"), ("alignment", "alignment differs"),
    ("feedback", "feedback differs"), ("candidate", "candidates differ")])
def test_mismatched_sources_are_rejected_before_export(case_report, mutation, error):
    _, _, descriptor, output = case_report
    key = {"alignment": "alignment", "feedback": "feedback", "candidate": "candidates"}.get(mutation, "query_features")
    path = descriptor.parent / f"{key}.json"
    data = json.loads(path.read_text())
    if mutation == "reference":
        data["source"]["id"] = "reference"
    elif mutation == "manifest":
        data["source"]["provenance"]["manifest_sha256"] = "wrong"
    elif mutation == "mocap":
        data["source"]["kind"] = "reference_trajectory"
    elif mutation == "timestamp":
        data["timestamps_s"] = [t + 1 for t in data["timestamps_s"]]
    elif mutation == "alignment":
        data["reference"]["mapping"]["left_frame_indices"][50] = 0
    elif mutation == "feedback":
        data["records"][0]["text"]["en"] = "invented advice"
    else:
        data["candidates"][0]["observed_deg"] += 10
    save(path, data)
    with pytest.raises(ValueError, match=error):
        export_report(*case_report)
    assert not output.exists()


def test_wrong_manifest_selected_reference_is_rejected(case_report):
    _, manifest_path, _, _ = case_report
    manifest = json.loads(manifest_path.read_text())
    manifest["cases"][0]["reference_case_id"] = "query"
    manifest["semantic_sha256"] = semantic_hash({k: v for k, v in manifest.items() if k != "semantic_sha256"})
    save(manifest_path, manifest)
    with pytest.raises(ValueError, match="manifest"):
        export_report(*case_report)


def test_status_filtering_and_escaping():
    records = [{"status": status, "display_as_suggestion": True,
                "text": {"en": f'<script>{status}</script> "x"'}}
               for status in ("proposed", "accepted_by_model", "rejected", "withheld")]
    suggestions = feedback_html({"records": records}, "en", True)
    diagnostics = feedback_html({"records": records}, "en", False)
    assert "rejected" not in suggestions and "withheld" not in suggestions
    assert "rejected" in diagnostics and "withheld" in diagnostics
    assert "<script>" not in suggestions and "&lt;script&gt;" in suggestions


def test_plot_breaks_invalid_observations_and_original_frame_gaps(case_report):
    record = FeatureRecord.load(case_report[2].parent / "query_features.json")
    record.values[3, 0] = np.nan
    record.valid[3, 0] = False
    record.reasons[3, 0] = "missing"
    record.frame_indices[6:] += 1
    record.timestamps_s = record.frame_indices / 30
    svg = feature_plot(record, record, "left_knee_flexion", "en")
    paths = re.findall(r'<path d="([^"]*)" fill="none"', svg)
    assert len(paths) == 2 and all(path.count("M") == 3 for path in paths)
    assert "nan" not in svg


@pytest.mark.parametrize("path", ["https://example.com/a.json", "file:///tmp/a", "//server/file", "../missing.json"])
def test_remote_and_missing_input_links_rejected(tmp_path, path):
    with pytest.raises(ValueError):
        local_file(path, tmp_path)


@pytest.mark.parametrize("link", ["../private.json", "/absolute.json", "javascript:alert(1)", "x\\y.json"])
def test_exported_links_must_be_local_and_contained(link):
    with pytest.raises(ValueError):
        _link(link)


def test_report_cannot_overwrite_inputs(case_report):
    root, manifest, descriptor, _ = case_report
    with pytest.raises(ValueError, match="outside"):
        export_report(root, manifest, descriptor, descriptor.parent)
