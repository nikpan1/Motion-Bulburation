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
