"""End-to-end analysis service shared by CLI and Gradio."""
from datetime import datetime
from pathlib import Path
import json
import zipfile
import uuid
import numpy as np

from .video import extract,encode_video,paired_frames,sha256
from .comparison import compare
from .setup_model import ROOT

OUTPUTS = ROOT/'outputs'/'video'


def summarize(result):
    lines = ['## Porównanie z Twoim wzorcem','',
             f"**Średnia różnica kątowa: {result['mean_angular_difference_deg']:.1f}°** · "
             f"Pokrycie pomiarami: {result['mean_measurement_coverage']:.0%}",
             '',f"Czas fragmentu: **{result['query_duration_s']:.2f} s**; wzorzec: **{result['reference_duration_s']:.2f} s** "
             f"(stosunek {result['duration_ratio']:.2f}×).",'',
             '### Największe różnice do obejrzenia','']
    if result['features'][0]['mae_deg']<1e-6:
        lines += ['W porównywanych pomiarach nie występują różnice numeryczne.']
    else:
        for row in result['features'][:3]:
            lines += [f"- **{row['label']}** — {row['text'].split(': ',1)[1]}"]
    lines += ['', '**Interpretacja:** to opis różnic względem wybranego nagrania. Sam wzorzec nie ustala, które różnice są błędami techniki. Nie jest to ocena 0–100 ani decyzja o poprawności ćwiczenia.']
    if result['unavailable_features']:
        lines += ['', 'Pominięte pomiary z powodu widoczności: '+', '.join(result['unavailable_features'])+'.']
    return '\n'.join(lines)


def analyze(query_path,reference_path,query_start=0,query_end=0,reference_start=0,reference_end=0,
            profile='Kończyny dolne i tułów',alignment='Dopasowanie przebiegu (DTW)',fps=12,
            progress=lambda *_:None):
    if not query_path or not reference_path:
        raise ValueError('Wgraj oba nagrania: swoje wykonanie oraz wzorzec.')
    from poseproto.report import plt
    run_id = datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]
    folder = OUTPUTS/run_id
    folder.mkdir(parents=True)
    query = extract(query_path,query_start,query_end,int(fps),lambda p,s:progress(p*.35,'Twoje nagranie — '+s))
    reference = extract(reference_path,reference_start,reference_end,int(fps),lambda p,s:progress(.35+p*.35,'Wzorzec — '+s))
    progress(.72,'Dopasowanie ruchu i porównanie pomiarów')
    result,q,r,definitions,mapping = compare(query,reference,profile,alignment)
    result['run_id'] = run_id
    result['query'] = query.metadata
    result['reference'] = reference.metadata
    result['configuration'] = {'sample_fps_target':fps,'visibility_threshold':.5,'dtw_band':.2,'max_duration_s':60}
    result['code_sha256'] = {p.name:sha256(p) for p in Path(__file__).parent.glob('*.py')}
    query.save(folder/'query_pose.npz')
    reference.save(folder/'reference_pose.npz')
    np.savez_compressed(folder/'measurements.npz',query=q,reference_aligned=r,mapping=mapping,
                        timestamps=query.times,feature_ids=np.array([f['id'] for f in definitions]))
    markdown = summarize(result)
    (folder/'feedback.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    labels = {f['id']:i for i,f in enumerate(definitions)}
    shown = result['features'][:4]
    fig,axes = plt.subplots(len(shown),1,figsize=(11,2.5*len(shown)),squeeze=False,sharex=True)
    for ax,row in zip(axes[:,0],shown):
        k = labels[row['id']]
        ax.plot(query.times,q[:,k],label='Twoje wykonanie',color='#007f78',lw=2)
        ax.plot(query.times,r[:,k],label='Wzorzec po dopasowaniu',color='#e09136',lw=2)
        ax.axvspan(*row['query_interval'],color='#d16f62',alpha=.13,label='Fragment do obejrzenia')
        ax.set(title=row['label'],ylabel='kąt [°]')
        ax.legend(loc='best',fontsize=8)
        ax.grid(alpha=.15)
    axes[-1,0].set_xlabel('czas w Twoim oryginalnym nagraniu [s]')
    fig.tight_layout()
    fig.savefig(folder/'comparison.png',dpi=130)
    plt.close(fig)
    progress(.82,'Generowanie wspólnego filmu ze szkieletami')
    effective_fps = 1/float(np.median(np.diff(query.times)))
    encode_video(paired_frames(query,reference,mapping),folder/'comparison.mp4',effective_fps)
    markdown += '\n\n![Porównanie kątów](comparison.png)\n\n[Film porównawczy](comparison.mp4)\n'
    markdown += '\n### Ograniczenia\n\n'+'\n'.join('- '+s for s in result['limitations'])
    (folder/'report.md').write_text(markdown,encoding='utf-8')
    with zipfile.ZipFile(folder/'analysis.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for path in folder.iterdir():
            if path.suffix!='.zip':
                archive.write(path,path.name)
    table = [[r['label'],round(r['mae_deg'],2),round(r['query_rom_deg'],2),round(r['reference_rom_deg'],2),round(100*r['coverage'],1)] for r in result['features']]
    progress(1,'Gotowe')
    return {'folder':folder,'result':result,'markdown':summarize(result),'table':table}
