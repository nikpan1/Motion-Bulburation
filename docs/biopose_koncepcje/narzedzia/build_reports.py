"""Render complete Markdown and standalone HTML; no external rendering assets."""
from pathlib import Path
import sys, re, json, csv, html, base64, hashlib, textwrap
import markdown
from sources import REGISTRY

ROOT=Path(__file__).resolve().parents[1]
DATE='18.10.2026'
META=[
dict(folder='01_audyt_korekty',short='Audyt korekty',tag='Najlepszy punkt startu',title='Kiedy biomechanika pomaga?',lead='Korekta pozy, której wpływ można sprawdzić przez interwencję w model.',refs=['R01','R02','R03','R04','R05','R13','R14','R19','R28'],steps=[('Wideo i kamera','MP4 · timestamp · kalibracja'),('Poza bazowa','keypointy 2D → szkielet 3D'),('Biomechanika','długości · kąty · ciągłość'),('Interwencje','wyłączanie czynników solvera'),('Ocena','dokładność · wierność XAI'),('Raport','poza przed/po · źródła korekt')],queries=['biomechanical constraints explainable 3D human pose estimation KinePose physics 2025 2026','MotionBERT unified perspective learning human motion representations ICCV 2023 MixSTE 2022','explainable human pose estimation biomechanical constraints counterfactual explanation','site:arxiv.org 2025 2026 biomechanical human pose estimation BioPose'],decisions=[('Ograniczyć tezę nowości','BioPose, KinePose i OpenCap Monocular już łączą wizję z ograniczeniami. Wkład przeniesiono na audyt wpływu korekt.'),('Zrezygnować z samej mapy uwagi','Wybrano wykonywalne interwencje w solver i mierzalną zmianę pozy; mapa uwagi nie wystarcza jako wyjaśnienie.'),('Oddzielić kąty geometryczne od anatomii','Pełne rotacje nie są identyfikowalne z dowolnego szkieletu punktowego.'),('Uruchomić mniejszy mechanizm','Demo sprawdza korektę dwusegmentowej nogi i trzy ablacje; pełne RGB/3D pozostaje zadaniem pracy.')]),
dict(folder='02_niepewnosc_i_odmowa',short='Niepewność i odmowa',tag='Najmocniejsza metodologia',title='Poza z prawem do odmowy',lead='Kalibracja po korekcie i jasna odpowiedź, kiedy obserwacja nie wystarcza.',refs=['R01','R06','R07','R08','R13','R14','R15','R18'],steps=[('Film i maski','widoczność · punkty · kamera'),('Hipotezy 3D','ensemble / D3DP'),('Korekta wspólna','identyczny solver każdej hipotezy'),('Kalibracja osobno','score → kwantyl na osobę'),('Zbiór predykcji','pokrycie · szerokość'),('Decyzja','akceptacja / odmowa + powód')],queries=['conformal prediction 3D human pose estimation uncertainty DiffPose D3DP 2023','conformal prediction human pose estimation 3D pose uncertainty calibration','site:github.com CUPS Harry Zhang Carlone'],decisions=[('Uwzględnić CUPS jako bliską pracę','Po znalezieniu ICML 2025 odrzucono twierdzenie o nowości samej kalibracji konforemnej dla pozy.'),('Kalibrować cały pipeline po korekcie','Operacje po kalibracji mogą zmieniać pokrycie; zamrożony solver jest częścią modelu.'),('Grupować po osobie lub sekwencji','Losowy podział zależnych klatek nie uzasadnia gwarancji pokrycia dla nowych osób.'),('Pokazać zmianę domeny','Demo celowo zwiększa błąd wejściowy; utrata pokrycia jest wynikiem, nie usterką ukrytą w raporcie.')]),
dict(folder='03_personalizacja_ruchu',short='Personalizacja ruchu',tag='Największy potencjał badawczy',title='Zachować nietypowy ruch',lead='Osobniczy model, który nie usuwa asymetrii pod pozorem poprawy pomiaru.',refs=['R01','R04','R11','R12','R13','R25','R26','R27','R28'],steps=[('Kalibracja osoby','osobne próby · jakość danych'),('Wideo testowe','zamrożony estymator'),('Model osoby','proporcje · prior · niepewność'),('Korekta','anatomia + dane + priory'),('Audyt cech','ROM · faza · asymetria'),('Wniosek','co zachowano, co zniekształcono')],queries=['adaptive biomechanical constraints pathological gait markerless pose estimation personalization','personalized biomechanical pose estimation pathological motion preserving abnormal gait','3D pose estimation pathological gait dataset spinal cord injury public dataset 2026','MoVi large multi purpose human motion video dataset 2020 Scientific Data 90'],decisions=[('Rozdzielić rekonstrukcję i diagnozę','DPPD bada personalizowaną analizę patologii; tutaj celem jest zachowanie rzeczywistej kinematyki.'),('Uwarunkować zakres kliniczny','Dokumentacja SCAI-SCI nie daje surowego RGB i wymaga credentialed access; dostęp do plików nie został potwierdzony.'),('Zabezpieczyć wariant minimalny','MoVi i kontrolowane zmiany ruchu umożliwiają pracę bez rekrutacji pacjentów; nie zastępują walidacji klinicznej.'),('Oddzielić kalibrację od testu','Demonstrator dopasowuje model na odrębnych próbkach i jawnie zakłada znaną fazę.')]),
dict(folder='04_kontakt_z_podlozem',short='Kontakt z podłożem',tag='Najwięcej biomechaniki',title='Niepewny kontakt, lepszy pomiar',lead='Warunki fizyczne też bywają błędne. Sprawdź ich wpływ na trajektorię.',refs=['R04','R05','R09','R10','R13','R15','R16','R17','R28'],steps=[('Wideo i podłoże','kamera · skala · płaszczyzna'),('Rekonstrukcja','poza lokalna · root'),('Kontakt','prawdopodobieństwo + jakość'),('Solver świata','trajektoria · miękkie warunki'),('Interwencje','kontakt · podłoże · czas'),('Raport','poślizg + błąd wymachu')],queries=['WHAM reconstructing world-grounded humans accurate 3D motion CVPR 2024 contact','site:openaccess.thecvf.com PhysPT Physics-aware Pretrained Transformer 2024','AddBiomechanics dataset automated marker based motion capture 2024 2025','site:openaccess.thecvf.com 2025 human pose physics uncertainty contact'],decisions=[('Odnieść się do WHAM i PhysPT','Wykorzystanie kontaktu i fizyki już istnieje. Wkład zawężono do niepewnych założeń i audytu.'),('Nie mylić mocap z RGB','AddBiomechanics wspiera testy kinematyka–kontakt, lecz nie przyjęto dostępności filmów do pełnego pipeline.'),('Zacząć od statycznej kamery','Jednoczesne rozwiązanie skali, kamery, sił i kontaktu byłoby zbyt szerokie na minimalny zakres.'),('Nie optymalizować wyłącznie poślizgu','Demo ujawnia, że twardy kontakt może ograniczyć poślizg kosztem gorszej rekonstrukcji wymachu.')]),
dict(folder='05_aktywna_ergonomia',short='Aktywna ergonomia',tag='Najbardziej aplikacyjna',title='Którą obserwację dodać?',lead='Niepewność oceny wskazuje, gdzie naprawdę warto poprawić pomiar.',refs=['R06','R13','R18','R20','R21','R22','R24'],steps=[('Wideo i kontekst','ciało · dłonie · obciążenie'),('Hipotezy pozy','niepewność + biomechanika'),('Ocena','reguły → rozkład wyników'),('Wartość informacji','korzyść / koszt obserwacji'),('Nowy pomiar','punkt / widok / kontekst'),('Aktualizacja','powrót do estymacji i oceny')],queries=['human pose estimation counterfactual explanation biomechanics ergonomics RULA 2024 2025','RULA survey method investigation work related upper limb disorders 1993 McAtamney Corlett doi','"Machine Learning and Explainable Artificial Intelligence Using Counterfactual Explanations for Evaluating Posture Parameters" authors','"Ergonomic postural assessment using a new open-source human pose estimation technology" authors'],decisions=[('Przejść od oceny do aktywnego pomiaru','Automatyczna ergonomia i kontrfaktyczne objaśnienia istnieją; wkład ma dotyczyć wartości dodatkowej obserwacji.'),('Oddzielić reguły od wizji','RULA wymaga danych kontekstowych i obserwacji nadgarstka; braków nie wolno wypełniać zerem.'),('Chronić rekonstrukcję przed zmianą celu','Wynik ergonomiczny nie może wymuszać sztucznie niższego ryzyka przez zmianę estymowanej pozy.'),('Nazwać demo zgodnie z zakresem','Użyto skali testowej 0–2, nie tabel RULA. Kod weryfikuje wybór pomiaru, nie pełną ocenę ergonomiczną.')])
]

CSS='''
:root{--ink:#183045;--muted:#5e7080;--paper:#f5f6f2;--card:#fff;--accent:#147a79;--line:#dce4e3;--warm:#e67b55;--code:#edf3f4}*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:36px}body{margin:0;background:var(--paper);color:var(--ink);font-family:Inter,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-size:16px;line-height:1.8}a{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:3px}a:hover{color:var(--warm)}.topbar{padding:18px 5vw;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:20px;background:var(--paper)}.brand{font-size:12px;font-weight:800;letter-spacing:.15em;text-transform:uppercase}.controls{display:flex;gap:10px}button{border:1px solid var(--line);border-radius:50px;background:var(--card);color:var(--ink);padding:8px 15px;cursor:pointer;font:inherit;font-size:12px}.hero{padding:64px 8vw 58px;max-width:1600px;margin:auto;background:radial-gradient(ellipse at 85% 5%,#cce9e0 0,transparent 54%)}.eyebrow{font-size:12px;font-weight:800;letter-spacing:.15em;color:var(--accent);text-transform:uppercase}.hero h1{font-family:Georgia,serif;font-weight:500;font-size:clamp(36px,4.2vw,65px);line-height:1.09;max-width:1020px;margin:20px 0 25px;letter-spacing:-.035em}.hero .lead{font-size:20px;max-width:780px;color:var(--muted);line-height:1.5}.chips{display:flex;flex-wrap:wrap;gap:9px;margin-top:25px}.chip{border:1px solid #b5cfca;padding:5px 12px;border-radius:30px;font-size:12px;background:#ffffff90}.layout{display:grid;grid-template-columns:250px minmax(0,940px);gap:50px;max-width:1350px;margin:auto;padding:40px 34px 80px}.sidebar{align-self:start;position:sticky;top:25px;max-height:94vh;overflow:auto}.sidebar label{font-size:11px;letter-spacing:.12em;font-weight:800;text-transform:uppercase}.toc{font-size:12px;line-height:1.5}.toc ul{list-style:none;padding:0}.toc ul ul{padding-left:12px}.toc li{margin:10px 0}.toc a{color:var(--muted);text-decoration:none}.toc a.active{color:var(--accent);font-weight:750}.sidebar .back{display:block;margin-top:26px;font-size:13px}.main{min-width:0;background:var(--card);padding:40px 48px;border:1px solid var(--line);border-radius:18px;box-shadow:0 12px 40px #17304406}.main h1{display:none}.main h2{font-family:Georgia,serif;font-size:30px;line-height:1.25;font-weight:500;letter-spacing:-.02em;margin:55px 0 20px;padding-top:20px;border-top:1px solid var(--line)}.main h2:first-of-type{margin-top:32px}.main h3{font-size:19px;margin-top:32px}.main p{margin:17px 0}.main strong{font-weight:720}.main blockquote{margin:25px 0;padding:16px 23px;border-left:4px solid var(--accent);background:#edf6f2;border-radius:0 10px 10px 0;font-size:14px}.main blockquote p{margin:3px 0}.table-wrap{overflow-x:auto;margin:25px 0;border:1px solid var(--line);border-radius:9px}table{border-collapse:collapse;width:100%;font-size:13px;line-height:1.6}th{text-align:left;background:var(--ink);color:white;font-weight:650;padding:13px 14px}td{padding:13px 14px;border-bottom:1px solid var(--line);vertical-align:top}tr:nth-child(even) td{background:#f7faf9}tr:last-child td{border:0}pre{background:var(--code);border:1px solid var(--line);border-radius:9px;padding:20px;overflow:auto;line-height:1.6;font-size:12px}code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}p code,td code,li code{font-size:.85em;background:var(--code);padding:2px 4px;border-radius:3px}.main img{width:100%;height:auto;border:1px solid var(--line);border-radius:12px;margin:18px 0}.main ul,.main ol{padding-left:24px}.main li{margin:9px 0}.main a[href^="https"]{overflow-wrap:anywhere}.footer{padding:25px 8vw 50px;color:var(--muted);font-size:12px;border-top:1px solid var(--line)}.reading-progress{position:fixed;top:0;height:3px;width:0;z-index:100;background:var(--warm)}body.night{--ink:#e1e9ec;--muted:#a7b7c0;--paper:#101c25;--card:#152630;--accent:#6fd2bb;--line:#2c424c;--code:#1b323e}body.night .hero{background:radial-gradient(ellipse at 85% 5%,#214e45 0,transparent 54%)}body.night .chip{background:#142731}body.night blockquote,body.night tr:nth-child(even) td{background:#1b3439}body.night th{background:#294650}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:20px}.card{padding:26px;background:var(--card);border:1px solid var(--line);border-radius:15px}.card h2{font-family:Georgia,serif;font-size:26px;line-height:1.2}.card p{color:var(--muted);font-size:14px}.card .number{font-size:40px;color:var(--accent);font-family:Georgia,serif}.card a{display:inline-block;margin-right:15px;font-size:13px}.landing{max-width:1240px;margin:auto;padding:35px}.notice{padding:20px;border-left:4px solid var(--warm);background:var(--card);margin-bottom:30px}
@media(max-width:1000px){.layout{grid-template-columns:1fr;gap:20px;padding:20px}.sidebar{position:static;max-height:none}.sidebar .toc{display:none}.sidebar label{display:none}.sidebar .back{margin:0}.main{padding:26px}.hero{padding:42px 25px}.hero h1{font-size:42px}}@media(max-width:520px){body{font-size:15px}.main{padding:20px 18px}.hero h1{font-size:35px}.hero .lead{font-size:17px}.topbar{padding:14px 20px}.brand{font-size:10px}.controls button{padding:6px 10px}.main h2{font-size:27px}.layout{padding:12px}.landing{padding:18px}}
@media print{.topbar,.sidebar,.controls,.reading-progress{display:none}.hero{padding:15px 0;background:none}.hero h1{font-size:32px}.layout{display:block;padding:0}.main{box-shadow:none;border:0;padding:0}.main h2{break-after:avoid}.main img,tr,blockquote{break-inside:avoid}body{font-size:10pt;line-height:1.55;background:white;color:#111}.table-wrap{overflow:visible}a{color:#153e4b}pre{white-space:pre-wrap} .footer{padding:20px 0}}
'''
JS='''document.getElementById('theme').addEventListener('click',()=>document.body.classList.toggle('night'));document.getElementById('print').addEventListener('click',()=>window.print());const bar=document.querySelector('.reading-progress');window.addEventListener('scroll',()=>{let d=document.documentElement;bar.style.width=(100*d.scrollTop/Math.max(1,d.scrollHeight-d.clientHeight))+'%'});const hs=document.querySelectorAll('article h2');if('IntersectionObserver' in window){let o=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){document.querySelectorAll('.toc a').forEach(a=>a.classList.toggle('active',a.getAttribute('href')==='#'+e.target.id))}})},{rootMargin:'-8% 0px -65% 0px'});hs.forEach(h=>o.observe(h))}'''

def write(path,text):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text,encoding='utf-8')

def pipeline(meta):
    pieces=['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="580" viewBox="0 0 1320 580" role="img" aria-labelledby="title desc">',f'<title id="title">Pipeline: {html.escape(meta["short"])}</title>','<desc id="desc">Sześć etapów planowanego pełnego systemu. Jest to architektura projektu, nie deklaracja ukończenia implementacji.</desc>','<defs><marker id="arr" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="#147a79"/></marker></defs>','<rect width="1320" height="580" rx="24" fill="#f2f7f5"/>','<text x="40" y="48" font-family="sans-serif" font-size="17" fill="#147a79" letter-spacing="3">ARCHITEKTURA DOCELOWA · WIZJA IMPLEMENTACJI</text>']
    positions=[(40,85),(480,85),(920,85),(920,330),(480,330),(40,330)]
    for i,((title,desc),(x,y)) in enumerate(zip(meta['steps'],positions)):
        pieces.extend([f'<rect x="{x}" y="{y}" width="360" height="170" rx="15" fill="white" stroke="#cbded7"/>',f'<text x="{x+24}" y="{y+42}" font-size="24" font-family="sans-serif" fill="#147a79">0{i+1}</text>',f'<text x="{x+24}" y="{y+85}" font-size="24" font-weight="600" font-family="sans-serif" fill="#183045">{html.escape(title)}</text>'])
        for j,line in enumerate(textwrap.wrap(desc,34)):
            pieces.append(f'<text x="{x+24}" y="{y+117+j*23}" font-size="17" font-family="sans-serif" fill="#5e7080">{html.escape(line)}</text>')
    for d in ['M405,170 H467','M845,170 H907','M1100,263 V317','M913,415 H852','M473,415 H412']:
        pieces.append(f'<path d="{d}" fill="none" stroke="#147a79" stroke-width="3" marker-end="url(#arr)"/>')
    pieces.append('<text x="40" y="550" font-size="16" font-family="sans-serif" fill="#5e7080">Każdy etap ma jawne wejście, wyjście, jednostki i artefakt do kontroli.</text></svg>')
    write(ROOT/meta['folder']/'wizualizacje/pipeline.svg',''.join(pieces))

def bibliography(refs):
    out=['## Literatura i źródła','Źródła dobrano problemowo; nie jest to kompletny przegląd systematyczny. Data weryfikacji: '+DATE+'. Status odczytu i ograniczenia zapisano również w osobnym folderze `research`.']
    for rid in refs:
        s=REGISTRY[rid]
        out.append(f'- **{rid}.** {s["authors"]} ({s["year"]}). [{s["title"]}]({s["url"]}). {s["venue"]}. Status: {s["verification"]}.')
    return '\n\n'.join(out)

def cite(md):
    return re.sub(r'\[(R\d\d)\](?!\()',lambda m:f'[{m[1]}]({REGISTRY[m[1]]["url"]})',md)

def render(md,path,title,lead,tag='Koncepcja pracy magisterskiej'):
    engine=markdown.Markdown(extensions=['tables','fenced_code','toc','sane_lists'],extension_configs={'toc':{'toc_depth':'2-2'}})
    content=engine.convert(md)
    content=re.sub(r'<img ([^>]*?)src="([^"]+)"([^>]*)>',lambda m:embed_image(m,path.parent),content)
    content=content.replace('<table>','<div class="table-wrap"><table>').replace('</table>','</table></div>')
    doc=f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} · Biomechanika × XAI</title><meta name="description" content="{html.escape(lead)}"><style>{CSS}</style></head><body><div class="reading-progress"></div><header class="topbar"><span class="brand">Biomechanika × wizja × wyjaśnialność</span><div class="controls"><button id="theme" aria-label="Zmień motyw">◐ Motyw</button><button id="print">Drukuj / PDF</button></div></header><section class="hero"><div class="eyebrow">{html.escape(tag)} / {DATE}</div><h1>{html.escape(title)}</h1><p class="lead">{html.escape(lead)}</p><div class="chips"><span class="chip">Pełny raport</span><span class="chip">Research + architektura</span><span class="chip">Wyniki syntetyczne oznaczone</span><span class="chip">Działa offline</span></div></section><div class="layout"><aside class="sidebar"><label>W tym raporcie</label>{engine.toc}<a class="back" href="../../index.html">← Wszystkie koncepcje</a><a class="back" href="raport.md">Wariant Markdown ↗</a></aside><article class="main">{content}</article></div><footer class="footer">Opracowanie koncepcyjne · {DATE} · Źródła pierwotne i jawne ograniczenia. Wykresy z demonstratorów nie przedstawiają wyników pełnych systemów RGB. HTML zawiera wszystkie ilustracje, style i skrypty lokalnie.</footer><script>{JS}</script></body></html>'''
    write(path,doc)

def embed_image(match,base):
    url=match[2]
    if re.match(r'https?://|data:',url):return match[0]
    p=(base/url).resolve()
    mime='image/svg+xml' if p.suffix=='.svg' else 'image/png'
    encoded=base64.b64encode(p.read_bytes()).decode()
    return f'<img {match[1]}src="data:{mime};base64,{encoded}"{match[3]}>'

def demo_results(i,m):
    tables=[]
    if i==0:
        tables=[('Średni błąd dwóch punktów 2D',f'{m["raw_error_mm"]:.2f} mm',f'{m["corrected_error_mm"]:.2f} mm'),('Średni błąd długości segmentów',f'{m["raw_bone_error_mm"]:.2f} mm',f'{m["corrected_bone_error_mm"]:.2f} mm')]
        intro='**Zmierzone w demonstratorze:** 64 klatki, dwusegmentowa noga 2D o znanych długościach, zwiększony szum w kolanie i stałe ziarno 20261018. Jednostki wynikają z generatora w metrach. To nie jest MPJPE pełnego ciała.'
        after=f'Po wyłączeniu ograniczenia długości wynik przesuwa się średnio o {m["ablation_displacement_mm"]["dlugosc"]:.2f} mm, a po wyłączeniu regularności czasowej o {m["ablation_displacement_mm"]["czas"]:.2f} mm. Wyłączenie zakresu kątów daje {m["ablation_displacement_mm"]["zakres"]:.2f} mm: ograniczenie w tym przykładzie jest nieaktywne. Te wpływy nie sumują się do całej korekty. Znane długości i prosty generator ułatwiają zadanie; nie jest to dowód poprawy dla dowolnego filmu.'
    elif i==1:
        intro='**Zmierzone w demonstratorze:** 400 niezależnych sekwencji kalibracyjnych i 400 testowych, każda po 40 klatek i 3 kąty; ziarno 20261018. Zależność czasowa występuje wewnątrz sekwencji, nie między nimi.'
        tables=[('Pokrycie całej sekwencji, poziom nominalny 90%',f'{100*m["naive_sequence_coverage"]:.2f}% (przedział punktowy)',f'{100*m["calibrated_sequence_coverage"]:.2f}% (kalibracja sekwencji)'),('Średnia pełna szerokość przedziału','—',f'{m["mean_interval_width_deg"]:.2f}°'),('Pokrycie po zwiększeniu szumu ×1,8','Brak ponownej kalibracji',f'{100*m["shifted_sequence_coverage"]:.2f}%')]
        after='Naiwny przedział jest projektowany dla pojedynczej wartości, więc nie należy oczekiwać 90% pokrycia wszystkich 120 wartości jednocześnie; dodatkowo jego skala jest celowo niedoszacowana. Wynik obrazuje różnicę celu kalibracji oraz utratę wiarygodności po zmianie rozkładu. Szerokość zbiorów pokazuje cenę pokrycia. Nie dowodzi gwarancji dla rzeczywistych użytkowników.'
    elif i==2:
        intro='**Zmierzone w demonstratorze:** dwa syntetyczne przebiegi zgięcia kolan; 80 próbek kalibracji, 160 próbek testu i znana faza. Ziarno 20261018. Parametry wybrano tak, aby istniała rzeczywista asymetria.'
        tables=[('MAE kątów',f'{m["generic_mae_deg"]:.2f}° — prior populacyjny',f'{m["personalized_mae_deg"]:.2f}° — osobniczy'),('Bias różnicy ROM między stronami',f'{m["generic_asymmetry_bias_deg"]:.2f}°',f'{m["personalized_asymmetry_bias_deg"]:.2f}°'),('MAE surowej obserwacji',f'{m["raw_mae_deg"]:.2f}°','Wspólne wejście obu metod')]
        after='ROM oznacza tutaj podwójną amplitudę dopasowanej harmonicznej, a nie ekstremum zaszumionych punktów. Sztywny wzorzec populacyjny pogarsza MAE względem surowej obserwacji. To kontrolowany przykład możliwego biasu; nie jest klinicznym eksperymentem ani dowodem, że personalizacja zawsze pomaga.'
    elif i==3:
        intro='**Zmierzone w demonstratorze:** 180 klatek przy 30 FPS, jedna współrzędna stopy i celowo fałszywy kontakt w sześciu klatkach wymachu; ziarno 20261018. Wysokość stopy użyta przez wariant miękki jest znana z generatora.'
        tables=[('Prędkość stopy w prawdziwej fazie podporu',f'{m["hard_slip_mm_s"]:.2f} mm/s — twardy kontakt',f'{m["soft_slip_mm_s"]:.2f} mm/s — miękki'),('RMSE w prawdziwej fazie wymachu',f'{m["hard_swing_rmse_mm"]:.2f} mm',f'{m["soft_swing_rmse_mm"]:.2f} mm'),('Globalny RMSE całej trajektorii',f'{m["raw_global_rmse_mm"]:.2f} mm — wejście',f'{m["soft_global_rmse_mm"]:.2f} mm — miękki')]
        after=f'Surowa trajektoria ma poślizg {m["raw_slip_mm_s"]:.2f} mm/s: różniczkowanie dodanego szumu silnie powiększa tę miarę. Jej RMSE wymachu wynosi {m["raw_swing_rmse_mm"]:.2f} mm. Twardy kontakt daje nieco mniejszy poślizg niż miękki, lecz większy błąd wymachu niż wejście. Nie należy przedstawiać tego eksperymentu jako pełnej symulacji dynamiki człowieka.'
    else:
        intro='**Zmierzone w demonstratorze:** niezależne niepewności dwóch kątów, testowa klasa 0–2 i 8000 próbek Monte Carlo dla każdej z dwóch możliwych obserwacji; ziarno 20261018. Progi 20° i 45° służą wyłącznie przykładowi — nie implementują tabel RULA.'
        tables=[('Entropia rozkładu oceny',f'{m["prior_entropy_bits"]:.3f} bit',f'{m["posterior_entropy_bits"]:.3f} bit po pomiarze'),('Oczekiwana informacja / koszt: tułów',f'{m["utility"][0]:.3f}','Wybrany pomiar'),('Oczekiwana informacja / koszt: ramię',f'{m["utility"][1]:.3f}','Niewybrany pomiar')]
        after='Wybrano pomiar tułowia. Rozkład klas przed pomiarem wynosi '+', '.join(f'{100*p:.1f}%' for p in m['prior_class_probabilities'])+', a po nim '+', '.join(f'{100*p:.1f}%' for p in m['posterior_class_probabilities'])+'. Przykład pokazuje wybór i aktualizację, lecz sam spadek entropii nie dowodzi poprawy trafności. Demonstrator nie jest oceną stanowiska pracy.'
    rows='\n'.join('| '+' | '.join(row)+' |' for row in tables)
    return intro+'\n\n| Miara | Wariant / przed | Wariant / po |\n|---|---|---|\n'+rows+'\n\n'+after+'\n\nPełne liczby i parametry: [metryki.json](../demo/wyniki/metryki.json); dane do odtworzenia: [dane.npz](../demo/wyniki/dane.npz).'

def run_instructions(meta):
    return f'''Uruchomienie dołączonego kodu z katalogu danej koncepcji (Python 3.12):

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r demo/requirements.txt
python demo/demo.py --seed 20261018
```

W Windows aktywacja: `.venv\\Scripts\\activate`. Instalacja zależności wymaga dostępu do repozytorium pakietów; samo demo po instalacji działa offline, bez GPU i kont. [Kod](../demo/demo.py) zapisuje `demo/wyniki/metryki.json`, `dane.npz`, `eksperyment.svg` i `eksperyment.png`. [Log wykonanego uruchomienia](../demo/uruchomienie.txt) dokumentuje faktyczne wykonanie w Pythonie 3.12.14. Piny użyte w pakiecie: NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8.

Pełny system ma dodatkowo zapisywać `run_id`, hash konfiguracji, commit kodu, hash checkpointu, wersję danych, podział osób, FPS, jednostki, układ współrzędnych oraz błędy każdego etapu. Są to wymagania docelowe, a nie funkcje już zaimplementowane w demonstratorze.'''

def research(meta):
    base=ROOT/meta['folder']/'research'
    refs=meta['refs']
    selected=[REGISTRY[r] for r in refs]
    write(base/'zrodla.json',json.dumps({'verified_on':'2026-10-18','scope':'problem-oriented review; not systematic or exhaustive','sources':selected},ensure_ascii=False,indent=2)+'\n')
    with (base/'macierz_dowodow.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['id','title','authors','year','venue','url','verification','finding','limit']);w.writeheader();w.writerows(selected)
    querylog={'date':'2026-10-18','engine':'web search connector','queries':meta['queries'],'followup':'Otwarcia stron pierwotnych, sprawdzenie metadanych, metod, modalności danych i ograniczeń dostępu; zakres odczytu per źródło w zrodla.json.'}
    write(base/'zapytania.json',json.dumps(querylog,ensure_ascii=False,indent=2)+'\n')
    steps='\n\n'.join(f'{i+1}. **{a}.** {b}' for i,(a,b) in enumerate(meta['decisions']))
    ev='\n'.join(f'| [{r}]({REGISTRY[r]["url"]}) | {REGISTRY[r]["finding"]} | {REGISTRY[r]["limit"]} |' for r in refs)
    queries='\n'.join(f'- `{q}`' for q in meta['queries'])
    log=f'''# Historia researchu i analizy — {meta['short']}

Data: **{DATE}**. Jest to audytowalny zapis wykonanych działań, selekcji źródeł i decyzji projektowych. Dokumentuje źródła i uzasadnienia decyzji; nie jest kompletnym przeglądem systematycznym.

## Pytanie i zakres przeglądu

{meta['lead']} Szukano najbliższych prac, danych umożliwiających eksperyment oraz ograniczeń, które mogłyby unieważnić deklarację nowości lub wykonalności.

## Wykonane kroki

1. Wyszukano prace za pomocą zapytań anglojęzycznych poniżej, w tym publikacje z lat 2025–2026.
2. Wybrano publikacje pierwotne, strony wydawców, oficjalne projekty i dokumentację zbiorów. Agregatory służyły najwyżej do odkrywania; nie stanowią podstawy końcowych twierdzeń.
3. Sprawdzono najbliższe metody oraz rozdzielono opublikowane rezultaty, proponowane hipotezy i wyniki syntetycznego kodu.
4. Zapisano warunki eksperymentów i zakres niepewności dostępu do danych. Nie pobierano ograniczonych zbiorów ani wag modeli.
5. Zaimplementowano mechanizm demonstracyjny, uruchomiono go ze stałym ziarnem i użyto rzeczywistych plików wynikowych do tabel oraz wykresów.
6. Z tego samego tekstu zbudowano pełny Markdown i samodzielny HTML; źródła oraz ograniczenia są obecne w obu.
7. Na prośbę użytkownika dodano na końcu raportu przykład aplikacji produkcyjnej: odbiorców, scenariusz użycia, funkcje powiązane z metodą, zakres pierwszej wersji, architekturę i miary wartości produktu. To propozycja projektowa; nie przeprowadzono dodatkowego badania rynku ani testów tej aplikacji.

## Zapytania rzeczywiście użyte w researchu tego kierunku

{queries}

Zapytania były częścią szerszych serii obejmujących kilka koncepcji. Lista nie oznacza osobnej sesji wyszukiwarki dla każdego raportu. Brak dokładnych czasów poszczególnych wyszukiwań; nie dopisano fikcyjnych timestampów ani liczby wszystkich przejrzanych rekordów.

## Decyzje wynikające z przeglądu

{steps}

## Macierz: dowód → ograniczenie wniosku

| Źródło | Ustalenie wspierane źródłem | Granica interpretacji |
|---|---|---|
{ev}

## Kryteria włączenia i odrzucenia

Włączano źródła bezpośrednio dotyczące algorytmu, metodologii, danych lub oceny wyjaśnień. Wykluczono marketingowe streszczenia jako dowód jakości naukowej, niesprawdzone rankingi modeli i źródła, których data wykraczałaby poza 18.10.2026. Preprinty oznaczono jako preprinty. Nie twierdzimy, że „brak znalezienia” oznacza „brak publikacji”.

Odrzucono wspólne dla wszystkich kierunków pomysły na wkład ograniczony do połączenia gotowego estymatora, filtra i wykresu. Pozostawiono hipotezę, którą da się obalić, minimalny działający zakres i konkretne ablacje. Nie zadeklarowano treningu dużego modelu ani wdrożenia klinicznego.

## Ograniczenia dostępu i sprawdzenia

Zakres odczytu różni się między pozycjami: część zweryfikowano w tekście metody i wyników, część w oficjalnym abstrakcie lub dokumentacji. Szczegóły podano w `zrodla.json`. Niektóre strony CVF zwracały 403, MDPI 429, a PMC CAPTCHA; korzystano z oficjalnych wersji arXiv lub indeksowanego abstraktu, bez omijania kontroli dostępu. Nie przeprowadzono metaanalizy ani reprodukcji cudzych benchmarków. Artykułów nie skopiowano do pakietu.

Nowość pozostaje hipotezą projektową. Przed rejestracją tematu trzeba uzupełnić cytowania w przód, przeczytać pełne najbliższe prace i zweryfikować bieżące repozytoria oraz licencje checkpointów. Każdy wynik rzeczywisty wymaga pozyskania referencji i audytu mapowania stawów.

## Powiązane artefakty

- [Raport Markdown](../raport/raport.md) i [HTML](../raport/raport.html).
- [Kod demonstratora](../demo/demo.py), [log](../demo/uruchomienie.txt) i [metryki](../demo/wyniki/metryki.json).
- [Rejestr źródeł](zrodla.json), [macierz CSV](macierz_dowodow.csv) i [zapytania](zapytania.json).
'''
    write(base/'historia_analizy_i_researchu.md',log)

for i,meta in enumerate(META):
    pipeline(meta)
    m=json.loads((ROOT/meta['folder']/'demo/wyniki/metryki.json').read_text())
    src=(ROOT/'narzedzia/tresci'/f'{meta["folder"]}.md').read_text()
    md=src.replace('{{DEMO_RESULTS}}',demo_results(i,m)).replace('{{RUN_INSTRUCTIONS}}',run_instructions(meta)).replace('{{BIBLIOGRAPHY}}',bibliography(meta['refs'])).replace('{{FIGURE_DEMO}}','## Wizualizacja wykonanego demonstratora\n\n![Dane syntetyczne: wykres mechanizmu i jego ograniczeń. Wszystkie kluczowe liczby oraz interpretację podano również w sekcji „Najważniejsze wyniki”.](../demo/wyniki/eksperyment.svg)\n\nWykres został wygenerowany z dołączonego kodu. Wszystkie dane wejściowe do odtworzenia znajdują się w `demo/wyniki/dane.npz`.')
    md=cite(md)
    write(ROOT/meta['folder']/'raport/raport.md',md)
    render(md,ROOT/meta['folder']/'raport/raport.html',meta['title'],meta['lead'],f'{i+1:02d} / {meta["tag"]}')
    research(meta)
    readme=f'# {meta["short"]} — demonstrator\n\n'+run_instructions(meta).replace('../demo/','')+'\n\n## Ograniczenie\n\nTo eksperyment syntetyczny centralnego mechanizmu; nie pełny pipeline RGB. Wyniki opisano w [raporcie](../raport/raport.md).\n'
    write(ROOT/meta['folder']/'demo/README.md',readme)

guide_src=ROOT/'narzedzia/tresci/00_przewodnik.md'
if guide_src.exists():
    guide=guide_src.read_text().replace('{{BIBLIOGRAPHY}}',bibliography(list(REGISTRY)))
    guide=cite(guide)
    write(ROOT/'00_przewodnik/raport/raport.md',guide)
    render(guide,ROOT/'00_przewodnik/raport/raport.html','Pięć dróg do wiarygodnej estymacji pozy','Porównanie koncepcji, mapa literatury, plan wdrożenia i przewodnik po wynikach demonstratorów.','Przewodnik decyzyjny')

cards=''.join(f'<section class="card"><div class="number">0{i+1}</div><div class="eyebrow">{m["tag"]}</div><h2>{m["title"]}</h2><p>{m["lead"]}</p><a href="{m["folder"]}/raport/raport.html">Czytaj HTML →</a><a href="{m["folder"]}/raport/raport.md">Markdown</a><p><a href="{m["folder"]}/research/historia_analizy_i_researchu.md">Historia researchu</a> · <a href="{m["folder"]}/demo/demo.py">Kod demo</a></p></section>' for i,m in enumerate(META))
landing=f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Biomechanika × XAI — pięć koncepcji magisterskich</title><style>{CSS}</style></head><body><header class="topbar"><span class="brand">Research dossier / {DATE}</span><a href="00_przewodnik/raport/raport.html">Przewodnik i porównanie →</a></header><section class="hero"><div class="eyebrow">Wizja komputerowa · biomechanika · wyjaśnialność</div><h1>Pięć dróg do wiarygodnej estymacji pozy.</h1><p class="lead">Ambitne pytania badawcze, architektury możliwe do wdrożenia i wykonane demonstratory. Każdy kierunek ma pełny raport HTML i Markdown oraz osobny zapis researchu.</p><div class="chips"><span class="chip">5 koncepcji</span><span class="chip">28 źródeł w rejestrze</span><span class="chip">5 uruchomionych demo</span><span class="chip">10 wizualizacji w raportach</span></div></section><main class="landing"><div class="notice"><strong>Zacznij od przewodnika.</strong> <a href="00_przewodnik/raport/raport.html">Porównaj zakres, nowość i ryzyka</a>. Rekomendowany punkt startu: audyt korekty. Wszystkie wyniki własne w pakiecie pochodzą z danych syntetycznych; pełne systemy RGB są planem prac.</div><div class="cards">{cards}</div><p><a href="00_przewodnik/raport/raport.md">Przewodnik Markdown</a> · <a href="00_przewodnik/research/rejestr_zrodel.json">Pełny rejestr źródeł</a> · <a href="README.md">Instrukcja pakietu</a></p></main><footer class="footer">Raporty HTML działają bez internetu. Linki do publikacji wymagają połączenia. Uruchamianie demonstratorów wymaga Pythona i trzech bibliotek.</footer></body></html>'''
write(ROOT/'index.html',landing)
write(ROOT/'00_przewodnik/research/rejestr_zrodel.json',json.dumps({'date':'2026-10-18','sources':list(REGISTRY.values())},ensure_ascii=False,indent=2)+'\n')
all_queries=[]
for m in META:
    all_queries.extend({'concept':m['folder'],'query':q} for q in m['queries'])
write(ROOT/'00_przewodnik/research/zapytania.json',json.dumps({'date':'2026-10-18','queries':all_queries},ensure_ascii=False,indent=2)+'\n')
write(ROOT/'narzedzia/requirements-build.txt','markdown==3.8.2\n')
print('Built 5 reports, guide, index, and separate research registers.')
