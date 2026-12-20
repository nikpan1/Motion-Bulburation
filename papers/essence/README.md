# Biomechanicznie i wyjaśnialnie wspomagana estymacja pozy człowieka z wykorzystaniem wizji komputerowej

## 1. Cel aplikacji

Chcemy stworzyć aplikację, która pomoże użytkownikowi samodzielnie sprawdzić, czy poprawnie wykonuje ćwiczenie i co może poprawić w kolejnym powtórzeniu.

## 2. Jak działa aplikacja

1. Użytkownik wybiera nagranie wzorcowe z biblioteki platformy lub od swojego fizjoterapeuty.
2. Przesyła nagranie, na którym wykonuje to samo ćwiczenie.
3. Aplikacja zestawia odpowiadające sobie fazy ruchu na obu nagraniach i ocenia, które różnice wymagają korekty.

## 3. Co otrzymuje użytkownik

Jeśli ruch wymaga korekty, aplikacja pokazuje odpowiedni moment na nagraniu. Tak jak trener podczas ćwiczeń, prostymi słowami wyjaśnia, **co zmienić, kiedy i dlaczego**.

> **Przykład dla przysiadu z pauzą**
>
> Schodzisz wystarczająco nisko, ale od razu wstajesz. W tym ćwiczeniu ważna jest też pauza. Przy następnym przysiadzie zatrzymaj się na dole na dwie sekundy i dopiero wtedy wstań.

Jeśli nie ma podstaw do korekty, aplikacja o tym informuje. Jeśli nagranie nie pozwala ocenić ruchu, podpowiada, jak je powtórzyć.

[Dane wejściowe, możliwe wyniki analizy i przykład odpowiedzi aplikacji](input-output.md)

[Pięć testów aplikacji z perspektywy użytkownika](test-cases.md)

## 4. Pytanie badawcze

**Jak wykorzystanie modelu biomechanicznego wpływa na trafność i wyjaśnialność wskazówek dotyczących korekty ruchu?**

## 5. Plan porównania

Na tych samych parach nagrań z istniejących zbiorów danych porównamy dwa warianty aplikacji. Oba proponują i uzasadniają korekty. Jeden opiera się na obserwowanych różnicach w ruchu, a drugi dodatkowo uwzględnia zależności między ruchami części ciała i zakresy ruchu stawów.

| Kryterium | Co sprawdzimy? |
| --- | --- |
| Trafność | Czy korekta jest potrzebna i wskazuje właściwą część ciała, fazę ruchu oraz kierunek zmiany? |
| Wyjaśnialność | Czy uzasadnienie wskazuje obserwacje i kryteria, które faktycznie zdecydowały o wyborze korekty? |
