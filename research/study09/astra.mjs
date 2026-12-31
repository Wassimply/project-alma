// Only --live can issue a paid request. The public receipt can be verified offline.
import {createHash} from 'node:crypto';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import assert from 'node:assert/strict';
const root=new URL('../../',import.meta.url);
const local=new URL('data/cache/study09/reader/',root);
const results=new URL('results/groundwater/study09/',root);
const hash=x=>createHash('sha256').update(x).digest('hex');
const mode=process.argv[2], live=process.argv.includes('--live'),smoke=process.argv.includes('--smoke');
assert(['electrical','malawi'].includes(mode));
assert(live!==process.argv.includes('--verify'));
const planFile=new URL(mode+'.json',local);
const dest=new URL('astra_'+mode+'.json',results);
const design=hash(await readFile(new URL('PROTOCOL.md',import.meta.url)));
const fingerprints=JSON.parse(await readFile(new URL('reader_hashes.json',import.meta.url)));
const model='gpt-6.3-astra';
let saved;
try{saved=JSON.parse(await readFile(dest));}catch(e){if(e.code!=='ENOENT')throw e;}
function check(r){
  assert(/^gpt-6\.3-astra(-\d{4}-\d\d-\d\d)?$/.test(r.model));
  assert(typeof r.answer.valid==='boolean' && Number.isFinite(r.answer.p) && r.answer.p>=0 && r.answer.p<=1);
  assert(r.usage.input_tokens>0 && r.usage.output_tokens>0);
}
function receipt(rows){
  const unique=[...new Map(rows.map(x=>[x.request,x])).values()];
  const usage={calls:unique.length,input:0,output:0,cacheWrite:0,cached:0};
  for(const {usage:u} of unique){
    usage.input+=u.input_tokens;usage.output+=u.output_tokens;
    usage.cacheWrite+=u.input_tokens_details.cache_write_tokens||0;
    usage.cached+=u.input_tokens_details.cached_tokens||0;
  }
  usage.estimatedUSD=(8*(usage.input-usage.cacheWrite-usage.cached)+10*usage.cacheWrite+0.4*usage.cached+40*usage.output)/1e6;
  return usage;
}
if(saved){
  assert.equal(saved.design,design);assert.equal(saved.plan,fingerprints[mode]);
  saved.rows.forEach(check);
  assert.deepEqual(saved.usage,receipt(saved.rows));assert.equal(hash(JSON.stringify(saved.rows)),saved.payload);
  console.log('Offline receipt',mode,saved.usage);if(!process.argv.includes('--audit')) process.exit(0);
}
assert(live||saved,'No saved receipt. Use an explicit live run to acquire it.');
const planBytes=await readFile(planFile),plan=JSON.parse(planBytes);
assert.equal(hash(planBytes),fingerprints[mode]);
assert.equal(plan.design,design);assert.equal(plan.model,model);assert.equal(plan.pilot,mode);
if(live)assert(process.env.OPENAI_API_KEY,'Missing API key');
const schema={type:'object',properties:{p:{type:'number',minimum:0,maximum:1},valid:{type:'boolean'}},required:['p','valid'],additionalProperties:false};
const cache=new URL('receipts/',local);await mkdir(cache,{recursive:true});
async function make(t){
  const content=[{type:'input_text',text:plan.prompt+'\n'+t.facts}];
  if(t.image){
    assert(/^[a-f0-9]{64}$/.test(t.image));
    const image=await readFile(new URL(t.image+'.png',local));assert.equal(hash(image),t.image);
    content.push({type:'input_image',image_url:'data:image/png;base64,'+image.toString('base64')});
  }
  const body=JSON.stringify({model,store:false,reasoning:{effort:'medium'},max_output_tokens:1200,
    input:[{role:'user',content}],text:{format:{type:'json_schema',name:'prediction',strict:true,schema}}});
  return {body,key:hash(body)};
}
async function send({body,key}){
  const file=new URL(key+'.json',cache);
  try{let old=JSON.parse(await readFile(file));assert.equal(old.request,key);check(old);return old;}
  catch(e){if(e.code!=='ENOENT')throw e;}
  const start=Date.now();
  for(let i=0;i<3;i++){
    const res=await fetch('https://api.openai.com/v1/responses',{method:'POST',signal:AbortSignal.timeout(240000),
      headers:{'Content-Type':'application/json',Authorization:'Bearer '+process.env.OPENAI_API_KEY},body});
    if([429,500,502,503,504].includes(res.status)&&i<2){await new Promise(resolve=>setTimeout(resolve,(i+1)*3500));continue;}
    const data=await res.json();
    if(!res.ok||data.status!=='completed')throw Error('API '+res.status+' '+(data.error?.code||data.incomplete_details?.reason||'incomplete'));
    const answer=JSON.parse(data.output.flatMap(v=>v.content??[]).find(v=>v.type==='output_text').text);
    const record={request:key,model:data.model,created:data.created_at,elapsed_ms:Date.now()-start,answer,usage:data.usage,tier:data.service_tier};
    check(record);await writeFile(file,JSON.stringify(record),{flag:'wx',mode:0o600});return record;
  }
}
const tasks=await Promise.all(plan.tasks.map(make));
if(saved){
  assert.deepEqual(tasks.map(t=>t.key),saved.rows.map(r=>r.request));
  console.log('Local input bytes and ordered request digests match');process.exit(0);
}
assert(live);
const unique=[...new Map(tasks.map(t=>[t.key,t])).values()];
const queue=smoke?unique.slice(0,2):[...unique];
const rowsByKey=new Map();let failure;
await Promise.all(Array.from({length:5},async()=>{
  while(!failure&&queue.length){const job=queue.shift();
    try{rowsByKey.set(job.key,await send(job));if(rowsByKey.size%10===0)console.log('Completed',rowsByKey.size,mode);}
    catch(e){failure=e.cause?.code||e.message.slice(0,110);}
  }
}));
if(failure){console.error('Stopped',failure);process.exit(1);}
const usage=receipt([...rowsByKey.values()]);console.log(mode,model,usage,'planned unique requests',unique.length);
if(!smoke){
  const rows=tasks.map(t=>rowsByKey.get(t.key));
  const payload=hash(JSON.stringify(rows));
  await writeFile(dest,JSON.stringify({plan:hash(planBytes),design,usage,payload,rows},null,2)+'\n',{flag:'wx'});
}
