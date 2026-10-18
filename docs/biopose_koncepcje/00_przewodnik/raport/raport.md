# Pięć koncepcji pracy magisterskiej: biomechanika, wizja komputerowa i wyjaśnialność

**Temat nadrzędny:** „Biomechanicznie i wyjaśnialnie wspomagana estymacja pozy człowieka z wykorzystaniem wizji komputerowej”.

**Data opracowania i przeglądu:** 18 października 2026. **Forma:** pięć niezależnych, rozbudowanych koncepcji, pełne raporty Markdown i HTML, rejestry researchu i pięć uruchomionych demonstratorów. **Założenie organizacyjne:** około 24 tygodni pracy, gotowy estymator wizji, jedna stacja robocza, bez treningu dużego modelu od zera.

> To dossier projektowe, nie pięć zakończonych prac. Oddzielamy wyniki autorów publikacji, hipotezy przyszłych prac oraz pomiary z dołączonych syntetycznych demonstratorów. Nowość jest uzasadnioną propozycją do dalszej weryfikacji, nie deklaracją pierwszeństwa naukowego.

## 1. Rekomendacja wyboru

**Najbardziej zrównoważona propozycja: koncepcja 01, audyt korekty.** Ma wyraźny problem, możliwy do ograniczenia zakres i mierzalną wyjaśnialność. Wkład można zrealizować jako moduł do istniejącego estymatora, bez zależności od rekrutacji pacjentów. Koncepcja 02 jest dobrym wyborem przy zainteresowaniu statystyką i rzetelną ewaluacją. Koncepcja 03 ma duży potencjał badawczy, lecz wymaga szczególnej ostrożności w doborze danych. Koncepcja 04 jest najbardziej związana z geometrią świata i kontaktem. Koncepcja 05 daje najbardziej naturalną demonstrację interakcji z użytkownikiem.

Ta rekomendacja jest oceną projektową przy przyjętych zasobach. Nie jest rankingiem opublikowanej skuteczności ani wynikiem ilościowego porównania tych niezaimplementowanych jeszcze systemów.

| Kierunek | Jedno pytanie naukowe | Główny wkład | Największe ryzyko | Minimalny zakres |
|---|---|---|---|---|
| **01. Audyt korekty** | Które ograniczenie poprawiło lub zepsuło pomiar? | Interwencje w solver i wierność wyjaśnień | Niezgodność definicji stawów | Kończyny dolne, korekta pozy 3D |
| **02. Niepewność i odmowa** | Czy przedział pozostaje wiarygodny po korekcie? | Kalibracja całego pipeline i selektywna predykcja | Mało niezależnych osób; shift | Zamrożony estymator, ensemble i kalibracja |
| **03. Personalizacja** | Czy odszumianie usuwa prawdziwą asymetrię? | Zachowanie cech osobniczych | Bias kalibracji i dostęp kliniczny | Osoby z MoVi + kontrolowane odchylenia |
| **04. Kontakt** | Kiedy błędna fizyka szkodzi trajektorii? | Niepewny kontakt i audyt wpływu | Skala, podłoże, ruch kamery | Statyczna kamera i płaska podłoga |
| **05. Aktywna ergonomia** | Który dodatkowy pomiar najbardziej pomoże ocenie? | Wartość informacji w pętli pomiaru | Brak kontekstu RULA i dłoni | Replay dodatkowego widoku lub korekty punktu |

## 2. Pełne raporty

Każdy raport zawiera osiem wymaganych elementów: kontekst i problem, cel, motywację, zakres, metodę, materiał badawczy, status i konkretne wyniki oraz wkład. Następnie rozwija architekturę, kontrakty modułów, plan eksperymentów, ryzyka, harmonogram i krótką wypowiedź do omówienia projektu.

| Raport | Wersja atrakcyjna wizualnie | Wersja tekstowa | Osobna historia |
|---|---|---|---|
| 01. Audyt korekty | [HTML](../../01_audyt_korekty/raport/raport.html) | [Markdown](../../01_audyt_korekty/raport/raport.md) | [Research](../../01_audyt_korekty/research/historia_analizy_i_researchu.md) |
| 02. Niepewność i odmowa | [HTML](../../02_niepewnosc_i_odmowa/raport/raport.html) | [Markdown](../../02_niepewnosc_i_odmowa/raport/raport.md) | [Research](../../02_niepewnosc_i_odmowa/research/historia_analizy_i_researchu.md) |
| 03. Personalizacja | [HTML](../../03_personalizacja_ruchu/raport/raport.html) | [Markdown](../../03_personalizacja_ruchu/raport/raport.md) | [Research](../../03_personalizacja_ruchu/research/historia_analizy_i_researchu.md) |
| 04. Kontakt | [HTML](../../04_kontakt_z_podlozem/raport/raport.html) | [Markdown](../../04_kontakt_z_podlozem/raport/raport.md) | [Research](../../04_kontakt_z_podlozem/research/historia_analizy_i_researchu.md) |
| 05. Ergonomia | [HTML](../../05_aktywna_ergonomia/raport/raport.html) | [Markdown](../../05_aktywna_ergonomia/raport/raport.md) | [Research](../../05_aktywna_ergonomia/research/historia_analizy_i_researchu.md) |

Raporty są samodzielne merytorycznie: ich kluczowe argumenty, tabele wyników, ograniczenia i bibliografia są obecne w obu formatach. HTML ma osadzone obrazy, style i skrypt nawigacji; można skopiować pojedynczy plik i czytać go offline. Markdown używa względnych linków do ilustracji, ale treść i tabele nie wymagają ich do zrozumienia wyniku. Kod i historia researchu są dodatkowymi artefaktami, nie zastępują treści raportu.

## 3. Co wynika z researchu

Przegląd objął 28 wybranych źródeł: publikacje pierwotne, oficjalne opisy projektów i dokumentację zbiorów. Jest to **przegląd problemowy**, nie pełny przegląd systematyczny: nie deklarujemy wyczerpującego wyszukania wszystkich artykułów, formalnego PRISMA ani metaanalizy.

| Nurt | Najbliższe odniesienia | Konsekwencja dla proponowanych prac |
|---|---|---|
| Reprezentacja i rekonstrukcja | MotionBERT [R01](https://openaccess.thecvf.com/content/ICCV2023/html/Zhu_MotionBERT_A_Unified_Perspective_on_Learning_Human_Motion_Representations_ICCV_2023_paper.html), SAM 3D Body [R23](https://ai.meta.com/research/publications/sam-3d-body-robust-full-body-human-mesh-recovery/) | Gotowe modele są komponentami; zmiana backbone’u nie wystarcza jako wkład |
| Anatomia i biomechanika | KinePose [R03](https://arxiv.org/abs/2207.12841), BioPose [R02](https://arxiv.org/html/2501.07800v1), OpenCap [R04](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462), OpenCap Monocular [R05](https://arxiv.org/html/2603.24733v1) | Samo połączenie wizji z IK jest istniejącym rozwiązaniem |
| Niepewność | D3DP [R07](https://arxiv.org/abs/2303.11579), DiffPose [R08](https://openaccess.thecvf.com/content/ICCV2023/html/Holmquist_DiffPose_Multi-hypothesis_Human_Pose_Estimation_using_Diffusion_Models_ICCV_2023_paper.html), CUPS [R06](https://proceedings.mlr.press/v267/zhang25g.html) | Trzeba badać konkretną lukę: korektę, pokrycie i odmowę |
| Ruch globalny i kontakt | WHAM [R09](https://openaccess.thecvf.com/content/CVPR2024/html/Shin_WHAM_Reconstructing_World-grounded_Humans_with_Accurate_3D_Motion_CVPR_2024_paper.html), PhysPT [R10](https://openaccess.thecvf.com/content/CVPR2024/html/Zhang_PhysPT_Physics-aware_Pretrained_Transformer_for_Estimating_Human_Dynamics_from_Monocular_CVPR_2024_paper.html) | Nowość dotyczy błędnych założeń kontaktu i ich audytu |
| Personalizacja i nietypowy chód | Badanie SCI [R25](https://pubmed.ncbi.nlm.nih.gov/41398059/), DPPD [R27](https://ojs.aaai.org/index.php/AAAI/article/view/37927) | Rozdzielić rekonstrukcję ruchu, ocenę anomalii i diagnozę |
| Zależność od zadania końcowego | BioModule [R24](https://arxiv.org/abs/2607.08725), ergonomia OpenPose [R22](https://www.sciencedirect.com/science/article/pii/S0169814121000822) | Propagacja błędów do biomechaniki i ocen też ma wcześniejsze prace |
| Ocena wyjaśnień | Sanity Checks [R19](https://proceedings.neurips.cc/paper/2018/hash/294a8ed24b1ad22ec2e7efea049b8737-Abstract.html), kontrfaktyczna analiza postawy [R20](https://pmc.ncbi.nlm.nih.gov/articles/PMC10215866/) | Wartość XAI musi być mierzona, nie tylko zilustrowana |

Uwzględniono bliskie prace z 2026 r.: OpenCap Monocular (preprint z 25 marca), DPPD (AAAI, 14 marca) i Pose-to-Biomechanics (preprint z 9 lipca) [R05](https://arxiv.org/html/2603.24733v1)[R27](https://ojs.aaai.org/index.php/AAAI/article/view/37927)[R24](https://arxiv.org/abs/2607.08725). Zestawienie nie ogłasza żadnej metody „najnowszym SOTA”; nie odtworzono ich benchmarków. SAM 3D Body wykorzystuje inną reprezentację ciała, MHR, dlatego nie jest automatycznie zamiennikiem pipeline’u SMPL/OpenSim [R23](https://ai.meta.com/research/publications/sam-3d-body-robust-full-body-human-mesh-recovery/).

## 4. Gdzie dokładnie może leżeć nowość

| Kierunek | Co już istnieje | Węższa, proponowana nowość | Co może ją podważyć |
|---|---|---|---|
| 01 | Korekcja biomechaniczna | Audyt wpływu czynników i detekcja szkodliwej korekty | Bliska praca z takim samym protokołem interwencji |
| 02 | Hipotezy i conformal prediction | Kalibracja po niezmiennym solverze, określona jednostka pokrycia, powody odmowy | Metoda pokrewna badająca już tę samą kombinację |
| 03 | Priory i personalizacja | Pomiar zachowania cech podczas odszumiania i odporność na nadmierną normalizację | Brak niezależnej referencji cech osobniczych |
| 04 | Ograniczenia kontaktu | Audyt i odporność na błędne kontakty oraz błędną płaszczyznę | Poprawa tylko poślizgu, bez poprawy rekonstrukcji |
| 05 | Automatyczna ergonomia i XAI | Wybór obserwacji według oczekiwanej zmiany decyzji i kosztu | Równoważne wyniki prostego wyboru punktu przy progu |

W każdej koncepcji test negatywny jest pełnoprawnym rezultatem. Jeśli hipoteza upadnie, praca nadal może wnieść wartościowy protokół, analizę ograniczeń i poprawnie zreprodukowany benchmark. Dobry temat magisterski nie wymaga obietnicy pokonania wszystkich istniejących metod.

## 5. Dane, dostęp i rzeczywista referencja

| Zasób | Co faktycznie wspiera | Warunek i ryzyko |
|---|---|---|
| Human3.6M | RGB i kontrolowaną ocenę 3D [R14](https://vision.imar.ro/human3.6m/description.php) | [EULA akademicka](https://vision.imar.ro/human3.6m/eula.php), wymagane cytowania; mało osób testowych |
| MoVi | Wideo, mocap, różne osoby i częściowo pokrywające się modalności [R13](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157) | [Strona danych i licencja](https://www.biomotionlab.ca/movi/); wybrać faktycznie sparowane podzbiory |
| AMASS | Modele ruchu, priory i projekcje [R12](https://amass.is.tue.mpg.de/) | [Licencja](https://amass.is.tue.mpg.de/license.html); nie zastępuje zbioru filmów RGB; sprawdzić overlap |
| 3DPW | Pozy w naturalnych warunkach [R15](https://virtualhumans.mpi-inf.mpg.de/3DPW/evaluation.html) | [Licencja](https://virtualhumans.mpi-inf.mpg.de/3DPW/license.html); oceny wyrównane i globalne rozdzielone |
| OpenCap | Próby walidacyjne i biomechanika [R04](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462) | [SimTK](https://simtk.org/projects/opencap); sprawdzić dostępność filmów i odpowiadających im referencji |
| AddBiomechanics | Dane ruchu i sił [R16](https://arxiv.org/abs/2406.18537) | [Dokumentacja](https://addbiomechanics.org/download_data.html); brak założenia, że są sparowane filmy |
| SCAI-SCI | Warunkowy test korekty na nietypowym chodzie [R26](https://github.com/SCAI-Lab/SCAI-SCI-Gait-Dataset) | Credentialed access, brak surowego RGB, pliki niepozyskane; repozytorium ma nierozstrzygnięte metadane wydania |

**Nie pobierano ani nie akceptowano w imieniu użytkownika ograniczonych zbiorów i modeli.** Raport nie zakłada ich natychmiastowej dostępności. Dostęp do kodu, wag, modelu ciała i danych to osobne warunki licencyjne. Np. [licencja modelu SMPL](https://smpl.is.tue.mpg.de/modellicense.html) wymaga osobnego uwzględnienia. Dane ograniczone licencją nie powinny trafić do usługi automatycznie udostępniającej uploady; dotyczy to hostowanego AddBiomechanics [R17](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0295152)[R26](https://github.com/SCAI-Lab/SCAI-SCI-Gait-Dataset).

Trzeba odróżniać trzy rodzaje odniesienia: pomiar markerowy, dopasowanie modelu do pomiaru i predykcję innego algorytmu. Żaden z nich nie jest bezbłędną prawdą anatomiczną. Ocena musi uwzględniać definicję centrów stawów, artefakty tkanek miękkich i sposób wyznaczenia kątów.

## 6. Co już można uruchomić

Wykonano pięć osobnych skryptów CPU. Każdy ma seed 20261018, zapis danych NPZ, metryk JSON i wykresu SVG/PNG. To eksperymenty mechanizmów, nie pełne systemy wizyjne. Wyniki są deterministyczne w granicach dokładności bibliotek numerycznych przy wskazanych wersjach.

| Demo | Rzeczywiście wykonany eksperyment | Wybrany pomiar | Czego nie obejmuje |
|---|---|---|---|
| 01 | Nieliniowa korekta 2D i trzy ablacje | Błąd punktów 44,59 → 12,13 mm | RGB, pełne 3D, anatomiczne rotacje |
| 02 | Kalibracja na 400 sekwencjach, test 400 | Pokrycie 90,25%; po zmianie szumu 6,75% | Rzeczywiste osoby, formalna gwarancja przy shift |
| 03 | Odrębna kalibracja harmoniczna kolan | MAE 5,10° → 1,97° względem prioru populacyjnego | Detekcja fazy, anatomia 3D, dane kliniczne |
| 04 | Ważone dopasowanie trajektorii stopy | Wymach: twardy 30,28 mm; miękki 26,75 mm RMSE | Pełna dynamika, kamera i siły |
| 05 | Dwa kąty, wybór pomiaru przez Monte Carlo | Entropia 1,487 → 1,043 bit | RULA/REBA, pomiar ludzi, trafność ergonomiczna |

Podane jednostki pochodzą z jawnego generatora. Nie są wartościami osiągniętymi na Human3.6M, MoVi ani OpenCap. Szczegółowe ograniczenia i pełne wyniki znajdują się w raportach. Wykresy nie zostały narysowane z wymyślonych przewag metod; wynikają z uruchomionego kodu.

Uruchomienie pojedynczego demo z głównego katalogu pakietu:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r 01_audyt_korekty/demo/requirements.txt
python 01_audyt_korekty/demo/demo.py --seed 20261018
```

Pozostałe foldery mają taki sam układ. Po zainstalowaniu zależności skrypty działają offline i nie wymagają GPU ani kont. W Windows polecenie aktywacji to `.venv\Scripts\activate`. Zweryfikowane środowisko: Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8. Pełny pipeline musi dopiero dodać wejście RGB, adaptery modeli, dane rzeczywiste, mapowanie anatomii i docelową ewaluację.

## 7. Wspólny kontrakt przyszłej implementacji

Poniższy kontrakt pozwala uniknąć pięciu nieporównywalnych systemów. Jest specyfikacją do wdrożenia, a nie twierdzeniem o obecności kompletnego pakietu `biopose`.

```text
wejście:
  video.mp4 + timestamps + manifest danych
  camera.json: K, R, t, jednostka, układ odniesienia
  subject.json: tylko legalnie dostępne parametry kalibracji

cache pośredni:
  keypoints_2d[T,J,2], confidence[T,J], visible[T,J]
  pose_3d[T,J,3], root[T,3], fps, joint_names
  hypotheses[H,T,J,3] — jeśli używane

wyjście:
  pose_raw.npz, pose_refined.npz
  angles.csv, uncertainty.json, explanation.json
  metrics.json, overlay.mp4, report.html

proweniencja:
  commit + config hash + checkpoint hash + data version
  split subject IDs + units + skeleton mapping + seed
```

Kalibracja kamery, synchronizacja, jednostki i mapowanie stawów są częścią metody. Bez nich porównanie „milimetrów” z różnych reprezentacji może nie mieć sensu. Cache pozwala odróżnić zmianę algorytmu korekty od zmiany modelu wizji. Interfejs modułu powinien odmawiać pracy na brakujących metadanych, zamiast zgadywać skalę i kolejność stawów.

## 8. Jak mierzyć biomechanikę i wyjaśnialność

Wspólny zestaw minimalny obejmuje geometrię, biomechanikę, niepewność i wyjaśnienia. Nie każda praca potrzebuje wszystkich zaawansowanych metryk, ale żadna nie powinna sprowadzać oceny do estetyki szkieletu.

| Obszar | Odpowiednia miara | Typowa pułapka |
|---|---|---|
| Pozycja stawów | MPJPE z jawnym wyrównaniem i jednostkami | PA-MPJPE może ukryć błąd skali i orientacji |
| Anatomia | MAE kątów o zdefiniowanych osiach, długości segmentów | Kąt geometryczny nie jest pełnym kątem klinicznym |
| Czas | Błąd prędkości/przyspieszenia względem referencji | Sama gładkość promuje nieruchome rozwiązanie |
| Niepewność | Pokrycie, szerokość, wynik per podgrupa | Confidence detektora nie jest prawdopodobieństwem błędu 3D |
| Wyjaśnienie | Zmiana wyniku po zadanej interwencji | Uwaga/saliency nie stanowi dowodu przyczynowego |
| Użyteczność | Trafność i czas zadania, koszt obserwacji | Satysfakcja z interfejsu nie dowodzi trafności pomiaru |

Wszystkie podziały powinny być po osobach lub całych sekwencjach zgodnie z celem badania. Przedziały ufności nie mogą zakładać niezależności sąsiednich klatek. Hiperparametry, progi odmowy i kryteria sukcesu zamraża się przed testem. Wartości procentowe proponowane w raportach to progi projektowe do uzasadnienia po pilotażu, nie rezultaty ani prognozy.

## 9. Harmonogram i bramki decyzji

| Okres | Wynik, który ma powstać | Warunek kontynuacji |
|---|---|---|
| Tygodnie 1–4 | Dostęp do danych, jedna sekwencja RGB → poza, audyt licencji i pretrainingu | Potwierdzone modalności i niezależna referencja |
| Tygodnie 5–8 | Minimalny moduł autorski z kontraktem plików | Odtwarzalny eksperyment na kilku klipach |
| Tygodnie 9–12 | Zamrożona metoda i konfiguracja ewaluacji | Jawny split, baseline, ablacje i hipotezy |
| Tygodnie 13–17 | Główne eksperymenty i warunki trudne | Wszystkie metody otrzymują te same wejścia |
| Tygodnie 18–20 | Analiza porażek i ocena wyjaśnień | Wnioski wykraczają poza pojedynczy ładny przykład |
| Tygodnie 21–24 | Tekst, repozytorium, demonstracja i omówienie architektury | Reprodukcja wybranej sekwencji od wejścia do raportu |

Podany harmonogram i zasoby GPU są planem, nie pomiarem czasu implementacji. Pierwszy pilot powinien oszacować VRAM, koszt jednej minuty wideo i rozmiar cache. Jeśli dane kliniczne lub pełne modele okażą się niedostępne, zakres zawęża się zgodnie z minimalnymi wariantami, bez zmieniania danych syntetycznych w pozorną walidację rzeczywistą.

## 10. Jak krótko przedstawić architekturę

Przykładowa wypowiedź dla wybranego kierunku 01:

„Na wejściu mam film, kalibrację i manifest osoby. Gotowy model wykrywa punkty i odtwarza szkielet 3D. Mój moduł koryguje go z uwzględnieniem długości segmentów, kątów i ciągłości czasu. Następnie ponawia obliczenia po wyłączeniu ograniczeń, żeby wyjaśnić ich wpływ. Wyniki zapisuję jako pozycje, kąty i ślad korekt. Porównam dokładność na referencji oraz to, czy wyjaśnienia pomagają wykrywać szkodliwe korekty. Mam już działający demonstrator samego mechanizmu; pełne wejście RGB i benchmark będą kolejnymi etapami”.

Na pokaz warto przygotować: jeden poprawny przypadek, jeden przypadek porażki, widok danych pośrednich, komendę uruchomienia i tabelę metryk. Sam schemat nie wystarcza; każdy etap musi mieć wskazaną bibliotekę, format danych i test poprawności.

## 11. Jak korzystać z historii researchu

W folderze `research` każdej koncepcji zapisano listę rzeczywiście użytych zapytań, rejestr źródeł z datą i zakresem odczytu, macierz dowodów oraz decyzje projektowe. Wspólny [rejestr](../research/rejestr_zrodel.json) obejmuje 28 pozycji. Nie zapisano fikcyjnych godzin wyszukiwań ani nie nazwano odczytu abstraktu analizą pełnego tekstu.

Niektóre źródła miały ograniczenia techniczne: strony CVF zwracały 403, MDPI 429, a PMC CAPTCHA. Wykorzystano dostępne oficjalne wersje arXiv, strony publikacji lub indeksowane abstrakty. Szczegóły są oznaczone per źródło. Pełne teksty najbliższych prac oraz stan kodu należy ponownie sprawdzić przed ostatecznym zgłoszeniem tematu. Publikacji źródłowych nie skopiowano do pakietu.

## Literatura i źródła

Źródła dobrano problemowo; nie jest to kompletny przegląd systematyczny. Data weryfikacji: 18.10.2026. Status odczytu i ograniczenia zapisano również w osobnym folderze `research`.

- **R01.** Zhu i in. (2023). [MotionBERT: A Unified Perspective on Learning Human Motion Representations](https://openaccess.thecvf.com/content/ICCV2023/html/Zhu_MotionBERT_A_Unified_Perspective_on_Learning_Human_Motion_Representations_ICCV_2023_paper.html). ICCV. Status: publikacja konferencyjna; abstrakt i oficjalne repozytorium.

- **R02.** Koleini i in. (2025). [BioPose: Biomechanically-accurate 3D Pose Estimation from Monocular Videos](https://arxiv.org/html/2501.07800v1). WACV. Status: publikacja WACV; przeczytane sekcje metody i tabel wersji arXiv.

- **R03.** Gildea, Mercadal-Baudart, Blythman, Smolic, Simms (2022). [KinePose: A temporally optimized inverse kinematics technique for 6DOF human pose estimation with biomechanical constraints](https://arxiv.org/abs/2207.12841). arXiv:2207.12841. Status: preprint; abstrakt.

- **R04.** Uhlrich i in. (2023). [OpenCap: Human movement dynamics from smartphone videos](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462). PLOS Computational Biology. Status: artykuł recenzowany; tekst, metoda, dostępność danych.

- **R05.** Gilon, Miller, Uhlrich (2026). [OpenCap Monocular: 3D Human Kinematics and Musculoskeletal Dynamics from a Single Smartphone Video](https://arxiv.org/html/2603.24733v1). arXiv:2603.24733v1, 25 marca. Status: preprint; abstrakt oraz wybrane sekcje metody i wyników.

- **R06.** Zhang, Carlone (2025). [CUPS: Improving Human Pose-Shape Estimators with Conformalized Deep Uncertainty](https://proceedings.mlr.press/v267/zhang25g.html). ICML / PMLR 267. Status: publikacja konferencyjna; oficjalny abstrakt, pomocniczo tekst arXiv v1.

- **R07.** Shan i in. (2023). [Diffusion-Based 3D Human Pose Estimation with Multi-Hypothesis Aggregation](https://arxiv.org/abs/2303.11579). ICCV. Status: publikacja konferencyjna; abstrakt i karta CVF.

- **R08.** Holmquist, Wandt (2023). [DiffPose: Multi-hypothesis Human Pose Estimation using Diffusion Models](https://openaccess.thecvf.com/content/ICCV2023/html/Holmquist_DiffPose_Multi-hypothesis_Human_Pose_Estimation_using_Diffusion_Models_ICCV_2023_paper.html). ICCV. Status: publikacja konferencyjna; karta i abstrakt.

- **R09.** Shin, Kim, Halilaj, Black (2024). [WHAM: Reconstructing World-grounded Humans with Accurate 3D Motion](https://openaccess.thecvf.com/content/CVPR2024/html/Shin_WHAM_Reconstructing_World-grounded_Humans_with_Accurate_3D_Motion_CVPR_2024_paper.html). CVPR. Status: publikacja konferencyjna; abstrakt i oficjalne repozytorium.

- **R10.** Zhang, Kephart, Cui, Ji (2024). [PhysPT: Physics-aware Pretrained Transformer for Estimating Human Dynamics from Monocular Videos](https://openaccess.thecvf.com/content/CVPR2024/html/Zhang_PhysPT_Physics-aware_Pretrained_Transformer_for_Estimating_Human_Dynamics_from_Monocular_CVPR_2024_paper.html). CVPR. Status: publikacja konferencyjna; indeks CVF/PDF, strona HTML zwróciła 403.

- **R11.** Rempe i in. (2021). [HuMoR: 3D Human Motion Model for Robust Pose Estimation](https://openaccess.thecvf.com/content/ICCV2021/html/Rempe_HuMoR_3D_Human_Motion_Model_for_Robust_Pose_Estimation_ICCV_2021_paper.html). ICCV. Status: publikacja konferencyjna; abstrakt.

- **R12.** Mahmood i in. (2019). [AMASS: Archive of Motion Capture as Surface Shapes](https://amass.is.tue.mpg.de/). ICCV / strona danych. Status: oficjalna strona i licencja.

- **R13.** Ghorbani i in. (2021). [MoVi: A large multi-purpose human motion and video dataset](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0253157). PLOS ONE 16(6):e0253157. Status: artykuł recenzowany; strona danych i narzędzi.

- **R14.** Ionescu, Papava, Olaru, Sminchisescu (2014). [Human3.6M: Large Scale Datasets and Predictive Methods for 3D Human Sensing in Natural Environments](https://vision.imar.ro/human3.6m/description.php). IEEE TPAMI 36(7). Status: oficjalna dokumentacja, publikacja i EULA.

- **R15.** von Marcard i in. (2018). [Recovering Accurate 3D Human Pose in the Wild Using IMUs and a Moving Camera / 3DPW](https://virtualhumans.mpi-inf.mpg.de/3DPW/evaluation.html). ECCV / oficjalny protokół. Status: oficjalny protokół i licencja.

- **R16.** Werling i in. (2024). [AddBiomechanics Dataset: Capturing the Physics of Human Motion at Scale](https://arxiv.org/abs/2406.18537). ECCV / arXiv:2406.18537. Status: publikacja i oficjalna dokumentacja danych.

- **R17.** Werling i in. (2023). [AddBiomechanics: Automating model scaling, inverse kinematics, and inverse dynamics from human motion data through sequential optimization](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0295152). PLOS ONE. Status: artykuł recenzowany; tekst i FAQ projektu.

- **R18.** Angelopoulos, Bates (2021). [A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification](https://arxiv.org/abs/2107.07511). arXiv:2107.07511; rewizja 2022. Status: praca metodologiczna; abstrakt i opis zakresu.

- **R19.** Adebayo i in. (2018). [Sanity Checks for Saliency Maps](https://proceedings.neurips.cc/paper/2018/hash/294a8ed24b1ad22ec2e7efea049b8737-Abstract.html). NeurIPS. Status: publikacja konferencyjna; abstrakt.

- **R20.** Dindorf, Ludwig, Simon, Becker, Fröhlich (2023). [Machine Learning and Explainable Artificial Intelligence Using Counterfactual Explanations for Evaluating Posture Parameters](https://pmc.ncbi.nlm.nih.gov/articles/PMC10215866/). Bioengineering 10(5):511. Status: odczyt indeksowanej treści; ponowne otwarcie zablokowane CAPTCHA.

- **R21.** McAtamney, Corlett (1993). [RULA: a survey method for the investigation of work-related upper limb disorders](https://doi.org/10.1016/0003-6870(93)90080-S). Applied Ergonomics 24(2):91–99. Status: pierwotna publikacja; rekord wydawcy/PubMed.

- **R22.** Kim, Sung, Saakes, Huang, Xiong (2021). [Ergonomic postural assessment using a new open-source human pose estimation technology (OpenPose)](https://www.sciencedirect.com/science/article/pii/S0169814121000822). International Journal of Industrial Ergonomics. Status: abstrakt wydawcy.

- **R23.** Zespół SAM 3D Body / Meta (2025). [SAM 3D Body: Robust Full-Body Human Mesh Recovery](https://ai.meta.com/research/publications/sam-3d-body-robust-full-body-human-mesh-recovery/). publikacja projektu, 19 listopada. Status: oficjalna karta publikacji.

- **R24.** Eghbalian, Desai (2026). [Pose-to-Biomechanics: Bridging 3D Human Pose Estimation and Biomechanical Attribute Prediction](https://arxiv.org/abs/2607.08725). arXiv:2607.08725v1, 9 lipca. Status: preprint; abstrakt.

- **R25.** Natraj i in. (2025). [3D pose estimation for scalable remote gait kinematics assessment](https://pubmed.ncbi.nlm.nih.gov/41398059/). rekord publikacji PubMed. Status: abstrakt PubMed; pełny tekst PMC ograniczony CAPTCHA.

- **R26.** SCAI Lab / Paez-Granados i in. (2026). [SCAI-SCI Gait Dataset — dokumentacja](https://github.com/SCAI-Lab/SCAI-SCI-Gait-Dataset). oficjalne repozytorium. Status: dokumentacja dostępu i modalności; dostęp do plików niepotwierdzony.

- **R27.** Wan, Zhao (2026). [Diffusion-based Personalized Pathology Disentanglement for Impaired Gait Analysis](https://ojs.aaai.org/index.php/AAAI/article/view/37927). AAAI 40(12):9648–9656. Status: publikacja recenzowana; abstrakt i metadane.

- **R28.** Seth i in. (2018). [OpenSim: Simulating musculoskeletal dynamics and neuromuscular control to study human and animal movement](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006223). PLOS Computational Biology. Status: artykuł recenzowany; oficjalny tekst.

## 12. Przykłady aplikacji produkcyjnych

Na końcu każdego z pięciu raportów znajduje się osobny scenariusz wdrożenia. Poniższe nazwy są robocze; opisują proponowane aplikacje, a nie gotowe produkty lub wyniki badań rynku.

| Koncepcja | Proponowana aplikacja | Odbiorca | Główna korzyść do zweryfikowania |
|---|---|---|---|
| 01. Audyt korekty | **MoveAudit** — kontrola jakości pomiaru ruchu z wideo | Laboratorium, trener, fizjoterapeuta | Szybsze odnajdywanie i sprawdzanie błędnych korekt pozy |
| 02. Niepewność i odmowa | **MeasureReady** — pomoc w nagrywaniu ruchu nadającego się do analizy | Użytkownik domowy i specjalista | Mniej nieprzydatnych nagrań dzięki uzasadnionej odmowie i instrukcji poprawy |
| 03. Personalizacja | **MyMotion Track** — porównywanie ruchu osoby między sesjami | Gabinet fizjoterapeutyczny, zespół sportowy | Zachowanie rzeczywistej asymetrii i zmian podczas odszumiania pomiaru |
| 04. Kontakt | **GroundedMotion Studio** — przygotowanie animacji postaci z wideo | Animator, studio gier | Mniej ręcznych poprawek kontaktu stóp i trajektorii postaci |
| 05. Aktywna ergonomia | **ErgoFocus** — asystent oceny stanowisk pracy | Ergonomista, zespół BHP | Mniej dodatkowych pomiarów potrzebnych do rozstrzygnięcia oceny |

Rozwinięcia opisują użytkowanie aplikacji, jej funkcje, minimalny produkt i sposób wdrożenia. Oddzielają sprawdzony w pracy moduł badawczy od dodatkowych elementów koniecznych do zbudowania produktu. Skuteczność produkcyjna wymagałaby odrębnego pilotażu w docelowych warunkach użycia.
