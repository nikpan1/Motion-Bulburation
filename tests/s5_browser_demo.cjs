/* Run with Motion Lab and a local Chrome DevTools session already listening. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const base = process.env.S5_VIEWER_URL || 'http://127.0.0.1:8772/';
const debug = process.env.S5_CHROME_DEBUG_URL || 'http://127.0.0.1:9342/';
const output = process.env.S5_BROWSER_EVIDENCE || 'data/poc/runs/s5/browser';
const wait = ms => new Promise(resolve=>setTimeout(resolve,ms));

async function main() {
  fs.mkdirSync(output,{recursive:true});
  const catalog=await (await fetch(new URL('catalog.json',base))).json();
  const run=catalog.runs.find(entry=>entry.id===(process.env.S5_RUN_ID || catalog.active_run));
  assert.equal(run.demo,true);
  assert.equal(run.cases.length,4);
  const page=(await (await fetch(new URL('json/list',debug))).json()).find(t=>t.type==='page');
  const socket=new WebSocket(page.webSocketDebuggerUrl), pending=new Map();
  const errors=[], network=[];
  let sequence=0;
  socket.onmessage=event=>{
    const message=JSON.parse(event.data);
    if (message.id && pending.has(message.id)) {
      const done=pending.get(message.id);pending.delete(message.id);
      if (message.error) done.reject(Error(message.error.message));
      else done.resolve(message.result);
    }
    if (message.method==='Runtime.exceptionThrown') errors.push(message.params.exceptionDetails.text);
    if (message.method==='Network.requestWillBeSent') network.push(message.params.request.url);
  };
  await new Promise((resolve,reject)=>{socket.onopen=resolve;socket.onerror=reject;});
  const command=(method,params={})=>new Promise((resolve,reject)=>{
    pending.set(++sequence,{resolve,reject});socket.send(JSON.stringify({id:sequence,method,params}));
  });
  async function evaluate(expression) {
    const r=await command('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true,userGesture:true});
    if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  }
  async function until(expression) {
    for (let i=0;i<120;i++) {
      if (await evaluate(expression)) return;
      await wait(80);
    }
    throw Error('Browser check timed out: '+expression);
  }
  async function screenshot(name) {
    await wait(130);
    const result=await command('Page.captureScreenshot',{format:'png'});
    fs.writeFileSync(path.join(output,name+'.png'),Buffer.from(result.data,'base64'));
  }
  const navigate=(caseId,variant,step,extra={})=>command('Page.navigate',{url:new URL(
    '?'+new URLSearchParams({run:run.id,case:caseId,variant,step:String(step),p:'0.52',language:'pl',
      presentation:'0',playback:'natural',cue:'',...extra}),base).href});
  const ready="typeof data!=='undefined' && !!data && !$('play').disabled && " +
    "['query','reference'].every(role=>$(role+'Video').readyState>=2 && !$(role+'Video').seeking)";
  const report={cases:{}, stages:[], checks:[]};
  async function stage(index) {
    await evaluate("$('steps').children["+index+"].click();scrollTo(0,0)");
    assert.equal(await evaluate('state.step'),index);
    report.stages.push(await evaluate("$('stageTitle').textContent"));
  }
  const choose=(id,value)=>evaluate(`(() => {
    const select=$(${JSON.stringify(id)});
    select.value=${JSON.stringify(value)};
    select.dispatchEvent(new Event('change'));
  })()`);
  async function checkSource(url) {
    const response=await fetch(new URL(url,base),{method:'HEAD'});
    assert.equal(response.ok,true);
  }
  try {
    await command('Page.enable');await command('Runtime.enable');await command('Network.enable');
    await command('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
    const mainCase='PM_038-r018-c18';
    await navigate(mainCase,'P1-K1-linear',0);
    await until(ready);
    assert.equal(await evaluate('data.stages.length'),9);
    for (let i=0;i<9;i++) {
      await stage(i);
      if(i<8) assert.ok(await evaluate("!$('demoFlow').hidden && $('demoOutput').textContent"));
      if(i===3) assert.match(await evaluate("$('s3PathReadout').textContent"),/chwile wzorca/);
      if(i===5) {
        assert.equal(await evaluate("$('demoDifference').hidden"),false);
        assert.match(await evaluate("$('demoDifferenceReadout').textContent"),/°/);
        await choose('demoDifferenceSide','right');
        assert.match(await evaluate("$('demoDifferenceNote').textContent"),/Kąt/);
      }
      if(i===7) {
        assert.match(await evaluate("$('coachingCue').textContent"), /lewe kolano trochę mniej/);
        const expected=await evaluate('S3Replay.variant().coaching.episodes[0].interval');
        await evaluate("$('coachingStill').focus()");
        assert.equal(await evaluate("document.activeElement.id"),'coachingStill');
        await command('Input.dispatchKeyEvent',{type:'rawKeyDown',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
        await command('Input.dispatchKeyEvent',{type:'char',text:'\r',unmodifiedText:'\r',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
        await command('Input.dispatchKeyEvent',{type:'keyUp',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
        await until(`!$('queryVideo').seeking && !$('referenceVideo').seeking &&
          Math.abs($('queryVideo').currentTime-${expected.anchor_query_s})<.005`);
        const [q,r]=await evaluate("[$('queryVideo').currentTime,$('referenceVideo').currentTime]");
        assert.ok(Math.abs(q-expected.anchor_query_s)<.005);
        assert.ok(Math.abs(r-expected.anchor_reference_s)<.005);
        assert.equal(await evaluate("$('timeline').classList.contains('cue-interval')"),true);
        assert.equal(await evaluate("Coaching.focusedKnee('query',$('queryVideo').currentTime)"),'left_knee');
      }
      await screenshot(String(i+1).padStart(2,'0')+'-'+await evaluate('data.stages[state.step]'));
    }
    const mainText=await evaluate("$('demoResultText').textContent");
    const mainReason=await evaluate("$('demoResultReason').textContent");
    assert.match(mainText,/lewe kolano trochę mniej/);
    assert.doesNotMatch(mainText,/[0-9°]/);
    const mainLink=await evaluate("$('demoResultSource').getAttribute('href')");
    await checkSource(mainLink);
    await evaluate("$('demoAnimation').open=true");
    await until("$('demoAnimationAngle').textContent.includes('°')");
    await evaluate("const slider=$('demoAnimationFrame');slider.value=String(Math.floor(Number(slider.max)/2));slider.dispatchEvent(new Event('input'))");
    assert.equal(await evaluate("$('demoResultText').textContent"),mainText);
    assert.equal(await evaluate("$('demoResultReason').textContent"),mainReason);
    await evaluate("$('demoSkeletons').scrollIntoView({block:'center'})");
    await screenshot('10-model-simulation');
    await evaluate("$('demoAnimationPlay').click()");
    await until("$('demoAnimationPlay').textContent==='Odtwórz' && $('demoAnimationFrame').value===$('demoAnimationFrame').max");
    await choose('demoLanguage','en');
    assert.match(await evaluate("$('demoResultText').textContent"),/left knee a little less/);
    assert.match(await evaluate("document.querySelector('#demoVariantComparison summary').textContent"), /different knees/);
    await choose('s3Variant','P2-K2-linear');
    assert.match(await evaluate("$('demoResultText').textContent"),/right knee a little less/);
    await choose('s3Variant','P1-K1-dtw');
    assert.match(await evaluate("$('demoResultText').textContent"),/could not match/);
    assert.equal(await evaluate("$('demoAnimation').hidden"),true);
    report.checks.push('same proposal in text and animation', 'language switch', 'side disagreement', 'withheld match');
    for (const entry of run.cases) {
      await choose('case',entry.id);
      await until(ready + ' && data.case.case_id===' + JSON.stringify(entry.id));
      const results=await evaluate("Object.fromEntries(Object.entries(data.variants).map(([k,v])=>[k,{outcome:v.result.status,text:v.result.text,hasReplay:!!v.model_animation,proposal:v.result.proposal_id,animationProposal:v.model_animation?.proposal_id}]))");
      report.cases[entry.id]=results;
      for (const value of Object.values(results)) {
        if (value.outcome==='selected') {
          assert.equal(value.proposal,value.animationProposal);
          assert.equal(value.hasReplay,true);
        } else {
          assert.equal(value.proposal,null);
          assert.equal(value.hasReplay,false);
        }
        assert.doesNotMatch(value.text.pl,/[0-9°]/);
        assert.doesNotMatch(value.text.en,/[0-9°]/);
      }
    }
    await choose('case','PM_038-r015-c18');
    await until(ready+" && data.case.case_id==='PM_038-r015-c18'");
    assert.match(await evaluate("$('demoResultText').textContent"),/large and sustained enough/);
    await choose('s3Variant','P1-K1-linear');
    assert.match(await evaluate("$('demoResultText').textContent"),/second half of the rise.*keeping your right knee/);
    await choose('demoLanguage','pl');
    await command('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
    assert.ok(await evaluate('document.documentElement.scrollWidth<=window.innerWidth'));
    await screenshot('11-mobile-result');
    const saved=await evaluate('location.href');
    await command('Page.navigate',{url:saved});await until(ready);
    assert.equal(await evaluate('data.case.case_id'),'PM_038-r015-c18');
    assert.equal(await evaluate('state.step'),8);
    assert.match(await evaluate("$('demoResultText').textContent"),/utrzymać prawe kolano/);
    assert.deepEqual(errors,[]);
    assert.ok(network.every(url=>url.startsWith(base) || url==='about:blank'));
    report.checks.push('all nine steps', 'keyboard matched seek', 'both camera times', 'matched-angle graph',
      'all four case selectors', 'separate no-interval outcome', 'narrow result', 'saved URL restoration', 'no external page requests');
    fs.writeFileSync(path.join(output,'verification.json'),JSON.stringify(report,null,2)+'\n');
    console.log(`Verified ${report.stages.length} stages, ${Object.keys(report.cases).length} cases, and ${report.checks.length} checks.`);
  } finally {socket.close();}
}
main().catch(error=>{console.error(error);process.exitCode=1;});
