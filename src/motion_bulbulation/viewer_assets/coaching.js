/* Evidence-backed coaching controls shared by saved S4 and S5 reports. */
const Coaching = (() => {
  const strings = {
    pl: {
      selected:'Wskazówka do tego powtórzenia', empty:'Brak wskazówki', language:'Język wskazówki',
      still:'Pokaż porównaną chwilę', replay:'Odtwórz porównany fragment', other:'Pozostałe wskazówki',
      episode:'Wskazówka', primary:'Główna wskazówka',
      independent:'Każdą zmianę sprawdzono osobno. Wybierz wskazówkę, aby zobaczyć jej fragment.',
      details:'Dane i źródła', recording:'Twoje nagranie', reference:'Wzorzec', simulated:'Po symulacji',
      peak:'Największa zmiana współrzędnej kolana w symulacji',
      comparison:'Średnie zgięcie kolana w porównanym fragmencie',
      scores:'Wynik łączny modelu (mniej = lepiej)',
      selection:'Kolejność wynika z poprawy wyniku modelu. Przy remisie model preferuje mniejszą zmianę i mniej zmienianych współrzędnych.',
      disagreement:'Inny wariant wskazuje inną stronę lub kierunek. Zmień wariant, aby porównać obie wskazówki.',
      missingComparison:'Dostępność wskazówki zależy od wariantu. Zmień wariant, aby zobaczyć jego wynik.',
      short:'To krótki fragment. Zatrzymaj obraz lub odtwórz go wolniej, żeby zobaczyć moment różnicy.',
      marking:'W porównanym fragmencie obwódka wskazuje omawiane kolano, gdy punkt 2D jest dostępny.',
      alignment:'Dopasowanie nagrań', paired:'Porównane chwile', deviations:'Przedziały różnic',
      criteria:'Kryteria oceny', queryFit:'Model próby', referenceFit:'Model wzorca', proposals:'Ocena zmian',
      coaching:'Zapis wskazówki i adresy dowodów',
      measureNative:'oszacowanie z modelu stawu', measureShape:'kąt wyliczony z położenia biodra, kolana i kostki w modelu',
    },
    en: {
      selected:'Cue for this repetition', empty:'No cue', language:'Cue language',
      still:'Show the matched moment', replay:'Play the matched interval', other:'Other cues',
      episode:'Cue', primary:'Primary cue',
      independent:'Each change was evaluated separately. Select a cue to see its interval.',
      details:'Measurements and sources', recording:'Your recording', reference:'Reference', simulated:'After simulation',
      peak:'Largest simulated change in the knee coordinate',
      comparison:'Average knee bend in the matched interval',
      scores:'Overall model score (lower is better)',
      selection:'The order follows model score improvement. Ties favor a smaller change and fewer changed coordinates.',
      disagreement:'Another variant points to a different side or direction. Switch variants to compare both cues.',
      missingComparison:'Cue availability depends on the variant. Switch variants to see the other result.',
      short:'This interval is brief. Pause or replay it more slowly to see the exact moment.',
      marking:'In the matched interval, a ring marks the knee when a 2D point is available.',
      alignment:'Video alignment', paired:'Matched moments', deviations:'Difference intervals',
      criteria:'Evaluation criteria', queryFit:'Recording model', referenceFit:'Reference model', proposals:'Model evaluation',
      coaching:'Saved cue and evidence pointers',
      measureNative:'estimated from the joint model', measureShape:'angle from the modeled hip, knee and ankle positions',
    },
  };
  const savedLanguage = new URLSearchParams(location.search).get('language');
  let language = savedLanguage === 'en' ? 'en' : 'pl';
  let episodeId = new URLSearchParams(location.search).get('cue') || '';
  let active = null, shown = null, reviewWindow = null;
  const wording = () => strings[language];
  const number = (value, digits) => new Intl.NumberFormat(language, {
    minimumFractionDigits:digits, maximumFractionDigits:digits,
  }).format(value);
  const timeRange = episode => episode.interval.query_elapsed_s.map(t=>number(t,2)).join('–')+' s';
  const variantName = v => [v.route,v.model,v.method.toUpperCase()].join(' · ');
  function report() {return S3Replay.variant()?.coaching;}

  function hide() {
    $('coachingPanel').hidden=true;
    $('timeline').style.removeProperty('--cue-start');
    $('timeline').style.removeProperty('--cue-end');
    $('timeline').classList.remove('cue-interval');
  }

  function disagreement() {
    const variants = Object.values(data.variants).flatMap(v=>v.coaching ? [v.coaching] : []);
    const primary = report().episodes[0];
    const differs = primary && variants.some(v=>v.episodes[0] &&
      (v.episodes[0].side !== primary.side || v.episodes[0].direction !== primary.direction));
    const unavailable = variants.length > 1 && variants.some(v=>!v.episodes.length);
    const notes = [differs ? wording().disagreement : '', unavailable ? wording().missingComparison : ''];
    $('coachingDisagreement').hidden=!notes.some(Boolean);
    $('coachingDisagreement').textContent=notes.filter(Boolean).join(' ');
  }

  function measurements() {
    const t = wording(), sources = S3Replay.variant().evidence;
    const labels = {alignment:t.alignment, paired:t.paired, deviations:t.deviations, criteria:t.criteria,
      'interpretation-query':t.queryFit, 'interpretation-reference':t.referenceFit,
      proposals:t.proposals, coaching:t.coaching};
    $('coachingSources').innerHTML=links(Object.fromEntries(Object.entries(labels)
      .filter(([key])=>sources[key]).map(([key,label])=>[label,sources[key]])));
    $('coachingScope').textContent=report().scope[language];
    const panel = $('coachingNumbers');
    panel.replaceChildren();
    if (!active) return;
    const m = active.measurements;
    const definition = active.parameter.endsWith('_shape_angle') ? t.measureShape : t.measureNative;
    const heading = document.createElement('p');
    heading.textContent=t.comparison+' · '+definition;
    panel.append(heading);
    const list = document.createElement('dl');
    list.className='coaching-angles';
    for (const [label,key] of [[t.recording,'recording_deg'],[t.reference,'reference_deg'],[t.simulated,'simulated_deg']]) {
      const dt=document.createElement('dt'), dd=document.createElement('dd');
      dt.textContent=label;dd.textContent=number(m[key],1)+'°';list.append(dt,dd);
    }
    panel.append(list);
    for (const statement of [t.peak+' · '+number(Math.abs(m.native_peak_deg),1)+'°',
      t.scores+' · '+number(m.objective_before,2)+' → '+number(m.objective_after,2),t.selection]) {
      const p=document.createElement('p');p.textContent=statement;panel.append(p);
    }
  }

  function render() {
    const result = report();
    if (!result) {hide();return;}
    const t = wording();
    if (shown !== result) {
      $('coachingOther').open=Boolean(episodeId && result.episodes.some(
        e=>e.episode_id===episodeId && e.rank>1));
      shown=result;
    }
    active = result.episodes.find(e=>e.episode_id===episodeId) || result.episodes[0];
    const text=active?.text[language];
    const panel=$('coachingPanel');
    panel.hidden=false;panel.lang=language;
    $('coachingLanguage').value=language;
    $('coachingLanguageLabel').textContent=t.language;
    $('coachingVariant').textContent=variantName(result.variant);
    $('coachingTitle').textContent=active ? t.selected : t.empty;
    $('coachingCue').textContent=text?.cue || result.text?.[language] || '';
    $('coachingReason').hidden=!text;
    $('coachingReason').textContent=text?.reason || '';
    for (const [id,label] of [['coachingStill',t.still],['coachingReplay',t.replay]]) {
      $(id).hidden=!active;$(id).textContent=active ? label+' · '+timeRange(active) : '';
    }
    const brief=active && active.interval.query_elapsed_s[1]-active.interval.query_elapsed_s[0]<.15;
    $('coachingReviewHint').hidden=!active;
    $('coachingReviewHint').textContent=brief ? t.short : active ? t.marking : '';
    $('coachingOther').hidden=result.episodes.length<2;
    $('coachingOtherSummary').textContent=t.other+' ('+Math.max(0,result.episodes.length-1)+')';
    $('coachingEpisodeLabel').textContent=t.episode;
    const options=$('coachingEpisode');
    options.replaceChildren();
    result.episodes.forEach((episode,i)=>option(options,episode.episode_id,
      (i ? episode.text[language].cue : t.primary)+' · '+timeRange(episode)));
    options.value=active?.episode_id || '';
    $('coachingIndependent').textContent=t.independent;
    $('coachingDetailsSummary').textContent=t.details;
    const timeline=$('timeline');
    timeline.classList.toggle('cue-interval',Boolean(active));
    if (active) {
      const duration=(data.videos.query.last_frame-data.videos.query.first_frame)/data.videos.query.fps;
      const percentages=active.interval.query_elapsed_s.map(t=>100*t/duration+'%');
      timeline.style.setProperty('--cue-start',percentages[0]);
      timeline.style.setProperty('--cue-end',percentages[1]);
    }
    disagreement();
    measurements();
  }

  function position(query, reference) {
    const video=data.videos.query;
    seekProgress((query*video.fps-video.first_frame)/(video.last_frame-video.first_frame),
      {match:true, referenceOverride:reference+.001});
  }

  function resetEpisode() {episodeId='';}
  function focusedKnee(role, timestamp) {
    if (!active || $('coachingPanel').hidden) return null;
    const times=active.interval[role+'_s'];
    const frame=1/data.videos[role].fps;
    return timestamp>=times[0]-frame && timestamp<=times.at(-1)+frame ? active.side+'_knee' : null;
  }
  function init() {
    $('coachingLanguage').addEventListener('change',()=>{
      language=$('coachingLanguage').value==='en' ? 'en' : 'pl';render();remember();
    });
    $('coachingEpisode').addEventListener('change',()=>{
      pause();episodeId=$('coachingEpisode').value;render();remember();
    });
    $('coachingStill').addEventListener('click',()=>{
      if (!active) return;
      pause();position(active.interval.anchor_query_s,active.interval.anchor_reference_s);
    });
    $('coachingReplay').addEventListener('click',()=>{
      if (!active) return;
      const interval=active.interval;
      pause();position(interval.query_s[0],interval.reference_s[0]);
      reviewWindow=Object.fromEntries(['query','reference'].map(role=>[role,interval[role+'_s'].at(-1)]));
      void play();
    });
  }

  function updateWindow(natural) {
    if (!natural) {
      if ($('queryVideo').currentTime<reviewWindow.query-.004) return false;
      const end=reviewWindow.query, video=data.videos.query;
      pause();
      seekProgress((end*video.fps-video.first_frame)/(video.last_frame-video.first_frame),{match:true});
      return true;
    }
    let finished=true;
    for (const role of ['query','reference']) {
      const video=$(role+'Video'), end=reviewWindow[role]+.001;
      if (video.currentTime<end-.004) {finished=false;continue;}
      video.pause();
      if (video.currentTime>end+.005) video.currentTime=end;
    }
    positionedReferenceTime=$('referenceVideo').currentTime;
    if (finished) pause();
    return true;
  }

  return {render,hide,init,resetEpisode,focusedKnee,updateWindow,windowActive:()=>reviewWindow!==null,
    language:()=>language,setLanguage:value=>{language=value==='en' ? 'en' : 'pl';},
    clearWindow:()=>{reviewWindow=null;}, snapshot:()=>({language,cue:episodeId})};
})();
