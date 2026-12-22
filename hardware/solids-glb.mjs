// Named Solids to GLB 2.0 bytes. No libraries, and the same input always gives the same bytes.
// Each part becomes one node with one mesh. Parts that share a Solid share the mesh. Each ink becomes one material.
import {surfaceKind,vertexSize} from '../public/solids.js';

const grid=1e5; // corners closer than 0.01 mm are the same corner
const words=(...list)=>Buffer.from(new Uint32Array(list).buffer);
const padded=(bytes,fill=0)=>Buffer.concat([bytes,Buffer.alloc((4-bytes.length%4)%4,fill)]);
const tidy=(value,places)=>{const k=10**places,v=Math.round(value*k)/k;return v===0?0:v;};

// Inks hold a simple 2.2 power. glTF asks for the exact sRGB curve, so go back to the 8-bit colour first.
export function exactLinear(value){
  const c=Math.round(255*value**(1/2.2))/255;
  return tidy(c<=.04045?c/12.92:((c+.055)/1.055)**2.4,5);
}
const hexOf=ink=>'#'+ink.slice(0,3).map(v=>Math.round(255*v**(1/2.2)).toString(16).padStart(2,'0')).join('');

// One list of welded corners for the mesh, and one list of triangles per ink.
function weld(solid,screen){
  const {data}=solid,corners=new Map(),positions=[],normals=[],inks=new Map(),stride=3*vertexSize;
  for(let i=0;i<data.length;i+=stride){
    const corner=[0,1,2].map(k=>data.slice(i+k*vertexSize,i+(k+1)*vertexSize)),display=corner[0][11]===surfaceKind.screen;
    const p=corner.map(v=>v.slice(0,3).map(x=>Math.round(x*grid))),n=corner.map(v=>v.slice(3,6));
    const [u,v]=[1,2].map(k=>p[k].map((x,j)=>x-p[0][j])),face=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
    if(!face[0]&&!face[1]&&!face[2])continue;
    // Wind every triangle so that its front is the side its normals point to.
    const facing=face.reduce((sum,x,j)=>sum+x*(n[0][j]+n[1][j]+n[2][j]),0),order=facing<0?[0,2,1]:[0,1,2];
    const ink=display?screen:corner[0].slice(6,11),key=ink.map(x=>tidy(x,6)).join();
    if(!inks.has(key))inks.set(key,{ink,triangles:[]});
    for(const k of order){
      const m=n[k].map(x=>Math.round(x*100)),id=p[k].join()+'/'+m.join();
      if(!corners.has(id)){
        const size=Math.hypot(...m)||1;
        corners.set(id,corners.size);positions.push(...p[k].map(x=>x/grid));normals.push(...m.map(x=>tidy(x/size,6)));
      }
      inks.get(key).triangles.push(corners.get(id));
    }
  }
  return {positions,normals,inks:[...inks.values()]};
}

// Split a frame into move, turn and size, because glTF animates those and not whole matrices.
function split(m){
  const size=Math.hypot(m[0],m[1],m[2]),r=[0,1,2].map(row=>[0,1,2].map(col=>m[col*4+row]/size));
  const w=Math.sqrt(Math.max(0,1+r[0][0]+r[1][1]+r[2][2]))/2;
  let q;
  if(w>1e-4)q=[(r[2][1]-r[1][2])/(4*w),(r[0][2]-r[2][0])/(4*w),(r[1][0]-r[0][1])/(4*w),w];
  else{const [x,y,z]=[0,1,2].map(i=>Math.sqrt(Math.max(0,(1+r[i][i])/2)));q=[x,r[0][1]<0?-y:y,r[0][2]<0?-z:z,0];}
  const length=Math.hypot(...q);
  return {translation:[m[12],m[13],m[14]].map(v=>tidy(v,6)),rotation:q.map(v=>tidy(v/length,7)),size:tidy(size,6)};
}

// parts: [{name, group, solid, frame, lift}]. A part with a lift moves in one clip that opens and closes the kit.
export function solidsGlb(parts,{title='Kit',note,screen=[1,1,1,.3,0],clip='Open'}={}){
  const doc={asset:{version:'2.0',generator:'Project ALMA solids-glb'},scene:0,scenes:[{name:title,nodes:[0]}],nodes:[{name:title,children:[]}],meshes:[],materials:[],accessors:[],bufferViews:[],buffers:[]};
  if(note)doc.nodes[0].extras={note};
  const stores={points:[],normals:[],small:[],large:[],keys:[]},sizes={points:0,normals:0,small:0,large:0,keys:0},waiting=[];
  // Limits are written as short decimals. glTF reads them with the accuracy of the stored numbers.
  const push=(store,array,accessor)=>{
    const bytes=padded(Buffer.from(array.buffer,array.byteOffset,array.byteLength));
    waiting.push([doc.accessors.length,store]);doc.accessors.push({bufferView:0,byteOffset:sizes[store],...accessor});
    stores[store].push(bytes);sizes[store]+=bytes.length;return doc.accessors.length-1;
  };
  const range=(array,width)=>({min:Array.from({length:width},(_,k)=>array.reduce((m,v,i)=>i%width===k?Math.min(m,v):m,Infinity)).map(v=>tidy(v,6)),max:Array.from({length:width},(_,k)=>array.reduce((m,v,i)=>i%width===k?Math.max(m,v):m,-Infinity)).map(v=>tidy(v,6))});
  const materials=new Map(),meshes=new Map(),groups=new Map();
  const materialOf=ink=>{
    const [rough,metal]=[tidy(ink[3],3),tidy(ink[4],3)],name=`${hexOf(ink)} rough ${rough}${metal?` metal ${metal}`:''}`;
    if(!materials.has(name))materials.set(name,doc.materials.push({name,doubleSided:true,pbrMetallicRoughness:{baseColorFactor:[...ink.slice(0,3).map(exactLinear),1],metallicFactor:metal,roughnessFactor:rough}})-1);
    return materials.get(name);
  };
  const meshOf=(solid,name)=>{
    if(!meshes.has(solid)){
      const {positions,normals,inks}=weld(solid,screen),points=new Float32Array(positions),count=points.length/3,big=count>65535;
      const attributes={POSITION:push('points',points,{componentType:5126,count,type:'VEC3',...range(points,3)}),NORMAL:push('normals',new Float32Array(normals),{componentType:5126,count,type:'VEC3'})};
      meshes.set(solid,doc.meshes.push({name,primitives:inks.map(({ink,triangles})=>({
        attributes,indices:push(big?'large':'small',big?new Uint32Array(triangles):new Uint16Array(triangles),{componentType:big?5125:5123,count:triangles.length,type:'SCALAR'}),material:materialOf(ink)
      }))})-1);
    }
    return meshes.get(solid);
  };
  const moving=[];
  for(const {name,group,solid,frame,lift=0} of parts){
    if(!groups.has(group)){const at=doc.nodes.push({name:group,children:[]})-1;groups.set(group,at);doc.nodes[0].children.push(at);}
    const {translation,rotation,size}=split(frame),node={name,mesh:meshOf(solid,name)};
    if(translation.some(Boolean)||lift)node.translation=translation;
    if(rotation[3]<1)node.rotation=rotation;
    if(size!==1)node.scale=[size,size,size];
    const at=doc.nodes.push(node)-1;doc.nodes[groups.get(group)].children.push(at);
    if(lift)moving.push([at,translation,lift]);
  }
  if(moving.length){
    const times=new Float32Array([0,.6,1.8,4.8,6]),input=push('keys',times,{componentType:5126,count:times.length,type:'SCALAR',...range(times,1)}),lifts=new Map();
    doc.animations=[{name:clip,channels:[],samplers:[]}];
    for(const [node,[x,y,z],lift] of moving){
      const key=[x,y,z,lift].join();
      if(!lifts.has(key)){
        const output=new Float32Array([0,0,1,1,0].flatMap(k=>[x,y+k*lift,z]));
        lifts.set(key,doc.animations[0].samplers.push({input,output:push('keys',output,{componentType:5126,count:times.length,type:'VEC3'}),interpolation:'LINEAR'})-1);
      }
      doc.animations[0].channels.push({sampler:lifts.get(key),target:{node,path:'translation'}});
    }
  }
  const views={};let offset=0;
  for(const [store,view] of Object.entries({points:{target:34962,byteStride:12},normals:{target:34962,byteStride:12},small:{target:34963},large:{target:34963},keys:{}})){
    if(!sizes[store])continue;
    views[store]=doc.bufferViews.push({buffer:0,byteOffset:offset,byteLength:sizes[store],...view})-1;offset+=sizes[store];
  }
  for(const [at,store] of waiting)doc.accessors[at].bufferView=views[store];
  doc.buffers.push({byteLength:offset});
  const json=padded(Buffer.from(JSON.stringify(doc)),32);
  return Buffer.concat([words(0x46546c67,2,28+json.length+offset,json.length,0x4e4f534a),json,words(offset,0x004e4942),...Object.values(stores).flat()]);
}
