# Koncepcja Motion-Bulbulation

[English](../en/concept.md)

Motion-Bulbulation analizuje sposób wykonania ćwiczenia i podpowiada ćwiczącemu, jakie zmiany może wypróbować. Porównuje ruch z nagraniem wzorcowym i wykorzystuje model biomechaniczny do interpretowania trajektorii punktów jako ruchu stawów i segmentów ciała. W S3 interpretacja wspiera wyznaczanie korekt, wyjaśnianie ich skutków w modelu i sprawdzanie ograniczeń stawów. [Wyniki S3](development/s3-results.md)

## Co dostarcza użytkownik

- Nagranie własnego wykonania z co najmniej jednym pełnym powtórzeniem.
- Nagranie pokazujące zamierzony sposób wykonania tego samego ćwiczenia, na przykład demonstrację instruktora.

Na obu nagraniach przez całe powtórzenie powinny być widoczne części ciała zaangażowane w ćwiczenie. Ćwiczący mogą mieć różne proporcje ciała i poruszać się w różnym tempie.

## Co robi system

1. Sprawdza, czy oba nagrania pokazują wystarczająco dużo ruchu, by je porównać.
2. Szacuje ruch ciała na każdym nagraniu i porównuje odpowiadające sobie fazy ćwiczenia, na przykład schodzenie w dół i wstawanie w przysiadzie.
3. Interpretuje ruch przez parametry biomechaniczne mające podstawy do oceny i porównuje je w dopasowanych czasowo momentach, uwzględniając różnice proporcji ciała.
4. Wykorzystuje parametry i zależności modelu do proponowania zmian względem zamierzonego wykonania oraz oceny ich przewidywanych skutków.
5. Sprawdza propozycje względem ograniczeń modelu i nadaje priorytet tym, które najlepiej uzasadniają dostępne obserwacje; sama różnica względem wzorca nie dowodzi błędu ćwiczenia.

## Co otrzymuje użytkownik

System zwraca krótką listę sugestii uporządkowanych według ważności. Każda wskazuje fazę ruchu i część ciała, opisuje zaobserwowaną różnicę oraz wyjaśnia, co zmienić i dlaczego. Wizualne porównanie wyróżnia odpowiedni moment i część ciała na obu nagraniach.

Jeśli dany wariant przysiadu wymaga określonej głębokości, a ćwiczący zaczyna wstawać za wcześnie, system może wskazać ten moment i zasugerować zejście nieco niżej przed rozpoczęciem wstawania, o ile korekta mieści się w zakresach ruchu stawów przyjętych w modelu.

Jeśli porównanie nie daje podstaw do korekty, system informuje o tym użytkownika. Jeśli nagranie zawiera za mało informacji do wiarygodnego porównania, system wskazuje, czego brakuje, i podpowiada, jak powtórzyć nagranie.

## Scenariusz dla trenera i ćwiczącego

Trener mógłby przesyłać nagrania wzorcowe i przydzielać ćwiczenia poszczególnym osobom. Ćwiczący mogliby nagrywać własne wykonanie i otrzymywać wskazówki między sesjami z trenerem. Jeśli na kolejnych nagraniach powtarzałby się wyraźny problem z wykonaniem, platforma mogłaby powiadomić trenera, aby mógł go sprawdzić.

Zobacz [problem badawczy](problem.md), w którym opisano proponowane badanie, oraz [proces tworzenia projektu](development/README.md).

[Możliwe rozszerzenia poza MVP](future-extensions.md) opisują dwa późniejsze kierunki: wskazówki trenera dołączone do nagrania wzorcowego i generowane animacje korekt w postaci stickmana.
