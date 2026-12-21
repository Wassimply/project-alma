// The checked-in GLB has identity node transforms and indexed, uncompressed meshes.
// Keep the same model in the download and the viewer. No CDN or network on Pages.
function recorderMesh(bytes) {
  const view=new DataView(bytes);
  const size=view.getUint32(12,true);
  const data=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,size)));
  function read(index){
    const a=data.accessors[index],offset=28+size+data.bufferViews[a.bufferView].byteOffset;
    return a.type==='SCALAR'?new Uint16Array(bytes,offset,a.count):new Float32Array(bytes,offset,a.count*3);
  }
  const vertices=[];
  for(const mesh of data.meshes)for(const part of mesh.primitives){
    const p=read(part.attributes.POSITION),idx=read(part.indices);
    const [r,g,b]=data.materials[part.material].pbrMetallicRoughness.baseColorFactor;
    for(const i of idx)vertices.push(p[i*3]-.116,p[i*3+1]-.021,p[i*3+2]+.084,r,g,b);
  }
  return new Float32Array(vertices);
}

function orbitKit(canvas,bytes){
  const gl=canvas.getContext('webgl2',{antialias:true,alpha:true,preserveDrawingBuffer:true});
  if(!gl)throw Error('WebGL unavailable');
  const program=gl.createProgram();
  for(const [type,body] of [[gl.VERTEX_SHADER,`
    in vec3 position,ink;
    uniform vec3 rightAxis,upAxis,eye;
    uniform vec2 scale;
    out vec3 color,p;
    void main(){
      color=ink;
      p=vec3(dot(position,rightAxis),dot(position,upAxis),dot(position,eye));
      gl_Position=vec4(p.xy*scale,-p.z*4.,1.);
    }`],[gl.FRAGMENT_SHADER,`
    in vec3 color,p;
    out vec4 pixel;
    void main(){
      vec3 n=normalize(cross(dFdx(p),dFdy(p)));
      float d=max(dot(n,normalize(vec3(-.34,.68,.83))),0.);
      float light=.50+.52*d;
      pixel=vec4(pow(color*light,vec3(1./2.2)),1.);
    }`]]){
    const shader=gl.createShader(type);
    gl.shaderSource(shader,'#version 300 es\nprecision highp float;\n'+body);
    gl.compileShader(shader);
    gl.attachShader(program,shader);
    gl.deleteShader(shader);
  }
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error('Renderer unavailable');
  gl.useProgram(program);
  const vertices=recorderMesh(bytes),buffer=gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.STATIC_DRAW);
  ['position','ink'].forEach((name,i)=>{
    const slot=gl.getAttribLocation(program,name);
    gl.enableVertexAttribArray(slot);gl.vertexAttribPointer(slot,3,gl.FLOAT,false,24,12*i);
  });
  const uniform=name=>gl.getUniformLocation(program,name);
  const right=uniform('rightAxis'),up=uniform('upAxis'),eye=uniform('eye'),scale=uniform('scale');
  gl.enable(gl.DEPTH_TEST);
  let alpha=1.03,beta=.68,yaw=alpha,pitch=beta,drag,last=0,frame=0,visible=true;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  function draw(now){
    frame=0;
    if(!visible||canvas.hidden)return;
    const mix=reduced.matches?1:1-Math.exp(-Math.min(50,now-last)/55);
    last=now;
    alpha+=mix*(yaw-alpha);beta+=mix*(pitch-beta);
    const a=Math.sin(alpha),b=Math.cos(alpha),s=Math.sin(beta),c=Math.cos(beta);
    gl.uniform3f(right,a,0,b);
    gl.uniform3f(up,-s*b,c,s*a);
    gl.uniform3f(eye,c*b,s,-c*a);
    const k=Math.min(6.38,canvas.height/canvas.width/(.135*Math.abs(s)+.026*c+.007));
    gl.uniform2f(scale,k,k*canvas.width/canvas.height);
    gl.viewport(0,0,canvas.width,canvas.height);
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLES,0,vertices.length/6);
    if(Math.abs(yaw-alpha)+Math.abs(pitch-beta)>.0001)request();
  }
  function request(){if(!frame&&visible)frame=requestAnimationFrame(draw);}
  function move(dx,dy){yaw+=dx;pitch=Math.min(1.54,Math.max(-1.54,pitch+dy));request();}
  canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId);};
  canvas.onpointermove=e=>{
    if(!drag)return;
    move((e.clientX-drag[0])*.012,(e.clientY-drag[1])*.012);
    drag=[e.clientX,e.clientY];
  };
  canvas.onlostpointercapture=canvas.onpointercancel=canvas.onpointerup=()=>{drag=null;};
  canvas.onkeydown=e=>{
    const d={ArrowLeft:[-.21,0],ArrowRight:[.21,0],ArrowUp:[0,.14],ArrowDown:[0,-.14]}[e.key];
    if(d){e.preventDefault();move(...d);}
  };
  const observer=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;if(visible)request();});
  observer.observe(canvas);
  request();
  return {reset(){yaw=1.03;pitch=.68;request();},stop(){
    observer.disconnect();cancelAnimationFrame(frame);gl.deleteBuffer(buffer);gl.deleteProgram(program);
  }};
}

export function mountRecorder(root,asset,words,showModel=false){
  const canvas=root.querySelector('canvas'),image=root.querySelector('img');
  const switcher=root.querySelector('#orbit'),reset=root.querySelector('#reset-kit');
  const duration=root.querySelector('input'),output=root.querySelector('output');
  let orbit;
  duration.oninput=()=>{
    const samples=Number(duration.value)*2000;
    output.textContent=duration.value+' s  ·  '+samples.toLocaleString(document.documentElement.lang)+' '+words.samples+'  ·  '+samples*3/1000+' kB';
  };
  duration.oninput();
  async function setOrbit(enable){
    if(enable&&!orbit){
      switcher.disabled=true;
      try{
        const bytes=asset?Uint8Array.from(atob(asset.split(',')[1]),ch=>ch.charCodeAt(0)).buffer:
          await fetch('recorder.glb').then(r=>r.arrayBuffer());
        if(!root.isConnected)return;
        orbit=orbitKit(canvas,bytes);
      }catch{
        switcher.textContent=words.fallback;
        return;
      }
      switcher.disabled=false;
    }
    canvas.hidden=reset.hidden=!enable;image.hidden=enable;
    switcher.setAttribute('aria-pressed',String(enable));
    switcher.textContent=enable?words.diagram:words.rotate;
    root.querySelector('#orbit-hint').textContent=enable?words.drag:words.illustration;
    if(enable){orbit.reset();canvas.focus({preventScroll:true});}
  }
  switcher.onclick=()=>setOrbit(canvas.hidden);
  reset.onclick=()=>orbit?.reset();
  if(showModel)setOrbit(true);
  return ()=>orbit?.stop();
}
