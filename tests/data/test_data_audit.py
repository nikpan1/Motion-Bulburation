"""The split checks guard actual source, subject and exercise-family leakage."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from phaselens.data_audit import audit_manifest, audit_media

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "configs/data/development.yaml"


def _write(tmp_path: Path, data: dict) -> Path:
    path = tmp_path / "manifest.yaml"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


@pytest.fixture
def manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _new_asset(manifest: dict, *, suffix: str, split: str, subject: str, family: str, origin: str) -> dict:
    asset = copy.deepcopy(manifest["assets"][0])
    asset.update(
        asset_id=f"asset_{suffix}",
        source_id=f"synthetic_metadata_source_{suffix}",
        origin_recording_id=origin,
        subject_id=subject,
        session_id=f"session_{suffix}",
        exercise_family_id=family,
        split=split,
        access_status="planned",
    )
    asset.pop("pair_id", None)
    asset.pop("pair_role", None)
    asset.pop("local_path", None)
    asset.pop("sha256", None)
    manifest["assets"].append(asset)
    return asset


def test_development_manifest_is_leakage_free_but_not_research_ready() -> None:
    report = audit_manifest(MANIFEST)
    assert report["ok"], report["issues"]
    assert report["verified_rgb_pairs_declared"] == 1
    assert not report["ready"]  # train/validation/locked-test are intentionally empty
    assert report["split_counts"]["development"] == 2


def test_source_recording_and_all_views_must_stay_together(tmp_path: Path, manifest: dict) -> None:
    moved_view = copy.deepcopy(manifest["assets"][0])
    moved_view.update(asset_id="alternate_view", split="validation")
    moved_view.pop("pair_id")
    moved_view.pop("pair_role")
    manifest["assets"].append(moved_view)
    report = audit_manifest(_write(tmp_path, manifest))
    assert not report["ok"]
    assert any("source recording" in issue for issue in report["issues"])


def test_same_session_cannot_cross_splits_even_if_origin_ids_differ(tmp_path: Path, manifest: dict) -> None:
    cropped = copy.deepcopy(manifest["assets"][0])
    cropped.update(asset_id="same_session", origin_recording_id="different_file", split="validation")
    cropped.pop("pair_id")
    cropped.pop("pair_role")
    manifest["assets"].append(cropped)
    report = audit_manifest(_write(tmp_path, manifest))
    assert not report["ok"]
    assert any("session" in issue for issue in report["issues"])


def test_identical_bytes_cannot_cross_splits_under_new_identity(tmp_path: Path, manifest: dict) -> None:
    duplicate = _new_asset(
        manifest, suffix="duplicate", split="validation", subject="new_person",
        family="bodyweight_squat", origin="new_origin",
    )
    duplicate["sha256"] = manifest["assets"][0]["sha256"]
    report = audit_manifest(_write(tmp_path, manifest))
    assert not report["ok"]
    assert any("identical SHA-256" in issue for issue in report["issues"])


def test_derivative_must_preserve_origin_and_split(tmp_path: Path, manifest: dict) -> None:
    derivative = _new_asset(
        manifest, suffix="derivative", split="validation", subject="new_person",
        family="bodyweight_squat", origin="wrong_origin",
    )
    derivative["derived_from_asset_id"] = "rohan_correct_result_video"
    report = audit_manifest(_write(tmp_path, manifest))
    assert not report["ok"]
    assert any("derivative crosses split" in issue for issue in report["issues"])


@pytest.mark.parametrize(
    ("split", "subject", "family", "fragment"),
    [
        ("locked_test_new_person", "rohan_results_subject_unverified_1", "different_family", "subject"),
        ("locked_test_new_exercise_family", "different_subject", "bodyweight_squat", "exercise family"),
        ("locked_test_combined", "rohan_results_subject_unverified_1", "different_family", "subject"),
        ("locked_test_combined", "different_subject", "bodyweight_squat", "exercise family"),
    ],
)
def test_scenario_axes_reject_overlap(
    tmp_path: Path, manifest: dict, split: str, subject: str, family: str, fragment: str
) -> None:
    _new_asset(manifest, suffix="test", split=split, subject=subject, family=family, origin="new_origin")
    report = audit_manifest(_write(tmp_path, manifest))
    assert not report["ok"]
    assert any(fragment in issue for issue in report["issues"])


def test_new_person_can_share_family_and_new_family_can_share_person(tmp_path: Path, manifest: dict) -> None:
    _new_asset(
        manifest, suffix="new_person", split="locked_test_new_person",
        subject="other_person", family="bodyweight_squat", origin="other_origin",
    )
    _new_asset(
        manifest, suffix="new_family", split="locked_test_new_exercise_family",
        subject="rohan_results_subject_unverified_1", family="lunges", origin="another_origin",
    )
    report = audit_manifest(_write(tmp_path, manifest))
    assert report["ok"], report["issues"]


def test_isolated_axis_cannot_silently_become_combined_case(tmp_path: Path, manifest: dict) -> None:
    _new_asset(
        manifest, suffix="mislabeled", split="locked_test_new_person",
        subject="other_person", family="unseen_family", origin="other_origin",
    )
    report = audit_manifest(_write(tmp_path, manifest))
    assert not report["ok"]
    assert any("use locked_test_combined" in issue for issue in report["issues"])


def test_locked_test_labels_are_not_available_for_tuning(tmp_path: Path, manifest: dict) -> None:
    asset = _new_asset(
        manifest, suffix="new_person", split="locked_test_new_person",
        subject="other_person", family="bodyweight_squat", origin="other_origin",
    )
    asset["tuning_label_access"] = "visible"
    report = audit_manifest(_write(tmp_path, manifest))
    assert not report["ok"]
    assert any("tuning labels" in issue for issue in report["issues"])


def test_verified_local_media_hash_and_path_are_audited(tmp_path: Path, manifest: dict) -> None:
    storage = tmp_path / ".artifacts"
    storage.mkdir()
    media = storage / "sample.mp4"
    media.write_bytes(b"test-only-video-bytes")
    asset = manifest["assets"][0]
    asset["local_path"] = ".artifacts/sample.mp4"
    asset["sha256"] = hashlib.sha256(media.read_bytes()).hexdigest()
    manifest["assets"] = [asset]
    path = _write(tmp_path, manifest)
    assert audit_media(path, root=tmp_path) == {"ok": True, "issues": [], "checked": 1}
    media.write_bytes(b"tampered")
    report = audit_media(path, root=tmp_path)
    assert not report["ok"]
    assert any("SHA-256 mismatch" in issue for issue in report["issues"])
    asset["local_path"] = "../escape.mp4"
    assert not audit_media(_write(tmp_path, manifest), root=tmp_path)["ok"]
