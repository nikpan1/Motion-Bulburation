# Powtarzalne eksperymenty M2/M3

Moduł przygotowuje eksperyment na sekwencjach H36M17 z referencją: audyt → dobór parametrów na DEV → dwie rozłączne kalibracje → zamrożenie → ocena TEST. Używa istniejącego `poseproto`. Nagranie wzorcowe z interfejsu wideo nie jest pomiarem referencyjnym 3D i nie zastępuje tych danych.

## Gotowa demonstracja

Z katalogu `prototype`, w PowerShell:

```powershell
..\.venv\Scripts\python.exe -m experiments demo --out outputs/my-research
```

Otwórz `outputs/my-research/evaluation/report.md`. Generator tworzy 18 sekwencji, po dwie na każdą z dziewięciu syntetycznych osób: 4 DEV, 1 CAL-W, 1 CAL-O, 3 TEST. To test infrastruktury, niezależny od proponowanego podziału rzeczywistego Fit3D. Szum jest powiązany z confidence, a pozycja miednicy jest znana — warunki sprzyjają metodzie adaptacyjnej i nie uzasadniają wniosków o jej skuteczności na ludziach.

Sprawdzony lokalnie [raport](../outputs/research-v1/evaluation/report.md). Wyniki w `outputs` są ignorowane przez Git; po skopiowaniu kodu trzeba je wygenerować ponownie.

## Kontrole wyjaśnień i przypadków błędów (M4)

```powershell
..\.venv\Scripts\python.exe -m experiments stress --out outputs/my-m4-probes
```

Pięć kontrolowanych wariantów jednej syntetycznej osoby, osobna kalibracja oraz kontrole wyłączonych więzów i awarii solvera. Raport pokazuje wpływ korekcji na dokładność obok wiarygodności wyjaśnień. [Opis i zweryfikowane wyniki](../../Resources/M4-implementation.md).

Przy włączonych wyjaśnieniach każda sekwencja zawiera `explanations.md`, pełne `explanations.json` oraz osobny `correction_reference_audit.json`. Statusy wpływu: `supported`, `ambiguous`, `unverifiable`, `no_effect`. Potwierdzony wpływ nie oznacza poprawnego ćwiczenia ani poprawy dokładności. Domyślny próg numeryczny wymaga jeszcze walidacji na rzeczywistym DEV.

Zmiana kodu M4 unieważnia zgodność ze starymi hashami; wcześniejsze wyniki pozostają dostępne, ale ponowne wykonanie nowym kodem wymaga nowej selekcji i zamrożenia.

## Manifest własnych danych

Pliki NPZ muszą spełniać [schemat poseproto](../README.md), zawierać referencję oraz zgodne metadane `subject_id`, `sequence_id`, `split`. Manifest JSON:

```json
{
  "schema_version": 1,
  "dataset_release": "nazwa-i-wersja-danych",
  "sequences": [
    {"path": "data/dev_a.npz", "subject_id": "a", "sequence_id": "dev_a", "split": "dev"},
    {"path": "data/dev_b.npz", "subject_id": "b", "sequence_id": "dev_b", "split": "dev"},
    {"path": "data/dev_c.npz", "subject_id": "c", "sequence_id": "dev_c", "split": "dev"},
    {"path": "data/cal_w.npz", "subject_id": "d", "sequence_id": "cal_w", "split": "cal_weight"},
    {"path": "data/cal_o.npz", "subject_id": "e", "sequence_id": "cal_o", "split": "cal_output"},
    {"path": "data/test.npz", "subject_id": "f", "sequence_id": "test", "split": "test"}
  ],
  "review": {
    "mapping": false,
    "units": false,
    "axes": false,
    "synchronization": false,
    "reference_quality": false,
    "permitted_use": false,
    "reviewer": ""
  }
}
```

Ścieżki są względne wobec manifestu. Wszystkie widoki i powtórzenia jednej osoby muszą należeć do tej samej roli. Wymagane są wszystkie cztery role oraz co najmniej trzy osoby DEV. Powyższe nazwy to przykład, nie dostarczony zbiór.

Audyt sprawdza strukturę, tożsamości, rozłączność osób, wspólne deklaracje jednostek i osi, ważność pozycji, kątów referencyjnych i skali. Nie ustala fizycznej poprawności deklaracji ani synchronizacji. Pola `review` można ustawić na `true` dopiero po rzeczywistym przeglądzie i zapisaniu jego dowodów oraz osoby odpowiedzialnej. Brak przeglądu blokuje zamrożenie danych rzeczywistych. Syntetyczny audyt zawsze ma `research_gate_pass=false`, ale umożliwia demonstrację inżynierską.

```powershell
..\.venv\Scripts\python.exe -m experiments audit --manifest dataset.json --out audit.json
..\.venv\Scripts\python.exe -m experiments tune --manifest dataset.json --out selection.json
..\.venv\Scripts\python.exe -m experiments freeze --manifest dataset.json --selection selection.json --out frozen.json
..\.venv\Scripts\python.exe -m experiments run --frozen frozen.json --out outputs/experiment-001
```

Każdy plik lub katalog wynikowy musi być nowy. Nieudany audyt zapisuje szczegóły i zwraca kod 2. Zamrożenie jest możliwe dopiero po pomyślnym audycie.

## Dobór parametrów i kalibracja

- Smoothing: okna 0,1 / 0,2 / 0,3 s, wybór najniższego MAE kolana na DEV.
- Korekta: wspólna siatka `lambda_length ∈ {1, 2}`, `lambda_temporal ∈ {1e-5, 2e-5}`. Cel to MAE kolana, z równą wagą osób oraz wariantów fixed/adaptive. Pozostałe parametry są ustalone. Jednostki i normalizacja opisane są w dokumentacji `poseproto`.
- W każdym wewnętrznym foldzie wagi confidence są dopasowane na pozostałych osobach DEV; oceniana osoba jest wyłączona. To procedura wyboru konfiguracji, nie niezależny szacunek jej generalizacji.
- `tune` czyta deklarowane identyfikatory całego manifestu, ale tablice pozycji/referencji tylko DEV. Smoothing i korekta mają jawnie zapisany budżet poszukiwania. Nie przeprowadzamy osobnego, korzystniejszego strojenia metody adaptacyjnej.
- Dopiero `freeze` dopasowuje finalne wagi na CAL-W oraz empiryczne przedziały błędu kąta na CAL-O. Osoby są rozłączne z DEV i TEST. Przedziały nie mają gwarancji conformal prediction.
- Audyt zamrożenia odczytuje również TEST w celu sprawdzenia struktury i zapisania hashy; nie wybiera na nim parametrów. To proceduralna kontrola dostępu, nie kryptograficzna izolacja zbioru.

## Wyniki i odtwarzanie

`frozen.json` zapisuje konfigurację, kalibrację, audyt, hashe danych/kodu/manifestu, wersje Python/NumPy/SciPy i seed bootstrapu. Uruchomienie sprawdza zgodność przed oraz po obliczeniach. Zmiana tych elementów wymaga nowego eksperymentu. Pliki źródłowe muszą pozostać pod zapisanymi ścieżkami; pakiet nie jest samowystarczalnym archiwum danych ani pełnym obrazem środowiska systemowego.

Raport obejmuje raw, smoothing, fixed i adaptive, metryki pozycji i kątów, niepewność oraz interwencje na więzach. `raw` oznacza wspólne przygotowanie z interpolacją krótkich luk; oryginalne obserwacje są zachowane. Długie luki i awarie solvera są raportowane, a fallback zachowuje obserwacje. Nie stosujemy DTW do ukrywania opóźnienia w ocenie dokładności.

W `results/` znajdują się szczegółowe raporty, wykresy, CSV, NPZ i diagnostyka. `paired_participant_results.json` zawiera adaptive minus każda metoda bazowa, z bootstrapem po osobach (2000 losowań, seed 20261003). Ujemna różnica oznacza mniejszy błąd. Sekwencje najpierw uśredniamy w obrębie osoby, potem po osobach. Przy jednej osobie przedział nie jest liczony; przy małym N pozostaje opisowy.

`completion.json` potwierdza zakończenie przebiegu i zapisuje hashe wyników. Katalog bez tego pliku należy traktować jako nieukończony. Powtórzenie tego samego zamrożonego eksperymentu do nowego katalogu jest dozwolone. Zmiana decyzji po obejrzeniu TEST musi być jawnie opisana jako eksploracja; hashe nie zapobiegają świadomemu ponownemu strojeniu.

Testy wszystkich modułów, także wideo:

```powershell
..\.venv-video\Scripts\python.exe -m unittest discover -s tests -v
```
