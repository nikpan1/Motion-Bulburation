# PhaseLens — abstrakt rozwiązania i wizja działającego pipeline'u

**Temat pracy:** „Biomechanicznie i wyjaśnialnie wspomagana estymacja pozy człowieka z wykorzystaniem wizji komputerowej”. **Studium przypadku:** porównanie nagrania wzorcowego trenera lub fizjoterapeuty z nagraniem wykonania ćwiczenia przez użytkownika. Stan projektu i wyników: 18 października 2026 r. Ten tekst opisuje zaimplementowaną część badawczego prototypu oraz wyraźnie oddziela ją od docelowej walidacji.

## Kontekst i problem

Ruch z dwóch filmów może wyglądać inaczej z powodu tempa, przesunięcia początku powtórzenia, zasłoniętych stawów, kąta kamery albo faktycznej różnicy wykonania. Samo porównanie klatek o tym samym numerze lub kilku ręcznie dobranych kątów nie daje uzasadnienia ogólnego dla nowych ćwiczeń. PhaseLens bada, jak przyporządkować odpowiadające sobie fazy ruchu, rozdzielić rozbieżność przestrzenną od czasowej i powiązać każde stwierdzenie z obserwowalnym fragmentem źródłowych nagrań. Różnica względem demonstracji sama w sobie nie oznacza błędu, zagrożenia ani diagnozy.

## Cel pracy

Celem jest zaprojektowanie i sprawdzenie odtwarzalnego pipeline'u od dwóch filmów do porównania faz, maskowanych różnic ruchu, osobnej informacji o czasie oraz dowodów wskazujących klatki i przedziały, na których opiera się wynik. Cel badawczy obejmuje sprawdzenie, czy reprezentacja uczona potrafi wspierać takie porównanie bez reguł pisanych osobno dla każdej nazwy ćwiczenia i czy proponowane wyjaśnienia przechodzą testy interwencyjne. Obecny etap daje techniczny prototyp i wyniki diagnostyczne; nie potwierdza jeszcze skuteczności tego celu na niezależnym zbiorze ludzi i ćwiczeń.

## Motywacja

Zrozumiała informacja zwrotna mogłaby pomóc osobie ćwiczącej odtworzyć demonstrację, a trenerowi lub fizjoterapeucie wskazać fragment wymagający omówienia. Przy analizie zdalnej ważne jest także ujawnianie niepewności: system powinien wstrzymać ocenę, gdy powtórzenie jest niekompletne albo dowód jest niewystarczający. Taki mechanizm może ograniczyć pozorne uwagi wywołane tylko zmianą tempa lub brakującymi punktami pozy. Przydatność kliniczna i bezpieczeństwo porad wymagają jednak osobnych badań z ekspertami.

## Zakres pracy

Praca obejmuje pojedyncze, zakończone powtórzenie dwóch nagrań RGB, obserwację pozy 2D z maską widoczności i oryginalnymi znacznikami czasu, trzy klasyczne metody dopasowania faz, analizę lokalnych reszt ruchu i różnic czasowych, uczony model dwugłowicowy na sygnałach syntetycznych oraz kontrolę pochodzenia i wierności wyjaśnień. Wynik ma status obserwacyjny, a nie medyczny. Nie obejmuje oceny ryzyka urazu, automatycznej diagnozy, zweryfikowanej korekty ćwiczenia ani pomiaru opóźnienia dla pracy na żywo. Założenie generyczności wobec nowych typów ćwiczeń pozostaje hipotezą do sprawdzenia na rozłącznym zbiorze testowym.

## Zastosowana metoda

Zaprojektowano i zaimplementowano modularny prototyp w Pythonie. Dwa filmy są dekodowane z zachowaniem czasu źródłowego, po czym estymator pozy dostarcza punkty 2D i maski braków. Wspólna reprezentacja jest porównywana przez resampling, klasyczne DTW oraz ograniczone DTW z możliwością oznaczenia niedopasowanych fragmentów. Jeden przebieg dopasowania służy wszystkim regionom, aby nie ukryć zmian koordynacji. Oddzielnie obliczane są reszty ruchu i różnice czasu. Eksperyment syntetyczny porównuje baseline'y ze znaną korespondencją; model fazy i ruchu trenuje się na proceduralnie wygenerowanych parach z rozłącznymi grupami źródłowymi. Wierność diagnostyczną badano interwencją zastępującą fragment sygnału odpowiednim fragmentem referencji oraz kontrolami losowymi. Renderer dowodów wiąże obserwacyjne zdania z hashowanymi wynikami, przedziałami i klatkami.

## Materiał lub obiekt badań

Materiał rozwojowy obejmuje osiem syntetycznych scenariuszy baseline'ów i proceduralne pary do uczenia: 72 pary treningowe z 12 grup źródłowych oraz 24 walidacyjne z czterech innych grup. Dostępne są dwa rzeczywiste filmy do testu inżynierskiego estymacji pozy; kompletne wycinki wykorzystane do technicznego porównania pochodzą **z jednego nagrania**, a pierwotny film oznaczony jako „incorrect” nie zawiera pełnego powtórzenia. Z tych danych nie utworzono niezależnego zbioru badawczego z ocenami ekspertów. Prawa do użycia rzeczywistych filmów do treningu nie są potwierdzone; dlatego nie użyto ich do uczenia i nie dołączono klatek osób do repozytorium ani do nagrania demonstracyjnego.

## Najważniejsze wyniki

Na siedmiu syntetycznych przypadkach ze zdefiniowaną korespondencją średni błąd fazy wyniósł **0,2174 s** dla liniowego resamplingu, **0,1203 s** dla DTW i **0,1047 s** dla ograniczonego DTW. W dwóch przypadkach zakłócenia tempa resampling zgłosił średnio **1,0** pozorne zdarzenie ruchu na powtórzenie, a oba warianty DTW **0,0**. Ograniczone DTW trafiło **4/4** testowanych warunków czasowych wobec **2/4** dla każdej z dwóch pozostałych metod. Jednocześnie lokalny przedział różnicy uzyskał IoU **0,267**, poniżej wcześniej ustalonego progu **0,30**: lokalizacja zdarzenia nie przeszła kryterium.

Model o **9801 parametrach** wytrenowano wyłącznie na pięciu abstrakcyjnych kanałach syntetycznych. Błąd fazy wybranego punktu dla trzech seedów wyniósł odpowiednio **0,1317 s**, **0,1266 s** i **0,2875 s**; trzeci seed pogorszył wynik wobec własnego stanu przed treningiem (**0,2386 s**). W kontrolach syntetycznych interwencja oparta na referencji dała większy spadek surowego wyniku niż kontrola losowa w **11/12** przypadków, lecz zmiana ścieżki dopasowania i nierówna gładkość edycji ograniczają interpretację. Na kompletnych wycinkach rzeczywistych uczony model obliczył ścieżkę **19** komórek, ale informacja zwrotna została zablokowana statusem `blocked_uncalibrated_real_domain`. Niekompletne nagranie prowadzi do wstrzymania oceny. Są to pomiary inżynierskie i syntetyczne, nie walidacja kliniczna.

## Wniosek lub wkład pracy

Prototyp pokazuje, że można uruchomić audytowalny łańcuch od dwóch filmów przez pozy i wspólne dopasowanie faz do odrębnych obserwacji ruchu oraz czasu, zachowując odwołania do oryginalnych klatek i możliwość wstrzymania oceny. Wkładem jest połączenie kontraktów danych, maskowania braków, diagnostyki niejednoznacznego dopasowania, testów interwencyjnych i jawnej bramki dopuszczenia feedbacku. Wyniki ujawniają zarazem niespełnione kryterium lokalizacji oraz niestabilność jednego seeda. Bez niezależnych nagrań z prawami do badań, ocen ekspertów i testu nowych typów ćwiczeń nie można twierdzić, że system poprawnie ocenia technikę użytkownika.

## Uruchamialna wizja pipeline'u

Poniższe etapy mają istniejące wejścia, programy i artefakty wyjściowe. Wariant rzeczywistych nagrań wymaga lokalnie dostępnych filmów i wag estymatora zgodnie z [instrukcją obserwacji](observation-extraction.md) oraz [audytem dostępu](data-access-audit.md). Wariant syntetyczny, użyty do dołączonej wizualizacji, nie wymaga żadnych klatek osób.

| Etap | Wejście → operacja → wynik | Działający element repozytorium |
| --- | --- | --- |
| 1. Dane i prawa | Dwa pliki RGB, metadane i zgody → audyt źródła, hashy oraz podziału → manifest | `phaselens data audit`, `configs/data/` |
| 2. Obserwacja | Każdy film → dekodowanie, estymacja 2D, maski widoczności, znaczniki czasu → dwa katalogi pose-run | `phaselens extract`, `configs/observation.yaml` |
| 3. Porównanie | Dwie sekwencje pose-run → resampling/DTW/ograniczone DTW → wspólna ścieżka i niedopasowane fragmenty | `phaselens compare`, `configs/pairs/` |
| 4. Wyniki | Ścieżka i obserwacje → osobne wyniki ruchu i czasu, status wystarczalności danych → pliki JSON/CSV | `movement-events.json`, `timing.json`, `frame-pairs.csv` |
| 5. Wyjaśnienie | Zweryfikowane artefakty i hashe → rekordy dowodów, kontrolowany tekst, wizualizacja → materiał do przeglądu | `phaselens render-evidence`, [nagranie MP4](visualization/phaselens-demo.mp4) |
| 6. Badanie modelu | Dane proceduralne → dwugłowicowy model → walidacja i interwencje, bez zwolnienia feedbacku na realnych danych | `phaselens train`, `phaselens explain-check` |

Minimalne odtworzenie dostępnej części syntetycznej z katalogu głównego repozytorium:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev,learning]'
.venv/bin/python -m phaselens evaluate --protocol configs/evaluation/plan3-synthetic-only.json --methods resample dtw constrained-dtw --out .artifacts/phaselens/evaluation/abstract-demo
for seed in 20261018 20261019 20261020; do
  .venv/bin/python -m phaselens train --config configs/training/dual-head-synthetic.json --model-seed "$seed" --out ".artifacts/phaselens/learning/abstract-seed-$seed"
done
.venv/bin/python -m phaselens explain-check --model .artifacts/phaselens/learning/abstract-seed-20261018 --config configs/training/dual-head-synthetic.json --out .artifacts/phaselens/learning/abstract-interventions
.venv/bin/python scripts/render_phaselens_video.py --model .artifacts/phaselens/learning/abstract-seed-20261018 --interventions .artifacts/phaselens/learning/abstract-interventions
```

Ostatnia komenda czyta trzy właśnie utworzone przebiegi modelu i podsumowanie interwencji. Reprodukcję eksperymentów opisuje [raport P4](evidence/P4-01-through-P4-11-engineering.md); do samego obejrzenia dołączonego MP4 nie trzeba uruchamiać kodu. Ścieżkę z dwoma rzeczywistymi filmami i kontrolą bramki P3 dokumentuje [przewodnik porównywarki](comparison-baselines.md). Część syntetyczna jest uruchamialna dziś; późniejsze zwolnienie porad dla pacjenta wymaga nowego zbioru, kalibracji, recenzji ekspertów oraz zamknięcia [bramki P4-12](evidence/P4-12-learned-feedback-gate.md).

Krótki opis architektury na prezentację: warstwa danych pilnuje pochodzenia i praw; warstwa obserwacji zamienia każdą klatkę na pozycję 2D z informacją o brakach; moduł porównania znajduje jedną wspólną korespondencję faz; moduł wyników rozdziela różnicę ruchu od różnicy czasu; renderer pokazuje dowód w klatkach źródłowych, a bramka jakości wstrzymuje poradę, jeśli obserwacja lub kalibracja nie wystarczają. Nazwa ćwiczenia nie wybiera ręcznie zakodowanych progów kątowych.

## Nagranie demonstracyjne

[Odtwórz lub pobierz nagranie PhaseLens (MP4, 32 s)](visualization/phaselens-demo.mp4). Film pokazuje pięć **abstrakcyjnych kanałów syntetycznych**, faktycznie obliczoną ścieżkę DTW i zapisane wyniki eksperymentów P3–P4. Nie przedstawia człowieka, anatomii, gotowej aplikacji pacjenckiej ani porad medycznych. [Pochodzenie i hash nagrania](visualization/phaselens-demo.provenance.json) oraz [kod generujący](../../scripts/render_phaselens_video.py) pozwalają sprawdzić jego źródła.

<video controls preload="metadata" width="960" style="max-width:100%;border-radius:16px" src="visualization/phaselens-demo.mp4">Twoja przeglądarka nie odtwarza MP4; użyj linku powyżej.</video>

Pełne metody, wyniki, źródła i ograniczenia zawiera [praca magisterska w LaTeX-u](thesis/latex/README.md) oraz [PDF](thesis/latex/phaselens-praca-magisterska.pdf).

## Przykładowe zastosowanie produkcyjne

Aplikacja do zdalnego przeglądu ćwiczeń pozwalałaby trenerowi lub fizjoterapeucie przypiąć film wzorcowy do zadania, a użytkownikowi przesłać własne pełne powtórzenie. Po zakończeniu analizy aplikacja pokazywałaby dwa zsynchronizowane fragmenty, obserwowaną różnicę ruchu lub czasu i klatki stanowiące dowód. Specjalista mógłby zatwierdzić lub odrzucić komentarz, uwzględniając cel ćwiczenia i stan osoby. Gdy punkty są zasłonięte, powtórzenie niepełne albo model nie przeszedł kalibracji, interfejs wskazywałby brak podstaw do oceny. Taka aplikacja jest kierunkiem wdrożeniowym, a nie funkcją udostępnioną obecnie pacjentom.
