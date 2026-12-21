import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {model} from '../lib/prompt.js';
import {readKey} from '../lib/config.js';

const rel=name=>new URL(name,import.meta.url);
const sha=x=>createHash('sha256').update(x).digest('hex');
const live=process.argv.includes('--live');
const name=process.argv.find(s=>s.startsWith('--run='))?.slice(6) || (live?'replication':'baseline');
if(!/^[a-z0-9_-]+$/i.test(name))throw Error('Invalid run');
const dest=rel('../results/pumps/'+name+'/');
const key=live?readKey():'';
if(live&&!key)throw Error('Live run needs an OpenAI key');
const {samples}=JSON.parse(readFileSync(rel('mimii/manifest.json')));
const files={};
for(const [id,meta] of Object.entries(samples)){
  const bytes=readFileSync(rel('mimii/'+id));
  if(sha(bytes)!==meta.sha256)throw Error('Sample digest mismatch');
  files[id]=bytes.toString('base64');
}
const pairs=[];
for(const id of ['00','02','04','06']){
  const normal=n=>'p'+id+'-normal-'+n+'.wav';
  const anomaly='p'+id+'-abnormal-0.wav';
  for(const [a,b] of [[normal(0),anomaly],[anomaly,normal(0)],[normal(1),normal(2)]]){
    pairs.push({id:'P'+String(pairs.length+1).padStart(2,'0'),a,b});
  }
}
const prompt='Compare two 10-second sound recordings from the same industrial pump model, first A then B. There may be one anomalous recording, or both may be normal. Which one warrants inspection based on abnormal operating sound? Choose A, B, neither if both sound normal, or uncertain if the evidence is insufficient. Give one short acoustic observation. Do not identify a particular fault or infer a water leak from audio.';
function request(a,b){
  return JSON.stringify({model,store:false,reasoning:{effort:'low'},max_output_tokens:650,
    input:[{role:'user',content:[{type:'input_text',text:prompt},...[a,b].map(data=>({type:'input_audio',audio_url:'data:audio/wav;base64,'+data}))]}],
    text:{format:{type:'json_schema',name:'pump_selection',strict:true,schema:{
      type:'object',additionalProperties:false,required:['clip','observation'],
      properties:{clip:{type:'string',enum:['A','B','neither','uncertain']},observation:{type:'string'}}
    }}}});
}
if(live)mkdirSync(dest,{recursive:true});
async function worker(){
  while(pairs.length){
    const {id,a,b}=pairs.shift();
    const path=new URL(id+'.json',dest);
    const body=request(files[a],files[b]);
    const digest=sha(body);
    if(existsSync(path)){
      const data=JSON.parse(readFileSync(path));
      if(data.request_sha256!==digest||data.a!==a||data.b!==b)throw Error('Input mismatch');
      continue;
    }
    if(!live)throw Error('Missing stored answer '+id);
    const resp=await fetch('https://api.openai.com/v1/responses',{method:'POST',body,redirect:'error',
      headers:{Authorization:'Bearer '+key,'Content-Type':'application/json'},signal:AbortSignal.timeout(90000)});
    if(!resp.ok)throw Error('API status '+resp.status);
    const r=await resp.json();
    if(r.status!=='completed'||!r.model.startsWith(model))throw Error('Incomplete answer '+id);
    const answer=JSON.parse(r.output.find(x=>x.type==='message').content.find(x=>x.type==='output_text').text);
    writeFileSync(path,JSON.stringify({id,a,b,request_sha256:digest,model:r.model,created_at:r.created_at,
      input_tokens:r.usage.input_tokens,output_tokens:r.usage.output_tokens,answer},null,2)+'\n',{flag:'wx'});
    console.log(id,'saved');
  }
}
await Promise.all([worker(),worker()]);
console.log('12 pump requests checked.');
