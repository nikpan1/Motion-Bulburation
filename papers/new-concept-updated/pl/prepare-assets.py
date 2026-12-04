"""Odtworzenie polskich dokumentów i diagramów z edytowalnego assets.json."""
from pathlib import Path
import json
root = Path(__file__).resolve().parent
for name, content in json.loads((root / 'assets.json').read_text(encoding='utf-8')).items():
    target = root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding='utf-8')
print('Odtworzono polskie dokumenty i diagramy; rozdziały zachowano.')
