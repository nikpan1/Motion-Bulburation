import hashlib
from pathlib import Path

import numpy as np
import pytest

from motion_bulbulation import p2_smoke
from motion_bulbulation.p2_worker import provisional_halpe, select_smoke_person, synthetic_halpe_fixture


def test_existing_corrupt_asset_is_not_downloaded(tmp_path, monkeypatch):
    path = tmp_path / "weights.bin"
    path.write_bytes(b"corrupt")
    monkeypatch.setattr(p2_smoke, "ASSETS", {"test": ("weights.bin", "https://example.invalid", "0" * 64)})
    monkeypatch.setattr(p2_smoke.urllib.request, "urlopen", lambda *args, **kwargs: pytest.fail("unexpected download"))
    with pytest.raises(ValueError, match="checksum mismatch"):
        p2_smoke.acquire_assets(tmp_path)


def test_verified_existing_asset_reused(tmp_path, monkeypatch):
    content = b"verified local asset"
    (tmp_path / "weights.bin").write_bytes(content)
    monkeypatch.setattr(p2_smoke, "ASSETS", {"test": ("weights.bin", "https://example.invalid", hashlib.sha256(content).hexdigest())})
    monkeypatch.setattr(p2_smoke.urllib.request, "urlopen", lambda *args, **kwargs: pytest.fail("unexpected download"))
    assert p2_smoke.acquire_assets(tmp_path)["test"]["sha256"] == hashlib.sha256(content).hexdigest()


def test_official_patch_refuses_source_drift():
    with pytest.raises(ValueError, match="patch context mismatch"):
        p2_smoke.patch_official_source("unknown source", "inference")


def test_unverified_source_is_never_extracted(tmp_path):
    path = tmp_path / "untrusted.zip"
    path.write_bytes(b"not pinned archive")
    with pytest.raises(ValueError, match="Unverified"):
        p2_smoke.extract_source(path, tmp_path / "vendor")
    assert not (tmp_path / "vendor").exists()


def test_held_out_guard_precedes_acquisition(monkeypatch, tmp_path):
    from motion_bulbulation import video_reader
    monkeypatch.setattr(video_reader, "load_manifest", lambda _: {"cases": [{"case_id": "held", "partition": "held_out", "role": "query"}]})
    monkeypatch.setattr(p2_smoke, "acquire_assets", lambda _: pytest.fail("held-out acquisition"))
    with pytest.raises(ValueError, match="Held-out"):
        p2_smoke.run_p2_smoke(tmp_path, Path("ignored"), "held", tmp_path / "out")


def test_smoke_bridge_derived_points_and_confidence():
    coco = synthetic_halpe_fixture()[:, :17]
    coco[:, 1, 2] = 0.2
    halpe = provisional_halpe(coco)
    np.testing.assert_array_equal(halpe[:, :17], coco)
    np.testing.assert_allclose(halpe[:, 17, :2], coco[:, [1, 2], :2].mean(axis=1))
    np.testing.assert_allclose(halpe[:, 17, 2], 0.2)
    np.testing.assert_allclose(halpe[:, 19, :2], coco[:, [11, 12], :2].mean(axis=1))
    assert np.all(halpe[:, 20:] == 0)


def test_smoke_selection_rejects_ambiguity_and_missing_lower_body():
    person = synthetic_halpe_fixture()[0, :17]
    false_positive = person.copy()
    false_positive[13:, 2] = 0.01
    assert select_smoke_person(np.stack([false_positive, person])) == 1
    with pytest.raises(ValueError, match="one detection"):
        select_smoke_person(np.stack([person, person]))
    with pytest.raises(ValueError, match="one detection"):
        select_smoke_person(np.stack([false_positive]))


def test_smoke_selection_honors_manifest_roi():
    person = synthetic_halpe_fixture()[0, :17]
    with pytest.raises(ValueError, match="one detection"):
        select_smoke_person(np.stack([person]), roi=(0.8, 0, 1, 1))


@pytest.mark.parametrize("bad", [np.zeros((17, 3)), np.full((1, 17, 3), np.nan)])
def test_bridge_rejects_invalid_observations(bad):
    with pytest.raises(ValueError, match="finite"):
        provisional_halpe(bad)
