# Wstępny przegląd literatury

[English](../en/literature-review.md)

## Zakres i wyszukiwanie

Przegląd S1.4 wspiera [problem badawczy](problem.md) i [proponowaną architekturę](architecture.md). Wyszukiwanie przeprowadzono 14 listopada 2026 r., ze szczególnym uwzględnieniem publikacji z lat 2024–2026. Starsze prace zachowano, gdy dostarczają istotnej metody lub podstaw oceny. Zapytania obejmowały „exercise corrective feedback video”, „biomechanical monocular motion”, „motion editing feedback”, „REHAB24-6” i nazwy rozważanych systemów. Wykorzystano materiały CVF i NeurIPS, PLOS, arXiv, strony autorów, Zenodo i NIST.

Dobór dotyczy prac związanych z rekonstrukcją, porównaniem w czasie, modelowaniem biomechanicznym, generowaniem wskazówek lub oceną. Jest to wstępny wybór o ograniczonym zakresie. Kolejny przegląd powinien rozszerzyć analizę cytowań i udokumentować decyzje o włączeniu prac. Bibliografia obejmuje 15 pozycji w [BibTeX](references.bib), z identycznymi metadanymi w obu katalogach językowych i oryginalnymi tytułami oraz nazwiskami autorów.

## Wybrane prace

Ostatnia kolumna opisuje znaczenie pracy dla projektu. Status publikacji i daty odnoszą się do cytowanych rekordów.

| Praca i klucz bibliograficzny | Wkład | Znaczenie i ograniczenie |
| --- | --- | --- |
| **Bezpośrednie wyznaczanie kątów stawowych**, preprint 2026. `kardolus2026angles` | Wyznacza kąty stawowe z macierzy obrotu modelu ciała przy użyciu tabeli kalibracyjnej. | Alternatywa dla dopasowania przez IK. Walidacja kątów uzasadnia porównanie rekonstrukcji, a wpływ na wskazówki wymaga oceny. [Praca](https://arxiv.org/abs/2607.17639) |
| **OpenCap Monocular**, preprint 2026. `gilon2026opencap` | Poprawia estymację pozy z jednej kamery i wyznacza kinematykę biomechaniczną, a dodatkowymi metodami także kinetykę. | Bliski kandydat do wariantu z biomechaniką. Walidacja obejmuje chód, przysiady i wstawanie z krzesła. Wyniki dotyczą estymacji ruchu. [Praca](https://arxiv.org/abs/2603.24733) |
| **MonoMSK**, preprint 2025, aktualizacja z czerwca 2026. `koleini2025monomsk` | Łączy wyuczone modele odwrotne z kinematyką i dynamiką prostą w reprezentacji mięśniowo-szkieletowej. | Przykład silniej zintegrowanego podejścia biomechanicznego. Złożoność uczenia i symulacji wymaga analizy wykonalności przed wyborem. [Praca](https://arxiv.org/abs/2511.19326) |
| **CrossTrainer**, NeurIPS 2025. `ashutosh2025crosstrainer` | Uczy atrybutów umiejętności służących przenoszeniu oceny i komentarzy między dyscyplinami sportu. | Istotny przy doborze pojęć opisujących wykonanie. Wyniki transferu pozostawiają otwarte pytania o wkład biomechaniki i wierność uzasadnień. [Materiały konferencji](https://proceedings.neurips.cc/paper_files/paper/2025/file/eafca59fcbabb555fdb5373e2f34385e-Paper-Conference.pdf) |
| **ExpertAF**, CVPR 2025. `ashutosh2025expertaf` | Wykorzystuje wideo, pozę ciała i komentarze ekspertów do generowania wskazówek oraz demonstracji wizualnych. | Bliski punkt odniesienia dla wyniku systemu i jego oceny. Dostosowanie nadzoru do kryteriów korekty ćwiczeń wymaga sprawdzenia. [Strona autorów](https://vision.cs.utexas.edu/projects/ExpertAF/) |
| **MotionFix**, SIGGRAPH Asia 2024. `athanasiou2024motionfix` | Dostarcza trójki ruch początkowy, ruch docelowy i tekst zmiany oraz model warunkowej edycji ruchu. | Może pomóc w wizualizacji proponowanej zmiany. Tekst wejściowy określa modyfikację, więc wybór zasadnej korekty pozostaje osobnym zadaniem. [Strona autorów](https://motionfix.is.tue.mpg.de/) |
| **WHAM**, CVPR 2024. `shin2024wham` | Odtwarza ruch w globalnym układzie z wideo, punktów ciała, ruchu kamery i dopracowania kontaktu z podłożem. | Kandydat do rekonstrukcji uwzględniający układ świata i kontakt stóp. Benchmarki rekonstrukcji nie oceniają bezpośrednio wskazówek do ćwiczeń. [Praca](https://openaccess.thecvf.com/content/CVPR2024/papers/Shin_WHAM_Reconstructing_World-grounded_Humans_with_Accurate_3D_Motion_CVPR_2024_paper.pdf) |
| **REHAB24-6**, zbiór v1, sierpień 2024. `cernek2024rehabdata` | Udostępnia zsynchronizowane RGB i motion capture, granice powtórzeń oraz binarne etykiety poprawności. | Przydatny do oceny rekonstrukcji i całych powtórzeń. Kierunek, wielkość i uzasadnienie korekt wymagają dodatkowych adnotacji. [Zbiór](https://zenodo.org/records/13305826) |
| **OpenCap**, PLOS Computational Biology 2023. `uhlrich2023opencap` | Łączy estymację pozy, modele biomechaniczne i symulację z nagrań co najmniej dwóch smartfonów. | Pokazuje działający proces przejścia od wideo do biomechaniki. Układ wielu kamer różni się od planowanych niezależnych nagrań z jednego widoku. [Artykuł](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011462) |
| **MotionBERT**, ICCV 2023. `zhu2023motionbert` | Uczy reprezentacji ruchu przez odtwarzanie 3D z zaszumionych lub częściowych obserwacji 2D. | Kandydat do rekonstrukcji sekwencji 3D. Integracja wymaga uzgodnienia definicji szkieletu i współrzędnych. [Materiały konferencji](https://openaccess.thecvf.com/content/ICCV2023/html/Zhu_MotionBERT_A_Unified_Perspective_on_Learning_Human_Motion_Representations_ICCV_2023_paper.html) |
| **PoseFix**, ICCV 2023. `delmas2023posefix` | Łączy pary statycznych póz 3D z językiem korekt i wspiera edycję pozy oraz generowanie tekstu. | Przydatny do zamiany różnic pozy na instrukcje. Analiza ćwiczenia w czasie wymaga dalszego opracowania. [Materiały konferencji](https://openaccess.thecvf.com/content/ICCV2023/html/Delmas_PoseFix_Correcting_3D_Human_Poses_with_Natural_Language_ICCV_2023_paper.html) |
| **NISTIR 8312**, raport techniczny 2021. `phillips2021xai` | Określa zasady wyjaśnień, w tym zgodność z rzeczywistymi przesłankami systemu. | Podstawa oceny, dlaczego wybrano daną korektę. Ekspercka ocena jasności dotyczy osobnego kryterium. [Raport](https://doi.org/10.6028/NIST.IR.8312) |
| **OpenSim**, PLOS Computational Biology 2018. `seth2018opensim` | Dostarcza modele mięśniowo-szkieletowe i narzędzia do symulacji oraz analizy ruchu. | Możliwa infrastruktura wariantu biomechanicznego. Dobór i skalowanie modelu oraz odwzorowanie punktów z obrazu wymagają jawnego projektu. [Artykuł](https://doi.org/10.1371/journal.pcbi.1006223) |
| **Soft-DTW**, ICML 2017. `cuturi2017softdtw` | Wprowadza różniczkowalne dopasowanie czasowe sekwencji. | Kandydat do dopasowania faz mimo różnego tempa. Dopuszczalne dopasowanie musi zachowywać odchylenia istotne dla korekty. [Materiały konferencji](https://proceedings.mlr.press/v70/cuturi17a.html) |

## Synteza i konsekwencje dla S1.3

Wybrane prace wspierają dwa uzupełniające się kierunki. OpenCap, OpenCap Monocular i MonoMSK łączą estymację z obrazu z reprezentacją biomechaniczną. PoseFix, ExpertAF i CrossTrainer łączą reprezentację ruchu z językiem korekt. MotionFix pokazuje dodatkowo edycję istniejącego ruchu na podstawie zadanej instrukcji. Porównanie w projekcie powinno dotyczyć wpływu informacji przekazywanych między tymi etapami na wskazówki.

Poniższe wnioski projektowe wynikają z tego wstępnego przeglądu.

1. **Zachować wspólny estymator pozy w obu wariantach.** Zmiana jednocześnie estymatora i warstwy biomechanicznej utrudni wskazanie źródła poprawy.
2. **Traktować IK jako jednego z kandydatów.** Bezpośrednie wyznaczanie kątów daje istotny punkt porównania. Warto rozdzielić wpływ reprezentacji anatomicznej, dopasowania i walidacji kandydatów korekt.
3. **Umożliwić sprawdzenie dopasowania czasowego.** Zapisywać pary klatek lub faz i sprawdzać, czy dopasowanie nie ukrywa błędu tempa.
4. **Zachować zapis podstawy każdej sugestii.** Przed generowaniem tekstu zapisać obserwację, kryterium, wybraną zmianę i sprawdzenia modelu. Umożliwi to ocenę wierności uzasadnienia.
5. **Dostosować adnotacje do ocenianego wyniku.** REHAB24-6 może służyć do oceny pozy i poprawności wykonania, a proponowane korekty wymagają niezależnej oceny lokalizacji, kierunku i uzasadnienia.

Kierunkiem badawczym jest kontrolowana ocena tego, jak warstwa biomechaniczna zmienia trafność i uzasadnienie wskazówek. Wybrane prace dostarczają istotnych komponentów, lecz przegląd nie rozstrzyga nowości dokładnie takiego porównania. Szersza analiza powinna zweryfikować tę kwestię, szczególnie względem nowych prac o wskazówkach wspieranych biomechaniką.

## Weryfikacja źródeł

Autorów, tytuły, daty i status publikacji sprawdzono w podlinkowanych źródłach pierwotnych. Dla MotionBERT, WHAM i ExpertAF przyjęto rok konferencji mimo wcześniejszych zgłoszeń do arXiv. REHAB24-6 cytowano jako konkretną wersję zbioru z 2024 r. Dla powiązanej publikacji `cernek2025rehab` przyjęto zalecany przez wydawcę rok 2025 i odnotowano pierwszą publikację online 25 października 2024 r. Jej abstrakt opisuje także transformację pozy potrzebną przy ocenie różnych definicji szkieletu. [Rekord wydawcy](https://link.springer.com/chapter/10.1007/978-3-031-75823-2_2)

Opisy metod sprawdzono w dostępnej treści prac WHAM, PoseFix, ExpertAF, CrossTrainer, OpenCap, OpenCap Monocular, MonoMSK, bezpośredniego wyznaczania kątów, OpenSim i NIST. Opisy MotionBERT i Soft-DTW opierają się na abstraktach w materiałach konferencji, MotionFix na stronie autorów, a REHAB24-6 na opisie zbioru. Pominięto liczbowe wyniki skuteczności ze względu na odmienne protokoły. Eksperymentów nie odtwarzano.

Trzy pozycje oznaczone jako preprinty zachowują ten status w bibliografii. Wybrane prace z 2026 r. były dostępne przed datą wyszukiwania. Weryfikacja metadanych i opisu metod potwierdza wąskie podsumowania powyżej, a przeniesienie wyników na ćwiczenia w projekcie pozostaje pytaniem eksperymentalnym.
