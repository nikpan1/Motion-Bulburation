# Interaktywny podgląd przebiegu eksperymentu

[English](../en/interactive-viewer.md)

Motion Lab to lokalny interfejs diagnostyczny do przeglądania zapisanych przebiegów [macierzy S2](variant-matrix.md) i [S3](development/s3-results.md). Odtwarza próbę i wzorzec obok siebie oraz pokazuje dane pośrednie na kolejnych etapach przetwarzania. Nie uruchamia ponownie modeli ani nie zmienia wyników eksperymentu.

## Otwieranie istniejącego przebiegu

Uruchom z katalogu głównego repozytorium, korzystając z istniejącego środowiska Pythona:

```powershell
.venv/Scripts/python.exe -m motion_bulbulation export-viewer --run-dir data/poc/runs/s2-26 --output-dir data/poc/viewer
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/viewer
```

Otwórz <http://127.0.0.1:8765/>. Serwer musi pozostać uruchomiony; Ctrl+C go zatrzymuje. Jeśli port jest zajęty, użyj `--port 8766`. Eksport jest trwały, więc przy kolejnych sesjach wystarczy `serve-viewer`. Bezpośrednie otwarcie `index.html` nie zapewnia dostępu HTTP potrzebnego do wczytania danych i przewijania filmów.

Pierwszy pełny eksport obejmuje wszystkie 67 porównań, w tym wyniki błędne i niedostępne. Opcja `--case PM_038-r002-c17` pozwala wyeksportować pojedynczy przypadek. W interfejsie wybierz przebieg, przypadek, estymator pozy i model ciała. Widoki DEV i odłożone pozostają osobno oznaczone.

## Przechodzenie przez przypadek

| Etap | Widoczna reprezentacja | Informacja diagnostyczna |
| --- | --- | --- |
| Nagrania | Oryginalne filmy próby i wzorca | Identyfikatory źródeł, numery klatek i czas |
| Punkty 2D | Animowane nakładki szkieletu na obrazie | Współrzędne, dostępność i pewność punktów wejściowych |
| Poza 3D | Obracane szkielety zsynchronizowane z filmem | Natywne osie, jednostki i brakujące obserwacje |
| Biomechanika | Obserwacja i rekonstrukcja we wspólnym układzie modelu | Współrzędne modelu, jednostki, residua i kontrole ograniczeń |
| Dopasowanie | Klikalne wykresy kątów kolan dla B0 lub B1 | Zapisane pary próbek, mapowanie czasu, cechy oryginalnych klatek i braki |
| Wskazówki | Propozycje oraz zaakceptowane i odrzucone korekty | Powody i zapisane wartości przed zmianą, docelowe i po zmianie |

Korzystaj ze wspólnego odtwarzania, prędkości, pętli, przycisków klatek i osi czasu. Przeciągnij szkielet, aby obrócić oba widoki 3D. Kliknięcie korekty przenosi do jej okna oceny. Szarość oznacza obserwacje przed rekonstrukcją, turkus próbę, bursztyn wzorzec, a fiolet zapisany efekt jednej zaakceptowanej korekty. Inspektor udostępnia dane bieżącej klatki, diagnozę i źródłowe pliki JSON z informacją o pochodzeniu.

Adres URL i pamięć przeglądarki zachowują przypadek, etap, czas, estymator, model ciała, zakres, wybraną korektę, reprezentację wykresu i orientację widoku. **Zapisz punkt diagnostyczny** pobiera JSON zawierający adres powrotu oraz dane bieżącej klatki. Adres działa, dopóki zachowany jest odpowiadający mu eksport, a serwer działa pod tym samym adresem.

Przykłady: `PM_038-r002-c17` zawiera zaakceptowane korekty P1 oraz parę zaakceptowanej i odrzuconej korekty dla znormalizowanego P2/K2. `PM_038-r003-c18` pokazuje błąd pokrycia danych porównania P1. Są to przykłady diagnostyczne, nie niezależna ocena jakości.

## Ponowne użycie dla kolejnych przebiegów

```powershell
.venv/Scripts/python.exe -m motion_bulbulation run-matrix --output-dir data/poc/runs/next-run --viewer-dir data/poc/viewer
```

Opcjonalna flaga eksportuje ukończoną macierz do tego samego interfejsu. Można również osobno wyeksportować już ukończony przebieg. **Odśwież przebiegi** wczytuje katalog ponownie. Eksport niezmienionego przebiegu jest powtarzalny; zmiana podsumowania tworzy osobny zapis i zachowuje poprzednie wpisy. Eksporter rozpoznaje kontrakt macierzy S2 oraz wersjonowany kontrakt przebiegu S3.

## Zapis i interpretacja

Eksporter Pythona sprawdza zgodność manifestu i protokołu, sumy kontrolne filmów i artefaktów, pochodzenie pozy i rekonstrukcji, ponownie obliczone cechy oraz dowody ukończonych porównań. Zapisuje przypadki w `runs/`, oryginalne pliki JSON w `evidence/`, a filmy bez duplikowania identycznych źródeł w `media/`. Katalog publikuje na końcu. Wygenerowane pliki pozostają poza Gitem i można je odtwarzać bez ponownej inferencji. Dla jednego katalogu docelowego uruchamiaj jeden eksporter naraz.

Serwer biblioteki standardowej nasłuchuje wyłącznie na `127.0.0.1`, udostępnia dozwolone ścieżki eksportu i obsługuje zakresy bajtów HTTP. Interfejs wykorzystuje HTML, CSS, JavaScript i Canvas bez zewnętrznych bibliotek i usług. `viewer.py` określa kontrakt eksportu, `viewer_server.py` go udostępnia, a `viewer_assets/` realizuje odtwarzanie i inspekcję.

Zegarem odtwarzania jest film próby; wzorzec podąża za zapisanym dopasowaniem. Dla wielu dopasowań do jednej próbki używana jest mediana czasu wzorca oraz interpolacja między próbkami próby. Odtwarzanie dopuszcza małą rozbieżność przed ponowną synchronizacją; do dokładnej inspekcji wartości służą pauza i przechodzenie klatkami. Nakładki korzystają ze znaczników prezentowanych klatek, a gdy przeglądarka ogranicza te powiadomienia, z czasu filmu o stałej liczbie klatek na sekundę. Nagrania próbki mają stałą częstotliwość zadeklarowaną w manifeście. Interpolowane wartości dopasowania są czymś odrębnym od wyświetlanych oryginalnych klatek filmu.

Widoki 3D pokazują szkielety diagnostyczne, nie skalibrowane projekcje kamery. Natywna skala metrowa P1 pozostaje niezweryfikowana. Znormalizowana biomechanika P2 wykorzystuje jednostki uda kalibracyjnego i jest oddzielona od niedostępnej podstawowej rekonstrukcji metrycznej. Braki danych pozostają brakami. Fioletowa korekta pojawia się tylko dla jednej zaakceptowanej propozycji w jej zapisanych klatkach oceny; interfejs nie tworzy całego poprawionego wykonania. Akceptacja przez model nie potwierdza jakości ruchu ani wskazówki.

Weryfikacja obejmuje testy Pythona dotyczące eksportu, pochodzenia, ścieżek i zakresów HTTP, testy JavaScript dotyczące dopasowania, klatek, zakresów i korekt (`node --test tests/viewer.test.cjs`) oraz sprawdzenie w przeglądarce odtwarzania, przewijania, obu estymatorów, obu modeli i wyników niedostępnych lub odrzuconych. W Windows używaj krótkiej ścieżki tymczasowej pytest, np. `--basetemp data/poc/test-viewer`, aby uniknąć błędów długości ścieżek.

## Diagnostyka i prezentacja S3

Migawka S3 może korzystać ze wspólnego katalogu z S2. [Lokalne wyniki i polecenia odtworzenia](development/s3-results.md)

```powershell
.venv/Scripts/python.exe -m motion_bulbulation export-viewer --run-dir data/poc/runs/s3/local-demo --output-dir data/poc/viewer
.venv/Scripts/python.exe -m motion_bulbulation serve-viewer --output-dir data/poc/viewer --port 8769
```

S3 pokazuje oryginalne nagrania, punkty na obrazie, szkielet przestrzenny i zapisane dopasowanie czasowe przed biomechaniką natywną, odchyleniami, propozycjami i wyjaśnieniami. Dla PM_038-r015-c18 wybierz P1/K1 i dopasowanie liniowe, aby obejrzeć wybraną propozycję. DTW pokazuje dostępną ścieżkę bez epizodu kwalifikującego się do korekty. PM_038-r002-c17 pokazuje wstrzymane porównanie DTW.

Podgląd brył wykorzystuje autorskie bryły segmentów przypisane do zapisanych transformacji OpenSim. Można obracać, przesuwać i przybliżać kamerę oraz wybrać staw, aby odczytać parametr i jego dostępność. Sterowanie prezentacją obejmuje widok obok siebie, nakładanie, pełny ekran i zapisany efekt przed i po jednej wybranej propozycji. Zapisane punkty diagnostyczne zachowują czas i ustawienia widoku. Siatka jest odniesieniem wizualnym. Przy braku klatek modelu lub WebGL można nadal korzystać z podglądu diagnostycznego. Zasoby odtwarzania są dostępne lokalnie.

W nowym przykładzie otwórz PM_038-r018-c18 w P1/K1. **Wyjaśnienia** pokazują wybraną wskazówkę obok obu filmów i odsyłacze do dowodów modelu. **Pokaż porównaną chwilę** otwiera zapisane klatki próby i wzorca. **Źródłowe tempo** zachowuje naturalną prędkość obu klipów. **Wspólna faza ruchu** korzysta z zapisanego dopasowania i może zmieniać prędkość wzorca. Scena całego ciała pokazuje dopasowane barki, łokcie, nadgarstki, tułów i stopy tam, gdzie są dane. Ustawienia z częściowym wsparciem i przyjęte założenia mają osobne kolory. [Dopasowanie całego ciała i ocena wyjaśnień](development/s3-results.md#dopasowanie-całego-ciała-i-podgląd)
