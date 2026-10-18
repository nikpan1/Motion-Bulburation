# Personalizacja ruchu — demonstrator

Uruchomienie dołączonego kodu z katalogu danej koncepcji (Python 3.12):

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r demo/requirements.txt
python demo/demo.py --seed 20261018
```

W Windows aktywacja: `.venv\Scripts\activate`. Instalacja zależności wymaga dostępu do repozytorium pakietów; samo demo po instalacji działa offline, bez GPU i kont. [Kod](demo.py) zapisuje `demo/wyniki/metryki.json`, `dane.npz`, `eksperyment.svg` i `eksperyment.png`. [Log wykonanego uruchomienia](uruchomienie.txt) dokumentuje faktyczne wykonanie w Pythonie 3.12.14. Piny użyte w pakiecie: NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8.

Pełny system ma dodatkowo zapisywać `run_id`, hash konfiguracji, commit kodu, hash checkpointu, wersję danych, podział osób, FPS, jednostki, układ współrzędnych oraz błędy każdego etapu. Są to wymagania docelowe, a nie funkcje już zaimplementowane w demonstratorze.

## Ograniczenie

To eksperyment syntetyczny centralnego mechanizmu; nie pełny pipeline RGB. Wyniki opisano w [raporcie](../raport/raport.md).
