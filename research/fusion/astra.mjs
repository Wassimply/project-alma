// Only this explicitly invoked command makes paid API requests. No batch retries.
import { readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { model } from '../../lib/prompt.js';

const cache=new URL('../../data/cache/fusion/', import.meta.url);
const out=new URL('../../results/groundwater/fusion/', import.meta.url);
const controls=['north','middle','south'].flatMap(f=>['satellite','satellite_geology','vibration','shift1','shift2','shift3'].map(m=>f+'_'+m));
const runs=['north','middle','south','north2','north3',...controls];
const hash=b=>createHash('sha256').update(b).digest('hex');
async function predict(name){
  const fold=name.replace(/^north[23]$/,'north');
  const file=new URL(name+'.json',out);
  const image=await readFile(new URL(fold+'.png',cache));
  const json=await readFile(new URL(fold+'.json',cache));
  const {prompt,rows}=JSON.parse(json);
  const keys=rows.filter(r=>/^Q\d\d$/.test(r.id)).map(r=>r.id);
  if(!keys.length||rows.some(r=>Object.keys(r).some(k=>!['id','unit','reflectance','hv','peak','gpm'].includes(k))||
    (r.id.startsWith('T')!==Object.hasOwn(r,'gpm'))))throw Error('Invalid blinded packet');
  try{
    const prior=JSON.parse(await readFile(file));
    if(prior.image_sha256!==hash(image)||prior.packet_sha256!==hash(json))throw Error('Data changed. Archive prior results before running a new study.');
    console.log(name,'previously completed');return;
  }catch(e){if(e.code!=='ENOENT')throw e;}
  const schema={type:'object',properties:Object.fromEntries(keys.map(k=>[k,{type:'number',minimum:0}])),required:keys,additionalProperties:false};
  const body={model,store:false,reasoning:{effort:'medium'},max_output_tokens:4000,
    input:[{role:'user',content:[{type:'input_text',text:prompt+'\n'+JSON.stringify(rows)},
      {type:'input_image',detail:'high',image_url:'data:image/png;base64,'+image.toString('base64')}]}],
    text:{format:{type:'json_schema',name:'well_yields',strict:true,schema}}};
  const r=await fetch('https://api.openai.com/v1/responses',{method:'POST',signal:AbortSignal.timeout(300000),redirect:'error',
    headers:{Authorization:'Bearer '+process.env.OPENAI_API_KEY,'Content-Type':'application/json'},body:JSON.stringify(body)});
  const b=await r.json();
  if(!r.ok||b.status!=='completed'||!b.model?.startsWith(model))
    throw Error([r.status,b.status,b.error?.code,b.error?.param,b.incomplete_details?.reason].join(' '));
  const predictions=JSON.parse(b.output.flatMap(o=>o.content??[]).find(c=>c.type==='output_text').text);
  if(!keys.every(k=>Number.isFinite(predictions[k])&&predictions[k]>=0))throw Error('Invalid model output');
  const record={model:b.model,created_at:b.created_at,fold,packet_sha256:hash(json),image_sha256:hash(image),
    reasoning:body.reasoning.effort,usage:b.usage,predictions};
  await writeFile(file,JSON.stringify(record,null,2)+'\n',{flag:'wx'});
  console.log(name,b.model,keys.length,'predictions',b.usage.total_tokens,'tokens');
}

const names=process.argv.slice(3);
if(process.argv[2]!=='--live'||!process.env.OPENAI_API_KEY||!names.length||names.some(n=>!runs.includes(n)))
  throw Error('Requires configured key and --live followed by named folds');
for(const n of names)await predict(n);
