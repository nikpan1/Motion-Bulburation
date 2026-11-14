# Walidacja propozycji z istniejącym modelem osoby

Wersja angielska: [Candidate validation with the existing person model](../en/correction-validation.md).

S2.16 implementuje B2 jako filtr dokładnie tych samych propozycji B1. Przyjęte rekordy zachowują identyfikatory, wartości, kolejność i pierwotne miejsca w rankingu. Przed odtworzeniem natywnych konfiguracji OpenSim walidacja sprawdza skróty cech, wyrównania, protokołu i rekonstrukcji, źródło pierwotnej obserwacji oraz tożsamość zamrożonego R1. Nie generuje ponownie propozycji ani nie skaluje modelu osoby.

Propozycja opisuje różnicę wzorzec minus obserwacja jako **średnią z pięciu oryginalnych klatek**, a nie różnicę w klatce środkowej. Walidator stosuje tę samą zmianę geometryczną do każdej konfiguracji okna i sprawdza uzyskaną średnią. Natywne współrzędne kolana są w radianach i różnią się od wspólnej geometrycznej cechy kolana w stopniach. Ograniczone przeszukiwanie skalarne zakresu natywnej współrzędnej, a następnie bisekcja, znajduje konfigurację odtwarzającą cel geometryczny przez tę samą funkcję `extract_features`, z której korzystają B0/B1. Cel nigdy nie jest obcinany w celu uzyskania akceptacji. Brak pierwiastka oznacza, że to przeszukiwanie nie zrealizowało celu; wiele pierwiastków pozostawia realizację nieobsługiwaną. Żaden z tych wyników nie dowodzi niemożliwości anatomicznej.

Każda klatka zapisuje proponowane współrzędne niezależne, uzyskane współrzędne natywne, sprawdzenia zakresów/blokad/sprzężeń, zmiany cech geometrycznych i przemieszczenia wszystkich ośmiu punktów obserwacji. Odtwarzanie normalizuje wyłącznie drobne zapisane odchylenia numeryczne granic lub blokad w jawnych tolerancjach i odnotowuje każdą normalizację. Zależne współrzędne rzepki odtwarza OpenSim, bez bezpośredniego przypisywania. Akceptacja wymaga poprawnego wyniku dla wszystkich pięciu klatek i średniej zmiany. Puste wejście `withheld` pozostaje odróżnione od pustego `no_candidate`.

Kontakt z podłożem, równowaga, siły, wysiłek mięśni, indywidualne ograniczenia anatomiczne, bezpieczeństwo kliniczne i jednoczesne zastosowanie wielu propozycji pozostają nieobsługiwane. Akceptacja oznacza wyłącznie przejście zadeklarowanych sprawdzeń modelu. Obecne przeszukiwanie zmienia jedną współrzędną kolana naraz; nie optymalizuje korekty całego ciała.

## Zweryfikowane wyniki

Para do opracowania metody PM_038-r002-c17 względem PM_038-r001-c17 wykorzystała niezmieniony R1 z `data/poc/person-models/p4-k1-native/` oraz propozycje B1 z S2.15 przy tolerancji 10 stopni. Obie propozycje przeszły niezależnie dla oryginalnych klatek 240..244. Uzyskane średnie zmiany wyniosły -27,514 stopnia po prawej i -23,360 stopnia po lewej. Maksymalne przemieszczenia punktów wyniosły odpowiednio 0,182 m i 0,155 m, co pokazuje, dlaczego spełnienie ograniczeń stawów nie potwierdza zachowania kontaktu z podłożem.

Kontrolowany cel 80 stopni w modelu natywnym przeszedł, 150 stopni nie zostało zrealizowane w ograniczonym przeszukiwaniu, a 0,9 stopnia dało dwa pierwiastki i pozostało nieobsługiwane. Osobny test integracyjny odrzuca propozycję pięcioklatkową, gdy średnia korekta daje nieosiągalny cel w pojedynczej klatce. Testy obejmują również niezgodności źródła/modelu/skrótów, niezmienność propozycji i rankingu oraz brak przesłanek. Pełny zestaw na hoście przeszedł: **148 testów**. Uruchomienie w piaskownicy nie załadowało DLL OpenSim; zakończone uruchomienie na hoście zweryfikowało kod natywny.

Lokalne artefakty to `data/poc/runs/s2-16/validation.json`, `synthetic-limits.json` i `summary.json`. Zachowują szczegółowe pomiary i pochodzenie; wygenerowane dane nie trafiają do commita.

## Interfejs

`validation.validate_candidates(...)` przyjmuje zestaw B1, pierwotną obserwację, rekonstrukcję, cechy wzorca, wyrównanie, protokół i katalog modelu osoby. `export_validation(...)` wczytuje te pliki i zapisuje rekord walidacji. CLI udostępnia tę samą operację:

```powershell
python -m motion_bulbulation --output-dir data/poc/runs/s2-16 validate-candidates `
  --candidates data/poc/runs/s2-15/B1/tolerance-10/candidates.json `
  --query-movement <original-observation-world.json> `
  --query-reconstruction <query-reconstruction.json> `
  --reference-features data/poc/runs/s2-14/B1-reference-features.json `
  --alignment data/poc/runs/s2-14/B1-linear.json `
  --person-model data/poc/person-models/p4-k1-native
```

Właściwe ścieżki obserwacji i rekonstrukcji zapisano w podsumowaniu uruchomienia S2.13. Komunikaty muszą uwzględniać każdy wynik walidacji i powody z poszczególnych klatek: zbiorcze odrzucenie może oznaczać nieobsługiwaną realizację i nie może być przedstawiane jako dowód niebezpieczeństwa lub niemożliwości ruchu.
