import argparse
from pathlib import Path
from .workflow import audit,tune,freeze,run_frozen,write_json,fresh


def demo(out):
    from poseproto.synthetic import squat
    from poseproto.data import save_sequence
    root = fresh(out)
    data = root/'data'
    data.mkdir()
    records = []
    roles = ['dev']*4+['cal_weight','cal_output']+['test']*3
    for i,role in enumerate(roles):
        for repeat in range(2):
            identifier = f'person_{i:02d}_rep_{repeat}'
            sequence = squat(f'person_{i:02d}',role,20261003+10*i+repeat,frames=120,missing=role=='test' and repeat==1)
            sequence.metadata['sequence_id'] = identifier
            save_sequence(data/f'{identifier}.npz',sequence)
            records.append({'path':f'data/{identifier}.npz','subject_id':sequence.metadata['subject_id'],
                            'sequence_id':identifier,'split':role})
    manifest = root/'dataset.json'
    write_json(manifest,{'schema_version':1,'dataset_release':'synthetic-engineering-check-v1','sequences':records,
        'review':{'note':'Synthetic generator; not human-reviewed real reference data'}})
    write_json(root/'audit.json',audit(manifest))
    print('DEV-only parameter selection...',flush=True)
    write_json(root/'selection.json',tune(manifest))
    freeze(manifest,root/'selection.json',root/'frozen.json')
    print(run_frozen(root/'frozen.json',root/'evaluation'),flush=True)


def main():
    parser = argparse.ArgumentParser(description='Audited, frozen pose research experiments')
    sub = parser.add_subparsers(dest='command',required=True)
    for action in ('demo','stress','audit','tune','freeze','run'):
        p = sub.add_parser(action)
        p.add_argument('--out',required=True)
        if action in ('audit','tune','freeze'):
            p.add_argument('--manifest',required=True)
        if action=='freeze':
            p.add_argument('--selection',required=True)
        if action=='run':
            p.add_argument('--frozen',required=True)
    args = parser.parse_args()
    try:
        if args.command=='demo':
            demo(args.out)
        elif args.command=='stress':
            from .stress import run
            print(run(args.out))
        elif args.command=='run':
            print(run_frozen(args.frozen,args.out))
        elif args.command=='freeze':
            freeze(args.manifest,args.selection,args.out)
        else:
            if Path(args.out).exists():
                raise ValueError('Output exists; choose a new path')
            result = audit(args.manifest) if args.command=='audit' else tune(args.manifest)
            Path(args.out).parent.mkdir(parents=True,exist_ok=True)
            write_json(args.out,result)
            if args.command=='audit' and not result['technical_pass']:
                parser.exit(2,'Audit failed; details saved in report\n')
    except (ValueError,OSError,KeyError) as error:
        parser.exit(2,f'Error: {error}\n')


if __name__=='__main__':
    main()
