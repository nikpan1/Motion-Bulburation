const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');

function runtime(){
  const elements=new Map();
  const element=id=>{
    if(!elements.has(id))elements.set(id,{value:'B0',currentTime:0,textContent:'',hidden:false,
      addEventListener(){},play(){this.paused=false;return Promise.resolve();},pause(){this.paused=true;},querySelectorAll(){return []}});
    return elements.get(id);
  };
  const ctx=vm.createContext({document:{getElementById:element,addEventListener(){}},
    localStorage:{getItem(){return null},setItem(){}},location:{search:''},
    URLSearchParams,history:{replaceState(){}},requestAnimationFrame(){},
    fetch:async()=>({ok:true,json:async()=>({runs:[]})})});
  for (const file of ['coaching.js','app.js']) {
    vm.runInContext(fs.readFileSync(path.join(__dirname,'../src/motion_bulbulation/viewer_assets',file),'utf8'),ctx);
  }
  const run=js=>vm.runInContext(js,ctx);
  run(`data={videos:{query:{fps:30,first_frame:200,last_frame:300},reference:{fps:30,first_frame:100,last_frame:200}},
    routes:{P2:{models:{K1:{query:{status:'complete'}}}}},cells:{'P1-B0':{data:{alignment:{pairs:[[0,0],[0,1],[1,2]],
    query:{mapping:{timestamps_s:[7,9]}},reference:{mapping:{timestamps_s:[4,6,8]}}}}}}};`);
  return {run,element};
}

test('reference time uses the median of stored matches and interpolates monotonically',()=>{
  const {run}=runtime();
  assert.equal(run('referenceTime(7)'),5);
  assert.equal(run('referenceTime(8)'),6.5);
  assert.equal(run('referenceTime(9)'),8);
});

test('offscreen video callbacks cannot leave frame selection stuck after seeking',()=>{
  const {run,element}=runtime();element('queryVideo').currentTime=242/30+.001;
  run('decoded.query=205');assert.equal(run("actualFrame('query')"),242);
  run('decoded.query=242');assert.equal(run("actualFrame('query')"),242);
  run('decoded.query=null');assert.equal(run("actualFrame('query')"),242);
});

test('normalized biomechanics never appears under the primary P2 scope',()=>{
  const {run}=runtime();run("state.route='P2';state.scope='primary'");
  assert.equal(run("fit('query')"),null);
  assert.equal(run("key('B1')"),'P2-K1-B1');
  run("state.scope='normalized'");
  assert.equal(run("fit('query').status"),'complete');
  assert.equal(run("key('B1')"),'P2-K1-B1-normalized');
  assert.equal(run("key('B0')"),'P2-B0');
});

test('correction geometry is available only for accepted original frames',()=>{
  const {run,element}=runtime();element('queryVideo').currentTime=242/30+.001;
  run("data.cells['P1-K1-B2']={data:{validation:{validation_results:[{status:'accepted',frames:[{original_frame:242}]}]}}}");
  assert.equal(run('correctionFrame().original_frame'),242);
  element('queryVideo').currentTime=250/30+.001;
  assert.equal(run('correctionFrame()'),undefined);
  run("data.cells['P1-K1-B2'].data.validation.validation_results[0].status='rejected'");
  assert.equal(run('correctionFrame()'),null);
});

test('natural S3 playback uses elapsed seconds, preserves both source rates and stops each clip at its endpoint',async()=>{
  const {run,element}=runtime();
  run(`S3Replay={playbackMode:()=>'natural',record:()=>null,snapshot:()=>({})};
    data.schema_version=2;data.videos.reference.fps=25;
    data.videos.reference.last_frame=140;data.videos.query.last_frame=320;
    paint=()=>{};renderInspector=()=>{};`);
  assert.ok(Math.abs(run('naturalReferenceTime(200/30+1.001)')-5.001)<1e-9);
  assert.ok(Math.abs(run('naturalReferenceTime(200/30+3.001)')-5.601)<1e-9);
  element('queryVideo').currentTime=7;
  element('referenceVideo').currentTime=4.2;
  element('speed').value='1.5';
  await run('play()');
  assert.equal(element('queryVideo').playbackRate,1.5);
  assert.equal(element('referenceVideo').playbackRate,1.5);
  element('referenceVideo').currentTime=5.7;
  run('updatePlayback()');
  assert.equal(element('referenceVideo').paused,true);
  assert.ok(Math.abs(element('referenceVideo').currentTime-5.601)<1e-9);
  assert.equal(element('queryVideo').paused,false);
  assert.equal(run('state.playing'),true);
  element('queryVideo').currentTime=11;
  run('updatePlayback()');
  assert.equal(run('state.playing'),false);
});

test('a phase seek uses saved mapping even when S3 playback is natural',()=>{
  const {run,element}=runtime();
  run(`S3Replay={playbackMode:()=>'natural',snapshot:()=>({}),record:()=>({
    status:'ok',payload:{path:data.cells['P1-B0'].data.alignment}
  })};data.schema_version=2;paint=()=>{};renderInspector=()=>{};`);
  run('seekProgress(.4)');
  const natural=element('referenceVideo').currentTime;
  run('seekProgress(.4,{match:true})');
  assert.ok(Math.abs(element('referenceVideo').currentTime-natural)>1);
  assert.equal(run('naturalPlayback()'),true);
});
