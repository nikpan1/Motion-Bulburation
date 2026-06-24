import copy
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np

from assessment.demo import generate
from assessment.core import (load_dataset,validate_package,fit,infer,assess,
                             features,align,write_json)
from assessment.__main__ import evaluate


class AssessmentChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(dir=Path(__file__).parent)
        cls.root = Path(cls.temp.name)
        pp,dp = generate(cls.root/'demo',seed=31)
        cls.package = validate_package(json.loads(pp.read_text(encoding='utf-8')))
        cls.dataset = load_dataset(dp,cls.package)
        cls.model = fit(cls.dataset,cls.package)
        cls.test = next(r for r in cls.dataset if r['row']['split']=='test' and r['row']['concept_targets'][30][0]>0)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_learns_on_disjoint_participants(self):
        result = evaluate(self.dataset,self.model)
        self.assertLess(result['aggregate']['concept_mae'],.1)
        used = set(sum(self.model['subjects'].values(),[]))
        self.assertFalse(used & {r['sequence'].metadata['subject_id'] for r in self.dataset if r['row']['split']=='test'})
        self.assertTrue(all(s.startswith('train_') for s in self.model['bank']['ids']))

    def test_score_interventions_are_exact_and_no_pose_bypass(self):
        c = np.full((32,3),.4)
        score,parts = assess(c,self.model)
        for j in range(3):
            other = c.copy()
            other[:,j] = 0
            changed,_ = assess(other,self.model)
            self.assertAlmostEqual(changed-score,parts[j],places=8)

    def test_reference_cannot_change_prediction(self):
        seq = copy.deepcopy(self.test['sequence'])
        first = infer(seq,[0,40,80],self.model)
        seq.reference[:] = 999
        second = infer(seq,[0,40,80],self.model)
        self.assertEqual(first,second)

    def test_abstains_on_missing_and_unknown_context(self):
        seq = copy.deepcopy(self.test['sequence'])
        seq.positions[10,3] = np.nan
        self.assertEqual(infer(seq,[0,40,80],self.model)['status'],'abstain')
        seq = copy.deepcopy(self.test['sequence'])
        seq.metadata['variant'] = 'unknown'
        self.assertEqual(infer(seq,[0,40,80],self.model)['reason'],'unknown_context')

    def test_alignment_preserves_duration_and_amplitude(self):
        seq = self.test['sequence']
        f = features(seq,self.package)
        x,indices,duration = align(f,seq.timestamps,[0,40,80],self.package)
        doubled,_,longer = align(f,2*seq.timestamps,[0,40,80],self.package)
        np.testing.assert_allclose(x,doubled)
        np.testing.assert_allclose(longer,2*duration)
        self.assertEqual(indices[0],0)
        self.assertEqual(indices[-1],79)
        with self.assertRaises(ValueError):
            align(f,seq.timestamps,[0,1,80],self.package)

    def test_schema_not_exercise_switch_drives_predictions(self):
        # An alias checks plumbing extensibility, NOT generalization to a new movement.
        seq = copy.deepcopy(self.test['sequence'])
        model = copy.deepcopy(self.model)
        seq.metadata['exercise'] = model['package']['exercise'] = 'another_package'
        a = infer(self.test['sequence'],[0,40,80],self.model)
        b = infer(seq,[0,40,80],model)
        self.assertEqual(a['status'],b['status'])
        if 'score' in a:
            self.assertAlmostEqual(a['score'],b['score'])

    def test_serialization_is_prediction_preserving(self):
        model = json.loads(json.dumps(self.model,allow_nan=False))
        self.assertEqual(infer(self.test['sequence'],[0,40,80],model),infer(self.test['sequence'],[0,40,80],self.model))

    def test_evaluation_rejects_training_participant(self):
        dataset = copy.deepcopy(self.dataset)
        row = next(r for r in dataset if r['row']['split']=='test')
        row['sequence'].metadata['subject_id'] = self.model['subjects']['train'][0]
        with self.assertRaisesRegex(ValueError,'leakage'):
            evaluate(dataset,self.model)

    def test_fit_excludes_test_labels(self):
        changed = copy.deepcopy(self.dataset)
        for row in changed:
            if row['row']['split']=='test':
                row['y'][:] = 1
                row['row']['score'] = 0
        another = fit(changed,self.package)
        self.assertEqual(self.model,another)

    def test_export_preserves_reconstruction_rejection(self):
        from assessment.__main__ import main
        from poseproto.data import load_sequence
        seq = self.test['sequence']
        path = self.root/'poses.npz'
        accepted = np.ones(len(seq.positions),dtype=bool)
        accepted[10] = False
        np.savez(path,adaptive=seq.positions,adaptive_accepted=accepted,
                 confidence=seq.confidence,timestamps=seq.timestamps)
        metadata = self.root/'metadata.json'
        write_json(metadata,seq.metadata)
        target = self.root/'export.npz'
        main(['export-pose','--input',str(path),'--method','adaptive','--metadata',str(metadata),'--out',str(target)])
        exported = load_sequence(target)
        self.assertTrue(np.isnan(exported.positions[10]).all())
        self.assertEqual(infer(exported,[0,40,80],self.model)['status'],'abstain')


if __name__=='__main__':
    unittest.main()
