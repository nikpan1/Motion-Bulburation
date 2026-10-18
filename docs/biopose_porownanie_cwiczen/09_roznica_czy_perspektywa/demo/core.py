"""Małe eksperymenty mechanizmów, wyłącznie na danych syntetycznych.
Nie estymują pozy z RGB, nie zawierają reguł dla nazwanych ćwiczeń.
"""
from pathlib import Path
import os, json, argparse
os.environ.setdefault('MPLCONFIGDIR','/tmp/biopose-mpl')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.special import expit
from scipy.ndimage import gaussian_filter1d

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'#f7faf9','axes.facecolor':'#f7faf9','axes.labelcolor':'#253d4c','text.color':'#253d4c','svg.fonttype':'none'})
C=['#147a79','#de7954','#7188b6','#a99a62']

def base(t):
    return np.stack([np.sin(np.pi*t),np.sin(2*np.pi*t),np.cos(np.pi*t),np.sin(np.pi*t)**2],axis=-1)

def dtw(a,b):
    n,m=len(a),len(b)
    cost=((a[:,None,:]-b[None,:,:])**2).mean(-1)
    d=np.full((n+1,m+1),np.inf);d[0,0]=0
    back=np.zeros((n,m),np.int8)
    for i in range(n):
        for j in range(m):
            v=[d[i,j],d[i,j+1],d[i+1,j]];k=int(np.argmin(v))
            d[i+1,j+1]=cost[i,j]+v[k];back[i,j]=k
    i,j=n-1,m-1;p=[]
    while i>=0 and j>=0:
        p.append((i,j));k=back[i,j]
        if k==0:i-=1;j-=1
        elif k==1:i-=1
        else:j-=1
    p=np.array(p[::-1]);mapping=np.array([p[p[:,0]==i,1].mean() for i in range(n)])
    return mapping,cost,p

def alignment(rng):
    t=np.linspace(0,1,100);u=np.linspace(0,1,135);phase=u**1.45
    ref=base(t);clean=base(phase);user=clean+rng.normal(0,.012,clean.shape)
    mask=(phase>.55)&(phase<.78);user[mask,1]+=.30*np.sin(np.pi*(phase[mask]-.55)/.23)
    mapping,cost,path=dtw(ref,user);matched=np.stack([np.interp(mapping,np.arange(len(u)),user[:,j]) for j in range(4)],-1)
    linear=np.stack([np.interp(t,u,user[:,j]) for j in range(4)],-1)
    truephase=np.interp(mapping,np.arange(len(u)),phase)
    mse=(matched-ref)**2
    peak=int(np.argmax(mse.mean(0)))
    m={'same_time_rmse':float(np.sqrt(np.mean((linear-ref)**2))),'aligned_rmse':float(np.sqrt(np.mean(mse))),'phase_mae':float(np.mean(abs(t-truephase))),'largest_residual_channel':peak,'true_fault_channel':1,'time_ratio':float((len(u)-1)/(len(t)-1)),'note':'DTW jest komponentem klasycznym; nie wytrenowano encodera TCC/CARL. Jednostki umowne.'}
    fig,ax=plt.subplots(1,3,figsize=(14,4),layout='constrained')
    ax[0].plot(t,ref[:,1],label='wzorzec',c=C[0]);ax[0].plot(u,user[:,1],label='użytkownik',c=C[1]);ax[0].set(title='Dwa nagrania: inne tempo',xlabel='Względny czas',ylabel='Kanał ruchu [j.u.]');ax[0].legend()
    ax[1].imshow(cost,origin='lower',aspect='auto',cmap='Blues');ax[1].plot(path[:,1],path[:,0],c=C[1]);ax[1].set(title='Ścieżka korespondencji DTW',xlabel='Klatka użytkownika',ylabel='Klatka wzorca')
    im=ax[2].imshow(np.sqrt(mse).T,aspect='auto',origin='lower',cmap='YlOrRd');ax[2].set(title='Pozostała różnica po dopasowaniu',xlabel='Klatka wzorca',ylabel='Kanał ruchu');fig.colorbar(im,ax=ax[2],label='Różnica [j.u.]')
    return m,dict(reference=ref,user=user,phase=phase,mapping=mapping,cost=cost,path=path),fig

def counterfactual(rng):
    t=np.linspace(0,1,64);ref=base(t);d=ref.size
    styles=np.zeros((3,64,4))
    styles[0,:,0]=.15*np.sin(np.pi*t);styles[1,:,2]=.12*np.sin(2*np.pi*t);styles[2,:,3]=.10*np.sin(np.pi*t)
    train=ref.ravel()+rng.normal(size=(180,3))@styles.reshape(3,d)+rng.normal(0,.004,(180,d))
    mean=train.mean(0);_,_,v=np.linalg.svd(train-mean,full_matrices=False);v=v[:3]
    acceptable=ref+.8*styles[0]-.5*styles[1]+.4*styles[2]
    user=acceptable.copy();user[:,1]+=.5*np.exp(-((t-.62)/.10)**2)
    projected=mean+((user.ravel()-mean)@v.T)@v
    residual=(user.ravel()-projected).reshape(64,4)
    energy=np.mean(residual**2,axis=0);channel=int(np.argmax(energy))
    edited=user.copy();edited[:,channel]-=gaussian_filter1d(residual[:,channel],1)
    global_edit=projected.reshape(64,4)
    def rmse(x):return float(np.sqrt(np.mean((x-acceptable)**2)))
    def novelty(x):
        z=x.ravel()-mean;return float(np.sqrt(np.mean((z-z@v.T@v)**2)))
    m={'rmse_before':rmse(user),'rmse_sparse':rmse(edited),'rmse_global':rmse(global_edit),'novelty_before':novelty(user),'novelty_sparse':novelty(edited),'changed_fraction_sparse':float(np.mean(abs(edited-user)>1e-8)),'changed_fraction_global':float(np.mean(abs(global_edit-user)>1e-8)),'edited_channel':channel,'n_train':180,'rank':3,'note':'Uczenie PCA z akceptowanych wariantów; rzadkość na poziomie kanału. Brak pełnego modelu 3D, IK i walidacji fizycznej.'}
    fig,ax=plt.subplots(1,3,figsize=(14,4),layout='constrained')
    ax[0].plot(t,ref[:,channel],label='wzorzec',c=C[0]);ax[0].plot(t,user[:,channel],label='wykonanie',c=C[1]);ax[0].plot(t,edited[:,channel],label='edycja',c=C[2]);ax[0].legend();ax[0].set(title='Lokalna korekta z wyuczonego PCA',xlabel='Faza',ylabel='Kanał [j.u.]')
    ax[1].imshow(abs(edited-user).T,aspect='auto',cmap='YlOrRd',origin='lower');ax[1].set(title='Gdzie zmienia się wykonanie?',xlabel='Klatka',ylabel='Kanał')
    ax[2].bar(['przed','edycja rzadka','projekcja globalna'],[m['rmse_before'],m['rmse_sparse'],m['rmse_global']],color=C[:3]);ax[2].set(title='Błąd wobec ukrytego poprawnego ruchu',ylabel='RMSE [j.u.]');ax[2].tick_params(axis='x',labelrotation=15)
    return m,dict(reference=ref,user=user,acceptable=acceptable,edited=edited,global_edit=global_edit,train=train,pca=v,mean=mean),fig

def concepts(rng):
    t=np.linspace(0,1,48);ref=base(t);d=ref.size
    patterns=np.zeros((3,48,4))
    patterns[0,:,0]=np.sin(np.pi*t)
    patterns[1,:,1]=np.cos(2*np.pi*t)*np.sin(np.pi*t)
    patterns[2,:,2]=np.exp(-((t-.65)/.13)**2)
    patterns=patterns.reshape(3,d)
    nuisance=np.outer(np.sin(2*np.pi*t),[0,0,0,.2]).ravel()
    def sample(n):
        c=rng.uniform(0,1,(n,3));x=c@patterns+rng.normal(size=(n,1))*nuisance+rng.normal(0,.06,(n,d));return c,x
    c,x=sample(400);ct,xt=sample(120)
    # Ridge uses synthetic concept annotations; no exercise identifiers.
    w=np.linalg.solve(x.T@x+2*np.eye(d),x.T@c)
    expert_weights=np.array([.5,.3,.2]);ratings=c@expert_weights+rng.normal(0,.025,400)
    pred=x@w;beta=np.linalg.solve(pred.T@pred+.2*np.eye(3),pred.T@ratings)
    test=xt@w;idx=0;contribution=test[idx]*beta;k=int(np.argmax(contribution))
    latent_change=contribution[k]
    xcf=xt[idx]-ct[idx,k]*patterns[k]
    observed_change=float((test[idx]-xcf@w)@beta)
    perm=np.array([1,2,0]);permuted_error=float(np.mean(abs(test[:,perm]-ct)))
    names=['amplituda','rytm lokalny','ruch współtowarzyszący']
    m={'concept_mae':float(np.mean(abs(test-ct))),'permuted_concept_mae':permuted_error,'score_mae':float(np.mean(abs(test@beta-ct@expert_weights))),'predicted_intervention_effect':float(latent_change),'input_intervention_effect':observed_change,'intervention_gap':abs(float(latent_change)-observed_change),'main_concept':names[k],'n_train':400,'n_test':120,'weights':beta.tolist(),'note':'Pojęcia i adnotacje pochodzą z generatora. Nie uruchomiono LLM; interwencja wejściowa korzysta ze znanego wzorca syntetycznego.'}
    fig,ax=plt.subplots(1,3,figsize=(14,4),layout='constrained')
    ax[0].plot(t,ref[:,k],label='wzorzec',c=C[0]);ax[0].plot(t,(ref.ravel()+xt[idx]).reshape(48,4)[:,k],label='użytkownik',c=C[1]);ax[0].legend();ax[0].set(title='Para porównywana przez model',xlabel='Faza',ylabel='Sygnał [j.u.]')
    xx=np.arange(3);ax[1].bar(xx-.18,ct[idx],.35,label='prawda generatora',color=C[0]);ax[1].bar(xx+.18,test[idx],.35,label='pojęcia wyuczone',color=C[1]);ax[1].set_xticks(xx,names,rotation=15);ax[1].legend();ax[1].set(title='Treść pojęć jest mierzalna',ylabel='Natężenie [j.u.]')
    ax[2].bar(['interwencja\nw pojęciu','interwencja\nw sygnale'],[latent_change,observed_change],color=C[:2]);ax[2].set(title='Czy deklarowany wpływ się odtwarza?',ylabel='Zmiana wyniku [j.u.]')
    return m,dict(reference=ref,user=(ref.ravel()+xt[idx]).reshape(48,4),train_x=x,train_concepts=c,test_x=xt,test_concepts=ct,predicted=test,weights=w,beta=beta,patterns=patterns,ratings=ratings),fig

def auc(y,s):
    a=s[y==1];b=s[y==0];return float(((a[:,None]>b).sum()+.5*(a[:,None]==b).sum())/(len(a)*len(b)))

def invariance(rng):
    t=np.linspace(0,1,48);ref=base(t);d=ref.size
    n1=np.ones_like(ref);n1[:,1::2]=-.5
    n2=ref.copy();N=np.stack([n1.ravel(),n2.ravel()]);N=N/np.linalg.norm(N,axis=1,keepdims=True)
    pairs=rng.normal(0,2,(180,2))@N+rng.normal(0,.003,(180,d))
    _,_,v=np.linalg.svd(pairs,full_matrices=False);v=v[:2]
    p=np.outer(np.exp(-((t-.62)/.12)**2),[0,1,0,0]).ravel();p=p-p@v.T@v;p/=np.linalg.norm(p)
    y=np.repeat([0,1],100);deltas=rng.normal(0,2,(200,2))@N+y[:,None]*rng.uniform(.6,1.2,(200,1))*p+rng.normal(0,.01,(200,d))
    residual=deltas-deltas@v.T@v
    raw=np.linalg.norm(deltas,axis=1);learned=np.linalg.norm(residual,axis=1)
    # Challenge: meaningful error along the learnt nuisance direction is lost.
    ambiguous=.9*v[0];erased=ambiguous-ambiguous@v.T@v
    m={'raw_auc':auc(y,raw),'invariant_auc':auc(y,learned),'nuisance_mean_raw':float(raw[y==0].mean()),'nuisance_mean_after':float(learned[y==0].mean()),'overlap_error_retained_fraction':float(np.linalg.norm(erased)/np.linalg.norm(ambiguous)),'n_train_pairs':180,'n_test_pairs':200,'note':'Liniowy model zakłóceń, a nie rzeczywisty obrót kamery. Separowalność błędu w głównym teście jest założona przez generator; osobny kontrprzykład pokazuje utratę sygnału.'}
    fig,ax=plt.subplots(1,3,figsize=(14,4),layout='constrained')
    bins=np.linspace(0,max(raw)+.1,25)
    ax[0].hist(raw[y==0],bins,alpha=.6,label='tylko zakłócenie',color=C[0]);ax[0].hist(raw[y==1],bins,alpha=.6,label='zakłócenie + błąd',color=C[1]);ax[0].legend();ax[0].set(title='Dystans surowy',xlabel='Odległość [j.u.]',ylabel='Liczba par')
    ax[1].hist(learned[y==0],20,alpha=.6,color=C[0]);ax[1].hist(learned[y==1],20,alpha=.6,color=C[1]);ax[1].set(title='Po wyuczeniu niezmienniczości',xlabel='Odległość [j.u.]')
    ax[2].bar(['przed projekcją','po projekcji'],[np.linalg.norm(ambiguous),np.linalg.norm(erased)],color=C[:2]);ax[2].set(title='Kontrprzykład: rzeczywisty błąd znika',ylabel='Siła błędu w kierunku zakłócenia')
    return m,dict(reference=ref,user=(ref.ravel()+deltas[-1]).reshape(48,4),train_deltas=pairs,test_deltas=deltas,labels=y,raw_scores=raw,scores=learned,nuisance_basis=v,ambiguous_error=ambiguous),fig

def preferences(rng):
    steps=[0,3,6,12,20];runs=12;active=[];random=[];last={}
    for run in range(runs):
        grid=rng.dirichlet(np.ones(3),size=500)
        true=np.array([.75,.18,.07])
        pool=rng.uniform(0,1,(90,2,3));diff=pool[:,1]-pool[:,0]
        test=rng.uniform(0,1,(400,2,3));td=test[:,1]-test[:,0];truth=td@true>0
        # Positive: first execution has lower severity than second.
        likelihood=expit(12*diff@grid.T)
        label=rng.random(90)<expit(12*diff@true)
        out=[]
        for policy in ['active','random']:
            posterior=np.ones(len(grid))/len(grid);available=np.ones(90,bool);curve=[];chosen=[]
            for k in range(21):
                if k in steps:
                    w=posterior@grid;curve.append(float(np.mean((td@w>0)==truth)))
                if k==20:break
                if policy=='random':q=int(rng.choice(np.where(available)[0]))
                else:
                    probs=likelihood@posterior
                    def h(x):return -x*np.log(np.clip(x,1e-12,1))-(1-x)*np.log(np.clip(1-x,1e-12,1))
                    mi=h(probs)-h(likelihood)@posterior;mi[~available]=-np.inf;q=int(np.argmax(mi))
                posterior*=likelihood[q] if label[q] else (1-likelihood[q]);posterior/=posterior.sum();available[q]=False;chosen.append(q)
            out.append(curve)
            if run==0 and policy=='active':last=dict(pool=pool,test=test,grid=grid,posterior=posterior,chosen=np.array(chosen),labels=label,expert=true)
        active.append(out[0]);random.append(out[1])
    a=np.array(active);r=np.array(random)
    m={'query_counts':steps,'active_accuracy_mean':a.mean(0).tolist(),'random_accuracy_mean':r.mean(0).tolist(),'active_accuracy_sd':a.std(0,ddof=1).tolist(),'random_accuracy_sd':r.std(0,ddof=1).tolist(),'runs':runs,'n_test_pairs_per_run':400,'oracle':'syntetyczny model preferencji, nie rzeczywisty trener','note':'20 zapytań to budżet demonstratora; nie dowód, że 3–5 ocen wystarczy dla człowieka.'}
    fig,ax=plt.subplots(1,2,figsize=(12,4),layout='constrained')
    ax[0].errorbar(steps,a.mean(0),a.std(0,ddof=1),marker='o',label='wybór aktywny',c=C[0]);ax[0].errorbar(steps,r.mean(0),r.std(0,ddof=1),marker='s',label='wybór losowy',c=C[1]);ax[0].legend();ax[0].set(title='Odtwarzanie preferencji na nowych parach',xlabel='Liczba odpowiedzi',ylabel='Zgodność z rankingiem ukrytym');ax[0].set_ylim(.45,1.03)
    estimate=last['posterior']@last['grid'];x=np.arange(3)
    ax[1].bar(x-.18,true,.35,label='ukryte priorytety',color=C[0]);ax[1].bar(x+.18,estimate,.35,label='posterior: przykład',color=C[1]);ax[1].set_xticks(x,['amplituda','rytm','koordynacja']);ax[1].legend();ax[1].set(title='Co uznał za istotne symulowany trener?',ylabel='Waga')
    t=np.linspace(0,1,48);ref=base(t);user=ref.copy();user[:,:3]+=np.sin(np.pi*t)[:,None]*last['pool'][0,0]
    return m,dict(reference=ref,user=user,active=a,random=r,**last),fig

MODES={'06':alignment,'07':counterfactual,'08':concepts,'09':invariance,'10':preferences}
def main(mode):
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,default=20261018);p.add_argument('--out',type=Path,default=Path(__file__).parent/'wyniki');args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    metrics,data,fig=MODES[mode](np.random.default_rng(args.seed))
    metrics={'mode':mode,'seed':args.seed,'data_kind':'synthetic',**metrics}
    np.savez_compressed(args.out/'dane.npz',**data)
    (args.out/'metryki.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    fig.suptitle('DEMONSTRATOR SYNTETYCZNY · bez wideo RGB i walidacji klinicznej',fontsize=11,color='#536c76')
    fig.savefig(args.out/'eksperyment.svg');fig.savefig(args.out/'eksperyment.png',dpi=170);plt.close(fig)
    print(json.dumps(metrics,ensure_ascii=False,indent=2))
