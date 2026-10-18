"""Build five independent, synthetic, CPU demonstrations (not RGB pipelines)."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ['01_audyt_korekty', '02_niepewnosc_i_odmowa', '03_personalizacja_ruchu', '04_kontakt_z_podlozem', '05_aktywna_ergonomia']
PREAMBLE = '''"""Synthetic mechanism demonstration. No RGB model, real subjects or clinical validation."""
from pathlib import Path
import os, json, argparse, platform
os.environ.setdefault("MPLCONFIGDIR", "/tmp/biopose-mpl")
import numpy as np
import scipy
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
parser = argparse.ArgumentParser()
parser.add_argument("--seed", type=int, default=20261018)
parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "wyniki")
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(args.seed)
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":11, "axes.spines.top":False, "axes.spines.right":False, "axes.titleweight":"bold", "figure.facecolor":"#f7f9fc", "axes.facecolor":"#f7f9fc", "axes.labelcolor":"#173044", "text.color":"#173044", "svg.fonttype":"none"})
colors = ["#ea7250", "#167b83", "#6758aa", "#243c55"]
def finish(metrics, fig, arrays):
    metrics.update({"data_kind":"synthetic", "seed":args.seed, "python":platform.python_version(), "numpy":np.__version__, "scipy":scipy.__version__, "matplotlib":matplotlib.__version__})
    (args.out / "metryki.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False)+"\\n", encoding="utf-8")
    np.savez_compressed(args.out / "dane.npz", **arrays)
    fig.suptitle("DEMONSTRATOR • DANE SYNTETYCZNE • NIE JEST TO WYNIK PRACY MAGISTERSKIEJ", fontsize=10, y=1.01)
    fig.tight_layout()
    fig.savefig(args.out / "eksperyment.svg", bbox_inches="tight")
    fig.savefig(args.out / "eksperyment.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(json.dumps(metrics, ensure_ascii=False))
'''

CODES = []
CODES.append('''
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
T=64
t=np.linspace(0,2*np.pi,T)
hip=np.column_stack([0.06*np.sin(t),np.ones(T)])
a=0.15+0.28*np.sin(t)
b=a-0.6-0.3*np.sin(t+0.4)
knee=hip+0.44*np.column_stack([np.sin(a),-np.cos(a)])
ankle=knee+0.43*np.column_stack([np.sin(b),-np.cos(b)])
truth=np.stack([knee,ankle],axis=1)
sigma=np.full((T,2,1),0.025); sigma[24:40,0]=0.085
observed=truth+rng.normal(size=truth.shape)*sigma
observed[29:34,0,0]+=0.10

def terms(x):
    x=x.reshape(T,2,2)
    u=x[:,0]-hip; v=x[:,1]-x[:,0]
    l=np.stack([np.linalg.norm(u,axis=1)-0.44,np.linalg.norm(v,axis=1)-0.43],axis=1)
    c=np.sum(u*v,axis=1)/(np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1)+1e-10)
    angle=np.arccos(np.clip(c,-1,1))
    limit=np.maximum(angle-np.deg2rad(140),0)/np.deg2rad(10)
    return (x-observed)/sigma,l/0.006,limit,np.diff(x,n=2,axis=0)/0.012

M=4*T+2*T+T+4*(T-2)
S=lil_matrix((M,4*T),dtype=int)
for i in range(4*T): S[i,i]=1
for frame in range(T):
    S[4*T+2*frame:4*T+2*frame+2,4*frame:4*frame+4]=1
    S[6*T+frame,4*frame:4*frame+4]=1
for frame in range(T-2):
    S[7*T+4*frame:7*T+4*frame+4,4*frame:4*frame+12]=1
def solve(weights):
    def residual(x): return np.concatenate([(w*r).ravel() for w,r in zip(weights,terms(x))])
    result=least_squares(residual,observed.ravel(),jac_sparsity=S.tocsr(),max_nfev=250,ftol=1e-8,xtol=1e-8)
    if not result.success: raise RuntimeError(result.message)
    return result.x.reshape(T,2,2)
corrected=solve([1,1,1,1])
ablated={}
for index,name in [(1,"dlugosc"),(2,"zakres"),(3,"czas")]:
    w=[1,1,1,1]; w[index]=0
    ablated[name]=solve(w)
mp=lambda x:float(np.mean(np.linalg.norm(x-truth,axis=-1))*1000)
bone=lambda x:float(np.mean(np.abs(terms(x)[1]))*0.006*1000)
impact={key:float(np.mean(np.linalg.norm(value-corrected,axis=-1))*1000) for key,value in ablated.items()}
fig,ax=plt.subplots(1,2,figsize=(12,4.2))
ax[0].plot(t,truth[:,0,0],label="Referencja",color=colors[3])
ax[0].plot(t,observed[:,0,0],label="Obserwacja",color=colors[0],alpha=.7)
ax[0].plot(t,corrected[:,0,0],label="Korekta",color=colors[1])
ax[0].axvspan(t[24],t[39],color=colors[0],alpha=.1)
ax[0].set(xlabel="Faza [rad]",ylabel="Pozycja kolana x [m]",title="Korekta zaszumionej trajektorii"); ax[0].legend()
ax[1].bar(list(impact),list(impact.values()),color=colors[:3])
ax[1].set(ylabel="Zmiana pozy po wyłączeniu czynnika [mm]",title="Wyjaśnienie przez interwencję w solver")
finish({"raw_error_mm":mp(observed),"corrected_error_mm":mp(corrected),"raw_bone_error_mm":bone(observed),"corrected_bone_error_mm":bone(corrected),"ablation_displacement_mm":impact,"frames":T,"dimension":2},fig,{"truth":truth,"observed":observed,"corrected":corrected,"hip":hip,**ablated})
''')

CODES.append('''
from scipy.stats import norm
N=400; T=40; J=3
def sample(n,shift=1):
    phase=rng.uniform(0,2*np.pi,(n,1,1))
    truth=60+28*np.sin(np.linspace(0,2*np.pi,T)[None,:,None]+phase+np.arange(J)[None,None,:])
    scale=np.broadcast_to(np.full((n,T,1),3.0),(n,T,J)).copy()
    scale[:,14:25,:]*=2.5
    z=rng.normal(size=(n,T,J))
    for i in range(1,T): z[:,i]=.65*z[:,i-1]+np.sqrt(1-.65**2)*z[:,i]
    error=z*scale*shift*rng.uniform(.8,1.3,(n,1,1))
    pred=np.clip(truth+error,0,150)
    return truth,pred,scale*.75
yc,pc,sc=sample(N)
yt,pt,st=sample(N)
yo,po,so=sample(N,1.8)
scores=np.max(np.abs(yc-pc)/sc,axis=(1,2))
def quantile(level):
    k=int(np.ceil((len(scores)+1)*level))
    return float(np.sort(scores)[k-1]) if k<=len(scores) else float("inf")
levels=np.array([.7,.8,.9,.95])
cov=[]; cov_ood=[]; widths=[]
for level in levels:
    q=quantile(level)
    cov.append(float(np.mean(np.all(np.abs(yt-pt)<=q*st,axis=(1,2)))))
    cov_ood.append(float(np.mean(np.all(np.abs(yo-po)<=q*so,axis=(1,2)))))
    widths.append(float(np.mean(2*q*st)))
q=quantile(.9)
naive=norm.ppf(.95)*st
coverage=lambda rad:float(np.mean(np.all(np.abs(yt-pt)<=rad,axis=(1,2))))
fig,ax=plt.subplots(1,2,figsize=(12,4.2))
ax[0].plot(levels,levels,"--",color=colors[3],label="Poziom nominalny")
ax[0].plot(levels,cov,"o-",color=colors[1],label="Zgodny rozkład")
ax[0].plot(levels,cov_ood,"o-",color=colors[0],label="Zmiana rozkładu błędu")
ax[0].set(xlabel="Żądane pokrycie",ylabel="Pokrycie całej sekwencji",ylim=(0,1.03),title="Kalibracja po korekcie biomechanicznej"); ax[0].legend()
ax[1].plot(yt[0,:,0],color=colors[3],label="Referencja")
ax[1].plot(pt[0,:,0],color=colors[1],label="Estymata")
ax[1].fill_between(np.arange(T),pt[0,:,0]-q*st[0,:,0],pt[0,:,0]+q*st[0,:,0],color=colors[1],alpha=.2,label="Zbiór 90% dla sekwencji")
ax[1].set(xlabel="Klatka",ylabel="Kąt [°]",title="Szerokość zależy od jakości obserwacji"); ax[1].legend(fontsize=9)
finish({"calibration_sequences":N,"test_sequences":N,"frames_per_sequence":T,"joints":J,"nominal_coverage":.9,"naive_sequence_coverage":coverage(naive),"calibrated_sequence_coverage":coverage(q*st),"shifted_sequence_coverage":cov_ood[2],"mean_interval_width_deg":float(np.mean(2*q*st)),"q":q,"coverage_curve":dict(zip(map(str,levels),cov))},fig,{"calibration_scores":scores,"truth":yt,"pred":pt,"scale":st,"shift_truth":yo,"shift_pred":po,"shift_scale":so})
''')

CODES.append('''
T=160; phase=np.linspace(0,4*np.pi,T)
X=np.column_stack([np.ones(T),np.sin(phase),np.cos(phase)])
coeff=np.array([[28,44],[12,24],[3,-2]])
truth=X@coeff
template=X@np.array([[37,37],[22,22],[0,0]])
# Separate calibration trials; known phase is an explicit toy simplification.
cp=rng.uniform(0,2*np.pi,80)
CX=np.column_stack([np.ones(len(cp)),np.sin(cp),np.cos(cp)])
cal_y=CX@coeff+rng.normal(0,5,(len(cp),2))
personal=X@np.linalg.lstsq(CX,cal_y,rcond=None)[0]
observed=truth+rng.normal(0,6,truth.shape)
weight=.42
generic=weight*observed+(1-weight)*template
adapted=weight*observed+(1-weight)*personal
mae=lambda p:float(np.mean(np.abs(p-truth)))
def amplitude(p):
    b=np.linalg.lstsq(X,p,rcond=None)[0]
    return 2*np.sqrt(b[1]**2+b[2]**2)
ref_amp=amplitude(truth)
asym=lambda p:float(abs(np.diff(amplitude(p))[0]-np.diff(ref_amp)[0]))
fig,ax=plt.subplots(1,2,figsize=(12,4.2))
ax[0].plot(phase,truth[:,0],color=colors[3],label="Nietypowa referencja")
ax[0].plot(phase,generic[:,0],color=colors[0],label="Wzorzec populacyjny",alpha=.8)
ax[0].plot(phase,adapted[:,0],color=colors[1],label="Kalibracja indywidualna",alpha=.8)
ax[0].set(xlabel="Faza [rad]",ylabel="Zgięcie kolana L [°]",title="Odszumianie może usuwać indywidualny ruch");ax[0].legend(fontsize=9)
labels=["Referencja","Populacyjny","Indywidualny"]
left=[amplitude(p)[0] for p in [truth,generic,adapted]]
right=[amplitude(p)[1] for p in [truth,generic,adapted]]
x=np.arange(3)
ax[1].bar(x-.18,left,width=.36,label="L",color=colors[2]);ax[1].bar(x+.18,right,width=.36,label="P",color=colors[1])
ax[1].set(xticks=x,xticklabels=labels,ylabel="ROM harmoniczny [°]",title="Zachowanie różnicy między stronami");ax[1].legend()
finish({"raw_mae_deg":mae(observed),"generic_mae_deg":mae(generic),"personalized_mae_deg":mae(adapted),"generic_asymmetry_bias_deg":asym(generic),"personalized_asymmetry_bias_deg":asym(adapted),"calibration_frames":len(cp),"test_frames":T,"true_rom_deg":ref_amp.tolist()},fig,{"truth":truth,"observed":observed,"generic":generic,"personalized":adapted,"calibration_y":cal_y,"calibration_phase":cp})
''')

CODES.append('''
from scipy.sparse import diags, vstack
from scipy.sparse.linalg import lsqr
T=180; dt=1/30; t=np.arange(T)*dt
phase=np.arange(T)%60
stance=phase<36
cycle=np.arange(T)//60
f=np.clip((phase-36)/24,0,1)
truth=.48*cycle+.48*(3*f*f-2*f*f*f)
height=np.where(stance,0,.10*np.sin(np.pi*f))
observed=truth+.035*np.sin(.7*t)+rng.normal(0,.012,T)
p=np.clip(np.where(stance,.9,.12)+rng.normal(0,.12,T),.01,.99)
p[44:50]=.97 # wrong visual contact during swing
soft=p*np.exp(-height/.022)
hard=(p>.5).astype(float)
D=diags([-np.ones(T-1),np.ones(T-1)],[0,1],shape=(T-1,T))
D2=diags([np.ones(T-2),-2*np.ones(T-2),np.ones(T-2)],[0,1,2],shape=(T-2,T))
def solve(prob):
    edge=np.minimum(prob[:-1],prob[1:])
    A=vstack([diags(np.ones(T)/.018),diags(np.sqrt(edge)/.0015)@D,D2/.02]).tocsr()
    b=np.concatenate([observed/.018,np.zeros(T-1),np.zeros(T-2)])
    return lsqr(A,b,atol=1e-10,btol=1e-10,iter_lim=3000)[0]
xh=solve(hard); xs=solve(soft)
contact_edges=stance[:-1]&stance[1:]
slip=lambda x:float(np.mean(np.abs(np.diff(x)[contact_edges]))/dt*1000)
rmse=lambda x,m:float(np.sqrt(np.mean((x[m]-truth[m])**2))*1000)
fig,ax=plt.subplots(1,2,figsize=(12,4.2))
for x,name,c in [(truth,"Referencja",colors[3]),(observed,"Obserwacja",colors[2]),(xh,"Twardy kontakt",colors[0]),(xs,"Miękki + wysokość",colors[1])]:ax[0].plot(t,x,label=name,color=c,alpha=.85)
ax[0].axvspan(t[44],t[49],color=colors[0],alpha=.14)
ax[0].set(xlabel="Czas [s]",ylabel="Pozycja stopy w świecie [m]",title="Błędny kontakt zakłóca fazę wymachu"); ax[0].legend(fontsize=9)
labels=["Wejście","Twardy","Miękki"]
ax[1].bar(labels,[slip(x) for x in [observed,xh,xs]],color=[colors[2],colors[0],colors[1]])
ax[1].set(ylabel="Prędkość stopy w podporze [mm/s]",title="Poślizg należy mierzyć razem z błędem pozy")
finish({"raw_slip_mm_s":slip(observed),"hard_slip_mm_s":slip(xh),"soft_slip_mm_s":slip(xs),"raw_swing_rmse_mm":rmse(observed,~stance),"hard_swing_rmse_mm":rmse(xh,~stance),"soft_swing_rmse_mm":rmse(xs,~stance),"raw_global_rmse_mm":rmse(observed,np.ones(T,bool)),"soft_global_rmse_mm":rmse(xs,np.ones(T,bool)),"frames":T,"fps":30},fig,{"truth":truth,"observed":observed,"hard":xh,"soft":xs,"contact_truth":stance,"p_contact":p,"height":height})
''')

CODES.append('''
from scipy.special import ndtr
# Deliberately synthetic 0..2 score. This is NOT RULA or REBA.
mu=np.array([19.,43.]); sd=np.array([8.,12.]); thresholds=np.array([20.,45.])
measurement_sd=np.array([2.,4.]); costs=np.array([1.,1.6])
def probabilities(m,s):
    p=ndtr((m-thresholds)/s)
    return np.stack([(1-p[...,0])*(1-p[...,1]),p[...,0]*(1-p[...,1])+(1-p[...,0])*p[...,1],p[...,0]*p[...,1]],axis=-1)
def entropy(p):return -np.sum(p*np.log2(np.clip(p,1e-15,1)),axis=-1)
prior=probabilities(mu,sd); H=float(entropy(prior))
gains=[]
for j in range(2):
    measurements=rng.normal(mu[j],np.sqrt(sd[j]**2+measurement_sd[j]**2),8000)
    var=1/(1/sd[j]**2+1/measurement_sd[j]**2)
    mm=np.broadcast_to(mu,(len(measurements),2)).copy()
    ss=np.broadcast_to(sd,mm.shape).copy()
    mm[:,j]=var*(mu[j]/sd[j]**2+measurements/measurement_sd[j]**2);ss[:,j]=np.sqrt(var)
    gains.append(float(H-np.mean(entropy(probabilities(mm,ss)))))
utility=np.array(gains)/costs; selected=int(np.argmax(utility))
truth=np.array([25.,49.]); measurement=float(truth[selected]+rng.normal(0,measurement_sd[selected]))
var=1/(1/sd[selected]**2+1/measurement_sd[selected]**2)
after_mu=mu.copy();after_sd=sd.copy()
after_mu[selected]=var*(mu[selected]/sd[selected]**2+measurement/measurement_sd[selected]**2)
after_sd[selected]=np.sqrt(var)
after=probabilities(after_mu,after_sd)
fig,ax=plt.subplots(1,2,figsize=(12,4.2))
x=np.arange(3)
ax[0].bar(x-.18,prior,width=.36,label="Przed pomiarem",color=colors[2])
ax[0].bar(x+.18,after,width=.36,label="Po pomiarze",color=colors[1])
ax[0].set(xticks=x,xlabel="Klasa testowa (NIE RULA)",ylabel="Prawdopodobieństwo",ylim=(0,1),title="Decyzja z rozkładu, nie z samej średniej");ax[0].legend()
ax[1].bar(["Tułów","Ramię"],utility,color=[colors[1],colors[0]])
ax[1].set(ylabel="Oczekiwana redukcja entropii / koszt",title="Który pomiar ma większą wartość?")
finish({"synthetic_score":"0..2; NOT RULA/REBA","prior_class_probabilities":prior.tolist(),"posterior_class_probabilities":after.tolist(),"prior_entropy_bits":H,"posterior_entropy_bits":float(entropy(after)),"expected_information_gain_bits":gains,"utility":utility.tolist(),"selected_measurement":["tulow","ramie"][selected],"measurement_deg":measurement,"monte_carlo_samples":8000},fig,{"mu":mu,"sd":sd,"after_mu":after_mu,"after_sd":after_sd,"prior_probabilities":prior,"posterior_probabilities":after,"gains":gains,"costs":costs})
''')

for folder,code in zip(FOLDERS,CODES):
    base=ROOT/folder
    for sub in ['raport','research','demo','wizualizacje']:(base/sub).mkdir(parents=True,exist_ok=True)
    (base/'demo/demo.py').write_text(PREAMBLE+code,encoding='utf-8')
    (base/'demo/requirements.txt').write_text('numpy==2.3.5\nscipy==1.17.0\nmatplotlib==3.10.8\n',encoding='utf-8')
    result=subprocess.run([sys.executable,str(base/'demo/demo.py')],capture_output=True,text=True)
    (base/'demo/uruchomienie.txt').write_text('Command: python demo.py --seed 20261018\n'+result.stdout+result.stderr,encoding='utf-8')
    print(folder, result.returncode, result.stdout[:180], result.stderr[:300])
    if result.returncode:raise SystemExit(result.returncode)
