"""Build/check the research documentation; check uses only Python's standard library."""
from __future__ import annotations
import argparse
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
PACKAGES = [DOCS / 'biopose_koncepcje', DOCS / 'biopose_porownanie_cwiczen']


def files(package: Path) -> list[Path]:
    return sorted(p for p in package.rglob('*') if p.is_file()
                  and not any(part in {'__pycache__', '.venv', '.DS_Store'} for part in p.parts)
                  and p.suffix not in {'.pyc', '.pyo', '.zip'} and p.name != 'manifest_sha256.txt')


def refresh_manifests() -> None:
    for package in PACKAGES:
        lines = [hashlib.sha256(p.read_bytes()).hexdigest() + '  ' + p.relative_to(package).as_posix()
                 for p in files(package)]
        (package / 'manifest_sha256.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('Updated two SHA-256 manifests.')


def render_index() -> None:
    try:
        import markdown
    except ModuleNotFoundError:
        body = subprocess.run(['pandoc', '--from=gfm', '--to=html5', '--wrap=none',
                               str(DOCS / 'README.md')], check=True, capture_output=True,
                              text=True, encoding='utf-8').stdout
    else:
        body = markdown.markdown((DOCS / 'README.md').read_text(encoding='utf-8'),
                                 extensions=['tables', 'fenced_code', 'sane_lists'])
    body = body.replace('<table>', '<div class="table"><table>').replace('</table>', '</table></div>')
    css = '''*{box-sizing:border-box}body{margin:0;background:#f5f8f6;color:#183447;font:17px/1.7 system-ui,sans-serif}header{padding:24px max(24px,calc((100vw - 1200px)/2));border-bottom:1px solid #cfddd9;color:#147a79;letter-spacing:2px;font-size:12px;font-weight:700}main{max-width:1200px;margin:38px auto;padding:44px;background:white;border:1px solid #dbe5e0;border-radius:18px}h1,h2{font-family:Georgia,serif;line-height:1.2}h1{font-size:48px;margin-top:0}h2{font-size:30px;margin-top:50px}a{color:#087677;text-underline-offset:3px}p:first-of-type{padding:24px;background:#e8f4ed;border-left:4px solid #147a79}table{border-collapse:collapse;width:100%;font-size:15px}th,td{padding:14px;text-align:left;border-bottom:1px solid #dbe5e0}th{background:#edf4f0;white-space:nowrap}.table{overflow:auto}td:first-child{font-variant-numeric:tabular-nums}tr:has(a[href*="06_fazy"]){background:#f0faf4}code{background:#edf2ef;border-radius:4px;padding:2px 5px;font-size:.9em;overflow-wrap:anywhere}footer{max-width:1200px;margin:25px auto;padding:0 24px 35px;color:#58717b;font-size:14px}@media(max-width:700px){body{font-size:15px}main{margin:14px;padding:22px}h1{font-size:34px}h2{font-size:25px}th,td{padding:10px}}@media print{body{background:white}main{border:0;margin:0;max-width:none}header,footer{display:none}a{color:#183447}}'''
    doc = f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PhaseLens — dokumentacja i wszystkie raporty</title><style>{css}</style></head><body><header>PHASELENS · DOKUMENTACJA PROJEKTU</header><main>{body}</main><footer>10 koncepcji · 2 przewodniki · Wybrany kierunek: 06. PhaseLens · Raporty MD i HTML</footer></body></html>'''
    (DOCS / 'index.html').write_text(doc, encoding='utf-8')
    print('Built docs/index.html from docs/README.md.')


class Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.urls: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get('id'):
            self.ids.add(values['id'])
        for key in ('href', 'src'):
            if values.get(key):
                self.urls.append(values[key])


def check() -> None:
    pairs = sorted(DOCS.glob('*/*/raport/raport.md'))
    assert len(pairs) == 12, f'Expected 10 concepts and 2 guides, found {len(pairs)}'
    for md in pairs:
        assert md.with_suffix('.html').is_file(), f'Missing HTML: {md}'
    selected = (DOCS / 'phaselens/README.md').read_text(encoding='utf-8')
    assert 'PhaseLens' in selected and '06_fazy_i_roznice' in selected
    targets = [ROOT / 'README.md', *DOCS.rglob('*.md'), *DOCS.rglob('*.html'), ROOT / 'scripts/README.md']
    links = 0
    for file in targets:
        if 'tresci' in file.parts:
            continue  # Template links are relative to the rendered report.
        text = file.read_text(encoding='utf-8')
        page = Links()
        if file.suffix == '.html':
            page.feed(text)
            urls = page.urls
        else:
            # Ignore fenced examples; actual docs use ordinary inline links.
            text = re.sub(r'```.*?```', '', text, flags=re.S)
            urls = re.findall(r'!?\[[^\]]*\]\(([^\s)]+)\)', text)
        for url in urls:
            parsed = urlsplit(url)
            if parsed.scheme or parsed.netloc:
                continue
            target = (file.parent / unquote(parsed.path)).resolve() if parsed.path else file
            assert target.is_relative_to(ROOT), f'Link outside repository: {file}: {url}'
            assert target.exists(), f'Broken link: {file.relative_to(ROOT)}: {url}'
            if parsed.fragment and target.suffix == '.html':
                dest = page if target == file else Links()
                if target != file:
                    dest.feed(target.read_text(encoding='utf-8'))
                assert unquote(parsed.fragment) in dest.ids, f'Broken HTML anchor: {file}: {url}'
            links += 1
    count = 0
    for package in PACKAGES:
        manifest = {}
        for line in (package / 'manifest_sha256.txt').read_text(encoding='utf-8').splitlines():
            digest, path = line.split('  ', 1)
            manifest[path] = digest
        actual = {p.relative_to(package).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in files(package)}
        assert actual == manifest, f'Manifest outdated: {package.name}; run python scripts/docs.py manifests'
        count += len(actual)
    print(f'OK: 10 concept reports + 2 guides, {links} local links, {count} verified file hashes, PhaseLens selected.')


def run_package_script(package: Path, name: str) -> None:
    subprocess.run([sys.executable, str(package / 'narzedzia' / name)], cwd=ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['check', 'build', 'index', 'manifests'])
    parser.add_argument('--research', action='store_true', help='Also recompute and validate stored demo metrics (requires dependencies).')
    args = parser.parse_args()
    if args.research and args.command != 'check':
        parser.error('--research applies only to check')
    if args.command == 'build':
        for package in PACKAGES:
            run_package_script(package, 'build_reports.py')
        render_index()
        refresh_manifests()
        check()
    elif args.command == 'index':
        render_index()
    elif args.command == 'manifests':
        refresh_manifests()
    else:
        if args.research:
            for package in PACKAGES:
                run_package_script(package, 'validate_package.py')
        check()


if __name__ == '__main__':
    main()
