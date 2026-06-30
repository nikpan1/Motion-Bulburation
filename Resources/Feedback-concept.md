---
title: "Od sekwencji szkieletu do uczonego feedbacku"
date: "2026-10-03"
status: "pierwsza iteracja zaimplementowana; demonstracja syntetyczna, brak walidacji rzeczywistej"
authors: ["Koncepcja projektowa przygotowana z asystentem"]
references:
  - "../abstract.md"
  - "M1-protocol.md"
  - "../prototype/README.md"
  - "Sources/20-concept-bottleneck-models.md"
  - "Sources/21-finediving.md"
code: "../prototype/assessment/"
---

# Koncepcja

Stan implementacji: [instrukcja modułu assessment](../prototype/assessment/README.md). Dostępne są uczone pojęcia czasowe, głowica oceny, bank TRAIN, kalibracja, interwencje i raporty. Granice faz nadal pochodzą z adnotacji; pozostałe ograniczenia są jawnie wymienione w README. Poniższy tekst opisuje szerszą architekturę docelową.

Rekomendacja: wspólny model sekwencji, porównanie z bankiem wzorców oraz nadzorowana warstwa pojęć ruchowych. Ocena i wybór powodów wynikają z uczenia. Opis ćwiczenia, przykłady i etykiety stanowią rozszerzalny pakiet danych. Tekst jest prezentacją ustrukturyzowanego wyniku.

To propozycja rozszerzenia opcjonalnej oceny ćwiczeń z `abstract.md`. Nie zmienia istniejącego protokołu rekonstrukcji i nie stanowi wyniku eksperymentu. Dotychczasowy prototyp porównuje cztery sposoby przetwarzania tego samego szkieletu, nie cztery niezależne estymatory z obrazu.

```mermaid
flowchart TD
    A[Pozycje 3D, czas, maski i niepewność] --> B[Reprezentacja ruchu i faz]
    R[Bank zaakceptowanych wzorców i kontekst ćwiczenia] --> C[Porównanie odpowiadających sobie faz]
    B --> C
    C --> D[Uczone pojęcia: odchylenie, kierunek, fragment i pewność]
    D --> E[Uczona ocena oparta na pojęciach]
    E --> F[Rekord dowodów i wybór feedbacku]
    D --> F
    F --> G[Tekst oraz zaznaczenie ruchu na osi czasu]
```

## 1. Wzorzec oznacza zakres zaakceptowanych wykonań

Jedno idealne nagranie nie określa całego zbioru dopuszczalnych ruchów. Bank obejmuje wiele osób, prawidłowe warianty ćwiczenia i uzgodniony cel wykonania. Wzorzec osobisty może być dodatkowym trybem, ale wymaga wcześniejszego zatwierdzenia. W pierwszej wersji użytkownik wybiera ćwiczenie i wariant; automatyczne rozpoznawanie nie jest niezbędne.

Normalizujemy położenie i skalę, zachowując amplitudę kątów, relacje stron oraz rzeczywisty czas. Orientację ustalamy ze zweryfikowanej geometrii. Nie usuwamy asymetrii ani nie obracamy każdej klatki niezależnie tak, aby ukryć odchylenie. Dostępność cechy zależy od punktów szkieletu: H36M17 nie daje wiarygodnej obserwacji każdej cechy stopy czy obciążenia kończyny.

Wzorce wybieramy z banku treningowego, według ćwiczenia, wariantu i dostępnego kontekstu. Niedopuszczalne jest dobieranie wzorca z testu albo wybór najbardziej podobnego niepoprawnego wykonania i uznanie go za normę.

## 2. Wspólny encoder i porównanie faz

Encoder czasowy, początkowo mały TCN, otrzymuje pozycje względne, kierunki segmentów, dostępne kąty, prędkości, maski i informacje o jakości pomiaru. Uczy się reprezentacji sekwencji i faz. Transformer lub model grafowy jest alternatywą po uzyskaniu odpowiedniej ilości danych, nie warunkiem generyczności.

Porównujemy zejście z zejściem, a nie arbitralnie klatkę 50 z klatką 50. Pierwszy baseline może używać ograniczonego dopasowania czasowego; docelowo fazy i odpowiadające sobie fragmenty są uczone. Zachowujemy osobny tor czasu trwania i rytmu, żeby wyrównanie nie usuwało błędów tempa. To dopasowanie dotyczy oceny techniki — nie zmienia zakazu dopasowania DTW w głównych metrykach dokładności rekonstrukcji z M1.

Inspiracją do uwzględniania struktury ruchu jest [FineDiving](Sources/21-finediving.md). Przeniesienie pomysłu na szkielety ćwiczeń stanowi naszą decyzję projektową, wymagającą własnej walidacji.

## 3. Pojęcia pośrednie zamiast katalogu warunków

Warstwa pojęć przewiduje, na podstawie danych i adnotacji, np. zakres ruchu względem zadania, asymetrię albo relację czasową tułowia i kończyn. Są to kryteria oceny zdefiniowane z ekspertem, nie uniwersalne medyczne normy. Dla każdego pojęcia zapisujemy nasilenie, kierunek, przedział czasu oraz oszacowaną wiarygodność. Etykieta może być wielowartościowa lub porządkowa; wiele odchyleń może współwystępować.

Model uczy się granic dopuszczalności z przykładów prawidłowych i odchylonych. Ręcznie zdefiniowane obliczenie kąta pozostaje pomiarem; nie zawiera decyzji typu „kąt poniżej X oznacza błąd”. Przeniesienie takich progów do YAML nie spełnia tego założenia.

Inspiracja: [Concept Bottleneck Models](Sources/20-concept-bottleneck-models.md). W naszej propozycji końcowa ocena ma dostęp wyłącznie do przewidzianych pojęć i jawnego kontekstu zadania. Nie dodajemy ukrytego połączenia z encoderem do oceny, które pozwalałoby ominąć uzasadnienie. Pierwszą głowicą oceny może być uczony model addytywny; przy jego ograniczonej trafności badamy jawne interakcje pojęć. Sama architektura nie gwarantuje uczciwości wyjaśnień: trzeba badać przeciek informacji w pojęciach, jakość ich etykiet i efekty interwencji.

Roboczy zapis: `z = encoder(ruch, maski)`, `c = concept_head(z, wzorce, kontekst)`, `ocena = assessment_head(c, kontekst)`. Funkcja treningowa łączy nadzór pojęć, faz, oceny i ewentualnie ranking par wykonań. Składniki oraz ich wagi wybiera DEV, nie test.

## 4. Z wyniku modelu do zdania

Rekord wyjściowy zawiera: identyfikator ćwiczenia i jego standardu, oceniane pojęcie, przedział czasu, kierunek różnicy, identyfikatory wzorców, pomiary wspierające, wiarygodność, wkład pojęcia w ocenę i wersję modelu. Nie nazywamy predykcji „prawdopodobieństwem” przed sprawdzeniem kalibracji.

Przykład wyłącznie ilustracyjny: „W końcowej fazie zejścia zakres zgięcia jest mniejszy niż w zaakceptowanych wykonaniach tego wariantu. Ten fragment obniża ocenę kryterium zakresu ruchu”. Interfejs pokazuje wskazany fragment i porównanie. Mocniejsze „wykonujesz niepoprawnie” wymaga uzgodnionego standardu, dostatecznej pewności i potwierdzonej jakości klasyfikacji.

Uzasadnienie odpowiada na pytanie, jakie obserwacje wpłynęły na ocenę. Nie wyprowadza ze szkieletu diagnozy, przyczyny fizjologicznej ani pewnej instrukcji naprawczej. Zalecenie działania wymaga dodatkowego nadzoru eksperta i etykiet powiązanych z kontekstem ćwiczenia.

Pierwszy renderer może być jednym ogólnym szablonem wykorzystującym nazwy pojęć i wartości z rekordu. To nie jest silnik reguł oceniających ruch. Opcjonalny LLM otrzymuje wyłącznie zatwierdzone rekordy i formułuje tekst; każda teza ma wskazać rekord źródłowy. LLM nie zastępuje klasyfikatora jakości ruchu ani nie dopisuje powodów z surowych współrzędnych.

## 5. Niepewność i wyjaśnienie

Obecne confidence i przedziały kąta nie są niepewnością oceny techniki. Moduł feedbacku wymaga własnej kalibracji. Badamy stabilność predykcji przy perturbacjach zgodnych z błędem pomiaru; nie traktujemy niezależnego szumu punktów jako zweryfikowanego modelu błędów szkieletu.

Interwencja w pojęcie sprawdza, czy deklarowany powód zmienia ocenę. Nie dowodzi, że możliwa jest fizyczna zmiana tylko tego aspektu ruchu. Spójne kontrprzykłady ruchowe, najlepiej zatwierdzone przez eksperta, są osobnym testem. Sama mapa attention ani saliency nie uzasadnia zdania „bo…”.

Wspólna polityka abstencji obejmuje brak pomiaru, nieznany wariant i niepewną ocenę. Jej progi dobiera się na kalibracji według kosztu fałszywego feedbacku. Warunki techniczne są potrzebne; nie kodują norm wykonania każdego ćwiczenia.

## 6. Rozszerzalność i dane

Pakiet ćwiczenia zawiera wersjonowany standard, fazy, używane pojęcia, wymagane pomiary, zaakceptowane wzorce, etykietowane odchylenia, kontekst i opisy językowe. Silnik zachowuje te same interfejsy: `encode`, `align`, `predict_concepts`, `assess`, `render`.

Nowe ćwiczenie z istniejącymi pojęciami wymaga nowych przykładów, dostrojenia głowic lub adaptera i kalibracji. Nowe pojęcie wymaga rozszerzenia etykiet i modelu; nowy typ pomiaru może też wymagać kodu ekstrakcji. Generyczność oznacza wspólną architekturę, a nie ocenianie dowolnego ćwiczenia bez danych.

Same poprawne wzorce wystarczą do demonstracji podobieństwa i nietypowości. Nie wystarczą do nauczenia, które różnice są błędami i jak je nazwać. Potrzebne są powtórzenia z oceną ekspertów: rodzaj odchylenia, nasilenie, fragment, dopuszczalny wariant oraz przypadki niejednoznaczne. Warto zachować rozbieżności między oceniającymi. Najpierw audytujemy, czy wybrany zbiór ma takie adnotacje; dostęp do Fit3D sam w sobie tego nie zapewnia.

## 7. Konkretny następny prototyp i kryteria sprawdzenia

Pierwsza iteracja: jedno ćwiczenie, niewielki jawny słownik obserwowalnych pojęć, wybór wariantu przez użytkownika i ręczne granice powtórzeń. Implementujemy `assessment/` jako osobny moduł nad wyjściem `poseproto`; model rekonstrukcji pozostaje zamrożony. Na danych syntetycznych można sprawdzić przepływ, ale etykiety wygenerowane przez ten sam skrypt nie walidują oceny techniki.

Porównania: odległość od wzorców, uczony klasyfikator bez pojęć i proponowany model pojęciowy; dodatkowo raw oraz corrected jako źródła wejścia. Podział rozłącza uczestników między treningiem, DEV, kalibracją i testem. Bank wzorców zamrażamy przed testem.

Oceniamy trafność poszczególnych powodów (precision/recall), lokalizację fragmentów, zgodność ocen i nasilenia z ekspertami, kalibrację, fałszywe porady przy takim samym pokryciu oraz zmianę oceny po interwencjach. Wyniki agregujemy po osobach. Osobno sprawdzamy, czy korekcja szkieletu nie ukryła rzeczywistego odchylenia. Rozszerzalność sprawdzamy dodaniem drugiego ćwiczenia bez rozgałęzień w logice oceny, raportując potrzebne dane, zmiany schematu i ponowne uczenie.

To zwiększa zakres względem minimalnego M1. Decyzja o uczynieniu feedbacku głównym wkładem pracy wymaga późniejszej aktualizacji pytań badawczych, planu i uzgodnienia z promotorem; ten dokument nie ogłasza takiej zmiany za dokonaną.
