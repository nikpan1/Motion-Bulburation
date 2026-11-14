# Statyczny raport przypadku

[English](../en/case-report.md)

`src/motion_bulbulation/report.py` eksportuje przenośny HTML po angielsku i polsku, oryginalne klatki PNG, osadzone wykresy SVG i lokalne dowody JSON. Nie wymaga serwera ani usługi zewnętrznej. Sugestie zachowują dokładny zweryfikowany tekst informacji zwrotnej; wyniki odrzucone, wstrzymane i w tolerancji mają osobną sekcję. Brakujące warianty są jawnie oznaczone jako nieuwzględnione.

## Uruchomienie

Zapisz poniższy opis jako `data/poc/runs/s2-18-input.json`. Ścieżki są względne wobec pliku opisu, a katalog wynikowy nie może zawierać artefaktów wejściowych.

```json
{
  "schema_version": 1,
  "case_id": "PM_038-r002-c17",
  "variants": {
    "B0": {
      "query_features": "s2-14/B0-query-features.json",
      "reference_features": "s2-14/B0-reference-features.json",
      "alignment": "s2-14/B0-linear.json",
      "protocol": "s2-14/protocol.json",
      "candidates": "s2-15/B0/tolerance-10/candidates.json",
      "feedback": "s2-17/B0/feedback.json"
    }
  }
}
```

```powershell
.venv/Scripts/python.exe -m motion_bulbulation export-report --report-descriptor data/poc/runs/s2-18-input.json --output-dir data/poc/runs/s2-18
.venv/Scripts/python.exe -m pytest -q
```

Otwórz `data/poc/runs/s2-18/report.en.html` lub `report.pl.html`. Przy przenoszeniu raportu zachowaj sąsiednie katalogi `images/` i `evidence/`. Publiczne API Pythona: `export_report(dataset_root, manifest_path, descriptor_path, output, *, allow_held_out=False)`. Opcjonalne wpisy B1 i B2 mają te same klucze ze swoimi rzeczywistymi artefaktami; B2 wymaga dodatkowo `validation`. B2 używa niezmienionych cech i propozycji B1. Integracja rzeczywistych B1/B2 w raporcie należy do S2.19.

## Dowody i ograniczenia

Eksporter przed zapisem weryfikuje wzorzec wybrany w manifeście, pochodzenie wideo, granice oryginalnych klatek i czasu oraz ponownie obliczone dopasowanie, propozycje i tekst. Ta ścieżka raportu wideo odrzuca trajektorie referencyjne, aby nie oznaczyć ich jako estymacji z wideo. HTML koduje dostarczony tekst, wszystkie wyświetlane odsyłacze są lokalne, wykresy przerywają linie przy brakach obserwacji i klatek, a całkowicie niedostępne cechy podają przyczynę i pokrycie.

Rzeczywisty raport B0 pokazuje klatki próby 240-244; środkowa klatka 242 ma czas 8,066667 s. Jej klatki graniczne wzorca to 166/167 w czasie 5,533333/5,566667 s, z wagą prawej klatki 0,329114 i interpolowanym czasem 5,544304 s. Obrazy zachowują oryginalne proporcje i przedstawiają zapisany ruch, nie symulowaną korektę. Wykresy pokazują znormalizowany czas każdego nagrania; osobna tabela chwil zapisuje dopasowanie. Przypadki bez propozycji używają rzeczywistych par dopasowania z początku, środka i końca oraz odróżniają najbliższą oryginalną klatkę próby od czasu siatki.

`data/poc/runs/s2-18/verification.json` zapisuje 32 działające odsyłacze na język i 11 PNG sprawdzonych piksel po pikselu względem ponownego odczytu. Obie pełne strony, wraz ze stopką dowodów, wyrenderowano w lokalnym Edge w trybie headless, z oddzielnym profilem `data/poc/edge-s2-18`, i obejrzano w `report.en.png` oraz `report.pl.png`. Pełny zestaw przeszedł 182 testy na hoście; próba w piaskownicy napotkała istniejący błąd ładowania DLL OpenSim. Dwadzieścia testów raportu obejmuje niezgodność źródeł, wybór manifestu, kodowanie tekstu, filtrowanie, lokalne odsyłacze, dokładne klatki i przerwy wykresów.

Wyniki pozostają eksploracyjnymi dowodami odchylenia od wzorca. Nie potwierdzają poprawności ćwiczenia, zasadności korekty ani synchronizacji z przechwytywaniem ruchu.
