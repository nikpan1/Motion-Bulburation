# Pięć nowych koncepcji: porównanie ćwiczenia z demonstracją i wyjaśnialny feedback

**Temat nadrzędny:** „Biomechanicznie i wyjaśnialnie wspomagana estymacja pozy człowieka z wykorzystaniem wizji komputerowej”.

**Wspólny scenariusz:** trener lub fizjoterapeuta przesyła demonstrację. Użytkownik wykonuje ćwiczenie przed kamerą. System porównuje obie sekwencje i podaje krótką uwagę z dowodem, bez dopisywania ręcznych progów dla każdej nazwy ćwiczenia.

Pakiet stanowi **drugą serię, koncepcje 06–10**. Jest samodzielny i nie wymaga poprzednich raportów. Każdy kierunek ma pełny Markdown i HTML, osobny research, kod demonstratora i własne wizualizacje. Przykład aplikacji produkcyjnej znajduje się na końcu każdego raportu.

## Rekomendacja

Najlepszym punktem startu jest **06. PhaseLens**: najłatwiej wyznaczyć wykonalny zakres i pokazać, co system faktycznie porównuje. Jeżeli priorytetem promotora jest wyjaśnialność, wybrałbym **08. EvidenceCoach**, ponieważ pozwala badać zgodność komunikatu z obserwacją i modelem, a nie tylko jakość estymacji pozy.

**07. MotionPatch** daje najbardziej przekonującą demonstrację wizualną, ale wymaga kontroli wygenerowanych korekt. **09. FairMotion Compare** dotyka ważnego problemu realnych nagrań, przy wysokim ryzyku identyfikowalności. **10. IntentCoach** jest atrakcyjny, gdy dostępni są trenerzy do oceniania par nagrań. To osąd projektowy oparty na zakresie, nie ranking skuteczności potwierdzony eksperymentami.

## Porównanie pięciu odrębnych wkładów

| Kierunek | Główne pytanie | Forma wyjaśnienia | Co rzeczywiście jest uczone? | Kluczowy test |
|---|---|---|---|---|
| [06. PhaseLens](../../06_fazy_i_roznice/raport/raport.html) | Czy porównujemy tę samą fazę? | sparowane klipy i oddzielna różnica ruchu/czasu | reprezentacja fazy i znaczenia rozbieżności | tempo zmienia się, błąd pozostaje wykrywalny |
| [07. MotionPatch](../../07_minimalna_korekta/raport/raport.html) | Jaka najmniejsza korekta wystarczy? | animacja przed/po i maska edycji | prior ruchu i edytor warunkowany referencją | poprawa u niezależnego oceniającego przy małej edycji |
| [08. EvidenceCoach](../../08_uzasadniony_feedback/raport/raport.html) | Czy komunikat ma pokrycie? | pojęcie, klatki, interwencja, zdanie | predyktory pojęć i ich znaczenie dla oceny | usunięcie dowodu zmienia właściwe twierdzenie |
| [09. FairMotion Compare](../../09_roznica_czy_perspektywa/raport/raport.html) | Co wynika z kamery lub anatomii? | testy zmiany perspektywy i zachowania sygnału | rozdzielenie czynników i metryka porównania | odporność bez usuwania rzeczywistych błędów |
| [10. IntentCoach](../../10_intencja_trenera/raport/raport.html) | Co jest ważne w tym zadaniu? | priorytety poznane z odpowiedzi trenera | ranking preferencji i mały adapter kontekstu | mniej pytań przy tej samej zgodności z trenerem |

To alternatywne tematy magisterskie, nie pięć modułów, które trzeba obowiązkowo wdrożyć razem. Wspólny adapter pozy i prosty moduł dopasowania są zapleczem. W jednej pracy warto wybrać **jeden główny mechanizm badawczy**, a pozostałe potraktować jako stałe komponenty.

## Co znaczy tutaj „generyczne”

1. Model nie odwołuje się do instrukcji warunkowej „jeśli przysiad, sprawdź ten kąt”.
2. Reprezentacja uczy się na zbiorze różnych ruchów, a podczas użycia dostaje nowy wzorzec.
3. Parametry i progi decyzji dobiera się globalnie na walidacji, a nie ręcznie dla testowego ćwiczenia.
4. Wynik sprawdza się na **całych nieznanych typach ćwiczeń**, z oddzieleniem osób i sesji.
5. Przypadki poza zakresem modelu mogą zakończyć się brakiem oceny.

Generyczność nie wyklucza wykorzystania kątów, długości czy prędkości jako cech ani ogólnych ograniczeń biomechanicznych. Wyklucza uzależnienie sensu całego rozwiązania od ręcznie napisanej listy kryteriów dla każdego ćwiczenia. Tylko globalny próg odległości również nie wystarcza: trzeba sprawdzić, czy metryka zachowuje znaczenie na nowym zadaniu.

Jedna referencja nie oznacza uczenia całego systemu z jednego filmu. To warunek użycia wcześniej nauczonego modelu. W koncepcji 10 dodatkowe odpowiedzi trenera stanowią jawny koszt adaptacji, a wariant bez odpowiedzi jest obowiązkowym baseline'em.

## Dlaczego nie zakładać „idealnego nagrania”

Wzorzec można przyjąć jako zatwierdzoną demonstrację **dla określonego celu i odbiorcy**. Nie jest uniwersalnym optimum biomechanicznym. Inna budowa ciała, ograniczenie ruchu czy zamierzona zmiana tempa mogą uzasadniać inne wykonanie.

W systemie trzeba oddzielić trzy rodzaje informacji:

| Poziom | Przykład | Wymagany dowód |
|---|---|---|
| Obserwowana różnica | „Ruch tułowia w tej fazie różni się od referencji” | poprawne dopasowanie i wiarygodna obserwacja |
| Ocena znaczenia | „Ta różnica ma znaczenie dla wskazanego celu” | wyuczone etykiety ekspertów lub kontekst zadania |
| Zalecenie | „W kolejnej próbie zmień ten element” | zgodność ze wskazaniem, kontrola wykonalności i odpowiedni zakres użycia |

Praca może być bardzo dobra, nawet jeśli dostarcza wyłącznie pierwszego i części drugiego poziomu. Trzeba wtedy uczciwie nazwać rezultat, zamiast utożsamiać podobieństwo z bezpieczeństwem lub poprawą zdrowia.

## Co ustalono w researchu

Samo porównywanie użytkownika z trenerem jest już obecne w AIFit, a MV-EQA jest bezpośrednim konkurentem dla architektur uwzględniających widok, szkielet i czas [S01](https://fit3d.imar.ro/), [S02](https://doi.org/10.1016/j.engappai.2026.114905). Dlatego każdy raport wskazuje węższy kandydat na nowość, który wymaga jeszcze sprawdzenia pełnej najbliższej literatury.

ExpertAF, TechCoach i EFA pokazują, że generowanie komentarzy trenerskich jest aktywnym obszarem badań [S06](https://vision.cs.utexas.edu/projects/ExpertAF/), [S10](https://ojs.aaai.org/index.php/AAAI/article/view/37601), [S11](https://arxiv.org/abs/2512.15153). Nowości należy szukać w **wierności, testach interwencji i transferze**, a nie w samym dodaniu modelu językowego. PoseFix i MotionFix stanowią ważne tło dla edycji, przy różnicy między pojedynczą pozą, sekwencją i poprawną techniką ćwiczenia [S07](https://openaccess.thecvf.com/content/ICCV2023/html/Delmas_PoseFix_Correcting_3D_Human_Poses_with_Natural_Language_ICCV_2023_paper.html), [S08](https://motionfix.is.tue.mpg.de/).

Rejestr zawiera 21 źródeł: publikacje, oficjalne projekty i dokumentację danych. Jest to przegląd problemowy, nie kompletny przegląd systematyczny. Część materiałów zweryfikowano tylko na poziomie abstraktu i indeksowanych fragmentów. Szczególnie pełny tekst MV-EQA powinien zostać przeczytany przed ostatecznym zatwierdzeniem tematu. Nie porównywano cudzych wyników z odmiennych zbiorów w jeden pozorny ranking.

## Materiał badawczy: co jest dostępne, a czego brakuje

| Zasób | Przydatność | Ograniczenie i dostęp |
|---|---|---|
| Fit3D | ruch, szkielet, wiele ćwiczeń, granice powtórzeń | konto; warunki niekomercyjne; brak automatycznie kompletnej anotacji lokalnych błędów [S12](https://fit3d.imar.ro/fit3d), [S13](https://fit3d.imar.ro/legal) |
| FLAG3D | repertuar ruchów, instrukcje i różne modalności | umowa i kontakt z autorami; instrukcja nie jest etykietą błędu [S14](https://andytang15.github.io/FLAG3D/) |
| KIMORE | rehabilitacja i oceny kliniczne | pięć ćwiczeń; ocena globalna nie lokalizuje każdego problemu [S15](https://pubmed.ncbi.nlm.nih.gov/31217121/) |
| Fitness-AQA | etykiety formy i baseline reprezentacji | trzy ćwiczenia, wniosek o dostęp, użycie niekomercyjne [S16](https://github.com/ParitoshParmar/Fitness-AQA) |
| MotionFix | edycje ruchu i ich opisy | osobne prawa do opisów, źródłowych ruchów i modeli ciała [S19](https://motionfix.is.tue.mpg.de/license.html) |
| Własny pilotaż | lokalne dowody, preferencje i zgodność ekspertów | zgody, czas specjalistów, mała próba i ograniczony transfer |

W tym zadaniu nie pobierano zbiorów wymagających kont lub umów, nie przyjmowano licencji i nie kontaktowano się z autorami. W każdym raporcie plan pozyskania danych jest oddzielony od faktycznie wykonanej symulacji. Liczba klatek nie zastępuje liczby niezależnych osób, sesji i ćwiczeń.

## Wspólny plan ewaluacji

Najpierw trzeba uruchomić prosty baseline od dwóch filmów do porównywalnych pozycji stawów, a dopiero potem rozwijać główny wkład. Konieczne są trzy poziomy ewaluacji: przy znanej pozy z danych, przy estymacji pozy z RGB oraz w niewielkim pilotażu użyteczności. Dzięki temu da się ustalić, czy błąd wynika z wizji, porównania czy sposobu prezentacji.

Podziały grupują osobę, sesję, źródłowy film i wszystkie jego widoki lub augmentacje. Raportuje się wyniki na znanych i nieznanych ćwiczeniach osobno. Testowa referencja jest dozwolonym wejściem, ale nie może dostarczać etykiet do niejawnego dostrajania na teście.

Nie wystarczają MPJPE, korelacja globalnej oceny ani płynność tekstu. Potrzebne są lokalizacja w czasie i ciele, fałszywe uwagi, wierność wyjaśnienia, stabilność przy zmianie widoku, krzywa ryzyko–pokrycie i czas odpowiedzi. Przy małym zbiorze przedziały ufności liczy się po niezależnych osobach lub zadaniach, nie po milionach skorelowanych klatek.

## Co rzeczywiście można uruchomić

| Demo | Zaimplementowane | Celowo pozostaje poza demonstratorem |
|---|---|---|
| 06 | DTW i pozostała lokalna różnica | encoder uczony, RGB, streaming |
| 07 | PCA z akceptowanych wariantów i rzadka edycja | generatywny model 3D, IK, kontrola fizyczna |
| 08 | uczone pojęcia, ocena i interwencja | LLM, etykiety od ludzi, estymacja pozy |
| 09 | uczona podprzestrzeń zakłóceń i kontrprzykład | rzeczywista geometria kamery i analiza grup ludzi |
| 10 | posterior preferencji i aktywny dobór pytań | odpowiedzi rzeczywistych trenerów, pełny encoder wideo |

Wyniki demonstratorów są obliczone, a nie prognozowane, ale dotyczą wyłącznie generatorów. Nie służą do porównania skuteczności pięciu pełnych koncepcji. Osiągnięcie AUROC 1,0 w łatwym eksperymencie syntetycznym nie oznacza perfekcyjnej aplikacji.

Każdy folder ma `demo/demo.py`, kopię wspólnego rdzenia, zależności, zapis danych, metryki i log. Do uruchomienia wystarczy Python 3.12 oraz pakiety NumPy, SciPy i Matplotlib. Pełne polecenia podano w każdym raporcie i README demonstratora. HTML zawiera obrazy, style i skrypty lokalnie; nie potrzebuje CDN ani internetu do czytania.

## Jak omówić architekturę w 90 sekund

„Wejściem są dwa filmy: wzorzec i wykonanie. Gotowy moduł estymuje pozy oraz ich wiarygodność. Sprowadzam sekwencje do wspólnego szkieletu i porównywalnych faz. Główny wkład mojej pracy to [jeden wybrany mechanizm], którego działanie sprawdzam przez [interwencję lub test]. Wynikiem jest krótka uwaga z lokalizacją w filmie oraz możliwością braku oceny. Generyczność badam na całych ćwiczeniach nieobecnych w treningu. Dołączony kod pokazuje już mechanizm na danych syntetycznych; kolejnym etapem jest zastąpienie generatora rzeczywistą estymacją pozy i ocenami ekspertów”.

Do prezentacji warto otworzyć jeden raport, diagram pipeline i wykres z demo. Należy umieć pokazać konkretny format wejścia i wyjścia, wskazać moduł już zaimplementowany oraz wyjaśnić jeden przypadek, w którym metoda zawodzi.

## Przykłady aplikacji i granica produktu

| Koncepcja | Aplikacja produkcyjna | Pierwsza realna wartość |
|---|---|---|
| PhaseLens | asynchroniczny portal trenera | mniej czasu na ręczne synchronizowanie i przegląd serii |
| MotionPatch | studio zatwierdzanych animacji korekt | jedna czytelna zmiana zamiast wielu nakładających się uwag |
| EvidenceCoach | panel z dowodem przy każdym zdaniu | możliwość szybkiego sprawdzenia i skorygowania feedbacku |
| FairMotion | moduł jakości domowych nagrań | mniej fałszywych uwag i sensowne prośby o dodatkowy widok |
| IntentCoach | konfigurator programów przez preferencje | dostosowanie priorytetów bez ręcznego programowania reguł |

Są to propozycje produktów, nie wyniki badania rynku. Droga od pracy do wdrożenia obejmuje dane z odpowiednimi prawami, jakość w docelowych warunkach i walidację zamierzonego zastosowania. Sam prototyp magisterski nie jest potwierdzeniem skuteczności rehabilitacyjnej.

## 11. Literatura i źródła

Przegląd problemowy, stan na **18.10.2026**. Zakres odczytu i ograniczenia są jawne; brak deklaracji kompletności przeglądu.

- **S01.** Fieraru i in. (2021). [AIFit: Automatic 3D Human-Interpretable Feedback Models for Fitness Training](https://fit3d.imar.ro/). CVPR. Weryfikacja: Oficjalna strona projektu; CVF 403.

- **S02.** Yongchang Zhang, Boxuan Xu, Zhaowen Lin, Junjie Li, Anlong Ming (2026). [Exercise quality assessment in monocular video streaming](https://doi.org/10.1016/j.engappai.2026.114905). Engineering Applications of Artificial Intelligence 177, 114905. Weryfikacja: Indeksowany tekst wydawcy: abstrakt i fragmenty metody; bez pełnego PDF, bez reprodukcji.

- **S03.** Dwibedi, Aytar, Tompson, Sermanet, Zisserman (2019). [Temporal Cycle-Consistency Learning](https://openaccess.thecvf.com/content_CVPR_2019/html/Dwibedi_Temporal_Cycle-Consistency_Learning_CVPR_2019_paper.html). CVPR. Weryfikacja: Indeksowany abstrakt CVF i metadane.

- **S04.** Chen, Wei, Li, Cai (2022). [Frame-Wise Action Representations for Long Videos via Sequence Contrastive Learning](https://openaccess.thecvf.com/content/CVPR2022/html/Chen_Frame-Wise_Action_Representations_for_Long_Videos_via_Sequence_Contrastive_Learning_CVPR_2022_paper.html). CVPR. Weryfikacja: Indeksowany abstrakt CVF.

- **S05.** Cuturi, Blondel (2017). [Soft-DTW: a Differentiable Loss Function for Time-Series](https://proceedings.mlr.press/v70/cuturi17a.html). ICML, PMLR 70. Weryfikacja: Strona PMLR i abstrakt.

- **S06.** Ashutosh, Nagarajan, Pavlakos, Kitani, Grauman (2025). [ExpertAF: Expert Actionable Feedback from Video](https://vision.cs.utexas.edu/projects/ExpertAF/). CVPR; wcześniejszy preprint 2024. Weryfikacja: Oficjalna strona projektu.

- **S07.** Delmas, Weinzaepfel, Moreno-Noguer, Rogez (2023). [PoseFix: Correcting 3D Human Poses with Natural Language](https://openaccess.thecvf.com/content/ICCV2023/html/Delmas_PoseFix_Correcting_3D_Human_Poses_with_Natural_Language_ICCV_2023_paper.html). ICCV. Weryfikacja: Indeksowany abstrakt CVF, arXiv 2309.08480.

- **S08.** Athanasiou, Cseke, Diomataris, Black, Varol (2024). [MotionFix: Text-Driven 3D Human Motion Editing](https://motionfix.is.tue.mpg.de/). SIGGRAPH Asia. Weryfikacja: Oficjalny projekt, opis TMED i metadane.

- **S09.** Koh i in. (2020). [Concept Bottleneck Models](https://proceedings.mlr.press/v119/koh20a.html). ICML, PMLR 119. Weryfikacja: Strona PMLR i abstrakt.

- **S10.** Li, Wang, Zeng, Lin, Tang, Zheng (2026). [TechCoach: Towards Technical-Point-Aware Descriptive Action Coaching](https://ojs.aaai.org/index.php/AAAI/article/view/37601). AAAI 40(8), 6699–6707. Weryfikacja: Strona wydawcy; dodatkowo wcześniejszy preprint arXiv 2411.17130v1.

- **S11.** Qi, Wu, Yun, Zhang, Ma (2025). [Explainable Action Form Assessment by Exploiting Multimodal Chain-of-Thoughts Reasoning](https://arxiv.org/abs/2512.15153). arXiv:2512.15153; v2 z 04.06.2026. Weryfikacja: Abstrakt i historia wersji; indeksowana dokumentacja repozytorium EFA.

- **S12.** Zespół AIFit / IMAR (2021). [Fit3D — dokumentacja danych](https://fit3d.imar.ro/fit3d). Oficjalna dokumentacja. Weryfikacja: Pełna strona opisu; osobno strona download.

- **S13.** IMAR (2026). [Fit3D — Terms and Conditions](https://fit3d.imar.ro/legal). Warunki dostępu, odczyt 2026. Weryfikacja: Pełne warunki; download wymaga konta.

- **S14.** Tang i in. (2023). [FLAG3D: A 3D Fitness Activity Dataset with Language Instruction](https://andytang15.github.io/FLAG3D/). CVPR / oficjalny projekt. Weryfikacja: Projekt: abstrakt, modalności i procedura dostępu.

- **S15.** Capecci, Ceravolo, Ferracuti, Iarlori, Monteriu, Romeo, Verdini (2019). [The KIMORE Dataset: KInematic Assessment of MOvement and Clinical Scores for Remote Monitoring of Physical REhabilitation](https://pubmed.ncbi.nlm.nih.gov/31217121/). IEEE TNSRE 27(7), 1436–1448. Weryfikacja: Abstrakt i metadane PubMed.

- **S16.** Parmar, Gharat, Rhodin (2022). [Domain Knowledge-Informed Self-supervised Representations for Workout Form Assessment / Fitness-AQA](https://github.com/ParitoshParmar/Fitness-AQA). ECCV / oficjalne repozytorium. Weryfikacja: README: zadanie, trzy ćwiczenia, dostęp i warunki.

- **S17.** Christiano, Leike, Brown, Martic, Legg, Amodei (2017). [Deep Reinforcement Learning from Human Preferences](https://papers.nips.cc/paper/7017-deep-reinforcement-learning). NeurIPS 30. Weryfikacja: Indeksowany abstrakt i metadane oficjalnej publikacji.

- **S18.** Shin, Jo, Ahn, Lee (2023). [A Closer Look at the Intervention Procedure of Concept Bottleneck Models](https://proceedings.mlr.press/v202/shin23a.html). ICML, PMLR 202. Weryfikacja: Indeksowany abstrakt PMLR.

- **S19.** Zespół MotionFix / MPI (2024). [MotionFix — License for MotionFix Dataset](https://motionfix.is.tue.mpg.de/license.html). Oficjalna dokumentacja. Weryfikacja: Pełna strona licencji.

- **S20.** Adebayo i in. (2018). [Sanity Checks for Saliency Maps](https://proceedings.neurips.cc/paper/2018/hash/294a8ed24b1ad22ec2e7efea049b8737-Abstract.html). NeurIPS. Weryfikacja: Metadane i abstrakt zweryfikowane w pierwszej serii researchu.

- **S21.** Angelopoulos, Bates (2021). [A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification](https://arxiv.org/abs/2107.07511). arXiv:2107.07511, materiał metodologiczny. Weryfikacja: Abstrakt i opis metody zweryfikowane w pierwszej serii.
