"""Check complete reports, links, embedded assets and recompute demo metrics."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
import json, re, math, hashlib
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
checks=[]
def check(name,condition):
    checks.append({'check':name,'passed':bool(condition)})
    if not condition:raise AssertionError(name)
def close(name,actual,expected):check(name,np.isclose(actual,expected,rtol=1e-7,atol=1e-8))

class Page(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.images=[];self.ids=[];self.text=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='a':self.links.append(a.get('href',''))
        if tag=='img':self.images.append(a.get('src',''))
        if tag in ['script','link'] and (a.get('src') or a.get('href')):raise AssertionError('External rendering dependency')
    def handle_data(self,data):self.text.append(data)

reports=sorted(ROOT.glob('*/raport/raport.md'))
check('six complete report pairs',len(reports)==6)
required=['Kontekst i problem','Cel pracy','Motywacja','Zakres pracy','Zastosowana metoda','Materiał lub obiekt badań','Najważniejsze wyniki','Wniosek lub wkład pracy']
for md in reports:
    name=md.parent.parent.name; text=md.read_text(); hp=md.with_suffix('.html'); page=Page();page.feed(hp.read_text())
    check(name+' no template placeholders','{{' not in text and '}}' not in text)
    check(name+' standalone HTML images',all(u.startswith('data:image/') for u in page.images))
    check(name+' unique HTML ids',len(page.ids)==len(set(page.ids)))
    if not name.startswith('00'):
        check(name+' eight required sections',all(x in text for x in required))
        check(name+' two visualizations',len(page.images)==2)
        check(name+' research history',(md.parent.parent/'research/historia_analizy_i_researchu.md').exists())
    check(name+' substantive report',len(text.split())>=1500)
    for link in page.links:
        parsed=urlsplit(link)
        if parsed.scheme or parsed.netloc or not link:continue
        if parsed.path:
            target=(hp.parent/unquote(parsed.path)).resolve()
            check(name+' link '+link,target.exists())
        elif parsed.fragment:check(name+' anchor '+parsed.fragment,unquote(parsed.fragment) in page.ids)

folders=sorted(p for p in ROOT.iterdir() if (p/'demo/wyniki/metryki.json').exists())
check('five demonstration outputs',len(folders)==5)
for folder in folders:
    name=folder.name;m=json.loads((folder/'demo/wyniki/metryki.json').read_text());d=np.load(folder/'demo/wyniki/dane.npz')
    check(name+' synthetic label',m['data_kind']=='synthetic')
    check(name+' finite input and output arrays',all(np.isfinite(d[k]).all() for k in d.files))
    if name.startswith('01'):
        for a,b in [('observed','raw_error_mm'),('corrected','corrected_error_mm')]:
            close(name+' '+b,np.linalg.norm(d[a]-d['truth'],axis=-1).mean()*1000,m[b])
        for k in ['dlugosc','zakres','czas']:
            close(name+' ablation '+k,np.linalg.norm(d[k]-d['corrected'],axis=-1).mean()*1000,m['ablation_displacement_mm'][k])
    elif name.startswith('02'):
        score=d['calibration_scores'];q=np.sort(score)[math.ceil((len(score)+1)*.9)-1]
        close(name+' finite sample quantile',q,m['q'])
        covered=np.all(np.abs(d['truth']-d['pred'])<=q*d['scale'],axis=(1,2)).mean()
        close(name+' simultaneous coverage',covered,m['calibrated_sequence_coverage'])
        covered=np.all(np.abs(d['shift_truth']-d['shift_pred'])<=q*d['shift_scale'],axis=(1,2)).mean()
        close(name+' shifted coverage',covered,m['shifted_sequence_coverage'])
    elif name.startswith('03'):
        for a,b in [('observed','raw_mae_deg'),('generic','generic_mae_deg'),('personalized','personalized_mae_deg')]:
            close(name+' '+b,np.abs(d[a]-d['truth']).mean(),m[b])
        check(name+' distinct calibration and test shapes',len(d['calibration_y'])!=len(d['truth']))
    elif name.startswith('04'):
        stance=d['contact_truth'];edges=stance[:-1]&stance[1:]
        for key in ['observed','hard','soft']:
            prefix='raw' if key=='observed' else key
            close(name+' '+prefix+' slip',np.abs(np.diff(d[key])[edges]).mean()*30*1000,m[prefix+'_slip_mm_s'])
            close(name+' '+prefix+' swing',np.sqrt(np.mean((d[key][~stance]-d['truth'][~stance])**2))*1000,m[prefix+'_swing_rmse_mm'])
    elif name.startswith('05'):
        for key,metric in [('prior_probabilities','prior_entropy_bits'),('posterior_probabilities','posterior_entropy_bits')]:
            close(name+' probabilities sum '+key,np.sum(d[key]),1)
            close(name+' entropy '+key,-np.sum(d[key]*np.log2(d[key])),m[metric])
        check(name+' selected maximum utility',['tulow','ramie'][np.argmax(d['gains']/d['costs'])]==m['selected_measurement'])

record={'date':'2026-10-18','scope':'integrity, local links, standalone HTML, required sections and independent metric recomputation; not real-world model validation','passed':True,'checks':checks,'checks_count':len(checks),'reports':6,'demos':5,'sources':28}
target=ROOT/'00_przewodnik/research/walidacja.json'
target.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k!='checks'},ensure_ascii=False))
