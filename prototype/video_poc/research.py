"""Read-only browser of completed local research artifacts."""
import csv
import json
from pathlib import Path
import numpy as np
import gradio as gr
from poseproto.data import EDGES

ROOT = Path(__file__).resolve().parents[1]/'outputs'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def catalog(root=ROOT):
    found = {}
    candidates = list(root.glob('*/completion.json'))+list(root.glob('*/evaluation/completion.json'))
    for marker in sorted(candidates,key=lambda p:p.stat().st_mtime,reverse=True):
        folder = marker.parent
        try:
            if read(marker).get('status')=='complete' and (folder/'results'/'metrics.csv').is_file():
                found[folder.relative_to(root).as_posix()] = folder
        except (ValueError,OSError):
            continue
    return found


def resolve(run,sequence=None):
    options = catalog()
    if run not in options:
        raise ValueError('Wybierz ukończony eksperyment z listy.')
    folder = options[run]
    if sequence is not None:
        names = sequences(folder)
        if sequence not in names:
            raise ValueError('Nieznana sekwencja eksperymentu.')
        folder = folder/'results'/sequence
    return folder


def sequences(folder):
    return sorted(p.name for p in (folder/'results').iterdir() if p.is_dir() and (p/'poses.npz').is_file())


def run_view(run):
    folder = resolve(run)
    names = sequences(folder)
    with (folder/'results'/'metrics.csv').open(encoding='utf-8',newline='') as stream:
        rows = list(csv.DictReader(stream))
    table = [[r['sequence_id'],r['method']]+[round(float(r[k]),5) if r.get(k) else None for k in ('knee_mae_deg','sn_mpjpe','rom_absolute_error_deg','fallback_frames')] for r in rows]
    synthetic = read(folder/'results'/'calibration.json').get('synthetic')
    label = '**DANE SYNTETYCZNE — demonstracja, nie walidacja na ludziach.**' if synthetic else '**Dane importowane — sprawdź protokół i jakość referencji.**'
    info = f'### {run}\n{label}\n\n{len(names)} sekwencji · cztery metody · zapisany przebieg zakończony.'
    info += '\n\nUjemna zmiana błędu oznacza poprawę. Potwierdzony wpływ więzu opisuje solver, nie poprawność ćwiczenia.'
    files = [str(p) for p in (folder/'report.md',folder/'results'/'metrics.csv',folder/'results'/'summary.json',folder/'cases.json',folder/'controls.json',folder/'frozen.json') if p.exists()]
    return info,table,gr.Dropdown(choices=names,value=names[0] if names else None),files


def sequence_view(run,sequence):
    if not run or not sequence:
        return 'Wybierz sekwencję.',None,gr.Slider(value=0),{}
    folder = resolve(run,sequence)
    with np.load(folder/'poses.npz',allow_pickle=False) as data:
        n = len(data['timestamps'])
        metadata = json.loads(str(data['metadata_json']))
    audit = read(folder/'correction_reference_audit.json') if (folder/'correction_reference_audit.json').exists() else {}
    evidence = read(folder/'explanations.json') if (folder/'explanations.json').exists() else {}
    counts = {r['constraint']:r.get('local_evidence',{}).get('counts_joint_frames',{}) for r in evidence.get('constraints',[])}
    text = f'### {sequence}\nOsoba: `{metadata.get("subject_id","?")}` · {n} klatek.'
    if audit.get('available'):
        delta = audit.get('mean_error_delta_deg')
        text += f'\n\n**Zmiana MAE kolana adaptive − raw: {delta:+.4f}°**' if delta is not None else '\n\nBrak próbek do porównania błędu.'
        text += f' · pogorszone o >1°: **{audit["worsened_samples_over_1_deg"]}** · wyłączone: **{audit["excluded_knee_samples"]}**.'
    else:
        text += '\n\nBrak osobnego audytu referencyjnego dla tego przebiegu.'
    return text,str(folder/'comparison.png'),gr.Slider(minimum=0,maximum=max(1,n-1),value=0,step=1),counts


def frame_view(run,sequence,frame,method):
    if not run or not sequence: return None
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    folder = resolve(run,sequence)
    if method not in ('raw','smoothing','fixed','adaptive'):
        raise ValueError('Nieznana metoda')
    with np.load(folder/'poses.npz',allow_pickle=False) as data:
        index = int(np.clip(frame or 0,0,len(data['timestamps'])-1))
        raw,corrected = data['prepared'][index],data[method][index]
        accepted = bool(data[method+'_accepted'][index])
        stamp = data['timestamps'][index]
    fig = plt.figure(figsize=(7,4.8))
    ax = fig.add_subplot(111,projection='3d')
    for points,color,label in ((raw,'#94a3b8','raw'),(corrected,'#087f8c',method)):
        for i,(a,b) in enumerate(EDGES):
            ax.plot(points[[a,b],0],points[[a,b],2],points[[a,b],1],color=color,linewidth=2,label=label if i==0 else None)
    all_points = np.concatenate([raw,corrected]); finite = all_points[np.isfinite(all_points).all(1)]
    if len(finite):
        center = (finite.max(0)+finite.min(0))/2
        radius = max(float(np.ptp(finite,axis=0).max())/2,.1)
        ax.set(xlim=(center[0]-radius,center[0]+radius),ylim=(center[2]-radius,center[2]+radius),zlim=(center[1]-radius,center[1]+radius))
    ax.set(xlabel='X',ylabel='Z',zlabel='Y',title=f'{stamp:.2f} s · klatka {index} · '+('zaakceptowana' if accepted else 'fallback / brak danych'))
    ax.set_box_aspect((1,1,1)); ax.legend(); fig.tight_layout()
    plt.close(fig)
    return fig


def events_view(run,sequence,status,joint):
    if not run or not sequence: return [],'Wybierz sekwencję.'
    folder = resolve(run,sequence)
    path = folder/'explanations.json'
    if not path.exists(): return [],'Ten przebieg nie zawiera wyjaśnień.'
    records = read(path).get('constraints',[])
    events = [(r['constraint'],e) for r in records for e in r.get('local_evidence',{}).get('events',[])
              if (status=='Wszystkie' or e['status']==status) and (joint=='Wszystkie' or e['joint']==joint)]
    events.sort(key=lambda pair:pair[1]['peak_influence_shank'] or 0,reverse=True)
    rows = [[term,e['joint'],e['status'],e['start_seconds'],e['last_sample_seconds'],e['peak_influence_shank'],e['message']] for term,e in events[:500]]
    return rows,f'Pasujące fragmenty: {len(events)}. Pokazano {len(rows)}; sortowanie według wpływu. Jednostka wpływu: długość podudzia.'


def build_research():
    from poseproto.data import JOINTS
    gr.Markdown('## Laboratorium M2–M4\nPrzegląd ukończonych eksperymentów: porównanie metod, korekty i sprawdzalność wyjaśnień.')
    with gr.Row():
        choice = gr.Dropdown(choices=list(catalog()),label='Zapisany eksperyment')
        refresh = gr.Button('Odśwież listę')
    info = gr.Markdown('Wybierz eksperyment. Dane wczytują się z lokalnych, ukończonych przebiegów.')
    with gr.Accordion('Jak czytać etapy i wyniki',open=False):
        gr.Markdown('**M2/M3:** wspólny format, audyt, strojenie DEV i zamrożenie. **M4:** korekta, niepewność, interwencje i kontrprzykłady.\n\n'
                    '`supported` = wpływ zgodny z kontrolami; `ambiguous` = niejednoznaczny; `unverifiable` = brak danych lub błąd solvera; `no_effect` = poniżej progu numerycznego.\n\n'
                    'M1 i walidacja na Fit3D pozostają otwarte. Dane syntetyczne nie uzasadniają ocen poprawności ćwiczenia. '
                    'Widok 3D porównuje obserwację z korektą; referencja i przedziały niepewności znajdują się na wykresie pomiarów. '
                    'Historyczne wyniki pozostają dostępne także po zmianie kodu; samo ich przeglądanie nie oznacza ponownej weryfikacji hashy.')
    with gr.Accordion('Porównanie czterech metod — tabela wyników',open=False):
        metrics = gr.Dataframe(headers=['Sekwencja','Metoda','MAE kolana [°]','SN-MPJPE','Błąd ROM [°]','Fallback [klatki]'],interactive=False)
    sequence = gr.Dropdown(label='Sekwencja / przypadek')
    detail = gr.Markdown()
    with gr.Row():
        method = gr.Dropdown(['raw','smoothing','fixed','adaptive'],value='adaptive',label='Metoda na szkielecie')
        frame = gr.Slider(0,119,value=0,step=1,label='Klatka — przesuń, aby obejrzeć korektę')
    skeleton = gr.Plot(label='Obserwacja i wynik korekty')
    chart = gr.Image(label='Kąty, referencja, niepewność i korekta',type='filepath',interactive=False)
    with gr.Row():
        status = gr.Dropdown(['Wszystkie','supported','ambiguous','unverifiable','no_effect'],value='Wszystkie',label='Status wyjaśnienia')
        joint = gr.Dropdown(['Wszystkie']+list(JOINTS[1:]),value='Wszystkie',label='Staw')
    event_info = gr.Markdown()
    events = gr.Dataframe(headers=['Więz','Staw','Status','Od [s]','Ostatnia próbka [s]','Wpływ','Wyjaśnienie'],interactive=False,wrap=True)
    counts = gr.JSON(label='Liczności staw × klatka, osobno dla więzów',open=False)
    files = gr.File(label='Pobierz raport i wyniki eksperymentu',file_count='multiple',interactive=False)
    def initialize():
        options = list(catalog())
        if not options:
            return gr.Dropdown(choices=[],value=None),'Brak ukończonych eksperymentów. Uruchom `python -m experiments demo --out outputs/research`.',[],gr.Dropdown(choices=[],value=None),[], '',None,gr.Slider(value=0),{},None,[],'Brak wyników.','adaptive','Wszystkie','Wszystkie'
        selected = options[0]
        info_value,table_value,seq_update,file_values = run_view(selected)
        seq = sequences(resolve(selected))[0]
        detail_value,chart_value,frame_update,count_values = sequence_view(selected,seq)
        event_values,event_text = events_view(selected,seq,'Wszystkie','Wszystkie')
        return gr.Dropdown(choices=options,value=selected),info_value,table_value,seq_update,file_values,detail_value,chart_value,frame_update,count_values,frame_view(selected,seq,0,'adaptive'),event_values,event_text,'adaptive','Wszystkie','Wszystkie'
    initial_outputs = [choice,info,metrics,sequence,files,detail,chart,frame,counts,skeleton,events,event_info,method,status,joint]
    refresh.click(initialize,outputs=initial_outputs)
    choice.change(run_view,choice,[info,metrics,sequence,files]).then(sequence_view,[choice,sequence],[detail,chart,frame,counts]).then(frame_view,[choice,sequence,frame,method],skeleton).then(events_view,[choice,sequence,status,joint],[events,event_info])
    sequence.input(sequence_view,[choice,sequence],[detail,chart,frame,counts]).then(frame_view,[choice,sequence,frame,method],skeleton).then(events_view,[choice,sequence,status,joint],[events,event_info])
    frame.change(frame_view,[choice,sequence,frame,method],skeleton,trigger_mode='always_last')
    method.input(frame_view,[choice,sequence,frame,method],skeleton)
    for control in (status,joint): control.input(events_view,[choice,sequence,status,joint],[events,event_info])
    return initialize,initial_outputs
