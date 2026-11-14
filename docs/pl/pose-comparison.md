# E1: porównanie kompletnych ścieżek pozy

[English](../en/pose-comparison.md)

P1 MediaPipe Full oraz P2 YOLO26s Pose z MotionBERT ukończyły wszystkie **33 oceniane widoki rozwojowe, odpowiadające 18 fizycznym wykonaniom jednej osoby**, oraz cztery unikalne widoki referencyjne. Trzy wykluczone widoki pozostają jawnymi wynikami metadanych, obejmując łącznie 40 wpisów rozwojowych. Wszystkie 74 kwalifikujące się wywołania przypadek/ścieżka powiodły się. Nie wykonano inferencji ani odczytu celów held-out.

Porównanie dotyczy kompletnych ścieżek, wraz z różnicami rekonstrukcji 3D, pewności i wyboru osoby. Nie jest izolowanym benchmarkiem detektorów 2D. Podstawowa dokładność względem ground truth pozostaje niedostępna z powodu niezweryfikowanej synchronizacji, zgodności anatomicznej, jednostek i projekcji. Wyniki nie wybierają zwycięzcy ani nie zmieniają dopasowania modelu, wyrównania czy progów korekt.

## Odtworzenie i dowody

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-24 compare-pose-routes
.venv/Scripts/python.exe -m pytest tests/test_pose_comparison.py -q
.venv/Scripts/python.exe -m pytest -q
```

API: `pose_comparison.run_pose_comparison(dataset_root, manifest_path, audit_path, output, *, p1_cache, p2_cache, p1_model, p2_python)`. Wykorzystuje `data/poc/pose` i `data/poc/pose-p2`. P1 działa w procesie z limitem `min(1920,max(240,int(180+2.5*frame_count)))` sekund. E1 wywołuje adapter P2 bezpośrednio; adapter zarządza pojedynczym procesem GPU i kończy go po własnym timeout, bez procesu zewnętrznego mogącego pozostawić osieroconego potomka. Kontrole zasobów/środowiska P2 mają osobne ograniczenia. Błędy zachowują powody i nie zatrzymują drugiej ścieżki ani kolejnych przypadków.

[Protokół](../../data/poc/runs/s2-24/protocol.json) zamrożono przed nową inferencją i metrykami. Ustala przypadki, modele, opcje, punkty, maski, transformacje i agregację. Sprzeczne reguły w tym samym katalogu są odrzucane. [summary.json](../../data/poc/runs/s2-24/summary.json), [zachowany pierwszy przebieg](../../data/poc/runs/s2-24/history/summary-001.json) i [indeks HTML](../../data/poc/runs/s2-24/index.html) prowadzą do wszystkich przypadków. Kolejne ukończone przebiegi otrzymują osobne kopie historii.

Każdy `cases/<case-id>/metrics.json` zachowuje wartości/maski obserwacji, oryginalne indeksy, skróty rekordów oraz wyniki/czasy ścieżek. Diagnostyka kształtu zapisuje każdą transformację i normalizator. Detekcje i flagi punktów pochodnych pozostają w powiązanych rekordach adapterów. Natywną referencję czyta się dopiero po inferencji z filmu i zapisuje jako `evaluation-only-reference3d.json`; nie jest wejściem inferencji, kalibracji ani IK.

## Definicje metryk i ograniczenia

- **Zgodność obrazu:** osiem wspólnych punktów bioder/kolan/kostek/barków. Współrzędne znormalizowane P1 przeliczamy przez oryginalną szerokość/wysokość, zachowujemy piksele P2 i wspólną maskę pary. Raportujemy odległość euklidesową w pikselach i podzieloną przez przekątną obrazu. To zgodność ścieżek, nie dokładność. Dokładność względem referencji obrazu jest wstrzymana dla obu kamer, także z powodu nierozstrzygniętej projekcji/orientacji Camera18.
- **Kąty kolan:** wspólna definicja, 180 stopni minus kąt wewnętrzny biodro-kolano-kostka. Dopasowujemy identyczne oryginalne indeksy od zera z włączonym końcem, bez przesuwania, interpolacji i próbkowania postępu. Wszystkie trzy różnice kątowe używają tej samej maski P1/P2/natywna referencja osobno dla kolana. Porównanie z referencją zakłada zgodność czasową i anatomiczną, nie uznając ich za potwierdzone.
- **Osobna diagnostyka kształtu:** dopasowanie właściwej transformacji podobieństwa osobno dla ścieżki i klatki do tych samych punktów referencji, z przesunięciem, dodatnią skalą jednostajną i obrotem o wyznaczniku +1. Odbicia są zabronione. Wymagamy co najmniej sześciu wspólnych punktów, w tym obu łańcuchów biodro-kolano-kostka, oraz geometrii rzędu co najmniej dwa. Dzielimy odległości po wyrównaniu przez średnią czterech długości uda/podudzia referencji w tej klatce. Obie ścieżki używają identycznych punktów i normalizatorów. Transformacje dopasowane do celu służą tylko ewaluacji, nigdy kalibracji. Miara bezwymiarowa usuwa skalę/orientację/przesunięcie osobno dla klatki, może ukrywać niespójność czasową i zależy od niezweryfikowanej anatomii, synchronizacji i skrętności układów. Nie jest MPJPE w milimetrach ani podstawową dokładnością.

Pochodne punkty głowy, miednicy, kręgosłupa i szyi są wyłączone z porównania ośmiu punktów. Reguły pewności estymatorów pozostają bez zmian. P1 zachowuje natywne metry z niezweryfikowaną skalą/orientacją, P2 `model_normalized`, referencja `dataset_native`. Nie wykonano przemianowania na jednostki metryczne. Pochylenie tułowia zależne od grawitacji pozostaje niedostępne.

## Wyniki i mianowniki

Zapytania obejmują **2 901 oryginalnych klatek widoków** i **23 208 możliwych obserwacji wspólnych punktów**. P1 ma 23 102 poprawne obserwacje i 2 795 kompletnych klatek ośmiopunktowych; P2 odpowiednio 23 208 i 2 901. Większa dostępność nie dowodzi większej dokładności, a pewności nie są skalibrowane między estymatorami.

Agregacja najpierw uśrednia poprawne obserwacje widoku, następnie dostępne widoki fizycznego wykonania, a na końcu 18 średnich wykonań. Każda metryka jest dostępna dla wszystkich 33 ocenianych widoków i 18 wykonań. Widoki nie są niezależnymi uczestnikami ani próbami. Liczniki opisują pokrycie wspólnej maski, nie wagi agregacji.

| Metryka opisowa | Średnia po wykonaniach | Poprawne / planowane obserwacje |
| --- | ---: | ---: |
| Zgodność obrazu P1/P2, część przekątnej | 0,005377 | 23 102 / 23 208 |
| Zgodność kątów kolan P1/P2 | 8,497° | 5 696 / 5 802 |
| Diagnostyka kolan P1/natywna referencja | 11,591° | 5 696 / 5 802 |
| Diagnostyka kolan P2/natywna referencja | 12,307° | 5 696 / 5 802 |
| Diagnostyka kształtu P1 po podobieństwie, w segmentach nogi referencji | 0,140254 | 22 360 / 23 208 |
| Diagnostyka kształtu P2 po podobieństwie, w segmentach nogi referencji | 0,210782 | 22 360 / 23 208 |

Kolejność liczb prowizorycznych rozbieżności referencyjnych nie dowodzi przewagi. W odróżnieniu od maski B0/B1/referencja, 101 próbek postępu i agregacji łącznej S2.20, E1 używa masek P1/P2/referencja, oryginalnych klatek i agregacji po wykonaniach. Zatem 11,591° względem wcześniejszej wartości P1 nie oznacza regresji ani poprawy inferencji.

Sprawdzono cztery reprezentatywne nakładki PM_038-r002, po jednej dla ścieżki/kamery. Obie ścieżki wybrały tę samą centralną osobę. Kontrola dotyczy osoby i położenia w tych klatkach, nie dokładności lokalizacji w całym zbiorze.

Pierwszy przebieg z mieszaną pamięcią podręczną trwał **232,78 s**. P1 miał **37/37 trafień**, 11,96 s czasu bieżących wywołań i 68,81 s zachowanego pierwotnego czasu inferencji. P2 miał **2/37 trafień**, 216,99 s bieżącego czasu i 89,85 s pierwotnej inferencji. Historyczny czas nie jest nową pracą przy trafieniu w pamięć. P1 używa CPU, P2 CUDA, więc nie jest to porównanie szybkości niezależne od sprzętu. Widoki referencyjne występują raz w licznikach czasu i nie należą do metryk zapytań.

Wszystkie **258 testów na hoście przeszło**, w tym 15 testów E1: maski, konwersja, tożsamość, niezmienniczość właściwego podobieństwa/odrzucanie odbicia, niezgodność klatek, agregacja, zamrożone reguły, wyłączenie held-out, timeout i kontynuacja jednej ścieżki po błędzie drugiej. Istniejąca inferencja, pamięci podręczne i ustawienia IK pozostają bez zmian.

Końcowa weryfikacja z rozgrzaną pamięcią trwała **26,54 s**, z **37/37 trafień każdej ścieżki** i identycznymi agregatami względem zachowanego pierwszego przebiegu. Obejmuje także usunięcie zbędnego procesu zewnętrznego P2, więc różnica czasu nie jest czystym porównaniem przyspieszenia przez pamięć podręczną. Zobacz `history/summary-003.json`; oryginalne czasy inferencji pozostają niezmienione.
