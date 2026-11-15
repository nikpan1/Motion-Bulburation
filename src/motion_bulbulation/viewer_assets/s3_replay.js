/* Replay actual S3 stages and evidence without rerunning the analysis. */
const S3Replay = (() => {
  const stageInfo = {
    video: ['Nagrania', 'Próba i wzorzec', 'Odtwarzaj oryginalne powtórzenia.'],
    image_pose: ['Punkty 2D', 'Punkty na nagraniu', 'Zapisane obserwacje estymatora.'],
    spatial_pose: ['Poza 3D', 'Przestrzenna poza estymatora', 'Przeciągnij, aby obrócić szkielet.'],
    pose_stabilization: ['Stabilizacja pozy', 'Jak zmieniła się trajektoria punktu?', 'Wybierz punkt i odtwórz nagrania, żeby porównać oba ślady w tych samych klatkach.'],
    alignment: ['Dopasowanie', 'Które chwile porównano?', 'Wykres pokazuje wszystkie zapisane pary. Kliknij, aby przejść do chwili w próbie.'],
    interpretation: ['Biomechanika', 'Parametry modelu', 'Wyniki modelu w oryginalnych klatkach obu nagrań.'],
    deviations: ['Różnice', 'Gdzie wykonania się różnią?', 'Sprawdź zapisane przedziały odchylenia.'],
    proposals: ['Propozycje', 'Jak model ocenił zmianę?', 'Wybierz propozycję, a następnie zapisaną alternatywę.'],
    explanation: ['Wyjaśnienia', 'Na czym opiera się wskazówka?', 'Przejdź do dowodu dla zapisanego twierdzenia.'],
    result: ['Wynik', 'Co otrzymuje ćwiczący?', 'Przeczytaj samodzielny wynik lub obejrzyj symulację tej samej zmiany.'],
  };
  const stageRecords = {alignment:['alignment'], interpretation:['interpretation-query','interpretation-reference'],
    deviations:['paired','deviations'], proposals:['proposals'], explanation:['explanation']};
  const labels = {left_knee_flexion:'Zgięcie lewego kolana', right_knee_flexion:'Zgięcie prawego kolana',
    left_hip_flexion:'Zgięcie lewego biodra', right_hip_flexion:'Zgięcie prawego biodra'};
  const statuses = {ok:'Dostępny', unavailable:'Niedostępny', failed:'Błąd', withheld:'Wstrzymano',
    no_change:'Bez zmiany', selected:'Wybrano', alternative:'Alternatywa', rejected:'Odrzucono'};
  let variantKey, alternativeId = null, shownCase, shownRun, previousStage;
  const restore = (name,fallback) => {
    const fromUrl = new URLSearchParams(location.search).get(name);
    try {return fromUrl ?? JSON.parse(localStorage.getItem('motion-debug-v1'))?.[name] ?? fallback;}
    catch {return fromUrl ?? fallback;}
  };
  const bounded = (value,low,high,fallback) => Number.isFinite(Number(value))
    ? Math.max(low,Math.min(high,Number(value))) : fallback;
  let selectedJoint = restore('joint',''), neutral = false;
  let presentation=String(restore('presentation','0'))==='1';
  let compare=restore('compare','pair'), effectMode=restore('effect','both');
  let playback=restore('playback','auto');
  if (!['auto','mapped','natural'].includes(playback)) playback='auto';
  let poseView=restore('poseView','stable')==='raw' ? 'raw' : 'stable';
  let explanationIndex = Math.max(0, Math.floor(Number(restore('explanation',0))) || 0);
  const layers = {image:String(restore('imagePoints','1'))!=='0', corrected:String(restore('correctionLayer','1'))!=='0'};
  if (!['pair','query','reference','overlap'].includes(compare)) compare='pair';
  if (!['before','after','both'].includes(effectMode)) effectMode='both';
  const camera = {zoom:bounded(restore('zoom',1),.5,2.8,1),
    panX:bounded(restore('panX',0),-1,1,0),panY:bounded(restore('panY',.11),-1,1,.11)};
  const variant = () => data?.variants?.[variantKey];
  const record = key => variant()?.records[key];
  const stage = () => data.stages[state.step];
  const proposal = () => record('proposals')?.payload.episodes?.[state.candidate];
  const alternative = () => proposal()?.alternatives?.find(a => a.alternative_id === alternativeId);
  const status = value => statuses[value] || value || 'Brak zapisu';
  const nearest = (times, target) => times.reduce((best,t,i) => Math.abs(t-target) < Math.abs(times[best]-target) ? i : best, 0);
  const phaseClock = () => record('alignment')?.status==='ok' ? record('alignment').payload.time_map : null;
  const phaseReplay = () => Boolean(data?.demo?.phase_replay || phaseClock());
  const alignedStage = () => state.step >= data.stages.indexOf('alignment');
  const playbackMode = () => playback==='auto' ? (phaseReplay() && alignedStage() ? 'mapped' : 'natural') : playback;
  const methodName = () => ({'phase-dtw':'DTW fazowe',linear:'Dopasowanie liniowe',dtw:'DTW'})[variant()?.method];
  const poseRecord = (role, name) => {
    const pose=variant()?.pose?.[role];
    return (poseView==='raw' && ['image_pose','spatial_pose'].includes(stage()) && pose?.['raw_'+name]) || pose?.[name];
  };

  function load() {
    if (shownCase !== data.case.case_id || shownRun!==state.run) {
      if (shownCase === undefined) {
        variantKey = params.get('variant') || (saved.run===state.run ? saved.variant : null);
        alternativeId = params.get('alternative') || saved.alternative;
        if (data.demo?.phase_replay && !params.has('playback') && saved.run!==state.run) playback='auto';
      } else {
        if (shownRun!==state.run) {variantKey=null;playback='auto';}
        alternativeId = null;
        explanationIndex = 0;
        Coaching.resetEpisode();
      }
      shownCase = data.case.case_id;
      shownRun = state.run;
    }
    const keys = Object.keys(data.variants);
    if (!keys.includes(variantKey)) variantKey = data.demo?.preferred_variant || keys.find(key => key.endsWith('-dtw')) || keys[0];
    $('s3Variant').replaceChildren();
    keys.forEach(key => option($('s3Variant'), key,
      data.demo ? MotionDemo.variantLabel(data.variants[key]) : key.split('-').join(' · ')));
    $('s3Variant').value = variantKey;
    $('s3Playback').value=playback;
    $('s3PoseView').value=poseView;
    $('overlay').checked=layers.image;
    $('ghost').checked=layers.corrected;
    neutral=false;
    $('s3Neutral').setAttribute('aria-pressed','false');
  }

  function toggle(enabled) {
    $('s3VariantLabel').hidden = !enabled;
    $('steps').classList.toggle('s3-steps',enabled);
    $('s3PresentationBar').hidden = !enabled;
    document.body.classList.toggle('presentation',enabled && presentation);
    for (const id of ['route','model','scope']) $(id).parentElement.hidden = enabled;
    if (!enabled) {
      MotionDemo.render(null);
      PoseReplay.configure(null);
      $('s3PathPanel').hidden = true;
      $('s3Camera').hidden = true;
      $('s3EffectValue').hidden = true;
      $('s3Explanation').hidden = true;
      $('s3PhaseControls').hidden=true;
      $('s3PoseDiagnostics').hidden=true;
      $('s3PoseViewLabel').hidden=true;
      Coaching.hide();
      document.querySelectorAll('.player').forEach(el=>el.hidden=false);
      for (const role of ['query','reference']) {
        $(role+'Solid').hidden = true;
        $(role+'3d').hidden = false;
      }
    }
  }

  function configure() {
    state.step = Math.min(data.stages.length-1,state.step);
    const [,title,description] = stageInfo[stage()];
    $('steps').replaceChildren();
    data.stages.forEach((key,i) => {
      const button = document.createElement('button');
      button.textContent = stageInfo[key][0];
      if (data.demo) button.dataset.sequence=String(i+1).padStart(2,'0');
      button.classList.toggle('active', i === state.step);
      button.setAttribute('aria-current', i === state.step ? 'step' : 'false');
      button.classList.toggle('problem', (stageRecords[key] || []).some(key => record(key)?.status !== 'ok'));
      button.addEventListener('click', () => setStep(i));
      $('steps').append(button);
    });
    $('stageKicker').textContent = '';
    $('stageTitle').textContent = title;
    $('stageDescription').textContent = description;
    $('previous').disabled = !state.step;
    $('next').disabled = state.step === data.stages.length-1;
    $('scopeNotice').textContent = variant().route === 'P2'
      ? 'P2 · Model w jednostkach uda kalibracyjnego. Brak niezależnej skali fizycznej.'
      : 'P1 · Skala fizyczna i kierunek grawitacji z nagrania pozostają niezweryfikowane.';
    const failures = (stageRecords[stage()] || []).map(record).filter(entry => entry?.status !== 'ok');
    $('stageFailure').hidden = !failures.length || stage()==='explanation';
    $('stageFailure').textContent = failures.map(entry => entry ? status(entry.status)+' · '+entry.reasons.join(', ') : 'Ten etap nie ma zapisu.').join(' ');
    document.querySelectorAll('.geometry').forEach(el => el.hidden = !['spatial_pose','interpretation','deviations','proposals'].includes(stage()));
    $('s3Camera').hidden = !['interpretation','deviations','proposals'].includes(stage());
    for (const role of ['query','reference']) {
      $(role+'Solid').hidden = true;
      $(role+'3d').hidden = false;
    }
    $('s3PathPanel').hidden = stage() !== 'alignment';
    const bottom=record('alignment')?.payload.path?.phase?.query;
    $('s3PhaseControls').hidden=stage()!=='alignment' || !phaseReplay();
    $('s3Bottom').hidden=!bottom || !phaseClock();
    const comparisons=phaseClock() ? 'Klatki, wykres i porównanie korzystają z tej samej mapy czasu.'
      : 'Dla wybranego wariantu brak wiarygodnej mapy faz.';
    $('s3PhaseDescription').textContent=comparisons;
    const canCompare=['image_pose','spatial_pose'].includes(stage()) && variant().pose?.query?.raw_world;
    $('s3PoseViewLabel').hidden=!canCompare;
    $('s3PoseDiagnostics').hidden=!canCompare;
    if (canCompare) {
      $('stageDescription').textContent=poseView==='raw' ? 'Surowe obserwacje z estymatora.'
        : 'Obserwacje po stabilizacji w czasie. Zmień widok punktów, aby porównać ze ścieżką surową.';
    }
    $('analysis').hidden = true;
    $('corrections').hidden = stage() !== 'proposals';
    if (stage() === 'proposals') renderProposals();
    const coaching = stage()==='explanation' && variant().coaching;
    $('s3Explanation').hidden=stage()!=='explanation' || Boolean(coaching);
    if (coaching) Coaching.render();
    else Coaching.hide();
    if(stage()==='explanation' && !coaching){
      if(previousStage==='proposals'){
        const entries=record('explanation')?.payload.episodes || [];
        const selected=entries.findIndex(entry=>entry.episode_id===proposal()?.episode_id);
        if(selected>=0)explanationIndex=selected;
      }
      renderExplanation();
    }
    previousStage=stage();
    configurePresentation();
    MotionDemo.render(stage());
    PoseReplay.configure(stage(),variant());
  }

  function configurePresentation() {
    document.body.dataset.representation=stage();
    $('s3Presentation').textContent=presentation ? 'Tryb diagnostyczny' : 'Tryb prezentacji';
    $('s3Presentation').setAttribute('aria-pressed',String(presentation));
    $('s3Fullscreen').hidden=!presentation;
    $('s3CompareLabel').hidden=!presentation;
    $('s3EffectsLabel').hidden=!presentation || stage()!=='proposals';
    $('s3PresentationVariant').hidden=!presentation;
    $('s3PresentationVariant').textContent=data.demo ? MotionDemo.variantLabel(variant()) : variantKey.split('-').join(' · ');
    const stacked=compare==='overlap' && ['interpretation','deviations','proposals'].includes(stage());
    document.querySelector('.player.query').hidden = presentation && compare==='reference';
    document.querySelector('.player.reference').hidden = presentation && (compare==='query' || stacked);
    const players=document.querySelector('.players');
    players.classList.toggle('single',presentation && (compare==='query' || compare==='reference' || stacked));
    $('s3Compare').value=compare;
    $('s3Effects').value=effectMode;
    $('s3Joint').value=selectedJoint;
  }

  function pathDetails() {
    const path = record('alignment')?.payload.path;
    if (!path?.pairs.length) return {path, matches: []};
    const query = nearest(path.query.mapping.timestamps_s, $('queryVideo').currentTime);
    return {path, query, matches:path.pairs.filter(([i]) => i === query)};
  }

  function paint() {
    const target = referenceTime($('queryVideo').currentTime);
    const mapping=target === null ? 'Brak zapisanej mapy czasu dla tego wariantu.'
      : methodName()+' · odpowiadająca chwila wzorca: '+fmt(target,3)+' s.';
    const rates=['query','reference'].map(role=>data.videos[role].fps);
    const sourceRate=rates[0]===rates[1] ? rates[0]+' kl./s w obu źródłach'
      : 'Próba '+rates[0]+' kl./s · wzorzec '+rates[1]+' kl./s';
    if (phaseReplay()) {
      const mode=naturalPlayback() ? 'Źródłowe tempo' : target===null ? 'Brak wiarygodnego wyrównania' : 'Wyrównany ruch';
      const positions=['query','reference'].map(role=>{
        const v=data.videos[role], frame=actualFrame(role);
        return (role==='query' ? 'Próba ' : 'Wzorzec ')+fmt((frame-v.first_frame)/v.fps,2)+' s';
      });
      $('syncNote').textContent=[mode,...positions].join(' · ');
      $('progressLabel').textContent=positions.join(' · ');
    } else {
      $('syncNote').textContent=playbackMode()==='natural'
        ? 'Źródłowe tempo nagrań · '+sourceRate+'.'+(stage()==='alignment'?' '+mapping:'') : mapping;
    }
    if (!$('s3PoseDiagnostics').hidden) {
      const name=stage()==='image_pose' ? 'image' : 'world';
      const counts=['query','reference'].map(role=>{
        const point=variant().pose[role][name];
        const frame=point?.frame_indices.indexOf(actualFrame(role)) ?? -1;
        const repaired=point?.extras?.stabilization_interpolated?.[frame]?.filter(Boolean).length || 0;
        return (role==='query' ? 'Próba ' : 'Wzorzec ')+repaired;
      });
      $('s3PoseDiagnostics').textContent=poseView==='raw' ? 'Surowa estymacja w oryginalnych klatkach.'
        : 'Interpolowane punkty w bieżącej klatce · '+counts.join(' · ')+'.';
    }
    if (!$('s3Camera').hidden) renderJointValue();
    renderEffect();
    MotionDemo.paint();
    PoseReplay.paint();
    if ($('s3PathPanel').hidden) return;
    const canvas = setupCanvas('s3Path');
    if (!canvas) return;
    const {ctx,w,h} = canvas, {path, query, matches} = pathDetails();
    $('s3PathReadout').textContent = matches.length
      ? 'Próba '+fmt(path.query.mapping.timestamps_s[query],3)+' s · zapisane chwile wzorca '+matches.map(([,j]) => fmt(path.reference.mapping.timestamps_s[j],3)).join(', ')+' s'
      : 'Nie zapisano ścieżki dla tego przypadku.';
    if (!matches.length) return;
    const left = 42, right = w-22, top = 14, bottom = h-30;
    const x = i => left+path.query.progress[i]*(right-left);
    const y = j => bottom-path.reference.progress[j]*(bottom-top);
    ctx.strokeStyle = '#cad6df';
    ctx.strokeRect(left,top,right-left,bottom-top);
    ctx.beginPath();ctx.moveTo(left,bottom);ctx.lineTo(right,top);ctx.stroke();
    if (path.phase) {
      const [qs,,qe]=path.phase.query.bottom,[rs,,re]=path.phase.reference.bottom;
      ctx.fillStyle='rgba(8,127,140,.15)';
      ctx.fillRect(x(qs),y(re),Math.max(2,x(qe)-x(qs)),Math.max(2,y(rs)-y(re)));
    }
    ctx.beginPath();path.pairs.forEach(([i,j],k) => k ? ctx.lineTo(x(i),y(j)) : ctx.moveTo(x(i),y(j)));
    ctx.strokeStyle = record('alignment').status === 'ok' ? colors.query : '#ad5830';
    ctx.lineWidth = 2;ctx.stroke();
    ctx.fillStyle = colors.reference;
    matches.forEach(([i,j]) => {ctx.beginPath();ctx.arc(x(i),y(j),4.5,0,2*Math.PI);ctx.fill();});
    ctx.fillStyle = '#61717b';ctx.font = '12px system-ui';
    ctx.fillText('Próba',right-38,h-8);ctx.fillText('Wzorzec',2,top+2);
  }

  function frameValues(role) {
    const frame = actualFrame(role), current = record('interpretation-'+role);
    const i = current?.timing.input?.frame_indices.indexOf(frame) ?? -1;
    if (stage() === 'alignment') {
      const {path,matches} = pathDetails();
      return {frame, status:record('alignment')?.status,matches:matches.map(([q,r]) => {
        const mapped = (side,index) => {
          const m = path[side].mapping;
          return {frame:m.frame_positions[index],time:m.timestamps_s[index],
            bracket:[m.left_frame_indices[index],m.right_frame_indices[index],m.right_weights[index]]};
        };
        return {query:mapped('query',q),reference:mapped('reference',r)};
      })};
    }
    const parameters = Object.entries(current?.payload.parameters || {}).map(([name,p]) => ({
      name, value:i<0 ? null : p.values[i], unit:p.unit, supported:i>=0 && p.valid[i], reason:p.reasons[i],
    }));
    return {frame, status:current?.status, parameters,
      coordinates:i>=0 ? current.payload.native_coordinates[i] : null,
      effect:role==='query' ? alternative()?.frames?.find(f => f.frame_index === frame) : undefined};
  }

  function correctionAt(frame) {
    if (proposal()?.status !== 'selected' || proposal()?.selected_alternative_id !== alternativeId) return null;
    return alternative()?.frames?.find(f=>!f.context && f.frame_index===frame) || null;
  }

  function geometry(role) {
    if ($(role+'3d').parentElement.hidden || document.querySelector('.player.'+role).hidden) return;
    if (drawSolidScene(role)) return;
    const canvas = setupCanvas(role+'3d'), current = record('interpretation-'+role);
    if (!canvas) return;
    const {ctx,w,h} = canvas, i = current?.timing.input?.frame_indices.indexOf(actualFrame(role)) ?? -1;
    const points = current?.payload.positions?.[i], names = current?.payload.joint_names || [];
    $(role+'GeometryNote').textContent = (variant()?.scenes?.[role]?.status === 'ok'
      ? 'Renderer brył niedostępny. ' : '')+'Natywne pozycje modelu w oryginalnej klatce.';
    if (!points?.some(finitePoint)) {
      ctx.fillStyle = '#61717b';ctx.font = '13px system-ui';ctx.textAlign = 'center';
      ctx.fillText('Brak dostępnej rekonstrukcji w tej klatce',w/2,h/2);
      return;
    }
    const pivot = points[names.indexOf('left_hip')] || [0,0,0], scale = h*.64/(variant().route==='P2' ? 3.1 : 1.4);
    const c = Math.cos(state.yaw), s = Math.sin(state.yaw), cp = Math.cos(state.pitch), sp = Math.sin(state.pitch);
    const project = p => {
      const [x,y,z] = p.map((v,j) => v-pivot[j]);
      return [w/2+(x*c+z*s)*scale,h*.46-(y*cp-(-x*s+z*c)*sp)*scale];
    };
    skeleton(ctx,points,names,points.map(finitePoint),project,colors[role]);
    const effect = role==='query' && stage()==='proposals' && $('ghost').checked && correctionAt(actualFrame('query'));
    if (Array.isArray(effect?.landmarks_after))
      skeleton(ctx,effect.landmarks_after,names,effect.landmarks_after.map(finitePoint),project,colors.corrected);
  }

  function drawSolidScene(role) {
    const canvas=$(role+'Solid'), skeletonCanvas=$(role+'3d'), scene=variant()?.scenes?.[role];
    if (scene?.status !== 'ok' || typeof S3Spatial==='undefined') {
      canvas.hidden=true;skeletonCanvas.hidden=false;
      return false;
    }
    const frame=neutral ? {...scene.neutral,frame_index:-1,joint_frames:{}} : scene.frames[actualFrame(role)];
    canvas.hidden=false;skeletonCanvas.hidden=true;
    const models=frame ? [{scene,frame,role}] : [];
    const corrected=role==='query' && !neutral && stage()==='proposals' && $('ghost').checked
      && scene.corrections[proposal()?.episode_id]?.[alternativeId]?.[actualFrame('query')];
    if (corrected && (!presentation || effectMode!=='before')) {
      if (presentation && effectMode==='after') models.length=0;
      models.push({scene,frame:corrected,role:'corrected'});
    }
    if (presentation && compare==='overlap' && role==='query') {
      const reference=variant().scenes.reference, other=reference?.frames?.[actualFrame('reference')];
      if (other) models.unshift({scene:reference,frame:other,role:'reference'});
    }
    const result=S3Spatial.draw(canvas,models,{...camera,yaw:state.yaw,pitch:state.pitch},selectedJoint);
    if (result === 'webgl_unavailable') {
      canvas.hidden=true;skeletonCanvas.hidden=false;
      return false;
    }
    $(role+'GeometryNote').textContent = frame
      ? (neutral ? 'Pozycja neutralna modelu · podgląd geometrii.' : 'Siatka pomocnicza · szare segmenty oznaczają przyjęte założenia.')
        +(!neutral && scene.full_body_fit ? ' Przygaszony kolor oznacza częściowe wsparcie obserwacji.' : '')
        +(presentation && compare==='overlap' && role==='query' ? ' Turkus: próba. Bursztyn: wzorzec.' : '')
        +(corrected ? ' Fiolet: zapisany efekt.' : '')
      : 'Brak dostępnej konfiguracji modelu dla tej klatki.';
    return true;
  }

  function renderEffect() {
    const output=$('s3EffectValue');
    const active=stage()==='proposals' && proposal();
    const selected=active?.status==='selected' && proposal().selected_alternative_id===alternativeId;
    output.hidden=!active;
    if (!active) return;
    const frame=correctionAt(actualFrame('query'));
    const changes=Object.entries(frame?.delta_rad || {}).map(([key,value])=>key+' '+(value>=0?'+':'')+fmt(value*180/Math.PI,1)+'°');
    output.textContent=changes.length ? 'Zmiana współrzędnych modelu · '+changes.join(' · ')
      : selected ? 'W tej klatce brak zapisanego efektu wybranej propozycji.' : 'Wybrana alternatywa dostępna w diagnostyce.';
  }

  function renderJointValue() {
    if (typeof S3Spatial==='undefined') return;
    const joint=S3Spatial.jointNames[selectedJoint], output=$('s3JointValue');
    if (!joint) {output.textContent='';return;}
    const selectedSide=selectedJoint.endsWith('_l') ? 'left' : 'right';
    const values=['query','reference'].map(role => {
      const saved=frameValues(role).parameters;
      const kneeShape=selectedJoint.startsWith('walker_knee_') && saved.find(item=>item.name===selectedSide+'_knee_shape_angle');
      const semantic=saved.find(item=>item.name===joint[1]);
      const p=semantic?.supported ? semantic : kneeShape?.supported ? kneeShape : semantic;
      if(p?.supported)return fmt(p.value,1)+'°';
      const scene=variant().scenes?.[role], frame=actualFrame(role);
      const row=scene?.timing.frame_indices.indexOf(frame) ?? -1;
      const native=scene?.full_body_fit?.coordinates?.[joint[2]];
      if(row>=0 && native?.support?.[row] && native.unit==='rad' && Number.isFinite(native.values[row])){
        return fmt(native.values[row]*180/Math.PI,1)+'° (dopasowanie)';
      }
      return 'brak wsparcia pomiaru';
    });
    output.textContent=neutral ? joint[0]+' · pozycja neutralna' : joint[0]+' · próba '+values[0]+' · wzorzec '+values[1];
  }

  function resetCamera() {
    Object.assign(camera,{zoom:1,panX:0,panY:.11});
  }

  function bindSolid(canvas) {
    let drag;
    canvas.addEventListener('pointerdown',e=>{
      drag={x:e.clientX,y:e.clientY,shift:e.shiftKey || e.button===1,moved:false};
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener('pointermove',e=>{
      if(!drag) return;
      const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
      drag.moved=drag.moved || (Math.abs(dx)+Math.abs(dy)>1);
      if(drag.shift){camera.panX=bounded(camera.panX+dx*.002,-1,1,0);camera.panY=bounded(camera.panY-dy*.002,-1,1,.11);}
      else{state.yaw+=dx*.009;state.pitch=Math.max(-1.25,Math.min(1.25,state.pitch+dy*.008));}
      drag.x=e.clientX;drag.y=e.clientY;paint();
    });
    canvas.addEventListener('pointerup',e=>{
      if(drag && !drag.moved && typeof S3Spatial!=='undefined') {
        selectedJoint=S3Spatial.hitTest(canvas,e.clientX,e.clientY) || selectedJoint;
        $('s3Joint').value=selectedJoint;paint();
      }
      drag=null;remember();
    });
    canvas.addEventListener('pointercancel',()=>{drag=null;});
    canvas.addEventListener('wheel',e=>{
      e.preventDefault();camera.zoom=Math.max(.5,Math.min(2.8,camera.zoom*Math.exp(-e.deltaY*.001)));paint();remember();
    },{passive:false});
    canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();paint();});
    canvas.addEventListener('webglcontextrestored',()=>{S3Spatial.reset(canvas);paint();});
  }

  function renderProposals() {
    const episodes = record('proposals')?.payload.episodes || [];
    if (state.candidate >= episodes.length) state.candidate = 0;
    const active = proposal(), entries = active?.alternatives || [];
    if (!entries.some(a => a.alternative_id === alternativeId))
      alternativeId = active?.selected_alternative_id || entries[0]?.alternative_id || null;
    $('candidateCards').innerHTML = episodes.length ? '' : '<p>Brak zapisanych propozycji.</p>';
    episodes.forEach((entry,i) => {
      const button = document.createElement('button');
      button.className = 'candidate'+(i === state.candidate ? ' selected' : '');
      button.textContent = [entry.rank && '#'+entry.rank,entry.criterion?.parameter || entry.episode_id,status(entry.status)].filter(Boolean).join(' · ');
      button.addEventListener('click', () => {
        state.candidate=i;alternativeId=null;
        const knee=/^(left|right)_knee_/.exec(entry.criterion?.parameter || '');
        if(knee){selectedJoint='walker_knee_'+knee[1][0];$('s3Joint').value=selectedJoint;}
        renderProposals();jump();remember();
      });
      $('candidateCards').append(button);
    });
    if (entries.length) {
      const select = document.createElement('select');
      select.setAttribute('aria-label','Zapisana alternatywa propozycji');
      entries.forEach(a => option(select,a.alternative_id,a.alternative_id+' · '+(a.alternative_id===active.selected_alternative_id ? 'wybrana' : status(a.status))));
      select.value = alternativeId;
      select.addEventListener('change', () => {alternativeId=select.value;renderProposals();renderInspector();paint();remember();});
      $('candidateCards').append(select);
    }
    $('jumpPhase').disabled = !alternative()?.frames?.length;
    $('correctionNote').textContent = [active?.reason,alternative()?.reason].filter(Boolean).join(' · ')
      || 'Podgląd zmiany pokazuje wybraną propozycję w jej zapisanych klatkach.';
  }

  function jump() {
    const frames = alternative()?.frames;
    if (!frames?.length) return;
    const m = data.videos.query, frame = frames[Math.floor(frames.length/2)].frame_index;
    pause();seekProgress((frame-m.first_frame)/Math.max(1,m.last_frame-m.first_frame),{match:true});
  }

  function explanationFrames(entry) {
    const source=record('proposals')?.payload.episodes?.find(e=>e.episode_id===entry?.episode_id);
    const frames=source?.alternatives?.find(a=>a.alternative_id===source.selected_alternative_id)?.frames
      ?.filter(frame=>!frame.context).map(frame=>frame.frame_index);
    if(frames?.length)return frames;
    const criterion=source?.criterion;
    return criterion?.frame_indices || [];
  }

  function explanationTitle(entry,index) {
    const frames=explanationFrames(entry);
    const interval=frames.length ? ' · klatki '+frames[0]+'–'+frames.at(-1) : '';
    return 'Przedział '+(index+1)+interval+' · '+status(entry.status);
  }

  function renderExplanation() {
    const savedExplanation=record('explanation'), payload=savedExplanation?.payload;
    const episodes=payload?.episodes || [];
    if(explanationIndex>=episodes.length)explanationIndex=0;
    const active=episodes[explanationIndex];
    const select=$('s3FeedbackEpisode');
    select.replaceChildren();
    episodes.forEach((entry,index)=>option(select,String(index),explanationTitle(entry,index)));
    select.value=String(explanationIndex);
    $('s3FeedbackEpisodeLabel').hidden=episodes.length<2;
    $('s3FeedbackStatus').textContent=active ? status(active.status) : episodes.length ? 'Zapis analizy' : 'Brak wskazówki';
    $('s3FeedbackTitle').textContent=active?.status==='selected'?'Wskazówka ruchowa':'Wynik analizy';
    const scope=payload?.scope_note?.pl;
    $('s3FeedbackScope').textContent=scope || '';
    $('s3FeedbackScope').hidden=!scope;
    const message=active?.text?.pl || payload?.text?.pl;
    const reasons=savedExplanation?.reasons?.length ? savedExplanation.reasons : variant()?.reasons || [];
    $('s3FeedbackText').replaceChildren();
    const intro=message || (reasons.length ? 'Nie można wyświetlić wskazówki dla tego wariantu.' : 'Brak zapisanego wyjaśnienia dla tego wariantu.');
    for(const statement of intro.split(/\n+/).filter(Boolean)){
      const p=document.createElement('p');p.textContent=statement;$('s3FeedbackText').append(p);
    }
    if(!message && reasons.length){
      const reason=document.createElement('p');reason.className='feedback-reason';
      reason.textContent='Powód: '+reasons.join(', ');$('s3FeedbackText').append(reason);
    }
    const sources=variant()?.evidence || {};
    const labels={explanation:'Zapis wyjaśnienia',proposals:'Ocena propozycji',criteria:'Kryteria',alignment:'Mapa czasu'};
    $('s3FeedbackEvidence').innerHTML=links(Object.fromEntries(Object.keys(labels).filter(key=>sources[key])
      .map(key=>[labels[key],sources[key]])));
    $('s3FeedbackJump').hidden=!explanationFrames(active).length || !alignment();
  }

  function inspector() {
    const items = stageRecords[stage()] || [];
    if (state.tab === 'sources') return links({...data.evidence,...variant()?.evidence});
    if (state.tab === 'diagnosis') {
      return table(['Zapis','Stan','Powód'],items.map(key => [key,status(record(key)?.status),record(key)?.reasons.join(', ')]))
        + items.map(key => details(key,record(key)?.payload)).join('');
    }
    if (stage() === 'alignment') {
      const {matches} = frameValues('query');
      return table(['Klatka próby','Klatka wzorca','Czas próby [s]','Czas wzorca [s]'],
        matches.map(({query,reference}) => [fmt(query.frame,2),fmt(reference.frame,2),fmt(query.time,3),fmt(reference.time,3)]))
        + details('Granice interpolacji',matches)
        + details('Kontrola ścieżki',record('alignment')?.payload.diagnostics);
    }
    if (stage() === 'explanation') {
      const payload=record('explanation')?.payload;
      return (payload?.episodes||[]).map((entry,index)=>'<article><h3>'+esc(explanationTitle(entry,index))+'</h3>'
          +(entry.claims||[]).map(claim=>'<div><strong>'+esc(claim.kind)+'</strong>'+links(Object.fromEntries(
            (claim.evidence||[]).flatMap(({source,pointer})=>variant().evidence[source]
              ? [[source+' '+pointer,variant().evidence[source]]] : [])))+'</div>').join('')
          +details('Twierdzenia i wskaźniki dowodu',entry.claims)+'</article>').join('')
        +links(variant()?.evidence);
    }
    const views = ['query','reference'].map(role => {
      const values = frameValues(role);
      return '<div><h3>'+ (role==='query'?'Próba':'Wzorzec') +'</h3>' +
        table(['Parametr','Wartość','Jednostka','Wsparcie'],values.parameters.map(p =>
          [labels[p.name] || p.name,fmt(p.value),p.unit,p.supported ? 'dostępny' : p.reason]))
        + details('Zapis tej klatki',values) + '</div>';
    });
    const extra = stage()==='proposals' ? details('Zmiana i ocena alternatywy',alternative())
      : stage()==='deviations' ? details('Zapisane przedziały różnic',record('deviations')?.payload) : '';
    return '<div class="values-grid">'+views.join('')+'</div>'+extra;
  }

  function init() {
    $('s3Variant').addEventListener('change', () => {
      pause();MotionDemo.stopAnimation();variantKey=$('s3Variant').value;state.candidate=0;explanationIndex=0;alternativeId=null;Coaching.resetEpisode();configure();seekProgress(state.progress);
    });
    $('s3Path').addEventListener('click', e => {
      const rect=$('s3Path').getBoundingClientRect();
      pause();seekProgress((e.clientX-rect.left-42)/Math.max(1,rect.width-64),{match:true});
    });
    $('s3Playback').addEventListener('change',()=>{
      pause();playback=$('s3Playback').value;seekProgress(state.progress);
    });
    $('s3PoseView').addEventListener('change',()=>{
      poseView=$('s3PoseView').value;configure();
    });
    $('s3Bottom').addEventListener('click',()=>{
      if (!phaseClock()) return;
      const path=record('alignment').payload.path;
      pause();
      if (playbackMode()==='natural') {playback='mapped';$('s3Playback').value=playback;}
      seekProgress(path.query.progress[path.phase.query.bottom[1]],{match:true});
    });
    $('s3FeedbackEpisode').addEventListener('change',()=>{
      explanationIndex=Number($('s3FeedbackEpisode').value);renderExplanation();remember();
    });
    $('s3FeedbackJump').addEventListener('click',()=>{
      const active=record('explanation')?.payload.episodes?.[explanationIndex];
      const frames=explanationFrames(active);
      if(!frames.length)return;
      const bounds=data.videos.query;
      pause();seekProgress((frames[Math.floor(frames.length/2)]-bounds.first_frame)/Math.max(1,bounds.last_frame-bounds.first_frame),{match:true});
    });
    if(typeof S3Spatial!=='undefined') {
      Object.entries(S3Spatial.jointNames).forEach(([name,[label]])=>option($('s3Joint'),name,label));
      $('s3Joint').addEventListener('change',()=>{selectedJoint=$('s3Joint').value;paint();remember();});
    }
    $('s3Front').addEventListener('click',()=>{state.yaw=Math.PI/2;state.pitch=.06;resetCamera();paint();remember();});
    $('s3Side').addEventListener('click',()=>{state.yaw=0;state.pitch=.06;resetCamera();paint();remember();});
    $('s3Neutral').addEventListener('click',()=>{neutral=!neutral;$('s3Neutral').setAttribute('aria-pressed',String(neutral));paint();});
    $('s3Presentation').addEventListener('click',()=>{
      presentation=!presentation;
      if(!presentation && document.fullscreenElement) document.exitFullscreen().catch(()=>{});
      configure();
    });
    $('s3Fullscreen').addEventListener('click',async()=>{
      try {
        if(document.fullscreenElement) await document.exitFullscreen();
        else await document.documentElement.requestFullscreen();
      } catch {
        $('s3Fullscreen').textContent='Pełny ekran niedostępny';
      }
    });
    document.addEventListener('fullscreenchange',()=>{
      $('s3Fullscreen').textContent=document.fullscreenElement ? 'Zakończ pełny ekran' : 'Pełny ekran';
      paint();
    });
    $('s3Compare').addEventListener('change',()=>{compare=$('s3Compare').value;configure();});
    $('s3Effects').addEventListener('change',()=>{effectMode=$('s3Effects').value;paint();remember();});
    $('overlay').addEventListener('change',()=>{if(isS3()){layers.image=$('overlay').checked;remember();}});
    $('ghost').addEventListener('change',()=>{if(isS3()){layers.corrected=$('ghost').checked;remember();}});
  }
  return {load,toggle,configure,paint,geometry,frameValues,inspector,jump,init,variant,record,bindSolid,resetCamera,
    playbackMode,phaseClock,phaseReplay,poseRecord,
    snapshot: () => ({...Coaching.snapshot(),variant:variantKey,alternative:alternativeId || '',presentation:presentation ? '1':'0',
      playback,poseView,explanation:explanationIndex,
      compare,effect:effectMode,joint:selectedJoint,imagePoints:layers.image ? '1':'0',
      correctionLayer:layers.corrected ? '1':'0',...camera})};
})();
