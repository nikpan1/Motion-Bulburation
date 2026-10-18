from pathlib import Path
import sys,json,csv,re,html
from render import ROOT,DATE,CSS,JS,write,pipeline,render
from sources import SOURCES,QUERIES
META=[
 dict(folder='06_fazy_i_roznice',short='PhaseLens',title='Które fragmenty naprawdę sobie odpowiadają?',tag='Najlepszy punkt startu',lead='Wyjaśnienie różnicy po rozdzieleniu przebiegu ruchu i tempa.',refs=['S01','S02','S03','S04','S05','S12','S13','S14','S15'],steps=[('Dwa nagrania','Referencja i wykonanie użytkownika'),('Poza i widoczność','Wspólny szkielet i maski jakości'),('Uczona reprezentacja','Osobny tor fazy i tor wykonania'),('Korespondencja','Ścieżka, pominięcia, niepewność'),('Ocena różnic','Ciało × faza; ruch oraz czas'),('Dowód i feedback','Dwa klipy, interwencja, uwaga')],queries=[0,1,6,10],decision='Wydzielono ocenę przebiegu czasu, aby elastyczne dopasowanie nie usuwało błędów czasowych.',risk='umiarkowane',axis='Dopasowanie faz',app='PhaseLens Coach',demo='Klasyczne DTW, lokalizacja pozostałej różnicy; bez treningu encodera.'),
 dict(folder='07_minimalna_korekta',short='MotionPatch',title='Jaka najmniejsza zmiana ma sens?',tag='Najbardziej ambitna wizualizacja',lead='Wyjaśnienie jako oszczędna edycja ruchu użytkownika, kontrolowana niezależną oceną.',refs=['S06','S07','S08','S12','S13','S19'],steps=[('Referencja + ruch','Pozy obu osób i proporcje ciała'),('Dopasowanie faz','Porównywalne fragmenty wykonania'),('Kandydaci edycji','Prior ruchu; zachowanie tożsamości'),('Minimalna zmiana','Maska regionu i przedziału czasu'),('Walidator','Kinematyka i niezależna ocena'),('Animacja korekty','Przed/po, zachowane właściwości')],queries=[2,4,5],decision='Zawężono wkład do minimalności i wierności edycji; sama generacja korekty występuje już w literaturze.',risk='wysokie',axis='Kontrfaktyczna korekta',app='MotionPatch Studio',demo='PCA wyuczone na akceptowanych wariantach i rzadka edycja kanału; bez biomechaniki 3D.'),
 dict(folder='08_uzasadniony_feedback',short='EvidenceCoach',title='Czy każde zdanie ma pokrycie w ruchu?',tag='Najmocniejszy akcent na XAI',lead='Uczone pojęcia i dowody klatkowe przed generowaniem komentarza.',refs=['S06','S09','S10','S11','S12','S13','S16','S18','S20'],steps=[('Dwa filmy','Obserwacja, poza, maski jakości'),('Para reprezentacji','Korespondencja faz i części ciała'),('Uczone pojęcia','Wartość, lokalizacja, niepewność'),('Ocena i interwencje','Wpływ pojęć sprawdzany w modelu'),('Rejestr dowodów','Twierdzenie połączone z klatkami'),('Krótki komunikat','Tylko treści poparte dowodami')],queries=[2,12,13,14],decision='Oddzielono wierność wobec modelu, zgodność z obserwacją i zrozumiałość języka; nie są tym samym.',risk='umiarkowane / wysokie',axis='Wierność komunikatu',app='EvidenceCoach Review',demo='Uczenie liniowego bottlenecku i oceny oraz test interwencji; bez LLM.'),
 dict(folder='09_roznica_czy_perspektywa',short='FairMotion Compare',title='Różnica wykonania czy perspektywy?',tag='Najbliżej problemów wdrożenia',lead='Kontrola tego, które różnice model ignoruje, i czy nie usuwa przy tym ważnego sygnału.',refs=['S02','S12','S13','S14','S16','S21'],steps=[('Para obserwacji','Wideo i hipotezy rekonstrukcji'),('Struktura i kamera','Proporcje, widok, niepewność'),('Uczone czynniki','Zadanie, obserwacja, morfologia'),('Różnice wykonania','Ocena przy zachowaniu sygnału'),('Testy stabilności','Zmiany kamery i kontrprzykłady'),('Feedback selektywny','Uwaga, wyjaśnienie lub abstencja')],queries=[0,3,5,10],decision='Dodano kontrprzykład nadmiernej niezmienniczości oraz test zachowania błędów, zamiast samej redukcji odległości.',risk='wysokie',axis='Odporność i abstencja',app='FairMotion Home',demo='Wyuczona liniowa podprzestrzeń zakłóceń; nie rzeczywisty model perspektywy.'),
 dict(folder='10_intencja_trenera',short='IntentCoach',title='Co jest ważne dla tego trenera?',tag='Najciekawsza personalizacja celu',lead='Uczenie priorytetów z kilku porównań, bez pisania reguł dla każdej nazwy ćwiczenia.',refs=['S09','S12','S13','S14','S16','S17'],steps=[('Wzorzec i cel','Demonstracja i kontekst zadania'),('Porównywarka','Lokalne cechy różnic ruchowych'),('Model preferencji','Posterior priorytetów trenera'),('Wybór pytania','Oczekiwany przyrost informacji'),('Odpowiedź eksperta','Aktualizacja; powrót do modelu'),('Priorytet feedbacku','Jedna uwaga i jej uzasadnienie')],queries=[0,5,9,15],decision='Jawnie rozdzielono tryb jednej referencji od adaptacji wymagającej dodatkowych odpowiedzi trenera.',risk='umiarkowane technicznie',axis='Intencja i preferencje',app='IntentCoach Workspace',demo='Bayesowski model preferencji i aktywne pytania; respondent syntetyczny.')
]

def cite(s):
 return re.sub(r'\[(S\d\d(?:, S\d\d)*)\](?!\()',lambda m:', '.join(f'[{i}]({SOURCES[i]["url"]})' for i in m[1].split(', ')),s)

def bibliography(refs):
 return '## 11. Literatura i źródła\n\nPrzegląd problemowy, stan na **18.10.2026**. Zakres odczytu i ograniczenia są jawne; brak deklaracji kompletności przeglądu.\n\n'+'\n\n'.join(f'- **{k}.** {SOURCES[k]["authors"]} ({SOURCES[k]["year"]}). [{SOURCES[k]["title"]}]({SOURCES[k]["url"]}). {SOURCES[k]["venue"]}. Weryfikacja: {SOURCES[k]["verification"]}.' for k in refs)

def results(meta):
 m=json.loads((ROOT/meta['folder']/'demo/wyniki/metryki.json').read_text());mode=meta['folder'][:2]
 common='**Rzeczywiście zmierzone, lecz wyłącznie syntetyczne:** stałe ziarno 20261018, dane i kod w pakiecie. Jednostki sygnału są umowne, nie są stopniami ani centymetrami. '
 if mode=='06':
  text=common+'Dwa czterokanałowe sygnały (100 i 135 klatek) różnią się tempem i lokalną perturbacją jednego kanału.\n\n'
  rows=[('RMSE przy liniowym porównaniu czasu',f'{m["same_time_rmse"]:.4f}'),('RMSE po DTW',f'{m["aligned_rmse"]:.4f}'),('MAE korespondencji w jednostkach fazy 0–1',f'{m["phase_mae"]:.4f}'),('Kanał największej pozostałej różnicy',f'{m["largest_residual_channel"]} (prawda generatora: {m["true_fault_channel"]})')]
  tail='Spadek RMSE pokazuje działanie dopasowania, a nie skuteczność modelu trenerskiego. Pozostały największy sygnał trafia w zaburzony kanał. Nie wytrenowano encodera TCC/CARL, nie wykrywano klinicznych błędów ani nie zmierzono działania online. DTW jest komponentem bazowym proponowanego systemu.'
 elif mode=='07':
  text=common+'PCA nauczono na 180 akceptowanych wariantach; ruch testowy zawiera oddzielnie zachowany styl i wstrzyknięte lokalne odchylenie.\n\n'
  rows=[('RMSE wobec ukrytego ruchu bez błędu: przed',f'{m["rmse_before"]:.5f}'),('RMSE: edycja rzadka',f'{m["rmse_sparse"]:.5f}'),('RMSE: pełna projekcja PCA',f'{m["rmse_global"]:.5f}'),('Udział zmienionych współrzędnych: rzadka / pełna',f'{100*m["changed_fraction_sparse"]:.0f}% / {100*m["changed_fraction_global"]:.0f}%')]
  tail='Pełna projekcja osiąga mniejszy błąd, ale zmienia wszystkie kanały; wariant rzadki zmienia jeden. To kompromis, nie bezwarunkowa przewaga. Próg 1e-8 użyty do liczenia zmienionych wartości jest tolerancją numeryczną, nie regułą ćwiczenia. Generator zapewnia prostą strukturę ruchu. PCA nie zastępuje biomechanicznego walidatora.'
 elif mode=='08':
  text=common+'400 przykładów treningowych i 120 testowych; trzy pojęcia mają znane adnotacje z generatora. Wyuczono ich predyktor oraz wagi oceny.\n\n'
  rows=[('MAE natężenia pojęć',f'{m["concept_mae"]:.4f}'),('MAE po celowej zamianie znaczeń pojęć',f'{m["permuted_concept_mae"]:.4f}'),('MAE syntetycznej oceny',f'{m["score_mae"]:.4f}'),('Zmiana oceny: interwencja w pojęciu',f'{m["predicted_intervention_effect"]:.4f}'),('Zmiana oceny: interwencja w sygnale',f'{m["input_intervention_effect"]:.4f}')]
  tail='Oba rodzaje interwencji dają zbliżony wpływ w tym przykładzie; różnica wynosi '+f'{m["intervention_gap"]:.4f}'+'. Wersja z zamienionymi nazwami sprawdza, że etykiety pojęć mają znaczenie. Pojęcia są łatwo separowalne i pochodzą z generatora, więc wynik nie dowodzi ich odkrywania w rzeczywistym filmie. Nie wygenerowano komentarzy LLM ani nie przeprowadzono testu językowego.'
 elif mode=='09':
  text=common+'Na 180 parach wyuczono dwuwymiarową podprzestrzeń zakłóceń; test ma 200 par. Główny generator celowo oddziela błąd od zakłócenia.\n\n'
  rows=[('AUROC: dystans surowy',f'{m["raw_auc"]:.4f}'),('AUROC: po projekcji',f'{m["invariant_auc"]:.4f}'),('Średni dystans dla samego zakłócenia: przed / po',f'{m["nuisance_mean_raw"]:.3f} / {m["nuisance_mean_after"]:.3f}'),('Zachowany sygnał błędu w kontrprzykładzie',f'{100*m["overlap_error_retained_fraction"]:.2f}%')]
  tail='AUROC 1,0 wynika z łatwego, separowalnego generatora i nie jest wynikiem na filmach. W kontrprzykładzie błąd leży w kierunku uznanym za zakłócenie i zostaje praktycznie całkowicie usunięty. To kluczowe ograniczenie, a nie rezultat do ukrycia. Zakłócenia są liniowymi zmianami sygnału, nie fizyczną symulacją kamery.'
 else:
  text=common+'12 powtórzeń symulacji, po 400 niezależnych par testowych; stały ukryty profil preferencji, ale różne pule i zaszumione odpowiedzi. Poniżej zgodność z ukrytym rankingiem; nawias oznacza odchylenie standardowe między symulacjami, nie przedział ufności dla populacji trenerów.\n\n'
  rows=[(str(k)+' odpowiedzi',f'{100*a:.1f}% (±{100*sd:.1f}) aktywnie; {100*b:.1f}% (±{100*se:.1f}) losowo') for k,a,b,sd,se in zip(m['query_counts'],m['active_accuracy_mean'],m['random_accuracy_mean'],m['active_accuracy_sd'],m['random_accuracy_sd'])]
  tail='Aktywna selekcja szybciej odtwarza profil w tej symulacji. Wynik przy 20 pytaniach nie musi być wyższy niż przy 12 z powodu szumu i skończonej próby. Respondent jest modelem matematycznym, a trzy cechy są gotowymi syntetycznymi streszczeniami różnic. Nie zmierzono czasu ludzi, kosztu anotacji ani skuteczności pełnej porównywarki RGB.'
 text+='| Miara | Wynik demonstratora |\n|---|---|\n'+'\n'.join('| '+a+' | '+b+' |' for a,b in rows)
 return text+'\n\n'+tail+'\n\nPełne [metryki JSON](../demo/wyniki/metryki.json), [dane NPZ](../demo/wyniki/dane.npz) i [log uruchomienia](../demo/uruchomienie.txt) umożliwiają sprawdzenie liczb.'

def run(meta):
 return '''**Co można uruchomić już teraz:** [demo.py](../demo/demo.py) oraz [core.py](../demo/core.py) wykonują mechanizm opisany w sekcji wyników. To rzeczywisty kod, a nie pseudokod pełnego systemu. Polecenia `compare`, `edit`, `feedback` i `adapt` opisane wyżej są projektowanym API — nie zostały jeszcze zaimplementowane.

Z katalogu danej koncepcji:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r demo/requirements.txt
python demo/demo.py --seed 20261018
```

W Windows aktywacja: `.venv\\Scripts\\activate`. Po instalacji zależności demo działa offline na CPU, bez kont i danych z ograniczonym dostępem. Pakiet przetestowano w Pythonie 3.12.14 z NumPy 2.3.5, SciPy 1.17.0 i Matplotlib 3.10.8. Kod zapisuje dane, metryki oraz wykres SVG i PNG w `demo/wyniki`. Parametr `--out` pozwala zachować osobny katalog nowego uruchomienia.

Pełna implementacja powinna zapisywać wersję danych, podział osób i ćwiczeń, hash wag, konfigurację, jednostki, FPS i czasy etapów. Interfejs musi rozróżniać różnicę obserwowaną, ocenę jej znaczenia i zalecenie. Jedna demonstracja jest wejściem podczas użycia; nie oznacza uczenia całego modelu z jednego filmu.'''

def research(meta):
 base=ROOT/meta['folder']/'research';base.mkdir(parents=True,exist_ok=True)
 refs=[SOURCES[k] for k in meta['refs']]
 write(base/'zrodla.json',json.dumps({'verified_on':'2026-10-18','scope':'przegląd problemowy','sources':refs},ensure_ascii=False,indent=2))
 with (base/'macierz_dowodow.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(refs[0]));w.writeheader();w.writerows(refs)
 q=[QUERIES[i] for i in meta['queries']]
 write(base/'zapytania.json',json.dumps({'date':'2026-10-18','queries':q,'note':'Zapytania współdzielone w researchu pięciu koncepcji; bez fikcyjnych godzin. Dalsze otwarcia stron opisano w rejestrze.'},ensure_ascii=False,indent=2))
 md=f'''# Historia researchu — {meta['short']}

Data: **18.10.2026**. Audytowalny zapis źródeł, wykonanych działań i decyzji projektowych. Nie jest transkryptem prywatnego rozumowania ani pełnym przeglądem systematycznym.

## Pytanie badawcze

{meta['lead']}

## Wykonane działania

1. Przeszukano literaturę o porównywaniu demonstracji, temporal alignment, feedbacku i uczeniu reprezentacji. Zapytania poniżej wykonano w ramach wspólnego przeglądu; dalsze otwarcia objęły wydawców i oficjalne projekty.
2. Zweryfikowano bliskie systemy, zamiast przyjmować, że samo zestawienie filmu trenera z użytkownikiem jest nowe.
3. Sprawdzono modalności, etykiety i dostęp do danych. Oddzielono instrukcję ćwiczenia, ocenę globalną, lokalną adnotację błędu i preferencję eksperta.
4. Opracowano hipotezę, baseline'y, ablacje, granice generyczności i wymagane podziały eksperymentalne.
5. Zaimplementowano i uruchomiono demonstrator: {meta['demo']} Wyniki finalnego raportu pochodzą z pliku JSON, a nie z ręcznie dobranych liczb.
6. Z jednego źródła tekstowego wygenerowano pełne warianty Markdown i HTML oraz ilustracje. Dodano przykład aplikacji na końcu raportu. Nie przeprowadzono badania rynku ani wdrożenia produktu.

## Główna decyzja projektowa

{meta['decision']}

Wspólne ograniczenie: odchylenie od jednego wzorca nie oznacza samo w sobie niebezpiecznego błędu. Proponowany system uczy reprezentację na innych danych, a nowy film służy jako referencja podczas użycia. Nie wprowadzono tabel progów dla nazwanych ćwiczeń.

## Zapytania użyte w tym kierunku

'''+ '\n'.join('- `'+x+'`' for x in q)+'''

## Macierz dowodów i granic interpretacji

| Źródło | Ustalenie | Ograniczenie |
|---|---|---|
'''+ '\n'.join(f'| [{s["id"]}]({s["url"]}) | {s["finding"]} | {s["limit"]} |' for s in refs)+'''

## Korekty bibliograficzne i selekcja

TechCoach ma wcześniejszy preprint z innym tytułem i metadanymi; w raporcie cytowana jest publikacja AAAI 2026 ze strony wydawcy. MotionFix to SIGGRAPH Asia 2024. EFA cytowano w jednoznacznie zweryfikowanej wersji arXiv, bez przypisywania niesprawdzonego statusu czasopisma. W dokumentacji Fit3D występuje 47 ćwiczeń, podczas gdy abstrakt używa sformułowania „ponad 37”; nie ujednolicono tych liczb pozorną precyzją.

Wykluczono komercyjną stronę skanera Fit3D jako źródło warunków zbioru IMAR, niespokrewniony projekt FiT3D o reprezentacji obrazów i prace o odtwarzaniu obrazu, które wyszukiwarka dopasowała do słowa alignment. Nie użyto marketingowych porównań ani wtórnych rankingów jako dowodu przewagi. Materiał z datą wydania po dacie przeglądu nie stanowi podstawy wniosków.

## Zakres weryfikacji i ograniczenia

Część źródeł sprawdzono na oficjalnych stronach projektów, część przez abstrakty i indeksowane fragmenty wydawców. Status każdej pozycji znajduje się w zrodla.json. Niektóre otwarcia CVF i ScienceDirect zwróciły 403; nie obchodzono ograniczeń. W szczególności MV-EQA wymaga jeszcze lektury pełnego tekstu przed ostateczną deklaracją nowości i wyborem benchmarku.

Nie pobierano chronionych danych, nie zakładano kont, nie przyjęto umów i nie kontaktowano się z autorami. Proponowane liczebności badań są planem. Dema są syntetyczne; nie dowodzą transferu na nowe rzeczywiste ćwiczenia. Nowość jest kandydaturą do sprawdzenia przez promotora i rozszerzony przegląd cytowań.

## Artefakty

- [Raport Markdown](../raport/raport.md) oraz [HTML](../raport/raport.html).
- [Kod](../demo/demo.py), [rdzeń](../demo/core.py), [log](../demo/uruchomienie.txt) i [metryki](../demo/wyniki/metryki.json).
- [Źródła](zrodla.json), [macierz CSV](macierz_dowodow.csv), [zapytania](zapytania.json).
'''
 write(base/'historia_analizy_i_researchu.md',md)

for meta in META:
 pipeline(meta)
 src=(ROOT/'narzedzia/tresci'/f'{meta["folder"]}.md').read_text()
 md=src.replace('{{DEMO_RESULTS}}',results(meta)).replace('{{RUN_INSTRUCTIONS}}',run(meta)).replace('{{BIBLIOGRAPHY}}',bibliography(meta['refs'])).replace('{{FIGURE_DEMO}}','## Wizualizacja wykonanego demonstratora\n\n![Wykres danych syntetycznych. Wszystkie najważniejsze liczby i ograniczenia opisano również w sekcji wyników.](../demo/wyniki/eksperyment.svg)\n\nIlustracja pochodzi z dołączonego kodu i danych; nie przedstawia wyników pełnego systemu RGB.')
 md=cite(md);write(ROOT/meta['folder']/'raport/raport.md',md)
 render(md,ROOT/meta['folder']/'raport/raport.html',meta['title'],meta['lead'],meta['folder'][:2]+' / '+meta['tag'])
 research(meta)
 write(ROOT/meta['folder']/'demo/README.md','# '+meta['short']+' — demonstrator\n\n'+run(meta).replace('../demo/','')+'\n\n## Zakres\n\n'+meta['demo']+'\n\nPełna interpretacja w [raporcie](../raport/raport.md).\n')

# Guide is self-contained, like every individual report.
guide=(ROOT/'narzedzia/tresci/00_przewodnik.md').read_text()
guide=cite(guide.replace('{{BIBLIOGRAPHY}}',bibliography(list(SOURCES))))
write(ROOT/'00_przewodnik/raport/raport.md',guide)
render(guide,ROOT/'00_przewodnik/raport/raport.html','Pięć sposobów na zrozumiały feedback','Wzorzec trenera + wykonanie użytkownika. Pięć nowych, odrębnych pytań badawczych.','Przewodnik / druga seria')
write(ROOT/'00_przewodnik/research/zrodla.json',json.dumps(SOURCES,ensure_ascii=False,indent=2))
write(ROOT/'00_przewodnik/research/zapytania.json',json.dumps({'date':'2026-10-18','queries':QUERIES},ensure_ascii=False,indent=2))
write(ROOT/'00_przewodnik/research/historia_analizy_i_researchu.md','''# Historia wspólnego przeglądu

18.10.2026. Rozwinięcie prośby o pięć dodatkowych koncepcji porównujących film referencyjny z wykonaniem użytkownika. Pełne zapytania zapisano w zapytania.json, a zakres weryfikacji każdej publikacji w zrodla.json. Szczegółowe decyzje i macierze dowodów znajdują się w osobnym research każdej koncepcji.

Najbliższe prace ujawniły, że samo porównywanie ćwiczeń i generowanie komentarza nie jest nowe. Wybrano pięć odrębnych mechanizmów: rozdzielenie fazy i czasu, oszczędna edycja, wierność pojęć i zdań, granice niezmienniczości oraz uczenie priorytetów. Wspólnym warunkiem transferu jest test na całych nieznanych typach ćwiczeń i osobach, bez dostrajania na etykietach testowych.

Dema nie używają zastrzeżonych danych ani nazw ćwiczeń jako kluczy do reguł. Pokazują tylko wybrane mechanizmy. Demo 06 jest klasycznym komponentem dopasowania, 07–09 zawierają proste modele uczone na generatorze, a 10 uczy preferencji symulowanego respondenta. W kontroli demo 08 zamieniono początkową losową permutację na jawną nieidentycznościową zamianę etykiet, ponieważ przy stałym ziarnie losowanie nie zmieniało ich kolejności. Finalne liczby pochodzą z ponownego uruchomienia poprawionej kontroli.

Nie przeprowadzono badań ludzi, analizy rynku, treningu pełnych modeli RGB ani klinicznej walidacji. Licencje i dostęp sprawdzono na poziomie dokumentacji; nie pozyskiwano chronionych zbiorów. Końcową kontrolę plików i renderowania dokumentują walidacja.json oraz podglad/renderowanie.json.
''')

cards=''.join(f'''<section class="card" data-name="{html.escape(m['short'].lower())}" data-axis="{html.escape(m['axis'])}"><span class="number">{m['folder'][:2]}</span><div class="eyebrow">{html.escape(m['tag'])}</div><h2>{html.escape(m['short'])}</h2><p>{html.escape(m['lead'])}</p><p><b>Główne pytanie:</b> {html.escape(m['axis'])}<br><b>Ryzyko:</b> {m['risk']}<br><b>Aplikacja:</b> {m['app']}</p><a href="{m['folder']}/raport/raport.html">Czytaj raport HTML →</a><a href="{m['folder']}/raport/raport.md">Markdown</a><a href="{m['folder']}/research/historia_analizy_i_researchu.md">Historia researchu</a><a href="{m['folder']}/demo/README.md">Uruchom demo</a></section>''' for m in META)
index=f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Wzorzec → wykonanie → wyjaśnienie · 5 nowych koncepcji</title><style>{CSS}.finder{{width:100%;padding:14px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);font-size:16px;margin-bottom:24px}}.card[hidden]{{display:none}}.bigline{{font-family:Georgia,serif;font-size:clamp(25px,4vw,44px);margin:30px 0;color:var(--accent)}}</style></head><body><div class="reading-progress"></div><header class="topbar"><span class="brand">Biomechanika × porównanie ruchu × XAI</span><div class="controls"><button id="theme">◐ Motyw</button><button id="print">Drukuj / PDF</button></div></header><section class="hero"><div class="eyebrow">5 nowych koncepcji / numery 06–10 / {DATE}</div><h1>Porównaj ruch.<br>Uzasadnij wskazówkę.</h1><p class="lead">Nagranie trenera i wykonanie użytkownika jako punkt wyjścia do pięciu odrębnych prac magisterskich. Generyczne modele, sprawdzalne wyjaśnienia i droga do aplikacji.</p><div class="chips"><span class="chip">5 pełnych raportów × MD + HTML</span><span class="chip">21 źródeł w rejestrze</span><span class="chip">5 uruchomionych demonstratorów</span><span class="chip">10 wizualizacji</span></div></section><main class="landing"><div class="notice"><b>Od czego zacząć?</b> PhaseLens najlepiej równoważy zakres i wykonalność; EvidenceCoach najmocniej skupia się na wyjaśnialności. <a href="00_przewodnik/raport/raport.html">Przeczytaj porównanie i rekomendację →</a></div><p class="bigline">Wzorzec → porównanie → dowód → feedback</p><label for="filter">Znajdź kierunek po nazwie, pytaniu lub aplikacji</label><input class="finder" id="filter" type="search" placeholder="np. fazy, korekta, intencja, EvidenceCoach"><div class="index-grid">{cards}</div><p id="empty" hidden>Brak pasującego kierunku.</p><div class="notice" style="margin-top:30px"><b>Jak czytać wyniki:</b> raporty oddzielają opublikowane prace, propozycję eksperymentu i rzeczywiście uruchomione małe dema. Dane demonstratorów są syntetyczne. Żaden wynik nie jest deklaracją gotowej analizy pacjentów z kamery.</div><p><a href="README.md">Struktura i instrukcja pakietu</a> · <a href="00_przewodnik/raport/raport.md">Przewodnik Markdown</a> · <a href="00_przewodnik/research/zrodla.json">Rejestr źródeł</a></p></main><footer class="footer">Samodzielny pakiet drugiej serii. Brak zewnętrznych zasobów niezbędnych do czytania HTML.</footer><script>{JS}document.getElementById('filter').addEventListener('input',e=>{{let q=e.target.value.toLocaleLowerCase('pl');let n=0;document.querySelectorAll('.card').forEach(c=>{{c.hidden=!c.textContent.toLocaleLowerCase('pl').includes(q);if(!c.hidden)n++}});document.getElementById('empty').hidden=n>0}});</script></body></html>'''
write(ROOT/'index.html',index)
print(json.dumps({'concepts':len(META),'sources':len(SOURCES),'html_reports':6},ensure_ascii=False))
