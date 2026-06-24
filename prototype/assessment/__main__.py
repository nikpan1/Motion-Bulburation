"""CLI: python -m assessment demo|train|run|evaluate|export-pose."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
from .core import (write_json,digest,validate_package,load_dataset,fit,infer,
                   representation,predict_concepts,assess,load_sequence)


def fresh(path):
    path = Path(path)
    if path.exists() and any(path.iterdir()):
        raise ValueError('Choose a new or empty output directory')
    path.mkdir(parents=True,exist_ok=True)
    return path


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def seal(model, package_path, dataset_path):
    model['provenance'] = {'package_sha256':digest(package_path),'dataset_manifest_sha256':digest(dataset_path),
        'python':sys.version,'numpy':np.__version__,
        'code_sha256':{p.name:digest(p) for p in Path(__file__).parent.glob('*.py')}}
    model['model_id'] = __import__('hashlib').sha256(json.dumps(model,sort_keys=True).encode()).hexdigest()
    return model


def report(result, model, sequence, out):
    from poseproto.report import plt
    out = fresh(out)
    result['model_id'] = model['model_id']
    write_json(out/'feedback.json',result)
    lines = ['# Ocena ruchu — prototyp', '', '**Dane syntetyczne; nie jest to ocena techniki człowieka.**' if result['synthetic'] else '**Eksperymentalny model; walidacja zależy od zbioru treningowego.**', '',f"Status: {result['status']}",'']
    if result['status']=='abstain':
        lines.append(f"Powód wstrzymania oceny: {result['reason']}")
    else:
        lines += [f"Ocena modelu: {result['score']:.1f}/100",'',result['message'],'']
        for item in result['feedback']:
            intervals = ', '.join('{:.2f}–{:.2f} s'.format(*s['seconds']) for s in item['intervals'])
            lines += [f"- {item['text']} Przedziały czasu: {intervals}. Po wyzerowaniu pojęcia: {item['score_without_concept']:.1f}/100.",'']
        curves = np.asarray(result['concept_curves'])
        times = np.interp(result['frame_indices'],np.arange(len(sequence.timestamps)),sequence.timestamps)
        fig, axes = plt.subplots(len(model['package']['concepts']),1,figsize=(10,7),sharex=True,squeeze=False)
        for j, definition in enumerate(model['package']['concepts']):
            ax = axes[j,0]
            ax.plot(times,curves[:,j],color='#007f78',label='predykcja nasilenia')
            radius = model['radii'][j]
            ax.fill_between(times,np.maximum(0,curves[:,j]-radius),np.minimum(1,curves[:,j]+radius),alpha=.2,color='#007f78',label='empiryczny przedział')
            ax.axhline(model['thresholds'][j],ls='--',color='#b46b00',label='próg z DEV')
            ax.set(title=definition['label'],ylim=(0,1),ylabel='nasilenie')
            ax.legend(loc='upper right',fontsize=7)
        axes[-1,0].set_xlabel('czas oryginalnej sekwencji [s]')
        fig.tight_layout()
        fig.savefig(out/'concepts.png',dpi=140)
        plt.close(fig)
        lines += ['![Przebieg pojęć](concepts.png)','',result['uncertainty_note']]
    lines += ['', 'Wyzerowanie pojęcia bada zachowanie modelu, nie dowodzi fizycznej wykonalności zmiany. Brak pewnego feedbacku nie potwierdza poprawności.', '',f"Model: `{model['model_id']}`"]
    (out/'report.md').write_text('\n'.join(lines),encoding='utf-8')


def evaluate(dataset,model):
    tests = [r for r in dataset if r['row']['split']=='test']
    if not tests:
        raise ValueError('No test records')
    forbidden = set(sum(model['subjects'].values(),[]))
    rows = []
    for r in tests:
        if r['sequence'].metadata['subject_id'] in forbidden:
            raise ValueError('Participant leakage into evaluation')
        result = infer(r['sequence'],r['row']['phase_boundaries'],model)
        # Ungated predictions enable evaluation of error even when feedback abstains.
        p = predict_concepts(representation(r['x'],r['duration'],model['bank']),model)
        score,_ = assess(p,model)
        encoded = representation(r['x'],r['duration'],model['bank'])
        baseline = model['direct_baseline']
        direct_score = 100*np.clip((((encoded-model['center'])/model['scale']).ravel()@baseline['weights'])+baseline['intercept'],0,1)
        positive = r['y'].max(0)>0
        announced = np.array([any(f['concept_id']==c['id'] for f in result['feedback']) for c in model['package']['concepts']])
        selected = p > np.asarray(model['thresholds'])
        truth = r['y']>0
        intersection = (selected&truth).sum(0)
        union = (selected|truth).sum(0)
        radius = np.asarray(model['radii'])
        rows.append({'subject':r['sequence'].metadata['subject_id'], 'sequence':r['sequence'].metadata['sequence_id'],
                     'score_mae':float(abs(score-r['row']['score'])), 'concept_mae':float(np.mean(abs(p-r['y']))),
                     'direct_baseline_score_mae':float(abs(direct_score-r['row']['score'])),
                     'assessed':result['status']=='assessed','tp':int((announced&positive).sum()),
                     'fp':int((announced&~positive).sum()),'fn':int((~announced&positive).sum()),
                     'temporal_iou_positive':float(np.mean(intersection[positive]/np.maximum(1,union[positive]))) if positive.any() else None,
                     'sequence_interval_coverage':float(np.mean(np.max(abs(p-r['y']),axis=0)<=radius)),
                     'distance_baseline_correct':bool((np.mean((r['x']-np.asarray(model['bank']['mean']))**2)>model['distance_threshold']) == positive.any())})
    people = []
    for subject in sorted({r['subject'] for r in rows}):
        subset = [r for r in rows if r['subject']==subject]
        metrics = {}
        for key in ('score_mae','concept_mae','direct_baseline_score_mae','assessed','temporal_iou_positive','sequence_interval_coverage','distance_baseline_correct'):
            values = [r[key] for r in subset if r[key] is not None]
            metrics[key] = float(np.mean(values)) if values else None
        tp,fp,fn = (sum(r[k] for r in subset) for k in ('tp','fp','fn'))
        metrics |= {'feedback_precision':tp/(tp+fp) if tp+fp else None,'feedback_recall':tp/max(1,tp+fn),'false_feedback_count':fp,'feedback_count':tp+fp}
        people.append({'subject':subject,**metrics})
    aggregate = {k:float(np.mean([p[k] for p in people if p[k] is not None])) if any(p[k] is not None for p in people) else None for k in people[0] if k!='subject'}
    return {'by_sequence':rows,'by_subject':people,'aggregate':aggregate,
            'limitations':'Synthetic labels in demo; no real validity. Abstention counted as false negative for recall. Precision undefined if no feedback. IoU is ungated; interval coverage uses sequence maximum residual. Distance baseline only detects any deviation; not a reason classifier.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command',required=True)
    demo = sub.add_parser('demo')
    demo.add_argument('--out',required=True)
    demo.add_argument('--seed',type=int,default=20261003)
    train = sub.add_parser('train')
    train.add_argument('--package',required=True)
    train.add_argument('--dataset',required=True)
    train.add_argument('--out',required=True)
    for action in ('run','evaluate'):
        cmd = sub.add_parser(action)
        cmd.add_argument('--model',required=True)
        cmd.add_argument('--out',required=True)
        if action=='run':
            cmd.add_argument('--input',required=True)
            cmd.add_argument('--phases',required=True,help='JSON array of manually annotated phase boundaries')
        else:
            cmd.add_argument('--dataset',required=True)
    export = sub.add_parser('export-pose')
    export.add_argument('--input',required=True,help='poseproto output poses.npz')
    export.add_argument('--method',choices=['raw','smoothing','fixed','adaptive'],required=True)
    export.add_argument('--metadata',required=True,help='JSON metadata with known exercise, variant and coordinate convention')
    export.add_argument('--out',required=True)
    args = parser.parse_args(argv)
    try:
        if args.command=='demo':
            from .demo import generate
            root = fresh(args.out)
            package_path,dataset_path = generate(root,args.seed)
            package = validate_package(read(package_path))
            dataset = load_dataset(dataset_path,package)
            print('Training temporal concepts; selecting on DEV; calibrating on separate participants...',flush=True)
            model = seal(fit(dataset,package),package_path,dataset_path)
            write_json(root/'model.json',model)
            evaluation = evaluate(dataset,model)
            write_json(root/'evaluation.json',evaluation)
            tests = [r for r in dataset if r['row']['split']=='test']
            # First test subject, all examples; no choosing a visually favourable test case.
            for r in tests[:5]:
                seq = r['sequence']
                report(infer(seq,r['row']['phase_boundaries'],model),model,seq,root/'reports'/seq.metadata['sequence_id'])
            index = ['# Demonstracja uczonego feedbacku','','Wyłącznie syntetyczne odchylenia; brak ocen ekspertów.','',f"Model: `{model['model_id']}`",'',f"Wyniki agregowane po osobach: `{json.dumps(evaluation['aggregate'],ensure_ascii=False)}`",'']
            index += [f"- [{r['sequence'].metadata['sequence_id']}](reports/{r['sequence'].metadata['sequence_id']}/report.md)" for r in tests[:5]]
            (root/'report.md').write_text('\n'.join(index),encoding='utf-8')
            print(json.dumps(evaluation['aggregate']),flush=True)
            print((root/'report.md').resolve())
        elif args.command=='train':
            out = fresh(args.out)
            package = validate_package(read(args.package))
            dataset = load_dataset(args.dataset,package)
            write_json(out/'model.json',seal(fit(dataset,package),args.package,args.dataset))
        elif args.command=='export-pose':
            from poseproto.data import Sequence,save_sequence
            out = Path(args.out)
            if out.exists() or out.suffix!='.npz':
                raise ValueError('Choose a new .npz output')
            with np.load(args.input,allow_pickle=False) as data:
                positions = data[args.method].copy()
                if f'{args.method}_accepted' in data:
                    positions[~data[f'{args.method}_accepted']] = np.nan
                sequence = Sequence(positions,data['confidence'],data['timestamps'],read(args.metadata))
                sequence.validate()
                out.parent.mkdir(parents=True,exist_ok=True)
                save_sequence(out,sequence)
        else:
            model = read(args.model)
            if model.get('schema_version')!=1:
                raise ValueError('Unknown model schema')
            validate_package(model['package'])
            if args.command=='run':
                seq = load_sequence(args.input)
                result = infer(seq,json.loads(args.phases),model)
                report(result,model,seq,args.out)
            else:
                out = fresh(args.out)
                write_json(out/'evaluation.json',evaluate(load_dataset(args.dataset,model['package']),model))
    except (ValueError,KeyError,OSError) as error:
        parser.exit(2,f'Error: {error}\n')


if __name__=='__main__':
    main()
