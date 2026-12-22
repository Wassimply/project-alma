import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {vertexSize} from '../public/solids.js';
import {fieldKitParts,fieldKitAnchors,fieldKitRise,fieldKitSize,fieldKitOpen,fieldSheetWords} from '../public/fieldkit.js';
import {fieldKitGlb} from '../hardware/field-kit.mjs';
import {exactLinear,solidsGlb} from '../hardware/solids-glb.mjs';

const parts=fieldKitParts(),groups=['hub','battery','seismic','receiver','phone'],named=name=>parts.find(p=>p.name===name);
const place=(m,x,y,z)=>[0,1,2].map(k=>m[k]*x+m[4+k]*y+m[8+k]*z+m[12+k]);
const join=boxes=>boxes.reduce((a,b)=>({low:a.low.map((v,k)=>Math.min(v,b.low[k])),high:a.high.map((v,k)=>Math.max(v,b.high[k]))}));
const bounds=part=>{
  const low=[Infinity,Infinity,Infinity],high=[-Infinity,-Infinity,-Infinity],{data}=part.solid;
  for(let i=0;i<data.length;i+=vertexSize)place(part.frame,data[i],data[i+1],data[i+2]).forEach((v,k)=>{low[k]=Math.min(low[k],v);high[k]=Math.max(high[k],v);});
  return {low,high};
};
// The separate surfaces of a part, as lists of triangles in the scene.
const pieces=name=>{
  const {solid:{data},frame}=named(name),seen=new Map(),up=[],find=k=>{while(up[k]!==k)k=up[k];return k;},triangles=[],keys=[];
  for(let i=0;i<data.length;i+=3*vertexSize){
    const corners=[0,1,2].map(k=>place(frame,...data.slice(i+k*vertexSize,i+k*vertexSize+3)));
    const ids=corners.map(p=>{const key=p.map(v=>Math.round(v*1e7)).join();if(!seen.has(key)){seen.set(key,up.length);up.push(up.length);}return seen.get(key);});
    up[find(ids[0])]=find(ids[1]);up[find(ids[1])]=find(ids[2]);triangles.push(corners);keys.push(ids[0]);
  }
  const groups=new Map();triangles.forEach((t,i)=>{const k=find(keys[i]);groups.set(k,[...(groups.get(k)??[]),t]);});
  return [...groups.values()];
};
// A tube closes with two round caps, so the middle of each cap is an end of the wire.
const wireEnds=(piece,sides)=>[piece.at(-2*sides)[0],piece.at(-1)[0]];
const reaches=(p,piece,by=.0005)=>[0,1,2].every(k=>{const v=piece.flat().map(q=>q[k]);return p[k]>=Math.min(...v)-by&&p[k]<=Math.max(...v)+by;});
const boxes=new Map(parts.map(p=>[p.name,bounds(p)])),close=(a,b,by,note)=>assert.ok(Math.abs(a-b)<=by,`${note}: ${a} is not ${b}`);

test('the proposed field kit has uniquely named parts in five groups and no transmitter',()=>{
  assert.equal(new Set(parts.map(p=>p.name)).size,parts.length);
  assert.deepEqual([...new Set(parts.map(p=>p.group))].sort(),[...groups].sort());
  for(const p of parts){
    assert.equal(p.frame.length,16,p.name);assert.ok(p.frame.every(Number.isFinite),p.name);
    assert.ok(p.lift>=0&&Number.isFinite(p.apart),p.name);
    assert.doesNotMatch(p.name,/transmit|high.voltage|current source/i);
  }
  for(const way of ['east','north','vertical'])assert.ok(named(`geophone element, ${way}`));
  for(const i of [1,2,3,4])assert.ok(named('electrode '+i));
  assert.equal(parts.filter(p=>/^levelling foot/.test(p.name)).length,3);
  assert.equal(parts.filter(p=>/^cable reel/.test(p.name)).length,2);
});

test('field kit geometry is finite, with unit normals, and under the triangle limit',()=>{
  let triangles=0;
  for(const {name,solid} of parts){
    const {data}=solid;
    assert.ok(data.length>0&&data.length%(3*vertexSize)===0,name);
    assert.ok(data.every(Number.isFinite),name);
    for(let i=0;i<data.length;i+=vertexSize)assert.ok(Math.abs(Math.hypot(data[i+3],data[i+4],data[i+5])-1)<.01,name);
    triangles+=data.length/(3*vertexSize);
  }
  assert.ok(triangles<120000,`${triangles} triangles`);
});

test('the field kit stands on the ground at its stated size',()=>{
  const {low,high}=join([...boxes.values()]);
  close(low[1],0,.0005,'ground');
  close(high[0]-low[0],fieldKitSize.width,.001,'width');close(high[2]-low[2],fieldKitSize.depth,.001,'depth');close(high[1],fieldKitSize.height,.001,'height');
  assert.ok(fieldKitSize.width<=1.1&&fieldKitSize.depth<=.7);
  const size=name=>{const {low,high}=boxes.get(name);return high.map((v,k)=>v-low[k]);};
  close(size('hub computer')[0],.065,.004,'Raspberry Pi Zero 2 W length');close(size('hub computer')[2],.030,.004,'Raspberry Pi Zero 2 W width');
  close(size('electrode 1')[0],.4,.002,'electrode length');
});

test('field kit cases stand apart, closed lids clear what is under them, and cables reach their plugs',()=>{
  const cases=['hub case','battery case','seismic case','receiver case','cable reel 1','cable reel 2','electrode rack','phone stand'];
  cases.forEach((a,i)=>cases.slice(i+1).forEach(b=>{
    const p=boxes.get(a),q=boxes.get(b);
    assert.ok([0,2].some(k=>p.high[k]<q.low[k]||q.high[k]<p.low[k]),`${a} overlaps ${b}`);
  }));
  const under={'hub lid':['hub computer','hub sampler','hub GPS receiver','hub supply','hub wiring'],'battery lid':['battery frame','battery cell 1','battery cell 4'],'seismic lid':['element plate','geophone element, vertical'],'receiver lid':['receiver board']};
  for(const [lid,list] of Object.entries(under))for(const name of list){
    assert.ok(boxes.get(name).high[1]<=boxes.get(lid).low[1],`${name} touches ${lid}`);
    assert.ok(boxes.get(name).high[1]+named(name).lift<=boxes.get(lid).low[1]+named(lid).lift,`${name} meets ${lid} when open`);
  }
  for(const [cable,...plugs] of [['battery cable','hub plug, power','battery plug'],['seismic cable','hub plug, module 1','seismic plug'],['receiver cable','hub plug, module 2','receiver plug']])for(const plug of plugs){
    const a=boxes.get(cable),b=boxes.get(plug);
    assert.ok([0,1,2].every(k=>a.low[k]<=b.high[k]&&b.low[k]<=a.high[k]),`${cable} misses ${plug}`);
  }
});

test('every wire inside the field kit ends on the parts it joins, and no two hub wires touch',()=>{
  const leads=pieces('hub wiring'),joins=[...Array(6).fill(['hub sampler','hub computer']),...Array(2).fill(['hub supply','hub computer']),['hub GPS receiver','hub sampler']];
  assert.equal(leads.length,joins.length);
  leads.forEach((lead,i)=>wireEnds(lead,5).forEach((end,k)=>assert.ok(pieces(joins[i][k]).some(piece=>reaches(end,piece)),`hub wire ${i+1} misses ${joins[i][k]}`)));
  leads.forEach((a,i)=>leads.slice(i+1).forEach((b,k)=>{
    const gap=Math.min(...a.flat().map(p=>Math.min(...b.flat().map(q=>Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2])))));
    assert.ok(gap>.0002,`hub wires ${i+1} and ${i+k+2} touch`);
  }));
  // The two gold terminals are the only parts of an element smaller than 2.6 mm.
  const ends=pieces('element plate').filter(piece=>piece.length>200).flatMap(piece=>wireEnds(piece,6));
  for(const way of ['east','north','vertical']){
    const pins=pieces(`geophone element, ${way}`).filter(piece=>[0,1,2].every(k=>{const v=piece.flat().map(p=>p[k]);return Math.max(...v)-Math.min(...v)<.0026;}));
    assert.equal(pins.length,2);assert.ok(pins.some(pin=>ends.some(end=>reaches(end,pin))),`no wire reaches the ${way} element`);
  }
});

test('the field kit phone rests on its stand: on the base, against the support and behind the lip',()=>{
  const {frame}=named('phone'),[base,lip,support]=pieces('phone stand').map(piece=>piece.flat());
  const local=p=>[0,1,2].map(k=>[0,1,2].reduce((sum,r)=>sum+frame[k*4+r]*(p[r]-frame[12+r]),0)),long=.1495;
  close(boxes.get('phone').low[1],Math.max(...base.map(p=>p[1])),.0002,'phone on the base');
  close(Math.max(...support.map(p=>local(p)[1])),0,.0002,'phone against the support');
  assert.ok(lip.every(p=>{const [,y,z]=local(p);return y>=.0080||z>=long/2;}),'the lip cuts into the phone');
});

test('field kit labels point at their own parts and rise with them',()=>{
  const keys=['hub','pi','sampler','gps','battery','seismic','elements','receiver','electrodes','phone'];
  assert.deepEqual(Object.keys(fieldKitAnchors),keys);assert.deepEqual(Object.keys(fieldKitRise),keys);
  const target={hub:['hub lid'],pi:['hub computer'],sampler:['hub sampler'],gps:['hub GPS antenna'],battery:['battery lid'],seismic:['seismic lid'],elements:['geophone element, east'],receiver:['receiver lid'],electrodes:['electrode 1','electrode 2','electrode 3','electrode 4'],phone:['phone']};
  for(const key of keys){
    const {low,high}=join(target[key].map(name=>boxes.get(name))),at=fieldKitAnchors[key];
    assert.equal(at.length,3);assert.ok(at.every((v,k)=>v>=low[k]-.012&&v<=high[k]+.012),key);
    assert.equal(fieldKitRise[key],named(target[key][0]).lift,key);
  }
  assert.ok(Object.values(fieldKitOpen).every(v=>v>0));
  assert.match(fieldSheetWords.note,/No readings/);
});

test('the checked-in field kit GLB is valid glTF 2.0 and matches its generator byte for byte',()=>{
  const model=readFileSync(new URL('../docs/field-kit.glb',import.meta.url));
  assert.ok(model.equals(fieldKitGlb()),'run node hardware/field-kit.mjs');
  assert.ok(model.length<1.2e6,`${model.length} bytes`);
  assert.equal(model.toString('ascii',0,4),'glTF');assert.equal(model.readUInt32LE(4),2);assert.equal(model.readUInt32LE(8),model.length);
  const length=model.readUInt32LE(12),start=28+length;
  assert.equal(model.toString('ascii',16,20),'JSON');assert.equal(length%4,0);
  const doc=JSON.parse(model.toString('utf8',20,20+length));
  assert.equal(model.readUInt32LE(20+length),model.length-start);assert.equal(model.length-start,doc.buffers[0].byteLength);
  assert.equal(doc.extensionsRequired,undefined);
  const read=(at,k)=>{
    const a=doc.accessors[at],v=doc.bufferViews[a.bufferView],width={SCALAR:1,VEC3:3}[a.type],bytes={5123:2,5125:4,5126:4}[a.componentType],from=start+v.byteOffset+a.byteOffset;
    assert.ok(a.byteOffset+a.count*width*bytes<=v.byteLength);
    const o=from+k*bytes;return a.componentType===5126?model.readFloatLE(o):bytes===2?model.readUInt16LE(o):model.readUInt32LE(o);
  };
  for(const mesh of doc.meshes)for(const {attributes,indices,material} of mesh.primitives){
    assert.ok(doc.materials[material]);
    const points=doc.accessors[attributes.POSITION],index=doc.accessors[indices];
    assert.equal(index.count%3,0);assert.equal(doc.accessors[attributes.NORMAL].count,points.count);
    for(let k=0;k<index.count;k++)assert.ok(read(indices,k)<points.count);
    for(let k=0;k<points.count*3;k++){
      const v=read(attributes.POSITION,k);
      assert.ok(v>=points.min[k%3]-1e-5&&v<=points.max[k%3]+1e-5);assert.ok(Number.isFinite(read(attributes.NORMAL,k)));
    }
  }
  const names=doc.nodes.filter(n=>n.mesh!==undefined).map(n=>n.name);
  assert.deepEqual([...names].sort(),[...parts.map(p=>p.name),'phone field sheet'].sort());
  assert.deepEqual(doc.nodes[0].children.map(i=>doc.nodes[i].name).sort(),[...groups].sort());
  assert.match(doc.nodes[0].extras.note,/Unbuilt and untested/);
  assert.equal(doc.animations[0].channels.length,parts.filter(p=>p.lift).length);
  // Shapes drawn on top of each other on the field sheet stay on separate levels.
  const sheet=doc.meshes.find(m=>m.name==='phone field sheet').primitives,levels=color=>{
    const {attributes,indices}=sheet.find(p=>doc.materials[p.material].name.startsWith(color));
    return Array.from({length:doc.accessors[indices].count},(_,k)=>read(attributes.POSITION,read(indices,k)*3+1));
  };
  assert.ok(Math.min(...levels('#ffffff'))-Math.min(...levels('#c3c9d3'))>5e-5,'the empty tick box');
  assert.ok(Math.max(...levels('#c3c9d3'))-Math.max(...levels('#eef0f4'))>5e-5,'the site code line');
  // The cobalt accent keeps its colour: #2e3ae8 in linear light.
  const cobalt=doc.materials.find(m=>m.name.startsWith('#2e3ae8')).pbrMetallicRoughness.baseColorFactor;
  [.02732,.04231,.80695].forEach((v,k)=>close(cobalt[k],v,.0005,'cobalt'));
});

test('the GLB writer uses exact colours and 32-bit indices only when a mesh needs them',()=>{
  close(exactLinear(0),0,0,'black');close(exactLinear(1),1,0,'white');
  const mesh=count=>{const data=[];for(let i=0;i<count;i++)for(const [x,z] of [[0,0],[0,1],[1,0]])data.push(i+x*.5,0,z*.5,0,1,0,1,1,1,.5,0,0);return {data};};
  const kind=count=>{
    const bytes=solidsGlb([{name:'sheet',group:'test',solid:mesh(count),frame:[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]}]),doc=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
    return doc.accessors[doc.meshes[0].primitives[0].indices].componentType;
  };
  assert.equal(kind(10),5123);assert.equal(kind(22000),5125);
});
