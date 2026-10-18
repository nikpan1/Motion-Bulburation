# Kiedy biomechanika pomaga, a kiedy fałszuje pomiar?

**Koncepcja 01 — audytowalna korekcja pozy 3D z wyjaśnieniami przez interwencje w model.**

Proponowany tytuł: **„Wyjaśnialna korekcja estymacji pozy człowieka z wykorzystaniem ograniczeń biomechanicznych i analizy wpływu czynników optymalizacji”**.

> Status: projekt pracy magisterskiej, stan researchu 18.10.2026. Wyniki na rzeczywistych zbiorach pozostają do uzyskania. Dołączony działający demonstrator bada wyłącznie uproszczony mechanizm na danych syntetycznych.

## 1. Kontekst i problem

Estymator może dobrze dopasować szkielet do obrazu, lecz zmieniać długość kończyn między klatkami albo rekonstruować niemożliwe zgięcie. Dodanie ograniczeń poprawia spójność, ale rodzi drugi problem: użytkownik nie wie, ile wyniku pochodzi z obserwacji, a ile z narzuconego modelu. Przy zasłoniętym kolanie płynna trajektoria może być przekonującą interpolacją, mimo że nie odpowiada rzeczywistemu ruchowi.

Korekcja biomechaniczna sama w sobie nie jest nowa: KinePose i BioPose podejmują rekonstrukcję zgodną z modelem ruchu [R03][R02]. OpenCap Monocular z 2026 r. stanowi szczególnie bliskie odniesienie dla optymalizacji po estymatorze wizyjnym [R05]. **Problem pracy dotyczy zatem kontrolowalnego wpływu ograniczeń i wierności wyjaśnień**, nie samego dołączenia kinematyki odwrotnej.

## 2. Cel pracy

Zaprojektować moduł, który zwraca pozę przed korektą, pozę po korekcie i informację, które ograniczenia wpłynęły na wynik. Zbadać, czy można ograniczyć błędy biomechaniczne bez ukrywania przypadków, w których model zastępuje brakujące dane własnym założeniem.

Pytanie główne: **czy wyjaśnienia uzyskane przez ponowne rozwiązanie problemu po wyłączeniu konkretnego czynnika pomagają rozpoznawać szkodliwe korekty?** Hipoteza H1: ważona jakością obserwacji korekta zmniejsza błąd pozy w kontrolowanych zasłonięciach. H2: wpływ czynnika mierzony interwencją przewiduje zmianę wyniku lepiej niż sam rozmiar jego składnika funkcji kosztu. H3: duże przesunięcie wobec danych oraz konflikt kilku ograniczeń są użytecznym sygnałem odmowy automatycznej korekty.

## 3. Motywacja

Badacz ruchu, fizjoterapeuta lub trener potrzebuje informacji o wiarygodności konkretnego odcinka nagrania. „Kolano przesunięto o 28 mm po włączeniu stałej długości podudzia” jest weryfikowalne. „Model zwrócił prawdopodobną pozę” nie mówi, czy ruch był zaobserwowany. Raport może umożliwić wybranie fragmentów do ponownego nagrania lub ręcznej kontroli. To narzędzie audytu pomiaru, bez automatycznej diagnozy.

## 4. Zakres pracy

Jedna osoba, nagrania offline, ruchy chodu, przysiadu i siadania. Wariant podstawowy obejmuje miednicę i kończyny dolne oraz 17-punktowy szkielet do porównań geometrycznych. Model estymacji 2D/3D jest zamrożony; zasadniczy wkład dotyczy korekty i jej audytu. Pierwsze eksperymenty używają kamery statycznej i znanej kalibracji lub jawnie określonego przybliżenia projekcji.

Analiza dotyczy długości segmentów, wybranych kątów i regularności czasowej. Nie obejmuje estymacji sił mięśniowych. Trzy punkty pozwalają wyznaczyć kąt geometryczny, lecz nie pełny obrót anatomiczny stawu. Pełne rotacje wymagają lokalnych układów segmentów i dodatkowych markerów lub założeń modelu [R03]. Rozszerzenie o OpenSim jest etapem późniejszym, a nie warunkiem startu.

## 5. Zastosowana metoda

Praca ma charakter eksperymentalno-inżynierski. Powstaje optymalizator okien czasowych, dla którego jawnie zapisuje się:

```text
E(X) = E_obserwacja(X, u, K, w)
     + λ_L E_długość(X, l)
     + λ_A E_zakres_kątów(X)
     + λ_T E_czas(X)
X* = argmin E(X)
wpływ_k = odległość(X*, X* po wyłączeniu czynnika k)
```

`u` to punkty 2D, `K` kalibracja kamery, `w` wagi wyznaczone z walidacji błędów detektora, `l` oszacowane długości segmentów. Składniki muszą być znormalizowane przez skalę błędu lub tolerancję, zanim otrzymają wspólne wagi. Confidence detektora nie jest gotową wariancją w milimetrach. Długości wyznacza się z odrębnego fragmentu kalibracyjnego; z pojedynczego obrazu bez skali nie odzyskuje się ich metrycznie.

Moduł wyjaśnień ponawia solver dla wyłączenia długości, ograniczeń kątowych i wygładzania. Dla wybranych przykładów bada także pary czynników, bo wpływy nie są addytywne. Wyjaśnienie opisuje **zależność algorytmu od założenia**, nie przyczynę ruchu człowieka. Sam wysoki koszt danego ograniczenia nie dowodzi jego dużego wpływu. Testy randomizacji i perturbacji mają przeciwdziałać ocenianiu wyjaśnień wyłącznie po wyglądzie [R19].

## 6. Materiał lub obiekt badań

| Materiał | Rola | Warunek użycia |
|---|---|---|
| Human3.6M [R14] | Porównywalny benchmark geometrii | Dostęp akademicki; utrzymać standardowy test S9/S11 i udokumentować trening baseline’u |
| MoVi [R13] | Sprawdzenie różnic między osobami i kamerami | Zweryfikować synchronizację wybranego podzbioru i jego obecność w pretrainingu |
| Dane walidacyjne OpenCap [R04] | Odniesienie biomechaniczne dla wybranych ruchów | Sprawdzić dostępność identycznych prób RGB i referencji oraz konwencje kątów |
| Kontrolowane uszkodzenia keypointów | Znane miejsce i skala błędu wejściowego | Osobno od zasłonięć na obrazie; uszkodzenie punktów nie symuluje całej pracy detektora |

Nie zakłada się, że SMPL, punkty Human3.6M i centra stawów OpenSim są identyczne. Adapter musi mieć tabelę nazw, osi, jednostek i sposobu regresji punktów. Wersja modelu, checkpoint i mapa szkieletu zostają zapisane w każdym uruchomieniu.

## 7. Najważniejsze wyniki

**Wyniki przyszłej pracy nie są jeszcze znane.** Docelowymi rezultatami będą: sparowane porównania błędów geometrii, krzywe kompromisu między zgodnością z obserwacją i biomechaniką, katalog szkodliwych korekt oraz pomiar wierności wyjaśnień. Wartości w kolejnym akapicie są wyłącznie rezultatami dołączonego demonstratora.

{{DEMO_RESULTS}}

W literaturze OpenCap Monocular raportuje 4,8° MAE dla obrotowych stopni swobody i 3,4 cm dla translacji miednicy w swoim protokole [R05]. Nie porównuje się tego wprost z błędem punktów 2D w naszym demonstratorze ani nie przedstawia jako celu już osiągniętego.

Roboczy próg sukcesu, do zamrożenia po pilotażu: minimum 10% względnej poprawy głównej miary błędu w zadeklarowanych zasłonięciach, przy pogorszeniu na danych czystych nie większym niż 2 mm MPJPE. Liczby są **kryteriami projektowymi**, nie przewidywaniem wyniku. Ujemny wynik H1 również jest wartościowy, jeśli pokazuje, kiedy ograniczenia szkodzą.

## 8. Wniosek lub wkład pracy

Proponowany wkład to odtwarzalny moduł korekty z dziennikiem wpływu założeń oraz protokół testowania jego wyjaśnień. Potencjalna nowość leży w połączeniu interwencji w solver, kontroli konfliktu danych z priorem i mierzalnej detekcji szkodliwych korekt. Research nie daje podstaw do twierdzenia, że będzie to pierwsza taka metoda na świecie. Wąską tezę nowości należy ponownie sprawdzić przed zgłoszeniem tematu.

## 9. Architektura i uruchamialny pipeline

![Pipeline: film i kalibracja → keypointy → poza bazowa → solver biomechaniczny → interwencje → wynik z audytem.](../wizualizacje/pipeline.svg)

| Moduł | Kontrakt wejścia → wyjścia | Implementacja planowana |
|---|---|---|
| Import | MP4 + `camera.json` → klatki z timestampem | OpenCV/FFmpeg; bez cichego zmieniania FPS |
| Detekcja i lifting | `[T,J,2]` + maska → `[T,J,3]` | Gotowy detektor 2D i MotionBERT [R01]; cache punktów |
| Normalizacja | Szkielet źródłowy → wspólne stawy | Python/NumPy, jawne osie i jednostki |
| Dopasowanie | Poza + skala + wagi → poza skorygowana | SciPy dla prototypu; PyTorch dla batched solvera |
| Audyt | Powtórne rozwiązania → wpływy i konflikty | Leave-one-factor-out, stałe inicjalizacje |
| Eksport | Wynik → NPZ, JSON, CSV, nakładka wideo | Raport klatkowy i podsumowanie sekwencji |

**Już uruchamialne:** lokalny `demo/demo.py` generuje dwusegmentową nogę 2D, dodaje szum, rozwiązuje korektę i trzy ablacje, zapisuje dane i wykres. **Do zaimplementowania w magisterce:** odczyt filmów, adaptery checkpointów, rekonstrukcja 3D, mapowanie anatomiczne, eksperymenty na danych rzeczywistych i interfejs audytu. Demonstrator nie zawiera detektora RGB.

{{RUN_INSTRUCTIONS}}

Proponowane polecenia przyszłej aplikacji, obecnie będące specyfikacją interfejsu:

```text
python -m biopose extract --manifest data/test.json --checkpoint baseline.pt
python -m biopose refine --config configs/audit.yaml
python -m biopose audit --factors length,angle,temporal
python -m biopose evaluate --split test --report runs/final
```

## 10. Eksperymenty i ocena wyjaśnialności

Porównania: model bazowy; zwykły filtr czasowy; korekta ze stałymi wagami; korekta ważona obserwacją; wariant z kontrolą konfliktu. Każdy dostaje te same punkty wejściowe. Ablacje wyłączają pojedyncze składniki i pary; kontrola negatywna permutuje przypisanie wyjaśnień między klatkami.

Główna miara: MPJPE po wyrównaniu translacji miednicy, bez dopasowania obrotu i skali. Pomocniczo PA-MPJPE, MAE zdefiniowanych kątów, zmienność długości kości, błąd przyspieszenia oraz koszt obliczeń. Błędy ocenia się osobno na stawach widocznych i zasłoniętych. Gładkość bez poprawy zgodności z referencją nie jest sukcesem.

Wyjaśnienia: zgodność kierunku przewidzianej i rzeczywistej zmiany po interwencji, korelacja rankingów wpływu, stabilność przy małym szumie i rozpoznawanie błędnego ograniczenia. Opcjonalne badanie z 6–10 ekspertami porównuje trafność i czas identyfikacji problemu, w losowej kolejności warunków; jest to pilotaż użyteczności, nie walidacja kliniczna. Podstawowy wkład nie zależy od rekrutacji.

Trzy ziarna losowe dla uszkodzeń; bootstrap sparowany na osobach, a przy zbyt małej liczbie osób — wyniki per osoba z jawnym ograniczeniem wnioskowania. Podziały ustala się przed strojeniem. Nie wolno traktować sąsiadujących klatek jako niezależnych uczestników.

## 11. Wykonalność, ryzyka i plan

Plan na 24 tygodnie: 1–3 dostęp do danych i baseline; 4–7 adaptery i solver; 8–11 wyjaśnienia; 12–17 eksperymenty; 18–20 analiza porażek; 21–24 redakcja i demonstracja. Zakładany sprzęt to jedna karta 12–24 GB VRAM i 32 GB RAM; są to założenia planistyczne, nie zmierzony wymóg konkretnego checkpointu. Solver i demo działają na CPU. Nie trenuje się dużego estymatora od zera.

Największe ryzyka: nieidentyfikowalna skala, niezgodne definicje stawów i lokalne minima. Odpowiedź: najpierw znana kamera i ograniczony zestaw ruchów, testy forward/inverse mappingu oraz kilka inicjalizacji dla próbek kontrolnych. Jeśli pełne IK przekroczy budżet, minimalny zakres pozostaje przy pozycjach 3D i jawnych geometrycznych ograniczeniach kończyn dolnych.

**Omówienie w 60 sekund:** „Gotowy model daje mi pozycję stawów. Mój moduł poprawia ją według kilku jawnych założeń, a następnie sprawdza, co stałoby się po wyłączeniu każdego z nich. Badam nie tylko, czy poza jest lepsza, ale czy użytkownik potrafi wykryć korektę opartą bardziej na modelu niż na obrazie. Wynikiem jest poza, ślad korekt i zweryfikowane wyjaśnienie”.

{{FIGURE_DEMO}}

{{BIBLIOGRAPHY}}

## 12. Przykładowe zastosowanie produkcyjne — MoveAudit

**Aplikacja do kontroli jakości analizy ruchu z nagrań wideo** dla laboratoriów biomechanicznych, trenerów przygotowania motorycznego i fizjoterapeutów. MoveAudit to nazwa robocza proponowanego produktu. Użytkownik otrzymywałby pomiary wraz z możliwością sprawdzenia, dlaczego system zmienił pozycję stawu i które fragmenty wymagają jego uwagi.

### Przykładowy scenariusz użycia

Trener przesyła nagranie przysiadu. W kilku klatkach kolano znika za elementem wyposażenia, a estymator przesuwa je w niewłaściwe miejsce. Aplikacja rekonstruuje ruch, koryguje pozę i zaznacza problematyczny odcinek na osi czasu. Po kliknięciu trener widzi obraz, oba szkielety oraz wyjaśnienie: „Na tym odcinku położenie kolana silnie zależy od przyjętej długości podudzia; obserwacja jest słaba”. Może obejrzeć wariant bez tego ograniczenia, poprawić punkt na obrazie, zaakceptować wynik albo wyłączyć fragment z analizy.

### Najważniejsze funkcje produktu

| Funkcja | Co zyskuje użytkownik | Element wykorzystujący pracę magisterską |
|---|---|---|
| Wideo i szkielety przed/po korekcie | Widzi, co zmienił algorytm | Biomechaniczny moduł korekty |
| Lista fragmentów wymagających kontroli | Zaczyna przegląd od miejsc o największym konflikcie | Analiza zgodności danych i ograniczeń |
| Wyjaśnienie dla stawu i odcinka czasu | Rozumie wpływ założeń na pomiar | Interwencje w czynniki solvera |
| Ręczna korekta i ponowne obliczenie | Może naprawić obserwację i sprawdzić rezultat | Powtarzalny pipeline z audytem zmian |
| Eksport raportu i przebiegów kątów | Przekazuje wynik wraz z informacją o jakości | Ślad korekt i metadane pomiaru |

**Pierwsza wersja produktu:** aplikacja webowa obsługująca jeden rodzaj ruchu, statyczną kamerę i analizę po zakończeniu nagrania. Wystarczą import filmu, podgląd korekt, oznaczanie zaakceptowanych fragmentów i eksport CSV/PDF. Później można dodać porównywanie sesji oraz API kontroli jakości dla innych systemów motion capture.

**Architektura wdrożenia:** przeglądarka z odtwarzaczem i widokiem 3D, API w Pythonie, kolejka zadań analizy, proces GPU dla estymatora oraz osobny moduł optymalizacji i wyjaśnień. Wyniki byłyby wersjonowane, aby ręczna poprawka nie usuwała pierwotnego pomiaru. Możliwe byłoby wdrożenie na serwerze placówki lub jako usługa abonamentowa.

**Wartość do zweryfikowania przed wdrożeniem:** krótszy czas kontroli nagrania przy zachowaniu zdolności wykrywania błędnych pomiarów. Należałoby zmierzyć czas pracy specjalisty, liczbę przeoczonych błędów i odsetek korekt wymagających cofnięcia. Aplikacja dostarczałaby sprawdzalny pomiar ruchu; znaczenie wyniku dla treningu lub rehabilitacji oceniałby specjalista.
