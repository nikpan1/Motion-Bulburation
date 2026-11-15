# Wyniki S5

[English](../../en/development/s5-results.md)

Otwórz [Motion Lab](http://127.0.0.1:8772/) na komputerze z projektem i wybierz archiwalny przebieg **Przysiad · przebieg analizy**, aby przejrzeć pierwotne wyniki opisane poniżej. Obejmuje cztery pary nagrań i dziewięć warunków. [Najnowsza wizualizacja w Motion Lab](stabilized-phase-replay.md) dodaje etap stabilizacji pozy i status eksperymentu dyfuzyjnego.

## Jak przejrzeć demonstrację

1. Wybierz parę nagrań i wariant analizy. Dziewięć etapów pokazuje oryginalne klipy, obserwacje 2D, pozę 3D, mapę czasu, dopasowanie OpenSim, różnice kąta kolana, ocenione zmiany, podstawę wskazówki i samodzielny wynik.
2. W **Różnicach** obejrzyj zgięcie kolana w dopasowanym czasie i wybierz stronę. W **Wyjaśnieniach** wybierz **Pokaż porównaną chwilę**, aby zatrzymać oba oryginalne klipy w zapisanym dopasowaniu. Rozwiń **Dane i źródła**, żeby zobaczyć pomiary, podstawę wyboru propozycji i jej źródła.
3. W **Wyniku** porównaj różne warianty dla tego samego nagrania, zmień język lub skopiuj tekst. Rozwiń **Zobacz symulację przed i po**, żeby odtworzyć pierwotną i zmienioną rekonstrukcję w tym samym ocenionym przedziale. Tekst i animacja odnoszą się do tej samej zapisanej propozycji, a animacja odtwarza ją z danych zweryfikowanych w OpenSim.

Generowanie sprawdza zamrożone przebiegi źródłowe, wspólny protokół i oryginalne klipy. Pełne zapisy wszystkich klatek niewybranych alternatyw pozostają dostępne pod odnośnikami do dowodów. Pliki przypadków mają od 7,7 do 16,1 MB. Wcześniejszy eksport pojedynczego wariantu dla `r018-c18` miał 70,6 MB.

## Ocena jakości

[Dwujęzyczny przegląd](s4-results.md) obejmuje sformułowania, fazę ruchu, porównanie w modelu i sytuacje bez wskazówki. S5 kopiuje krótkie zalecenie i jego powód bez czasów, kątów i punktacji. Gdy poprawia się tylko wynik łączny, a średnie zgięcie nie zbliża się do wzorca, samodzielna wskazówka jest wstrzymywana. W dziewięciu zapisanych warunkach otrzymano pięć wskazówek z odtworzeniem OpenSim, trzy wyniki bez dopasowania czasu i jedno poprawnie zakończone porównanie bez przedziału spełniającego kryteria. Wszystkie przypadki pochodzą z dotychczasowych nagrań rozwojowych P4.

Na `r018-c18` można porównać wyniki wskazujące lewe i prawe kolano dla tego samego nagrania. Dla `r015-c18` zmień metodę z liniowej na DTW, żeby zobaczyć zakończone porównanie bez kwalifikującej się zmiany. Następnie porównaj je z DTW dla `r018-c18`, gdzie dopasowanie czasu się nie udało. Po braku dopasowania system zachowuje wybraną metodę.

[Test w Chrome](../../../tests/s5_browser_demo.cjs) przeszedł przez każdy etap, wszystkie cztery klipy, ustawienie dwóch klatek z klawiatury, wyniki w obu językach, wykres, animację, zapisane odnośniki i układ o szerokości 390 px. [Zapis testu](../../../data/poc/runs/s5/browser/verification.json) zawiera wyniki wszystkich dziewięciu warunków. [Widok symulacji](../../../data/poc/runs/s5/browser/10-model-simulation.png)

## Eksperyment dyfuzyjny

Przykład edycji pozy z publicznego DNO uruchomiono na lokalnej karcie RTX 4070 Ti SUPER. Próba ze wskazanymi wagami EMA zajęła 252,5 s dla 800 iteracji, a szczytowa pamięć przydzielona przez PyTorch wyniosła 1,01 GiB. W klatce 90 pozycja głowy wyniosła 0,600001 przy celu 0,6. Zapisano czytelne animacje przed zmianą i po zmianie, a w klatce docelowej widać także przemieszczenia innych stawów. [Oficjalna implementacja DNO](https://github.com/korrawe/Diffusion-Noise-Optimization/tree/8f84dc832d3057063c5adaa3c283c0b0a0d3a2bc) · [Zapis uruchomienia](../../../data/poc/runs/s5/dno/demo-04/reproduction.json)

Przysiad z projektu nie przeszedł kontroli konwersji przed inferencją. Przekształcenie zapisanego ruchu do 20 Hz w formacie HumanML3D i z powrotem zmieniło kąt lewego kolana maksymalnie o 6,98° przy zamrożonym limicie 2°. Ponowne dopasowanie przeliczonych punktów do pierwotnego modelu OpenSim zwiększyło błąd maksymalny lewego kolana do 10,66°. Natywne odtworzenie odtworzyło dokładnie wszystkie zapisane punkty w 90 klatkach. Kontrolne dopasowanie ograniczonego zestawu punktów dało maksymalnie 3,10° błędu lewego kolana, więc sprawdzona konwersja nie daje podstaw do animacji dyfuzyjnej tej wskazówki. [Konwersja](../../../data/poc/runs/s5/dno/r018-conversion/conversion.json) · [Dopasowanie OpenSim](../../../data/poc/runs/s5/dno/r018-conversion/native-refit.json)

W osobnej próbie przeniesiono tylko różnicę między deterministycznymi ruchami. Zmianę kąta lewego kolana odtworzono w przedziale z błędem do 1,24°, a poza przedziałem pojawiła się zmiana do 1,34°. Próba odbyła się bez dyfuzji. Demonstracja pokazuje ocenioną zmianę z OpenSim we wszystkich pięciu warunkach ze wskazówką. [Próba przeniesienia różnicy](../../../data/poc/runs/s5/dno/r018-conversion/residual-probe.json)

Ponownie sprawdzono ustabilizowaną propozycję P1/K1 z fazowym DTW dla `r018-c18`. Bezpośredni pomiar geometrii kolan zmieścił się w progach. Przesunięcie punktów po konwersji wyniosło jednak 3,99 cm dla p95 przy limicie 2 cm. Po ponownym dopasowaniu w OpenSim błąd zgięcia prawego kolana wskazanego we wskazówce wyniósł maksymalnie 4,91° przy limicie 2°. Animacja dyfuzyjna tego przysiadu pozostaje wstrzymana. Sekcja **Animacja dyfuzyjna (DNO)** odtwarza osobny test skoku przed edycją i po niej oraz pokazuje status bieżącej propozycji. [Zapis kontroli](../../../configs/s5/diffusion.json) · [Dopasowanie po stabilizacji](../../../data/poc/runs/s5/dno/r018-stabilized-conversion/native-refit.json)

Lokalny plik wag to `data/poc/runs/s5/dno/checkpoint/DNO/model000500000_avg.pt`. Eksport dołącza klip testowy, jeśli lokalny plik odpowiada zapisanej sumie SHA-256. Repozytorium zawiera metadane eksperymentu i kod eksportu. Wagi, wygenerowane klipy i nagrania pozostają danymi lokalnymi.

## Jak odtworzyć lokalnie

Uruchom polecenia w katalogu głównym repozytorium z zapisanymi przebiegami S3 i nagraniami Rehab24-6.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation build-demo
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/motion-lab --port 8772
```

Do testu przeglądarkowego zostaw działającą przeglądarkę wyników, uruchom Chrome z portem DevTools 9342 i osobnym profilem lokalnym, a następnie wykonaj `node tests/s5_browser_demo.cjs`. [Konfiguracja bazy S4](../../../configs/s4/baseline.json) zawiera wszystkie przypadki używane przez [konfigurację demonstracji S5](../../../configs/s5/demo.json). [Instrukcja osobnego uruchomienia DNO](../../../data/poc/runs/s5/dno/README.md) zapisuje zależności i informacje o wagach.
