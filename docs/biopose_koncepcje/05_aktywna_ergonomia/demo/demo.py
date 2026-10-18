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
