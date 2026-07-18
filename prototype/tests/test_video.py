import copy
from pathlib import Path
import tempfile
import unittest
import numpy as np
try:
    import cv2
    import imageio_ffmpeg
except ImportError:
    raise unittest.SkipTest('Video tests require .venv-video / requirements-video.txt')
from video_poc.video import Track,probe,encode_video,extract
from video_poc.comparison import compare,dtw_mapping,measure
from video_poc.setup_model import MODEL


def toy_track(n=24,scale=1):
    world = np.zeros((n,33,3))
    image = np.full((n,33,2),.5)
    phase = np.sin(np.linspace(0,np.pi,n))**2
    for a,b,c,side in [(23,25,27,-1),(24,26,28,1),(11,13,15,-1),(12,14,16,1)]:
        world[:,a] = [side*.2,1,0]
        world[:,b] = [side*.2,.5,0]
        world[:,c] = np.column_stack([np.full(n,side*.2),.5-.5*np.cos(phase),.5*np.sin(phase)])
    world[:,11,1] = world[:,12,1] = 1.8
    image[:,[11,12],1] = .2
    image[:,[23,24],1] = .6
    frames = [np.zeros((160,240,3),np.uint8) for _ in range(n)]
    return Track(world*scale,image,np.ones((n,33)),np.arange(n)/12,frames,np.arange(n),{})


class VideoComparisonTests(unittest.TestCase):
    def test_identity_zero_difference(self):
        a = toy_track()
        result,*_ = compare(a,a,profile='Kończyny dolne i tułów')
        self.assertAlmostEqual(result['mean_angular_difference_deg'],0)
        self.assertEqual(result['duration_ratio'],1)

    def test_scale_and_translation_do_not_change_joint_angles(self):
        a,b = toy_track(),toy_track(scale=4)
        b.world += [10,20,30]
        x,_,_ = measure(a)
        y,_,_ = measure(b)
        np.testing.assert_allclose(x,y,atol=1e-6,equal_nan=True)

    def test_monotone_alignment_handles_different_lengths(self):
        q = np.linspace(0,1,30)[:,None]
        r = np.linspace(0,1,47)[:,None]
        mapping = dtw_mapping(q,r)
        self.assertEqual(len(mapping),30)
        self.assertTrue(np.all(np.diff(mapping)>=0))
        self.assertLess(np.mean(abs(q[:,0]-r[mapping,0])),.03)

    def test_low_visibility_does_not_become_feedback(self):
        a,b = toy_track(),toy_track()
        b.confidence[:]=0
        with self.assertRaisesRegex(ValueError,'mało'):
            compare(a,b)

    def test_nan_measurements_are_preserved(self):
        a = toy_track()
        a.world[5:10,25] = np.nan
        x,_,_ = measure(a)
        self.assertTrue(np.isnan(x[5:10,0]).all())

    def test_time_difference_not_lost_to_warping(self):
        a,b = toy_track(),toy_track()
        a.times*=2
        result,*_ = compare(a,b)
        self.assertAlmostEqual(result['duration_ratio'],2)
        self.assertAlmostEqual(result['mean_angular_difference_deg'],0)

    def test_known_deviation_ranks_affected_feature(self):
        a,b = toy_track(),toy_track()
        a.world[:,27] = a.world[:,25]+[.5,0,0]
        result,*_ = compare(a,b,profile='Kończyny dolne i tułów')
        self.assertEqual(result['features'][0]['id'],'left_knee')
        self.assertGreater(result['features'][0]['mae_deg'],20)

    def test_video_roundtrip_and_invalid_input(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
            path = Path(folder)/'blank.mp4'
            encode_video([np.zeros((120,160,3),np.uint8) for _ in range(12)],path,12)
            info = probe(path)
            self.assertAlmostEqual(info['duration'],1,places=1)
            with self.assertRaises(ValueError):
                probe(Path(folder)/'missing.mp4')

    @unittest.skipUnless(MODEL.exists(),'Model not downloaded')
    def test_real_detector_no_person_abstains(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
            path = Path(folder)/'blank.mp4'
            encode_video([np.zeros((120,160,3),np.uint8) for _ in range(12)],path,12)
            track = extract(path)
            self.assertFalse(np.isfinite(track.world).any())
            with self.assertRaises(ValueError):
                compare(track,track)


if __name__=='__main__':
    unittest.main()
