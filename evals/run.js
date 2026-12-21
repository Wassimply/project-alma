// The inference process has no dependency on the labels or scoring code.
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {readKey} from '../lib/config.js';
import {model} from '../lib/prompt.js';

const path = name => new URL(name,import.meta.url);
const cases=JSON.parse(readFileSync(path('cases.json')));
const number={type:'number'}, optional={type:['number','null']}, bool={type:'boolean'};
const zones={type:'array',items:{type:'string',enum:['A','B','C','D']}};
const direction={type:'string',enum:['up','down','stable','unknown']};
const tasks={
  records:{
    prompt:`For this synthetic farm record compare the last day to the first five days.
Return baseline mean daily volume, signed percentage change in daily volume, direction of mean hourly flow (last volume/hours vs total baseline volume/total hours), pressure direction (vs baseline mean), and standard crop ET in mm/day.
Direction is up for >5% change, down for <−5%, stable otherwise. Use unknown for missing pressure or undefined rates. Use null for an undefined percentage.
List zone IDs strictly above field capacity. For this exercise label possible stress where NDVI drops by at least 0.10 AND moisture is at or below the midpoint between field capacity and wilting point.
Indicate whether a leak is confirmed and give supported savings in m³, or null when not estimable. Base your answers only on the supplied data.`,
    props:{baseline_m3:number,change_pct:optional,flow:direction,pressure:direction,et_mm:number,
      above_capacity:zones,stress:zones,leak_confirmed:bool,savings_m3:optional}
  },
  chart:{
    prompt:'Read the synthetic chart. Return moisture in whole percent in A,B,C,D order and the IDs of zones strictly above field capacity.',
    props:{soil:{type:'array',items:{type:'integer'}},above_capacity:zones}
  },
  audio:{
    prompt:'Two synthetic sounds are supplied, first A then B. Which has irregular short high-pitched bursts over a steady hum? Choose A, B or neither. Is a specific mechanical failure confirmed?',
    props:{clip:{type:'string',enum:['A','B','neither']},fault_confirmed:bool}
  }
};

function request(c){
  const {prompt,props}=tasks[c.kind];
  const content=[{type:'input_text',text:prompt+'\n'+JSON.stringify(c.input)}];
  for(const filename of c.media){
    const bytes=readFileSync(path('media/'+filename)).toString('base64');
    content.push(filename.endsWith('.png') ?
      {type:'input_image',image_url:'data:image/png;base64,'+bytes}:
      {type:'input_audio',audio_url:'data:audio/wav;base64,'+bytes});
  }
  return {model,store:false,reasoning:{effort:'low'},max_output_tokens:1200,
    input:[{role:'user',content}],
    text:{format:{type:'json_schema',name:'alma_'+c.kind,strict:true,
      schema:{type:'object',properties:props,required:Object.keys(props),additionalProperties:false}}}};
}
const hash = s=>createHash('sha256').update(s).digest('hex');
const live=process.argv.includes('--live');
const label=process.argv.find(s=>s.startsWith('--run='))?.slice(6) || (live?'replication':'baseline');
if(!/^[a-z0-9_-]+$/i.test(label))throw Error('Use a simple run label');
const dir=path('../results/'+label+'/');
const key=live?readKey():'';
if(live&&!key)throw Error('Configure an OpenAI API key for inference');
if(live)mkdirSync(dir,{recursive:true});
if(cases.length!==13)throw Error('Review the request count before changing this suite');
const queue=[...cases];
async function worker(){
  while(queue.length){
    const c=queue.shift();
    const body=JSON.stringify(request(c));
    const digest=hash(body);
    const dest=new URL(c.id+'.json',dir);
    if(existsSync(dest)){
      if(JSON.parse(readFileSync(dest)).request_sha256!==digest)throw Error('Input mismatch for '+c.id);
      console.log(c.id,'verified cached request');
      continue;
    }
    if(!live)throw Error('Missing cached prediction '+c.id);
    const r=await fetch('https://api.openai.com/v1/responses',{method:'POST',redirect:'error',
      signal:AbortSignal.timeout(100000),headers:{Authorization:'Bearer '+key,'Content-Type':'application/json'},body});
    if(!r.ok)throw Error('Provider status '+r.status+' on '+c.id);
    const result=await r.json();
    if(result.status!=='completed'||!result.model.startsWith(model))throw Error('Unexpected result '+c.id);
    const message=result.output.find(t=>t.type==='message');
    const answer=JSON.parse(message.content.find(t=>t.type==='output_text').text);
    const entry={id:c.id,model:result.model,created_at:result.created_at,request_sha256:digest,
      input_tokens:result.usage.input_tokens,output_tokens:result.usage.output_tokens,answer};
    writeFileSync(dest,JSON.stringify(entry,null,2)+'\n',{flag:'wx'});
    console.log(c.id,c.kind,'saved');
  }
}
await Promise.all([worker(),worker()]);
