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
