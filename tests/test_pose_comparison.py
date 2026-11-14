from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from motion_bulbulation import pose_comparison as e1
from motion_bulbulation.experiment_manifest import semantic_hash
from motion_bulbulation.movement import MovementRecord


def record(points,kind="P1",valid=None):
    points = np.asarray(points,dtype=float)
    if points.ndim == 2:
        points = points[None]
    count = len(points)
    units,frame = {"P1":("m","mediapipe_world"),"P2":("model_normalized","motionbert_native"),"reference":("dataset_native","dataset_native")}[kind]
    return MovementRecord(points,e1.JOINTS,np.arange(1,count+1)/30,np.arange(1,count+1),
                          np.ones(points.shape[:2],bool) if valid is None else valid,
                          {"kind":"reference" if kind=="reference" else "video_estimate","id":"test","provenance":{"test":"fixture"}},
                          {"name":frame,"axes":"fixture","origin":"fixture"},units,
                          metadata={"metric_ready":False,"uncertainty":"fixture","angular_diagnostic_only":True})


def skeleton():
    return np.array([[-.2,.9,0],[-.2,.5,.1],[-.2,.1,0],[.2,.9,0],[.2,.5,.1],[.2,.1,0],[-.3,1.3,0],[.3,1.3,.1]])


def test_similarity_invariant_to_translation_positive_scale_and_proper_rotation():
    source = skeleton()
    rotation = np.array([[0,-1,0],[1,0,0],[0,0,1]])
    target = 2.7*(source@rotation)+[2,3,4]
    fitted,transform = e1.proper_similarity(source,target)
    np.testing.assert_allclose(fitted,target,atol=1e-12)
    assert transform["scale"] == pytest.approx(2.7)
    assert np.linalg.det(transform["rotation"]) == pytest.approx(1)


def test_similarity_cannot_reflect_chiral_geometry():
    source = np.array([[0,0,0],[1,0,0],[0,2,0],[0,0,3],[1,2,1],[2,1,4]])
    target = source*[-1,1,1]
    fitted,transform = e1.proper_similarity(source,target)
    assert np.linalg.norm(fitted-target)>0.1
    assert np.linalg.det(transform["rotation"]) == pytest.approx(1)
    assert transform["reflection_allowed"] is False


@pytest.mark.parametrize("source",[np.ones((6,3)),np.zeros((5,3)),np.full((6,3),np.nan)])
def test_similarity_rejects_degeneracy(source):
    with pytest.raises(ValueError):
        e1.proper_similarity(source,source)


def test_shape_identity_same_masks_and_unit_free_scaling():
    points = np.stack([skeleton(),skeleton()])
    p1 = record(points)
    p2 = record(points*3+2,"P2")
    reference = record(points*7-4,"reference")
    p2.valid[1,7] = False
    result = e1.shape_comparison(p1,p2,reference)
    assert result["p1_reference"]["mask"] == result["p2_reference"]["mask"]
    assert result["p1_reference"]["count"] == 15
    assert result["p1_reference"]["mean"] < 1e-12
    assert result["p2_reference"]["mean"] < 1e-12
    assert result["normalizer_native_reference_units"][0] > 0


def test_shape_withholds_both_routes_when_one_lower_limb_is_missing():
    p1,p2,reference = record(skeleton()),record(skeleton(),"P2"),record(skeleton(),"reference")
    p2.valid[0,2] = False
    result = e1.shape_comparison(p1,p2,reference)
    assert result["p1_reference"]["count"] == result["p2_reference"]["count"] == 0
    assert result["frame_withheld_reasons"] == ["incomplete_common_lower_body"]


def test_angles_use_identical_three_way_knee_mask():
    points = np.stack([skeleton(),skeleton()])
    a,b,r = record(points),record(points*2,"P2"),record(points*5,"reference")
    r.valid[0,0] = False
    b.valid[1,5] = False
    result = e1.angle_comparison(a,b,r)
    for key in ("p1_p2_agreement_deg","p1_reference_diagnostic_deg","p2_reference_diagnostic_deg"):
        assert result[key]["count"] == 2
        assert result[key]["denominator"] == 4
        assert result[key]["mean"] == pytest.approx(0,abs=1e-12)
        assert result[key]["mask"] == [[False,True],[True,False]]


def test_original_frame_identity_required():
    a,b,r = record(skeleton()),record(skeleton(),"P2"),record(skeleton(),"reference")
    b.frame_indices += 1
    with pytest.raises(ValueError,match="identical original"):
        e1.angle_comparison(a,b,r)


def test_image_conversion_and_pair_coverage():
    positions = skeleton()[None,:,:2]+1
    args = (e1.JOINTS,np.array([1/30]),np.array([1]),np.ones((1,8),bool),
            {"kind":"video_estimate","id":"case","provenance":{"fixture":True}},
            {"name":"image","axes":"x right y down","origin":"top left"})
    a = MovementRecord(positions/[1920,1080],*args,"normalized")
    b = MovementRecord(positions+np.array([3,4]),*args,"px")
    b.valid[0,0] = False
    result = e1.image_agreement(a,b,(1080,1920))
    assert result["pixel_distance"]["mean"] == pytest.approx(5)
    assert result["image_diagonal_fraction"]["mean"] == pytest.approx(5/np.hypot(1080,1920))
    assert result["pixel_distance"]["count"] == 7


def test_aggregation_gives_performances_equal_weight_not_camera_views():
    cases = []
    for performance,value in (("one",1),("one",3),("two",10)):
        cases.append({"role":"query","performance_id":performance,"frame_count":2,
                      "metrics":{"angles":{"p1_p2_agreement_deg":{"count":4,"denominator":4,"available":True,"mean":value}}}})
    result = e1.aggregate(cases)["knee_route_agreement_deg"]
    assert result["performance_macro_mean"] == 6
    assert result["performance_means"] == {"one":2,"two":10}
    assert result["planned_observation_denominator"] == 12


def case(identifier="sample",role="query",partition="development"):
    return {"case_id":identifier,"performance_id":identifier.split('-')[0],"role":role,"scored":role=="query",
            "partition":partition,"person_id":4 if partition=="development" else 5,"camera":17,"frame_count":2,"first_frame":1,"last_frame":2,"fps":30,"exclusion_reasons":["fixture exclusion"] if role=="excluded" else []}


def manifest(cases):
    value = {"schema_version":1,"cases":cases,"selection_policy":{"reader":{"index_base":0,"end_inclusive":True}}}
    value["semantic_sha256"] = semantic_hash(value)
    return value


def test_freeze_rejects_rule_changes_and_never_includes_held_out(tmp_path):
    m = manifest([case(),case("held",partition="held_out")])
    first = e1.freeze_protocol(m,tmp_path)
    assert [c["case_id"] for c in first["cases"]] == ["sample"]
    assert e1.freeze_protocol(m,tmp_path) == first
    altered = deepcopy(m)
    altered["semantic_sha256"] = "changed"
    with pytest.raises(ValueError,match="protocol differs"):
        e1.freeze_protocol(altered,tmp_path)


def test_route_timeout_is_recorded_as_case_failure(tmp_path,monkeypatch):
    def timeout(*args,**kwargs):
        raise e1.subprocess.TimeoutExpired(args[0],kwargs["timeout"])
    monkeypatch.setattr(e1.subprocess,"run",timeout)
    result = e1.run_route({"route":"P1"},case(),tmp_path)
    assert result["status"] == "failed"
    assert result["timeout_seconds"] == 240
    assert result["current_elapsed_seconds"] >= 0


def test_p2_uses_its_direct_worker_deadline_without_an_outer_process(tmp_path,monkeypatch):
    from motion_bulbulation import p2_adapter
    monkeypatch.setattr(e1.subprocess,"run",lambda *a,**k: pytest.fail("No outer process for P2"))
    def direct(*args,**kwargs):
        raise ValueError("P2 worker exceeded 120s; direct child terminated")
    monkeypatch.setattr(p2_adapter,"export_p2",direct)
    request = {"route":"P2","dataset_root":str(tmp_path),"manifest":str(tmp_path/"manifest"),
               "cache":str(tmp_path/"cache"),"p2_python":"python.exe"}
    result = e1.run_route(request,case(),tmp_path)
    assert result["status"] == "failed"
    assert result["timeout_seconds"] == 120
    assert "direct child terminated" in result["reason"]


def test_one_route_failure_does_not_stop_other_route_or_later_cases(tmp_path,monkeypatch):
    entries = [case("first"),case("second"),case("excluded",role="excluded"),case("held",partition="held_out")]
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest(entries)))
    calls = []
    def route(request,c,directory):
        assert (directory.parents[1] / "protocol.json").is_file()
        calls.append((request["route"],c["case_id"]))
        if request["route"] == "P2":
            world = record(np.stack([skeleton(),skeleton()]),"P2")
            provenance = {"case":c,"manifest_sha256":json.loads(path.read_text())["semantic_sha256"],
                          "adapter_revision":e1.P2_REVISION,"options":e1.P2_OPTIONS,"asset_sha256":e1.RULES["route_identity"]["P2"]["assets"]}
            world.source = {"id":c["case_id"],"kind":"video_estimate","provenance":provenance}
            image = MovementRecord(world.positions[:,:,:2],world.joint_names,world.timestamps_s,world.frame_indices,world.valid.copy(),
                                   world.source,{"name":"image","axes":"pixels","origin":"top left"},"px")
            world.save(directory / "world.json")
            image.save(directory / "image.json")
            (directory / "overlay.jpg").write_bytes(b"fixture")
            return {"status":"ok","current_elapsed_seconds":.2,"stage":{"world_record":str(directory/"world.json"),
                     "image_record":str(directory/"image.json"),"overlay":str(directory/"overlay.jpg"),"inference_seconds":.1}}
        return {"status":"failed","reason":"injected isolated failure","current_elapsed_seconds":.1}
    monkeypatch.setattr(e1,"run_route",route)
    monkeypatch.setattr(e1,"import_reference",lambda *a,**k: pytest.fail("No target access for failed routes"))
    result = e1.run_pose_comparison(tmp_path / "dataset",path,tmp_path / "audit.json",tmp_path / "output")
    assert calls == [("P1","first"),("P2","first"),("P1","second"),("P2","second")]
    assert result["role_counts"] == {"query":2,"excluded":1}
    assert result["metrics"]["knee_route_agreement_deg"]["planned_observation_denominator"] == 8
    assert result["runtime"]["P1"]["failed"] == 2
    assert result["runtime"]["P2"]["success"] == 2
    assert (tmp_path / "output/history/summary-001.json").is_file()
