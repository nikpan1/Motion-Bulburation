"""Build the vector input/output overview for the thesis concept."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parent
pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
pdfmetrics.registerFont(TTFont("ArialBold", "C:/Windows/Fonts/arialbd.ttf"))
W, H = 480, 360
c = canvas.Canvas(str(ROOT / "images/operation-overview.pdf"), pagesize=(W, H))
c.setTitle("Założenie działania systemu analizy ruchu")
navy, muted, line = "#263249", "#617087", "#CBD2DF"
purple, pale = "#695394", "#F0ECF8"
teal, mint = "#247F83", "#EAF4F3"
coral, rose = "#CE5D64", "#FBEFF1"

def box(x, y, w, h, fill="#FFFFFF", stroke=line, dashed=False):
    c.setFillColor(HexColor(fill)); c.setStrokeColor(HexColor(stroke))
    c.setLineWidth(.8); c.setDash([3, 2] if dashed else [])
    c.roundRect(x, H-y-h, w, h, 6, fill=1, stroke=1)
    c.setDash([])

def text(x, y, value, size=8.5, bold=False, color=navy):
    c.setFillColor(HexColor(color)); c.setFont("ArialBold" if bold else "Arial", size)
    c.drawString(x, H-y-size, value)

def arrow(points, color=muted, dashed=False):
    c.setStrokeColor(HexColor(color)); c.setFillColor(HexColor(color))
    c.setLineWidth(1); c.setDash([3, 2] if dashed else [])
    p=c.beginPath(); p.moveTo(points[0][0], H-points[0][1])
    for x,y in points[1:]: p.lineTo(x,H-y)
    c.drawPath(p); c.setDash([])
    x,y=points[-1]; px,py=points[-2]
    dx,dy=x-px,y-py; length=(dx*dx+dy*dy)**.5; ux,uy=dx/length,dy/length
    p=c.beginPath(); p.moveTo(x,H-y)
    p.lineTo(x-5*ux+2*uy,H-(y-5*uy-2*ux))
    p.lineTo(x-5*ux-2*uy,H-(y-5*uy+2*ux)); p.close()
    c.drawPath(p,fill=1,stroke=0)

def illustration(region, x, y, w, h):
    # Clip the original image inside the PDF without changing the source pixels.
    left, top, right, bottom = region
    scale = min(w / (right-left), h / (bottom-top))
    width, height = (right-left)*scale, (bottom-top)*scale
    x += (w-width)/2
    y += (h-height)/2
    c.saveState()
    clip = c.beginPath(); clip.rect(x, H-y-height, width, height)
    c.clipPath(clip, stroke=0, fill=0)
    c.drawImage(str(ROOT / "images/dzialanie.png"), x-left*scale,
                H-y-(941-top)*scale, width=1672*scale, height=941*scale)
    c.restoreState()

text(0,0,"WARIANT PODSTAWOWY",8,True,navy)
text(280,0,"Linia przerywana: element opcjonalny",8,color=muted)
box(0,24,142,264,stroke=purple)
text(12,36,"DANE WEJŚCIOWE",10,True,purple)
box(10,57,122,105,fill=pale,stroke=purple)
text(18,63,"Nagranie użytkownika",8.5,True)
illustration((132,182,470,499), 16,78,110,79)
box(10,172,122,105,fill=pale,stroke=purple)
text(18,178,"Nagranie wzorcowe",8.5,True)
illustration((117,578,464,852),16,193,110,79)
text(12,280,"To samo ćwiczenie",7,color=muted)

box(164,137,126,78,fill=mint,stroke=teal)
text(177,149,"SYSTEM ANALIZY",9,True,teal)
text(177,162,"RUCHU",9,True,teal)
text(177,182,"Porównanie nagrań",8.2)
text(177,195,"i wyznaczanie korekt",8.2)
arrow([(142,175),(164,175)])
arrow([(290,175),(312,175)])

box(312,24,168,264,stroke=coral)
text(324,36,"DANE WYJŚCIOWE",10,True,coral)
box(322,57,148,105,stroke=coral)
text(332,63,"Proponowane korekty",9,True,coral)
illustration((960,280,1350,540),328,77,136,54)
text(332,134,"Wyprostuj tułów i ogranicz",7.8)
text(332,145,"odchylanie się do tyłu.",7.8)
box(322,172,148,105,stroke=coral)
text(332,178,"Feedback",9,True,coral)
illustration((960,590,1340,815),328,192,136,49)
text(332,244,"Wysuń przednią stopę,",7.8)
text(332,255,"aby zmniejszyć zgięcie kolana.",7.8)
text(324,280,"Ilustracje sposobu prezentacji",7,color=muted)

box(0,310,142,44,stroke=purple,dashed=True)
text(12,317,"Opcjonalnie",8.5,True,purple)
text(12,330,"Tekstowy opis",8)
text(12,341,"poprawnego ruchu",8)
arrow([(71,310),(71,288)],purple,True)
box(312,310,168,44,stroke=coral,dashed=True)
text(324,317,"Opcjonalnie",8.5,True,coral)
text(324,330,"Wizualizacja korekty",8)
text(324,341,"z modelem dyfuzyjnym (MDM)",8)
arrow([(396,288),(396,310)],coral,True)
c.save()
