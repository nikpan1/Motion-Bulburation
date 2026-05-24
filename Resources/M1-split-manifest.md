---
title: "M1 — specyfikacja podziału uczestników"
date: "2026-10-03"
dataset: "Fit3D TRAIN — kandydat"
status: "SPECIFICATION_ONLY_NOT_MATERIALIZED"
participant_ids_verified: false
---

# Manifest podziału — specyfikacja, nie gotowy wykaz plików

Rzeczywistych ID i ścieżek nie odczytano. Poniższe sloty **nie są identyfikatorami Fit3D**. Nie traktować dokumentu jako zamrożonego splitu eksperymentalnego.

## Procedura do wykonania po otrzymaniu danych

1. Zapisać wersję i hash inwentarza. Potwierdzić 8 różnych osób dostępnego TRAIN oraz ich sekwencje przysiadu.
2. Kwalifikować sekwencje według obecności danych i jakości referencji z [audytu](M1-data-feasibility.md), bez oglądania wyników estymatora.
3. Posortować ID osób rosnąco i przetasować listę przez NumPy Generator(PCG64), seed=20261003; zapisać także wersję NumPy i wynikową kolejność. Reguła ustalona przed odczytem wyników.
4. Pierwsze cztery osoby → development; następna → calibration-weight; następna → calibration-output; ostatnie dwie → test.
5. Wszystkie kamery, powtórzenia i ćwiczenia danej osoby należą do tego samego podzbioru. Żadne nakładające się okna nie mogą przekraczać granic.
6. Opublikować jawny manifest ID, sekwencji i kamer dopiero po sprawdzeniu licencji. Zatwierdzić jego hash przed strojeniem. ID nie muszą być udostępniane publicznie, jeśli warunki tego zabraniają.

| Slot | Funkcja | Dozwolone użycie referencji | Status rzeczywistych ID |
|---|---|---|---|
| DEV-1…DEV-4 | Strojenie metod, parametrów solvera i cech niepewności | Tak; wewnętrzna walidacja rozłączna po osobach | Nieustalone |
| CAL-W-1 | Dopasowanie finalnego mapowania sygnałów na błąd surowej pozy | Tak; tylko ustalona wcześniej procedura kalibracji wag | Nieustalone |
| CAL-O-1 | Kalibracja niepewności wyników po zamrożonej korekcie | Tak; bez zmiany rekonstrukcji | Nieustalone |
| TEST-1…TEST-2 | Końcowa ocena | Tylko liczenie z góry ustalonych wyników | Nieustalone |

**Dwie role kalibracji są celowo rozdzielone.** Mapowanie confidence na wagę zmienia rekonstrukcję; przedziały wyniku trzeba kalibrować na innym uczestniku. Parametry algorytmu kalibracji wybiera się na development, symulując obie role w walidacji wewnętrznej.

Mała liczba osób kalibracji i testu wyklucza mocne wnioski populacyjne oraz deklarację rozkładowo niezależnego pokrycia. Wyniki należy traktować jako badanie pilotażowe. Raportować każdą osobę osobno; liczba klatek nie zwiększa liczby niezależnych osób.

## Szablon rekordu każdej sekwencji

```text
dataset_release, subject_id, split, sequence_id, exercise_label,
camera_id, video_path, reference_path, camera_path,
sha256_video, sha256_reference, sha256_camera,
fps_video, reference_rate, time_transform, unit, coordinate_system,
joint_mapping_version, valid_reference_fraction, deviation_label_source,
eligibility_reason, license_record
```

## Gdy rzeczywiste dane nie spełnią założeń

Jeśli nie ma 8 kwalifikujących się osób, nie przenosić arbitralnie sekwencji między podzbiorami. Zarejestrować zmianę protokołu przed analizą wyników. Alternatywa z większym wykorzystaniem danych: zagnieżdżona walidacja leave-one-participant-out z osobnymi rolami kalibracji wewnątrz każdego zewnętrznego foldu. To nowa wersja protokołu, a nie dodatkowy test po niekorzystnym wyniku.

OpenCap wymaga odrębnego inwentarza i manifestu. Jeśli zostanie tylko walidacją zewnętrzną, jego referencji nie używać do wyboru wag. Nie mieszać obu zbiorów w jedną średnią bez osobnego raportowania.

