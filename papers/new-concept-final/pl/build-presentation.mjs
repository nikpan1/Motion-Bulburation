// Edytowalna prezentacja. Wymaga środowiska @oai/artifact-tool.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const root = path.dirname(fileURLToPath(import.meta.url));
const build = path.resolve(root, '../../../build', path.basename(path.dirname(root))+'-pl', 'slides');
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
  text(s,appendix?'ANEKS DO DYSKUSJI':'MOTION-BULBULATION / PRACA MAGISTERSKA',64,28,1000,24,16,C.teal,true);
  text(s,title,64,78,1152,title.includes('\n')?240:112,43,C.ink,true);
  text(s,'Nikodem Panknin | Projekt metody i badań',64,670,1050,24,15,C.muted);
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
'30 s. Formalny temat pracy. Omawiana metoda i protokół są projektem. Nie przedstawiamy nieuzyskanych wyników. Przed właściwą obroną wymagane są wyniki, nazwisko promotora i data.');
text(s,'Porównanie ruchu i uzasadnione korekty',80,350,1100,75,35,C.teal);
text(s,'Nikodem Panknin\nInformatyka, Collegium Da Vinci',80,475,1050,90,28);
text(s,'Promotor i data obrony: [do uzupełnienia]',80,590,1050,40,22,C.muted);
}
{
const s=slide('Działanie systemu','45 s. Wzorzec przyjmujemy jako poprawny. Oba nagrania pokazują to samo ćwiczenie. Opis jest opcjonalny, a jego brak nie blokuje analizy. Wynik może także zawierać powód braku zalecenia.');
const a=node(s,'Nagranie użytkownika',75,210,510), b=node(s,'Poprawne nagranie wzorcowe',695,210,510);
const c=node(s,'Porównanie i wybór niewielkiej korekty',330,365,620,90);
const d=node(s,'Co zmienić, kiedy i dlaczego',75,530,510), e=node(s,'Pokazanie zmiany lub powód abstencji',695,530,510);
edge(s,a,c);edge(s,b,c);edge(s,c,d);edge(s,c,e);
text(s,'Opcjonalny opis: priorytety i dopuszczalne różnice.',80,625,1100,34,23,C.muted);
}
{
const s=slide('Problem korekty ruchu','45 s. Podobieństwo do wzorca jest głównym celem. Trzeba oddzielić tempo, proporcje ciała i błędy pomiaru od różnic wymagających wskazówki. Kinematyka nie określa klinicznego bezpieczeństwa.');
lines(s,['Różnica względem wzorca wymaga interpretacji.','Zmiana jednego stawu wpływa na położenie innych segmentów.','Wskazówka musi mieć oparcie w obserwacji i obliczeniach.','Niepewna analiza powinna zakończyć się podaniem ograniczenia.'],215,29,92);
}
{
const s=slide('Pytanie badawcze','45 s. Hipoteza dotyczy jakości korekt przy porównywalnym pokryciu. Poprawy nie zakładamy. Częścią badania są także przypadki, w których model pogarsza decyzję.');
text(s,'W jakim stopniu jawny model biomechaniczny wpływa na jakość i wyjaśnialność wskazówek korekcyjnych?',80,225,1110,180,38,C.teal,true);
text(s,'Porównanie: geometria oraz rekonstrukcja i korekta wspomagane modelem.',80,450,1110,100,30);
text(s,'Jakość wskazówki ocenia niezależny ekspert.',80,565,1110,55,28,C.muted);
}
{
const s=slide('Najbliższe prace naukowe','60 s. Nie deklarujemy pierwszego systemu wskazówek ani pierwszej rekonstrukcji monokularnej. Źródła: AIFit https://fit3d.imar.ro/ ; Zhao et al. https://arxiv.org/abs/2208.03257 ; ExpertAF https://vision.cs.utexas.edu/projects/ExpertAF/ ; OpenCap Monocular https://arxiv.org/abs/2603.24733 .');
table(s,[['Praca','Znaczenie dla projektu'],['AIFit, 2021','Porównanie ze wzorcem i interpretowalne wskazówki.'],['Zhao i in., 2022','Uczona korekta sekwencji pozy 3D.'],['ExpertAF, 2025','Komentarz ekspercki i demonstracja wizualna.'],['OpenCap Monocular, 2026','Monokularna rekonstrukcja biomechaniczna; preprint.']],[370,782],210,390,26);
}
{
const s=slide('Architektura główna','70 s. Jeden wspólny pomiar i wymienne moduły. Blok modelowy można wyłączyć. Opis jest kontekstem analizy, a dyfuzja osobnym sposobem prezentacji. Szczegóły i osiem diagramów znajdują się w architecture.pdf i diagrams.pdf.');
const a=node(s,'2D → 3D i kontrola jakości',75,215,510),b=node(s,'Cechy i wspólna mapa faz',75,350,510),c=node(s,'Geometria lub rekonstrukcja IK',75,485,510);
const d=node(s,'Generowanie korekt',695,485,510),e=node(s,'Sprawdzenie i wybór',695,350,510),f=node(s,'Uzasadnienie i wizualizacja',695,215,510);
edge(s,a,b);edge(s,b,c);edge(s,c,d,'right','left');edge(s,d,e,'top','bottom');edge(s,e,f,'top','bottom');
text(s,'Opis wejściowy i wizualizacja dyfuzyjna: niezależne opcje.',80,602,1100,40,25,C.muted);
}
{
const s=slide('Pomiar i dopasowanie faz','60 s. YOLO26s-pose i MotionBERT to wybory do pilotażu. Adapter musi zachować semantykę stawów. W podstawowych porównaniach zamrażamy wspólną ścieżkę DTW. Źródła: https://docs.ultralytics.com/tasks/pose/ ; https://arxiv.org/abs/2210.06551 ; https://proceedings.mlr.press/v70/cuturi17a.html .');
const a=node(s,'YOLO: adapter i obsługa luk 2D',75,230,510),b=node(s,'MotionBERT: trajektorie 3D',695,230,510),c=node(s,'Kontrola i filtracja trajektorii 3D',695,420,510),d=node(s,'Cechy geometryczne i ograniczone DTW',75,420,510);
edge(s,a,b,'right','left');edge(s,b,c);edge(s,c,d,'left','right');
text(s,'Zachowane maski braków, jednostki, strony ciała i znaczniki czasu.',80,565,1100,60,28,C.muted);
}
{
const s=slide('Opcjonalny opis ćwiczenia','45 s. To przykład specyfikacji, nie wynik eksperymentu. Początkowo formularz, później parser językowy z walidacją. Opis nie tworzy pomiarów ani arbitralnych anatomicznych granic.');
text(s,'„Naśladuj głębokość. Tempo może być inne. Priorytet: dolna faza”.',80,205,1100,90,30,C.teal);
table(s,[['Fragment opisu','Wpływ na analizę'],['Głębokość','Wybór obsługiwanych cech i celu odniesienia.'],['Inne tempo','Osobna polityka czasu i dopasowania faz.'],['Dolna faza','Większa waga wskazanego fragmentu ruchu.']],[330,822],325,275,26);
}
{
const s=slide('Rola modelu biomechanicznego','60 s. W rdzeniu ograniczony model kinematyczny. Liczbowe zakresy są granicami inżynierskimi, a nie potwierdzonymi limitami anatomicznymi. Profile płaskie wymagają kontroli ruchu poza płaszczyzną. Obserwowany ruch i proponowana zmiana są odrębnymi obiektami. Nie wymuszamy poprawnego ćwiczenia podczas rekonstrukcji. Źródło: https://doi.org/10.1371/journal.pcbi.1006223 .');
lines(s,['MVP: przysiad i odwodzenie prawego ramienia.','IK dopasowuje model; FK oblicza skutki zmiany.','Profile płaskie w 3D, stałe segmenty i jawne zakresy.','Duży błąd dopasowania ogranicza zakres wskazówek.'],215,30,92);
}
{
const s=slide('Wyznaczanie niewielkiej korekty','65 s. Zmiana q plus B a: B to gładka baza czasowa, a to amplitudy. Minimalizujemy koszt zmiany przy wymaganym spadku różnicy wzorca. SLSQP nie gwarantuje globalnego minimum. Źródło solvera: https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html .');
text(s,"q'(t) = q(t) + B(t) a",80,210,1100,90,45,C.teal,true);
lines(s,['Lokalny fragment ruchu i niewielka grupa współrzędnych.','Najmniejszy koszt zmiany spełniającej próg poprawy.','SLSQP, ograniczenia i ponowne przeliczenie przez FK.','Wariant bez zmiany pozostaje punktem odniesienia.'],330,28,72);
}
{
const s=slide('Uzasadnienie wskazówki','45 s. Przykład ma charakter ilustracyjny. Rzeczywisty tekst powstanie z wyliczonych wartości i zakresu wiarygodności. Rejestr przechowuje także wpływ na pozostałe cechy.');
text(s,'PRZYKŁAD ILUSTRACYJNY',80,210,1100,35,20,C.teal,true);
text(s,'„W dolnej fazie zwiększ zakres zgięcia kolan, aby zbliżyć się do wzorca”.',80,270,1100,120,36);
lines(s,['Dowód: dopasowane klatki i utrzymująca się różnica.','Zmiana: wyliczona trajektoria oraz jej skutki dla innych cech.','Warunek: dostateczny pomiar i akceptowalny wynik sprawdzeń.'],430,27,66);
}
{
const s=slide('Porównania wpływu biomechaniki','70 s. G0 kontra O1 to wpływ całego modelowego rozwiązania. R1 zmienia rekonstrukcję użytkownika. Liczbowe cechy wzorca i ścieżka DTW są identyczne w każdej gałęzi. V1 obejmuje realizację i selekcję, więc nie jest czystym włączeniem jednego walidatora.');
table(s,[['Wariant','Rekonstrukcja','Korekta'],['G0','Brak IK','Geometryczny cel i wspólna reguła wskazówki.'],['R1','IK','Cechy użytkownika po IK; wzorzec bez zmian.'],['V1','IK','Realizacja celów R1 i selekcja w modelu.'],['O1','IK','Optymalizacja lokalnej trajektorii i sprawdzenie.']],[180,245,727],210,385,25);
}
{
const s=slide('Dane i niezależna ocena','55 s. Dane z opisu autorów REHAB24-6. 120 to proponowany pilotaż adnotacji, nie liczba już ocenionych próbek. MVP obejmuje 2 z 6 ćwiczeń. Rekrutacja ekspertów i koszt adnotacji pozostają do potwierdzenia. Źródła: https://doi.org/10.5281/zenodo.13305826 ; https://www.muni.cz/en/research/publications/2562137 .');
table(s,[['Element','Plan badania'],['REHAB24-6','10 osób, 6 ćwiczeń, 1072 powtórzenia.'],['Podział','Rozdzielenie uczestników i wszystkich ich ujęć.'],['Wzorzec','Poprawne nagranie z części rozwojowej.'],['Adnotacje','120 powtórzeń Ex1/Ex6; dwóch oceniających.']],[350,802],215,380,27);
}
{
const s=slide('Miary jakości','50 s. Własna funkcja celu i zgodność z ograniczeniami nie są niezależnym dowodem jakości. Główny punkt porównania: 25% wspólnego pokrycia, jeżeli osiągalny u wszystkich uczestników. Brak zalecenia nie jest sukcesem. Zero wskazówek daje nieokreśloną trafność, a nie 100%. Podajemy liczby poprawnych i błędnych wskazówek na wszystkie kwalifikujące się próby.');
table(s,[['Pytanie','Miara'],['Czy wskazówka jest zasadna?','Ocena eksperta przy porównywalnym pokryciu.'],['Jak często system odpowiada?','Pokrycie i powody braku wskazówki.'],['Czy uzasadnienie jest wierne?','Zgodność tekstu i obrazu z obliczeniami.'],['Jaki jest koszt?','Czas etapów, pamięć i awarie solvera.']],[540,612],210,390,27);
}
{
const s=slide('MVP i rozwój produktu','50 s. Etap produktu jest niezależny od włączenia biomechaniki. Obie wersje zachowują porównywalne warianty badawcze. Wersja rozszerzona nie wymaga automatycznie uczenia każdej sieci.');
table(s,[['Obszar','MVP','Rozszerzenie'],['Wejście','Nagrania i formularz','Opis swobodnym językiem.'],['Korekta','Gotowe modele i solver','Opcjonalny uczony generator.'],['Obraz','Szkielet i dokładna zmiana','Opcjonalny model dyfuzyjny.'],['Obsługa','Analiza offline','Kontrola nagrania i obsługa zadań.']],[240,440,472],210,390,25);
}
{
const s=slide('Opcjonalna wizualizacja dyfuzyjna','45 s. Model dyfuzyjny jest modułem prezentacji po decyzji. Nie wystarcza przekazać samej instrukcji tekstowej. Potrzebna jest adaptacja do zatwierdzonej trajektorii i kontrola zgodności. Źródła: https://arxiv.org/abs/2209.14916 ; https://arxiv.org/abs/2408.00712 .');
const a=node(s,'Zatwierdzona trajektoria i maska zmian',75,230,510),b=node(s,'Adaptacja MDM / MotionFix',695,230,510),c=node(s,'Kontrola zgodności z korektą',695,420,510),d=node(s,'Animacja albo widok deterministyczny',75,420,510);
edge(s,a,b,'right','left');edge(s,b,c);edge(s,c,d,'left','right');
text(s,'Wygenerowany obraz nie zmienia wybranego zalecenia.',80,565,1100,60,29,C.teal);
}
{
const s=slide('Wyniki porównania','60 s po uzyskaniu wyników. Obecnie brak danych empirycznych. Uzupełnić rzeczywistymi wartościami, liczebnościami i przedziałami niepewności. Nie wolno zamienić hipotez w wyniki.');
table(s,[['Wariant','Trafność ekspercka','Pokrycie','Czas analizy'],['G0','Do pomiaru','Do pomiaru','Do pomiaru'],['R1','Do pomiaru','Do pomiaru','Do pomiaru'],['V1','Do pomiaru','Do pomiaru','Do pomiaru'],['O1','Do pomiaru','Do pomiaru','Do pomiaru']],[200,370,280,302],210,355,25);
text(s,'Brak przeprowadzonych eksperymentów. Tabela określa plan raportowania.',80,590,1100,45,24,C.muted);
}
{
const s=slide('Demonstracja i przypadki graniczne','45 s. Przed obroną wstawić prawdziwy fragment demonstracji i jeden przypadek niepowodzenia. Poniższe zachowania są wymaganiami do sprawdzenia, nie zaobserwowanymi wynikami.');
table(s,[['Sytuacja testowa','Oczekiwana reakcja'],['Wiarygodna, istotna różnica','Uzasadniona korekta i pokazanie zmiany.'],['Brak istotnej różnicy','Brak zbędnego zalecenia.'],['Zasłonięte kluczowe stawy','Informacja o niewystarczających danych.'],['Brak wykonalnej korekty','Jawny status i przyczyna.']],[520,632],210,390,26);
}
{
const s=slide('Ograniczenia badania','45 s. Rozróżnić symulację korekty i poprawę rzeczywistego wykonania. Eksperyment użytkowy wymaga osobnego badania.');
lines(s,['Jedna kamera pozostawia niejednoznaczności 3D.','Model MVP pomija ruch poza wybraną płaszczyzną.','Mała liczba osób ogranicza wnioski o generalizacji.','Zgodność kinematyczna nie dowodzi bezpieczeństwa klinicznego.'],215,29,92);
}
{
const s=slide('Wkład pracy i wnioski','45 s po eksperymentach. Wkład planowany: metoda korekty, rejestr dowodów i kontrolowane porównanie. Ostateczne wnioski muszą wynikać z wyników oraz przypadków niepowodzenia.');
lines(s,['Planowany wkład: metoda wyboru niewielkiej korekty.','Wyjaśnienie powiązane z mierzalnymi skutkami zmiany.','Ocena oddzielająca rekonstrukcję, selekcję i generowanie.'],220,30,95);
text(s,'Wniosek empiryczny: [do uzupełnienia po badaniach]',80,545,1100,75,31,C.teal,true);
}
{
const s=slide('Algorytmy poszczególnych etapów','Aneks. Rejestr algorytmów zawiera architecture.pdf. Parametry pilotażowe wymagają walidacji. Źródła: https://docs.ultralytics.com/tasks/pose/ ; https://github.com/Walter0807/MotionBERT ; https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html .',true);
table(s,[['Etap','Metody'],['Obserwacja','YOLO26s-pose, adapter, MotionBERT.'],['Sygnał i fazy','MAD, interpolacja, Savitzky-Golay, DTW.'],['Model','Mediany długości, FK i ograniczone IK.'],['Korekta','B-splajny, SLSQP, sprawdzenia ograniczeń.'],['Wynik','Pareto, analiza stabilności, szablony, renderer.']],[350,802],205,405,25);
}
{
const s=slide('Alternatywne moduły','Aneks. Są to warunkowe rozszerzenia. Nie rekomendujemy ich jedynie na podstawie większej złożoności. Źródła: https://arxiv.org/abs/2312.07531 ; https://arxiv.org/abs/2409.06662 ; https://arxiv.org/abs/1801.07455 .',true);
table(s,[['Alternatywa','Warunek wdrożenia'],['Optymalizacja całej sekwencji','Niespójna rekonstrukcja ogranicza jakość korekt.'],['WHAM / GVHMR','Potrzebna i możliwa jest ocena układu świata.'],['Uczony generator grafowy','Dostępne są cele korekt i niezależna ocena.'],['OpenSim IK','Określono model, markery i aktywne współrzędne.']],[470,682],210,390,25);
}
{
const s=slide('Wybrane źródła','Aneks. Pełne 27 pozycji znajdują się w references.pdf i sources.json. Źródła: https://arxiv.org/abs/2210.06551 ; https://fit3d.imar.ro/ ; https://arxiv.org/abs/2208.03257 ; https://vision.cs.utexas.edu/projects/ExpertAF/ ; https://arxiv.org/abs/2603.24733 ; https://arxiv.org/abs/2408.00712 .',true);
table(s,[['Publikacja','Rola'],['MotionBERT, ICCV 2023','Estymacja sekwencji pozy 3D.'],['AIFit, CVPR 2021','Interpretowalne porównanie ze wzorcem.'],['Zhao i in., ACCV 2022','Uczone korekty ruchu.'],['ExpertAF, CVPR 2025','Komentarz i demonstracja.'],['OpenCap Monocular, 2026','Rekonstrukcja biomechaniczna; preprint.']],[570,582],205,415,25);
}
{
const s=slide('Status i następne dowody','Aneks. Ten slajd pomaga odróżnić gotową koncepcję od wyników implementacji. Nie deklarujemy gotowego produktu ani zweryfikowanego modelu.',true);
table(s,[['Ustalono w projekcie','Wymaga weryfikacji'],['Kontrakty i warianty porównań','Zgodność szkieletów i jakość cech.'],['Opcjonalne wejście i wyjście','Wpływ opisu i wierność generowanej animacji.'],['Cel korekty i rejestr dowodów','Stabilność solvera i trafność wskazówek.'],['Plan oceny i podział danych','Adnotacje, wyniki i niepewność efektu.']],[575,577],210,390,26);
}

await fs.writeFile(path.join(root,'speaker-notes.txt'),notes.map(n=>`${n.slide}. ${n.title}\n${n.note}\n`).join('\n'),'utf8');
await fs.writeFile(path.join(build,'deck.json'),JSON.stringify(p.toProto()));
for(let i=0;i<p.slides.items.length;i++){
  const s=p.slides.items[i];
  const png=await p.export({slide:s,format:'png',scale:1});
  await fs.writeFile(path.join(build,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
  const layout=await s.export({format:'layout'});
  await fs.writeFile(path.join(build,`slide-${i+1}.json`),await layout.text());
}
await (await PresentationFile.exportPptx(p)).save(path.join(build,'candidate.pptx'));
const pdf=await p.export({format:'pdf'});
await fs.writeFile(path.join(root,'defense.pdf'),new Uint8Array(await pdf.arrayBuffer()));
const {finalizeDeck}=await import('./finalize-presentation.mjs');
await finalizeDeck();
console.log('Created 24 editable slides and PDF.');

