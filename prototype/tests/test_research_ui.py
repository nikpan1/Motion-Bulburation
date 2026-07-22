import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from video_poc import research as r


class ResearchBrowserChecks(unittest.TestCase):
    def setUp(self):
        scratch = Path(__file__).resolve().parents[1]/'outputs'/'test-scratch'
        scratch.mkdir(parents=True,exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_only_completed_runs_are_listed(self):
        for name,status in [('good','complete'),('partial','failed'),('broken',None)]:
            folder = self.root/name
            (folder/'results').mkdir(parents=True)
            (folder/'results'/'metrics.csv').write_text('method\nraw\n')
            (folder/'completion.json').write_text(json.dumps({'status':status}) if status else '{broken')
        self.assertEqual(list(r.catalog(self.root)),['good'])

    def test_unlisted_paths_are_rejected(self):
        with patch.object(r,'catalog',return_value={}):
            with self.assertRaises(ValueError): r.resolve('../outside')

    def test_filters_and_missing_legacy_explanations(self):
        with patch.object(r,'resolve',return_value=self.root):
            self.assertEqual(r.events_view('run','seq','Wszystkie','Wszystkie')[0],[])
            events = [dict(joint=joint,status=status,start_seconds=0,last_sample_seconds=1,peak_influence_shank=.1,message='test')
                      for joint,status in [('right_knee','supported'),('left_knee','ambiguous')]]
            (self.root/'explanations.json').write_text(json.dumps({'constraints':[{'constraint':'temporal','local_evidence':{'events':events}}]}))
            rows,_ = r.events_view('run','seq','supported','right_knee')
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0][1:3],['right_knee','supported'])


if __name__=='__main__': unittest.main()
