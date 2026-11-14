# Deterministyczne wskazówki

[English](../en/feedback.md)

S2.17 dodaje `render_feedback(bundle, variant, validation=None)` i `export_feedback` w `feedback.py`. Szablony tworzą tekst angielski i polski na podstawie zapisanych pomiarów pięciu klatek. Nie ma wywołania modelu językowego ani generowanego wyjaśnienia klinicznego. Każdy wpis wskazuje kandydata/regułę, oryginalną pozycję w rankingu, fazę, dokładne pomiary, skrót kolekcji i wskaźnik dowodów JSON. B2 dodatkowo wskazuje skrót walidacji i odpowiadający wynik.

## Wyniki

| Status | Wyświetlać jako sugestię | Znaczenie |
| --- | --- | --- |
| `proposed` | Tak | Odchylenie B0/B1 od wybranego wzorca; propozycja nie przeszła walidacji modelem. |
| `accepted_by_model` | Tak | Zapisane kontrole B2 zakończyły się powodzeniem dla każdej oryginalnej konfiguracji i średniej zmiany. |
| `rejected` | Nie | Zapisana kontrola modelu nie zachowała propozycji. |
| `withheld` | Nie | Dowody są niewystarczające albo realizacja w modelu jest niejednoznaczna/nieobsługiwana. |
| `within_tolerance` | Nie | Zmierzona różnica mieści się w zapisanej eksperymentalnej tolerancji. |

Warstwa prezentacji używa `display_as_suggestion`, aby oddzielić sugestie od diagnostyki. B2 sprawdza wyniki poszczególnych klatek, dlatego zbiorcze odrzucenie spowodowane niejednoznaczną realizacją staje się wskazówką wstrzymaną, a nie twierdzeniem o niemożliwości anatomicznej. Zaakceptowane identyfikatory, oryginalne pozycje w rankingu, treść kandydatów i skróty źródeł muszą dokładnie odpowiadać wejściu. Sprzeczna zaakceptowana klatka lub zmieniony pomiar powoduje błąd przed tworzeniem tekstu.

Kierunek i wielkość zmiany wynikają ze średniej ze znakiem wzorzec-minus-próba. Liczby są zaokrąglane wyłącznie do prezentacji: kąty do jednego miejsca po przecinku, a przemieszczenie w modelu do trzech miejsc w metrach. Dokładne wartości pozostają w rekordzie. Polski tekst używa przecinka dziesiętnego. Jednostronny wybór fazy otrzymuje osobną, jawną notatkę.

Wskazówki B2 pokazują zapisane przemieszczenie punktów i wpływ na wspólne cechy. Akceptacja modelu obejmuje zadeklarowane kontrole; kontakt, równowaga, siły, indywidualne ograniczenia, zasadność kliniczna i łączne propozycje pozostają poza nimi zgodnie ze źródłem walidacji. Każdą propozycję sprawdzono osobno. Wskazówki opisują porównanie z wybranym nagraniem i nie potwierdzają poprawności ćwiczenia.

## Uruchomienie i dowody

```powershell
.venv/Scripts/python.exe -m motion_bulbulation --output-dir data/poc/runs/s2-17/B2 render-feedback --variant B2 --candidates data/poc/runs/s2-15/B1/tolerance-10/candidates.json --validation data/poc/runs/s2-16/validation.json
```

Dla B0 lub B1 należy wybrać odpowiedni wariant i jego kolekcję kandydatów S2.15, bez `--validation`. Każdy eksport zapisuje `feedback.json`, `feedback.en.txt` i `feedback.pl.txt`. Rzeczywiste wyniki trzech wariantów znajdują się w `data/poc/runs/s2-17/`, a `summary.json` wskazuje przebiegi.

Rzeczywisty tekst B2 dla prawego kolana podaje 84,4 stopnia w próbie, 56,9 stopnia we wzorcu i propozycję zmniejszenia zgięcia o 27,5 stopnia. Największe zapisane przemieszczenie punktu w modelu wynosi 0,182 m; propozycja strony lewej zapisuje 0,155 m. Obie mają status `accepted_by_model`, a niesprawdzone aspekty są prezentowane osobno.

Na lokalnym hoście przeszło wszystkich 162 testów. Czternaście kontroli wskazówek obejmuje wartości liczbowe, jednostki i znaki, niezgodne źródła, zaakceptowane identyfikatory/ranking, odrzucenia i niejednoznaczności bez aktywnej sugestii, niewystarczające dowody wobec zmierzonej tolerancji, wariant jednostronny i oba języki eksportu. Dane syntetyczne pozostają jawnie oznaczone w swoich rekordach źródłowych.
