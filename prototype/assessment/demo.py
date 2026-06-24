"""Synthetic labels are interventions in a toy generator, NOT expert judgements."""
from pathlib import Path
import numpy as np
from poseproto.data import Sequence, JOINTS, save_sequence
from .core import write_json


def generate(root, seed=20261003, exercise='toy_squat'):
    root = Path(root)
    root.mkdir(parents=True,exist_ok=True)
    data = root/'data'
    data.mkdir()
    package = {'exercise':exercise,'variant':'demonstration','standard_version':'synthetic-v1',
               'synthetic':True,'coordinate_system':'synthetic_world_x_right_y_up_z_forward',
               'up_axis':1,'up_sign':1,'phases':['descent','ascent'],
               'concepts':[
                   {'id':'reduced_range','label':'mniejszy zakres zgięcia','description':'Zakres jest mniejszy względem zaakceptowanych wzorców tego zadania.'},
                   {'id':'side_difference','label':'różnica między stronami','description':'Przebieg lewej i prawej strony odbiega od wzorców symetrycznych.'},
                   {'id':'trunk_tilt','label':'większe pochylenie tułowia','description':'Tułów jest bardziej pochylony względem wzorców tego zadania.'}]}
    rng = np.random.default_rng(seed)
    records = []
    # Multiple repetitions per subject; all repetitions stay in one split.
    for role, count in [('train',12),('dev',4),('calibration',6),('test',6)]:
        for subject in range(count):
            limb = rng.uniform(.38,.47)
            for rep in range(5):
                n = 80
                t = np.linspace(0,rng.uniform(2.3,3.8),n)
                phase = np.sin(np.linspace(0,np.pi,n))**2
                severity = np.zeros(3)
                if rep:
                    severity[(rep-1)%3] = rng.uniform(.45,.9)
                    if rep==4:
                        severity[2] = rng.uniform(.4,.8)
                depth = rng.uniform(.97,1.03)*(1-.55*severity[0])
                angles = np.column_stack([phase*depth, phase*depth*(1-.5*severity[1])])
                p = np.zeros((n,17,3))
                for sign,(hip,knee,ankle),col in [(1,(1,2,3),0),(-1,(4,5,6),1)]:
                    a,b = .48*angles[:,col],angles[:,col]
                    p[:,ankle] = [sign*.13,0,0]
                    p[:,knee] = p[:,ankle]+np.column_stack([np.zeros(n),limb*np.cos(a),limb*np.sin(a)])
                    p[:,hip] = p[:,knee]+np.column_stack([np.zeros(n),limb*np.cos(b),-limb*np.sin(b)])
                p[:,0] = (p[:,1]+p[:,4])/2
                lean = .1+(.32+.7*severity[2])*phase
                up = np.column_stack([np.zeros(n),np.cos(lean),np.sin(lean)])
                for j,length in [(7,.21),(8,.43),(9,.53),(10,.65)]:
                    p[:,j] = p[:,0]+length*up
                for sign,shoulder,elbow,wrist in [(-1,11,12,13),(1,14,15,16)]:
                    p[:,shoulder] = p[:,8]+[sign*.18,0,0]
                    p[:,elbow] = p[:,shoulder]+[sign*.05,-.24,.1]
                    p[:,wrist] = p[:,elbow]+[0,-.06,.24]
                truth = p.copy()
                p += rng.normal(0,.001,p.shape)
                name = f'{role}_{subject:02d}_{rep}'
                metadata = {'subject_id':f'{role}_{subject:02d}','sequence_id':name,'split':role,
                            'skeleton':'h36m17','joint_names':list(JOINTS),'unit':'m',
                            **{k:package[k] for k in ('exercise','variant','synthetic','coordinate_system')}}
                seq = Sequence(p,np.full((n,17),.95),t,metadata,truth)
                save_sequence(data/f'{name}.npz',seq)
                targets = phase[:,None]*severity
                records.append({'path':f'data/{name}.npz','split':role,
                                'phase_boundaries':[0,40,80], 'concept_targets':targets.tolist(),
                                'score':float(100-targets.mean(0)@np.array([45,35,30])),
                                'accepted_reference':rep==0})
    write_json(root/'package.json',package)
    write_json(root/'dataset.json',{'annotation_source':'synthetic injected deviations; not clinical or expert labels','records':records})
    return root/'package.json',root/'dataset.json'
