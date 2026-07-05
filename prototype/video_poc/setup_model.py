"""Explicit one-time download; analysis itself never downloads a model."""
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT/'models'/'pose_landmarker_full.task'
URL = 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task'


def download():
    MODEL.parent.mkdir(parents=True,exist_ok=True)
    if not MODEL.exists():
        part = MODEL.with_suffix('.download')
        with urllib.request.urlopen(URL,timeout=90) as response, part.open('wb') as output:
            while block := response.read(1024*1024):
                output.write(block)
        if part.stat().st_size < 1000000:
            raise ValueError('Downloaded model is unexpectedly small')
        part.replace(MODEL)
    record = {'url':URL,'sha256':hashlib.sha256(MODEL.read_bytes()).hexdigest(),
              'source':'https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker',
              'bytes':MODEL.stat().st_size}
    MODEL.with_suffix('.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(MODEL)


if __name__=='__main__':
    download()
