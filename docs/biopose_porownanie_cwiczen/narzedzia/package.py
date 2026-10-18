from pathlib import Path
import hashlib,zipfile,json
ROOT=Path(__file__).resolve().parents[1]
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and '.venv' not in p.parts and p.name!='manifest_sha256.txt')
manifest=ROOT/'manifest_sha256.txt'
manifest.write_text('\n'.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(ROOT)) for p in files)+'\n')
archive=ROOT.with_suffix('.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[manifest]:z.write(p,arcname=Path(ROOT.name)/p.relative_to(ROOT))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
print(json.dumps({'archive':str(archive),'files':len(files)+1,'bytes':archive.stat().st_size}))
