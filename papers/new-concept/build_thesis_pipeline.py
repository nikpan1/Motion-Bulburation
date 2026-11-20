"""Render the linear thesis experiment workflow as a vector PDF."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
ROOT=Path(__file__).resolve().parent
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBold','C:/Windows/Fonts/arialbd.ttf'))
W,H=480,470
c=canvas.Canvas(str(ROOT/'images/thesis-pipeline.pdf'),pagesize=(W,H))
c.setTitle('Plan badań i realizacji pracy magisterskiej')
navy,muted,purple,teal,coral='#263249','#617087','#695394','#247F83','#CE5D64'
def text(x,y,v,size=8.2,bold=False,color=navy):
 c.setFillColor(HexColor(color));c.setFont('ArialBold' if bold else 'Arial',size);c.drawString(x,H-y-size,v)
def lines(x,y,items,size=8.2):
 for i,v in enumerate(items):text(x,y+i*12,v,size)
def box(x,y,w,h,color='#CBD2DF',fill='#FFFFFF'):
 c.setStrokeColor(HexColor(color));c.setFillColor(HexColor(fill));c.setLineWidth(.8);c.roundRect(x,H-y-h,w,h,6,fill=1,stroke=1)
def heading(x,y,number,title,color=navy,size=9.5):
 c.setFillColor(HexColor(color));c.circle(x+16,H-y-18,9,fill=1,stroke=0)
 c.setFillColor(HexColor('#FFFFFF'));c.setFont('ArialBold',9);c.drawCentredString(x+16,H-y-21,str(number))
 text(x+31,y+12,title,size,True,color)
def arrow(pts,color=muted,dash=False):
 c.setStrokeColor(HexColor(color));c.setFillColor(HexColor(color));c.setLineWidth(1);c.setDash([3,2] if dash else [])
 p=c.beginPath();p.moveTo(pts[0][0],H-pts[0][1])
 for x,y in pts[1:]:p.lineTo(x,H-y)
 c.drawPath(p);c.setDash([])
 x,y=pts[-1];px,py=pts[-2];dx,dy=x-px,y-py;d=(dx*dx+dy*dy)**.5;ux,uy=dx/d,dy/d
 p=c.beginPath();p.moveTo(x,H-y);p.lineTo(x-5*ux+2*uy,H-y+5*uy+2*ux);p.lineTo(x-5*ux-2*uy,H-y+5*uy-2*ux);p.close();c.drawPath(p,fill=1,stroke=0)
box(10,10,460,61)
heading(10,10,1,'Cel i koncepcja')
lines(22,43,['Przegląd literatury, wnioski z pilotażu i pytania badawcze'],8.5)
arrow([(240,71),(240,89)])

box(10,89,460,73)
heading(10,89,2,'Przygotowanie danych')
lines(22,122,['Wybór nagrania użytkownika i wzorca oraz kontrola danych wejściowych',
              'Wybór wariantu, konfiguracja i zapis ustawień próby'],8.5)
arrow([(240,162),(240,180)])

box(10,180,460,106,teal,'#EAF4F3')
heading(10,180,3,'Uruchomienie prototypu',teal)
for x,title,detail in [(22,'Odczyt ruchu','Poza i stabilizacja'),(178,'Porównanie','Fazy i model'),(334,'Korekty','Ocena i feedback')]:
 box(x,217,124,39,teal,'#FFFFFF');text(x+10,224,title,8.8,True,teal);text(x+10,241,detail,8)
arrow([(146,237),(178,237)]);arrow([(302,237),(334,237)])
text(22,268,'Wynik: korekty, brak zalecenia albo błąd przetwarzania',8.5)
arrow([(240,286),(240,304)])

box(10,304,460,73,teal,'#EAF4F3')
heading(10,304,4,'Ocena i zapis wyników',teal)
lines(22,337,['Miary jakości, ocena ekspercka, czas działania i zapis konfiguracji',
              'Raport obejmuje także przypadki bez zalecenia i błędy przetwarzania'],8.5)
arrow([(240,377),(240,395)])

box(10,395,460,65,coral,'#FBEFF1')
heading(10,395,5,'Analiza porównawcza i opracowanie pracy',coral)
lines(22,427,['Wnioski o wpływie biomechaniki, ograniczenia i odpowiedź na pytania badawcze',
              'Redakcja wyników, uzupełnienie pracy i przygotowanie do obrony'],8.2)
c.save()
