// Convex rounded slabs and turned solids. Keep a separate named mesh per part.
function mesh(shape) {
  const positions=[], indices=[], F=shape.F;
  function vertex(s,x,y){
    const [a,b,c]=F.o.map((o,i)=>(o+s*F.a[i]+x*F.u[i]+y*F.v[i])/1000);
    positions.push(a,c,-b); // millimetres Z-up to metres Y-up
  }
  if(shape.kind==='prism'){
    const ring=shape.poly.slice(), n=ring.length;
    const area=ring.reduce((sum,[x,y],i)=>sum+x*ring[(i+1)%n][1]-y*ring[(i+1)%n][0],0);
    if(area<0)ring.reverse();
    for(const z of [shape.s0,shape.s1])for(const [x,y] of ring)vertex(z,x,y);
    for(let i=0;i<n;i++){
      const j=(i+1)%n;
      indices.push(i,j,j+n,i,j+n,i+n);
      if(i>0&&i<n-1)indices.push(0,j,i,n,i+n,j+n);
    }
  }else if(shape.kind==='body'){
    const n=48;
    let last;
    for(const [s,r] of shape.poly){
      const ring=[];
      for(let j=0;j<(r===0?1:n);j++){
        ring.push(positions.length/3);
        vertex(s,r*Math.cos(j*2*Math.PI/n),r*Math.sin(j*2*Math.PI/n));
      }
      if(last)for(let j=0;j<n;j++){
        const a=last[j%last.length],b=last[(j+1)%last.length],c=ring[(j+1)%ring.length],d=ring[j%ring.length];
        if(a!==b)indices.push(a,b,c);
        if(c!==d)indices.push(a,c,d);
      }
      last=ring;
    }
  }else throw Error(shape.kind);
  return {positions,indices};
}

// Flat graphics on the PCB, terminals and display share the SVG face origins.
function markings(art) {
  const layers=new Map();
  let base,top,layer=0;
  for(const m of art.matchAll(/data-(top|side)="([^"]+)"|<rect x="([^"]+)" y="([^"]+)" width="([^"]+)" height="([^"]+)" rx="([^"]+)" fill="([^"]+)"/g)){
    if(m[1]){base=m[2].split(',').map(Number);top=m[1]==='top';continue;}
    const [a,b,z]=base,[x,y,w,d,r]=m.slice(3,8).map(Number);
    const shape=layers.get(m[8])??{positions:[],indices:[]};
    layers.set(m[8],shape);
    const start=shape.positions.length/3, lift=0.018 + (++layer)*0.0008;
    for(let c=0;c<4;c++)for(let j=0;j<=3;j++){
      const t=(c+j/3)*Math.PI/2;
      const u=x+(c===0||c===3?w-r:r)+r*Math.cos(t);
      const v=y+(c<2?d-r:r)+r*Math.sin(t);
      const point=top?[a+u,z+lift,-b-v]:[a+u,z-v,-b-lift];
      shape.positions.push(...point.map(n=>n/1000));
    }
    for(let i=1;i<15;i++)shape.indices.push(start,start+i,start+i+1);
  }
  return layers;
}

export function glb(parts, colors) {
  const bin=[],materials=Object.values(colors).map(hex=>{
    const rgb=hex.match(/[a-f\d]{2}/gi).map(c=>Math.pow(parseInt(c,16)/255,2.2));
    return {pbrMetallicRoughness:{baseColorFactor:[...rgb,1],metallicFactor:0.16,roughnessFactor:0.64}};
  });
  const data={asset:{version:'2.0',generator:'Project ALMA · field recorder'},scene:0,
    scenes:[{nodes:[]}],nodes:[],meshes:[],materials,accessors:[],bufferViews:[],buffers:[]};
  let offset=0;
  function accessor(array,vertex){
    const bytes=Buffer.from(array.buffer),padding=(4-bytes.length%4)%4;
    const view=data.bufferViews.push({buffer:0,byteOffset:offset,byteLength:bytes.length,target:vertex?34962:34963})-1;
    bin.push(bytes,Buffer.alloc(padding));offset+=bytes.length+padding;
    const a={bufferView:view,componentType:vertex?5126:5123,count:array.length/(vertex?3:1),type:vertex?'VEC3':'SCALAR'};
    if(vertex){
      const grid=[0,1,2].map(k=>array.filter((_,i)=>i%3===k));
      a.min=grid.map(arr=>Math.min(...arr));a.max=grid.map(arr=>Math.max(...arr));
    }
    return data.accessors.push(a)-1;
  }
  for(const {name,shape,ink,art} of parts){
    const primitives=[[colors[ink],mesh(shape)], ...markings(art)].map(([color,{positions,indices}])=>({
      attributes:{POSITION:accessor(new Float32Array(positions),true)},
      indices:accessor(new Uint16Array(indices),false),material:Object.values(colors).indexOf(color)
    }));
    const index=data.meshes.push({name,primitives})-1;
    data.scenes[0].nodes.push(data.nodes.push({name,mesh:index})-1);
  }
  data.buffers.push({byteLength:offset});
  const json=Buffer.from(JSON.stringify(data)),n=Math.ceil(json.length/4)*4;
  const words=(...xs)=>Buffer.from(new Uint32Array(xs).buffer);
  return Buffer.concat([words(0x46546c67,2,28+n+offset,n,0x4e4f534a),json,Buffer.alloc(n-json.length,32),
    words(offset,0x004e4942),...bin]);
}
