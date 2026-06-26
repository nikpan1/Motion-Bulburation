import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from experiments import workflow as w
from poseproto.data import save_sequence, load_sequence
from poseproto.synthetic import squat


class ExperimentChecks(unittest.TestCase):
    def setUp(self):
        scratch = Path(__file__).resolve().parents[1]/'outputs'/'test-scratch'
        scratch.mkdir(parents=True,exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.manifest = self.root/'dataset.json'
        rows = []
        for i, role in enumerate(('dev','dev','dev','cal_weight','cal_output','test')):
            s = squat(f's{i}',role,100+i,frames=30)
            p = self.root/f's{i}.npz'
            save_sequence(p,s)
            rows.append(dict(path=p.name,subject_id=f's{i}',sequence_id=s.metadata['sequence_id'],split=role))
        w.write_json(self.manifest,dict(schema_version=1,dataset_release='test-fixture',sequences=rows))

    def selection(self):
        # Freeze tests isolate integrity checks from the numerical search tested below.
        _,rows = w.inventory(self.manifest)
        from dataclasses import asdict
        return dict(manifest_sha256=w.sha256(self.manifest),code_sha256=w.code_hashes(),
                    environment=w.environment(),config=asdict(w.Config()),
                    dev_inputs=[dict(r,sha256=w.sha256(r['path'])) for r in rows if r['split']=='dev'])

    def frozen(self):
        selection = self.root/'selection.json'
        w.write_json(selection,self.selection())
        target = self.root/'frozen.json'
        w.freeze(self.manifest,selection,target)
        return target

    def test_participant_leakage_and_duplicate_paths_rejected(self):
        original = w.read(self.manifest)
        for key,value in (('subject_id','s0'),('path','s0.npz')):
            changed = w.read(self.manifest)
            changed['sequences'][-1][key] = value
            w.write_json(self.manifest,changed)
            with self.assertRaises(ValueError):
                w.inventory(self.manifest)
            w.write_json(self.manifest,original)

    def test_audit_does_not_claim_synthetic_research_validation(self):
        result = w.audit(self.manifest)
        self.assertTrue(result['technical_pass'])
        self.assertFalse(result['research_gate_pass'])
        self.assertTrue(result['synthetic'])

    def test_missing_reference_and_identity_mismatch_are_reported(self):
        p = self.root/'s5.npz'
        s = load_sequence(p)
        s.reference = None
        save_sequence(p,s)
        self.assertFalse(w.audit(self.manifest)['technical_pass'])
        s.metadata['subject_id'] = 'someone-else'
        save_sequence(p,s)
        self.assertIn('identity mismatch',w.audit(self.manifest)['errors'][0]['error'])

    def test_degenerate_reference_is_rejected(self):
        p = self.root/'s5.npz'
        s = load_sequence(p)
        s.reference[:] = 0
        save_sequence(p,s)
        self.assertFalse(w.audit(self.manifest)['technical_pass'])

    def test_tuning_reads_only_dev_arrays(self):
        original = w.load_record
        def guarded(row):
            self.assertEqual(row['split'],'dev')
            return original(row)
        with patch.object(w,'load_record',side_effect=guarded):
            result = w.tune(self.manifest)
        self.assertEqual(len(result['correction_search']),4)
        self.assertEqual(len(result['dev_inputs']),3)

    def test_freeze_detects_input_changes(self):
        target = self.frozen()
        w.verify_frozen(target)
        p = self.root/'s5.npz'
        s = load_sequence(p)
        s.reference[0,2,0] += .1
        save_sequence(p,s)
        with self.assertRaisesRegex(ValueError,'Input changed'):
            w.verify_frozen(target)

    def test_freeze_detects_payload_and_code_changes(self):
        target = self.frozen()
        with patch.object(w,'code_hashes',return_value={}):
            with self.assertRaisesRegex(ValueError,'Code or environment'):
                w.verify_frozen(target)
        content = w.read(target)
        content['payload']['bootstrap_seed'] += 1
        w.write_json(target,content)
        with self.assertRaisesRegex(ValueError,'integrity'):
            w.verify_frozen(target)

    def test_real_data_require_explicit_review(self):
        for p in self.root.glob('*.npz'):
            s = load_sequence(p)
            s.metadata['synthetic'] = False  # Exercise gate only, not a real-data claim.
            save_sequence(p,s)
        selected = self.root/'selection.json'
        w.write_json(selected,self.selection())
        with self.assertRaisesRegex(ValueError,'human review'):
            w.freeze(self.manifest,selected,self.root/'frozen.json')

    def test_pairing_uses_people_and_no_interval_for_one_person(self):
        metrics = ('knee_mae_deg','sn_mpjpe','rom_absolute_error_deg')
        people = {method:{'a':dict.fromkeys(metrics,10.),'b':dict.fromkeys(metrics,20.)}
                  for method in ('raw','smoothing','fixed','adaptive')}
        people['adaptive']['a'] = dict.fromkeys(metrics,8.)
        people['adaptive']['b'] = dict.fromkeys(metrics,14.)
        summary = w.paired_summary({'by_participant':people})
        self.assertEqual(summary['adaptive_minus_raw/knee_mae_deg']['mean_delta'],-4.)
        del people['raw']['b']
        result = w.paired_summary({'by_participant':people})['adaptive_minus_raw/knee_mae_deg']
        self.assertEqual(result['n_subjects'],1)
        self.assertIsNone(result['bootstrap_95_percentile_interval'])


if __name__=='__main__':
    unittest.main()
