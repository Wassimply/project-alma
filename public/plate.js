// A procedural wave study. The glyphs represent surface slope, not field data.
const vertex=`#version 300 es
precision highp float;
uniform float time;
uniform vec2 cursor;
out vec2 tex;
const float pi=3.14159265;
float heightAt(vec2 p) {
  float r=length(p-cursor);
  float a=sin(7.4*p.x+3.5*p.y-time*.66);
  float b=cos(5.*p.y-3.1*p.x-time*.37);
  float c=sin(13.*p.y+9.*p.x+time*.51);
  float d=cos(8.5*p.y-7.0*p.x-time*.52);
  return .19*a+.16*b+.048*c+.052*d+.082*sin(21.*r-time*1.5)*exp(-2.3*r);
}
void main(){
  vec2 corners[6]=vec2[6](vec2(0.,0.),vec2(1.,0.),vec2(0.,1.),vec2(0.,1.),vec2(1.,0.),vec2(1.,1.));
  vec2 corner=corners[gl_VertexID];
  float u=float(gl_InstanceID%99)/98.;
  float v=float(gl_InstanceID/99)/71.;
  vec2 p=2.*vec2(u,v)-1.;
  float h=heightAt(p);
  float slope=(heightAt(p+vec2(.007,.0))-h)/.007;
  vec2 pos=vec2(p.x*.77+p.y*.205,p.y*.434-p.x*.127+h*.944);
  float shade=clamp(.48+.28*slope+.46*h,0.,.999);
  float id=floor(shade*10.);
  tex=vec2((id+corner.x)/10.,corner.y);
  gl_Position=vec4(pos+(corner-.5)*vec2(.021,.044),0.,1.);
}`;
const fragment=`#version 300 es
precision highp float;
uniform sampler2D atlas;
in vec2 tex;
out vec4 color;
void main(){
  float ink=texture(atlas,tex).a;
  color=vec4(vec3(46.,58.,232.)/255.,ink);
}`;

export function mountPlate(root) {
  const canvas=root.querySelector('canvas'),print=root.querySelector('img');
  const [flow,map,toggle]=root.querySelectorAll('button');
  let handle=0,visible=true,flowing=false,paused=matchMedia('(prefers-reduced-motion: reduce)').matches;
  let elapsed=0,previous=0;
  const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});
  function fallback(){
    canvas.hidden=true;print.hidden=false;
    root.querySelector('.plate-controls').hidden=true;
    cancelAnimationFrame(handle);
  }
  if(!gl){fallback();return ()=>{};}
  const prog=gl.createProgram();
  for(const [type,source] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
    const shader=gl.createShader(type);
    gl.shaderSource(shader,source);gl.compileShader(shader);
    if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS)){fallback();return ()=>{};}
    gl.attachShader(prog,shader);gl.deleteShader(shader);
  }
  gl.linkProgram(prog);
  if(!gl.getProgramParameter(prog,gl.LINK_STATUS)){fallback();return ()=>{};}
  gl.useProgram(prog);
  const glyphs=document.createElement('canvas');
  glyphs.width=300;glyphs.height=42;
  const c=glyphs.getContext('2d');
  c.textAlign='center';c.textBaseline='middle';c.font='bold 32px "Geist Mono",monospace';
  const tex=gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D,tex);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
  function paintGlyphs(){
    c.clearRect(0,0,glyphs.width,glyphs.height);
    [...'.:;-~+x*#@'].forEach((char,i)=>c.fillText(char,i*30+15,20));
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,glyphs);
    gl.generateMipmap(gl.TEXTURE_2D);
  }
  paintGlyphs();
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
  gl.clearColor(1,1,1,1);
  const clock=gl.getUniformLocation(prog,'time'),cursor=gl.getUniformLocation(prog,'cursor');
  gl.uniform2f(cursor,.18,.1);
  const draw=()=>{
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform1f(clock,elapsed);
    gl.drawArraysInstanced(gl.TRIANGLES,0,6,99*72);
  };
  function animate(now){
    if(!visible||paused||!flowing)return;
    if(now-previous>=40){
      elapsed+=Math.min((now-previous)/1000,.08);previous=now;draw();
    }
    handle=requestAnimationFrame(animate);
  }
  function refresh(){
    cancelAnimationFrame(handle);
    print.hidden=flowing;canvas.hidden=!flowing;
    flow.setAttribute('aria-pressed',String(flowing));map.setAttribute('aria-pressed',String(!flowing));
    toggle.hidden=!flowing;
    toggle.textContent=paused?'▶':'Ⅱ';
    toggle.setAttribute('aria-label',paused?toggle.dataset.play:toggle.dataset.pause);
    draw();
    if(visible&&!paused&&flowing)handle=requestAnimationFrame(animate);
  }
  canvas.onpointermove=e=>{
    if(paused)return;
    const b=canvas.getBoundingClientRect();
    gl.uniform2f(cursor,(e.clientX-b.left)/b.width*2-1,1-2*(e.clientY-b.top)/b.height);
  };
  flow.onclick=()=>{flowing=true;refresh();};
  map.onclick=()=>{flowing=false;refresh();};
  toggle.onclick=()=>{paused=!paused;refresh();};
  canvas.addEventListener('webglcontextlost',()=>{flowing=false;watcher.disconnect();fallback();});
  const watcher=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;refresh();});
  watcher.observe(root);refresh();
  document.fonts.load('700 32px "Geist Mono"').then(()=>{
    if(root.isConnected && !gl.isContextLost()){paintGlyphs();draw();}
  }).catch(()=>{}); // Keep the initial atlas when local fonts are unavailable.
  return ()=>{watcher.disconnect();cancelAnimationFrame(handle);gl.deleteTexture(tex);gl.deleteProgram(prog);};
}
