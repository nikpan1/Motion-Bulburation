# Uruchamianie serii rozwojowej

Runner S2.19 wykonuje próby rozwojowe z manifestu przy użyciu P1 Full, stałego modelu R1 osoby P4 oraz zamrożonego podstawowego dopasowania A0. B0 korzysta z obserwacji wideo, B1 z natywnej rekonstrukcji OpenSim, a B2 waliduje dokładnie te same propozycje B1 przed przygotowaniem wskazówek. Każda próba ma wynik, również wzorce, wykluczenia, niedostępne warianty i wstrzymane wskazówki. Zakończenie obliczeń nie oznacza wygenerowania ani akceptacji sugestii.

```powershell
.venv/Scripts/python.exe -m motion_bulbulation run-batch --partition development --person-model data/poc/person-models/p4-k1-native --output-dir data/poc/runs/s2-19
.venv/Scripts/python.exe -m pytest -q
```

Powtórzenie pierwszego polecenia sprawdza ponowne wykorzystanie pamięci podręcznej. Argumenty `--model`, `--manifest`, `--comparison-config`, `--pose-cache`, `--fit-cache` oraz `--audit` wskazują istniejące dane wejściowe; wartości domyślne wybierają ustalone lokalne artefakty. Wybór partycji jest obowiązkowy. Uruchomienie na danych odłożonych jest odrzucane przed wczytaniem danych, także po podaniu ogólnej flagi CLI `--allow-held-out`. Końcową ocenę obejmuje S2.26.

## Artefakty i wznawianie

- `batch-config.json` zamraża przed uruchomieniem skróty manifestu i protokołu, sumę kontrolną modelu pozy, tożsamość modelu osoby, ścieżki, listę prób, warianty i limit czasu wynikający z próby wstępnej. Zmiana wymaga nowego katalogu wynikowego.
- `summary.json` oraz `index.en.html` / `index.pl.html` są aktualizowane po każdej próbie. `cases/<case>/outcome.json` zapisuje czasy etapów, identyfikatory pamięci podręcznej, błędy i stany wskazówek. Ponowne uruchomienie zachowuje poprzednie podsumowanie w `history/summary-NNN.json`.
- Każda oceniana próba działa w osobnym procesie. Limit całego przetwarzania wideo to 20-krotność najdłuższego dostępnego czasu rozwojowej estymacji pozy na klatkę, pomnożona przez maksymalną długość pary, z minimum 120 sekund na dopasowanie modelu, walidację i raport. `subprocess.run` kończy proces po przekroczeniu limitu i czeka na jego zakończenie. Procesy robocze nie uruchamiają własnych procesów potomnych. Błąd lub przekroczenie czasu nie blokuje kolejnych prób. Log i wejściowy JSON pozostają w katalogu próby.
- MediaPipe i natywne IK wykorzystują pamięć podręczną opartą na skrótach zawartości w `data/poc/pose/` oraz `data/poc/fits/`. Ponowne użycie B2 dodatkowo sprawdza skróty wszystkich wejść, model, politykę i rewizję walidacji oraz sumę kontrolną wyniku. Raporty są odtwarzane z weryfikacją dopasowania, propozycji, wskazówek i pochodzenia danych.
- `cases/<case>/report/` zawiera przenośny raport HTML w obu językach i lokalne dowody. B2 wskazuje ten sam artefakt propozycji B1 oraz rzeczywistą walidację. Dostępny raport B0 pozostaje użyteczny po błędzie B1; brakujące warianty mają jawny wynik.
- `reference-diagnostic/<case>/` zawiera osobno natywne ruchy referencyjne, wspólne kąty geometryczne i dopasowanie dwóch przebiegów referencyjnych. Nie są to wyniki analizy wideo, dane kalibracyjne ani bezwzględne błędy względem prawdy referencyjnej. Jednostki, synchronizacja i mapowanie anatomiczne pozostają niezweryfikowane; podsumowanie jawnie oznacza niedostępne miary dokładności.

Punktem wejścia w Pythonie jest `run_batch(dataset_root, manifest_path, protocol_path, person_directory, output, *, partition, model, pose_cache, fit_cache, audit_path)`. Przetwarzanie próby, pamięć podręczna walidacji i osobna diagnostyka referencyjna są wydzielonymi funkcjami, umożliwiającymi ponowne wykorzystanie struktury w przyszłych eksperymentach bez zmiany tego zamrożonego eksperymentu.

## Weryfikacja

Testy obejmują izolację partycji, zgodność wzorca i osoby, zmiany konfiguracji, kontynuację po błędzie i przekroczeniu czasu, zachowanie wcześniejszych pomiarów, limit wynikający z próby wstępnej oraz integralność pamięci podręcznej B2.

Pierwszy pełny przebieg trwał **474,74 sekundy** i częściowo korzystał z pamięci podręcznej: trafienia wystąpiły w 31/66 wywołań pozy i 31/66 wywołań IK; wszystkie 31 walidacji B2 obliczono po raz pierwszy. Powstało 40 wyników manifestu: 4 wpisy wzorców, 3 wykluczenia, 31 kompletnych przebiegów prób i 2 przebiegi częściowe. Każda z 33 ocenianych prób ma raport B0. B1/B2 mają 31 kompletnych wyników; dla `PM_038-r003-c18` i `PM_038-r010-c18` brakuje wspólnych wiarygodnych obserwacji dopasowanych rekonstrukcji, dlatego pozostają dostępne raporty B0 z oznaczeniem niedostępności B1/B2.

W 31 wynikach B2 zapisano 40 wskazówek zaakceptowanych przez kontrole modelu, 5 wstrzymanych oraz 12 mieszczących się w tolerancji; w tej serii nie odrzucono żadnej rzeczywistej propozycji. Wszystkie 33 osobne diagnostyki referencyjne zakończono. `verification-first.json` zapisuje 5304 działające lokalne odnośniki oraz 31 sprawdzonych tożsamości niezmienionych propozycji B1/B2 z odpowiadającą im rzeczywistą walidacją. Zrzuty Headless Edge `accepted.pl.png`, `withheld.en.png` i `partial.pl.png` sprawdzono wizualnie. Akceptacja modelu zachowuje opisane ograniczenia, w tym odnotowane w przykładzie maksymalne przemieszczenie punktu wynoszące 0,182 m. Pełny zestaw testów na hoście zakończył się wynikiem **189 testów zaliczonych**.

Identyczne powtórzenie trwało **69,77 sekundy** i ponownie wykorzystało wszystkie 66 wywołań pozy, 66 wywołań IK oraz 31 walidacji B2. Wynik każdej próby i wariantu pozostał niezmieniony. Kontrole zapisano w `cache-verification.json`; `history/summary-001.json` zachowuje czasy pierwszej serii, a `summary.json` opisuje powtórzenie. Wszystkie artefakty znajdują się w `data/poc/runs/s2-19/`.
