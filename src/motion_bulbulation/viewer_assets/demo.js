/* Motion Lab demonstration of the recorded analysis and its descriptive result. */
const MotionDemo = (() => {
  const pipeline = {
    video:['Zapisane nagrania z tej samej kamery','Wycięcie dwóch powtórzeń według zapisanych granic',
      'Dwa klipy w źródłowym tempie'],
    image_pose:['Klatki próby i wzorca','Estymacja punktów ciała w obrazie','Punkty 2D i maska ich dostępności'],
    spatial_pose:['Obserwacje osoby w każdej klatce','Estymacja położenia stawów w przestrzeni',
      'Trajektorie 3D w układzie estymatora'],
    pose_stabilization:['Surowe pozycje stawów z estymatora','Wygładzanie z wagami pewności i oznaczona interpolacja krótkich luk',
      'Trajektorie wykorzystane w dopasowaniu i modelu biomechanicznym'],
    alignment:['Przebiegi zgięcia kolan z obserwacji','Przypisanie chwil próby do chwil wzorca',
      'Mapa czasu używana do porównania'],
    interpretation:['Natywne klatki pozy 3D i model danej osoby','Niezależne dopasowanie OpenSim do obu ruchów',
      'Pozycje ciała i wspierane pomiary stawów'],
    deviations:['Mapa czasu i oszacowane kąty OpenSim','Porównanie zgięcia w dopasowanych klatkach',
      'Spójne przedziały różnic względem wzorca'],
    proposals:['Przedział różnicy i model próby','Symulacja ograniczonych zmian, kontrola ciągłości i ranking',
      'Najlepsze osobno ocenione zmiany'],
    explanation:['Wybrana propozycja i zapisane dowody','Sprawdzenie strony, kierunku, czasu i przewidywanego efektu',
      'Wskazówka z odnośnikiem do porównanego fragmentu'],
  };
  const unavailableStage = {
    alignment:'Dopasowanie czasu nie przeszło kontroli. Zobacz wynik wariantu lub szczegóły ścieżki w inspektorze.',
    interpretation:'Dla tego wariantu brakuje porównywalnych ustawień modelu ciała.',
    deviations:'Dla tego wariantu brakuje danych do wyznaczenia różnic w dopasowanym czasie.',
    proposals:'Dla tego wariantu brakuje przedziału z ocenioną zmianą.',
  };
  const copy = {
    pl: {
      result:'Wynik dla tego nagrania', language:'Język wyniku', explain:'Zobacz uzasadnienie',
      copy:'Kopiuj tekst', copied:'Skopiowano', clipboardError:'Zaznacz tekst wyniku i skopiuj go ręcznie.',
      source:'Wynik JSON', scope:'Wynik opisuje porównanie ze wskazanym wzorcem. Samo porównanie nie rozstrzyga, czy technika jest poprawna.',
      play:'Odtwórz', pause:'Pauza', frame:'Czas od początku próby',
      animation:'Zobacz symulację przed i po',
      animationNote:'Odtworzenie zapisanej zmiany w modelu OpenSim. Zaznaczono kolano opisane we wskazówce. Oba szkielety pokazują tę samą chwilę.',
      before:'Przed zmianą', after:'Po zmianie', angle:'Zgięcie według modelu',
      compare:'Wyniki dla tego samego nagrania',
      varies:'Warianty mogą wskazać różną stronę albo zwrócić różne wyniki. Poniższe porównanie zachowuje wyniki oddzielnie.',
      dno:'Animacja dyfuzyjna (DNO)',
      dnoStates:{
        conversion_failed:['wstrzymana','Konwersja przysiadu do formatu modelu przekroczyła limity jeszcze przed edycją dyfuzyjną.'],
        not_validated:['brak zweryfikowanej animacji','Dla tej propozycji brakuje zapisanego wyniku walidacji DNO.'],
        no_cue:['brak wskazówki','Animacja korekty wymaga wybranej wskazówki ruchowej.'],
      },
      dnoAngle:'Błąd zgięcia wskazanego kolana po dopasowaniu w OpenSim',
      dnoPosition:'Przesunięcie punktów po konwersji (p95)',
      dnoLimit:'limit', dnoSource:'Kod i wagi DNO',
      dnoExample:'Niezależny test modelu na skoku · po lewej ruch wejściowy, po prawej wynik edycji.',
      dnoNoVideo:'Podgląd wymaga pliku MP4 z lokalnego uruchomienia eksperymentu.',
    },
    en: {
      result:'Result for this recording', language:'Result language', explain:'See the reasoning',
      copy:'Copy text', copied:'Copied', clipboardError:'Select and copy the result text manually.',
      source:'Result JSON', scope:'The result describes the comparison with this reference. The comparison alone cannot establish correct technique.',
      play:'Play', pause:'Pause', frame:'Time into the repetition',
      animation:'See the before and after simulation',
      animationNote:'Replay of the saved adjustment in OpenSim. The knee named in the cue is highlighted. Both skeletons show the same moment.',
      before:'Before', after:'After', angle:'Model-estimated bend',
      compare:'Results for the same recording',
      varies:'Variants may point to different sides or return different outcomes. Each result appears separately below.',
      dno:'Diffusion animation (DNO)',
      dnoStates:{
        conversion_failed:['withheld','The squat exceeded the conversion limits before the diffusion edit.'],
        not_validated:['no validated animation','There is no recorded DNO validation for this proposal.'],
        no_cue:['no cue','A correction animation requires a selected motion cue.'],
      },
      dnoAngle:'Error in the selected knee bend after refitting in OpenSim',
      dnoPosition:'Joint displacement after conversion (p95)',
      dnoLimit:'limit', dnoSource:'DNO code and weights',
      dnoExample:'Separate jumping test · input motion on the left, diffusion edit on the right.',
      dnoNoVideo:'The preview requires the MP4 from the local experiment run.',
    },
  };
  const routeNames={P1:'MediaPipe',P2:'YOLO + MotionBERT'};
  const methodNames={linear:'liniowe',dtw:'DTW','phase-dtw':'DTW fazowe'};
  const variantLabel = value => [routeNames[value.route],value.model,methodNames[value.method]].join(' · ');
  let activeStage, renderedVariant, animationIndex=0, animationStart, animationFrame=0;
  let differenceSide=null;
  const selected = () => S3Replay.variant();
  const shown = () => selected()?.model_animation;
  const text = () => copy[Coaching.language()];
  const demo = () => Boolean(data?.demo);
  const primary = () => selected()?.coaching?.episodes[0];
  const actualTimes = () => primary()?.interval.query_s;

  function render(stage) {
    activeStage=demo() ? stage : null;
    document.body.classList.toggle('demo-view',demo());
    $('s3VariantCaption').textContent=demo() ? 'Wariant analizy' : 'Wariant S3';
    $('introTitle').textContent=demo() ? 'Od nagrania do wskazówki' : 'Zobacz, co dzieje się na każdym etapie.';
    $('introDescription').textContent=demo()
      ? 'Wybierz powtórzenie i wariant. Kliknij etap, aby zobaczyć jego dane i wynik.'
      : 'Próba i wzorzec na wspólnej osi czasu. Przełączaj reprezentacje, sprawdzaj dane i wracaj do miejsc, w których analiza się zatrzymała.';
    const flow=pipeline[activeStage];
    $('demoFlow').hidden=!flow;
    if (flow) {
      let [input,operation,output]=flow;
      if (activeStage==='alignment' && selected().method==='phase-dtw') {
        input='Stabilizowane zgięcie kolan i ruch bioder';
        operation='DTW porównuje kierunek ruchu i szuka wspólnej fazy w granicach dopuszczalnej zmiany tempa';
        output='Jedna mapa czasu dla nagrań, wykresów i porównania';
      }
      $('demoInput').textContent=input;
      $('demoOperation').textContent=operation;
      const unavailable=activeStage==='alignment' && !alignment() ||
        activeStage==='interpretation' && S3Replay.record('interpretation-query')?.status!=='ok' ||
        activeStage==='deviations' && !S3Replay.record('deviations') ||
        activeStage==='proposals' && !S3Replay.record('proposals');
      $('demoOutput').textContent=unavailable ? 'Etap nie ma dostępnego wyniku dla tego wariantu' : output;
      if (!$('stageFailure').hidden && unavailableStage[activeStage]) {
        $('stageFailure').textContent=activeStage==='alignment' ? selected().coaching.text?.pl || unavailableStage.alignment
          : unavailableStage[activeStage];
      }
    }
    $('demoResult').hidden=activeStage!=='result';
    const paired=S3Replay.record('paired');
    $('demoDifference').hidden=activeStage!=='deviations' || !paired;
    if (renderedVariant!==selected()) {
      differenceSide=primary()?.side || 'left';
      $('demoDifferenceSide').value=differenceSide;
      $('demoAnimation').open=false;
      animationIndex=0;
      renderedVariant=selected();
    }
    if (activeStage==='result') renderResult();
    else {stopAnimation();$('demoDnoVideo').pause();}
  }

  function renderResult() {
    const variant=selected(), result=variant.result, t=text();
    const language=Coaching.language();
    $('demoResult').lang=language;
    $('demoResultVariant').textContent=variantLabel(variant);
    $('demoResultTitle').textContent=t.result;
    $('demoLanguageLabel').textContent=t.language;
    $('demoLanguage').value=language;
    $('demoResultText').textContent=result.cue?.[language] || result.text[language];
    $('demoResultReason').hidden=!result.reason;
    $('demoResultReason').textContent=result.reason?.[language] || '';
    $('demoResultNote').textContent=t.scope;
    $('demoExplain').textContent=t.explain;
    $('demoCopy').textContent=t.copy;
    $('demoCopyStatus').textContent='';
    $('demoResultSource').textContent=t.source;
    $('demoResultSource').href=variant.evidence.result.url;
    const panel=$('demoVariantComparison');
    panel.replaceChildren();
    const variants=Object.entries(data.variants);
    const outcomes=new Set(variants.map(([,other])=>other.result.text[language]));
    panel.hidden=outcomes.size<2;
    if (!panel.hidden) {
      const disclosure=document.createElement('details'), summary=document.createElement('summary');
      const primaryCues=variants.flatMap(([,other])=>other.coaching.episodes.slice(0,1));
      const sides=new Set(primaryCues.map(e=>e.side));
      summary.textContent=sides.size>1
        ? (language==='en' ? 'Variants point to different knees' : 'Warianty wskazują różne kolana')
        : t.compare;
      disclosure.append(summary);
      const explanation=document.createElement('p');
      explanation.textContent=t.varies;
      disclosure.append(explanation);
      for (const [key,other] of variants) {
        const row=document.createElement('div'), name=document.createElement('strong'), cue=document.createElement('p');
        name.textContent=variantLabel(other);cue.textContent=other.result.text[language];
        row.append(name,cue);
        if (other!==variant) {
          const switcher=document.createElement('button');
          switcher.type='button';switcher.textContent=language==='en' ? 'Open variant' : 'Otwórz wariant';
          switcher.addEventListener('click',()=>{
            $('s3Variant').value=key;$('s3Variant').dispatchEvent(new Event('change'));
            $('demoResultTitle').tabIndex=-1;$('demoResultTitle').focus();
          });
          row.append(switcher);
        }
        disclosure.append(row);
      }
      panel.append(disclosure);
    }
    renderDiffusion(result, t, language);
    const preview=shown();
    $('demoAnimation').hidden=!preview;
    if (!preview) return;
    $('demoAnimationSummary').textContent=t.animation;
    $('demoAnimationNote').textContent=t.animationNote;
    $('demoAnimationFrame').max=preview.frame_indices.length-1;
    $('demoAnimationFrame').setAttribute('aria-label',t.frame);
    $('demoAnimationPlay').textContent=animationFrame ? t.pause : t.play;
    if ($('demoAnimation').open) drawAnimation();
  }

  function renderDiffusion(result, t, language) {
    const check=result.diffusion, experiment=data.diffusion;
    const section=$('demoDiffusion'), video=$('demoDnoVideo');
    section.hidden=!(check && experiment);
    if (section.hidden) {video.pause();return;}
    const [status, explanation]=t.dnoStates[check.status];
    $('demoDiffusionSummary').textContent=t.dno+' · '+status;
    $('demoDiffusionStatus').textContent=explanation;
    $('demoDiffusionMetrics').hidden=check.status!=='conversion_failed';
    if (check.status==='conversion_failed') {
      const f=new Intl.NumberFormat(language,{maximumFractionDigits:2});
      const angle=t.dnoAngle+' '+f.format(check.refit_peak_error_deg)+'° ('+t.dnoLimit+' '+f.format(check.refit_peak_limit_deg)+'°)';
      const displacement=t.dnoPosition+' '+f.format(check.position_p95_m*100)+' cm ('+t.dnoLimit+' '+f.format(check.position_p95_limit_m*100)+' cm)';
      $('demoDiffusionMetrics').textContent=angle+'. '+displacement+'.';
    }
    const clip=experiment.official_demo.video_url;
    video.hidden=!clip;
    if (clip) {
      const url=new URL(clip,location.href).href;
      if (video.src!==url) video.src=url;
      video.setAttribute('aria-label',t.dnoExample);
    } else video.pause();
    $('demoDnoExampleNote').textContent=clip ? t.dnoExample : t.dnoNoVideo;
    $('demoDnoSource').textContent=t.dnoSource;
    $('demoDnoSource').href=experiment.source;
  }

  function paintDifference() {
    const plot = setupCanvas('demoDifferenceChart');
    const paired=S3Replay.record('paired');
    if (!plot || !paired) return;
    const {ctx,w,h}=plot;
    const times=paired.timing.query.timestamps_s;
    const span=times.at(-1)-times[0];
    if (span<=0) return;
    const shape=differenceSide+'_knee_shape_angle';
    const native=differenceSide+'_knee_flexion';
    const parameters=paired.payload.parameters;
    const candidates=[shape,native];
    const episodes=S3Replay.record('deviations')?.payload.episodes || [];
    const withEpisodes=candidates.find(name=>episodes.some(e=>name===e.parameter));
    const fromCue=primary()?.side===differenceSide ? primary().parameter : null;
    const key=fromCue || withEpisodes || candidates.find(name=>parameters[name]?.rows.some(r=>r.valid));
    const rows=parameters[key]?.rows;
    const note=$('demoDifferenceNote');
    const bands=episodes.filter(e=>e.parameter===key);
    if (!rows?.some(row=>row.valid)) {
      note.textContent='Brak wspieranych pomiarów dla tego kolana.';
      $('demoDifferenceReadout').textContent='';
      return;
    }
    note.textContent=(key===shape ? 'Kąt wyliczony z położenia stawów'
      : 'Kąt z modelu stawu')+' · '+bands.length+' przedz. różnic';
    const values=rows.filter(r=>r.valid).flatMap(r=>[r.query,r.reference]);
    const min=Math.min(0,Math.floor(Math.min(...values)/30)*30);
    const max=Math.max(30,Math.ceil(Math.max(...values)/30)*30);
    const left=44,right=w-16,top=18,bottom=h-28;
    const x=time=>left+(time-times[0])/span*(right-left);
    const y=value=>bottom-(value-min)/(max-min)*(bottom-top);
    ctx.font='12px system-ui';ctx.textAlign='left';ctx.fillStyle='#556975';ctx.strokeStyle='#d4e0e7';ctx.lineWidth=1;
    for (let value=min;value<=max;value+=30) {
      ctx.beginPath();ctx.moveTo(left,y(value));ctx.lineTo(right,y(value));ctx.stroke();
      ctx.fillText(value+'°',5,y(value)+4);
    }
    ctx.textAlign='center';
    for (let i=0;i<=4;i++) {
      const elapsed=i*span/4;
      ctx.fillText(fmt(elapsed,1)+' s',x(times[0]+elapsed),h-7);
    }
    ctx.fillStyle='rgba(22,124,135,.13)';
    for (const band of bands) {
      const start=x(band.timestamps_s[0]), end=x(band.timestamps_s.at(-1));
      ctx.fillRect(start,top,Math.max(2,end-start),bottom-top);
    }
    for (const role of ['query','reference']) {
      ctx.beginPath();let started=false;
      rows.forEach((row,i)=>{
        if (!row.valid){started=false;return;}
        if (started) ctx.lineTo(x(times[i]),y(row[role]));
        else {ctx.moveTo(x(times[i]),y(row[role]));started=true;}
      });
      ctx.strokeStyle=colors[role];ctx.lineWidth=2.5;ctx.stroke();
    }
    const current=$('queryVideo').currentTime;
    ctx.strokeStyle='#304958';ctx.lineWidth=1;
    ctx.beginPath();ctx.moveTo(x(current),top);ctx.lineTo(x(current),bottom);ctx.stroke();
    const i=paired.timing.query.frame_indices.indexOf(actualFrame('query'));
    const value=rows[i];
    $('demoDifferenceReadout').textContent=value?.valid
      ? 'Różnica w tej klatce · '+fmt(value.difference,1)+'°' : 'Brak pomiaru w tej klatce';
  }

  function drawAnimation() {
    const meta=shown(), plot=setupCanvas('demoSkeletons');
    if (!meta || !plot) return;
    const frame=meta.frame_indices[animationIndex], scene=selected().scenes.query;
    const a=scene.frames[frame], b=scene.corrections[meta.episode_id][meta.proposal_id][frame];
    const {ctx,w,h}=plot, t=text(), names=meta.joint_names;
    const knee=names.indexOf(meta.side+'_knee'), hip=names.indexOf(meta.side+'_hip');
    const ankle=names.indexOf(meta.side+'_ankle'), origin=a.landmarks[hip];
    const scale=h*.22/scene.thigh_length;
    const project=(point,center)=>[center+(point[0]-origin[0])*scale,h*.45-(point[1]-origin[1])*scale];
    ctx.strokeStyle='#d5e1e9';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(w/2,12);ctx.lineTo(w/2,h-12);ctx.stroke();
    ctx.font='600 13px system-ui';ctx.textAlign='center';ctx.fillStyle='#163140';
    ctx.fillText(t.before,w*.25,20);ctx.fillText(t.after,w*.75,20);
    for (const [pose,center,line] of [[a,w*.25,colors.query],[b,w*.75,colors.corrected]]) {
      skeleton(ctx,pose.landmarks,names,names.map(()=>true),point=>project(point,center),line);
      const [x,y]=project(pose.landmarks[knee],center);
      const [hx,hy]=project(pose.landmarks[hip],center),[ax,ay]=project(pose.landmarks[ankle],center);
      ctx.strokeStyle=line;ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(hx,hy);ctx.lineTo(x,y);ctx.lineTo(ax,ay);ctx.stroke();
      ctx.strokeStyle='#172f3a';ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,7,0,Math.PI*2);ctx.stroke();
    }
    const episode=selected().records.proposals.payload.episodes.find(e=>e.episode_id===meta.episode_id);
    const candidate=episode.alternatives.find(e=>e.alternative_id===meta.proposal_id);
    const sample=candidate.frames.find(f=>f.frame_index===frame);
    const key=episode.criterion.parameter;
    $('demoAnimationAngle').textContent=t.angle+' · '+fmt(sample.semantic_before[key],1)+'° → '+fmt(sample.semantic_after[key],1)+'°';
    const elapsed=meta.query_elapsed_start_s+actualTimes()[animationIndex]-actualTimes()[0];
    const timestamp=new Intl.NumberFormat(Coaching.language(),{minimumFractionDigits:2,maximumFractionDigits:2}).format(elapsed);
    $('demoAnimationTime').textContent=t.frame+' · '+timestamp+' s';
    $('demoAnimationFrame').value=animationIndex;
    $('demoAnimationFrame').setAttribute('aria-valuetext',timestamp+' s');
  }

  function stopAnimation() {
    cancelAnimationFrame(animationFrame);
    animationFrame=0;
    $('demoAnimationPlay').textContent=text().play;
  }

  function advance(now) {
    const elapsed=(now-animationStart)/1000, times=actualTimes();
    if (activeStage!=='result' || !$('demoAnimation').open || !times) {stopAnimation();return;}
    while (animationIndex+1<times.length && times[animationIndex+1]-times[0]<=elapsed) animationIndex++;
    drawAnimation();
    if (animationIndex===times.length-1) {stopAnimation();return;}
    animationFrame=requestAnimationFrame(advance);
  }

  function init() {
    $('demoDiffusion').addEventListener('toggle',()=>{
      if (!$('demoDiffusion').open) $('demoDnoVideo').pause();
    });
    $('demoLanguage').addEventListener('change',()=>{
      Coaching.setLanguage($('demoLanguage').value);renderResult();remember();
    });
    $('demoExplain').addEventListener('click',()=>{
      setStep(data.stages.indexOf('explanation'));
      const target=$('coachingTitle');target.tabIndex=-1;target.focus();
    });
    $('demoCopy').addEventListener('click',async()=>{
      try {
        await navigator.clipboard.writeText(selected().result.text[Coaching.language()]);
        $('demoCopyStatus').textContent=text().copied;
      } catch { $('demoCopyStatus').textContent=text().clipboardError; }
    });
    $('demoAnimation').addEventListener('toggle',()=>{
      if ($('demoAnimation').open) drawAnimation();
      else stopAnimation();
    });
    $('demoAnimationFrame').addEventListener('input',()=>{
      stopAnimation();animationIndex=Number($('demoAnimationFrame').value);drawAnimation();
    });
    $('demoAnimationPlay').addEventListener('click',()=>{
      if (animationFrame) {stopAnimation();return;}
      const times=actualTimes();
      if (animationIndex===times.length-1) animationIndex=0;
      animationStart=performance.now()-(times[animationIndex]-times[0])*1000;
      $('demoAnimationPlay').textContent=text().pause;
      animationFrame=requestAnimationFrame(advance);
    });
    $('demoDifferenceSide').addEventListener('change',()=>{
      differenceSide=$('demoDifferenceSide').value;paintDifference();
    });
    $('demoDifferenceChart').addEventListener('click',event=>{
      const bounds=$('demoDifferenceChart').getBoundingClientRect();
      pause();seekProgress((event.clientX-bounds.left-44)/(bounds.width-60),{match:true});
    });
  }

  return {render,init,variantLabel,paint:()=>{if (!$('demoDifference').hidden) paintDifference();},
    stopAnimation};
})();
