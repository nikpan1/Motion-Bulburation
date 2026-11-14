/* Replay actual S3 stages and evidence without rerunning the analysis. */
const S3Replay = (() => {
  const stageInfo = {
    video: ['Nagrania', 'Próba i wzorzec', 'Odtwarzaj oryginalne powtórzenia.'],
    image_pose: ['Punkty 2D', 'Punkty na nagraniu', 'Zapisane obserwacje estymatora.'],
    spatial_pose: ['Poza 3D', 'Przestrzenna poza estymatora', 'Przeciągnij, aby obrócić szkielet.'],
    alignment: ['Dopasowanie', 'Które chwile porównano?', 'Wykres pokazuje wszystkie zapisane pary. Kliknij, aby przejść do chwili w próbie.'],
    interpretation: ['Biomechanika', 'Parametry modelu', 'Wyniki modelu w oryginalnych klatkach obu nagrań.'],
    deviations: ['Różnice', 'Gdzie wykonania się różnią?', 'Sprawdź zapisane przedziały odchylenia.'],
    proposals: ['Propozycje', 'Jak model ocenił zmianę?', 'Wybierz propozycję, a następnie zapisaną alternatywę.'],
    explanation: ['Wyjaśnienia', 'Na czym opiera się wskazówka?', 'Przejdź do dowodu dla zapisanego twierdzenia.'],
  };
  const stageRecords = {alignment:['alignment'], interpretation:['interpretation-query','interpretation-reference'],
    deviations:['paired','deviations'], proposals:['proposals'], explanation:['explanation']};
  const labels = {left_knee_flexion:'Zgięcie lewego kolana', right_knee_flexion:'Zgięcie prawego kolana',
    left_hip_flexion:'Zgięcie lewego biodra', right_hip_flexion:'Zgięcie prawego biodra'};
  const statuses = {ok:'Dostępny', unavailable:'Niedostępny', failed:'Błąd', withheld:'Wstrzymano',
    no_change:'Bez zmiany', selected:'Wybrano', alternative:'Alternatywa', rejected:'Odrzucono'};
  let variantKey, alternativeId = null, shownCase;
  const variant = () => data?.variants?.[variantKey];
  const record = key => variant()?.records[key];
  const stage = () => data.stages[state.step];
  const proposal = () => record('proposals')?.payload.episodes?.[state.candidate];
  const alternative = () => proposal()?.alternatives?.find(a => a.alternative_id === alternativeId);
  const status = value => statuses[value] || value || 'Brak zapisu';
  const nearest = (times, target) => times.reduce((best,t,i) => Math.abs(t-target) < Math.abs(times[best]-target) ? i : best, 0);

  function load() {
    if (shownCase !== data.case.case_id) {
      if (shownCase === undefined) {
        variantKey = params.get('variant') || saved.variant;
        alternativeId = params.get('alternative') || saved.alternative;
      } else alternativeId = null;
      shownCase = data.case.case_id;
    }
    const keys = Object.keys(data.variants);
    if (!keys.includes(variantKey)) variantKey = keys.find(key => key.endsWith('-dtw')) || keys[0];
    $('s3Variant').replaceChildren();
    keys.forEach(key => option($('s3Variant'), key, key.split('-').join(' · ')));
    $('s3Variant').value = variantKey;
  }

  function toggle(enabled) {
    $('s3VariantLabel').hidden = !enabled;
    $('steps').classList.toggle('s3-steps',enabled);
    for (const id of ['route','model','scope']) $(id).parentElement.hidden = enabled;
    if (!enabled) $('s3PathPanel').hidden = true;
  }

  function configure() {
    state.step = Math.min(data.stages.length-1,state.step);
    const [,title,description] = stageInfo[stage()];
    $('steps').replaceChildren();
    data.stages.forEach((key,i) => {
      const button = document.createElement('button');
      button.textContent = stageInfo[key][0];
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
    $('stageFailure').hidden = !failures.length;
    $('stageFailure').textContent = failures.map(entry => entry ? status(entry.status)+' · '+entry.reasons.join(', ') : 'Ten etap nie ma zapisu.').join(' ');
    document.querySelectorAll('.geometry').forEach(el => el.hidden = !['spatial_pose','interpretation','deviations','proposals'].includes(stage()));
    $('s3PathPanel').hidden = stage() !== 'alignment';
    $('analysis').hidden = true;
    $('corrections').hidden = stage() !== 'proposals';
    if (stage() === 'proposals') renderProposals();
  }

  function pathDetails() {
    const path = record('alignment')?.payload.path;
    if (!path?.pairs.length) return {path, matches: []};
    const query = nearest(path.query.mapping.timestamps_s, $('queryVideo').currentTime);
    return {path, query, matches:path.pairs.filter(([i]) => i === query)};
  }

  function paint() {
    const target = referenceTime($('queryVideo').currentTime);
    $('syncNote').textContent = target === null ? 'Brak zatwierdzonej mapy czasu dla tego wariantu.'
      : variant().method.toUpperCase()+' · wzorzec w zapisanej mapie: '+fmt(target,3)+' s.';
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

  function geometry(role) {
    if ($(role+'3d').parentElement.hidden) return;
    const canvas = setupCanvas(role+'3d'), current = record('interpretation-'+role);
    if (!canvas) return;
    const {ctx,w,h} = canvas, i = current?.timing.input?.frame_indices.indexOf(actualFrame(role)) ?? -1;
    const points = current?.payload.positions?.[i], names = current?.payload.joint_names || [];
    $(role+'GeometryNote').textContent = 'Natywne pozycje modelu w oryginalnej klatce.';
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
    const accepted = proposal()?.status === 'selected' && proposal()?.selected_alternative_id === alternativeId;
    const effect = role==='query' && stage()==='proposals' && accepted && $('ghost').checked
      && alternative()?.frames?.find(f => f.frame_index===actualFrame('query'));
    if (Array.isArray(effect?.landmarks_after))
      skeleton(ctx,effect.landmarks_after,names,effect.landmarks_after.map(finitePoint),project,colors.corrected);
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
      button.textContent = [entry.episode_id,status(entry.status)].filter(Boolean).join(' · ');
      button.addEventListener('click', () => {state.candidate=i;alternativeId=null;renderProposals();jump();remember();});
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
    $('correctionNote').textContent = (active?.reasons || []).join(' · ') || 'Podgląd zmiany pokazuje wybraną propozycję w jej zapisanych klatkach.';
  }

  function jump() {
    const frames = alternative()?.frames;
    if (!frames?.length) return;
    const m = data.videos.query, frame = frames[Math.floor(frames.length/2)].frame_index;
    pause();seekProgress((frame-m.first_frame)/Math.max(1,m.last_frame-m.first_frame));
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
    if (stage() === 'explanation') return details('Twierdzenia i dowody',record('explanation')?.payload)+links(variant()?.evidence);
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
      pause();variantKey=$('s3Variant').value;state.candidate=0;alternativeId=null;configure();seekProgress(state.progress);
    });
    $('s3Path').addEventListener('click', e => {
      const rect=$('s3Path').getBoundingClientRect();
      pause();seekProgress((e.clientX-rect.left-42)/Math.max(1,rect.width-64));
    });
  }
  return {load,toggle,configure,paint,geometry,frameValues,inspector,jump,init,variant,record,
    snapshot: () => ({variant:variantKey,alternative:alternativeId || ''})};
})();
