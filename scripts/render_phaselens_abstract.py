"""Render the self-contained PhaseLens abstract HTML from its Markdown source."""

from __future__ import annotations

from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/phaselens/abstrakt-rozwiazania.md"
TARGET = SOURCE.with_suffix(".html")


def main() -> None:
    body = subprocess.run(
        ["pandoc", "--from=gfm", "--to=html5", "--wrap=none", str(SOURCE)],
        check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout
    css = """
    :root{color-scheme:dark;--bg:#0e1929;--panel:#17283d;--ink:#edf6fa;--muted:#a9bfcb;--accent:#41c4bd;--line:#325068}
    *{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:radial-gradient(circle at 80% 0%,#204159 0,transparent 34rem),var(--bg);color:var(--ink);font:17px/1.72 system-ui,-apple-system,Segoe UI,sans-serif}
    header{border-bottom:1px solid var(--line);background:#102034c9;padding:18px max(24px,calc((100vw - 1040px)/2));color:var(--accent);font-size:12px;font-weight:750;letter-spacing:.18em}
    main{max-width:1040px;margin:0 auto;padding:36px 28px 100px}h1,h2{line-height:1.18;letter-spacing:-.025em}h1{font-size:clamp(2.4rem,5vw,4.5rem);max-width:900px;margin:36px 0 24px}h2{font-size:clamp(1.5rem,3vw,2.1rem);margin:56px 0 18px;padding-top:12px;border-top:1px solid var(--line)}
    main>p:first-of-type{font-size:1.13rem;max-width:880px;color:var(--muted);padding:24px 28px;background:var(--panel);border-left:4px solid var(--accent);border-radius:0 14px 14px 0}
    p{max-width:850px;margin:16px 0}strong{color:white}a{color:#8ae6dc;text-decoration-thickness:1px;text-underline-offset:.2em}a:hover{color:white}code{color:#c5ffeb;background:#203950;border-radius:4px;padding:.1em .32em;overflow-wrap:anywhere;font-size:.88em}
    pre{background:#091522;border:1px solid var(--line);border-radius:12px;padding:20px;overflow:auto;line-height:1.5}pre code{padding:0;background:none;color:#d1e8ee;white-space:pre}
    table{width:100%;border-collapse:collapse;font-size:.91rem;line-height:1.55}th,td{text-align:left;vertical-align:top;border-bottom:1px solid var(--line);padding:13px 11px}th{color:var(--accent);background:#1b3147}tr:nth-child(even){background:#13253a}video{display:block;margin:22px 0 0;background:black;box-shadow:0 14px 40px #0007;width:100%;height:auto}
    footer{max-width:1040px;margin:0 auto;padding:0 28px 40px;color:var(--muted);font-size:.85rem}@media(max-width:660px){main{padding:20px 18px 65px}header{padding:14px 18px}table{display:block;overflow-x:auto;white-space:normal}th,td{min-width:145px;padding:10px 8px}}
    @media print{:root{color-scheme:light}body{background:white;color:#17283d;font:11pt/1.45 Georgia,serif}header{display:none}main{max-width:none;padding:0}h1{font-size:25pt}h2{font-size:16pt;break-after:avoid}main>p:first-of-type{color:#17283d;background:#eef5f5}a,code{color:#17283d}pre{white-space:pre-wrap}video{display:none}}
    """
    html = f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Abstrakt projektu PhaseLens, wyniki i uruchamialna wizja pipeline'u."><title>PhaseLens — abstrakt i pipeline</title><style>{css}</style></head><body><header>PHASELENS / ABSTRAKT ROZWIĄZANIA</header><main>{body}</main><footer>PhaseLens · stan 18 października 2026 · dokumentacja badawcza</footer></body></html>'''
    TARGET.write_text(html, encoding="utf-8")
    print(f"Wrote {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
