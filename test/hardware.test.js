import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { pipes } from '../lib/pipes.js';

const read = name=>readFileSync(new URL('../docs/'+name,import.meta.url));
const model = read('recorder.glb'), html = read('index.html').toString();

test('GLB 2.0 has one valid indexed mesh per audited kit part',()=>{
  assert.equal(model.toString('ascii',0,4),'glTF');
  assert.equal(model.readUInt32LE(4),2);
  assert.equal(model.readUInt32LE(8),model.length);
  const len=model.readUInt32LE(12);
  const gltf=JSON.parse(model.toString('utf8',20,20+len));
  const start=28+len;
  assert.equal(model.length-start,gltf.buffers[0].byteLength);
  assert.equal(gltf.nodes.length,70);
  assert.equal(gltf.nodes.length,gltf.meshes.length);
  assert.equal(new Set(gltf.nodes.map(n=>n.name)).size,70);
  assert.deepEqual([...new Set(gltf.nodes.map(n=>n.name.split('.')[0]))].sort(),['adc','phone','pi','probe','tray']);
  for(const m of gltf.meshes)for(const p of m.primitives){
    assert.ok(gltf.materials[p.material]);
    const pos=gltf.accessors[p.attributes.POSITION],index=gltf.accessors[p.indices];
    assert.equal(index.count%3,0);
    const points=gltf.bufferViews[pos.bufferView],triangles=gltf.bufferViews[index.bufferView];
    assert.equal(points.byteLength,pos.count*12);
    assert.equal(triangles.byteLength,index.count*2);
    for(let j=0;j<index.count;j++)assert.ok(model.readUInt16LE(start+triangles.byteOffset+2*j)<pos.count);
    for(let j=0;j<pos.count*3;j++)assert.ok(Number.isFinite(model.readFloatLE(start+points.byteOffset+4*j)));
  }
});

test('standalone page bundles the checked-in model, drawing and lab results',()=>{
  const svg=read('recorder.svg');
  assert.equal((svg.toString().match(/data-assembly=/g)||[]).length,70);
  assert.ok(html.includes(model.toString('base64')));
  assert.ok(html.includes(svg.toString('base64')));
  assert.ok(html.includes(JSON.stringify(pipes)));
  const overview=html.split('function overview()')[1].split('function startMap()')[0];
  assert.ok(overview.includes('href="#recorder-3d"'));
  assert.ok(overview.indexOf('href="#recorder-3d"')<overview.indexOf('id="map"'));
  assert.ok(html.includes('03_pipe_transfer.ipynb'));
  assert.deepEqual(pipes.tests.map(r=>r.false_alarms),[1,7,8]);
});
