"""Download attributed public examples; no expert correctness labels implied."""
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent
SOURCES = [
    dict(id='squat_weighted',title='Squat - exercise demonstration video.webm',author='FitnessScape',license='CC BY 3.0',license_url='https://creativecommons.org/licenses/by/3.0/',url='https://upload.wikimedia.org/wikipedia/commons/5/5c/Squat_-_exercise_demonstration_video.webm'),
    dict(id='squat_bodyweight',title='Squats Wikipedia.webm',author='CRiles23',license='CC BY-SA 3.0',license_url='https://creativecommons.org/licenses/by-sa/3.0/',url='https://upload.wikimedia.org/wikipedia/commons/2/21/Squats_Wikipedia.webm'),
    dict(id='squat_single_leg',title='Basic single leg squat.webm',author='RickyBennison',license='CC BY-SA 4.0',license_url='https://creativecommons.org/licenses/by-sa/4.0/',url='https://upload.wikimedia.org/wikipedia/commons/1/16/Basic_single_leg_squat.webm'),
    dict(id='pushups',title='Muscle Strengthening at Home - Push-ups.webm',author='Centers for Disease Control and Prevention',license='Public domain (US federal government work)',license_url='https://commons.wikimedia.org/wiki/Template:PD-USGov-HHS-CDC',url='https://upload.wikimedia.org/wikipedia/commons/1/18/Muscle_Strengthening_at_Home_-_Push-ups.webm'),
]


def main():
    (ROOT/'originals').mkdir(parents=True,exist_ok=True)
    for source in SOURCES:
        path = ROOT/'originals'/f"{source['id']}.webm"
        if not path.exists():
            request = urllib.request.Request(source['url'],headers={'User-Agent':'MotionCompareResearchPOC/0.2 (local educational prototype)'})
            with urllib.request.urlopen(request,timeout=90) as response:
                part = path.with_suffix('.part')
                with part.open('wb') as output:
                    while chunk := response.read(1024*1024):
                        output.write(chunk)
                part.replace(path)
        source['source_page'] = 'https://commons.wikimedia.org/wiki/File:'+urllib.parse.quote(source['title'].replace(' ','_'))
        source['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        source['original_file'] = str(path.relative_to(ROOT))
        print(source['id'],path.stat().st_size,flush=True)
    (ROOT/'sources.json').write_text(json.dumps(SOURCES,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':
    main()
