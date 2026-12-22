import {mat,vertexSize} from './solids.js';
// WebGL2 renderer: one key light with soft shadows, a sky occlusion pass, and a studio environment. No libraries.
const vertexCode=`#version 300 es
precision highp float;
layout(location=0) in vec3 position;layout(location=1) in vec3 normal;layout(location=2) in vec3 ink;layout(location=3) in vec3 surface;
uniform mat4 model,camera,sunView,skyView;
uniform float time,sway;
out vec3 p,n,color;out vec4 inSun,inSky;out vec3 local;flat out vec3 mat;
void main(){
  vec4 w=model*vec4(position,1.);
  if(surface.z==3.)w.xz+=sway*.012*w.y*vec2(sin(time*1.3+w.x*4.),cos(time*1.1+w.z*5.));
  p=w.xyz;local=position;n=normalize(mat3(model)*normal);color=ink;mat=surface;
  inSun=sunView*w;inSky=skyView*w;
  gl_Position=camera*w;
}`;
const pixelCode=`#version 300 es
precision highp float;precision highp sampler2DShadow;
in vec3 p,n,color;in vec4 inSun,inSky;in vec3 local;flat in vec3 mat;
uniform sampler2DShadow sunMap,skyMap;uniform sampler2D screen;
uniform vec3 eye,sun,leak,fitting;uniform vec4 tint;
uniform float time,reach,floorY,alpha,wet,leakWave,fitWave,pumpWave,pressure,flowing,reveal;
out vec4 pixel;
float hash(vec3 q){q=fract(q*.3183099+.1);q*=17.;return fract(q.x*q.y*q.z*(q.x+q.y+q.z));}
float noise(vec3 q){vec3 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);
  return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);}
float grain(vec3 q){return .5*noise(q)+.25*noise(q*2.1+3.)+.16*noise(q*4.3+7.)+.09*noise(q*9.1);}
float lookup(sampler2DShadow map,vec4 at,float spread,float bias){
  vec3 q=at.xyz/at.w*.5+.5;
  if(any(lessThan(q,vec3(0.)))||any(greaterThan(q,vec3(1.))))return 1.;
  float turn=hash(vec3(gl_FragCoord.xy,1.))*6.283,sum=0.;
  for(int i=0;i<16;i++){float a=float(i)*2.399+turn,r=sqrt((float(i)+.5)/16.)*spread;
    sum+=texture(map,vec3(q.xy+r*vec2(cos(a),sin(a)),q.z-bias));}
  return sum/16.;
}
vec3 studio(vec3 d,float rough){
  vec3 c=mix(vec3(.50,.49,.47),vec3(.93,.96,1.),smoothstep(-.5,.75,d.y));
  float soft=mix(.03,.5,rough);
  float box=smoothstep(.62-soft,.62+soft,dot(d,normalize(vec3(-.45,.72,.55))))+.55*smoothstep(.8-soft,.8+soft,dot(d,normalize(vec3(.85,.35,.2))));
  return c*.72+box*mix(1.5,.3,rough);
}
// Everything right of the front is still a cobalt engraving. Line weight follows the lit tone underneath.
vec3 engrave(vec3 c,vec3 N){
  float front=p.x+.09*sin(p.y*8.+p.z*3.)+.10*(noise(p*6.)-.5)-reveal;
  float tone=dot(c,vec3(.30,.59,.11));
  float f=(p.y+p.x*.30+p.z*.55+.022*noise(p*11.))*54.,w=fwidth(f);
  float width=clamp(.96-tone*1.32,.0,.80),d=abs(fract(f)-.5)*2.;
  float line=mix(1.-smoothstep(width-w,width+w,d),width,clamp(w*1.6-.5,0.,1.))*step(.001,width);
  float edge=smoothstep(.55,1.1,length(fwidth(N)));
  vec3 cobalt=vec3(.180,.227,.910),drawn=mix(vec3(1.),cobalt,max(line,edge*.75));
  vec3 mixed=mix(c,drawn,smoothstep(-.05,.05,front));
  return mix(mixed,cobalt,.85*exp(-front*front*260.));
}
float ring(vec2 q,float tight,float speed){float d=length(q);return smoothstep(.15,.95,sin(d*tight-time*speed))*exp(-d*1.55)*smoothstep(.03,.09,d);}
void main(){
  if(p.y<floorY-.0005&&mat.z!=4.)discard;
  vec3 N=normalize(n),V=normalize(eye-p),base=color;float rough=mat.x,metal=mat.y,glow=0.;vec3 emit=vec3(0.);
  if(dot(N,V)<0.)N=-N;
  float kind=mat.z;
  float light=lookup(sunMap,inSun,.0035,.0016),open=lookup(skyMap,inSky,.045,.004);
  if(kind==4.){ // paper-white floor that only receives shadow
    float d=length((p.xz-eye.xz*0.)/1.);
    float shade=(.30*(1.-light)+.34*(1.-open))*mix(1.,.25,smoothstep(-.3,.3,p.x-reveal));
    pixel=vec4(vec3(.10,.11,.15)*shade*alpha,shade*alpha);return;
  }
  if(kind==2.){ // phone display
    pixel=vec4(mix(texture(screen,color.xy).rgb,vec3(1.),.8*step(reveal,p.x))*alpha,alpha);return;
  }
  if(kind==1.){
    float g=grain(p*9.),fine=grain(p*46.),depth=-p.y;
    vec3 top=vec3(.128,.078,.046),deep=vec3(.262,.168,.098);
    base=mix(top,deep,smoothstep(.10,.42,depth+.16*(g-.5)))*(.55+.80*g)*(.66+.68*fine)*(.80+.40*noise(p*210.));
    float stone=smoothstep(.80,.84,noise(p*vec3(27.,36.,27.)+2.));base=mix(base,vec3(.34,.29,.23)*(.7+.5*fine),stone*.8*step(.03,depth));
    vec3 q=p-leak;q.y=q.y>0.?q.y*1.25:q.y*.72;
    float damp=wet*smoothstep(.62,.12,length(q)+.13*(g-.5));
    base*=mix(vec3(1.),vec3(.40,.43,.52),damp);rough=mix(.95,.42,damp);
    vec3 e=vec3(.004,0,0);float k=grain(p*52.);
    N=normalize(N+.85*vec3(k-grain((p+e.xyy)*52.),k-grain((p+e.yxy)*52.),k-grain((p+e.yyx)*52.)));
    if(abs(p.z)<.004||n.y>.6){ // vibration, drawn on the cut face and faintly on the surface
      float face=abs(p.z)<.004?1.:.32*smoothstep(.75,.0,abs(p.z));
      float a=leakWave*ring(vec2(p.x-leak.x,length(vec2(p.y-leak.y,n.y>.6?p.z:0.))),46.,7.);
      float b=fitWave*ring(vec2(p.x-fitting.x,length(vec2(p.y-fitting.y,n.y>.6?p.z:0.))),46.,7.);
      float c=pumpWave*ring(vec2(p.x+2.75,p.y-.05),26.,5.)*1.15;
      base=mix(base,vec3(.030,.052,.86),min(1.,a*1.5)*face);emit+=vec3(.05,.09,1.)*a*.8*face;
      vec3 other=vec3(.93,.88,.80);
      base=mix(base,other,min(.85,(b*1.35+c))*face);
    }
  }
  if(kind==3.){rough=.6;base*=.62+.45*noise(p*24.);}
  if(kind==5.){base=mix(base,tint.rgb,tint.a);emit+=tint.rgb*tint.a*.22;}
  if(kind==6.){ // clear line: blue under pressure, moving bands while water flows
    float along=p.x-.8*p.y;
    float filled=smoothstep(.30,-.30,p.x-mix(-3.1,3.1,pressure)); // pressure arrives from the inlet
    base=mix(base,vec3(.075,.12,.86),filled*.62);
    float band=smoothstep(.55,.95,sin(along*19.-time*7.));
    base=mix(base,vec3(.62,.74,1.),band*flowing*.75);
  }
  vec3 L=sun,H=normalize(L+V);
  float nl=max(dot(N,L),0.),nv=max(dot(N,V),.03),nh=max(dot(N,H),0.),vh=max(dot(V,H),0.);
  float a2=pow(max(rough,.06),4.);
  float D=a2/(3.1416*pow(nh*nh*(a2-1.)+1.,2.)),k=(rough+1.)*(rough+1.)/8.;
  float G=(nl/(nl*(1.-k)+k))*(nv/(nv*(1.-k)+k));
  vec3 F0=mix(vec3(.04),base,metal),F=F0+(1.-F0)*pow(1.-vh,5.);
  vec3 spec=D*G*F/max(4.*nl*nv,.001),diffuse=base*(1.-metal)/3.1416;
  vec3 c=(diffuse+spec)*nl*light*vec3(3.45,3.32,3.12);
  if(kind==3.)c+=base*.42*pow(max(dot(-N,L),0.),1.)*light;
  float occ=mix(.40,1.,open);
  c+=base*(1.-metal)*mix(vec3(.46,.43,.40),vec3(.70,.76,.86),N.y*.5+.5)*occ*.82;
  vec3 Fr=F0+(max(vec3(1.-rough),F0)-F0)*pow(1.-nv,5.);
  c+=studio(reflect(-V,N),rough)*Fr*occ*.9+emit;
  c=c*1.02;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
  c=pow(clamp(c,0.,1.),vec3(1./2.2));
  if(reveal<50.)c=engrave(c,N);
  pixel=vec4(c*alpha,alpha);
}`;
const depthCode=`#version 300 es
precision highp float;in vec3 p;uniform float floorY;void main(){if(p.y<floorY-.0005)discard;}`;

export function studioRenderer(canvas){
  const gl=canvas.getContext('webgl2',{antialias:true,alpha:true,premultipliedAlpha:true});
  if(!gl)throw Error('WebGL unavailable');
  function link(pixels){
    const program=gl.createProgram();
    for(const [type,code] of [[gl.VERTEX_SHADER,vertexCode],[gl.FRAGMENT_SHADER,pixels]]){
      const shader=gl.createShader(type);gl.shaderSource(shader,code);gl.compileShader(shader);
      if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader));
      gl.attachShader(program,shader);gl.deleteShader(shader);
    }
    gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
    const names={};
    for(let i=0;i<gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS);i++){
      const {name}=gl.getActiveUniform(program,i);names[name]=gl.getUniformLocation(program,name);
    }
    return {program,names};
  }
  const shade=link(pixelCode),depth=link(depthCode),buffers=[];
  const map=size=>{
    const texture=gl.createTexture(),target=gl.createFramebuffer();
    gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,size,size);
    for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE]])gl.texParameteri(gl.TEXTURE_2D,k,v);
    gl.bindFramebuffer(gl.FRAMEBUFFER,target);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,texture,0);
    return {size,texture,target};
  };
  const sunMap=map(2048),skyMap=map(1024),display=gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D,display);
  for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);
  const sun=[-.46,.76,.46],norm=Math.hypot(...sun);sun.forEach((v,i)=>sun[i]=v/norm);

  return {
    upload(solid){
      const vao=gl.createVertexArray(),buffer=gl.createBuffer(),data=solid.pack();
      gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
      for(let i=0;i<4;i++){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,3,gl.FLOAT,false,vertexSize*4,12*i);}
      buffers.push([vao,buffer]);
      return {vao,count:data.length/vertexSize};
    },
    setDisplay(source){
      gl.bindTexture(gl.TEXTURE_2D,display);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,source);gl.generateMipmap(gl.TEXTURE_2D);
    },
    // parts: {mesh, model, tint, alpha, floor, casts}. scene: focus, extent and shader values.
    frame(parts,view,scene){
      const {focus,extent}=scene;
      const sunView=mat.mul(mat.flat(extent,extent,.1,extent*6),mat.look(focus.map((v,i)=>v+sun[i]*extent*3),focus));
      const skyView=mat.mul(mat.flat(extent,extent,.1,extent*6),mat.look([focus[0],focus[1]+extent*3,focus[2]],focus,[0,0,-1]));
      const drawAll=({names},list)=>{
        for(const part of list){
          if(!(part.alpha??1))continue;
          gl.uniformMatrix4fv(names.model,false,part.model);
          gl.uniform1f(names.floorY,part.floor??-9);
          if(names.alpha)gl.uniform1f(names.alpha,part.alpha??1);
          if(names.tint)gl.uniform4fv(names.tint,part.tint??[0,0,0,0]);
          gl.bindVertexArray(part.mesh.vao);gl.drawArrays(gl.TRIANGLES,0,part.mesh.count);
        }
      };
      gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);
      gl.useProgram(depth.program);
      gl.uniform1f(depth.names.time,scene.time);gl.uniform1f(depth.names.sway,scene.sway);
      for(const [target,camera] of [[sunMap,sunView],[skyMap,skyView]]){
        gl.bindFramebuffer(gl.FRAMEBUFFER,target.target);gl.viewport(0,0,target.size,target.size);gl.clear(gl.DEPTH_BUFFER_BIT);
        gl.uniformMatrix4fv(depth.names.camera,false,camera);
        drawAll(depth,parts.filter(part=>part.casts!==false));
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,canvas.width,canvas.height);
      gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
      const {names}=shade;gl.useProgram(shade.program);
      gl.uniformMatrix4fv(names.camera,false,view.matrix);gl.uniform3fv(names.eye,view.eye);gl.uniform3fv(names.sun,sun);
      gl.uniformMatrix4fv(names.sunView,false,sunView);gl.uniformMatrix4fv(names.skyView,false,skyView);
      for(const [key,value] of Object.entries(scene)){
        if(!names[key])continue;
        Array.isArray(value)?gl.uniform3fv(names[key],value):gl.uniform1f(names[key],value);
      }
      [sunMap.texture,skyMap.texture,display].forEach((texture,i)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,texture);});
      gl.uniform1i(names.sunMap,0);gl.uniform1i(names.skyMap,1);gl.uniform1i(names.screen,2);
      drawAll(shade,parts);
      gl.activeTexture(gl.TEXTURE0);
      const error=gl.getError();if(error&&error!==gl.CONTEXT_LOST_WEBGL)throw Error('WebGL '+error);
    },
    stop(){
      for(const [vao,buffer] of buffers){gl.deleteVertexArray(vao);gl.deleteBuffer(buffer);}
      for(const m of [sunMap,skyMap]){gl.deleteTexture(m.texture);gl.deleteFramebuffer(m.target);}
      gl.deleteTexture(display);gl.deleteProgram(shade.program);gl.deleteProgram(depth.program);
    }
  };
}
