import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {caseMesh} from '../public/casemesh.js';
import {caseParts} from '../public/sensorcase.js';
import {casePose,caseStarts,caseTimes,caseLength} from '../public/caseview.js';
import {sensorCaseGlb} from '../hardware/sensor-case.mjs';
import {groundCopy} from '../public/groundcopy.js';

const folder=new URL('../hardware/sensor-case/',import.meta.url),notes=readFileSync(new URL('README.md',folder),'utf8');
// Binary STL: three corners per triangle, in millimetres.
const read=name=>{
  const raw=readFileSync(new URL(name+'.stl',folder)),count=raw.readUInt32LE(80);
  assert.equal(raw.length,84+50*count,name);
  return Array.from({length:count},(_,i)=>[0,1,2].map(c=>[0,1,2].map(k=>raw.readFloatLE(84+50*i+12+12*c+4*k))));
};
const prints={base:1,lid:1,strap:2,ring:1,knob:3};

test('every printed part of the sensor case is a closed solid, stands on the bed and fits it',()=>{
  for(const name of Object.keys(prints)){
    const triangles=read(name),edges=new Map(),key=p=>p.map(v=>v.toFixed(4)).join();
    let volume=0;
    for(const [a,b,c] of triangles){
      for(const [p,q] of [[a,b],[b,c],[c,a]]){const k=key(p)+'|'+key(q);edges.set(k,(edges.get(k)??0)+1);}
      volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6;
    }
    for(const [k,n] of edges){const [p,q]=k.split('|');assert.ok(n===1&&edges.get(q+'|'+p)===1,`${name} has an open edge`);}
    assert.ok(volume>0,name);
    const all=triangles.flat(),size=[0,1,2].map(k=>{const v=all.map(p=>p[k]);return v.reduce((m,x)=>Math.max(m,x),-Infinity)-v.reduce((m,x)=>Math.min(m,x),Infinity);});
    assert.ok(Math.abs(all.reduce((m,p)=>Math.min(m,p[2]),Infinity))<1e-4,`${name} does not stand on the bed`);
    assert.ok(size[0]<=180&&size[1]<=180,name);
    assert.ok(notes.includes(`| [${name}.stl](${name}.stl) | ${prints[name]} | ${size.map(v=>v.toFixed(1)).join(' × ')} |`),`${name}: the notes give another size than ${size}`);
  }
});

test('the sensor case notes say that it is untested',()=>{
  assert.match(notes,/Never printed, built or tested/);assert.match(notes,/does not find groundwater/);
});

// The website draws the same parts with fewer facets.
const solidSize=triangles=>{
  const low=[Infinity,Infinity,Infinity],high=low.map(v=>-v);let volume=0;
  for(const [a,b,c] of triangles){
    for(const p of [a,b,c])p.forEach((v,k)=>{low[k]=Math.min(low[k],v);high[k]=Math.max(high[k],v);});
    volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6;
  }
  return {low,high,volume};
};
test('the website draws the same case as the print files',()=>{
  assert.deepEqual(Object.keys(caseMesh),Object.keys(prints));
  const names={base:'base',lid:'lid',strap:'strap 1',ring:'ring clamp',knob:'knob 1'},parts=caseParts();
  for(const name of Object.keys(prints)){
    const {data}=parts.find(p=>p.name===names[name]).solid,corner=i=>[data[i]*1000,-data[i+2]*1000,data[i+1]*1000];
    const web=solidSize(Array.from({length:data.length/36},(_,i)=>[0,12,24].map(k=>corner(36*i+k)))),print=solidSize(read(name));
    for(let k=0;k<3;k++){assert.ok(Math.abs(web.low[k]-print.low[k])<.25&&Math.abs(web.high[k]-print.high[k])<.25,`${name}: run web.py`);}
    assert.ok(Math.abs(web.volume/print.volume-1)<.02,`${name}: ${web.volume} against ${print.volume}`);
  }
});
test('the sensor case has every part in its list and the download is up to date',()=>{
  const parts=caseParts(),count=text=>parts.filter(p=>p.name.startsWith(text)).length;
  for(const [text,n] of [['strap',prints.strap],['ring clamp',1],['knob',prints.knob],['clamp screw',6],['lid screw',6],['foot bolt',3],['nut in foot',3],['nut under knob',3],['lock nut',3]])assert.equal(count(text),n,text);
  assert.equal(parts.filter(p=>p.group==='sensors').length,3);
  assert.ok(readFileSync(new URL('../docs/sensor-case.glb',import.meta.url)).equals(sensorCaseGlb()),'run node hardware/sensor-case.mjs');
});
test('the animation starts apart, ends assembled and level, and shows one direction at a time',()=>{
  const moving=Object.entries(casePose(0)).filter(([,v])=>v===1).map(([k])=>k);
  assert.equal(moving.length,3+3+3+1+6);
  const closed=casePose(caseStarts[3]-.01),level=casePose(caseStarts[4]-.01);
  for(const pose of [closed,level])for(const [key,v] of Object.entries(pose))assert.ok(Math.abs(v)<.01,key);
  const tilted=casePose(caseStarts[3]+1.1);assert.ok(tilted.roll>.99&&tilted.pitch>.99);
  [0,1,2].forEach(i=>{const pose=casePose(caseStarts[4]+2+i*2.2);assert.deepEqual([0,1,2].map(k=>Math.round(pose['axis'+k])),[0,1,2].map(k=>Number(k===i)));});
  assert.ok(Math.abs(caseTimes.reduce((a,b)=>a+b)-caseLength)<1e-9);
});
test('the page says in every language that the case is untested',()=>{
  const say=[/never been printed or tested/,/jamais été imprimé ni testé/,/لم تُطبع العلبة ولم تُختبر/];
  groundCopy.forEach((w,i)=>{assert.match(w.caseNote,say[i]);assert.match(w.caseNote,/17/);assert.equal(w.caseSteps.length,caseTimes.length);});
});
