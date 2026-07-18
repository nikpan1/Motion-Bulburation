"""Local Python web UI. Start with python -m video_poc.app."""
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GRADIO_ANALYTICS_ENABLED','False')
os.environ.setdefault('HF_HUB_DISABLE_TELEMETRY','1')
os.environ.setdefault('GRADIO_TEMP_DIR',str(ROOT/'.gradio-cache'))
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))

import gradio as gr
from .service import analyze,OUTPUTS
from .comparison import PROFILES
from .video import probe
from .setup_model import MODEL

CSS = '''
.gradio-container {max-width: 1220px !important; margin: auto;}
#hero {padding: 22px 24px; border-radius: 18px; background: linear-gradient(110deg,#103e44,#176965); color: white; margin-bottom: 12px;}
#hero h1, #hero p {color: white !important;}
#hero h1 {font-size: 30px; letter-spacing:-0.8px;}
#analyze {min-height: 50px; font-size: 17px;}
footer {display:none !important;}
'''


def video_info(path):
    if not path:
        return 'Wybierz plik MP4, MOV lub AVI.',0,0
    try:
        info = probe(path)
        return f"{info['duration']:.2f} s · {info['fps']:.1f} kl./s · {info['width']} × {info['height']}",0,round(min(info['duration'],60),3)
    except ValueError as error:
        raise gr.Error(str(error)) from error


def run(query,reference,qs,qe,rs,re,profile,alignment,fps,progress=gr.Progress()):
    yield 'Trwa analiza wybranych fragmentów…',None,None,[],None,None
    try:
        data = analyze(query,reference,qs,qe,rs,re,profile,alignment,fps,
                       lambda value,label:progress(value,desc=label))
        folder = data['folder']
        yield data['markdown'],str(folder/'comparison.mp4'),str(folder/'comparison.png'),data['table'],str(folder/'analysis.zip'),data['result']
    except (ValueError,OSError,RuntimeError) as error:
        raise gr.Error(str(error)) from error


def build():
    with gr.Blocks(title='Motion Compare · POC',analytics_enabled=False) as app:
        gr.Markdown('# Motion Compare\nNagrania, korekty i wyjaśnienia. Aktualne wyniki prototypu w jednym miejscu.',elem_id='hero')
        from .research import build_research
        with gr.Tabs():
            with gr.Tab('Laboratorium M2–M4'):
                refresh_research,research_choice = build_research()
            with gr.Tab('Porównaj dwa filmy'):
                gr.Markdown('**1. Wgraj filmy → 2. Wybierz to samo powtórzenie → 3. Porównaj.** '
                            'Nagrywaj jedną osobę, z podobnego ustawienia nieruchomej kamery. Analiza działa lokalnie na tym komputerze.')
                if not MODEL.exists():
                    gr.Markdown('**Brak wag modelu.** Uruchom w katalogu prototype: `..\\.venv-video\\Scripts\\python.exe -m video_poc.setup_model`.')
                with gr.Row():
                    with gr.Column():
                        query = gr.Video(label='Twoje wykonanie',sources=['upload'],height=300,include_audio=True)
                        qi = gr.Markdown('Wybierz plik MP4, MOV lub AVI.')
                        with gr.Row():
                            qs = gr.Number(label='Początek [s]',value=0,minimum=0)
                            qe = gr.Number(label='Koniec [s] · 0 = do końca',value=0,minimum=0)
                    with gr.Column():
                        reference = gr.Video(label='Nagranie wzorcowe',sources=['upload'],height=300,include_audio=True)
                        ri = gr.Markdown('Wybierz plik MP4, MOV lub AVI.')
                        with gr.Row():
                            rs = gr.Number(label='Początek wzorca [s]',value=0,minimum=0)
                            re = gr.Number(label='Koniec wzorca [s] · 0 = do końca',value=0,minimum=0)
                with gr.Row():
                    profile = gr.Dropdown(list(PROFILES),value='Kończyny dolne i tułów',label='Co porównujemy?')
                    alignment = gr.Dropdown(['Dopasowanie przebiegu (DTW)','Czas względny'],value='Dopasowanie przebiegu (DTW)',label='Dopasowanie nagrań')
                    fps = gr.Slider(6,20,value=12,step=1,label='Dokładność czasowa [próbek/s]')
                gr.Markdown('Wybierz maksymalnie 60 s. Do pierwszej próby najlepiej użyć jednego pełnego powtórzenia w obu filmach. '
                            'Dopasowanie DTW wyrównuje przebieg; czas wykonania jest pokazany osobno.')
                button = gr.Button('Porównaj wykonanie ze wzorcem',variant='primary',elem_id='analyze')
                sample_dir = ROOT/'samples'/'clips'
                sample_pairs = [('squat_weighted','Kończyny dolne i tułów'),
                                ('squat_single','Kończyny dolne i tułów'),
                                ('pushups','Kończyny górne i tułów')]
                available = [[str(sample_dir/f'{name}_a.mp4'),str(sample_dir/f'{name}_b.mp4'),group]
                             for name,group in sample_pairs
                             if (sample_dir/f'{name}_a.mp4').exists() and (sample_dir/f'{name}_b.mp4').exists()]
                if available:
                    gr.Examples(available,inputs=[query,reference,profile],cache_examples=False,
                                label='Szybki start — kliknij parę, potem Porównaj',examples_per_page=3)
                    gr.Markdown('**Przykłady:** przysiad ze sztangą — FitnessScape, CC BY 3.0; '
                                'przysiad na jednej nodze — RickyBennison, CC BY-SA 4.0; '
                                'pompki na kolanach — CDC, domena publiczna. '
                                'Klipy przycięto i przekodowano bez dźwięku; porównują powtórzenia tej samej osoby. '
                                'Źródła i licencje: `prototype/samples/README.md`. Nie są to etykietowane pary poprawne/błędne.')
                with gr.Tabs():
                    with gr.Tab('Feedback'):
                        feedback = gr.Markdown('Po analizie zobaczysz największe różnice i przedziały czasu do obejrzenia.')
                        paired = gr.Video(label='Porównanie ze szkieletami · lewe: Twoje, prawe: wzorzec',height=430,interactive=False)
                    with gr.Tab('Pomiary'):
                        chart = gr.Image(label='Przebiegi kątów',type='filepath',interactive=False)
                        table = gr.Dataframe(headers=['Pomiar','Śr. różnica [°]','Twój ROM [°]','ROM wzorca [°]','Pokrycie [%]'],interactive=False)
                    with gr.Tab('Eksport'):
                        download = gr.File(label='Pobierz raport, wideo, szkielety i pomiary',interactive=False)
                        raw = gr.JSON(label='Pełny wynik i pochodzenie danych',open=False)
                    with gr.Tab('Jak czytać wynik'):
                        gr.Markdown('''### Co mówi feedback?
        Opisuje różnice geometryczne względem wskazanego nagrania. Każdy komunikat ma pomiar i fragment czasu.
        Wybór wzorca należy do Ciebie; sam fakt podobieństwa nie potwierdza poprawności ćwiczenia.

        ### Co działa w tej wersji?
        Rzeczywista estymacja pozy z filmu, pomiary, dopasowanie czasu, ranking różnic i lokalny raport.
        Zakres pomiarów jest wspólny dla ćwiczeń — nie ma katalogu reguł „jeśli przysiad, to…”.

        ### A uczony feedback?
        Poprzedni model pojęć został wytrenowany na danych syntetycznych. Nie stosujemy jego ocen do filmów ludzi.
        Włączenie normatywnej oceny wymaga danych eksperckich i kalibracji dla używanego estymatora.

        ### Warunki nagrania
        Jedna osoba, widoczne oceniane stawy, nieruchoma kamera i podobny widok w obu nagraniach.
        Pochylenie tułowia jest mierzone w płaszczyźnie obrazu. Pozostałe kąty pochodzą z estymowanych punktów 3D.
        Niska widoczność powoduje pominięcie pomiaru. Niepewne punkty nie są traktowane jako pewny błąd wykonania.

        ### Gdzie są dane?
        Analiza nie wysyła filmów do zewnętrznego API. Pliki wejściowe są kopiowane do lokalnego cache Gradio,
        a wyniki pozostają w `prototype/outputs/video`. Automatyczne usuwanie nie jest włączone.
        ''')
                query.change(video_info,query,[qi,qs,qe],api_name=False)
                reference.change(video_info,reference,[ri,rs,re],api_name=False)
                for control in (query,reference,qs,qe,rs,re,profile,alignment,fps):
                    control.change(lambda:('Ustawienia zmienione. Uruchom porównanie dla aktualnych danych.',None,None,[],None,None),
                                   outputs=[feedback,paired,chart,table,download,raw],api_name=False,queue=False)
                button.click(run,[query,reference,qs,qe,rs,re,profile,alignment,fps],
                             [feedback,paired,chart,table,download,raw],api_name='compare',concurrency_limit=1)
        app.load(refresh_research,outputs=research_choice)
    return app


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=7860)
    args = parser.parse_args()
    OUTPUTS.mkdir(parents=True,exist_ok=True)
    build().queue(max_size=4).launch(server_name='127.0.0.1',server_port=args.port,share=False,
        inbrowser=False,show_error=True,max_file_size='1gb',allowed_paths=[str(ROOT/'outputs')],
        theme=gr.themes.Soft(primary_hue='teal'),css=CSS,footer_links=[],enable_monitoring=False)


if __name__=='__main__':
    main()
