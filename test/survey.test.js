import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {stationLevel,surveyDefaults,surveyMedian,seededRandom,walkLine,readLine} from '../public/survey.js';
import {tourReadings,tourVerdicts,firstNoise} from '../public/tour.js';
import {compare} from '../evals/survey/plan.js';

const stored=JSON.parse(readFileSync(new URL('../results/survey/plan.json',import.meta.url)));

test('pressure drives the simulated leak and flow drives the simulated fitting',()=>{
  const leak={leakAt:6},fitting={fittingAt:6},sound={};
  assert.ok(stationLevel(6,'hold',leak)-stationLevel(6,'hold',sound)>15);
  assert.equal(stationLevel(6,'rest',leak),stationLevel(6,'rest',sound));
  assert.ok(stationLevel(6,'flow',fitting)-stationLevel(6,'flow',sound)>10);
  assert.equal(stationLevel(6,'hold',fitting),stationLevel(6,'hold',sound));
  assert.ok(stationLevel(6,'hold',leak)>stationLevel(8.4,'hold',leak));
  assert.throws(()=>stationLevel(6,'open',leak));
});

test('how firmly the probe is planted cancels in the difference',()=>{
  const stations=[0,1.2,2.4,3.6,4.8,6];
  const change=placement=>walkLine({leakAt:3.6},stations,{placement,repeat:0},seededRandom(7)).map(r=>r.change);
  change(0).forEach((v,i)=>assert.ok(Math.abs(v-change(9)[i])<1e-9));
  assert.equal(surveyMedian([5,1,3]),3);
  assert.equal(surveyMedian([4,1,3,2]),2.5);
});

test('the tour opens on the most common result of 500 random walks',()=>{
  for(const scenario of ['leak','sound','fitting']){
    const count={},result=noise=>tourVerdicts(scenario,tourReadings(scenario,noise)).map(v=>v.outcome).join();
    for(let noise=0;noise<500;noise++){const r=result(noise);count[r]=(count[r]??0)+1;}
    const [common]=Object.entries(count).sort((a,b)=>b[1]-a[1])[0];
    assert.equal(result(firstNoise),common,scenario);
  }
});

test('stored planning results match the model behind the 3D tour',()=>{
  assert.deepEqual(stored.assumptions,surveyDefaults);
  assert.deepEqual(stored.repeat.find(r=>r.repeat===3),compare({repeat:3}));
  const held=stored.repeat.map(r=>r.held.located);
  assert.deepEqual(held,[...held].sort((a,b)=>b-a));
  const base=stored.repeat.find(r=>r.repeat===1.5);
  assert.ok(base.irrigating.fitting_alarms>.8&&base.held.fitting_alarms<.03&&base.held.intact_alarms<.02);
});

test('readings flag at most one marker and only above the threshold',()=>{
  const rows=[0,0,9,0,0].map((change,i)=>({x:i*1.2,change}));
  assert.deepEqual([readLine(rows,'change').flagged,readLine(rows,'change').best],[true,2]);
  assert.equal(readLine(rows,'change',9).flagged,false);
});

test('the site states the false alarm rate the simulation was tuned to',()=>{
  assert.equal(JSON.parse(readFileSync(new URL('../results/survey/plan.json',import.meta.url))).alarm_target,.01);
  const copy=readFileSync(new URL('../public/tourcopy.js',import.meta.url),'utf8');
  for(const phrase of ['one sound line in a hundred','une ligne saine sur cent','من كل مئة'])assert.ok(copy.includes(phrase),phrase);
});
