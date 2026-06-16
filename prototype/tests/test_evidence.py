import unittest
import json
from copy import deepcopy
import numpy as np
from poseproto.evidence import local_evidence, reference_audit, EvidencePolicy
from poseproto.synthetic import squat
from poseproto.pipeline import process, explain
from poseproto.correction import Config


class EvidenceChecks(unittest.TestCase):
    def evidence(self,half_sign=1,valid=True,repeat_error=0,weight=1):
        p = np.zeros((4,17,3))
        full = p.copy(); full[:,2,0] = .1
        half = full.copy(); half[:,2,0] -= half_sign*.05
        repeat = full.copy(); repeat[:,2,0] += repeat_error
        return local_evidence(np.arange(4)/30,p,full,p,half,repeat,np.full(4,valid),1.,weight)

    def test_direction_control_separates_supported_and_ambiguous(self):
        json.dumps(self.evidence(),allow_nan=False)
        self.assertEqual(self.evidence()['counts_joint_frames']['supported'],4)
        self.assertEqual(self.evidence(half_sign=-1)['counts_joint_frames']['ambiguous'],4)

    def test_failed_solver_never_supports_explanation(self):
        result = self.evidence(valid=False)
        self.assertEqual(result['counts_joint_frames']['unverifiable'],64)
        self.assertTrue(all(e['peak_influence_shank'] is None for e in result['events']))

    def test_repeat_instability_and_inactive_term_cannot_be_supported(self):
        self.assertEqual(self.evidence(repeat_error=.01)['counts_joint_frames']['supported'],0)
        self.assertEqual(self.evidence(weight=0)['counts_joint_frames']['supported'],0)

    def test_intervals_split_at_missing_frames(self):
        p = np.zeros((5,17,3)); full = p.copy(); full[:,2,0] = .1
        result = local_evidence(np.arange(5),p,full,p,full/2,full,np.array([1,1,0,1,1],bool),1.,1.)
        spans = [(e['start_frame'],e['stop_frame_exclusive']) for e in result['events'] if e['status']=='supported']
        self.assertEqual(spans,[(0,2),(3,5)])

    def test_bad_numerical_threshold_rejected(self):
        for value in (0,-1,np.nan,np.inf):
            with self.assertRaises(ValueError): EvidencePolicy(value).validate()

    def test_reference_change_cannot_change_explanations(self):
        s = squat('x','test',15,frames=30)
        result = process(s,Config(),None)
        before,_ = explain(s,result,Config(),None)
        s.reference[:] += 9
        after,_ = explain(s,result,Config(),None)
        self.assertEqual([r['local_evidence'] for r in before['constraints']],
                         [r['local_evidence'] for r in after['constraints']])

    def test_reference_audit_detects_damage_without_changing_inference(self):
        s = squat('x','test',16,frames=30)
        s.positions = s.reference.copy()
        result = process(s,Config(),None)
        damaged = deepcopy(result)
        damaged['outputs']['adaptive'][:,2,2] += .2
        audit = reference_audit(s,damaged)
        self.assertGreater(audit['worsened_samples_over_1_deg'],0)
        s.reference = None
        self.assertFalse(reference_audit(s,damaged)['available'])


if __name__=='__main__': unittest.main()
