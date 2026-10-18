"""Synthetic mechanism demonstration. No RGB model, real subjects or clinical validation."""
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
    (args.out / "metryki.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    np.savez_compressed(args.out / "dane.npz", **arrays)
    fig.suptitle("DEMONSTRATOR • DANE SYNTETYCZNE • NIE JEST TO WYNIK PRACY MAGISTERSKIEJ", fontsize=10, y=1.01)
    fig.tight_layout()
    fig.savefig(args.out / "eksperyment.svg", bbox_inches="tight")
    fig.savefig(args.out / "eksperyment.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(json.dumps(metrics, ensure_ascii=False))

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
