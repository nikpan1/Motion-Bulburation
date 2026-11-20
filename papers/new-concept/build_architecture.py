"""Build the editable vector architecture figure used by main.tex."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parent
pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
pdfmetrics.registerFont(TTFont("ArialBold", "C:/Windows/Fonts/arialbd.ttf"))
W, H = 480, 650
c = canvas.Canvas(str(ROOT / "images/architecture-revised.pdf"), pagesize=(W, H))
c.setTitle("Architektura systemu analizy i korekcji ruchu")
navy, muted, line = "#263249", "#617087", "#CBD2DF"
purple, pale = "#695394", "#F0ECF8"
teal, mint = "#247F83", "#EAF4F3"
coral, rose = "#CE5D64", "#FBEFF1"

def box(x, y, w, h, fill="#FFFFFF", stroke=line, dash=False):
    c.setFillColor(HexColor(fill)); c.setStrokeColor(HexColor(stroke))
    c.setLineWidth(.7); c.setDash([3, 2] if dash else [])
    c.roundRect(x, H-y-h, w, h, 5, fill=1, stroke=1)
    c.setDash([])

def text(x, y, value, size=8.1, bold=False, color=navy):
    c.setFillColor(HexColor(color)); c.setFont("ArialBold" if bold else "Arial", size)
    c.drawString(x, H-y-size, value)

def variant_box(x, y, w, h, variant):
    extended = variant == "B"
    box(x, y, w, h, fill=pale if extended else "#F6F7FA",
        stroke=purple if extended else line, dash=extended)

def lines(x, y, values, size=8.1, color=navy, leading=11):
    for i, value in enumerate(values): text(x, y+i*leading, value, size, color=color)

def heading(x, y, number, title, color=navy):
    c.setFillColor(HexColor(color)); c.circle(x+15, H-y-15, 9, fill=1, stroke=0)
    c.setFillColor(HexColor("#FFFFFF")); c.setFont("ArialBold", 9)
    c.drawCentredString(x+15, H-y-18, str(number))
    text(x+30, y+9, title, 9.3, True, color)

def arrow(points, color=muted, dashed=False):
    c.setStrokeColor(HexColor(color)); c.setFillColor(HexColor(color))
    c.setLineWidth(.9); c.setDash([2, 2] if dashed else [])
    p=c.beginPath(); p.moveTo(points[0][0], H-points[0][1])
    for x,y in points[1:]: p.lineTo(x,H-y)
    c.drawPath(p); c.setDash([])
    x,y=points[-1]; px,py=points[-2]
    dx,dy=x-px,y-py; length=(dx*dx+dy*dy)**.5; ux,uy=dx/length,dy/length
    p=c.beginPath(); p.moveTo(x,H-y)
    p.lineTo(x-5*ux+2*uy,H-(y-5*uy-2*ux))
    p.lineTo(x-5*ux-2*uy,H-(y-5*uy+2*ux)); p.close()
    c.drawPath(p,fill=1,stroke=0)

text(0,1,"A  PODSTAWOWY",7.2,True)
text(105,1,"B  ROZSZERZONY",7.2,True,purple)
text(220,1,"Opcjonalnie",7.2,True,coral)
text(330,1,"Wspólny model ciała + IK",7.2,True,teal)

box(0,25,142,94,stroke=purple); heading(0,25,1,"Wejście",purple)
box(9,55,124,17,fill="#F6F7FA"); text(16,59,"Nagranie wzorcowe",8.1,True)
box(9,77,124,17,fill="#F6F7FA"); text(16,81,"Nagranie użytkownika",8.1,True)
text(9,98,"Opcjonalnie:",7.5,True,coral)
text(9,108,"opis poprawnego ruchu",7.5,color=coral)
box(154,25,300,94,stroke=purple); heading(154,25,2,"Estymacja pozy ciała 2D + 3D",purple)
box(166,57,276,18,fill="#F6F7FA"); text(180,61,"YOLO26 Pose: wspólny detektor punktów 2D",8,True)
arrow([(229,75),(229,83)]); arrow([(376,75),(376,83)],purple,True)
variant_box(166,83,126,24,"A"); text(177,90,"A  MotionBERT",8.3,True)
variant_box(304,83,138,24,"B"); text(315,90,"B  PoseMamba-L",8.3,True,purple)
arrow([(142,72),(154,72)])
arrow([(304,119),(304,126),(109,126),(109,133)])

box(0,133,218,66); heading(0,133,3,"Stabilizacja odczytów")
lines(12,165,["Oczyszczenie i wygładzenie odczytów", "z zachowaniem rzeczywistego ruchu"],7.8)
box(230,133,224,66); heading(230,133,4,"Dopasowanie ruchu")
variant_box(242,163,94,20,"A"); text(252,168,"A  DTW",8.2,True)
variant_box(346,163,96,20,"B"); text(356,168,"B  soft-DTW",8.2,True,purple)
text(242,187,"Wynik: mapa czasu użytkownik / wzorzec",7.6,color=muted)
arrow([(218,170),(230,170)])
arrow([(342,199),(342,213)])

box(0,213,454,64,fill=mint,stroke=teal); heading(0,213,5,"Rekonstrukcja biomechaniczna",teal)
text(329,223,"Wspólny model ciała + IK",7.7,True,teal)
variant_box(12,245,205,23,"A"); text(22,251,"A  OpenSim Inverse Kinematics",8.1,True)
variant_box(231,245,211,23,"B"); text(241,251,"B  Własny solver IK",8.1,True,purple)
arrow([(227,277),(227,291)])

box(0,291,454,124); heading(0,291,6,"Silnik korekcyjny")
text(271,302,"Generowanie kandydatów korekt",8,color=muted)
box(12,323,430,21,fill="#F6F7FA"); text(25,329,"Różnice trajektorii, kątów i konfiguracji w dopasowanych fazach",8.1,True)
arrow([(115,344),(115,354)]); arrow([(338,344),(338,354)],purple,True)
variant_box(12,354,205,50,"A")
text(22,360,"A  RÓŻNICE + IK + OPTYMALIZACJA",7.5,True)
lines(22,375,["Próbne zmiany stawów i ich amplitud", "Ocena efektu w modelu ciała"],7.8)
variant_box(231,354,211,50,"B")
text(241,360,"B  GRAPH BUILDER → ST-GNN",7.5,True,purple)
lines(241,375,["Predykcja zmian z grafu ruchu", "Możliwe dopracowanie optymalizatorem"],7.7)
arrow([(115,415),(115,429)]); arrow([(338,415),(338,429)],purple,True)

box(0,429,454,42,fill=mint,stroke=teal); heading(0,429,7,"Walidacja biomechaniczna",teal)
text(30,454,"Zakresy stawowe, zależności modelu i ciągłość zmiany",8)
text(337,439,"Model i IK z kroku 5",7.7,True,teal)
arrow([(454,240),(472,240),(472,450),(454,450)],teal,True)
c.saveState(); c.translate(467,H-410); c.rotate(90)
c.setFont("ArialBold",7); c.setFillColor(HexColor(teal)); c.drawString(0,0,"TEN SAM MODEL I SOLVER"); c.restoreState()
arrow([(227,471),(227,483)])
box(0,483,454,34); heading(0,483,8,"Re-ranking i ocena korekt")
text(262,495,"Efekt • wielkość zmiany • płynność",7.9)
arrow([(227,517),(227,529)])
box(0,529,454,40,fill=rose,stroke=coral); heading(0,529,9,"Wybór informacji i feedback",coral)
text(30,554,"Najważniejsze zmiany: część ciała, faza, kierunek i uzasadnienie",8)
arrow([(115,569),(115,584)],coral,True); arrow([(338,569),(338,584)],coral,True)
box(0,584,218,57,stroke=coral,dash=True); heading(0,584,10,"Wizualizacja MDM",coral)
text(12,613,"Opcjonalnie:",7.6,True,coral)
text(12,625,"animacja zgodna z wybraną korektą",7.6)
box(230,584,224,57,stroke=coral,dash=True); heading(230,584,11,"Redakcja przez LLM",coral)
text(242,613,"Opcjonalnie:",7.6,True,coral)
text(242,625,"przystępne brzmienie wskazówek",7.6)
c.save()
