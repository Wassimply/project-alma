// Size the first ground survey with a simulated line. Assumptions live in public/survey.js.
// node evals/survey/plan.js [--write]
import {readFileSync,writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {surveyDefaults,seededRandom,walkLine,readLine} from '../../public/survey.js';

const output=new URL('../../results/survey/plan.json',import.meta.url);
const length=24, lines=2000, calibrationLines=10000, alarmTarget=.01;
// Three reading rules. The single listen gets the more forgiving local comparison.
const rules={single:['flow',true],irrigating:['irrigating',false],held:['change',false]};
const range=(random,a,b)=>a+(b-a)*random.uniform();

function draw(kind,spacing,options,random){
  const stations=Array.from({length:Math.floor(length/spacing)+1},(_,i)=>i*spacing);
  // Strengths vary by line. The survey never sees them.
  const strengths={leak:options.fixedLeak??range(random,5,20),fitting:range(random,5,20),pump:range(random,6,20)};
  const at=range(random,2,length-2);
  const line=kind==='leak'?{leakAt:at}:kind==='fitting'?{fittingAt:at}:{};
  return {at,rows:walkLine(line,stations,{...options,...strengths},random)};
}
export function compare({spacing=1.2,placement=surveyDefaults.placement,repeat=surveyDefaults.repeat,leak}={},seed=20261222){
  const options={placement,repeat,fixedLeak:leak},random=seededRandom(seed);
  const sample=(kind,n=lines)=>Array.from({length:n},()=>draw(kind,spacing,options,random));
  const calibration=sample('intact',calibrationLines),intact=sample('intact'),leaks=sample('leak'),fittings=sample('fitting');
  const result={spacing,placement,repeat,...(leak==null?{}:{leak})};
  for(const [name,[key,local]] of Object.entries(rules)){
    // Set each rule to one alarm in a hundred on separate intact lines, then freeze it.
    // The farm stage stops at the first alarm on 29 intact lines, so a looser rule would fail it.
    const top=calibration.map(({rows})=>readLine(rows,key,0,local).score).sort((a,b)=>a-b);
    const threshold=top[Math.ceil((1-alarmTarget)*calibrationLines)-1];
    const rate=(set,hit)=>Number((set.filter(({rows,at})=>{
      const r=readLine(rows,key,threshold,local);
      return r.flagged&&(!hit||Math.abs(rows[r.best].x-at)<=spacing);
    }).length/lines).toFixed(3));
    result[name]={threshold:Number(threshold.toFixed(1)),located:rate(leaks,true),intact_alarms:rate(intact),fitting_alarms:rate(fittings)};
  }
  return result;
}
export function plan(){
  return {
    note:'Simulated planning exercise. No soil, farm or geophone measurement is included.',
    assumptions:surveyDefaults,line_m:length,lines_per_condition:lines,calibration_lines:calibrationLines,alarm_target:alarmTarget,
    spacing:[.6,1.2,2.4,4.8].map(spacing=>compare({spacing})),
    repeat:[.5,1,1.5,2,3,4,6].map(repeat=>compare({repeat})),
    placement:[1,2,4,6].map(placement=>compare({placement})),
    loudness:[-5,0,5,10,15].map(leak=>compare({leak}))
  };
}
if(process.argv[1]===fileURLToPath(import.meta.url)){
  const result=plan();
  for(const group of ['spacing','repeat','placement','loudness']){
    console.log(group);
    for(const r of result[group]){
      console.log(`  spacing ${r.spacing} m · placement ${r.placement} dB · repeat ${r.repeat} dB${r.leak==null?'':` · leak ${r.leak} dB at 1 m`}`);
      for(const name of Object.keys(rules)){
        const [hit,intact,fitting]=['located','intact_alarms','fitting_alarms'].map(k=>(100*r[name][k]).toFixed(1).padStart(5)+'%');
        console.log(`    ${name.padEnd(11)} leaks located ${hit}   intact alarms ${intact}   sound fitting alarms ${fitting}`);
      }
    }
  }
  const text=JSON.stringify(result,null,2)+'\n';
  if(process.argv.includes('--write'))writeFileSync(output,text);
  else if(readFileSync(output,'utf8')!==text)throw Error('Stored survey plan differs');
}
