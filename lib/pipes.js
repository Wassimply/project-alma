import {readFileSync} from 'node:fs';
import benchmark from '../results/pipes/scores.json' with { type: 'json' };
import shift from '../results/pipes/shift.json' with { type: 'json' };
import plan from '../results/survey/plan.json' with { type: 'json' };

const tests=['demand','layout','both'];
export const layouts=['BR','LO'],demands=['ND','0.18 LPS','0.47 LPS','Transient'],states=['NL','CC','LC','GL','OL'];

function summary({detected,leaks,false_alarms,controls,balanced_accuracy}){
  return {detected,leaks,false_alarms,controls,balanced_accuracy};
}
// One character per scenario, in layout, demand, state order. 1 means the detector raised an alarm.
function alarms(rows){
  return layouts.flatMap(l=>demands.flatMap(d=>states.map(s=>{
    const row=rows.find(r=>r.layout===l&&r.flow===d&&r.state===s);
    if(!row)throw Error('Missing prediction');
    return Number(row.alarm);
  }))).join('');
}
// Mean band power of each sensor pair, for the spectrum viewer.
function spectra(){
  const [head,...lines]=readFileSync(new URL('../evals/pipes/features.csv',import.meta.url),'utf8').trim().split(/\r?\n/);
  const names=head.split(','),first=names.indexOf('db_8_16'),out={};
  const rows=lines.map(line=>line.split(','));
  const at=(row,name)=>row[names.indexOf(name)];
  for(const kind of ['H','A','P'])out[kind]=layouts.map(l=>demands.map(d=>states.map(s=>{
    const pair=rows.filter(r=>at(r,'layout')===l&&at(r,'flow')===d&&at(r,'state')===s&&at(r,'sensor')[0]===kind&&at(r,'noise')!=='NN');
    if(pair.length!==2)throw Error('Expected two sensors');
    return Array.from({length:9},(_,i)=>Number(((Number(pair[0][first+i])+Number(pair[1][first+i]))/2).toFixed(1)));
  })));
  return out;
}
export const pipes={
  scenarios:benchmark.scenarios,
  channels:benchmark.channels,
  tests:tests.map(split=>summary(benchmark.splits[split].nearest)),
  alarms:tests.map(split=>alarms(benchmark.splits[split].nearest.predictions)),
  local:summary(benchmark.local.H),
  shift:summary(benchmark.calibration.shift),
  movement:{leak:shift.all.leak,demand:shift.all.demand,layout:shift.all.layout,layout_exceeds_leak:shift.all.layout_exceeds_leak,comparisons:shift.all.comparisons},
  movements:shift,
  spectra:spectra()
};
export const survey={assumptions:plan.assumptions,lines:plan.lines_per_condition,
  length:plan.line_m,spacing:plan.spacing,repeat:plan.repeat,loudness:plan.loudness};
