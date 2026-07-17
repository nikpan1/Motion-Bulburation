"""Create short, attributed H264 examples from downloaded originals."""
import json
from pathlib import Path
import subprocess
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
CUTS = [('squat_weighted_a','squat_weighted',.1,3.4),('squat_weighted_b','squat_weighted',3.5,7.0),
        ('squat_single_a','squat_single_leg',0,3.8),('squat_single_b','squat_single_leg',3.8,7.8),
        ('pushups_a','pushups',46,55),('pushups_b','pushups',56,65)]


def main():
    sources = {s['id']:s for s in json.loads((ROOT/'sources.json').read_text(encoding='utf-8'))}
    clips = ROOT/'clips'
    clips.mkdir(exist_ok=True)
    records = []
    for name,source,start,end in CUTS:
        dest = clips/f'{name}.mp4'
        if not dest.exists():
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-n','-ss',str(start),
                '-i',str(ROOT/sources[source]['original_file']),'-t',str(end-start),'-an',
                '-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2','-c:v','libx264','-crf','21',
                '-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],check=True)
        records.append(dict(sources[source],clip=str(dest.relative_to(ROOT)),source_start=start,source_end=end,
            changes='Trimmed, audio removed, transcoded to H264 MP4; video derivative retains source license.'))
    (ROOT/'clips.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    lines = ['# Nagrania przykładowe','','W interfejsie wybierz gotową parę i naciśnij „Porównaj”. Są to różne powtórzenia z tego samego materiału — nie pary oznaczone przez eksperta jako poprawne/błędne.','',
        '| Klip | Fragment źródła | Autor | Źródło | Licencja |','|---|---|---|---|---|']
    for record in records:
        lines.append(f"| [{Path(record['clip']).stem}]({record['clip']}) | {record['source_start']}–{record['source_end']} s | {record['author']} | [{record['title']}]({record['source_page']}) | [{record['license']}]({record['license_url']}) |")
    lines += ['', 'Zmiany: przycięcie, usunięcie dźwięku i konwersja do MP4 H.264. Pochodne wideo zachowują licencję wskazaną przy źródle; licencje dotyczą materiałów, nie całego kodu POC. Autorzy nie endorsują tego POC.','',
              'Oryginały znajdują się w `originals/`, pełne metadane w `sources.json` i `clips.json`. `squat_bodyweight.webm` (CRiles23, CC BY-SA 3.0) zawiera zbliżenia i zmianę kadru; nie użyto go w gotowych parach.', '',
              'Odtworzenie pobrania: `..\\.venv-video\\Scripts\\python.exe samples/download.py`; przygotowanie klipów: `..\\.venv-video\\Scripts\\python.exe samples/prepare.py`. Polecenia uruchom z `prototype`.']
    (ROOT/'README.md').write_text('\n'.join(lines),encoding='utf-8')


if __name__=='__main__':
    main()
