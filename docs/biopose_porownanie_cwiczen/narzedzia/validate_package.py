from pathlib import Path
import re,json,sys
from html.parser import HTMLParser
from urllib.parse import unquote,urlparse
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
import markdown
checks=[]
def check(name,condition):
 checks.append({'check':name,'passed':bool(condition)})
 if not condition:raise AssertionError(name)
class Parse(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.images=[];self.ids=[];self.inarticle=False;self.article=[];self.data=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag=='a' and 'href' in a:self.links.append(a['href'])
  if tag=='img':self.images.append(a.get('src',''))
  if tag=='article':self.inarticle=True
 def handle_endtag(self,tag):
  if tag=='article':self.inarticle=False
 def handle_data(self,data):
  self.data.append(data)
  if self.inarticle:self.article.append(data)

def norm(t):return re.sub(r'\s+',' ',t).strip()
for md in sorted(ROOT.glob('*/raport/raport.md')):
 text=md.read_text();h=md.with_suffix('.html');p=Parse();p.feed(h.read_text())
 check(str(md.relative_to(ROOT))+' no placeholders','{{' not in text and not re.search(r'\[S\d\d\](?!\()',text))
 check(str(md.parent.parent.name)+' extensive',len(text.split())>1500)
 raw=Parse();raw.feed(markdown.markdown(text,extensions=['tables','fenced_code','sane_lists','toc']))
 check(str(md.parent.parent.name)+' full content parity',norm(''.join(raw.data))==norm(''.join(p.article)))
 if not md.parent.parent.name.startswith('00'):
  for title in ['1. Kontekst i problem','2. Cel pracy','3. Motywacja','4. Zakres pracy','5. Zastosowana metoda','6. Materiał lub obiekt badań','7. Najważniejsze wyniki','8. Wniosek lub wkład pracy','12. Przykładowe zastosowanie produkcyjne']:
   check(md.parent.parent.name+' '+title,'## '+title in text)
  check(md.parent.parent.name+' two embedded visuals',len(p.images)==2 and all(x.startswith('data:image/') for x in p.images))
  check(md.parent.parent.name+' production application is last',re.findall(r'^## (.+)',text,re.M)[-1].startswith('12.'))
# All delivered document links; source templates intentionally have report-relative links.
for file in sorted(ROOT.rglob('*')):
 if file.suffix not in ['.md','.html'] or 'tresci' in file.parts:continue
 text=file.read_text()
 if file.suffix=='.html':p=Parse();p.feed(text);links=p.links
 else:links=re.findall(r'!?\[[^\]]*\]\(([^\s)]+)\)',text)
 for url in links:
  u=urlparse(url)
  if u.scheme or not u.path:continue
  target=(file.parent/unquote(u.path)).resolve()
  check(str(file.relative_to(ROOT))+' -> '+u.path,target.exists())
for folder in sorted(ROOT.glob('[01][0-9]_*/demo')):
 if not (folder/'wyniki/metryki.json').exists():continue
 m=json.loads((folder/'wyniki/metryki.json').read_text());d=np.load(folder/'wyniki/dane.npz');mode=m['mode']
 check(mode+' finite data',all(np.isfinite(d[k]).all() for k in d.files))
 check(mode+' reproducible seed',m['seed']==20261018 and m['data_kind']=='synthetic')
 if mode=='06':
  match=np.stack([np.interp(d['mapping'],np.arange(len(d['user'])),d['user'][:,j]) for j in range(4)],-1)
  check(mode+' RMSE independently recomputed',np.isclose(np.sqrt(np.mean((match-d['reference'])**2)),m['aligned_rmse']))
 elif mode=='07':check(mode+' RMSE independently recomputed',np.isclose(np.sqrt(np.mean((d['edited']-d['acceptable'])**2)),m['rmse_sparse']))
 elif mode=='08':
  mae=np.mean(abs(d['test_x']@d['weights']-d['test_concepts']))
  check(mode+' MAE independently recomputed',np.isclose(mae,m['concept_mae']))
  check(mode+' concept permutation is a real negative control',m['permuted_concept_mae']>3*m['concept_mae'])
 elif mode=='09':
  a=d['scores'][d['labels']==1];b=d['scores'][d['labels']==0]
  check(mode+' AUROC independently recomputed',np.isclose((a[:,None]>b).mean(),m['invariant_auc']))
  check(mode+' failure case recorded',m['overlap_error_retained_fraction']<.01)
 elif mode=='10':check(mode+' repeated mean independently recomputed',np.allclose(d['active'].mean(0),m['active_accuracy_mean']))
out=ROOT/'00_przewodnik/research/walidacja.json';out.write_text(json.dumps({'checks':len(checks),'passed':True,'details':checks},ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'checks':len(checks),'passed':True}))
