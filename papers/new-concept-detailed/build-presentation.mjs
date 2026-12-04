// Local editable deck. Requires the bundled @oai/artifact-tool runtime.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const root = path.dirname(fileURLToPath(import.meta.url));
const build = path.resolve(root, '../../build/new-concept-detailed/slides');
await fs.mkdir(build, {recursive:true});
const runtime = process.env.CODEX_PRIMARY_RUNTIME_ROOT;
if (!runtime) throw new Error('Set CODEX_PRIMARY_RUNTIME_ROOT to the dependencies directory.');
process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES = path.join(runtime,'node/node_modules');
const {Presentation, PresentationFile, registerPdfFontFace} = await import(pathToFileURL(path.join(runtime,'node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs')).href);
registerPdfFontFace({family:'Arial',style:'normal',weight:400,source:await fs.readFile('C:/Windows/Fonts/arial.ttf')});
registerPdfFontFace({family:'Arial',style:'normal',weight:700,source:await fs.readFile('C:/Windows/Fonts/arialbd.ttf')});
const p = Presentation.create({slideSize:{width:1280,height:720}});
const C = {ink:'#18323F',teal:'#147D80',muted:'#506773',light:'#EDF5F4',white:'#FFFFFF',orange:'#B65B28'};
const FONT = 'Arial';
const notes=[];
function text(s,value,x,y,w,h,size=28,color=C.ink,bold=false) {
  const sh=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
  sh.text=value; sh.text.style={fontFamily:FONT,fontSize:size,color,bold,verticalAlignment:'middle'};
  return sh;
}
function slide(title,note,appendix=false) {
  const s=p.slides.add(); s.background.fill=C.white;
  text(s,appendix?'ANEKS DO DYSKUSJI':'MOTION-BULBULATION',64,28,1000,24,16,C.teal,true);
  text(s,title,64,78,1152,title.includes('\n')?240:112,43,C.ink,true);
  text(s,'Nikodem Panknin. Projekt badań, wyniki do uzupełnienia.',64,670,1050,24,15,C.muted);
  text(s,String(p.slides.items.length).padStart(2,'0'),1155,665,60,34,20,C.teal,true);
  s.speakerNotes.text=note;notes.push({slide:p.slides.items.length,title,note});
  return s;
}
function lines(s,rows,y=220,size=30,gap=94) {
  rows.forEach((v,i)=>text(s,v,80,y+i*gap,1110,gap-12,size));
}
function table(s,values,widths,y=215,h=365,size=25) {
  const t=s.tables.add({rows:values.length,columns:values[0].length,left:64,top:y,width:1152,height:h,values,columnWidths:widths});
  t.borders.assign({fill:'#C8D7DA',width:1});
  for(let r=0;r<values.length;r++) for(let c=0;c<values[0].length;c++) {
    const cell=t.getCell(r,c);cell.fill=r===0?C.ink:(r%2?C.white:C.light);
    cell.text.style={fontFamily:FONT,fontSize:size,color:r===0?C.white:C.ink,bold:r===0};
  }
  return t;
}
function node(s,label,x,y,w=440,h=85) {
  const sh=s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill:C.light,line:{fill:C.teal,width:1.5}});
  sh.text=label;sh.text.style={fontFamily:FONT,fontSize:26,color:C.ink,alignment:'center',verticalAlignment:'middle'};return sh;
}
function edge(s,a,b,from='bottom',to='top',dash=false) {
  s.shapes.connect(a,b,{kind:'straight',fromSide:from,toSide:to,line:{fill:C.teal,width:2,style:dash?'dashed':'solid'},tail:{type:'triangle'}});
}

{
const s=slide('Biomechanicznie i wyjaśnialnie\nwspomagana estymacja pozy człowieka\nz wykorzystaniem wizji komputerowej',
'Czas: 30 s. Przedstaw temat formalny i zaznacz, że celem jest ocena wpływu modelu na korekty ruchu. Obecna prezentacja zawiera plan metod oraz oznaczone miejsca na przyszłe wyniki. Przed obroną uzupełnij nazwisko promotora, datę, ostateczne metody i wyniki.');
text(s,'Porównanie ruchu i uzasadnione korekty ćwiczeń',80,340,1100,85,35,C.teal);
text(s,'Nikodem Panknin\nInformatyka, Collegium Da Vinci',80,475,1050,90,28);
text(s,'Promotor i data obrony: [do uzupełnienia]',80,590,1050,40,22,C.muted);
}
{
const s=slide('Problem oceny ruchu','Czas: 45 s. Rozróżnij cztery pojęcia. Różnica względem jednego wzorca nie oznacza błędu ćwiczenia. Zakresy stawowe nie są oceną obciążeń ani bezpieczeństwa. Źródło kontekstu: Seth et al., 2018, https://doi.org/10.1371/journal.pcbi.1006223. Wnioski o rozdzieleniu kryteriów są założeniem metodologicznym projektu.');
table(s,[['Pojęcie','Pytanie'],['Podobieństwo','Jak bardzo ruch różni się od wzorca?'],['Poprawność zadaniowa','Czy spełnia kryteria ćwiczenia?'],['Zgodność z modelem','Czy spełnia przyjęte ograniczenia?'],['Bezpieczeństwo kliniczne','Nie wynika z samej analizy kinematycznej.']],[340,812],210,395,27);
}
{
const s=slide('Cel i pytanie badawcze','Czas: 50 s. Pytanie przejęto z dokumentu koncepcji autora. Hipotezy są do sprawdzenia, nie stanowią wyników. Omów oddzielny wpływ rekonstrukcji i walidacji.');
text(s,'W jakim stopniu model biomechaniczny wpływa na jakość i wyjaśnialność wskazówek korekcyjnych?',80,215,1110,150,37,C.teal,true);
lines(s,['Ocena trafności zmian względem niezależnych adnotacji.','Oddzielenie wpływu rekonstrukcji od sprawdzania korekt.','Uzasadnienie powiązane z obliczeniami i fazą ruchu.'],400,28,70);
}
{
const s=slide('Wejście i wynik systemu','Czas: 40 s. Jedna kamera w każdym nagraniu, jedna osoba, to samo ćwiczenie. Możliwy wynik to wskazówka, brak potrzeby korekty, niewystarczająca wiarygodność lub błąd. Brak wskazówki nie oznacza automatycznie poprawności.');
const a=node(s,'Nagranie użytkownika',90,215,460),b=node(s,'Nagranie wzorcowe',730,215,460);
const c=node(s,'Analiza ruchu i kandydatów korekty',330,370,620,95);
const d=node(s,'Wskazówka z uzasadnieniem',90,535,460),e=node(s,'Abstencja z podaną przyczyną',730,535,460);
edge(s,a,c);edge(s,b,c);edge(s,c,d);edge(s,c,e);
}
{
const s=slide('Cztery warianty architektury','Czas: 55 s. To warianty projektu, nie ranking uzyskanych wyników. A jest kontrolą. B to kandydat główny. C rozważa się przy problemach rekonstrukcji, D po zapewnieniu danych. Źródła: MotionBERT https://arxiv.org/abs/2210.06551; OpenSim https://doi.org/10.1371/journal.pcbi.1006223; ST-GCN https://arxiv.org/abs/1801.07455.');
table(s,[['Wariant','Zasada','Główne ograniczenie'],['A: geometria','Cechy i reguły różnic','Brak spójnej symulacji'],['B: model i optymalizacja','IK, małe zmiany, FK','Dobór i obserwowalność modelu'],['C: wspólna rekonstrukcja','Obraz i więzy w jednym celu','Niejednoznaczność i koszt'],['D: generator grafowy','Sieć oraz jawny walidator','Dane do uczenia korekt']],[325,385,442],210,395,24);
}
{
const s=slide('Wariant B: proponowany rdzeń','Czas: 70 s. Obie osoby rekonstruowane oddzielnie. Dopasowanie faz następuje po IK; jego kolejność będzie przedmiotem ablacji. Ten sam model definiuje FK korekty. Walidator przelicza ograniczenia niezależnie od statusu optymalizatora. Źródła: https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html; https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html.');
const a=node(s,'Poza 2D/3D i jakość obserwacji',75,215,510),b=node(s,'IK osobno dla obu osób',75,355,510),c=node(s,'DTW i porównanie faz',75,495,510);
const d=node(s,'SLSQP: niewielkie korekty',695,495,510),e=node(s,'FK, walidacja i abstencja',695,355,510),f=node(s,'Wyjaśnienie oraz wizualizacja',695,215,510);
edge(s,a,b);edge(s,b,c);edge(s,c,d,'right','left');edge(s,d,e,'top','bottom');edge(s,e,f,'top','bottom');
}
{
const s=slide('Pomiar i granice obserwacji','Czas: 60 s. Adapter musi rozróżniać COCO i szkielet oczekiwany przez MotionBERT. 17 punktów nie oznacza identycznej semantyki. Dwa końce segmentu nie wyznaczają skręcenia. Źródła: https://docs.ultralytics.com/tasks/pose/; https://github.com/Walter0807/MotionBERT/blob/main/docs/inference.md.');
lines(s,['YOLO26s-pose i MotionBERT: kandydaci do pilotażu.','Jawne mapowanie stawów, jednostek i stron ciała.','Stałe segmenty oraz ograniczona liczba stopni swobody.','Brak wiarygodnego pomiaru oznacza ograniczenie wskazówek.'],220,30,92);
}
{
const s=slide('Wyznaczanie korekty','Czas: 65 s. Wyjaśnij parametr a i bazę B bez omawiania całej matematyki. Minimalizujemy koszt zadania oraz różnicę wzorca, ale karzemy duże i gwałtowne zmiany. Mapa faz pozostaje stała. Wariant zerowy kontroluje, czy w ogóle potrzebna jest zmiana. Jest to proponowana metoda własna.');
text(s,'q′(t) = q(t) + B(t) a',80,215,1110,95,48,C.teal,true);
lines(s,['Mała liczba amplitud w wybranej fazie ruchu.','Poprawa kryterium ćwiczenia przy ograniczeniu zmiany.','Kontrola zakresów, ciągłości i skutków dla innych cech.','Porównanie z kandydatem bez zmiany.'],340,28,70);
}
{
const s=slide('Wyjaśnienie oparte na obliczeniach','Czas: 55 s. To przykład konstrukcji komunikatu, nie rezultat systemu ani zalecenie kliniczne. Wskazówka musi wynikać z zaakceptowanej korekty. Jeżeli nie mamy kierunku grawitacji, nie używamy bezwarunkowo słowa pionowo.');
text(s,'Faza + część ciała + kierunek + uzasadnienie',80,220,1110,70,36,C.teal,true);
text(s,'„W fazie podnoszenia zmniejsz pochylenie tułowia. W symulacji ta zmiana ogranicza wskazaną różnicę bez naruszenia sprawdzanych ograniczeń.”',80,335,1110,160,32);
text(s,'Przykład demonstracyjny. Liczby i klatki pochodzą dopiero z pomiaru.',80,555,1110,65,24,C.orange);
}
{
const s=slide('Dane i protokół badania','Czas: 55 s. Źródło: autorzy REHAB24-6, https://doi.org/10.5281/zenodo.13305826. Dodatkowe etykiety korekt są planowane. Podział obejmuje wszystkie nagrania i kamery jednej osoby. Nie wprowadzamy MoCap osoby testowej do kalibracji analizatora.');
lines(s,['REHAB24-6: 10 osób, 6 ćwiczeń, 1072 powtórzenia.','Zakres początkowy: przysiad i wykrok, jedna kamera na próbę.','LOSO po osobach, osobna walidacja i stały wybór wzorca.','Dodatkowa ocena fazy, kierunku i zasadności korekty.'],220,30,92);
}
{
const s=slide('Eksperyment rozdziela wpływ modułów','Czas: 60 s. A kontra B0 dotyczy rekonstrukcji. B1 i B2 mają tę samą pulę kandydatów, więc różni je walidacja. B3 dodaje generowanie ograniczone. Wszystkie porównania wymagają wspólnych danych i definicji cech. Jest to plan eksperymentalny.');
table(s,[['Próba','Zmiana względem poprzedniej','Co mierzymy'],['A','Geometria bez IK','Punkt odniesienia'],['B0','Rekonstrukcja IK','Wpływ modelu na cechy'],['B1 / B2','Ta sama pula, bez / z walidacją','Wpływ odrzucania korekt'],['B3','Generowanie z ograniczeniami','Wpływ optymalizacji']],[170,565,417],210,390,25);
}
{
const s=slide('Kryteria oceny','Czas: 55 s. Główna ocena korekt jest niezależna od funkcji celu. Wyniki podajemy przy porównywalnym pokryciu. Nie traktujemy liczby klatek jako liczby niezależnych uczestników.');
lines(s,['Jakość: zgodność wskazówki z oceną eksperta.','Pomiar: błąd obserwowalnych kątów i dopasowania faz.','Wyjaśnienie: zgodność z obliczeniami i zrozumiałość.','Użyteczność: pokrycie, zbędne wskazówki i czas działania.'],220,30,92);
}
{
const s=slide('Wyniki porównania metod','Czas: 60 s po uzupełnieniu. Obecnie brak wyników. Zastąp pola rzeczywistymi estymatami i przedziałami ufności liczonymi na poziomie osób. Pokaż jakość przy porównywalnym pokryciu. Nie przedstawiaj spodziewanej przewagi B jako wniosku.');
table(s,[['Metoda','Trafność korekt','Pokrycie','Błąd kątów'],['A','[wynik + CI]','[wynik]','[wynik]'],['B0','[wynik + CI]','[wynik]','[wynik]'],['B2 / B3','[wynik + CI]','[wynik]','[wynik]']],[180,385,260,327],215,300,26);
text(s,'DO UZUPEŁNIENIA PO EKSPERYMENTACH',80,565,1100,60,27,C.orange,true);
}
{
const s=slide('Przykład działania i analiza błędu','Czas: 65 s po uzupełnieniu. Wstaw jeden rzeczywisty klip lub klatki z wynikiem oraz drugi przypadek abstencji albo błędnej wskazówki. Nie zastępuj wyników generowaną ilustracją. Pokaż przypisanie czasu i rzeczywisty rekord korekty.');
text(s,'[Nagranie użytkownika + zaakceptowana korekta]',80,240,1100,90,34,C.teal,true);
text(s,'[Faza, zmieniona cecha, wynik przed i po, tekst wskazówki]',80,360,1100,85,29);
text(s,'[Przypadek abstencji lub błędu i jego przyczyna]',80,505,1100,85,29,C.orange);
}
{
const s=slide('Ograniczenia i interpretacja','Czas: 50 s. Ograniczenia powinny zostać po badaniu uzupełnione o zmierzone tryby awarii. Zgodność z modelem nie potwierdza bezpieczeństwa terapii. Celem jest metoda badawcza oceny korekt.');
lines(s,['Jedna kamera pozostawia niejednoznaczność głębi i rotacji.','Wybrany wzorzec nie definiuje całej klasy poprawnych ruchów.','Mała liczba osób ogranicza siłę uogólnienia wyników.','Model kinematyczny nie ocenia obciążeń ani stanu zdrowia.'],220,30,92);
}
{
const s=slide('Wnioski i wkład pracy','Czas: 40 s po uzupełnieniu. Trzy pola są miejscem na faktyczne wnioski, w tym brak poprawy, jeśli taki będzie wynik. Wkład projektowany to kontrolowany eksperyment i ślad obliczeniowy wskazówek. Przed obroną usuń sformułowania o planie tylko w odniesieniu do wykonanych elementów.');
lines(s,['[Wpływ rekonstrukcji na jakość cech i korekt]','[Wpływ walidacji na trafność oraz pokrycie]','[Odpowiedź na pytanie o wyjaśnialność]'],220,32,105);
text(s,'Wkład planowany: metoda korekty, rejestr uzasadnień, ocena porównawcza.',80,560,1100,65,25,C.teal);
}
{
const s=slide('Wybrane źródła','Aneks. Pełna bibliografia znajduje się w analysis.pdf. Wszystkie adresy zweryfikowano podczas opracowania 27 listopada 2026. OpenCap Monocular jest cytowany jako preprint. Nie porównujemy liczb z różnych benchmarków jako wyniku tej pracy.',true);
table(s,[['Źródło','Rola'],['MotionBERT, ICCV 2023','Estymacja ruchu 3D'],['OpenSim, Seth et al., 2018','Modelowanie i rekonstrukcja'],['OpenCap Monocular, preprint 2026','Powiązane podejście monokularne'],['REHAB24-6, Černek et al., 2024','Dane do oceny'],['ST-GCN, AAAI 2018','Inspiracja rozszerzenia grafowego']],[650,502],205,410,25);
s.speakerNotes.text+='\nhttps://arxiv.org/abs/2210.06551\nhttps://doi.org/10.1371/journal.pcbi.1006223\nhttps://arxiv.org/abs/2603.24733\nhttps://doi.org/10.5281/zenodo.13305826\nhttps://arxiv.org/abs/1801.07455';
}
{
const s=slide('Architektura A: kontrola geometryczna','Aneks. A stosuje wspólny frontend i jakość obserwacji, ale nie wykonuje IK. Reguły zadaniowe są jawne. Nie ukrywać pełnego modelu biomechanicznego w baseline. Zaleta: przejrzystość i niski koszt. Wada: brak spójnej oceny zmian wielu segmentów.',true);
const a=node(s,'Punkty 3D',90,240),b=node(s,'Kąty i cechy',90,390),c=node(s,'DTW i odchylenia',730,390),d=node(s,'Reguła i komunikat',730,240);edge(s,a,b);edge(s,b,c,'right','left');edge(s,c,d,'top','bottom');
text(s,'Kontrola: ile daje model ponad dobre cechy i kontrolę jakości?',80,555,1100,70,29,C.teal);
}
{
const s=slide('Architektura C: wspólna rekonstrukcja','Aneks. C1 zachowuje frontend B, C2 używa WHAM lub GVHMR. Wspólna optymalizacja potrzebuje kotwic skali i orientacji. Źródła: https://arxiv.org/abs/2312.07531; https://arxiv.org/abs/2409.06662; https://arxiv.org/abs/2603.24733. Nie należy nazywać C2 czystą ablacją biomechaniki.',true);
const a=node(s,'Punkty 2D i inicjalizacja 3D',90,220,470),b=node(s,'Model i założenia kamery',720,220,470),c=node(s,'Optymalizacja całej sekwencji',330,385,620),d=node(s,'Dopasowanie faz i korektor',330,535,620);edge(s,a,c);edge(s,b,c);edge(s,c,d);
}
{
const s=slide('Architektura D: sieć z walidatorem','Aneks. ST-GCN jest inspiracją, nie gotowym generatorem korekt. Sieć wymaga nowych wyjść i celu uczenia. Destylacja z B bada głównie przybliżenie lub przyspieszenie nauczyciela. Źródło: https://arxiv.org/abs/1801.07455.',true);
const a=node(s,'Graf dopasowanych ruchów',90,220,470),b=node(s,'ST-GCN i głowica korekty',90,390,470),c=node(s,'FK i jawna walidacja',720,390,470),d=node(s,'Ranking i uzasadnienie',720,220,470);edge(s,a,b);edge(s,b,c,'right','left');edge(s,c,d,'top','bottom');
text(s,'Warunek: dane korekt lub nauczyciel oraz niezależna ocena eksperta.',80,560,1100,65,28,C.orange);
}
{
const s=slide('Algorytmy głównej ścieżki','Aneks. Szczegółowy rejestr 20 metod z wejściem, wyjściem i parametrami znajduje się w algorithms.pdf. Parametry są pilotażowe. Źródła: oficjalna dokumentacja Ultralytics, MotionBERT i SciPy wymieniona w algorithms.pdf.',true);
table(s,[['Etap','Algorytm'],['Pomiar','YOLO26s-pose, adapter, MotionBERT'],['Stabilizacja i fazy','MAD, interpolacja, Savitzky–Golay, DTW'],['Rekonstrukcja','FK, least_squares z funkcją Hubera'],['Korekta','B-splajny, SLSQP, kontrola ograniczeń'],['Wynik','Pareto, abstencja, szablony tekstowe']],[350,802],205,410,25);
}
{
const s=slide('Pytania do dyskusji','Aneks. Odpowiedzi należy po eksperymentach zaktualizować. Uzasadnienie doboru B wynika z możliwości izolowania modułów i braku potrzeby uczenia generatora na niewielkiej liczbie osób.',true);
lines(s,['Dlaczego biomechanika? Jawna kontrola konsekwencji zmiany.','Dlaczego nie sama sieć? Brak gotowych etykiet korekt.','Dlaczego nie sam wzorzec? Różnica nie dowodzi błędu.','Kiedy brak wskazówki? Niepewny pomiar lub brak poprawy.'],220,29,92);
}

await fs.writeFile(path.join(root,'speaker-notes.txt'),notes.map(n=>`${n.slide}. ${n.title}\n${n.note}\n`).join('\n'),'utf8');
await fs.writeFile(path.join(build,'deck.json'),JSON.stringify(p.toProto()));
for(let i=0;i<p.slides.items.length;i++){
  const s=p.slides.items[i];
  const png=await p.export({slide:s,format:'png',scale:1});
  await fs.writeFile(path.join(build,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
  const layout=await s.export({format:'layout'}); await fs.writeFile(path.join(build,`slide-${i+1}.json`),await layout.text());
}
const candidatePath=path.join(build,'candidate.pptx');
await (await PresentationFile.exportPptx(p)).save(candidatePath);
const pdf=await p.export({format:'pdf'});
await fs.writeFile(path.join(root,'defense.pdf'),new Uint8Array(await pdf.arrayBuffer()));
const {finalizeDeck}=await import('./finalize-presentation.mjs');
await finalizeDeck();
console.log('Created 22 editable slides and PDF.');
