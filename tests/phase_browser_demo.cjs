/* Verify synchronized replay in an exported stabilized Motion Lab. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');

const viewer=process.env.S5_VIEWER_URL || 'http://127.0.0.1:8772/';
const debuggerUrl=process.env.S5_CHROME_DEBUG_URL || 'http://127.0.0.1:9342/';
const out=process.env.S5_PHASE_BROWSER_EVIDENCE || 'data/poc/runs/s5/phase-review';
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));

async function main() {
  const catalog=await (await fetch(new URL('catalog.json',viewer))).json();
  const run=catalog.runs.find(item=>item.id===catalog.active_run);
  const mainCase='PM_038-r018-c18', mainVariant='P1-K1-phase-dtw';
  const browser=(await (await fetch(new URL('json/list',debuggerUrl))).json()).find(t=>t.type==='page');
  const socket=new WebSocket(browser.webSocketDebuggerUrl), pending=new Map(), errors=[];
  let id=0;
  socket.onmessage=event=>{
    const message=JSON.parse(event.data);
    if(message.id && pending.has(message.id)) {
      const entry=pending.get(message.id);pending.delete(message.id);
      if(message.error) entry.reject(Error(message.error.message));
      else entry.resolve(message.result);
    }
    if(message.method==='Runtime.exceptionThrown') errors.push(message.params.exceptionDetails.text);
  };
  await new Promise((resolve,reject)=>{socket.onopen=resolve;socket.onerror=reject;});
  const command=(method,params={})=>new Promise((resolve,reject)=>{
    pending.set(++id,{resolve,reject});socket.send(JSON.stringify({id,method,params}));
  });
  async function js(expression) {
    const response=await command('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true,userGesture:true});
    if(response.exceptionDetails) throw Error(response.exceptionDetails.exception?.description || response.exceptionDetails.text);
    return response.result.value;
  }
  async function until(expression) {
    for(let i=0;i<180;i++) {
      if(await js(expression)) return;
      await wait(70);
    }
    throw Error('Browser verification timed out: '+expression);
  }
  async function capture(name) {
    const png=await command('Page.captureScreenshot',{format:'png'});
    fs.writeFileSync(path.join(out,name+'.png'),Buffer.from(png.data,'base64'));
  }
  const ready="typeof data!=='undefined' && !!data && !$('play').disabled";
  const stableVideos="['query','reference'].every(role=>$(role+'Video').readyState>=2 && !$(role+'Video').seeking)";
  const select=(name,value)=>js(`(() => {
    const option=$(${JSON.stringify(name)});
    option.value=${JSON.stringify(value)};
    option.dispatchEvent(new Event('change'));
  })()`);
  const positions=()=>js(`(() => {
    const q=data.videos.query,r=data.videos.reference,qf=actualFrame('query'),rf=actualFrame('reference');
    const target=referenceTime(qf/q.fps);
    return {query_s:(qf-q.first_frame)/q.fps,reference_s:(rf-r.first_frame)/r.fps,
      error_s:Math.abs(rf/r.fps-target),reference_frame_s:1/r.fps};
  })()`);
  try {
    fs.mkdirSync(out,{recursive:true});
    await command('Runtime.enable');await command('Page.enable');
    await command('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
    const url=new URL(viewer);
    for(const [name,value] of Object.entries({run:run.id,case:mainCase,variant:mainVariant,step:'1',p:'0.6',
      presentation:'0',poseView:'stable',playback:'auto'})) url.searchParams.set(name,value);
    await command('Page.navigate',{url:url.href});
    await until(ready);await until(stableVideos);
    assert.equal(await js('S3Replay.playbackMode()'),'natural');
    assert.equal(await js("S3Replay.poseRecord('query','image')===S3Replay.variant().pose.query.image"),true);
    await select('s3PoseView','raw');
    assert.equal(await js("S3Replay.poseRecord('query','image')===S3Replay.variant().pose.query.raw_image"),true);
    await capture('01-raw-observation');
    await select('s3PoseView','stable');
    await capture('02-stable-observation');
    assert.equal(await js('data.stages.length'),10);
    await js("setStep(data.stages.indexOf('pose_stabilization'))");
    assert.equal(await js("$('poseStabilityControls').hidden"),false);
    assert.equal(await js("document.querySelector('#steps [aria-current=step]').textContent"),'Stabilizacja pozy');
    await select('poseStabilityJoint','right_knee');
    await until("$('queryPoseTrailNote').textContent.includes('px')");
    assert.equal(await js("$('poseStabilityJoint').value"),'right_knee');
    assert.ok(await js("(() => {const c=$('queryPoseTrail');return c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(n=>n>0);})()"));
    await js("$('poseStabilityTracks').scrollIntoView({block:'end'})");
    await capture('04-pose-stabilization');
    await js("setStep(data.stages.indexOf('alignment'));scrollTo(0,0)");
    assert.equal(await js('S3Replay.playbackMode()'),'mapped');
    assert.equal(await js("$('s3Bottom').hidden"),false);
    await js("$('s3Bottom').click()");
    await until(stableVideos);
    const bottom=await positions();
    assert.ok(bottom.query_s>=1.6 && bottom.query_s<=1.95);
    assert.ok(bottom.reference_s>=1.07 && bottom.reference_s<=1.37);
    assert.ok(bottom.error_s<=bottom.reference_frame_s*.51);
    assert.match(await js("$('syncNote').textContent"),/Wyrównany ruch.*Próba.*Wzorzec/);
    await capture('03-synchronized-bottom');
    const samples=[];
    for(const p of [0,.25,.6,.82,1]) {
      await js(`$('timeline').value=${p*1000};$('timeline').dispatchEvent(new Event('input'))`);
      await until(stableVideos);
      samples.push(await positions());
      assert.ok(samples.at(-1).error_s<=samples.at(-1).reference_frame_s*.51);
    }
    await js("seekProgress(.16);$('play').click()");
    await until('state.playing');await wait(390);
    await js("$('play').click()");await until("!state.playing && "+stableVideos);
    const paused=await positions();
    assert.ok(paused.query_s>.62);
    assert.ok(paused.error_s<=paused.reference_frame_s*.51);
    await js("$('forwardFrame').click()");
    await until(stableVideos);
    const stepped=await positions();
    assert.ok(Math.abs(stepped.query_s-paused.query_s-1/30)<.001);
    assert.ok(stepped.error_s<=stepped.reference_frame_s*.51);
    await select('s3Playback','natural');
    assert.equal(await js('S3Replay.playbackMode()'),'natural');
    assert.match(await js("$('syncNote').textContent"),/Źródłowe tempo/);
    await select('s3Playback','auto');
    await js("setStep(data.stages.indexOf('result'));$('demoDiffusion').open=true");
    assert.match(await js("$('demoDiffusionSummary').textContent"),/DNO.*wstrzymana/);
    assert.match(await js("$('demoDiffusionMetrics').textContent"),/4,91°/);
    await js("$('demoDnoVideo').load()");
    await until("$('demoDnoVideo').readyState>=2 && $('demoDnoVideo').duration>0");
    await js("void $('demoDnoVideo').play()");
    await until("$('demoDnoVideo').currentTime>.1");
    await js("$('demoDnoVideo').pause();$('demoDiffusion').scrollIntoView({block:'end'})");
    await capture('05-dno-test-and-status');
    await js("setStep(data.stages.indexOf('alignment'));scrollTo(0,0)");
    await select('s3Variant','P2-K2-phase-dtw');
    await until(stableVideos);
    assert.equal(await js('Boolean(S3Replay.phaseClock())'),true);
    assert.equal(await js("S3Replay.variant().pose.query.world.metadata.stabilization.upstream_sha256.length"),64);
    const pairChecks=[];
    for(const c of run.cases) {
      await select('case',c.id);
      await until(ready+' && data.case.case_id==='+JSON.stringify(c.id));
      await select('s3Variant',mainVariant);
      assert.equal(await js('Boolean(S3Replay.phaseClock())'),true);
      await js("$('s3Bottom').click()");
      await until(stableVideos);
      const result=await positions();
      assert.ok(result.error_s<=result.reference_frame_s*.51);
      pairChecks.push({case:c.id,...result});
    }
    await command('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
    await js("setStep(data.stages.indexOf('pose_stabilization'))");
    assert.ok(await js('document.documentElement.scrollWidth<=window.innerWidth'));
    assert.deepEqual(errors,[]);
    const report={run:run.id,bottom,samples,paused,stepped,pairChecks,checked_raw_and_stable:true,
      checked_p2:true,checked_stabilization_stage:true,checked_dno_status_and_demo:true};
    fs.writeFileSync(path.join(out,'browser.json'),JSON.stringify(report,null,2)+'\n');
    console.log(`Verified raw and stabilized overlays, phase replay, and ${pairChecks.length} recording pairs.`);
  } finally {socket.close();}
}
main().catch(error=>{console.error(error);process.exitCode=1;});
