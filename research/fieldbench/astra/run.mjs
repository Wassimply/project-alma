// A dedicated reader for a fixed public-data experiment. Offline by default.
import { createHash } from 'node:crypto';
import { mkdir, readFile, writeFile, rename } from 'node:fs/promises';
import https from 'node:https';
import assert from 'node:assert/strict';

const root = new URL('../../../', import.meta.url);
const results = new URL('results/groundwater/fieldbench/astra/', root);
const media = new URL('data/cache/round8/inputs/', root);
const cache = new URL('../astra/', media);
const hash = data => createHash('sha256').update(data).digest('hex');
const branch = process.argv.includes('--tracks') ? 'tracks' : process.argv.includes('--transfer') ? 'transfer' : 'main';
const prefix = branch === 'main' ? '' : branch+'_';
const [fingerprint, design] = {
  main:['cc9d9e88bdbd60a75b0918810ac9049ca244493f2863d72ee689a4be1209e555','DESIGN.md'],
  transfer:['d35e4aea1c35ce02c3b0f8d92aafd59752e8b7b4879a0406fb187bba3ab22daa','TRANSFER.md'],
  tracks:['4f045f07e5e4a3337d2efcd65bc2755813ac88019193523eb9c5d1031da875af','TRACKS.md']
}[branch];
const file = await readFile(new URL(prefix+'plan.json', results));
const planHash = hash(file);
assert.equal(planHash, fingerprint);
const plan = JSON.parse(file);
assert.equal(plan.model, 'gpt-6.3-astra');
assert.equal(plan.design, hash(await readFile(new URL(design, import.meta.url))));
const live = process.argv.includes('--live');
const smoke = process.argv.includes('--smoke');
const saved = new URL(prefix+'responses.json', results);
const verify = process.argv.includes('--verify');
assert(live !== verify, 'Pass --verify or explicitly authorize API usage with --live');
if (live) {
  assert(process.env.OPENAI_API_KEY, 'Missing OpenAI key');
  await mkdir(cache, {recursive:true});
}
const first = new Set(Object.keys(plan.prompts).map(t => plan.tasks.findIndex(r=>r.task===t)));
const jobs = plan.tasks.map((_,i)=>i).filter(i=>!smoke || first.has(i));
const schema = properties => ({type:'object', properties, required:Object.keys(properties), additionalProperties:false});
const pair = schema({upper:{type:'number'}, lower:{type:'number'}, choice:{type:'string', enum:['A','B']}});
const frequency = schema({score:{type:'integer',minimum:10,maximum:400}});
const probability = schema({score:{type:'integer',minimum:0,maximum:100}});
function check(t, v) {
  if (t==='pair') {
    assert.deepEqual(Object.keys(v).sort(),['choice','lower','upper']);
    assert(['A','B'].includes(v.choice) && Number.isFinite(v.upper) && Number.isFinite(v.lower));
  } else {
    assert.deepEqual(Object.keys(v),['score']);
    assert(Number.isInteger(v.score) && (t==='vision' ? v.score>=0 && v.score<=100 : v.score>=10 && v.score<=400));
  }
}
async function bodyFor(row) {
  const {task,file} = row;
  assert(/^[a-f0-9]{64}\.(png|wav)$/.test(file));
  const bytes = await readFile(new URL(file, media));
  assert.equal(hash(bytes), file.slice(0,64));
  const audio = task==='audio' || task.startsWith('axes_');
  assert.equal(audio,file.endsWith('.wav'));
  const content = [{type:'input_text',text:plan.prompts[task]},
    audio ? {type:'input_audio',audio_url:'data:audio/wav;base64,'+bytes.toString('base64')} :
            {type:'input_image',detail:'high',image_url:'data:image/png;base64,'+bytes.toString('base64')}];
  if(row.tracks) {
    assert.equal(row.tracks[0],file);
    assert.equal(row.tracks.length,3);
    for(const track of row.tracks.slice(1)) {
      assert(/^[a-f0-9]{64}[.]wav$/.test(track));
      const part = await readFile(new URL(track,media));
      assert.equal(hash(part),track.slice(0,64));
      assert.equal(part.length,bytes.length);
      content.push({type:'input_audio',audio_url:'data:audio/wav;base64,'+part.toString('base64')});
    }
  }
  return JSON.stringify({model:plan.model,store:false,reasoning:{effort:plan.effort},max_output_tokens:plan.max_output_tokens,
    input:[{role:'user',content}],text:{format:{type:'json_schema',name:'estimate',strict:true,
    schema:task==='pair'?pair:task==='vision'?probability:frequency}}});
}
function submit(body) {
  return new Promise((resolve,reject)=>{
    const req=https.request('https://api.openai.com/v1/responses',{method:'POST',
      headers:{Authorization:'Bearer '+process.env.OPENAI_API_KEY,'Content-Type':'application/json','Content-Length':Buffer.byteLength(body)},
      signal:AbortSignal.timeout(240000)},res=>{
      let text='';res.setEncoding('utf8');res.on('data',s=>text+=s);res.on('error',reject);
      res.on('end',()=>{
        let data;
        try { data=JSON.parse(text); } catch { return reject(Error('Non-JSON response '+res.statusCode)); }
        if (res.statusCode!==200 || data.status!=='completed') {
          return reject(Error([res.statusCode,data.status,data.error?.code,data.error?.param,data.incomplete_details?.reason].join(' ')));
        }
        resolve(data);
      });
    });
    req.on('error',reject);
    req.end(body);
  });
}
let prior;
try { prior=JSON.parse(await readFile(saved)); assert.equal(prior.plan,planHash); }
catch(e) {if (e.code!=='ENOENT') throw e;}
const rows=[];
async function predict(i) {
  const task = plan.tasks[i];
  const body = await bodyFor(task);
  const digest = hash(body);
  const dest = new URL(digest+'.json',cache);
  let row = prior?.rows[i];
  if (!row && live) {
    try { row=JSON.parse(await readFile(dest)); }
    catch(e) {
      if (e.code!=='ENOENT') throw e;
      const start=Date.now();
      const r=await submit(body);
      assert(/^gpt-6\.3-astra(?:-\d{4}-\d\d-\d\d)?$/.test(r.model),'Unexpected model');
      const answer = JSON.parse(r.output.flatMap(x=>x.content??[]).find(c=>c.type==='output_text').text);
      check(task.task,answer);
      row={file:task.file,task:task.task,model:r.model,sha256:digest,answer,
        created_at:r.created_at,elapsed_ms:Date.now()-start,usage:r.usage,service_tier:r.service_tier};
      const tmp = new URL(digest+'.tmp',cache);
      await writeFile(tmp,JSON.stringify(row)+'\n',{mode:0o600});
      await rename(tmp,dest);
      console.log(i+1,task.task,row.model,row.usage.input_tokens,row.usage.output_tokens);
    }
  }
  assert(row && row.file===task.file && row.task===task.task && row.sha256===digest,'Missing or modified record');
  assert(/^gpt-6\.3-astra(?:-\d{4}-\d\d-\d\d)?$/.test(row.model));
  check(row.task,row.answer);
  rows[i]=row;
}
let errors=0;
await Promise.all(Array.from({length:smoke?4:5},async()=>{
  while(jobs.length && errors===0) {
    const i=jobs.shift();
    try { await predict(i); } catch(e) { errors++; console.error('Stopped at',i+1,e.code||e.message.slice(0,120)); }
  }
}));
if (errors) process.exitCode=1;
else if (!smoke) {
  assert.equal(rows.length,plan.tasks.length);
  assert.equal(new Set(rows.map(r=>r.sha256)).size,plan.tasks.length);
  const record = {plan:planHash,rows};
  if(!prior && live) await writeFile(saved,JSON.stringify(record,null,2)+'\n',{flag:'wx'});
  else assert.deepEqual(record,prior);
  console.log('Verified',rows.length,'Astra responses');
}
