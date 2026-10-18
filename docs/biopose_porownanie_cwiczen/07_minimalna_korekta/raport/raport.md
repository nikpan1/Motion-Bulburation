# 07. MotionPatch — minimalna korekta jako wyjaśnienie

**Proponowany temat:** „Generowanie oszczędnych, biomechanicznie wiarygodnych korekt wykonania ćwiczenia na podstawie pojedynczej demonstracji referencyjnej”.

**Istota pomysłu:** zamiast mówić tylko „ruch różni się od wzorca”, system pokazuje najmniejszą uzasadnioną zmianę w wykonaniu użytkownika. Powstaje krótka animacja „Twoje wykonanie → proponowana korekta”, zachowująca jego proporcje ciała, dopuszczalny styl i pozostałe fragmenty ruchu.

> Status: koncepcja badawcza z uruchomionym modelem PCA na danych syntetycznych. Pełny edytor 3D, biomechaniczna kontrola wykonalności i ocena ekspertów pozostają zadaniami pracy. To najbardziej ambitny wizualnie kierunek z większym ryzykiem badawczym.

## 1. Kontekst i problem

Nałożenie szkieletu trenera na szkielet użytkownika pokazuje wiele rozbieżności jednocześnie. Nie wiadomo, które są istotne i od czego zacząć poprawę. Skopiowanie całej trajektorii trenera nie rozwiązuje problemu: ludzie różnią się proporcjami ciała, zakresem ruchu i celami ćwiczenia. Wyjaśnienie powinno odpowiadać na pytanie: **„co konkretnie musiałoby się zmienić w moim ruchu, aby model uznał go za bliższy intencji demonstracji?”**

PoseFix bada korekty pozy opisane językiem [S07](https://openaccess.thecvf.com/content/ICCV2023/html/Delmas_PoseFix_Correcting_3D_Human_Poses_with_Natural_Language_ICCV_2023_paper.html), MotionFix edycję sekwencji [S08](https://motionfix.is.tue.mpg.de/), a ExpertAF także wizualny feedback [S06](https://vision.cs.utexas.edu/projects/ExpertAF/). Nowość nie polega więc na samej animacji poprawionego człowieka. Kandydatem na wkład jest wspólne traktowanie minimalności zmiany, zachowania tożsamości ruchowej i wierności wyjaśnienia przy porównaniu z nowym wzorcem.

## 2. Cel pracy

Zbudować edytor warunkowany parą nagrań, który proponuje kilka możliwych korekt i wybiera jedną według kryteriów: poprawa zgodności z referencją, mały zakres edycji, zgodność z biomechaniką i wystarczająca pewność obserwacji. Metoda nie powinna wymagać programu korekcji dla każdego ćwiczenia.

**H1:** edycja ograniczona do wybranych fragmentów ciała i czasu zachowa więcej poprawnych właściwości użytkownika niż pełne przeniesienie ruchu wzorcowego, przy porównywalnej poprawie oceny eksperta. **H2:** pokazanie lokalnej korekty wraz z dowodem ułatwi użytkownikom wskazanie, co mają zmienić, bardziej niż sama mapa różnic.

Ocenie podlega kompromis na krzywej Pareto: przyrost jakości versus rozmiar edycji. Nie wolno ogłaszać najlepszego wariantu wyłącznie na podstawie funkcji kosztu, którą ten wariant sam optymalizuje.

## 3. Motywacja

Trener często przekazuje jedną uwagę naraz, ponieważ kilka jednoczesnych instrukcji utrudnia kontrolę ruchu. Odpowiednik cyfrowy powinien umieć wybrać ograniczoną zmianę i pokazać jej skutek. Może to pomóc osobom, dla których sam opis „utrzymuj pozycję” jest zbyt abstrakcyjny.

Dla badacza wartościowy jest dodatkowy aspekt: wygenerowana korekta może stanowić test modelu oceny. Jeśli drobna, nienaturalna perturbacja mocno poprawia jego wynik, oznacza to podatność na manipulację metryką, a nie sukces treningowy. Praca łączy zatem generowanie ruchu z audytem wyjaśnień.

## 4. Zakres pracy

MVP: analiza po zakończeniu powtórzenia, szkielet 3D, jedna osoba, stabilna kamera i ograniczony repertuar danych treningowych z testem na innych ćwiczeniach. Na wyjściu znajduje się maksymalnie jedna edycja regionu i przedziału czasu oraz lista właściwości zachowanych. Pełna siatka ciała jest rozszerzeniem, nie warunkiem ukończenia.

Zakres nie obejmuje szacowania sił mięśniowych ani obciążeń stawów wyłącznie z obrazu. Biomechaniczna wiarygodność w MVP oznacza kinematyczną spójność: długości segmentów, ciągłość, sensowny kontakt i brak niemożliwych skoków. Taki filtr nie jest jeszcze dowodem bezpieczeństwa medycznego.

Model może używać rotacji stawów, relacji przestrzennych i prędkości. Nie zawiera instrukcji „jeżeli to ćwiczenie X, ustaw kąt Y”. Cel korekty pochodzi z referencji i wyuczonej oceny par, a ograniczenia wynikają z ogólnego modelu człowieka.

## 5. Zastosowana metoda

Najpierw dopasowuje się fazy obu nagrań. Encoder pary tworzy reprezentację różnic, uwzględniając pewność pozy. Następnie edytor generuje kandydatów w przestrzeni ruchu użytkownika. W prostszej wersji jest to autoenkoder i optymalizacja latentna; ambitniejszy wariant wykorzystuje mały model dyfuzyjny z adapterem do gotowego prioru ruchu. Trening dużego modelu od zera nie jest realistycznym warunkiem magisterki.

Projektowany cel ma postać:

```text
L = zgodność_z_referencją
  + λ1 · wielkość_zmiany
  + λ2 · liczba_edytowanych_regionów_i_faz
  + λ3 · naruszenia_kinematyczne
  + λ4 · utrata_zachowanych_właściwości
```

Wagi dobiera się na walidacji, a nie osobno dla każdego testowego ćwiczenia. Wielkość zmiany liczy się po uwzględnieniu proporcji ciała; inaczej mniejszy użytkownik może być karany za sam rozmiar. Lista zachowanych właściwości obejmuje niewskazane fragmenty ruchu i oszacowane długości kości. Kontakt nie może być wymuszany tam, gdzie model obserwacji jest niepewny.

**Wyjaśnienie kontrfaktyczne** zawiera stan przed i po, zakres edycji oraz przewidywaną zmianę oceny. Ponowne przepuszczenie wygenerowanego ruchu przez niezależny evaluator i przez estymator po renderowaniu sprawdza, czy korzyść nie istnieje wyłącznie w latentnej reprezentacji. Ocena dwóch ekspertów na zaślepionych klipach testuje sens korekty. Kontrfaktyczny ruch opisuje odpowiedź modelu; nie dowodzi, że człowiek wykona zmianę ani że poprawi ona stan zdrowia.

Minimalność mierzy się na określonej przestrzeni kandydatów. Nie należy obiecywać globalnie najmniejszej korekty, jeśli algorytm wykonuje jedynie lokalną optymalizację. W razie kilku równorzędnych rozwiązań interfejs pokazuje alternatywy zamiast pozornej jedyności.

## 6. Materiał lub obiekt badań

MotionFix pomaga uczyć mechanizmu edycji, ale opisy zmian nie są etykietami poprawnej techniki ćwiczeń [S08](https://motionfix.is.tue.mpg.de/). PoseFix może posłużyć do wstępnej nauki relacji między pozami, lecz nie zastąpi danych czasowych [S07](https://openaccess.thecvf.com/content/ICCV2023/html/Delmas_PoseFix_Correcting_3D_Human_Poses_with_Natural_Language_ICCV_2023_paper.html). Fit3D dostarcza ruchów i proporcji ciała do budowy referencji [S12](https://fit3d.imar.ro/fit3d).

Potrzebny jest niewielki własny zbiór korekt: proponowane 200–300 par „wykonanie → korekta”, przygotowanych przez ekspertów na bezpiecznych demonstracjach lub w edytorze szkieletów. Dwie osoby oznaczają region, fazę, kierunek zmiany oraz dopuszczalną alternatywę. Cyfrowe perturbacje zapewniają dodatkowe pary z dokładnie znanym błędem, ale stanowią osobną część eksperymentu.

Podział obejmuje całe osoby, sesje i rodziny ćwiczeń; źródłowy ruch i jego wszystkie edycje należą do jednej części. Szczególnie ważny jest test osoby o innych proporcjach niż trener. Referencja nie może pochodzić z tej samej próby, która posłużyła do uczenia edytora.

Warunki licencyjne są warstwowe: MotionFix udostępnia opisy i metadane na CC BY 4.0 [S19](https://motionfix.is.tue.mpg.de/license.html), ale źródłowe ruchy AMASS i modele ciała mają własne warunki. Dostęp do tekstu opisu nie daje prawa do dowolnego wykorzystania całego zestawu ruchów.

## 7. Najważniejsze wyniki

**Rzeczywiście zmierzone, lecz wyłącznie syntetyczne:** stałe ziarno 20261018, dane i kod w pakiecie. Jednostki sygnału są umowne, nie są stopniami ani centymetrami. PCA nauczono na 180 akceptowanych wariantach; ruch testowy zawiera oddzielnie zachowany styl i wstrzyknięte lokalne odchylenie.

| Miara | Wynik demonstratora |
|---|---|
| RMSE wobec ukrytego ruchu bez błędu: przed | 0.08781 |
| RMSE: edycja rzadka | 0.00185 |
| RMSE: pełna projekcja PCA | 0.00043 |
| Udział zmienionych współrzędnych: rzadka / pełna | 25% / 100% |

Pełna projekcja osiąga mniejszy błąd, ale zmienia wszystkie kanały; wariant rzadki zmienia jeden. To kompromis, nie bezwarunkowa przewaga. Próg 1e-8 użyty do liczenia zmienionych wartości jest tolerancją numeryczną, nie regułą ćwiczenia. Generator zapewnia prostą strukturę ruchu. PCA nie zastępuje biomechanicznego walidatora.

Pełne [metryki JSON](../demo/wyniki/metryki.json), [dane NPZ](../demo/wyniki/dane.npz) i [log uruchomienia](../demo/uruchomienie.txt) umożliwiają sprawdzenie liczb.

**Planowane wyniki:** model edycji, zestaw trudnych przypadków, krzywa minimalności i jakości oraz badanie porównujące zrozumiałość trzech sposobów feedbacku: tekst, mapa różnic, animacja korekty. Kryterium projektowe: co najmniej 20% mniejsza objętość edycji niż pełna projekcja przy różnicy oceny ekspertów mieszczącej się w uprzednio ustalonej granicy równoważności. Wartość tej granicy trzeba ustalić z ekspertami przed eksperymentem.

Należy raportować odsetek korekt odrzuconych przez kontrolę kinematyczną, niezgodność evaluatorów i przypadki poprawy wyniku modelu bez poprawy w ocenie człowieka. To istotne rezultaty nawet wtedy, gdy hipoteza przewagi zostanie odrzucona.

## 8. Wniosek lub wkład pracy

Praca może wnieść metodę **wyjaśniania przez ograniczoną, kontrolowaną edycję**, a nie tylko atrakcyjną generację ruchu. Szczególnie wartościowy będzie protokół odróżniający sensowną korektę od działania wykorzystującego słabości modelu oceny. Nowość trzeba skonfrontować z ExpertAF i MotionFix, bez deklarowania pierwszeństwa samej idei wizualnego feedbacku.

## 9. Wizja implementowalnego pipeline i architektury

![Architektura edycji; poszczególne kontrakty opisano w tabeli.](../wizualizacje/pipeline.svg)

| Moduł | Artefakt wejściowy i wyjściowy | Konkretna odpowiedzialność |
|---|---|---|
| Rekonstrukcja | dwa MP4 → pozy, maski, skala | wspólny szkielet i ocena widoczności |
| Korespondencja | sekwencje → sparowane fazy | kontrola pominięć i niejednoznaczności |
| Proposal model | para ruchów → K kandydatów | zachowanie parametrów ciała użytkownika |
| Sparse selector | kandydaci → ograniczona edycja | kompromis poprawy i rozmiaru zmiany |
| Walidator | edycja → dopuszczenie lub odrzucenie | ciągłość, długości, kontakt i niezależna ocena |
| Renderer | dowody → animacja i JSON | użytkownik przed/po, nie anonimowy „idealny” szkielet |

Docelowe polecenie: `edit --reference trainer.mp4 --execution user.mp4 --budget one-region`. Budżet oznacza zakres wyjaśnienia, nie regułę techniki. Plik konfiguracji określa checkpoint, liczbę kandydatów, jednostki i sposób kontroli kontaktu. API zwraca `edit_mask`, `source_pose`, `candidate_pose`, `preserved_properties`, `score_before`, `score_after`, `validator_flags` i `alternatives`.

Wynik przechowuje zarówno oryginalną estymację, jak i korektę. Nie wolno nadpisać nagrania pacjenta animacją wyglądającą jak obserwacja. Przy odrzuceniu kandydatów aplikacja pokazuje „nie udało się przygotować wiarygodnej korekty”.

**Co można uruchomić już teraz:** [demo.py](../demo/demo.py) oraz [core.py](../demo/core.py) wykonują mechanizm opisany w sekcji wyników. To rzeczywisty kod, a nie pseudokod pełnego systemu. Polecenia `compare`, `edit`, `feedback` i `adapt` opisane wyżej są projektowanym API — nie zostały jeszcze zaimplementowane.

Z katalogu danej koncepcji:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r demo/requirements.txt
python demo/demo.py --seed 20261018
```

W Windows aktywacja: `.venv\Scripts\activate`. Po instalacji zależności demo działa offline na CPU, bez kont i danych z ograniczonym dostępem. Pakiet przetestowano w Pythonie 3.12.14 z NumPy 2.3.5, SciPy 1.17.0 i Matplotlib 3.10.8. Kod zapisuje dane, metryki oraz wykres SVG i PNG w `demo/wyniki`. Parametr `--out` pozwala zachować osobny katalog nowego uruchomienia.

Pełna implementacja powinna zapisywać wersję danych, podział osób i ćwiczeń, hash wag, konfigurację, jednostki, FPS i czasy etapów. Interfejs musi rozróżniać różnicę obserwowaną, ocenę jej znaczenia i zalecenie. Jedna demonstracja jest wejściem podczas użycia; nie oznacza uczenia całego modelu z jednego filmu.

## 10. Eksperymenty, ryzyka i plan wykonania

Baseline'y: bezpośrednie przeniesienie ruchu referencji, projekcja na prior akceptowanych ruchów, edycja bez ograniczenia zakresu oraz wariant bez walidatora. Ablacje osobno wyłączają zachowanie proporcji, maskę edycji i niezależny evaluator. Porównanie z gotowym modelem generatywnym musi używać tego samego budżetu kandydatów.

Ryzyko największe stanowią niewystarczające etykiety i pozorne spełnienie celu przez funkcję oceny. Plan awaryjny ogranicza edycję do jednego regionu i krótkiej sekwencji, pozostawiając pełny protokół ewaluacji. Nie należy usuwać niezależnej oceny tylko po to, aby uzyskać lepszy wynik.

Plan 22 tygodni: 1–4 dane i baseline; 5–8 model edycji; 9–12 maski i walidator; 13–16 eksperymenty; 17–19 ocena ekspertów; 20–22 interfejs i opis. Orientacyjny sprzęt: GPU 24 GB przy adapterach i cache ruchów; dla wariantu autoenkodera może wystarczyć 12–16 GB. Rezerwę czasową przeznacza się na retargeting i mapowanie stawów, nie na trening dużego modelu od zera.

## Wizualizacja wykonanego demonstratora

![Wykres danych syntetycznych. Wszystkie najważniejsze liczby i ograniczenia opisano również w sekcji wyników.](../demo/wyniki/eksperyment.svg)

Ilustracja pochodzi z dołączonego kodu i danych; nie przedstawia wyników pełnego systemu RGB.

## 11. Literatura i źródła

Przegląd problemowy, stan na **18.10.2026**. Zakres odczytu i ograniczenia są jawne; brak deklaracji kompletności przeglądu.

- **S06.** Ashutosh, Nagarajan, Pavlakos, Kitani, Grauman (2025). [ExpertAF: Expert Actionable Feedback from Video](https://vision.cs.utexas.edu/projects/ExpertAF/). CVPR; wcześniejszy preprint 2024. Weryfikacja: Oficjalna strona projektu.

- **S07.** Delmas, Weinzaepfel, Moreno-Noguer, Rogez (2023). [PoseFix: Correcting 3D Human Poses with Natural Language](https://openaccess.thecvf.com/content/ICCV2023/html/Delmas_PoseFix_Correcting_3D_Human_Poses_with_Natural_Language_ICCV_2023_paper.html). ICCV. Weryfikacja: Indeksowany abstrakt CVF, arXiv 2309.08480.

- **S08.** Athanasiou, Cseke, Diomataris, Black, Varol (2024). [MotionFix: Text-Driven 3D Human Motion Editing](https://motionfix.is.tue.mpg.de/). SIGGRAPH Asia. Weryfikacja: Oficjalny projekt, opis TMED i metadane.

- **S12.** Zespół AIFit / IMAR (2021). [Fit3D — dokumentacja danych](https://fit3d.imar.ro/fit3d). Oficjalna dokumentacja. Weryfikacja: Pełna strona opisu; osobno strona download.

- **S13.** IMAR (2026). [Fit3D — Terms and Conditions](https://fit3d.imar.ro/legal). Warunki dostępu, odczyt 2026. Weryfikacja: Pełne warunki; download wymaga konta.

- **S19.** Zespół MotionFix / MPI (2024). [MotionFix — License for MotionFix Dataset](https://motionfix.is.tue.mpg.de/license.html). Oficjalna dokumentacja. Weryfikacja: Pełna strona licencji.

## 12. Przykładowe zastosowanie produkcyjne — MotionPatch Studio

**Aplikacja:** narzędzie trenera do przygotowania krótkich wizualnych wskazówek dla klienta. Trener wybiera wykonanie użytkownika, otrzymuje propozycję lokalnej korekty i akceptuje animację przed wysłaniem. Klient ogląda suwak „przed / proponowana zmiana”, a następnie wykonuje kolejną próbę. Ten tryb pozwala wykorzystać metodę nawet przy zbyt małej wiarygodności na całkowicie autonomiczne zalecenia.

Pierwsza wersja działa asynchronicznie: kolejka generacji, walidacja, magazyn wersji korekty i lekki renderer WWW. Każda animacja ma oznaczenie, że jest propozycją, i odnośnik do źródłowego fragmentu. Własne dane z zgodami na zastosowanie komercyjne mogą służyć do późniejszego uczenia; badawcze wagi nie powinny być przenoszone bez audytu praw [S13](https://fit3d.imar.ro/legal), [S19](https://motionfix.is.tue.mpg.de/license.html).

Miary produktu to odsetek propozycji zaakceptowanych bez edycji przez trenera, czas przygotowania uwagi i poprawność jej zrozumienia przez klienta. Efekt zdrowotny wymaga odrębnego badania. Unikalną funkcją byłaby możliwość wskazania „pokaż tylko jedną zmianę”, przy zachowaniu pozostałej części osobistego wykonania.
