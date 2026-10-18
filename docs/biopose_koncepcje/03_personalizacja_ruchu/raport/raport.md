# Poprawić pomiar, zachować nietypowy ruch

**Koncepcja 03 — personalizacja ograniczeń biomechanicznych bez usuwania rzeczywistej asymetrii.**

Proponowany tytuł: **„Personalizowana i wyjaśnialna estymacja pozy człowieka zachowująca indywidualne cechy ruchu w obecności biomechanicznych modeli a priori”**.

> Status: projekt pracy, research do 18.10.2026. To koncepcja badania rekonstrukcji ruchu, nie gotowy system diagnostyczny. Dostęp do danych klinicznych nie został uzyskany; istnieje wariant bez takiej zależności.

## 1. Kontekst i problem

Model wyuczony na typowych ruchach może potraktować nietypową, lecz rzeczywistą kinematykę jako szum. Wygładzi ograniczone zgięcie, asymetrię kroku albo różnicę zakresu ruchu. Powstaje paradoks: wizualnie bardziej „naturalny” szkielet jest gorszym pomiarem badanej osoby.

Priory ruchu, takie jak HuMoR, pomagają rozwiązywać niejednoznaczne obserwacje [R11](https://openaccess.thecvf.com/content/ICCV2021/html/Rempe_HuMoR_3D_Human_Motion_Model_for_Robust_Pose_Estimation_ICCV_2021_paper.html). Nie wynika z tego, że model rozkładu populacji powinien narzucać konkretnej osobie symetrię lub typową amplitudę. Badania chodu SCI wskazują na potrzebę oceny modeli w docelowej populacji [R25](https://pubmed.ncbi.nlm.nih.gov/41398059/). DPPD z 2026 r. pokazuje, że personalizacja i analiza odchyleń chodu już są przedmiotem badań [R27](https://ojs.aaai.org/index.php/AAAI/article/view/37927). Nowością tej koncepcji ma być **kontrola utraty informacji podczas korekcji pozy**, nie samo rozpoznawanie anomalii.

## 2. Cel pracy

Sprawdzić, czy krótkie nagranie kalibracyjne pozwala dostroić model długości segmentów i miękkich priorytetów ruchu tak, aby odszumianie nie usuwało cech osobniczych. System ma pokazywać, które własności wynikają z kalibracji osoby, które z modelu populacyjnego, a które pozostają niepewne.

H1: personalizacja zmniejszy błąd rekonstrukcji na osobach o ruchu odbiegającym od wzorca treningowego. H2: poprawi zachowanie różnic lewo–prawo oraz amplitudy ruchu przy podobnej gładkości trajektorii. H3: wyjaśnienie rozdzielające wpływ danych, anatomii i wzorca populacyjnego ujawni przypadki nadmiernego „normalizowania” ruchu.

## 3. Motywacja

Monitorowanie ruchu ma sens tylko wtedy, gdy mierzy rzeczywistą zmianę, a nie zmianę dopasowania do modelu. Użytkownikami mogą być badacze rehabilitacji, laboratoria sportowe i zespoły analizujące zróżnicowanie antropometryczne. Najbardziej interesujący wynik pracy może być negatywny: wykazanie, że popularna regularizacja obniża MPJPE, ale zniekształca ważny wskaźnik asymetrii.

Nie zakłada się, że asymetria oznacza chorobę ani że symetria jest celem terapii. Praca rekonstruuje i opisuje ruch. Ocena kliniczna wymaga odrębnego badania i specjalisty.

## 4. Zakres pracy

Chód i jeden dodatkowy ruch, np. siad–wstawanie, analizowane offline. Model indywidualny obejmuje długości segmentów z niepewnością oraz parametry miękkiego prioru czasowego. Stałe, szerokie ograniczenia anatomiczne pozostają odrębne od statystycznego wzorca populacji. Zaobserwowany zakres podczas krótkiej kalibracji nie jest traktowany jako maksymalny fizjologiczny zakres stawu.

Wersja minimalna bada różnice między zdrowymi osobami i kontrolowane deformacje kinematyki. Wersja ambitna dodaje dane osób z zaburzeniami chodu po potwierdzeniu dostępu. Synteza ograniczenia ruchu nie zastępuje patologii i nie uprawnia do deklaracji walidacji klinicznej.

## 5. Zastosowana metoda

Projekt porównuje cztery warianty tej samej rekonstrukcji: bez prioru, ze wspólnym priorem, z personalizacją anatomii i z personalizacją anatomii oraz wzorca czasowego. Model wizji jest zamrożony. Dane kalibracyjne i oceniane próby tej samej osoby są rozłączne.

```text
p(X, θ_osoby | obraz, kalibracja)
  ∝ p(obraz | X) × p(X | θ_osoby) × p(θ_osoby | kalibracja)

E = E_obserwacja + λ_anatomia E_anatomia
  + λ_osoba E_prior_osoby + λ_populacja E_prior_populacji
```

Wagi priorów zależą od ilości i jakości kalibracji. Przy krótkiej lub zasłoniętej kalibracji prior osoby ma szeroki rozkład. W szczególności nie wolno zawężać anatomicznego zakresu do minimum i maksimum z kilku kroków. Spójne odchylenie potwierdzone w wielu widocznych klatkach ma pozostać w wyniku, nawet gdy jest rzadkie w populacji.

Estymacja skali wymaga znanej kamery i odniesienia metrycznego, np. niezależnie zmierzonego wzrostu, albo odpowiednich danych wielowidokowych. Z pojedynczego niekalibrowanego filmu raportuje się względne proporcje, a nie rzekomo dokładne długości kości. Parametry dostrajane z MoCap stanowią wariant z uprzywilejowaną informacją; muszą być odrębne od metody korzystającej tylko z wideo.

Wyjaśnienia powstają przez zamianę prioru indywidualnego na populacyjny oraz usuwanie fragmentów kalibracji. Raport pokazuje zmianę kąta, długości i wskaźnika asymetrii. To test zależności od modelu, a nie kontrfaktyczna rekomendacja, jak osoba powinna chodzić.

## 6. Materiał lub obiekt badań

| Materiał | Status i rola | Co wolno wnioskować |
|---|---|---|
| MoVi [R13](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157) | Główny kandydat: różni aktorzy, wideo i mocap | Personalizacja między osobami w zakresie dostępnych ruchów |
| AMASS [R12](https://amass.is.tue.mpg.de/) | Priory i eksperymenty projekcyjne | Kontrolowana analiza geometrii; nie niezależna walidacja RGB |
| OpenCap [R04](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462) | Uzupełniające próby i mapowanie do biomechaniki | Walidacja tylko w dostępnej populacji i zadaniach |
| SCAI-SCI [R26](https://github.com/SCAI-Lab/SCAI-SCI-Gait-Dataset) | Kandydat warunkowy, dostęp niepotwierdzony | Dokumentacja opisuje modele z wideo i mocap, nie surowe RGB |

Repozytorium SCAI-SCI wymaga dostępu credentialed przez PhysioNet, nie publikuje surowych filmów, a przykładowe cytowanie zawiera jeszcze DOI `TODO` [R26](https://github.com/SCAI-Lab/SCAI-SCI-Gait-Dataset). Nie opieramy harmonogramu na założeniu natychmiastowego pobrania. Modele SMPL z wideo mogą służyć do oceny **modułu korekty**, lecz nie do ponownej ewaluacji detektora obrazu. Jeśli dostęp nie zostanie potwierdzony do 4. tygodnia, praca pozostaje badaniem personalizacji i zachowania nietypowej kinematyki bez deklaracji klinicznych.

Podział między osobami musi uwzględniać, że część MoVi jest także obecna w AMASS. Przed treningiem i testem wykonuje się kontrolę identyfikatorów osób, sekwencji i pretrainingu checkpointów. Nie wolno uznać różnych formatów tego samego ruchu za niezależne dane.

## 7. Najważniejsze wyniki

Planowane rezultaty to: zależność błędu od długości kalibracji, pomiar utraty asymetrii, porównanie bias–variance i katalog ruchów nadmiernie upodobnionych do wzorca. Wynik kliniczny nie jest na tym etapie dostępny.

**Zmierzone w demonstratorze:** dwa syntetyczne przebiegi zgięcia kolan; 80 próbek kalibracji, 160 próbek testu i znana faza. Ziarno 20261018. Parametry wybrano tak, aby istniała rzeczywista asymetria.

| Miara | Wariant / przed | Wariant / po |
|---|---|---|
| MAE kątów | 5.10° — prior populacyjny | 1.97° — osobniczy |
| Bias różnicy ROM między stronami | 14.11° | 1.37° |
| MAE surowej obserwacji | 4.67° | Wspólne wejście obu metod |

ROM oznacza tutaj podwójną amplitudę dopasowanej harmonicznej, a nie ekstremum zaszumionych punktów. Sztywny wzorzec populacyjny pogarsza MAE względem surowej obserwacji. To kontrolowany przykład możliwego biasu; nie jest klinicznym eksperymentem ani dowodem, że personalizacja zawsze pomaga.

Pełne liczby i parametry: [metryki.json](../demo/wyniki/metryki.json); dane do odtworzenia: [dane.npz](../demo/wyniki/dane.npz).

Roboczy sukces na rzeczywistych danych: obniżenie błędu wskaźnika asymetrii co najmniej o 20% względem prioru populacyjnego przy niegorszym MAE kątów w ustalonej tolerancji. Tolerancję należy ustalić na zbiorze rozwojowym i powiązać z dokładnością referencji. To kryterium planowania, nie oczekiwany efekt terapeutyczny. Wartości naturalnego zakresu ruchu nie będą dobierane tak, aby wymusić przewagę modelu osobniczego.

## 8. Wniosek lub wkład pracy

Wkładem może być metoda personalizacji z kontrolą niepewności kalibracji oraz benchmark „zachowania informacji o ruchu” przy korekcji biomechanicznej. Propozycja przesuwa uwagę z samej plausibility na zgodność z ruchem danej osoby. Granica nowości względem DPPD polega na rekonstrukcji i kontroli zniekształceń kinematyki, a nie klasyfikacji patologii [R27](https://ojs.aaai.org/index.php/AAAI/article/view/37927).

## 9. Architektura i uruchamialny pipeline

![Pipeline: kalibracja osoby i odrębne wideo testowe → estymator → model anatomii i prior osoby → korekta → audyt zachowania asymetrii.](../wizualizacje/pipeline.svg)

| Moduł | Wejście → wyjście | Implementacja |
|---|---|---|
| Kalibracja | Wybrane widoczne klipy → `subject_model.json` | Robust fitting proporcji; zakres niepewności parametrów |
| Estymator | Wideo testowe → pozycje i confidence | Zamrożony model; bazowo MotionBERT [R01](https://openaccess.thecvf.com/content/ICCV2023/html/Zhu_MotionBERT_A_Unified_Perspective_on_Learning_Human_Motion_Representations_ICCV_2023_paper.html) |
| Adapter anatomii | Punkty → wspólny model segmentów | Jawne definicje osi i długości |
| Personalizacja | Poza + model osoby → korekta | Hierarchiczne priory; ograniczona liczba parametrów |
| Audyt | Wariant osobniczy i populacyjny → różnice | ROM, amplituda, faza, asymetria lewo–prawo |
| Raport | Wyniki → JSON/CSV i przebiegi | Pokazuje także niepewną lub odrzuconą kalibrację |

Na starcie wystarczy model 3D o kilku parametrach antropometrycznych i łagodnym priorze czasowym. Rozbudowany model mięśniowo-szkieletowy jest rozszerzeniem, a jego rotacje muszą być porównywane w tych samych układach [R28](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006223). Nie wyznacza się osi anatomicznych przez arbitralne nazwanie kątów Eulera.

**Działający demonstrator** dotyczy kątów obu kolan, a nie pełnego szkieletu: dopasowuje harmoniczny wzorzec osobniczy z 80 odrębnych próbek i ocenia 160 próbek testowych. Faza ruchu jest znana z generatora — w docelowym systemie trzeba ją estymować. Kod nie używa danych testowych do dopasowania prioru, ale do ewaluacji amplitudy korzysta z pełnej testowej trajektorii.

Uruchomienie dołączonego kodu z katalogu danej koncepcji (Python 3.12):

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r demo/requirements.txt
python demo/demo.py --seed 20261018
```

W Windows aktywacja: `.venv\Scripts\activate`. Instalacja zależności wymaga dostępu do repozytorium pakietów; samo demo po instalacji działa offline, bez GPU i kont. [Kod](../demo/demo.py) zapisuje `demo/wyniki/metryki.json`, `dane.npz`, `eksperyment.svg` i `eksperyment.png`. [Log wykonanego uruchomienia](../demo/uruchomienie.txt) dokumentuje faktyczne wykonanie w Pythonie 3.12.14. Piny użyte w pakiecie: NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8.

Pełny system ma dodatkowo zapisywać `run_id`, hash konfiguracji, commit kodu, hash checkpointu, wersję danych, podział osób, FPS, jednostki, układ współrzędnych oraz błędy każdego etapu. Są to wymagania docelowe, a nie funkcje już zaimplementowane w demonstratorze.

Planowane, jeszcze niezaimplementowane CLI:

```text
python -m biopose personalize --calibration subject/calibration.json
python -m biopose reconstruct --subject-model subject_model.json --split heldout
python -m biopose compare-priors --personal --population --no-prior
```

## 10. Plan eksperymentalny

Ocenia się długości kalibracji np. 5, 15 i 30 sekund, różną jakość keypointów oraz ruchy obecne i nieobecne w kalibracji. To poziomy eksperymentu, nie deklaracja, że pięć sekund wystarcza. Należy uwzględnić trudny test: kalibracja z asymetrią, której wielkość zmienia się w późniejszym nagraniu. Model osoby nie może zamrozić rzeczywistej zmiany.

Miary: MPJPE, MAE kątów, różnica ROM, błąd fazy, bias wskaźnika asymetrii i błąd jego zmiany między sesjami. Dla asymetrii `A=(L−R)/(0,5×(L+R)+ε)` trzeba raportować również wartości L i R oraz zabezpieczenie małego mianownika. Dla kątów o zakresie bliskim zeru preferowana jest różnica w stopniach. Do zgodności pomiarów służą wykresy Bland–Altmana, nie sama korelacja.

Ablacje rozdzielają personalizację długości, wzorca czasowego i wag jakości. Kontrole negatywne: model innej osoby, skrócona kalibracja i błędne założenie symetrii. Wyjaśnienie ma poprawnie wskazać zmianę źródła prioru; można mierzyć, jak często objaśniony kierunek zmiany zgadza się z ponowną rekonstrukcją. Przedziały niepewności wyników liczy się przez bootstrap po osobach; zestawienie per osoba pozostaje obowiązkowe.

## 11. Wykonalność i plan

24 tygodnie: 1–4 dostęp, mapowania i decyzja o zakresie klinicznym; 5–8 baseline; 9–12 kalibracja; 13–17 testy zachowania cech; 18–20 audyt i przypadki błędne; 21–24 redakcja. Jedna GPU 12–24 GB do inferencji oraz CPU do optymalizacji to wstępny budżet techniczny. Nie ma zależności od rekrutacji pacjentów w wariancie minimalnym.

Główne ryzyka to samopotwierdzający się prior dopasowany do błędnych predykcji i przeciek tej samej osoby między źródłami danych. Odpowiedź: kalibracja na wysokiej jakości obserwacjach, analiza czułości, porównanie z niezależną referencją i jawny manifest danych. Bez odpowiedniej referencji wolno oceniać spójność, lecz nie twierdzić, że poprawiono dokładność kinematyczną.

**Omówienie w 60 sekund:** „Standardowy model może poprawiać szkielet w stronę typowego chodu i usuwać rzeczywistą asymetrię. Chcę dostroić jego założenia do konkretnej osoby na oddzielnym nagraniu. Sprawdzę, czy odszumianie zachowuje amplitudę i różnice między stronami. Wyjaśnienie pokaże, ile zmiany wynika z danych, ile z modelu osoby, a ile z priorytetów populacyjnych”.

## Wizualizacja wykonanego demonstratora

![Dane syntetyczne: wykres mechanizmu i jego ograniczeń. Wszystkie kluczowe liczby oraz interpretację podano również w sekcji „Najważniejsze wyniki”.](../demo/wyniki/eksperyment.svg)

Wykres został wygenerowany z dołączonego kodu. Wszystkie dane wejściowe do odtworzenia znajdują się w `demo/wyniki/dane.npz`.

## Literatura i źródła

Źródła dobrano problemowo; nie jest to kompletny przegląd systematyczny. Data weryfikacji: 18.10.2026. Status odczytu i ograniczenia zapisano również w osobnym folderze `research`.

- **R01.** Zhu i in. (2023). [MotionBERT: A Unified Perspective on Learning Human Motion Representations](https://openaccess.thecvf.com/content/ICCV2023/html/Zhu_MotionBERT_A_Unified_Perspective_on_Learning_Human_Motion_Representations_ICCV_2023_paper.html). ICCV. Status: publikacja konferencyjna; abstrakt i oficjalne repozytorium.

- **R04.** Uhlrich i in. (2023). [OpenCap: Human movement dynamics from smartphone videos](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462). PLOS Computational Biology. Status: artykuł recenzowany; tekst, metoda, dostępność danych.

- **R11.** Rempe i in. (2021). [HuMoR: 3D Human Motion Model for Robust Pose Estimation](https://openaccess.thecvf.com/content/ICCV2021/html/Rempe_HuMoR_3D_Human_Motion_Model_for_Robust_Pose_Estimation_ICCV_2021_paper.html). ICCV. Status: publikacja konferencyjna; abstrakt.

- **R12.** Mahmood i in. (2019). [AMASS: Archive of Motion Capture as Surface Shapes](https://amass.is.tue.mpg.de/). ICCV / strona danych. Status: oficjalna strona i licencja.

- **R13.** Ghorbani i in. (2021). [MoVi: A large multi-purpose human motion and video dataset](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157). PLOS ONE 16(6):e0253157. Status: artykuł recenzowany; strona danych i narzędzi.

- **R25.** Natraj i in. (2025). [3D pose estimation for scalable remote gait kinematics assessment](https://pubmed.ncbi.nlm.nih.gov/41398059/). rekord publikacji PubMed. Status: abstrakt PubMed; pełny tekst PMC ograniczony CAPTCHA.

- **R26.** SCAI Lab / Paez-Granados i in. (2026). [SCAI-SCI Gait Dataset — dokumentacja](https://github.com/SCAI-Lab/SCAI-SCI-Gait-Dataset). oficjalne repozytorium. Status: dokumentacja dostępu i modalności; dostęp do plików niepotwierdzony.

- **R27.** Wan, Zhao (2026). [Diffusion-based Personalized Pathology Disentanglement for Impaired Gait Analysis](https://ojs.aaai.org/index.php/AAAI/article/view/37927). AAAI 40(12):9648–9656. Status: publikacja recenzowana; abstrakt i metadane.

- **R28.** Seth i in. (2018). [OpenSim: Simulating musculoskeletal dynamics and neuromuscular control to study human and animal movement](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006223). PLOS Computational Biology. Status: artykuł recenzowany; oficjalny tekst.

## 12. Przykładowe zastosowanie produkcyjne — MyMotion Track

**Aplikacja do porównywania ruchu tej samej osoby w kolejnych sesjach**, przeznaczona dla gabinetów fizjoterapeutycznych i zespołów przygotowania motorycznego. MyMotion Track to nazwa robocza produktu. Jego wyróżnikiem byłoby zachowanie indywidualnej kinematyki podczas odszumiania, tak aby rzeczywista asymetria lub zmiana amplitudy nie znikała wskutek dopasowania do wzorca populacyjnego.

### Przykładowy scenariusz użycia

Podczas pierwszej wizyty specjalista nagrywa kilka prób chodu w ustalonych warunkach i tworzy profil pomiarowy osoby. W kolejnych tygodniach pacjent lub zawodnik powtarza ten sam protokół. Aplikacja zestawia przebiegi kątów, zakres ruchu i różnice między stronami. Jeśli pojawia się zmiana, specjalista może sprawdzić odpowiadające jej nagrania oraz informację, jak bardzo wynik zależy od indywidualnego modelu.

Przykładowy komunikat brzmiałby: „W tej sesji zmienił się oszacowany zakres zgięcia lewej nogi; różnica pozostaje widoczna również przy osłabieniu prioru osobniczego”. Gdy warunki nagrania nie pozwalają na porównanie, system oznacza sesję do kontroli. Interpretacja przyczyny zmiany i decyzja o dalszym postępowaniu należą do specjalisty.

### Najważniejsze funkcje produktu

| Funkcja | Zastosowanie praktyczne | Element wykorzystujący pracę magisterską |
|---|---|---|
| Kalibracja profilu osoby | Uwzględnienie proporcji i jakości obserwacji | Personalizacja modelu biomechanicznego |
| Oś czasu sesji | Porównywanie pomiarów przy tym samym protokole | Rekonstrukcja z kontrolą parametrów |
| Porównanie lewej i prawej strony | Obserwacja rzeczywistych różnic ruchu | Zachowanie asymetrii przy korekcie |
| Podgląd wpływu prioru | Sprawdzenie, czy zmiana pochodzi z danych, czy modelu | Interwencje osobniczy–populacyjny |
| Wersjonowanie profilu | Odtworzenie wcześniejszych analiz | Jawne rozdzielenie kalibracji i oceny |

**Pierwsza wersja produktu:** portal dla specjalisty z jednym testem chodu, rejestracją sesji, porównaniem dwóch nagrań i eksportem przebiegów. Nagrania powstawałyby początkowo w placówce, według tej samej instrukcji. Zbieranie danych w domu można byłoby dodać po sprawdzeniu odporności na różne warunki nagrania.

**Architektura wdrożenia:** panel webowy, baza osób i sesji, usługa estymacji oraz magazyn wersjonowanych profili osobniczych. Profil referencyjny pozostawałby zamrożony na czas porównania. Nową kalibrację zapisywano by jako osobną wersję, ponieważ automatyczne dostrajanie do każdej nowej sesji mogłoby ukryć zmianę, którą aplikacja ma mierzyć. Ponowne przeliczenie starszych sesji wymagałoby jawnego wskazania wersji modelu.

**Wartość do zweryfikowania przed wdrożeniem:** powtarzalność pomiaru i zdolność zachowania zmian potwierdzonych niezależną referencją. Należałoby ocenić błąd różnicy między sesjami, utratę asymetrii oraz wrażliwość na długość kalibracji. Zastosowanie do konkretnej populacji klinicznej wymagałoby walidacji w tej populacji; samo działanie na syntetycznych przebiegach kolan nie rozstrzyga jego przydatności.
