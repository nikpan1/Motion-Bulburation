# Wspólna historia researchu i przygotowania

Data: 18.10.2026. Opracowanie powstało w ramach jednej sesji badawczo-projektowej. Nie jest to pełny przegląd systematyczny ani reprodukcja wyników publikacji. Oddzielne historie pięciu koncepcji zawierają szczegółowe decyzje i macierze dowodów.

## Kolejność działań

1. Rozbito temat na pięć odrębnych pytań: audyt korekty, kalibrację niepewności, zachowanie nietypowego ruchu, kontakt z podłożem i aktywne pozyskiwanie obserwacji.
2. Wykonano zapytania problemowe w wyszukiwarce. Sięgnięto do CVF, PMLR, arXiv, PLOS, AAAI, PubMed, oficjalnych stron projektów i repozytoriów autorów.
3. Zweryfikowano istnienie bliskich metod. Znalezienie BioPose, CUPS, OpenCap Monocular, DPPD i BioModule doprowadziło do zawężenia tez nowości. Nie przedstawiono zwykłego dołączenia IK, kalibracji ani ergonomii jako oryginalnego wkładu.
4. Sprawdzono modalności i warunki danych: oddzielono AMASS/AddBiomechanics od zbiorów z RGB, wskazano overlap MoVi–AMASS i ograniczony dostęp SCAI-SCI. Nie pobierano zbiorów ani modeli wymagających rejestracji.
5. Zaprojektowano hipotezy, kontrole, ablacje, metryki i minimalne zakresy. Liczbowe kryteria sukcesu oznaczono jako propozycje projektowe.
6. Zaimplementowano i uruchomiono pięć syntetycznych demonstratorów. Zachowano także wyniki niekorzystne: utratę pokrycia po zmianie rozkładu i kompromis poślizg–wymach.
7. Z tych samych treści wygenerowano kompletne Markdown i HTML, a z danych skryptów — wykresy. Zapisano osobne źródła, historię i artefakty każdej koncepcji.
8. Sprawdzono linki lokalne, brak nieuzupełnionych pól, osadzenie obrazów, zgodność metryk z danymi i renderowanie HTML.

## Standard dowodów

Źródła mają indywidualnie oznaczony zakres odczytu. Niektóre artykuły przeanalizowano w zakresie metody i wyników, inne służą wyłącznie jako zweryfikowane odniesienie na podstawie abstraktu. Brak znalezionej pracy nie jest dowodem jej nieistnienia. Nowość pozostaje propozycją do sprawdzenia przez pogłębiony przegląd najbliższych prac i cytowań.

W pliku `zapytania.json` znajduje się zestaw zapytań przypisanych do koncepcji. Wspólne wyszukiwania pomocnicze obejmowały również: „site:vision.imar.ro human3.6m dataset subjects license”, „site:virtualhumans.mpi-inf.mpg.de 3DPW dataset license”, „site:amass.is.tue.mpg.de AMASS dataset 2019”, „site:ai.meta.com SAM 3D Body 2025” oraz „BML MoVi dataset license synchronized video motion capture”.

Niektóre próby odczytu były ograniczone przez 403, 429 lub CAPTCHA. Nie omijano kontroli dostępu. Rejestr źródeł odróżnia publikacje recenzowane, preprinty i dokumentację. Wzmianka o DOI `TODO` w SCAI-SCI jest powodem oznaczenia dostępu jako warunkowego, nie podstawą do wymyślenia identyfikatora.

## Wyniki i reprodukowalność

Wszystkie własne wyniki liczbowe pochodzą z uruchomionego kodu i danych syntetycznych. Logi, ziarna, wersje bibliotek i surowe tablice są dostępne w folderach `demo`. Nie przeprowadzono treningu sieci, testów na filmach ludzi, badań z ekspertami ani walidacji klinicznej. Pełne uruchamialne systemy RGB pozostają celem przyszłych prac.

Szczegóły kontroli plików i obliczeń: [walidacja.json](walidacja.json). Dane bibliograficzne: [rejestr_zrodel.json](rejestr_zrodel.json).

## Uzupełnienie: przykłady zastosowań produkcyjnych

Na prośbę użytkownika na końcu każdej koncepcji dodano opis proponowanej aplikacji: MoveAudit, MeasureReady, MyMotion Track, GroundedMotion Studio i ErgoFocus. Opisy zawierają odbiorcę, konkretny scenariusz, funkcje powiązane z metodą badawczą, zakres pierwszej wersji, architekturę wdrożenia i miary praktycznej wartości. Przewodnik uzupełniono o tabelę porównawczą aplikacji.

To rozszerzenie projektowe oparte na opracowanych koncepcjach. Nie wykonano dodatkowego badania rynku ani implementacji produktów. Zaktualizowano treści źródłowe, obie wersje raportów i archiwum; wyniki demonstratorów pozostały wynikami wcześniej wykonanych eksperymentów syntetycznych.
