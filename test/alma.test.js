import {test} from 'node:test';
import assert from 'node:assert/strict';
import {examine, farm, history, stats} from '../lib/flow.js';
import {exportPrompt, sections} from '../lib/prompt.js';
import {investigate, sizeLimit} from '../lib/astra.js';
import {serve} from '../server.js';
import {sessionKey} from '../lib/session.js';
import {PassThrough} from 'node:stream';

test('Jendouba meter balances, baseline, pressure and flow', () => {
  assert.equal(stats.baseline,515.4);
  assert.equal(stats.baselinePressure,3.18);
  assert.equal(stats.difference,204.6);
  assert.equal(stats.change.toFixed(1),'39.7');
  assert.equal(stats.pressureChange.toFixed(1),'-34.0');
  assert.equal(stats.steadyHours,true);
  assert.equal(stats.flow,120);
  assert.equal(stats.baselineFlow,85.9);
  assert.equal(stats.savings,null);
});
test('standard ET, zonal discrepancies, no credit for a forecast',()=>{
  assert.equal(stats.etc,6.38);
  assert.equal(stats.volume,765.6);
  assert.equal(stats.gross,850.667);
  assert.deepEqual(stats.zones.map(z=>z.flag),['stable','stress','wet','stress']);
  assert.deepEqual(stats.zones.map(z=>z.delta),[-.01,-.25,-.02,-.17]);
  assert.deepEqual(stats.zones.map(z=>z.storageGap),[15,75,0,65]);
  const differentForecast=structuredClone(farm);
  differentForecast.weather.forecast_rain_48h_mm=0;
  assert.deepEqual(examine(differentForecast,history), stats);
});
test('rejects unreconciled totals, malformed values and missing days',()=>{
  const wrong=structuredClone(farm);
  wrong.zones[0].daily_water_m3+=10;
  assert.throws(()=>examine(wrong,history),/Reconcile/);
  assert.throws(()=>examine(farm,history.toSpliced(3,1)),/consecutive/);
  assert.throws(()=>examine(farm,history.with(3,{...history[3],pressure_bar:NaN})),/consecutive/);
});
test('the prompt contains measurements and no answer key',()=>{
  const prompt=exportPrompt({lang:'ar',zone:'C'});
  assert.match(prompt,/Arabic/);
  assert.match(prompt,/2026-06-15,720,6,2.1,0/);
  assert.match(prompt,/Focus on Zone C/);
  assert.doesNotMatch(prompt,/39\.7%|515\.4|6\.38|benchmark/);
});
const sample=Object.fromEntries(sections.map(k=>[k,'fixture']));
const completed = ()=> Response.json({model:'gpt-6.3-astra',status:'completed',
  output:[{type:'reasoning'},{type:'message',content:[{type:'output_text',text:JSON.stringify(sample)}]}]});
const options={lang:'fr',zone:'B',question:'Quels contrôles ?'};
const media=name=>new File([Uint8Array.of(1,2,3)],name);
test('Astra uses explicit inline photo and audio types, structured output and no equipment tools',async()=>{
  const resp=await investigate(options,[media('a.jpg'),media('b.wav'),media('c.mp3')],'fake',async(url,req)=>{
    assert.equal(url,'https://api.openai.com/v1/responses');
    const obj=JSON.parse(req.body);
    assert.equal(obj.model,'gpt-6.3-astra');
    assert.equal(obj.store,false);
    assert.equal(obj.tools,undefined);
    assert.equal(obj.text.format.strict,true);
    const content=obj.input[0].content;
    assert.match(content[0].text,/French/);
    assert.equal(content[2].image_url,'data:image/jpeg;base64,AQID');
    assert.equal(content[4].audio_url,'data:audio/wav;base64,AQID');
    assert.equal(content[6].audio_url,'data:audio/mpeg;base64,AQID');
    return completed();
  });
  assert.deepEqual(resp.report,sample);
});
test('only video uses a hosted file and it is removed on success or rejection',async()=>{
  for(const ok of [true,false]){
    const calls=[];
    const job=investigate(options,[media('camera.mp4')],'fake',async(url,req)=>{
      calls.push(req.method);
      if(req.method==='DELETE'){
        assert.ok(url.endsWith('files/file-1'));
        return Response.json({deleted:true});
      }
      if(url.endsWith('/files')){
        assert.equal(req.body.get('expires_after[seconds]'),'3600');
        return Response.json({id:'file-1'});
      }
      const obj=JSON.parse(req.body);
      assert.deepEqual(obj.tools,[{type:'video_read',execution:'server'}]);
      assert.equal(obj.input[0].content.at(-1).file_id,'file-1');
      return ok?completed():new Response('private debug text',{status:401});
    });
    if(ok)await job;
    else await assert.rejects(job,{message:'key'});
    assert.deepEqual(calls,['POST','POST','DELETE']);
  }
});
test('invalid data and unavailable credentials never reach the provider',async()=>{
  const never=()=>assert.fail('should not call');
  for(const [params,files,key,message] of [
    [options,[],'','key'],[options,[media('script.svg')],'x','media'],
    [options,[{size:sizeLimit+1}],'x','size'],[{...options,zone:'Z'},[],'x','invalid'],
    [options,[media('x.mp4'),media('y.mp4')],'x','media']]){
    await assert.rejects(investigate(params,files,key,never),{message});
  }
});
test('session key input stays hidden, requires a terminal and supports cancellation',async()=>{
  for(const [entry,expected] of [['terminal-fixture\r','terminal-fixture'],['partial\u0003',''],['\r','']]){
    const input=new PassThrough(),output=new PassThrough();
    assert.equal(await sessionKey(input,output),'');
    input.isTTY=output.isTTY=true;
    const pending=sessionKey(input,output);
    input.write(entry);
    assert.equal(await pending,expected);
    assert.doesNotMatch(output.read().toString(),/terminal-fixture|partial/);
  }
});
async function localServer(t,app){
  await new Promise((resolve,reject)=>{app.once('error',reject);app.listen(0,'127.0.0.1',resolve)});
  t.after(()=>app.close());
  const base='http://127.0.0.1:'+app.address().port;
  function post(path,origin=base,confirm=false) {
    const body=new FormData();
    for(const [key,v] of Object.entries(options))body.set(key,v);
    if(confirm)body.set('confirmCharge','yes');
    return fetch(base+path,{method:'POST',body,headers:{Origin:origin,'X-Alma':'1'}});
  }
  return {base,post};
}
test('default server ignores inherited credentials and blocks paid requests even with confirmation',async t=>{
  const original=process.env.OPENAI_API_KEY;
  process.env.OPENAI_API_KEY='inherited-test-only';
  t.after(()=>{
    if(original===undefined)delete process.env.OPENAI_API_KEY;
    else process.env.OPENAI_API_KEY=original;
  });
  let calls=0;
  const {base,post}=await localServer(t,serve(undefined,async()=>{calls++;}));
  assert.equal((await (await fetch(base+'/api/farm')).json()).configured,false);
  assert.equal((await post('/api/investigate',base,true)).status,403);
  assert.deepEqual(await (await post('/api/prompt')).json(),{text:exportPrompt(options)});
  assert.equal(calls,0);
});
test('live server restricts origins and files and requires explicit billing approval per request',async t=>{
  const calls=[];
  const {base,post}=await localServer(t,serve('private-test-value',async(_options,_files,key)=>{
    calls.push(key);
    return {ok:true};
  }));
  const get=await fetch(base+'/api/farm');
  assert.equal(get.status,200);
  assert.doesNotMatch(await get.text(),/private-test-value/);
  const audio=await fetch(base+'/pump-A.wav',{headers:{range:'bytes=0-43'}});
  assert.equal(audio.status,206);
  assert.equal(audio.headers.get('content-range'),'bytes 0-43/320044');
  assert.equal((await audio.arrayBuffer()).byteLength,44);
  for(const path of ['/.env','/.env.example','/server.js','/lib/config.js','/../.env','/data/history.csv']){
    assert.equal((await fetch(base+path)).status,404);
  }
  assert.equal((await post('/api/investigate','https://example.org',true)).status,403);
  assert.equal((await post('/api/investigate')).status,403);
  assert.deepEqual(await (await post('/api/investigate',base,true)).json(),{ok:true});
  assert.equal((await post('/api/investigate')).status,403);
  assert.deepEqual(await (await post('/api/prompt',base)).json(),{text:exportPrompt(options)});
  assert.deepEqual(calls,['private-test-value']);
});
