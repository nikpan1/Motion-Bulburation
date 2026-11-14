# Wspólny rekord ruchu

[English](../en/movement-record.md)

`MovementRecord` w `src/motion_bulbulation/movement.py` sprawdza i serializuje trajektorię niezależnie od jej adaptera. Przy tworzeniu przyjmuje:

| Pole | Kontrakt |
| --- | --- |
| `positions` | Tablica liczb zmiennoprzecinkowych `[T,J,2]` lub `[T,J,3]`; co najmniej jedna klatka i staw. |
| `joint_names` | J unikalnych niepustych nazw; `joint_index(name)` znajduje indeks nazwy. |
| `timestamps_s`, `frame_indices` | T skończonych nieujemnych czasów w sekundach i T nieujemnych liczb całkowitych, oba szeregi ściśle rosnące; oryginalne indeksy mogą mieć luki. |
| `valid` | Maska logiczna `[T,J]`; ważne punkty muszą być skończone. Nieważne mogą zachować skończone współrzędne lub NaN. Nieskończoność jest odrzucana. |
| `source` | `kind`, niepuste `id` i niepusty obiekt JSON `provenance`. Preferowane rodzaje: `video_estimate`, `reference`, `model_reconstruction`, `synthetic`. |
| `coordinate_frame` | Nazwany układ oraz jawne opisy `axes` i `origin`. Nazwy: `mediapipe_world`, `image`, `camera`, `opensim_ground`, `dataset_native`, `synthetic`. |
| `units` | `m`, `cm`, `mm`, `px`, `normalized` lub `dataset_native`; współrzędne obrazu wymagają pikseli lub jednostek znormalizowanych. |
| `confidence` | Opcjonalne wartości `[T,J]` z obowiązkowym `confidence_meaning`; zachowują natywne znaczenie bez zrównywania ocen różnych estymatorów. |
| `metadata`, `extras` | Obiekty JSON ze skończonymi wartościami dla niepewności, mapowań i pól natywnych, takich jak czwarty składnik referencji. |

Nierozstrzygnięte współrzędne `dataset_native` wymagają jednostek `dataset_native`, niepustego `metadata.uncertainty` i `metadata.metric_ready: false`. Nie są metrami. Rekordy świata MediaPipe mogą używać `m`, początku w miednicy i jawnego opisu nieskalibrowanych osi w metadanych; nie oznacza to kalibracji laboratoryjnej.

Adaptery powinny udostępniać wspólne stawy jako `left_hip`, `left_knee`, `left_ankle`, `right_hip`, `right_knee`, `right_ankle`, `left_shoulder`, `right_shoulder`, zachowując natywne etykiety i mapowanie w pochodzeniu danych. Schemat dopuszcza dowolne unikalne nazwy. Obraz 2D i świat 3D należy przechowywać w osobnych rekordach; nie wolno łączyć znormalizowanego XY obrazu z jego względnym Z do euklidesowych cech ruchu.

Zapis i odczyt: `record.save(path)` / `MovementRecord.load(path)` albo `to_dict()` / `from_dict()`. NaN staje się JSON `null` i wraca jako NaN z zachowaniem maski; zapis zabrania niestandardowych literałów NaN. Serializacja ponownie sprawdza modyfikowalne tablice. Akceptowane są także aliasy źródeł `video_pose`, `reference_trajectory` i `biomechanical_reconstruction`.

`.venv/Scripts/python.exe -m pytest -q` przechodzi wszystkie 40 testów, obejmujących zapis i odczyt, tożsamość źródła, brakujące wartości, niepewność natywną, wymiary, chronologię i niepoprawne metadane.
