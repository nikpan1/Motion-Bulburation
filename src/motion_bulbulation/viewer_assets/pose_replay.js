/* Side-by-side evidence for joint stabilization in original video time. */
const PoseReplay = (() => {
  const body = {
    left_knee:'Lewe kolano',right_knee:'Prawe kolano',left_hip:'Lewe biodro',right_hip:'Prawe biodro',
    left_ankle:'Lewa kostka',right_ankle:'Prawa kostka',left_wrist:'Lewy nadgarstek',right_wrist:'Prawy nadgarstek',
    left_shoulder:'Lewe ramię',right_shoulder:'Prawe ramię',
  };
  const windowSeconds=.33;
  let visible=false, joint='left_knee', variant;

  function configure(stage, nextVariant) {
    visible=stage==='pose_stabilization';
    $('poseStabilityControls').hidden=!visible;
    $('poseStabilityTracks').hidden=!visible;
    if (!visible || variant===nextVariant) return;
    variant=nextVariant;
    const names=variant?.pose?.query?.image?.joint_names || [];
    const choices=Object.keys(body).filter(name=>names.includes(name));
    if (!choices.includes(joint)) joint=choices[0] || '';
    const select=$('poseStabilityJoint');
    select.replaceChildren();
    choices.forEach(name=>option(select,name,body[name]));
    select.value=joint;
    select.disabled=!choices.length;
  }

  function trail(pose, joint, frame, video) {
    const column=pose.joint_names.indexOf(joint);
    if (column<0) return [];
    const end=pose.frame_indices.indexOf(frame);
    if (end<0) return [];
    const x=pose.units==='normalized' ? video.videoWidth : 1;
    const y=pose.units==='normalized' ? video.videoHeight : 1;
    const rows=[];
    for (let i=end;i>=0 && pose.timestamps_s[end]-pose.timestamps_s[i]<=windowSeconds+1e-8;i--) {
      const point=pose.positions[i][column];
      rows.push({frame:pose.frame_indices[i],point:pose.valid[i][column] && finitePoint(point)
        ? [point[0]*x,point[1]*y] : null,filled:pose.extras?.stabilization_interpolated?.[i]?.[column]});
    }
    return rows.reverse();
  }

  function tracks(role) {
    const video=$(role+'Video'), pose=variant?.pose[role];
    if (!joint || !pose?.raw_image || !pose.image || !video.videoWidth) return [[],[]];
    const frame=actualFrame(role);
    return ['raw_image','image'].map(key=>trail(pose[key],joint,frame,video));
  }

  function draw(ctx, traces, project, onVideo) {
    const palette=onVideo ? ['#ffca71','#48e8d3'] : ['#a35b08','#087f78'];
    for(const index of [1,0]) {
      const samples=traces[index];
      ctx.strokeStyle=palette[index];ctx.fillStyle=palette[index];ctx.lineWidth=index ? 2.8 : 2;
      ctx.setLineDash(index ? [] : [5,4]);
      ctx.beginPath();
      let previous=null;
      for(const sample of samples) {
        if (sample.point) {
          const point=project(sample.point);
          if (previous?.point && sample.frame===previous.frame+1) ctx.lineTo(...point);
          else ctx.moveTo(...point);
        }
        previous=sample;
      }
      ctx.stroke();
      ctx.setLineDash([]);
      const current=samples.at(-1);
      if (!current?.point) continue;
      const [x,y]=project(current.point);
      ctx.beginPath();
      if (current.filled) {
        ctx.moveTo(x,y-5);ctx.lineTo(x+5,y);ctx.lineTo(x,y+5);ctx.lineTo(x-5,y);ctx.closePath();
      } else ctx.arc(x,y,index ? 3.8 : 6.6,0,Math.PI*2);
      if (index) ctx.fill();
      else ctx.stroke();
    }
  }

  function paint() {
    if (!visible) return;
    for(const role of ['query','reference']) {
      const canvas=setupCanvas(role+'PoseTrail');
      if (!canvas) continue;
      const traces=tracks(role);
      const points=traces.flatMap(samples=>samples.flatMap(sample=>sample.point ? [sample.point] : []));
      const note=$(role+'PoseTrailNote');
      if (!points.length) {
        note.textContent='Brak dostępnych punktów w tym fragmencie.';
        continue;
      }
      const {ctx,w,h}=canvas;
      const bounds=[0,1].map(axis=>[Math.min(...points.map(point=>point[axis])),
        Math.max(...points.map(point=>point[axis]))]);
      const spans=bounds.map(([min,max])=>Math.max(24,max-min));
      const [cx,cy]=bounds.map(([min,max])=>(min+max)/2);
      const scale=Math.min((w-26)/spans[0],(h-22)/spans[1]);
      draw(ctx,traces,([x,y])=>[w/2+(x-cx)*scale,h/2+(y-cy)*scale],false);
      const [raw,stable]=traces.map(samples=>samples.at(-1));
      const delta=raw?.point && stable?.point
        ? Math.hypot(stable.point[0]-raw.point[0],stable.point[1]-raw.point[1]) : null;
      note.textContent=stable?.filled ? 'Bieżący punkt uzupełniono przez interpolację.'
        : delta===null ? 'W bieżącej klatce brakuje pary punktów.'
        : 'Różnica w bieżącej klatce · '+fmt(delta,1)+' px';
    }
  }

  function init() {
    $('poseStabilityJoint').addEventListener('change',()=>{
      joint=$('poseStabilityJoint').value;
      window.requestAnimationFrame(()=>{paint();for(const role of ['query','reference']) overlay(role);});
    });
  }

  return {configure,init,paint,active:()=>visible,
    overlay:(role,ctx,project)=>draw(ctx,tracks(role),project,true)};
})();
