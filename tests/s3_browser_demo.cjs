/* Run after starting the local viewer and a Chrome DevTools session. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const base = process.env.S3_VIEWER_URL || 'http://127.0.0.1:8769/';
const debug = process.env.S3_CHROME_DEBUG_URL || 'http://127.0.0.1:9340/';
const output = process.env.S3_DEMO_DIR || 'data/poc/s3-demonstration';
const wait = ms => new Promise(resolve=>setTimeout(resolve,ms));

async function main() {
  fs.mkdirSync(output,{recursive:true});
  const catalog=await (await fetch(new URL('catalog.json',base))).json();
  const run=catalog.runs.find(r=>r.id===catalog.active_run);
  const demonstration=process.env.S3_DEMO_CASE || 'PM_038-r015-c18';
  const failure=process.env.S3_DEMO_FAILURE_CASE || 'PM_038-r002-c17';
  const demonstrationVariant=process.env.S3_DEMO_VARIANT || 'P1-K1-linear';
  const mappedCase=process.env.S3_DEMO_MAPPED_CASE || 'PM_038-r015-c18';
  const mappedVariant=process.env.S3_DEMO_MAPPED_VARIANT || 'P1-K1-dtw';
  const fullBody=process.env.S3_DEMO_FULL_BODY==='1';
  const endpoint=(await (await fetch(new URL('json/list',debug))).json()).find(t=>t.type==='page');
  const socket=new WebSocket(endpoint.webSocketDebuggerUrl);
  const errors=[], network=[], pending=new Map();
  let sequence=0;
  socket.onmessage=event=>{
    const message=JSON.parse(event.data);
    if (message.id && pending.has(message.id)) {
      const complete=pending.get(message.id);
      pending.delete(message.id);
      if (message.error) complete.reject(Error(message.error.message));
      else complete.resolve(message.result);
    }
    if(message.method==='Runtime.exceptionThrown')
      errors.push(message.params.exceptionDetails.exception?.description||message.params.exceptionDetails.text);
    if(message.method==='Network.requestWillBeSent') network.push(message.params.request.url);
  };
  await new Promise((resolve,reject)=>{socket.onopen=resolve;socket.onerror=reject;});
  const command=(method,params={})=>new Promise((resolve,reject)=>{
    pending.set(++sequence,{resolve,reject});socket.send(JSON.stringify({id:sequence,method,params}));
  });
  async function evaluate(expression) {
    const response=await command('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true,userGesture:true});
    if(response.exceptionDetails) throw Error(response.exceptionDetails.exception?.description || response.exceptionDetails.text);
    return response.result.value;
  }
  async function ready() {
    for(let i=0;i<70;i++) {
      if(await evaluate('typeof data!=="undefined" && !!data && !$("play").disabled')) return;
      await wait(100);
    }
    throw Error('Viewer did not finish loading. '+errors.join('\n'));
  }
  async function capture(name) {
    await wait(150);
    const screenshot=await command('Page.captureScreenshot',{format:'png'});
    fs.writeFileSync(path.join(output,name+'.png'),Buffer.from(screenshot.data,'base64'));
  }
  const at=(caseId,variant,step,extra={})=>new URL('?'+new URLSearchParams({
    run:run.id,case:caseId,variant,step:String(step),presentation:'1',p:'0.46',referenceTime:'',...extra}),base).href;
  function write(name,value) {fs.writeFileSync(path.join(output,name+'.json'),JSON.stringify(value,null,2)+'\n');}
  try {
    await command('Runtime.enable');await command('Page.enable');await command('Network.enable');
    await command('Emulation.setDeviceMetricsOverride',{width:1280,height:720,deviceScaleFactor:1,mobile:false});
    await command('Page.navigate',{url:'about:blank'});
    await wait(200);
    errors.length=0;network.length=0;
    await command('Page.navigate',{url:at(demonstration,demonstrationVariant,1,{playback:'natural'})});
    await ready();
    assert.equal(await evaluate('state.step'),1);
    await capture('01-video-and-2d');
    const native=await evaluate(`(async()=>{
      seekProgress(0);await new Promise(resolve=>setTimeout(resolve,150));
      await play();await new Promise(resolve=>setTimeout(resolve,150));
      const q=$('queryVideo'),r=$('referenceVideo'),start=[q.currentTime,r.currentTime];
      const rates=[q.playbackRate,r.playbackRate];
      await new Promise(resolve=>setTimeout(resolve,450));
      const elapsed=[q.currentTime-start[0],r.currentTime-start[1]];
      pause();seekProgress(.46);
      return {rates,elapsed};
    })()`);
    assert.deepEqual(native.rates,[1,1]);
    assert.ok(native.elapsed.every(elapsed=>elapsed>.3));
    assert.ok(Math.abs(native.elapsed[0]-native.elapsed[1])<.12);
    write('native-video-playback',native);
    await evaluate('$("next").click()');assert.equal(await evaluate('state.step'),2);
    await capture('02-spatial-estimate');
    await evaluate('$("next").click()');assert.equal(await evaluate('state.step'),3);
    assert.ok(await evaluate('$("s3PathReadout").textContent.includes("zapisane chwile wzorca")'));
    await capture('03-saved-correspondence');
    if(fullBody){
      await evaluate('setStep(4)');
      const arm=await evaluate(`(() => {
        const scene=S3Replay.variant().scenes.query, f=actualFrame('query');
        const row=scene.timing.frame_indices.indexOf(f);
        return {frame:f,armSupport:scene.full_body_fit.segment_support.right_upper_arm[row],
          elbowSupport:scene.full_body_fit.coordinates.elbow_flex_r.support[row],
          queryRange:[data.videos.query.first_frame,data.videos.query.last_frame],
          referenceRange:[data.videos.reference.first_frame,data.videos.reference.last_frame],
          sameSourceFile:document.getElementById('queryVideo').src===document.getElementById('referenceVideo').src};
      })()`);
      assert.ok(['observation_constrained','partially_constrained'].includes(arm.armSupport));
      assert.equal(arm.elbowSupport,true);
      if(arm.sameSourceFile)assert.ok(arm.queryRange[0]>arm.referenceRange[1] || arm.referenceRange[0]>arm.queryRange[1]);
      await evaluate('$("s3Joint").value="elbow_r";$("s3Joint").dispatchEvent(new Event("change"));');
      assert.match(await evaluate('$("s3JointValue").textContent'),/Prawy łokieć · próba [\d,.-]+° \(dopasowanie\)/);
      await capture('09-fitted-arm-and-elbow');
      write('full-body-support',arm);
    }
    const dtw=at(mappedCase,mappedVariant,3,{compare:'pair',playback:'mapped'});
    await command('Page.navigate',{url:dtw});await ready();
    assert.equal(await evaluate('alignment().method'),mappedVariant.split('-').at(-1));
    assert.ok(await evaluate('Math.abs($("referenceVideo").currentTime-referenceTime($("queryVideo").currentTime))<.06'));
    await evaluate('$("next").click()');assert.equal(await evaluate('state.step'),4);
    assert.ok(await evaluate('!$("querySolid").hidden && !$("referenceSolid").hidden'));
    const renderer=await evaluate('(()=>{const gl=$("querySolid").getContext("webgl");const info=gl.getExtension("WEBGL_debug_renderer_info");return {version:gl.getParameter(gl.VERSION),renderer:gl.getParameter(info?.UNMASKED_RENDERER_WEBGL||gl.RENDERER),vendor:gl.getParameter(info?.UNMASKED_VENDOR_WEBGL||gl.VENDOR),revision:S3Spatial.revision}})()');
    await evaluate('$("s3Joint").value="walker_knee_r";$("s3Joint").dispatchEvent(new Event("change"));');
    assert.ok(await evaluate('$("s3JointValue").textContent.includes("Prawe kolano")'));
    assert.ok(await evaluate('$("querySolid").getBoundingClientRect().bottom<document.querySelector(".transport").getBoundingClientRect().top'),
      JSON.stringify(await evaluate('({y:$("querySolid").getBoundingClientRect().bottom,controls:document.querySelector(".transport").getBoundingClientRect().top,size:[innerWidth,innerHeight]})')));
    await capture('04-solid-models-and-joint');
    await evaluate('$("s3Neutral").click()');
    await capture('05-neutral-body');
    await evaluate('$("s3Neutral").click();$("s3Compare").value="overlap";$("s3Compare").dispatchEvent(new Event("change"));');
    assert.ok(await evaluate('document.querySelector(".player.reference").hidden'));
    await evaluate('window.scrollTo(0,Math.max(0,$("querySolid").getBoundingClientRect().top+scrollY-100))');
    await wait(100);
    const point=await evaluate('(()=>{const r=$("querySolid").getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height*.4};})()');
    assert.equal(await evaluate('document.elementFromPoint('+point.x+','+point.y+')?.id'),'querySolid');
    const yaw=await evaluate('state.yaw');
    for(const [type,dx,button,buttons] of [['mousePressed',0,'left',1],['mouseMoved',60,'left',1],['mouseReleased',60,'left',0]]) {
      await command('Input.dispatchMouseEvent',{type,x:point.x+dx,y:point.y,button,buttons,clickCount:1});
    }
    assert.notEqual(await evaluate('state.yaw'),yaw);
    await command('Input.dispatchMouseEvent',{type:'mouseWheel',x:point.x,y:point.y,deltaX:0,deltaY:-160});
    assert.ok(await evaluate('S3Replay.snapshot().zoom>1'));
    await evaluate('$("s3Front").click();$("s3Side").click();');
    assert.equal(await evaluate('state.yaw'),0);
    await evaluate('$("s3Compare").value="pair";$("s3Compare").dispatchEvent(new Event("change"));');
    await evaluate('$("s3Fullscreen").click();');
    await wait(150);assert.ok(await evaluate('document.fullscreenElement===document.documentElement'));
    await evaluate('$("s3Fullscreen").click();');
    await command('Page.navigate',{url:at(demonstration,demonstrationVariant,6,{joint:'walker_knee_r',compare:'pair',effect:'both',playback:'natural'})});await ready();
    assert.ok(await evaluate('S3Replay.record("proposals").payload.episodes.some(e=>e.status==="selected")'));
    await evaluate(`[...$('candidateCards').querySelectorAll('button')][S3Replay.record('proposals').payload.episodes.findIndex(e=>e.status==='selected')].click();`);
    await wait(220);
    const correction=await evaluate('({frame:actualFrame("query"),text:$("s3EffectValue").textContent,id:S3Replay.snapshot().alternative,url:location.href})');
    assert.ok(correction.text.startsWith('Zmiana współrzędnych modelu'));
    assert.ok(await evaluate('$("querySolid").getBoundingClientRect().bottom<document.querySelector(".transport").getBoundingClientRect().top'));
    await capture('06-evaluated-correction');
    await evaluate('$("s3Effects").value="after";$("s3Effects").dispatchEvent(new Event("change"));');
    assert.equal(await evaluate('S3Replay.snapshot().effect'),'after');
    await evaluate('$("s3Effects").value="both";$("s3Effects").dispatchEvent(new Event("change"));');
    const selection=await evaluate('({frame:actualFrame("query"),referenceFrame:actualFrame("reference"),snapshot:S3Replay.snapshot(),url:location.href})');
    await command('Page.reload');await ready();
    await wait(180);
    assert.deepEqual(await evaluate('S3Replay.snapshot()'),selection.snapshot);
    assert.equal(await evaluate('actualFrame("query")'),selection.frame);
    assert.equal(await evaluate('actualFrame("reference")'),selection.referenceFrame);
    write('correction-point',selection);
    await evaluate('$("next").click()');assert.equal(await evaluate('state.step'),7);
    assert.ok(await evaluate('!$("s3Explanation").hidden && $("s3FeedbackText").textContent.trim().length>20'));
    assert.ok(await evaluate(`(() => {
      const explained=S3Replay.record('explanation').payload.episodes[S3Replay.snapshot().explanation];
      return explained.episode_id===S3Replay.record('proposals').payload.episodes[state.candidate].episode_id;
    })()`));
    assert.ok(await evaluate('$("s3FeedbackText").getBoundingClientRect().bottom<document.querySelector(".transport").getBoundingClientRect().top'));
    await capture('08-movement-feedback');
    if(await evaluate('$("s3FeedbackEpisode").options.length>1')){
      const first=await evaluate('$("s3FeedbackText").textContent');
      await evaluate('$("s3FeedbackEpisode").value="1";$("s3FeedbackEpisode").dispatchEvent(new Event("change"));');
      assert.notEqual(await evaluate('$("s3FeedbackText").textContent'),first);
    }
    await evaluate('$("s3Presentation").click()');
    assert.ok(await evaluate('!$("s3Explanation").hidden && $("inspectorBody").textContent.includes("Twierdzenia")'));
    await command('Page.navigate',{url:at(failure,'P1-K1-dtw',3,{playback:'mapped'})});
    await ready();
    assert.equal(await evaluate('referenceTime($("queryVideo").currentTime)'),null);
    assert.ok(await evaluate('$("stageFailure").textContent.includes("boundary_fraction")'));
    await capture('07-withheld-alignment');
    write('withheld-point',await evaluate('({snapshot:S3Replay.snapshot(),url:location.href})'));
    await evaluate('setStep(7)');
    assert.ok(await evaluate('!$("s3Explanation").hidden && $("s3FeedbackText").textContent.includes("Powód")'));
    await command('Page.navigate',{url:at(mappedCase,mappedVariant,4,{p:'0',compare:'pair',joint:'',playback:'mapped'})});await ready();
    const metrics=await evaluate(`(async()=>{
      const draw=S3Spatial.draw, render=[], raf=[], frames={query:0,reference:0}, last={};
      S3Spatial.draw=function(canvas,models,...rest) {
        const role=canvas.id==='querySolid'?'query':'reference';
        const index=models[0]?.frame.frame_index;
        const at=performance.now(), result=draw(canvas,models,...rest);
        if(index!==last[role] && index!==undefined){render.push(performance.now()-at);frames[role]++;last[role]=index;}
        return result;
      };
      await play();
      const start=performance.now();
      await new Promise(done=>{
        let previous=start;
        function sample(now){raf.push(now-previous);previous=now;if(now-start<10000)requestAnimationFrame(sample);else done();}
        requestAnimationFrame(sample);
      });
      pause();S3Spatial.draw=draw;
      const percentile=(items,p)=>items.slice().sort((a,b)=>a-b)[Math.min(items.length-1,Math.floor(items.length*p))];
      const elapsed=(performance.now()-start)/1000;
      return {elapsed_s:elapsed,raf_fps:raf.length/elapsed,displayed_original_frame_changes:frames,
        displayed_original_frame_changes_per_s:Object.fromEntries(Object.entries(frames).map(([k,v])=>[k,v/elapsed])),
        raf_ms:{median:percentile(raf,.5),p95:percentile(raf,.95)},
        webgl_submit_ms:{median:percentile(render,.5),p95:percentile(render,.95)},
        viewport:[innerWidth,innerHeight],device_pixel_ratio:devicePixelRatio,
        detail:[$("querySolid").dataset.detail,$("referenceSolid").dataset.detail]};
    })()`);
    assert.ok(metrics.displayed_original_frame_changes.query>80);
    metrics.browser=(await command('Browser.getVersion')).product;
    metrics.cpu=process.env.S3_DEMO_CPU || 'not recorded';
    metrics.graphics=renderer;
    metrics.external_page_requests=network.filter(url=>url.startsWith('http') && new URL(url).origin!==new URL(base).origin);
    assert.deepEqual(metrics.external_page_requests,[]);
    await command('Page.navigate',{url:at(demonstration,demonstrationVariant,6,{p:'0',joint:'walker_knee_r',compare:'pair',effect:'both',playback:'natural'})});
    await ready();
    const movie=await evaluate(`new Promise(async(resolve,reject)=>{
      const canvas=document.createElement('canvas'), c=canvas.getContext('2d');
      canvas.width=1100;canvas.height=490;
      const stream=canvas.captureStream(30), chunks=[];
      const recorder=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8'});
      recorder.ondataavailable=e=>chunks.push(e.data);
      recorder.onstop=()=>{const reader=new FileReader();reader.onloadend=()=>resolve(reader.result.split(',')[1]);
        reader.readAsDataURL(new Blob(chunks,{type:'video/webm'}));stream.getTracks().forEach(t=>t.stop());};
      recorder.onerror=()=>reject(Error('Recording failed'));
      recorder.start();await play();
      const begin=performance.now();
      function frame(now) {
        c.fillStyle='#eff5f9';c.fillRect(0,0,1100,490);
        c.fillStyle='#183440';c.font='bold 25px sans-serif';
        c.fillText('Ruch modelu i efekt zapisanej propozycji',32,38);
        c.font='16px sans-serif';
        c.fillText('Próba',32,73);c.fillText('Wzorzec',580,73);
        c.drawImage($('querySolid'),18,90,530,332);
        c.drawImage($('referenceSolid'),552,90,530,332);
        c.fillText($('s3EffectValue').textContent,32,458);
        if(now-begin<5400) requestAnimationFrame(frame);else{pause();recorder.stop();}
      }
      requestAnimationFrame(frame);
    })`);
    const clip=Buffer.from(movie,'base64');assert.ok(clip.length>20000);
    fs.writeFileSync(path.join(output,'recorded-model-effect.webm'),clip);
    await evaluate('(()=>{const gl=$("querySolid").getContext("webgl");gl.getExtension("WEBGL_lose_context").loseContext();return true;})()');
    await wait(300);
    assert.ok(await evaluate('$("querySolid").hidden && !$("query3d").hidden && $("queryGeometryNote").textContent.includes("niedostępny")'));
    assert.deepEqual(errors,[]);
    write('playback-measurements',metrics);
    console.log(JSON.stringify({run:run.id,correction,metrics,webm_bytes:clip.length,errors},null,2));
  } finally {socket.close();}
}
main().catch(error=>{console.error(error);process.exitCode=1;});
