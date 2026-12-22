# Punkt wyjścia do pracy magisterskiej

**Biomechanicznie i wyjaśnialnie wspomagana estymacja pozy człowieka z wykorzystaniem wizji komputerowej**

*Biomechanically Informed and Explainable Human Pose Estimation Using Computer Vision*

## 1. Cel i podstawowy zakres pracy

Osoba ćwicząca ma do dyspozycji nagranie poprawnego wykonania ćwiczenia i film z własnej próby. Widzi, że jej ruch wygląda inaczej, ale może mieć trudność z ustaleniem, co warto poprawić. **Celem pracy jest opracowanie metody, która na podstawie tych dwóch nagrań zaproponuje konkretną zmianę w wykonaniu ćwiczenia i wyjaśni ją w oparciu o biomechanikę ruchu.**

Nagranie wzorcowe przyjmujemy za poprawny pokaz wybranego wariantu ćwiczenia. Na nagraniu użytkownika chcemy możliwie wiernie odtworzyć jego ruch, łącznie z ewentualnymi błędami. Estymacja pozy człowieka pozwala porównać ułożenie i ruch części ciała w odpowiadających sobie momentach obu wykonań.

Wzorzec wyznacza cel porównania. Różnice w proporcjach ciała, ustawieniu kamery czy tempie mogą jednak sprawić, że dwa poprawne wykonania będą wyglądać inaczej. Dlatego szukamy **niewielkiej zmiany, która przybliży ruch użytkownika do wzorca pod względem cech istotnych dla ćwiczenia, zachowując poprawne elementy wykonania**.

### Rola biomechaniki

Zmiana ustawienia jednej części ciała może wpłynąć na ruch pozostałych. Na przykład przy ocenie głębokości przysiadu warto rozpatrywać łącznie zgięcie kolan i bioder oraz pochylenie tułowia.

Wiedza o budowie ciała, zakresach ruchu stawów i zależnościach między nimi ma pomóc wybrać korektę i przewidzieć jej skutki. Chcemy sprawdzić, czy proponowana zmiana jest możliwa przy przyjętych założeniach i czy poprawa jednej cechy nie pogorszy innej. Zakres pracy obejmuje ruch i ułożenie części ciała. Ocena obciążeń stawów i indywidualnego bezpieczeństwa ćwiczenia pozostaje poza tym zakresem.

## 2. Co otrzymuje osoba ćwicząca

Wskazówka powinna prostym językiem odpowiadać na trzy pytania.

- **Co zmienić?** Której części ciała dotyczy korekta i w jakim kierunku zmienić ruch? Wielkość zmiany podajemy tylko wtedy, gdy można ją wiarygodnie oszacować.
- **Kiedy?** W którym momencie ćwiczenia pojawia się istotna różnica? Pokazujemy odpowiadające sobie fragmenty obu nagrań.
- **Dlaczego?** Co zaobserwowaliśmy, jak wiąże się to z celem ćwiczenia i jaki efekt powinna przynieść proponowana zmiana?

Wyjaśnienie musi być zgodne z tym, co faktycznie zadecydowało o wyborze wskazówki. Powinno dać się odtworzyć, które fragmenty nagrań porównano, co zmierzono i jakie skutki zmiany przewidziano. Na wizualizacji trzeba wyraźnie odróżnić ruch zarejestrowany od proponowanego.

### Przykład przysiadu

Załóżmy, że celem jest osiągnięcie głębokości pokazanej we wzorcu przy zachowaniu podobnego pochylenia tułowia. W dolnej fazie przysiadu użytkownik ma biodra wyżej i kolana mniej zgięte niż osoba na nagraniu wzorcowym. Pochylenie tułowia już odpowiada założeniom ćwiczenia.

Przed sformułowaniem wskazówki trzeba sprawdzić, czy większe zgięcie kolan i bioder pozwoli zejść niżej bez dodatkowego pochylenia tułowia. Jeśli przewidywany efekt spełnia oba warunki, użytkownik mógłby otrzymać taką wskazówkę.

> Pod koniec schodzenia Twoje biodra zatrzymują się nieco wyżej niż na pokazie. Przy kolejnym powtórzeniu spróbuj w tej fazie trochę bardziej ugiąć kolana i biodra. Dzięki temu możesz zejść niżej, zachowując obecne pochylenie tułowia.

To przykład dla konkretnego celu ćwiczenia. Sama różnica głębokości nie przesądza o potrzebie korekty.

### Kiedy nie ma wskazówki

| Sytuacja | Co należy przekazać użytkownikowi |
| --- | --- |
| Ruch udało się ocenić i mieści się w przyjętych granicach. | W ocenionym zakresie nie ma podstaw do zmiany. |
| Na nagraniu brakuje istotnego fragmentu lub pomiar jest zbyt niepewny. | Czego nie da się ocenić i jak można poprawić nagranie. |
| Widać istotną różnicę, ale żadna z rozważanych zmian nie spełnia kryteriów. | Jaką różnicę zaobserwowano i dlaczego nie można uzasadnić konkretnej korekty. |

Awarię techniczną zgłaszamy osobno. Nie wyciągamy z niej wniosków o wykonaniu ćwiczenia.

## 3. Proponowany kierunek badań

### Pytanie badawcze

W jakim stopniu wykorzystanie jawnego modelu biomechanicznego człowieka wpływa na jakość i wyjaśnialność wskazówek dotyczących korekty ruchu?

### Hipoteza robocza

Przy porównywalnym odsetku powtórzeń, dla których wydano wskazówkę, niezależni eksperci częściej uznają za trafne wskazówki opracowane z uwzględnieniem modelu biomechanicznego.

**Planowany wkład własny** obejmuje opracowanie sposobu wyboru i uzasadniania korekty oraz sprawdzenie, w jakich sytuacjach uwzględnienie biomechaniki pomaga, pozostaje bez wpływu lub pogarsza wynik.

### Sposób oceny

Proponowane porównanie obejmuje te same pary nagrań i te same kryteria wykonania ćwiczenia. W jednym przypadku podstawą wskazówki są mierzalne różnice w ruchu, w drugim dodatkowo uwzględniamy zależności i ograniczenia opisane w modelu biomechanicznym. Oceniający otrzymują zalecenia i uzasadnienia w tej samej formie, bez informacji o sposobie ich wyznaczenia.

| Co oceniamy | Jak to sprawdzimy |
| --- | --- |
| Trafność | Czy według niezależnego eksperta zmiana jest potrzebna i dotyczy właściwej części ciała, fazy oraz kierunku ruchu? |
| Wierność wyjaśnienia | Czy tekst i wizualizacja odpowiadają obserwacjom i obliczeniom, które przesądziły o wyborze zmiany? |
| Zrozumiałość | Czy odbiorca potrafi wskazać, co ma zrobić, kiedy i z jakiego powodu? |
| Częstość udzielania wskazówek | Dla ilu powtórzeń powstała wskazówka, jak często była zbędna i dlaczego w innych przypadkach jej zabrakło? |

Nawet jeśli symulacja pokazuje ruch bliższy wzorcowi i zgodny z ograniczeniami modelu, trafność zalecenia wciąż wymaga niezależnej oceny. **Sprawdzenie, czy użytkownik rzeczywiście poprawił wykonanie po otrzymaniu wskazówki, wymagałoby osobnego badania kolejnych prób.**

## 4. Proponowany sposób pracy

1. **Opisać przypadek przed wyborem metody.** Dla wybranego ćwiczenia ustalić cel, dopuszczalne różnice, przykład uzasadnionej korekty oraz przypadek, w którym wskazówka byłaby zbędna.
2. **Sprawdzić podstawy w literaturze i danych.** Przy każdej kluczowej pracy zapisać, co wykazano i jak to oceniono. Na próbce nagrań sprawdzić widoczność potrzebnych części ciała i dostępność niezależnej oceny.
3. **Przed eksperymentem ustalić zasady porównania.** Do końcowej oceny wybrać nagrania osób, których ruchu nie analizowaliśmy podczas opracowywania metody. Zapisać, co zmieniamy, co pozostaje wspólne i jaki wynik podważyłby hipotezę.
4. **Dokumentować decyzje i wyniki.** Po każdym etapie zapisać decyzję, podstawę, ograniczenia i następny krok. Zachować przykłady udanych i nietrafionych wskazówek oraz warunki potrzebne do odtworzenia wyników.
5. **Pisać równolegle z badaniami.** We wprowadzeniu przedstawić problem użytkownika, pytanie badawcze, hipotezę i wkład własny. Pokazać, w których rozdziałach znajdzie się odpowiedź na pytanie. Wnioski oprzeć na wynikach, w tym na przypadkach niepowodzenia.

### Zakres pierwszej próby

Pierwszą próbę można przeprowadzić na dwóch wcześniej zarejestrowanych filmach z nieruchomej kamery. Na każdym z nich jedna osoba wykonuje ćwiczenie w miejscu. Opcjonalny opis mógłby doprecyzować, które cechy ruchu mają największe znaczenie. Do rozpoczęcia analizy wystarczą oba nagrania.

Do ustalenia pozostają wybór ćwiczeń i danych, szczegółowe kryteria oceny, udział ekspertów oraz metody i architektura rozwiązania.

---

Podstawą opracowania jest wersja `new-concept-updated`, w szczególności [opis projektu](../motion-bulbulation/papers/new-concept-updated/pl/overview.pdf), [sformułowanie problemu](../motion-bulbulation/papers/new-concept-updated/pl/problem-statement.pdf) i [plan oceny](../motion-bulbulation/papers/new-concept-updated/pl/evaluation.pdf).
