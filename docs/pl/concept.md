# Koncepcja Motion-Bulbulation

[English](../en/concept.md)

Motion-Bulbulation analizuje sposób wykonania ćwiczenia i podpowiada ćwiczącemu, jakie zmiany może wypróbować. Porównuje ruch z nagraniem wzorcowym tego samego ćwiczenia i korzysta z modelu biomechanicznego, aby sprawdzić, czy proponowane korekty mieszczą się w zakresach ruchu stawów.

## Co dostarcza użytkownik

- Nagranie własnego wykonania z co najmniej jednym pełnym powtórzeniem.
- Nagranie pokazujące zamierzony sposób wykonania tego samego ćwiczenia, na przykład demonstrację instruktora.

Na obu nagraniach przez całe powtórzenie powinny być widoczne części ciała zaangażowane w ćwiczenie. Ćwiczący mogą mieć różne proporcje ciała i poruszać się w różnym tempie.

## Co robi system

1. Sprawdza, czy oba nagrania pokazują wystarczająco dużo ruchu, by je porównać.
2. Szacuje ruch ciała na każdym nagraniu i porównuje odpowiadające sobie fazy ćwiczenia, na przykład schodzenie w dół i wstawanie w przysiadzie.
3. Wskazuje różnice, które mogą uzasadniać korektę, uwzględniając tempo i proporcje ciała. Różnica uzasadnia sugestię, gdy ma znaczenie dla zamierzonego sposobu wykonania ćwiczenia.
4. Sprawdza proponowane korekty względem zakresów ruchu stawów w modelu biomechanicznym i nadaje najwyższy priorytet tym, które najlepiej uzasadniają dostępne obserwacje.

## Co otrzymuje użytkownik

System zwraca krótką listę sugestii uporządkowanych według ważności. Każda wskazuje fazę ruchu i część ciała, opisuje zaobserwowaną różnicę oraz wyjaśnia, co zmienić i dlaczego. Wizualne porównanie wyróżnia odpowiedni moment i część ciała na obu nagraniach.

Jeśli dany wariant przysiadu wymaga określonej głębokości, a ćwiczący zaczyna wstawać za wcześnie, system może wskazać ten moment i zasugerować zejście nieco niżej przed rozpoczęciem wstawania, o ile korekta mieści się w zakresach ruchu stawów przyjętych w modelu.

Jeśli porównanie nie daje podstaw do korekty, system informuje o tym użytkownika. Jeśli nagranie zawiera za mało informacji do wiarygodnego porównania, system wskazuje, czego brakuje, i podpowiada, jak powtórzyć nagranie.

## Scenariusz dla trenera i ćwiczącego

Trener mógłby przesyłać nagrania wzorcowe i przydzielać ćwiczenia poszczególnym osobom. Ćwiczący mogliby nagrywać własne wykonanie i otrzymywać wskazówki między sesjami z trenerem. Jeśli na kolejnych nagraniach powtarzałby się wyraźny problem z wykonaniem, platforma mogłaby powiadomić trenera, aby mógł go sprawdzić.

Zobacz [problem badawczy](problem.md), w którym opisano proponowane badanie, oraz [proces tworzenia projektu](development/README.md).

[Możliwe rozszerzenia poza MVP](future-extensions.md) opisują dwa późniejsze kierunki: wskazówki trenera dołączone do nagrania wzorcowego i generowane animacje korekt w postaci stickmana.
