# Uczony feedback z sekwencji szkieletu

Implementacja pierwszej iteracji [koncepcji](../../Resources/Feedback-concept.md). Sieć czasowa przewiduje nadzorowane pojęcia ruchowe; addytywna, uczona głowica wyznacza ocenę wyłącznie z pojęć. Nie ma progów geometrycznych definiujących poprawność konkretnego ćwiczenia.

## Uruchomienie

W katalogu `prototype`, w istniejącym środowisku (NumPy, SciPy, Matplotlib; bez nowych zależności):

```powershell
..\.venv\Scripts\python.exe -m assessment demo --out outputs/my-feedback
..\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Każdy przebieg wymaga nowego lub pustego katalogu. Sprawdzony przykład: [raport](../outputs/feedback-final/report.md), [dwa powody w jednym powtórzeniu](../outputs/feedback-final/reports/test_00_4/report.md).

Demo tworzy 140 powtórzeń należących do 28 syntetycznych osób: 12 train, 4 DEV, 6 calibration, 6 test; po pięć powtórzeń na osobę. Generuje zaakceptowane wzorce i trzy rodzaje odchyleń, także współwystępujące. Etykiety i oceny pochodzą z generatora. Nie są adnotacjami eksperta i nie dowodzą przydatności do oceny człowieka.

## Architektura i uczenie

1. Wejście to jedno powtórzenie H36M17 z ręcznie wyznaczonymi granicami faz. Osie i wariant muszą zgadzać się z pakietem. Braki danych powodują jawną abstencję.
2. Pomiary obejmują znormalizowane pozycje względem miednicy, geometryczne kąty kolan i pochylenie tułowia względem zadeklarowanego pionu. Confidence służy kontroli jakości, nie przewidywaniu etykiety. Referencja 3D nigdy nie trafia do klasyfikatora.
3. Każda faza jest interpolowana do 16 próbek. Oryginalne indeksy i czas pozostają dostępne, a czasy trwania faz są osobnymi wejściami. Bank zawiera wyłącznie zaakceptowane przykłady z TRAIN; ich średnia jest prototypem porównawczym. Wszystkie identyfikatory banku trafiają do dowodów.
4. Wejście sieci to pomiary, różnice względem prototypu i czasy faz. Jedna uczona konwolucja czasowa szerokości 3, aktywacja tanh i głowica sigmoid przewidują nasilenia pojęć w czasie. To mały model offline, nie zamrożone losowe cechy. Gradient jest analityczny, optymalizacja L-BFGS-B. DEV wybiera 6 lub 12 kanałów ukrytych. Model zapisuje stan zbieżności i liczbę iteracji; osiągnięcie limitu jest jawne.
5. Ocena ma postać `clip(intercept - sum(weight[c] * mean(concept[c])), 0, 100)`. Nieujemne wagi i wyraz wolny są dopasowane na TRAIN do etykiet pojęć i ocen. Ocena nie ma dostępu do pozy ani ukrytego wektora sieci. Ta wersja zakłada, że wszystkie pojęcia oznaczają odchylenia, których wzrost nie powinien poprawiać oceny.
6. DEV ustala progi pojęć przez F1 dla oznaczenia klatkowego `target > 0`; etykieta zero musi oznaczać brak odchylenia. Na CALIBRATION wyznaczamy 90. percentyl maksymalnego błędu pojęcia w powtórzeniu. Feedback wymaga przekroczenia progu przez dolną granicę empirycznego przedziału. Kalibracja ustala też zakres odległości od domeny oraz dolny zakres średniego confidence. Nie są to gwarancje conformal ani detektor wszystkich nowych domen.
7. Renderer wykorzystuje wspólny szablon i opis pojęcia z pakietu. JSON zawiera krzywe, fragmenty, pomiary i porównanie z bankiem, wkłady punktowe oraz wynik po wyzerowaniu pojęcia. LLM nie jest wymagany. Przedziały czasu są lokalizacją przewidywaną z nadzoru klatkowego, nie niezależnie potwierdzonym dowodem przyczyny.

Warunki w kodzie obsługują walidację, wybór podzbioru, maski i wspólną politykę pewności. Nie opisują norm typu „dla przysiadu kąt poniżej X oznacza błąd”. Generator syntetyczny zna wprowadzone zmiany, lecz nie jest wywoływany przez inferencję.

## Własny pakiet i etykiety

Najłatwiej zacząć od wygenerowanych `package.json` i `dataset.json`. Każdy plik NPZ odpowiada jednemu powtórzeniu i spełnia kontrakt [poseproto](../README.md). Metadane wymagają dodatkowo `exercise`, `variant`, `synthetic`; `coordinate_system` musi dokładnie odpowiadać pakietowi. Dla rzeczywistych danych ustaw `synthetic: false` w obu miejscach i wytrenuj nowy model. Nie zmieniaj oznaczenia syntetycznego modelu, aby użyć go na ludziach.

Pakiet JSON:

```json
{
  "exercise": "exercise_identifier",
  "variant": "variant_identifier",
  "standard_version": "expert-standard-v1",
  "synthetic": false,
  "coordinate_system": "verified_world_x_right_y_up_z_forward",
  "up_axis": 1,
  "up_sign": 1,
  "phases": ["phase_a", "phase_b"],
  "concepts": [
    {"id": "deviation_id", "label": "Nazwa odchylenia", "description": "Znaczenie kierunku odchylenia względem tego standardu."}
  ]
}
```

Manifest ma `records`, listę obiektów z polami:

| Pole | Wymaganie |
|---|---|
| `path` | Ścieżka NPZ względem manifestu |
| `split` | `train`, `dev`, `calibration`, `test`; identyczne w NPZ |
| `phase_boundaries` | Indeksy `[0, granica, T]`, fazy `[start,stop)`, co najmniej dwie klatki w każdej |
| `concept_targets` | Tablica `(T,C)` nasilenia `[0,1]` w kolejności pojęć z pakietu; zero oznacza brak odchylenia |
| `score` | Ocena adnotatora `[0,100]` |
| `accepted_reference` | Jawne `true`/`false`; wzorzec zaakceptowany wymaga zerowych etykiet odchyleń |

Nie ma obsługi nieznanych etykiet: brak adnotacji nie może być zamieniany na zero. Dla pierwszego eksperymentu potrzebne są kompletne adnotacje. Każde pojęcie musi mieć dodatnie i ujemne przykłady w TRAIN, DEV i CALIBRATION. Osoby są rozłączne między podzbiorami; model blokuje przeciek. Manifest może nie zawierać TEST podczas treningu. W tej wersji polecenie `evaluate` czyta manifest o tym samym schemacie, zawierający również trzy pozostałe role; metryki liczy wyłącznie na TEST.

```powershell
..\.venv\Scripts\python.exe -m assessment train --package data/package.json --dataset data/dataset.json --out outputs/trained-assessment
..\.venv\Scripts\python.exe -m assessment evaluate --model outputs/trained-assessment/model.json --dataset data/dataset.json --out outputs/assessment-evaluation
..\.venv\Scripts\python.exe -m assessment run --model outputs/trained-assessment/model.json --input data/repetition.npz --phases '[0,40,80]' --out outputs/repetition-feedback
```

Inferencja nie potrzebuje referencji, etykiet ani oceny. Nazwy i opisy pojęć są deklarowane przez pakiet. Dodanie nowego ćwiczenia lub nowych pojęć wymaga danych, ponownego uczenia i kalibracji; nie wymaga przełącznika nazwy ćwiczenia w silniku. Test zmiany nazwy sprawdza jedynie ten kontrakt, nie generalizację na drugie rzeczywiste ćwiczenie.

## Połączenie z wcześniejszą korekcją

Polecenie `export-pose` pakuje wybrany wynik `poses.npz` z `poseproto` w wejściowy format sekwencji:

```powershell
..\.venv\Scripts\python.exe -m assessment export-pose --input outputs/pose-run/sequence/poses.npz --method adaptive --metadata data/metadata.json --out data/corrected.npz
```

Metadane muszą opisywać faktyczne osie, wariant, osobę i pochodzenie danych. Nie jest wykonywana konwersja osi. Podziel sekwencję na powtórzenia przed oceną; `--phases` musi odnosić się do przekazanego powtórzenia. Klatki odrzucone przez korektor są eksportowane jako NaN, aby nie ukryć fallbacku przed oceną. Format eksportuje predykcję i confidence, nie zamienia przedziałów kąta poprzedniego modułu w pewność klasyfikacji. Wariant raw i corrected należy oceniać na tym samym zamrożonym modelu i tych samych etykietach; takiego eksperymentu na rzeczywistych danych jeszcze nie wykonano.

## Raportowanie i granice wersji

`evaluation.json` podaje wyniki per powtórzenie, per osoba oraz średnie po osobach: błąd oceny i pojęć, precision/recall powodów, odsetek ocenionych sekwencji, IoU fragmentów dodatnich, pokrycie przedziałów. Abstencja jest liczona jako brak wykrycia w recall. Precision przy braku feedbacku wynosi `null`. Liczba fałszywych porad w agregacie oznacza średnią liczbę na osobę. Pokrycie dotyczy maksymalnego błędu pojęcia w całym powtórzeniu, a IoU mierzy klasyfikację klatkową przed bramką pewności.

Są dwa dodatkowe baseline'y: odległość od banku (czy występuje dowolne odchylenie) i uczona regresja ridge bez warstwy pojęć (ocena punktowa). Mają różne zadania; nie porównujemy ich accuracy bezpośrednio z precision powodów. Nie ma jeszcze porównania fałszywych porad przy wyrównanym pokryciu wszystkich metod.

Nie zaimplementowano automatycznego rozpoznawania faz, hierarchii wielu prototypów, propagacji rozkładu błędu rekonstrukcji, uczenia instrukcji naprawczych ani modelu fizycznych kontrprzykładów. Stanowią kolejne rozszerzenia. Aktualny model wykorzystuje ręczne granice zgodnie z pierwszą iteracją koncepcji. Średnia banku może zacierać dopuszczalne wielomodalne warianty — należy je rozdzielić w pakietach lub rozbudować reprezentację.

Wagi sieci, standard, źródła treningu, hashe i podziały osób są zapisane w `model.json`. Testy sprawdzają m.in. brak wpływu referencji i etykiet TEST, interwencje w ocenę, abstencję, zachowanie czasu oraz zapis/odczyt. Dokumentacja naukowa i ocena ekspertów nadal wymagają osobnego eksperymentu.
