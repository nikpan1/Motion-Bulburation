from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FOLDERS=['06_fazy_i_roznice','07_minimalna_korekta','08_uzasadniony_feedback','09_roznica_czy_perspektywa','10_intencja_trenera']
for name in FOLDERS:
    out=ROOT/name/'demo';out.mkdir(parents=True,exist_ok=True)
    (out/'core.py').write_text((ROOT/'narzedzia/demo_core.py').read_text())
    (out/'demo.py').write_text(f'from core import main\n\nif __name__ == "__main__":\n    main("{name[:2]}")\n')
    (out/'requirements.txt').write_text('numpy==2.3.5\nscipy==1.17.0\nmatplotlib==3.10.8\n')
