"""Reference-conditioned descriptive feedback, not a learned clinical assessor.

Feature definitions are declarative. The same alignment, ranking and renderer
work for every feature/profile. No exercise-specific correctness thresholds.
"""
import numpy as np

FEATURES = [
    {'id':'left_knee','label':'Zgięcie lewego kolana','kind':'flexion','joints':[23,25,27],'group':'lower'},
    {'id':'right_knee','label':'Zgięcie prawego kolana','kind':'flexion','joints':[24,26,28],'group':'lower'},
    {'id':'left_hip','label':'Zgięcie lewego biodra','kind':'flexion','joints':[11,23,25],'group':'lower'},
    {'id':'right_hip','label':'Zgięcie prawego biodra','kind':'flexion','joints':[12,24,26],'group':'lower'},
    {'id':'left_elbow','label':'Zgięcie lewego łokcia','kind':'flexion','joints':[11,13,15],'group':'upper'},
    {'id':'right_elbow','label':'Zgięcie prawego łokcia','kind':'flexion','joints':[12,14,16],'group':'upper'},
    {'id':'left_shoulder','label':'Uniesienie lewego ramienia','kind':'angle','joints':[23,11,13],'group':'upper'},
    {'id':'right_shoulder','label':'Uniesienie prawego ramienia','kind':'angle','joints':[24,12,14],'group':'upper'},
    {'id':'trunk_image','label':'Pochylenie tułowia w obrazie','kind':'image_tilt','joints':[11,12,23,24],'group':'trunk'},
]
PROFILES = {'Całe ciało':{'lower','upper','trunk'},'Kończyny dolne i tułów':{'lower','trunk'},'Kończyny górne i tułów':{'upper','trunk'}}


def measure(track,profile='Całe ciało',visibility=.5):
    selected = [f for f in FEATURES if f['group'] in PROFILES[profile]]
    values, qualities = [],[]
    for feature in selected:
        js = feature['joints']
        quality = np.min(track.confidence[:,js],axis=1)
        if feature['kind']=='image_tilt':
            torso = (track.image[:,11]+track.image[:,12]-track.image[:,23]-track.image[:,24])/2
            # Account for aspect ratio; normalized x/y are not isotropic coordinates.
            torso = torso*np.array([track.frames[0].shape[1],track.frames[0].shape[0]])
            norms = np.linalg.norm(torso,axis=1)
            cosine = np.divide(-torso[:,1],norms,out=np.full(len(norms),np.nan),where=norms>1e-8)
            angle = np.degrees(np.arccos(np.clip(cosine,-1,1)))
        else:
            a = track.world[:,js[0]]-track.world[:,js[1]]
            b = track.world[:,js[2]]-track.world[:,js[1]]
            norms = np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)
            cosine = np.divide(np.sum(a*b,axis=1),norms,out=np.full(len(norms),np.nan),where=norms>1e-10)
            angle = np.degrees(np.arccos(np.clip(cosine,-1,1)))
            if feature['kind']=='flexion':
                angle = 180-angle
        angle[quality<visibility] = np.nan
        values.append(angle)
        qualities.append(quality)
    return np.array(values).T,np.array(qualities).T,selected


def dtw_mapping(query,reference,band=.2):
    """Constrained monotone matching; NaNs never become measurements.

    Missing comparisons have a high cost. Normalized time penalty and step
    penalty discourage hiding deviations through unconstrained time warping.
    """
    n,m = len(query),len(reference)
    cost = np.full((n+1,m+1),np.inf)
    back = np.zeros((n,m),np.uint8)
    cost[0,0] = 0
    for i in range(n):
        for j in range(max(0,int((i/max(1,n-1)-band)*(m-1))),min(m,int((i/max(1,n-1)+band)*(m-1))+2)):
            valid = np.isfinite(query[i]) & np.isfinite(reference[j])
            local = float(np.mean(np.abs(query[i,valid]-reference[j,valid]))/45) if valid.any() else 2.
            local += .1*abs(i/max(1,n-1)-j/max(1,m-1))
            candidates = [cost[i,j],cost[i,j+1]+.05,cost[i+1,j]+.05]
            step = int(np.argmin(candidates))
            cost[i+1,j+1] = local+candidates[step]
            back[i,j] = step
    if not np.isfinite(cost[-1,-1]):
        raise ValueError('Nie udało się dopasować fragmentów. Wybierz to samo powtórzenie w obu filmach.')
    path = []
    i,j = n-1,m-1
    while i>=0 and j>=0:
        path.append((i,j))
        step = back[i,j]
        i-=int(step in (0,1))
        j-=int(step in (0,2))
    mapping = np.zeros(n,dtype=int)
    path.reverse()
    for index in range(n):
        matches = [b for a,b in path if a==index]
        mapping[index] = int(np.median(matches)) if matches else mapping[max(0,index-1)]
    return mapping


def compare(query,reference,profile='Całe ciało',alignment='Dopasowanie przebiegu (DTW)',visibility=.5):
    if profile not in PROFILES or alignment not in ('Dopasowanie przebiegu (DTW)','Czas względny'):
        raise ValueError('Nieznany profil lub sposób dopasowania.')
    q,qc,definitions = measure(query,profile,visibility)
    r,rc,_ = measure(reference,profile,visibility)
    usable = np.mean(np.isfinite(q),axis=0)>=.6
    usable &= np.mean(np.isfinite(r),axis=0)>=.6
    if usable.sum()<2:
        raise ValueError('Za mało wiarygodnych pomiarów wspólnych dla obu nagrań. Pokaż całą sylwetkę, wybierz krótszy fragment lub odpowiedni zakres ciała.')
    if alignment=='Dopasowanie przebiegu (DTW)':
        mapping = dtw_mapping(q[:,usable],r[:,usable])
    else:
        mapping = np.round(np.linspace(0,len(r)-1,len(q))).astype(int)
    matched = r[mapping]
    rows = []
    for k,definition in enumerate(definitions):
        valid = np.isfinite(q[:,k])&np.isfinite(matched[:,k])
        if not usable[k] or valid.mean()<.5:
            continue
        delta = q[:,k]-matched[:,k]
        # The largest 0.5s local mean discrepancy, using only actually observed samples.
        window = max(1,int(round(.5/np.median(np.diff(query.times)))))
        kernel = np.ones(min(window,len(q)))
        counts = np.convolve(valid.astype(float),kernel,'same')
        sums = np.convolve(np.where(valid,abs(delta),0),kernel,'same')
        local = np.divide(sums,counts,out=np.full(len(q),-np.inf),where=counts>=max(1,len(kernel)*.6))
        peak = int(np.argmax(local)) if np.isfinite(local).any() else int(np.flatnonzero(valid)[0])
        first,last = max(0,peak-len(kernel)//2),min(len(q)-1,peak+len(kernel)//2)
        signed = float(np.mean(delta[valid]))
        row = dict(definition,mae_deg=float(np.mean(abs(delta[valid]))),signed_mean_deg=signed,
                   query_rom_deg=float(np.ptp(q[np.isfinite(q[:,k]),k])),
                   reference_rom_deg=float(np.ptp(r[np.isfinite(r[:,k]),k])),
                   coverage=float(valid.mean()),visibility_mean=float(np.mean(np.minimum(qc[valid,k],rc[mapping[valid],k]))),
                   query_interval=[float(query.times[first]),float(query.times[last])],
                   reference_interval=[float(reference.times[mapping[first]]),float(reference.times[mapping[last]])],
                   query_mean_deg=float(np.mean(q[valid,k])),reference_mean_deg=float(np.mean(matched[valid,k])))
        row['text'] = (f"{definition['label']}: średnia różnica względem wzorca wynosi {row['mae_deg']:.1f}°. "
            f"Średnia wartość w Twoim wykonaniu: {row['query_mean_deg']:.1f}°, we wzorcu po dopasowaniu: {row['reference_mean_deg']:.1f}°. "
            f"Sprawdź fragment {row['query_interval'][0]:.2f}–{row['query_interval'][1]:.2f} s "
            f"(wzorzec {row['reference_interval'][0]:.2f}–{row['reference_interval'][1]:.2f} s).")
        rows.append(row)
    if not rows:
        raise ValueError('Dopasowane fragmenty nie mają wystarczającego pokrycia pomiarami.')
    rows.sort(key=lambda row:row['mae_deg'],reverse=True)
    qt = float(query.times[-1]-query.times[0])
    rt = float(reference.times[-1]-reference.times[0])
    result = {'mode':'descriptive_reference_comparison','alignment':alignment,'profile':profile,
              'mean_angular_difference_deg':float(np.mean([v['mae_deg'] for v in rows])),
              'query_duration_s':qt,'reference_duration_s':rt,'duration_ratio':qt/rt,
              'mean_measurement_coverage':float(np.mean([v['coverage'] for v in rows])),
              'features':rows,'unavailable_features':[v['label'] for v in definitions if v['id'] not in {r['id'] for r in rows}],
              'mapping':mapping.tolist(),'query_timestamps':query.times.tolist(),
              'matched_reference_timestamps':reference.times[mapping].tolist(),
              'limitations':['Różnica względem jednego wzorca nie oznacza błędu techniki.',
                'Wynik zależy od widoku kamery, widoczności, wyboru fragmentu i estymacji pozy.',
                'Visibility nie jest skalibrowanym prawdopodobieństwem poprawności.',
                'DTW może zmniejszać różnice czasowe; czasy oryginalnych fragmentów są raportowane osobno.',
                'Kąty są pomiarami geometrycznymi, nie pełnymi kątami anatomicznymi.']}
    return result,q,matched,definitions,mapping
