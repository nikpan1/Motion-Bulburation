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
