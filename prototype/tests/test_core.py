import unittest
from dataclasses import replace
from pathlib import Path
import tempfile

import numpy as np
from scipy.optimize import check_grad

from poseproto.data import Sequence, save_sequence, load_sequence, prepare, shank_scale, knee_angles, EDGES
from poseproto.synthetic import squat
from poseproto.correction import Config, objective, correct, smooth
from poseproto.uncertainty import decreasing_pava, WeightCalibration
from poseproto.pipeline import check_disjoint, process, fit_calibration
from poseproto.evaluation import evaluate


class ScientificChecks(unittest.TestCase):
    def test_known_angles(self):
        p = np.zeros((1,17,3))
        p[0,1] = [0,1,0]
        p[0,3] = [0,-1,0]
        p[0,4] = [0,1,0]
        p[0,6] = [1,0,0]
        np.testing.assert_allclose(knee_angles(p),[[0,90]],atol=1e-10)
        p[0,6] = p[0,5]
        self.assertTrue(np.isnan(knee_angles(p)[0,1]))

    def test_identity_metrics_and_scale_translation_invariance(self):
        s = squat("a","test",12,frames=30)
        s.positions = s.reference.copy()
        result = evaluate(s,s.positions,s.positions)
        self.assertLess(result["sn_mpjpe"],1e-12)
        self.assertLess(result["knee_mae_deg"],1e-10)
        transformed = 3*s.positions+np.array([4,-2,7])
        result = evaluate(s,transformed,transformed)
        self.assertLess(result["sn_mpjpe"],1e-12)
        self.assertLess(result["knee_mae_deg"],1e-5)

    def test_analytic_gradient_against_finite_differences(self):
        rng = np.random.default_rng(7)
        obs = rng.normal(size=(4,17,3))
        obs[:,0] = 0
        lengths = np.mean(np.linalg.norm(obs[:,EDGES[:,0]]-obs[:,EDGES[:,1]],axis=-1),axis=0)
        weights = rng.uniform(.1,2,(4,17))
        x = obs[:,1:].ravel()+rng.normal(0,.02,4*16*3)
        args = (obs,weights,lengths,.05,Config())
        error = check_grad(lambda v:objective(v,*args)[0],lambda v:objective(v,*args)[1],x)
        self.assertLess(error,2e-5)

    def test_stationary_reference_is_unchanged(self):
        s = squat("a","test",12,frames=10)
        p = np.repeat(s.reference[0:1],10,axis=0)
        out,accepted,status = correct(p,np.ones((10,17)),s.timestamps,Config())
        self.assertTrue(accepted.all())
        np.testing.assert_allclose(out,p,atol=1e-8)

    def test_failed_solver_keeps_input_and_abstains(self):
        s = squat("a","test",13,frames=40)
        out,accepted,status = correct(s.positions,s.confidence,s.timestamps,Config(max_iterations=1))
        self.assertFalse(accepted.any())
        np.testing.assert_array_equal(out,s.positions)
        self.assertEqual(status["fallback_frames"],40)

    def test_short_gap_only_and_no_smoothing_through_long_gap(self):
        s = squat("a","test",3,frames=60)
        s.positions[5:7,2] = np.nan
        s.positions[25:35,2] = np.nan
        p,c,imputed = prepare(s)
        self.assertTrue(np.isfinite(p[5:7,2]).all())
        self.assertTrue(np.isnan(p[25:35,2]).all())
        self.assertEqual(int(imputed.sum()),2)
        self.assertTrue((c[5:7,2]==0).all())
        first,_ = smooth(p,s.timestamps,Config())
        changed = p.copy()
        changed[35:] += 1000
        second,_ = smooth(changed,s.timestamps,Config())
        np.testing.assert_array_equal(first[:25],second[:25])

    def test_participant_leakage_is_rejected(self):
        a = squat("same","cal_weight",1,frames=20)
        b = squat("same","cal_output",2,frames=20)
        with self.assertRaisesRegex(ValueError,"Participant leakage"):
            check_disjoint({"cal_weight":[a],"cal_output":[b]})

    def test_correction_never_reads_reference(self):
        s = squat("a","test",42,frames=30)
        w = WeightCalibration([0,1],[.2,.001],["cal"])
        first = process(s,Config(),w)
        altered = replace(s,reference=np.full_like(s.reference,98765))
        second = process(altered,Config(),w)
        for key in first["outputs"]:
            np.testing.assert_array_equal(first["outputs"][key],second["outputs"][key])

    def test_monotone_calibration_and_valid_input(self):
        values = decreasing_pava([.1,.4,.03,.02],[2,3,4,1])
        self.assertTrue((np.diff(values)<=0).all())
        s = squat("a","test",1,frames=10)
        s.timestamps[4] = s.timestamps[3]
        with self.assertRaisesRegex(ValueError,"strictly increasing"):
            s.validate()

    def test_npz_roundtrip_without_pickle(self):
        s = squat("a","test",4,frames=15)
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            path = Path(directory)/"sequence.npz"
            save_sequence(path,s)
            loaded = load_sequence(path)
            np.testing.assert_array_equal(loaded.positions,s.positions)
            self.assertEqual(loaded.metadata,s.metadata)

    def test_missing_scale_fails_explicitly(self):
        with self.assertRaisesRegex(ValueError,"scale unavailable"):
            shank_scale(np.zeros((10,17,3)))


if __name__ == "__main__":
    unittest.main()
