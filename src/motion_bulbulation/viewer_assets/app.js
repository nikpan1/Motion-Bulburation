/* Read-only replay of exported experiment evidence. No inference or invented motion. */
const $ = id => document.getElementById(id);
const colors = {query: '#087f8c', reference: '#c27816', before: '#a2b1be', corrected: '#7654ce'};
const stages = [
  ['Nagrania', 'Wejście', 'Dwa wykonania, jeden punkt odniesienia.', 'Odtwarzaj całe powtórzenie próby i wzorca. Wspólny suwak wskazuje postęp ruchu, a etykiety zachowują oryginalne numery klatek.'],
  ['Punkty 2D', 'Obraz → punkty', 'Co estymator zobaczył w nagraniu?', 'Punkty na obrazie pochodzą z wybranego estymatora. Rysujemy tylko obserwacje oznaczone jako dostępne; zniknięcie punktu jest informacją diagnostyczną.'],
  ['Poza 3D', 'Punkty → szkielet', 'Jak model odtworzył ruch w przestrzeni?', 'Obracaj oba szkielety przeciągnięciem. To natywna estymacja 3D, nie skalibrowany podgląd kamery. Klatki i dane zachowują wspólny czas.'],
  ['Biomechanika', 'Poza → model ciała', 'Co zmieniło dopasowanie modelu?', 'Kolor pokazuje rekonstrukcję, szarość obserwacje przed dopasowaniem, w tym samym układzie modelu. Inspektor udostępnia współrzędne stawowe, residua i wynik kontroli.'],
  ['Dopasowanie', 'Ruch → różnice', 'Które chwile porównano ze wzorcem?', 'Sprawdź wykresy B0 i B1 oraz rzeczywiste mapowanie czasu. Kliknięcie wykresu przewija oba nagrania. Przerwy w danych pozostają przerwami.'],
  ['Wskazówki', 'Propozycja → kontrola', 'Czy model potwierdził proponowaną zmianę?', 'Wybierz propozycję i przejdź do ocenianej fazy. Fiolet pokazuje zapisany efekt zaakceptowanej korekty, osobno dla każdej propozycji i tylko w sprawdzonych klatkach.']
];
const saved = (() => {try {return JSON.parse(localStorage.getItem('motion-debug-v1')) || {};} catch {return {};}})();
const params = new URLSearchParams(location.search);
const state = {run: params.get('run') || saved.run, case: params.get('case') || saved.case,
  route: params.get('route') || saved.route || 'P1', model: params.get('model') || saved.model || 'K1',
  scope: params.get('scope') || saved.scope || 'primary', step: Number(params.get('step') ?? saved.step ?? 0),
  progress: Number(params.get('p') ?? saved.progress ?? 0), yaw: Number(params.get('yaw') ?? saved.yaw ?? -.3), pitch: Number(params.get('pitch') ?? saved.pitch ?? .06), playing: false, tab: 'values', candidate: Number(params.get('candidate') ?? saved.candidate ?? 0), representation: params.get('representation') || saved.representation || 'B0', feature: params.get('feature') || saved.feature || 'left_knee_flexion'};
state.step = Math.max(0, Math.floor(state.step) || 0);
state.progress = Math.max(0, Math.min(1, state.progress || 0));
state.candidate=Math.max(0,Math.floor(state.candidate)||0);
state.yaw=Number.isFinite(state.yaw)?state.yaw:-.3;state.pitch=Math.max(-1,Math.min(1,state.pitch||0));
$('representation').value=['B0','B1'].includes(state.representation)?state.representation:'B0';
$('feature').value=['left_knee_flexion','right_knee_flexion'].includes(state.feature)?state.feature:'left_knee_flexion';
let catalog, data, loading = 0, lastPaint = 0, lastInspector = 0;
const decoded = {query: null, reference: null};
let savedReferenceTime = params.get('referenceTime') ?? saved.referenceTime;
savedReferenceTime = savedReferenceTime == null ? null : Number(savedReferenceTime);
let positionedReferenceTime = null, playbackRequest = 0;
const edges = [['left_shoulder','right_shoulder'],['left_shoulder','left_hip'],['right_shoulder','right_hip'],['left_hip','right_hip'],
  ...['left','right'].flatMap(s => [[s+'_shoulder',s+'_elbow'],[s+'_elbow',s+'_wrist'],[s+'_hip',s+'_knee'],[s+'_knee',s+'_ankle'],[s+'_ankle',s+'_heel'],[s+'_heel',s+'_foot_index']])];
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = (v, places=2) => typeof v === 'number' && Number.isFinite(v) ? v.toFixed(places).replace('.', ',') : 'brak';
const finitePoint = p => p && p.every(v => typeof v === 'number' && Number.isFinite(v));
const statusLabel = s => ({complete:'wykonano',failed:'błąd',unavailable:'niedostępny',accepted_by_model:'zaakceptowana przez model',proposed:'propozycja',rejected:'odrzucona',withheld:'wstrzymana',within_tolerance:'w tolerancji',fitted:'dopasowano'})[s] || s || 'brak';
function error(message) {$('error').textContent = message; $('error').hidden = !message;}
async function fetchJSON(url) {const r = await fetch(url, {cache:'no-cache'}); if (!r.ok) throw Error(`Nie można wczytać ${url}: HTTP ${r.status}`); return r.json();}
function remember() {
  const snapshot = Object.fromEntries(['run','case','route','model','scope','step','progress','candidate','representation','feature','yaw','pitch'].map(k => [k,state[k]]));
  if (isS3()) {
    Object.assign(snapshot, S3Replay.snapshot());
    if (positionedReferenceTime!==null) snapshot.referenceTime=positionedReferenceTime.toFixed(5);
  }
  try {localStorage.setItem('motion-debug-v1', JSON.stringify(snapshot));} catch {}
  const q = new URLSearchParams({...snapshot, p:state.progress.toFixed(5)}); q.delete('progress');
  history.replaceState(null, '', '?' + q);
}
function option(select, value, label) {const el = document.createElement('option'); el.value=value; el.textContent=label; select.append(el);}
async function loadCatalog() {
  pause(); error('');
  try {
    catalog = await fetchJSON('catalog.json');
    if (catalog.schema_version !== 1 || !catalog.runs.length) throw Error('Brak zgodnego eksportu przebiegu.');
    if (!catalog.runs.some(r => r.id === state.run)) state.run = catalog.active_run;
    $('run').replaceChildren();
    catalog.runs.forEach(r => option($('run'),r.id,`${r.label} · ${r.cases.length} przypadków · ${r.id.slice(0,6)}`));
    $('run').value=state.run; await chooseRun();
  } catch(e) {error(e.message);}
}
async function chooseRun() {
  state.run=$('run').value;
  const run=catalog.runs.find(r=>r.id===state.run);
  const singleDemo=run.demo && catalog.runs.length===1;
  $('run').parentElement.hidden=Boolean(singleDemo);
  $('run').closest('.selectors').classList.toggle('single-demo-run',Boolean(singleDemo));
  $('case').replaceChildren();
  run.cases.forEach(c=>option($('case'),c.id,c.title ? `${c.title} · ${c.id}` :
    `${c.id} · ${c.partition==='development'?'DEV':'odłożone'}${c.failed_cells?' · ⚠ braki':''}`));
  if (!run.cases.some(c=>c.id===state.case)) {state.case=run.cases[0].id;state.progress=0;}
  $('case').value=state.case;
  $('runBadge').textContent=run.demo ? `${run.cases.length} pary nagrań` : `${run.cases.length} przypadków · zapis ${run.exported_at.slice(0,10)}`;
  await loadCase();
}
async function loadCase() {
  pause(); if (typeof MotionDemo!=='undefined') MotionDemo.stopAnimation();
  const request=++loading; error('');
  if(state.case!==$('case').value)state.candidate=0;
  state.case=$('case').value;
  const run=catalog.runs.find(r=>r.id===state.run), item=run.cases.find(c=>c.id===state.case);
  $('play').disabled=true;
  try {
    const next=await fetchJSON(item.url); if(request!==loading)return;
    if(next.schema_version===2 && typeof S3Replay==='undefined')
      throw Error('Brakuje plików odtwarzania S3. Uruchom ponownie serwer z bieżącej wersji projektu.');
    data=next;
    positionedReferenceTime=null;
    if (isS3()) S3Replay.load();
    for (const role of ['query','reference']) {
      decoded[role]=null;
      const video=$(role+'Video'), url=new URL(data.videos[role].url,location.href).href;
      if(video.src!==url){video.src=url;video.load();}
      $(role+'Id').textContent=data.videos[role].case_id;
    }
    $('route').value=state.route; $('model').value=state.model; $('scope').value=state.scope;
    configure();
    await Promise.all(['query','reference'].map(role=>waitVideo($(role+'Video'))));
    if(request!==loading)return;
    if (isS3() && !alignment()) {
      const original = data.videos.reference;
      $('referenceVideo').currentTime=original.first_frame/original.fps+.001;
    }
    const restoredTime=savedReferenceTime;
    savedReferenceTime=null;
    seekProgress(state.progress,{referenceOverride:restoredTime}); $('play').disabled=false;
  } catch(e) {if(request===loading)error(e.message);}
}
function waitVideo(video) {
  if(video.readyState>=1)return Promise.resolve();
  return new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>finish(Error('Nagranie nie jest gotowe. Sprawdź serwer i format wideo.')),15000);
    const finish=e=>{clearTimeout(timer);video.removeEventListener('loadedmetadata',ok);video.removeEventListener('error',bad);e?reject(e):resolve();};
    const ok=()=>finish(),bad=()=>finish(Error('Przeglądarka nie może odtworzyć nagrania.'));
    video.addEventListener('loadedmetadata',ok,{once:true});video.addEventListener('error',bad,{once:true});
  });
}
function isS3() {return data?.schema_version===2 && typeof S3Replay!=='undefined';}
function routeData() {return isS3() ? S3Replay.variant() : data?.routes?.[state.route];}
function fit(role) {return state.route==='P2' && state.scope==='primary' ? null : routeData()?.models?.[state.model]?.[role];}
function key(variant) {return state.route+(variant==='B0'?'':`-${state.model}`)+`-${variant}`+(state.route==='P2'&&state.scope==='normalized'&&variant!=='B0'?'-normalized':'');}
function cell(variant) {return data?.cells[key(variant)];}
function currentVariant() {return state.step<3?'B0':state.step===4?$('representation').value:'B1';}
function alignment() {
  if (isS3()) {
    const entry = S3Replay.record('alignment');
    return entry?.status === 'ok' ? entry.payload.path : null;
  }
  return cell(currentVariant())?.data?.alignment || cell('B0')?.data?.alignment;
}
function interpolate(xs,ys,x) {
  if(x<=xs[0])return ys[0];
  for(let i=1;i<xs.length;i++)if(x<=xs[i]){const t=(x-xs[i-1])/(xs[i]-xs[i-1]||1);return ys[i-1]+t*(ys[i]-ys[i-1]);}
  return ys.at(-1);
}
function referenceTime(qtime) {
  const clock=phaseClock();
  if (clock) return interpolate(clock.query_s,clock.reference_s,qtime);
  const a=alignment(),q=data.videos.query,r=data.videos.reference;
  if(a?.pairs?.length){
    const groups=new Map();for(const [qi,ri] of a.pairs){if(!groups.has(qi))groups.set(qi,[]);groups.get(qi).push(a.reference.mapping.timestamps_s[ri]);}
    const xs=[],ys=[];
    for(const [qi,values] of [...groups].sort((a,b)=>a[0]-b[0])){values.sort((a,b)=>a-b);xs.push(a.query.mapping.timestamps_s[qi]); const n=values.length;ys.push(n%2?values[(n-1)/2]:(values[n/2-1]+values[n/2])/2);}
    return interpolate(xs,ys,qtime);
  }
  if (isS3()) return null;
  const p=(qtime*q.fps-q.first_frame)/(q.last_frame-q.first_frame);
  return (r.first_frame+Math.max(0,Math.min(1,p))*(r.last_frame-r.first_frame))/r.fps;
}
function phaseClock() {return isS3() ? S3Replay.phaseClock?.() : null;}
function naturalPlayback() {
  return isS3() && (S3Replay.playbackMode()==='natural' || (Coaching.windowActive() && !phaseClock()));
}
function clipTime(role, frame) {return frame/data.videos[role].fps+.001;}
function naturalReferenceTime(queryTime) {
  const q=data.videos.query, r=data.videos.reference;
  const elapsed=Math.max(0,queryTime-clipTime('query',q.first_frame));
  return Math.min(clipTime('reference',r.last_frame),clipTime('reference',r.first_frame)+elapsed);
}
function seekProgress(p, {match=false,referenceOverride=null}={}) {
  if(!data)return;
  state.progress=Math.max(0,Math.min(1,p));
  decoded.query=null;decoded.reference=null;
  const mapped = !naturalPlayback() || match;
  const clock=mapped && phaseClock();
  const q=data.videos.query;
  const span=q.last_frame-q.first_frame;
  const frame=q.first_frame+state.progress*span;
  const queryFrame=clock ? Math.round(frame) : frame;
  if (clock && span>0) state.progress=(queryFrame-q.first_frame)/span;
  const time=clipTime('query',queryFrame);
  $('queryVideo').currentTime=time;
  const reference=data.videos.reference;
  const restored=(naturalPlayback() || match) && Number.isFinite(referenceOverride)
    && referenceOverride>=clipTime('reference',reference.first_frame)-.005
    && referenceOverride<=clipTime('reference',reference.last_frame)+.005;
  const target = restored ? referenceOverride : mapped ? referenceTime(clock ? time-.001 : time) : naturalReferenceTime(time);
  if (target !== null) {
    positionedReferenceTime=clock && !restored ? clipTime('reference',Math.round(target*reference.fps))
      : target+(mapped && !restored ? .001 : 0);
    $('referenceVideo').currentTime=positionedReferenceTime;
  }
  paint();renderInspector();remember();
}
function pause() {
  const snap=state.playing && phaseClock() && !naturalPlayback();
  playbackRequest++;state.playing=false;Coaching.clearWindow();
  ['query','reference'].forEach(r=>$(r+'Video').pause());
  $('play').textContent='▶ Odtwórz';
  if (snap) {
    const q=data.videos.query;
    seekProgress((actualFrame('query')-q.first_frame)/Math.max(1,q.last_frame-q.first_frame),{match:true});
  } else if(data){remember();renderInspector();}
}
async function play() {
  if(!data)return;
  if(state.playing){pause();return;}
  const natural=naturalPlayback();
  const atEnd=role=>$(role+'Video').currentTime>=clipTime(role,data.videos[role].last_frame)-.004;
  if(natural ? ['query','reference'].every(atEnd) : state.progress>.995)seekProgress(0);
  const speed=Number($('speed').value),q=$('queryVideo'),r=$('referenceVideo');
  q.playbackRate=speed;
  r.playbackRate=natural ? speed : Math.max(.1,Math.min(4,speed*(data.videos.reference.last_frame-data.videos.reference.first_frame)/(data.videos.query.last_frame-data.videos.query.first_frame)));
  try {
    const request=++playbackRequest;
    const players=natural ? ['query','reference'].filter(role=>!atEnd(role)).map(role=>$(role+'Video').play())
      : (alignment() || !isS3() ? [q.play(),r.play()] : [q.play()]);
    await Promise.all(players);
    if(request!==playbackRequest)return;
    state.playing=true;$('play').textContent='Ⅱ Pauza';
  } catch(e) {if(e.name!=='AbortError'){pause();error('Odtwarzanie nie wystartowało: '+e.message);}}
}
function actualFrame(role) {
  const m=data.videos[role];
  return Math.max(m.first_frame,Math.min(m.last_frame,(decoded[role]!==null&&Math.abs(decoded[role]/m.fps-$(role+'Video').currentTime)<1.5/m.fps?decoded[role]:Math.floor($(role+'Video').currentTime*m.fps+.0001))));
}
function row(record,role) {return record?.frame_indices?.indexOf(actualFrame(role))??-1;}
function configure() {
  if(!data)return;
  if (typeof S3Replay!=='undefined') S3Replay.toggle(isS3());
  if (isS3()) {
    S3Replay.configure();
    renderInspector();paint();remember();
    return;
  }
  state.step=Math.min(stages.length-1,state.step);
  if(!['P1','P2'].includes(state.route))state.route='P1';
  if(!['K1','K2'].includes(state.model))state.model='K1';
  if(state.route==='P1'){state.scope='primary';$('scope').value='primary';}
  $('scope').disabled=state.route==='P1';
  $('steps').replaceChildren();
  stages.forEach((s,i)=>{
    const button=document.createElement('button');button.innerHTML=`<span class="number">${i+1}</span><span><b>${s[0]}</b><small>${s[1]}</small></span>`;
    button.classList.toggle('active',i===state.step);button.setAttribute('aria-current',i===state.step?'step':'false');
    if(i>=3&&cell(i===5?'B2':'B1')?.status!=='complete')button.classList.add('problem');
    button.addEventListener('click',()=>setStep(i));$('steps').append(button);
  });
  $('stageKicker').textContent=`ETAP ${state.step+1} / 6 · ${stages[state.step][1]}`;
  $('stageTitle').textContent=stages[state.step][2];$('stageDescription').textContent=stages[state.step][3];
  $('previous').disabled=state.step===0;$('next').disabled=state.step===5;
  $('scopeNotice').textContent=state.route==='P1'?'P1: skala metrowa estymatora nie jest niezależnie zweryfikowana. Podgląd 3D używa umownej orientacji ciała.':state.scope==='normalized'?'P2: osobna diagnostyka znormalizowana. Jednostką dopasowania jest długość uda z kalibracji, nie metr.':'P2: poza 3D i geometria są dostępne. Podstawowa rekonstrukcja metryczna pozostaje niedostępna bez kalibracji fizycznej.';
  document.querySelectorAll('.geometry').forEach(el=>el.hidden=!(state.step===2||state.step===3||state.step===5));
  $('corrections').hidden=state.step!==5;
  $('analysis').hidden=state.step<3;
  const active=state.step>=3?cell(state.step===5?'B2':currentVariant()):null;
  $('stageFailure').hidden=!active||active.status==='complete';
  $('stageFailure').textContent=active&&active.status!=='complete'?`${statusLabel(active.status)}: ${failureText(active)} Nagrania i wcześniejsze etapy pozostają dostępne.`:'';
  renderCandidates();renderInspector();paint();remember();
}
function setStep(step){
  const phase=isS3() && S3Replay.phaseReplay?.();
  if (phase) pause();
  state.step=step;configure();
  if(phase || !naturalPlayback())seekProgress(state.progress);
}
function failureText(value) {return value.reason==='independent_metric_calibration_missing'?'Brakuje niezależnej skali fizycznej. Dostępny jest osobny zakres „Znormalizowany P2”.':value.failure?.message||value.reason||'Brak zapisanego wyniku tego etapu.';}
function setupCanvas(id) {const c=$(id),rect=c.getBoundingClientRect(),dpr=window.devicePixelRatio||1;if(!rect.width||!rect.height)return null;const w=Math.round(rect.width*dpr),h=Math.round(rect.height*dpr);if(c.width!==w||c.height!==h){c.width=w;c.height=h;}const ctx=c.getContext('2d');ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,rect.width,rect.height);return {ctx,w:rect.width,h:rect.height};}
function skeleton(ctx,points,names,valid,project,color,dashed=false) {
  ctx.strokeStyle=color;ctx.fillStyle=color;ctx.lineWidth=2.4;ctx.setLineDash(dashed?[5,4]:[]);
  const ok=i=>i>=0&&valid?.[i]&&finitePoint(points?.[i]);
  for(const [a,b] of edges){const i=names.indexOf(a),j=names.indexOf(b);if(!ok(i)||!ok(j))continue;const p=project(points[i]),q=project(points[j]);ctx.beginPath();ctx.moveTo(...p);ctx.lineTo(...q);ctx.stroke();}
  ctx.setLineDash([]);points?.forEach((p,i)=>{if(!ok(i))return;const xy=project(p);ctx.beginPath();ctx.arc(...xy,3.3,0,Math.PI*2);ctx.fill();});
}
function overlay(role) {
  const canvas=setupCanvas(role+'Overlay');if(!canvas)return;const {ctx,w,h}=canvas;
  const pose=routeData()?.pose[role], record=isS3() ? S3Replay.poseRecord(role,'image') : pose?.image;
  const i=row(record,role),video=$(role+'Video');
  if(state.step===0||!$('overlay').checked||!video.videoWidth)return;
  const scale=Math.min(w/video.videoWidth,h/video.videoHeight),left=(w-video.videoWidth*scale)/2,top=(h-video.videoHeight*scale)/2;
  if (isS3() && PoseReplay.active()) {
    if (i>=0) {
      const normalized=record.units==='normalized';
      ctx.globalAlpha=.20;
      skeleton(ctx,record.positions[i],record.joint_names,record.valid[i],
        ([x,y])=>[left+x*(normalized?video.videoWidth:1)*scale,top+y*(normalized?video.videoHeight:1)*scale],colors[role]);
      ctx.globalAlpha=1;
    }
    PoseReplay.overlay(role,ctx,([x,y])=>[left+x*scale,top+y*scale]);
    return;
  }
  if (i<0) return;
  const normalized=record.units==='normalized';
  const project=p=>[left+p[0]*(normalized?video.videoWidth:1)*scale,top+p[1]*(normalized?video.videoHeight:1)*scale];
  const points=record.positions[i],valid=record.valid[i];
  skeleton(ctx,points,record.joint_names,valid,project,colors[role]);
  const knee=record.joint_names.indexOf(Coaching.focusedKnee(role,video.currentTime));
  if (valid[knee] && finitePoint(points[knee])) {
    ctx.beginPath();ctx.arc(...project(points[knee]),8,0,Math.PI*2);
    ctx.strokeStyle='#142934';ctx.lineWidth=4;ctx.stroke();
    ctx.strokeStyle='#fff';ctx.lineWidth=2;ctx.stroke();
  }
}
function correctionFrame() {
  const validation=cell('B2')?.data?.validation;
  const proposal=validation?.validation_results?.[state.candidate];
  return proposal?.status==='accepted'?proposal.frames.find(f=>f.original_frame===actualFrame('query')):null;
}
function geometry(role) {
  if (isS3() && state.step !== 2) return S3Replay.geometry(role);
  if(![2,3,5].includes(state.step))return;
  const canvas=setupCanvas(role+'3d');if(!canvas)return;const {ctx,w,h}=canvas;
  let names,points,valid,before,beforeValid,unit,note,extra;
  if(state.step===2){
    const record=isS3() ? S3Replay.poseRecord(role,'world') : routeData()?.pose[role]?.world;
    const i=row(record,role);
    if(i>=0){names=record.joint_names;points=record.positions[i];valid=record.valid[i];unit=record.units;}
    note='Natywna poza estymatora. Układ osi i skala nie są kamerą 3D.';
  } else {
    const entry=fit(role),g=entry?.geometry,i=row(g,role);
    if(g&&i>=0){names=g.joint_names;points=g.after[i];valid=g.after_valid[i];before=g.before[i];beforeValid=g.before_valid[i];unit=g.units;}
    note=unit==='calibration_thigh_unit_not_meter'?'Wspólny układ modelu · jednostka uda kalibracyjnego':'Wspólny układ modelu · natywna, niezweryfikowana skala metrowa';
    if(state.step===5&&role==='query'){
      const f=correctionFrame();
      if(f?.landmark_effects&&names){
        const suffix=state.route==='P2'?'normalized_units':'m';
        extra=names.map(name=>f.landmark_effects[name]?.['after_'+suffix]||null);
      }
      note+=' · fiolet: zapisana korekta, wyłącznie w ocenianej fazie';
    }
  }
  $(role+'GeometryNote').textContent=note;
  const available=points?.some((p,i)=>valid?.[i]&&finitePoint(p));
  if(!available){ctx.fillStyle='#61717b';ctx.font='13px system-ui';ctx.textAlign='center';ctx.fillText('Brak dostępnej rekonstrukcji w tej klatce',w/2,h/2);return;}
  const hip=names.indexOf('left_hip'),rhip=names.indexOf('right_hip');
  const center=finitePoint(points[hip])&&finitePoint(points[rhip])?points[hip].map((v,i)=>(v+points[rhip][i])/2):[0,0,0];
  // Fixed camera scale per record avoids apparent motion caused by framewise fitting.
  let height=1.8;
  if(state.step===2){const rec=routeData().pose[role].world;const values=rec.positions.flatMap((ps,fi)=>ps.filter((p,j)=>rec.valid[fi][j]&&finitePoint(p)).map(p=>p[1]));if(values.length)height=Math.max(.2,Math.max(...values)-Math.min(...values));}
  else height=state.route==='P2'?4.4:1.8;
  const scale=Math.min(h*.77/height,w*.34/height),cy=Math.cos(state.yaw),sy=Math.sin(state.yaw),cp=Math.cos(state.pitch),sp=Math.sin(state.pitch);
  const isDown=state.step===2; // Both stored estimator frames use image-related downward y.
  function project(p){const x=p[0]-center[0],y=(p[1]-center[1])*(isDown?-1:1),z=p[2]-center[2];const rx=x*cy+z*sy,rz=-x*sy+z*cy,ry=y*cp-rz*sp;return [w/2+rx*scale,h*.48-ry*scale];}
  ctx.strokeStyle='#e1e7ec';ctx.lineWidth=1;for(let i=-4;i<=4;i++){ctx.beginPath();ctx.moveTo(w/2+i*35,0);ctx.lineTo(w/2+i*35,h);ctx.stroke();}ctx.beginPath();ctx.moveTo(0,h*.48);ctx.lineTo(w,h*.48);ctx.stroke();
  if(before&&$('ghost').checked)skeleton(ctx,before,names,beforeValid,project,colors.before,true);
  skeleton(ctx,points,names,valid,project,colors[role]);
  if(extra&&$('ghost').checked)skeleton(ctx,extra,names,extra.map(finitePoint),project,colors.corrected);
  ctx.fillStyle='#61717b';ctx.font='10px system-ui';ctx.textAlign='left';ctx.fillText('Obrót: '+Math.round(state.yaw*180/Math.PI)+'° · orientacja umowna',12,h-10);
}
function chart() {
  if($('analysis').hidden)return;
  const canvas=setupCanvas('chart');if(!canvas)return;const {ctx,w,h}=canvas;
  const a=cell($('representation').value)?.data?.alignment;
  if(!a){ctx.fillStyle='#61717b';ctx.font='13px system-ui';ctx.fillText('Brak porównania dla wybranej reprezentacji.',45,85);$('angleReadout').textContent='';return;}
  const left=42,right=w-18,top=12,bottom=h-25,feature=$('feature').value;
  const x=p=>left+p*(right-left),y=v=>bottom-v/180*(bottom-top);
  ctx.font='10px system-ui';ctx.textAlign='right';
  for(let v=0;v<=180;v+=45){ctx.strokeStyle='#e8edf1';ctx.beginPath();ctx.moveTo(left,y(v));ctx.lineTo(right,y(v));ctx.stroke();ctx.fillStyle='#61717b';ctx.fillText(v+'°',left-7,y(v)+3);}
  const bundle=cell($('representation').value)?.data?.candidates,phase=bundle?.phase;
  if(phase?.query_frames){const m=data.videos.query;ctx.fillStyle='#7654ce16';ctx.fillRect(x((phase.query_frames[0]-m.first_frame)/(m.last_frame-m.first_frame)),top,Math.max(4,(phase.query_frames.at(-1)-phase.query_frames[0])/(m.last_frame-m.first_frame)*(right-left)),bottom-top);}
  const mapping=new Map();for(const [qi,ri] of a.pairs){if(!mapping.has(qi))mapping.set(qi,[]);mapping.get(qi).push(ri);}
  for(const role of ['query','reference']){
    const series=a[role],col=series.feature_names.indexOf(feature);ctx.strokeStyle=colors[role];ctx.lineWidth=2.4;ctx.beginPath();let connected=false;
    a.query.progress.forEach((p,i)=>{const indices=mapping.get(i)||[],ri=role==='query'?i:indices[Math.floor(indices.length/2)];const value=series.values[ri]?.[col];if(ri===undefined||!series.valid[ri]?.[col]||value===null){connected=false;return;}if(connected)ctx.lineTo(x(p),y(value));else ctx.moveTo(x(p),y(value));connected=true;});ctx.stroke();
  }
  ctx.strokeStyle='#293c4b';ctx.setLineDash([3,4]);ctx.beginPath();ctx.moveTo(x(state.progress),top);ctx.lineTo(x(state.progress),bottom);ctx.stroke();ctx.setLineDash([]);
  ctx.fillStyle='#61717b';ctx.textAlign='center';for(const p of [0,.25,.5,.75,1])ctx.fillText(Math.round(p*100)+'%',x(p),h-5);
  const c=cell($('representation').value)?.data;
  const values=['query','reference'].map(role=>{const rec=c?.[role+'_features'],i=row(rec,role),col=rec?.feature_names.indexOf(feature);return i>=0&&rec.valid[i][col]?rec.values[i][col]:null;});
  $('angleReadout').textContent=`Widoczne klatki: próba ${fmt(values[0],1)}° · wzorzec ${fmt(values[1],1)}°`;
}
function renderCandidates() {
  const c=cell('B2'),feedback=c?.data?.feedback;$('candidateCards').replaceChildren();
  $('correctionNote').textContent='';$('jumpPhase').disabled=true;
  if(!feedback){$('candidateCards').innerHTML='<p class="empty">Brak wyniku walidacji. Zobacz diagnozę etapu.</p>';return;}
  const candidates=feedback.records.filter(r=>r.candidate_id);
  if(state.candidate>=candidates.length)state.candidate=0;
  feedback.records.forEach(record=>{
    const i=candidates.indexOf(record),button=document.createElement('button');button.className='candidate';
    if(i===state.candidate&&i>=0)button.classList.add('selected');
    if(!record.display_as_suggestion)button.classList.add('rejected');
    const status=document.createElement('span');status.className='status';status.textContent=statusLabel(record.status);
    const text=document.createElement('p');text.textContent=record.text.pl;button.append(status,text);
    button.addEventListener('click',()=>{if(i<0)return;state.candidate=i;renderCandidates();jumpPhase();});$('candidateCards').append(button);
  });
  $('correctionNote').textContent=feedback.scope_note.pl+' Podgląd korekty obejmuje tylko zapisane klatki kontroli, nie całe poprawione nagranie. Propozycje oglądasz pojedynczo.';
  $('jumpPhase').disabled=!candidates.length;
}
function jumpPhase(){if(isS3())return S3Replay.jump();const v=cell('B2')?.data?.validation?.validation_results?.[state.candidate];const frame=v?.frames?.[Math.floor(v.frames.length/2)]?.original_frame;if(frame!==undefined){pause();seekProgress((frame-data.videos.query.first_frame)/(data.videos.query.last_frame-data.videos.query.first_frame));}}
function table(headers,rows){return '<table><thead><tr>'+headers.map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+esc(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table>';}
function details(title,value){return '<details><summary>'+esc(title)+'</summary><pre>'+esc(JSON.stringify(value,null,2))+'</pre></details>';}
function links(items){return '<div class="source-links">'+Object.entries(items||{}).map(([k,v])=>'<a target="_blank" rel="noopener" href="'+esc(v.url)+'">'+esc(k)+' · JSON ↗</a>').join('')+'</div>';}
function frameValues(role) {
  if (isS3() && state.step>=3) return S3Replay.frameValues(role);
  const p=routeData()?.pose[role],f=fit(role);
  if(state.step===0)return {video:data.videos[role],frame:actualFrame(role)};
  if(state.step===1||state.step===2){const record=state.step===1?p?.image:p?.world,i=row(record,role);return {units:record?.units,frame:actualFrame(role),points:i<0?[]:record.joint_names.map((name,j)=>({name,position:record.positions[i][j],valid:record.valid[i][j],confidence:record.confidence?.[i]?.[j]}))};}
  if(state.step===4){
    const c=cell(currentVariant()),a=c?.data?.alignment,record=c?.data?.[role+'_features'],i=row(record,role);
    const qi=a?.query.mapping.timestamps_s.reduce((best,t,j,ts)=>Math.abs(t-$('queryVideo').currentTime)<Math.abs(ts[best]-$('queryVideo').currentTime)?j:best,0);
    const pairs=a?.pairs.filter(pair=>pair[0]===qi)||[];
    return {frame:actualFrame(role),status:c?.status||'unavailable',method:a?.method,
      features:i>=0?record.feature_names.map((name,j)=>({name,value:record.valid[i][j]?record.values[i][j]:null,reason:record.reasons[i]?.[j]})):[],
      nearest_grid_pairs:pairs.map(([q,r])=>({query_grid:q,reference_grid:r,query_time_s:a.query.mapping.timestamps_s[q],reference_time_s:a.reference.mapping.timestamps_s[r]})),
      mapped_reference_time_s:referenceTime($('queryVideo').currentTime),units:'deg'};
  }
  if(state.step===5){
    const c=cell('B2'),v=c?.data?.validation?.validation_results?.[state.candidate];
    return {frame:actualFrame(role),status:v?.status||c?.status||'unavailable',candidate_id:v?.candidate_id,reason:v?.reason,
      validation_frame:role==='query'?v?.frames.find(frame=>frame.original_frame===actualFrame(role)):undefined,
      note:role==='query'?'Kontrola jest dostępna wyłącznie w zapisanym oknie propozycji.':'Wzorzec nie jest modyfikowany przez korektę.'};
  }
  const i=row(f?.movement,role);
  return {frame:actualFrame(role),status:f?.diagnostics?.statuses?.[i]||f?.status||'unavailable',
    coordinates:f?.movement?.extras?.native_coordinates?.[i],coordinate_units:f?.movement?.extras?.coordinate_units,
    constraints:f?.diagnostics?.constraint_reports?.[i],residuals:f?.diagnostics?.[state.route==='P2'?'residuals_normalized_units':'residuals_m']?.[i],
    unit:state.route==='P2'?'calibration_thigh_unit_not_meter':'unvalidated_native_meter'};
}
function renderInspector() {
  if(!data)return;
  let content='';
  if(isS3() && (state.step>=3 || state.tab!=='values')){
    content=S3Replay.inspector();
  }else if(state.tab==='values'){
    content='<div class="values-grid">'+['query','reference'].map(role=>{
      const values=frameValues(role);let html='<div><h3>'+(role==='query'?'Próba':'Wzorzec')+' · klatka '+actualFrame(role)+'</h3>';
      if(state.step<=2&&values.points){const names=['left_shoulder','right_shoulder','left_hip','right_hip','left_knee','right_knee','left_ankle','right_ankle'];html+=table(['Punkt','Współrzędne','Dostępny','Pewność wejścia'],values.points.filter(p=>names.includes(p.name)).map(p=>[p.name,p.valid?p.position.map(v=>fmt(v,3)).join(' / '):'brak',p.valid?'tak':'nie',fmt(p.confidence,2)]));html+='<p>Jednostka: '+esc(values.units)+'</p>';}else if(values.coordinates){html+=table(['Współrzędna modelu','Wartość','Jednostka'],Object.entries(values.coordinates).map(([k,v])=>[k,fmt(v,5),values.coordinate_units?.[k]]));}else if(values.features){html+=table(['Cecha','Wartość [°]','Brak danych'],values.features.map(f=>[f.name,fmt(f.value),f.value===null?f.reason:'']));}else if(values.validation_frame){const f=values.validation_frame;html+=table(['Przed [°]','Cel [°]','Po [°]'],[[fmt(f.before_deg),fmt(f.target_deg),fmt(f.after_deg)]]);}else html+='<p>'+esc(values.status||'Oryginalne nagranie wejściowe')+'</p>';
      return html+(values.note?'<p>'+esc(values.note)+'</p>':'')+details('Pełne dane bieżącej klatki',values)+'</div>';
    }).join('')+'</div>';
  }else if(state.tab==='diagnosis'){
    const variant=state.step<3?'B0':state.step===5?'B2':currentVariant(),c=cell(variant);
    content=table(['Warstwa','Stan','Informacja'],[
      ['Estymacja próby',statusLabel(routeData()?.pose.query.status),routeData()?.pose.query.failure?.message||''],
      ['Estymacja wzorca',statusLabel(routeData()?.pose.reference.status),routeData()?.pose.reference.failure?.message||''],
      [key(variant),statusLabel(c?.status),c?.status==='complete'?c.source_status:failureText(c||{})],
      ['Klatka próby',frameValues('query').status||'wejście',String(actualFrame('query'))],
      ['Klatka wzorca',frameValues('reference').status||'wejście',String(actualFrame('reference'))]]);
    if(c?.data?.feedback)content+='<p>'+esc(c.data.feedback.scope_note.pl)+'</p>';
    content+=details('Powody, brakujące dane i kontrole',state.step===5?c?.data?.validation||c:{cell:c&&{status:c.status,failure:c.failure,reason:c.reason},query:fit('query')?.diagnostics,reference:fit('reference')?.diagnostics});
  }else{
    const run=catalog.runs.find(r=>r.id===state.run);
    content='<p>Przebieg: <b>'+esc(run.label)+'</b> · protokół <code>'+esc(run.protocol_sha256)+'</code></p>';
    for(const role of ['query','reference']){content+='<h3>'+(role==='query'?'Próba':'Wzorzec')+'</h3>'+links(routeData()?.pose[role].evidence);if(state.step>=3)content+=links(fit(role)?.evidence);}
    const c=cell(state.step===5?'B2':currentVariant());content+=links(c?.evidence);
    content+=details('Konfiguracja i pochodzenie',{run:{id:run.id,source:run.source_directory,exported_at:run.exported_at},case:data.case,reference:data.reference,route:state.route,model:state.model,scope:state.scope,person_models:{query:fit('query')?.person,reference:fit('reference')?.person}});
  }
  const openTitles=[...$('inspectorBody').querySelectorAll('details[open] summary')].map(s=>s.textContent);
  $('inspectorBody').innerHTML=content;
  $('inspectorBody').querySelectorAll('details').forEach(d=>d.open=openTitles.includes(d.querySelector('summary').textContent));
}
function paint() {
  if(!data)return;
  $('timeline').value=String(Math.round(state.progress*1000));$('progressLabel').textContent=Math.round(state.progress*100)+'%';
  for(const role of ['query','reference']){
    const frame=actualFrame(role),p=isS3() ? S3Replay.poseRecord(role,'image') : routeData()?.pose[role]?.image,i=row(p,role);
    $(role+'Frame').textContent=`Klatka ${frame} · ${fmt(frame/data.videos[role].fps,3)} s`;
    $(role+'Coverage').textContent=i>=0?`${p.valid[i].filter(Boolean).length}/${p.joint_names.length} punktów 2D`:'Brak punktów';overlay(role);geometry(role);
  }
  if (isS3()) return S3Replay.paint();
  const target=referenceTime($('queryVideo').currentTime),r=data.videos.reference,rf=target*r.fps;
  $('syncNote').textContent=`${alignment()?.method||'linear'} · wzorzec w dopasowaniu: klatki ${Math.floor(rf+.00001)} / ${Math.ceil(rf-.00001)}, waga prawej ${fmt(rf-Math.floor(rf),3)}. Wideo i szkielety pokazują oryginalną zdekodowaną klatkę, nie interpolowaną animację.`;
  chart();
}
function updatePlayback() {
  if(!data || !state.playing)return;
  const q=data.videos.query,v=$('queryVideo');
  state.progress=Math.max(0,Math.min(1,(v.currentTime*q.fps-q.first_frame)/Math.max(1,q.last_frame-q.first_frame)));
  if(Coaching.windowActive() && Coaching.updateWindow(naturalPlayback())) return;
  if(naturalPlayback()){
    let finished=true;
    for(const role of ['query','reference']){
      const media=$(role+'Video'), last=data.videos[role].last_frame;
      if(media.currentTime<clipTime(role,last)-.004){finished=false;continue;}
      media.pause();
      if(media.currentTime>clipTime(role,last)+.005)media.currentTime=clipTime(role,last);
    }
    positionedReferenceTime=$('referenceVideo').currentTime;
    if(finished){
      const loop=$('loop').checked;
      pause();
      if(loop){seekProgress(0);void play();}
    }
  }else{
    if(v.currentTime>=(q.last_frame+.8)/q.fps){
      if($('loop').checked)seekProgress(0);
      else{pause();return;}
    }
    const target=referenceTime(v.currentTime),r=$('referenceVideo');
    if(target!==null){
      const tolerance=phaseClock() ? Math.max(.042,1.2/data.videos.reference.fps) : .075;
      if(!r.seeking&&Math.abs(r.currentTime-target)>tolerance)r.currentTime=target+.001;
      const slope=(referenceTime(v.currentTime+.04)-target)/.04;
      r.playbackRate=Math.max(.1,Math.min(4,Number($('speed').value)*Math.max(.1,slope)));
    }
  }
}
function tick(now) {
  updatePlayback();
  if(now-lastPaint>30){paint();lastPaint=now;}
  if(now-lastInspector>250){if(state.playing)renderInspector();lastInspector=now;}
  requestAnimationFrame(tick);
}
for(const role of ['query','reference']){
  const video=$(role+'Video');
  if(video.requestVideoFrameCallback){const callback=(now,meta)=>{if(data)decoded[role]=Math.floor(meta.mediaTime*data.videos[role].fps+.0001);paint();if(!state.playing)renderInspector();video.requestVideoFrameCallback(callback);};video.requestVideoFrameCallback(callback);}
  video.addEventListener('seeking',()=>{decoded[role]=null;});
  video.addEventListener('seeked',()=>{decoded[role]=null;paint();renderInspector();});
  video.addEventListener('error',()=>error('Nie można odczytać nagrania '+role+'. Sprawdź dostęp do lokalnego serwera.'));
  const canvas=$(role+'3d');let drag=null;
  const solid=document.getElementById(role+'Solid');
  if (solid && typeof S3Replay!=='undefined') S3Replay.bindSolid(solid);
  canvas.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId);});
  canvas.addEventListener('pointermove',e=>{if(!drag)return;state.yaw+=(e.clientX-drag[0])*.008;state.pitch=Math.max(-1,Math.min(1,state.pitch+(e.clientY-drag[1])*.006));drag=[e.clientX,e.clientY];paint();});
  canvas.addEventListener('pointerup',()=>{drag=null;remember();});canvas.addEventListener('pointercancel',()=>drag=null);
}
$('run').addEventListener('change',()=>chooseRun().catch(e=>error(e.message)));
$('case').addEventListener('change',()=>{state.progress=0;loadCase();});
$('route').addEventListener('change',()=>{state.route=$('route').value;state.scope=state.route==='P2'?'normalized':'primary';$('scope').value=state.scope;state.candidate=0;configure();seekProgress(state.progress);});
$('model').addEventListener('change',()=>{state.model=$('model').value;state.candidate=0;configure();seekProgress(state.progress);});
$('scope').addEventListener('change',()=>{state.scope=$('scope').value;configure();seekProgress(state.progress);});
$('previous').addEventListener('click',()=>setStep(Math.max(0,state.step-1)));$('next').addEventListener('click',()=>setStep(Math.min((isS3()?data.stages:stages).length-1,state.step+1)));
$('play').addEventListener('click',play);$('speed').addEventListener('change',()=>{
  if(!state.playing)return;
  const speed=Number($('speed').value);
  $('queryVideo').playbackRate=speed;
  if(naturalPlayback())$('referenceVideo').playbackRate=speed;
});
$('timeline').addEventListener('input',()=>{pause();seekProgress(Number($('timeline').value)/1000);});
function stepFrame(delta){if(!data)return;pause();seekProgress((actualFrame('query')+delta-data.videos.query.first_frame)/(data.videos.query.last_frame-data.videos.query.first_frame));}
$('backFrame').addEventListener('click',()=>stepFrame(-1));$('forwardFrame').addEventListener('click',()=>stepFrame(1));
$('feature').addEventListener('change',()=>{state.feature=$('feature').value;paint();remember();});$('representation').addEventListener('change',()=>{state.representation=$('representation').value;configure();seekProgress(state.progress);});
$('overlay').addEventListener('change',paint);$('ghost').addEventListener('change',paint);$('resetView').addEventListener('click',()=>{state.yaw=-.3;state.pitch=.06;if(isS3())S3Replay.resetCamera();paint();remember();});
$('jumpPhase').addEventListener('click',jumpPhase);$('reload').addEventListener('click',loadCatalog);
$('chart').addEventListener('click',e=>{pause();const rect=$('chart').getBoundingClientRect();seekProgress((e.clientX-rect.left-42)/(rect.width-60));});
$('inspectorTabs').addEventListener('click',e=>{const b=e.target.closest('[data-tab]');if(!b)return;state.tab=b.dataset.tab;document.querySelectorAll('[data-tab]').forEach(x=>x.classList.toggle('active',x===b));renderInspector();});
$('bookmark').addEventListener('click',()=>{if(!data)return;pause();remember();const point={schema_version:isS3()?2:1,url:location.href,run_id:state.run,case_id:state.case,route:state.route,model:state.model,scope:state.scope,stage:state.step+1,progress:state.progress,query:frameValues('query'),reference:frameValues('reference')};if(isS3())Object.assign(point,S3Replay.snapshot());const url=URL.createObjectURL(new Blob([JSON.stringify(point,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download=`debug-${state.case}-stage${state.step+1}.json`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
document.addEventListener('keydown',e=>{if(['INPUT','SELECT','TEXTAREA','BUTTON'].includes(document.activeElement.tagName))return;if(e.code==='Space'){e.preventDefault();play();}if(e.code==='ArrowLeft'){e.preventDefault();stepFrame(-1);}if(e.code==='ArrowRight'){e.preventDefault();stepFrame(1);}});
if (typeof S3Replay!=='undefined') S3Replay.init();
Coaching.init();
if (typeof PoseReplay!=='undefined') PoseReplay.init();
if (typeof MotionDemo!=='undefined') MotionDemo.init();
loadCatalog();requestAnimationFrame(tick);
