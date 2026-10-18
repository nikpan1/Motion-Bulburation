# 08. EvidenceCoach — komunikat, którego uzasadnienie można sprawdzić

**Proponowany temat:** „Wierne modelowi i ugruntowane w obrazie wyjaśnienia porównania ćwiczeń z użyciem uczonego wąskiego gardła pojęciowego”.

**Istota pomysłu:** model nie zaczyna od generowania swobodnej porady. Najpierw tworzy sprawdzalny zapis: *co różni oba ruchy, gdzie to widać, z jaką pewnością i jak wpływa to na ocenę*. Dopiero z tego zapisu powstaje komunikat dla użytkownika.

> Status: propozycja pracy z działającym syntetycznym modelem pojęciowym. Demonstrator uczy liniowe mapowanie sygnału na pojęcia i ocenę; nie zawiera gotowego estymatora RGB ani modelu językowego. To kierunek rekomendowany przy priorytecie wyjaśnialności i oceny jakości feedbacku.

## 1. Kontekst i problem

Model językowy może napisać wiarygodnie brzmiącą uwagę nawet wtedy, gdy kolano jest zasłonięte albo oba wykonania prawie się nie różnią. Zgodność stylistyczna komentarza z opisami trenerów nie dowodzi, że model wykorzystał właściwe klatki. Użytkownik potrzebuje informacji związanej z jego konkretnym ruchem, a nie ogólnej instrukcji dla rozpoznanej klasy ćwiczenia.

ExpertAF, TechCoach i EFA już badają opisowy feedback [S06, S10, S11]. Dlatego temat „LLM ocenia technikę ćwiczenia” byłby zbyt ogólny. Tutaj pytanie brzmi: **czy każde zdanie można powiązać z mierzalnym dowodem, a jego wpływ na ocenę odtworzyć przez interwencję?**

## 2. Cel pracy

Zbudować model porównawczy, w którym decyzja przechodzi przez niewielki zestaw uczonych, nazwanych pojęć ruchowych, a wypowiedź jest ograniczona do treści popartych dowodami. Przykładowe pojęcia to względny przebieg amplitudy, synchronizacja regionów, rytm lokalny i ruch współtowarzyszący. Są wspólne dla wielu ćwiczeń; nie stanowią listy reguł dla przysiadu czy wykroku.

**H1:** pojęciowy tor oceny ograniczy liczbę zdań bez pokrycia w nagraniu względem bezpośredniego modelu wideo–tekst. **H2:** interwencja w wskazane pojęcie spowoduje zmianę oceny zgodną z deklarowanym wpływem, także dla nowego ćwiczenia. **H3:** ograniczenie języka do dowodów nie zredukuje nadmiernie użyteczności informacji zwrotnej.

Główna miara to odsetek merytorycznych twierdzeń, które niezależni oceniający potrafią potwierdzić w wskazanych fragmentach. Obok niej mierzy się kompletność: model milczący o wszystkim nie może wygrać wyłącznie dzięki braku błędnych zdań.

## 3. Motywacja

W zdalnym treningu błędna uwaga może odebrać zaufanie do całego systemu. Dla fizjoterapeuty użyteczniejszy od płynnego akapitu jest krótki komunikat, który można zaakceptować, poprawić lub odrzucić na podstawie filmu. Wyjaśnialny model umożliwia też debugowanie: wiadomo, czy problem powstał w rekonstrukcji pozy, rozpoznaniu różnicy, ocenie jej znaczenia czy formułowaniu zdania.

Praca ma potencjał metodologiczny wykraczający poza konkretny sport. Tworzy sposób kontroli tekstowych wyjaśnień, które mają być wierne obliczeniom i obserwacji, a nie jedynie przekonujące. Wartością jest również odpowiedź „różnica widoczna, znaczenie nieustalone”.

## 4. Zakres pracy

Wejściem jest nagranie referencyjne i wykonanie użytkownika; model może dodatkowo otrzymać krótką intencję trenera. MVP ocenia zakończone powtórzenia. Zakres pojęć powinien wynosić około 6–10, z możliwością abstencji „poza słownikiem”. Pojęcia są przypisane do regionów i faz, a nie tylko do całego filmu.

Nazwy i definicje pojęć wymagają pracy ekspertów. Generyczność nie oznacza, że sieć bez nadzoru odkryje znaczenie pojęcia „poprawny ruch”. To znaczenie trzeba sprawdzić na przykładach, kontrprzykładach i różnych ćwiczeniach. Nadzór może mieć postać par porównawczych oraz opisów, ale nie będzie tabelą progów kątowych dla każdej klasy.

Wersja magisterska może generować język za pomocą kontrolowanych szablonów realizujących dowody. Szablon zdania nie jest regułą oceny ćwiczenia. Model językowy jest opcjonalnym sposobem sformułowania komunikatu i osobną ablacją, nie warunkiem istnienia wyjaśnienia.

## 5. Zastosowana metoda

Po dopasowaniu faz encoder pary wyznacza wektor pojęć z lokalizacją i niepewnością. Model oceny korzysta wyłącznie z tych pojęć albo jawnie raportuje dodatkowy residual. W MVP preferowana jest wersja bez niejawnego obejścia wąskiego gardła. Idea interwencji pojęciowych ma podstawę w Concept Bottleneck Models [S09], ale sposób interwencji wymaga osobnej kontroli [S18].

Uczenie obejmuje stratę jakości pojęć, stratę zgodności oceny z ekspertami i regularizację lokalizacji. Położenie dowodu jest nadzorowane na podzbiorze ręcznie opisanych par. Ogólne ograniczenia biomechaniczne wspierają jakość pozy, a maska widoczności blokuje wnioskowanie o nieobserwowalnej rotacji. Brak zmiany obrazu nie zawsze oznacza brak zmiany w 3D.

Każde twierdzenie powstaje ze struktury:

```json
{
  "claim_type": "observed_difference",
  "concept": "inter_region_timing",
  "reference_interval_s": [1.4, 2.1],
  "user_interval_s": [1.8, 2.7],
  "body_regions": ["trunk", "upper_limbs"],
  "evidence_ids": ["pair_17"],
  "meaning_status": "requires_expert_context"
}
```

To przykład kontraktu docelowego, nie wynik obserwacji rzeczywistej osoby. Generator może parafrazować treść, lecz walidator odrzuca dodane diagnozy, nieobserwowane szczegóły lub kierunek korekty nieobecny w dowodach.

Test wierności ma trzy poziomy. Po pierwsze, ekspert sprawdza nazwę pojęcia i wskazane klatki. Po drugie, podmiana pojęcia sprawdza rzeczywisty wpływ na ocenę. Po trzecie, edycja odpowiadającego fragmentu sygnału sprawdza, czy zmiana pojęcia jest osiągalna na wejściu. Te poziomy nie są równoważne: idealna interwencja w wektorze może nie odpowiadać żadnemu realistycznemu ruchowi.

Kontrole obejmują zamianę etykiet pojęć, randomizację wag, usuwanie dowodów i podmianę referencji. W testach typu sanity check atrakcyjna mapa uwagi nie jest wystarczającym dowodem działania wyjaśnienia [S20]. Nie trzeba ujawniać swobodnej narracji „rozumowania” modelu; potrzebny jest audytowalny zapis obserwacji i obliczonych zależności.

## 6. Materiał lub obiekt badań

Fit3D służy do rekonstrukcji i porównania ruchów [S12]. Materiały ExpertAF i EFA są istotnymi punktami odniesienia dla sposobu adnotacji i generowania feedbacku [S06, S11]; nie należy utożsamiać automatycznie wygenerowanego opisu z oceną niezależnego specjalisty. Fitness-AQA może uzupełnić etykiety formy, ale obejmuje niewielką liczbę ćwiczeń [S16].

Plan: 300–500 par krótkich wykonań, z czego 150 otrzymuje szczegółowe adnotacje regionu, czasu, pojęcia i znaczenia. Dwie osoby oceniają co najmniej 100 wspólnych par, a rozbieżności są zachowane jako informacja o niejednoznaczności. Wydzielony test 100 par zawiera również brak błędu, zasłonięcia i zmianę perspektywy. Liczebności są planem budżetu anotacji, nie stanem zbioru.

Podziały według osób, sesji i rodzin ćwiczeń są konieczne. Językowa parafraza opisu testowego nie może trafić do treningu. Ten sam bazowy film, nawet z inną adnotacją, należy do tej samej części zbioru. Adnotatorzy testowi nie powinni widzieć przewidywań modelu przed wydaniem oceny.

## 7. Najważniejsze wyniki

{{DEMO_RESULTS}}

**Planowane rezultaty:** słownik pojęć z przykładami i granicami znaczenia, model, format dowodów, benchmark wierności oraz porównanie feedbacku kontrolowanego i swobodnego. Docelowe kryterium: względny spadek niepopartych twierdzeń o 30% przy pokryciu co najmniej 70% przypadków, w których eksperci zgodnie uznali uwagę za potrzebną. Są to progi decyzji projektowej, wymagające doprecyzowania przed testem.

Ocena tekstu nie powinna ograniczać się do BLEU, CIDEr czy podobieństwa embeddingów. Potrzebne są trafność twierdzeń, kompletność, poprawność wskazania fragmentu i koszt weryfikacji przez trenera. Oddzielnie mierzy się zrozumiałość w języku polskim, jeśli materiał uczący jest anglojęzyczny.

## 8. Wniosek lub wkład pracy

Wkładem może być wyjaśnienie, którego treść, lokalizacja i wpływ na ocenę są testowane oddzielnie. To pozwoli ustalić, czy model faktycznie porównuje wykonania, czy jedynie produkuje typową poradę. Wynik negatywny — na przykład ujawnienie przecieku informacji przez pojęcia — również ma wartość naukową, jeśli zostanie wykazany właściwym eksperymentem.

## 9. Wizja implementowalnego pipeline i architektury

![Architektura oparta na dowodach i pojęciach.](../wizualizacje/pipeline.svg)

| Etap | Kontrakt | Artefakt do kontroli |
|---|---|---|
| Obserwacja | MP4 → poza i maska | klatki, jednostki, widoczność |
| Porównanie | dwie pozy → sparowane tokeny | fazy i alternatywne dopasowania |
| Pojęcia | tokeny → wartości, regiony, przedziały | `concepts.json`, wersja słownika |
| Ocena | pojęcia → znaczenie różnic | jawny wkład pojęć, abstencja |
| Dowody | pojęcia i interwencje → lista twierdzeń | identyfikatory fragmentów i pomiar wpływu |
| Wypowiedź | lista twierdzeń → polski komunikat | tekst i kontrola pokrycia każdego zdania |

Projektowany stos: PyTorch, FastAPI, walidacja schematów JSON i klient WWW z porównywarką klipów. Polecenie docelowe: `feedback --reference ref.mp4 --execution user.mp4 --mode grounded`. Każda wersja feedbacku wiąże się z hashem modelu, słownika i nagrań. Usunięcie dowodu powinno unieważnić powiązane zdanie; model nie może korzystać z pozostawionego w cache starego komentarza.

{{RUN_INSTRUCTIONS}}

## 10. Eksperymenty, ryzyka i plan wykonania

Baseline'y: opis samego ćwiczenia, bezpośredni model wideo–tekst, ocena na reprezentacji bez pojęć, pojęcia z kontrolowanym tekstem i pojęcia z LLM. Wszystkie warianty otrzymują tę samą referencję i wykonanie. Rzetelne porównanie rozdziela wpływ większego modelu językowego od wpływu architektury wyjaśnienia.

Największym ryzykiem jest pozorna interpretowalność: sieć nazywa wymiar „rytm”, ale koduje w nim trudność ćwiczenia lub tożsamość osoby. Testuje się to przez sondy, kontrprzykłady, zamianę referencji i interwencje. Przy zbyt małej liczbie danych zakres można zawęzić do czterech dobrze opisanych pojęć, zachowując test na nieznanych ćwiczeniach.

Plan 20 tygodni: 1–3 słownik i protokół; 4–7 anotacja i baseline; 8–11 model pojęciowy; 12–15 interwencje i porównania; 16–18 pilotaż; 19–20 opis. Jedna karta 16–24 GB wystarczy do małego encodera lub adaptera; w wariancie z zamrożonymi cechami wiele eksperymentów działa na CPU. Osobny koszt stanowi czas dwóch ekspertów, orientacyjnie 20–40 godzin łącznie, do zweryfikowania pilotażem anotacji.

{{FIGURE_DEMO}}

{{BIBLIOGRAPHY}}

## 12. Przykładowe zastosowanie produkcyjne — EvidenceCoach Review

**Aplikacja:** panel fizjoterapeuty lub trenera, który pokazuje krótkie podsumowanie serii i dowód przy każdej uwadze. Użytkownik widzi prosty komunikat, a specjalista może rozwinąć go do konkretnych klatek, porównania z wzorcem oraz informacji „znaczenie wymaga potwierdzenia”. Korekta specjalisty dotyczy pojęcia lub dowodu, więc może później wspierać uczenie modelu.

Pierwszy produkt powinien działać jako pomoc w przeglądaniu nagrań. Backend rozdziela usługę analizy ruchu, magazyn dowodów i warstwę językową; zmiana modelu językowego nie zmienia automatycznie pomiaru ruchu. Każde zdanie ma identyfikator źródła i możliwość zgłoszenia błędu. Retencja filmów i kontrola dostępu wynikają z umowy z użytkownikiem, a nie z domyślnego bezterminowego gromadzenia materiału.

Kluczowe miary to liczba niepotwierdzonych uwag na 100 sesji, czas ich weryfikacji oraz zgodność użytkownika i trenera co do znaczenia komunikatu. Wdrożenie komercyjne wymaga praw do danych i modeli, odrębnych od licencji badawczych [S13, S16]. Przewagą produktu byłaby możliwość odpowiedzi na pytanie „skąd ten wniosek?” bez zasłaniania się samą oceną modelu.
