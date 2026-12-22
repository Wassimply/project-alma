import {readFile,writeFile,readdir} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import https from 'node:https';
import {model} from '../../lib/prompt.js';
const cache=new URL('../../data/cache/raw/',import.meta.url);
const out=new URL('../../results/groundwater/raw/',import.meta.url);
async function predict(name){
  const tag=name.split('_')[0];
  const rows=JSON.parse(await readFile(new URL(name+'.json',cache)));
  const keys=rows.map(r=>r.id).filter(k=>/^Q\d+$/.test(k));
  if(!keys.length||rows.some(r=>! /^(T|Q)\d+$/.test(r.id)||r.id.startsWith('T')!==Object.hasOwn(r,'gpm')||Object.keys(r).some(k=>!['id','gpm','unit','landsat','rain','start'].includes(k))))throw Error('unblinded');
  let prompt='Rank query stations by expected nearby well discharge in gallons/minute in glaciated terrain. T are examples, Q are unseen in a geographically separate area. Return a distinct relative score 0 to 100 per Q, higher means higher flow. Optimize correct pairwise ordering. Compare possible aquifer materials and permeability. Avoid spurious order cues. ';
  if(name.includes('geo'))prompt+='Unit is mapped surficial geology. Landsat values are patch median then SD for red, green, NIR, SWIR. ';
  if(name.includes('rain'))prompt+='Rain is historical monthly precipitation Jan-Dec mm then driest consecutive quarter total, a regional proxy only. ';
  if(name.includes('raw'))prompt+='Three synchronized mono seismic velocity tracks NS, EW, vertical in that order. Each row starts at start seconds, lasts 2 seconds, then 0.25 s silence. Each excerpt preserves 250 s at 128 Hz played 125x faster, common gain across axes per site. Compare horizontal vs vertical resonance, stability and bandwidth across sites. Discount transients. ';
  const content=[{type:'input_text',text:prompt+JSON.stringify(rows)}];
  if(name.includes('raw'))for(let i=0;i<3;i++){
    const wav=await readFile(new URL(tag+'.'+i+'.wav',cache));
    content.push({type:'input_audio',audio_url:'data:audio/wav;base64,'+wav.toString('base64')});
  }
  const schema={type:'object',properties:Object.fromEntries(keys.map(k=>[k,{type:'number',minimum:0,maximum:100}])),required:keys,additionalProperties:false};
  const body=JSON.stringify({model,store:false,reasoning:{effort:'medium'},max_output_tokens:5000,input:[{role:'user',content}],text:{format:{type:'json_schema',name:'scores',strict:true,schema}}});
  const sha256=createHash('sha256').update(body).digest('hex');
  const file=new URL(name+'.json',out);
  try{if(JSON.parse(await readFile(file)).sha256!==sha256)throw Error('changed inputs');return}catch(e){if(e.code!=='ENOENT')throw e}
  const r=await new Promise((resolve,reject)=>{
    const req=https.request('https://api.openai.com/v1/responses',{method:'POST',headers:{Authorization:'Bearer '+process.env.OPENAI_API_KEY,'Content-Type':'application/json','Content-Length':Buffer.byteLength(body)},signal:AbortSignal.timeout(480000)},response=>{
      let data='';
      response.setEncoding('utf8');
      response.on('data',chunk=>data+=chunk);
      response.on('error',reject);
      response.on('end',()=>resolve({ok:response.statusCode===200,status:response.statusCode,data}));
    });
    req.on('error',reject);
    req.end(body);
  });
  if(!r.data.startsWith('{'))throw Error('Unexpected response '+r.status);
  const b=JSON.parse(r.data);
  if(!r.ok||b.status!=='completed'||!b.model?.startsWith(model))throw Error([r.status,b.status,b.error?.code,b.error?.param,b.error?.message?.slice(0,140),b.incomplete_details?.reason].join(' '));
  const predictions=JSON.parse(b.output.flatMap(o=>o.content??[]).find(c=>c.type==='output_text').text);
  if(!keys.every(k=>Number.isFinite(predictions[k])))throw Error('missing score');
  await writeFile(file,JSON.stringify({model:b.model,sha256,usage:b.usage,predictions},null,2)+'\n',{flag:'wx'});
  console.log(name,b.model,b.usage.total_tokens);
}
if(process.argv[2]!=='--live'||!process.env.OPENAI_API_KEY)throw Error('requires --live and key');
const jobs=(await readdir(cache)).filter(f=>/^(north|middle|south|spring|oneonta)[01]_(raw|geo|geo_raw|geo_rain|geo_raw_rain)\.json$/.test(f)).map(f=>f.slice(0,-5)).filter(f=>process.argv.includes(f)||process.argv.includes('--all'));
await Promise.all(Array.from({length:4},async()=>{while(jobs.length){const job=jobs.shift();try{await predict(job)}catch(e){console.error(job,e.message.slice(0,200));process.exitCode=1}}}));
