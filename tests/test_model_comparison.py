from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest

from motion_bulbulation.batch import digest
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.features import extract_features
from motion_bulbulation.model_comparison import freeze, frozen_pose, shared_geometry, candidate_difference
from motion_bulbulation.movement import MovementRecord


def test_freeze_rejects_changed_evidence(tmp_path):
    path = tmp_path / "rules.json"
    result = freeze(path, {"sources":{"query":"hash1", "reference":"hash2"}, "tolerance":10})
    assert freeze(path, {"sources":{"query":"hash1", "reference":"hash2"}, "tolerance":10}) == result
    with pytest.raises(ValueError, match="Frozen E2"):
        freeze(path, {"sources":{"query":"hash1", "reference":"changed"}, "tolerance":10})


def _actual_pose():
    summary = Path("data/poc/runs/s2-13/summary.json")
    if not summary.exists():
        pytest.skip("Local P1 evidence required")
    from motion_bulbulation.batch import read
    stage = read(Path("data/poc/runs/s2-19/cases/PM_038-r002-c17/outcome.json"))["stages"]["pose_query"]
    return stage, MovementRecord.load(Path(stage["world_record"]))


def test_frozen_observation_hash_and_identity_are_enforced(tmp_path):
    stage, record = _actual_pose()
    path = tmp_path / "world.json"
    record.save(path)
    source = {"stage":{**stage,"world_record":str(path)},"file_sha256":digest(path),"semantic_sha256":semantic_hash(record.to_dict())}
    assert frozen_pose(source)["cache_hit"]
    changed = deepcopy(source); changed["semantic_sha256"] = "wrong"
    with pytest.raises(ValueError,match="identity"):
        frozen_pose(changed)
    path.write_text(path.read_text()+" ")
    with pytest.raises(ValueError,match="file changed"):
        frozen_pose(source)


def test_shared_geometry_uses_paired_valid_original_frames():
    _,record = _actual_pose()
    a = extract_features(record); b = deepcopy(a)
    b.values[:,0] += 2
    b.valid[0,0] = False; b.values[0,0] = np.nan
    result = shared_geometry(a,b)["left_knee_flexion"]
    assert result["mean_absolute_difference_deg"] == pytest.approx(2)
    assert result["paired_frames"] == int(a.valid[:,0].sum())-1
    b.frame_indices += 1
    with pytest.raises(ValueError,match="original frames"):
        shared_geometry(a,b)


def test_candidate_comparison_retains_phase_rank_and_missing_side():
    first={"candidates":[{"side":"left","candidate_id":"a","rank":1,"direction":"increase","reference_minus_observed_deg":11,"phase":{"query_frames":[1,2,3,4,5]}}]}
    second=deepcopy(first)
    second["candidates"][0].update(candidate_id="b",rank=2)
    second["candidates"][0]["phase"]["query_frames"]=[2,3,4,5,6]
    result=candidate_difference(first,second)
    assert result["matched"][0]["rank_changed"]
    assert result["matched"][0]["K1_frames"] != result["matched"][0]["K2_frames"]
    assert candidate_difference(first,{"candidates":[]})["K1_only_sides"] == ["left"]
