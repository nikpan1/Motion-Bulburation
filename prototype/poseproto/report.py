"""Headless scientific plots and a local stickman animation."""
from pathlib import Path
import os

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1]/".mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import numpy as np

from .data import knee_angles, EDGES, root_relative
from .pipeline import METHODS

COLORS = {"raw":"#8293a6", "smoothing":"#e5a333", "fixed":"#3671c8", "adaptive":"#008a79"}


def plot_sequence(sequence, result, uncertainty, output):
    fig, axes = plt.subplots(2,2,figsize=(13,8),layout="constrained")
    for side,ax in enumerate(axes[0]):
        if sequence.reference is not None:
            ax.plot(sequence.timestamps,knee_angles(sequence.reference)[:,side],color="#17212b",lw=2,label="reference")
        for method in METHODS:
            ax.plot(sequence.timestamps,knee_angles(result["outputs"][method])[:,side],
                    color=COLORS[method],alpha=0.85,lw=1.3,label=method)
        if uncertainty is not None:
            low,high = uncertainty
            ax.fill_between(sequence.timestamps,low[:,side,2],high[:,side,2],color=COLORS["adaptive"],alpha=0.12,label="empirical 90% band")
        ax.set(xlabel="Time [s]",ylabel="Geometric knee flexion [deg]",title=("Right" if side==0 else "Left")+" knee")
        ax.grid(alpha=0.15)
    axes[0,0].legend(fontsize=8)
    confidence = result["confidence"]
    axes[1,0].plot(sequence.timestamps,confidence[:,2],label="right knee",color=COLORS["fixed"])
    axes[1,0].plot(sequence.timestamps,confidence[:,5],label="left knee",color=COLORS["adaptive"])
    axes[1,0].set(xlabel="Time [s]",ylabel="Input confidence",ylim=(-0.05,1.05),title="Input reliability signal")
    axes[1,0].legend(fontsize=8)
    correction = np.linalg.norm(result["outputs"]["adaptive"]-result["prepared"],axis=-1)
    scale = result["diagnostics"]["adaptive"]["scale"]
    axes[1,1].plot(sequence.timestamps,correction[:,2]/scale,color=COLORS["adaptive"],label="right knee correction")
    invalid = ~result["accepted"]["adaptive"]
    axes[1,1].fill_between(sequence.timestamps,0,1,where=invalid,transform=axes[1,1].get_xaxis_transform(),color="#c84646",alpha=0.12,label="fallback / abstention")
    axes[1,1].set(xlabel="Time [s]",ylabel="Correction / shank length",title="Magnitude and unsupported intervals")
    axes[1,1].legend(fontsize=8)
    tag = "SYNTHETIC TOY DATA — not research validation" if sequence.metadata.get("synthetic") else "Imported 3D sequence — coordinate mapping supplied by user"
    fig.suptitle(sequence.metadata["sequence_id"]+"\n"+tag,fontsize=13)
    fig.savefig(output,dpi=150)
    plt.close(fig)


def animate(sequence, result, path):
    streams = {"raw":result["prepared"],"adaptive":result["outputs"]["adaptive"]}
    if sequence.reference is not None:
        streams["reference"] = sequence.reference
    relative = {k:root_relative(v) for k,v in streams.items()}
    finite = np.concatenate([v.reshape(-1,3) for v in relative.values()])
    finite = finite[np.isfinite(finite).all(axis=1)]
    extent = max(0.1,float(np.max(np.abs(finite)))*1.1)
    fig = plt.figure(figsize=(4.1*len(streams),4.5))
    artists = {}
    for index,(method,p) in enumerate(relative.items(),1):
        ax = fig.add_subplot(1,len(streams),index,projection="3d")
        ax.set(xlim=(-extent,extent),ylim=(-extent,extent),zlim=(-extent,extent),
               xlabel="X",ylabel="Z",zlabel="Y",title=method)
        ax.set_box_aspect((1,1,1))
        ax.view_init(elev=10,azim=-65)
        artists[method] = [ax.plot([],[],[],color=COLORS.get(method,"#17212b"),lw=2)[0] for _ in EDGES]
    title = fig.suptitle("SYNTHETIC TOY DATA" if sequence.metadata.get("synthetic") else "Root-relative stickman; axes as supplied")
    def update(frame):
        for method,lines in artists.items():
            for line,(a,b) in zip(lines,EDGES):
                p = relative[method][frame,[a,b]]
                line.set_data(p[:,0],p[:,2])
                line.set_3d_properties(p[:,1])
        title.set_text(("SYNTHETIC • " if sequence.metadata.get("synthetic") else "")+f"t={sequence.timestamps[frame]:.2f}s")
        return [title]+[line for lines in artists.values() for line in lines]
    dt = float(np.median(np.diff(sequence.timestamps)))
    stride = max(1,int(round(1/(10*dt))))
    animation = FuncAnimation(fig,update,frames=range(0,len(sequence.timestamps),stride),interval=dt*stride*1000)
    animation.save(path,writer=PillowWriter(fps=1/(dt*stride)))
    plt.close(fig)


def write_report(out, rows, aggregate, synthetic, sequences):
    lines = ["# Pose correction prototype", "",
             "**SYNTHETIC TOY DATA: engineering demonstration, not evidence of real-video accuracy.**" if synthetic else "**Imported 3D sequences. Reference quality and skeleton mapping require external validation.**", "",
             "The same prepared input is used for all methods. No ideal-exercise template is imposed.", "",
             "| Method | Knee MAE [deg] | SN-MPJPE | ROM absolute error [deg] | Fallback frames |",
             "|---|---:|---:|---:|---:|"]
    for method in METHODS:
        stats = aggregate.get(method,{})
        def fmt(key):
            value = stats.get(key)
            return "n/a" if value is None else f"{value:.4f}"
        failures = sum(row.get("fallback_frames",0) for row in rows if row["method"]==method)
        lines.append(f"| {method} | {fmt('knee_mae_deg')} | {fmt('sn_mpjpe')} | {fmt('rom_absolute_error_deg')} | {failures} |")
    lines += ["", "Aggregation: equal weight per sequence within participant, then equal weight per participant. No frame-level significance test.",
              "", "## Outputs", "", "- `metrics.csv`: sequence-level point errors and availability.",
              "- `summary.json`: participant-level and aggregate metrics, uncertainty diagnostics.",
              "- `calibration.json`: disjoint weight and output calibrations, fixed configuration.",
              "- `manifest.json`: source/input hashes and software versions.",
              "- Each sequence folder contains `poses.npz`, `diagnostics.json`, `intervals.npz` and a plot.",
              "- When enabled, `explanations.json` and `interventions.npz` contain actual solver interventions.",
              "", "## Scope and limitations", "",
              "This prototype starts from H36M17 positions; it does not run AlphaPose/MotionBERT on RGB. Root translation is preserved from the input, not corrected. Scale is removed explicitly. Empirical angle intervals do not carry conformal guarantees. Confidence-based ranking is a baseline, not a learned posterior. Long gaps split optimization; full-frame segmentation is deliberately conservative. Solver failures retain the prepared input and abstain from intervals. Synthetic noise is constructed to correlate with confidence; its benefit cannot establish generalization.",
              "", "Parameters are fixed demonstration settings, not development-tuned or preregistered final settings. The real-data M1 gate remains open."]
    for identifier in sequences:
        lines += ["",f"## {identifier}","",f"![Comparison]({identifier}/comparison.png)"]
        if (out/identifier/'explanations.md').exists():
            lines += ['',f'[Wyjaśnienia korekt]({identifier}/explanations.md) · [Kontrola względem referencji]({identifier}/correction_reference_audit.json)']
        if (out/identifier/"stickman.gif").exists():
            lines += ["",f"![Stickman]({identifier}/stickman.gif)"]
    (out/"report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
