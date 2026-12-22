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
uniform float mapped,sweep,inferred,cells,sounding,listening,station,ringTime;uniform vec3 holeDry,holeFresh,holeSalty;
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
// --- Groundwater scene. The underground below is invented. It is drawn only beside a borehole.
float hardRock(float x){return -1.04+.62*smoothstep(-.30,-1.45,x)-.13*smoothstep(.3,2.6,x)+.045*sin(x*2.3+.6)+.022*sin(x*6.1);}
float clayLens(vec2 q){vec2 d=(q-vec2(-1.36,-.37))/vec2(.74,.115);return 1.-dot(d,d)+.10*sin(q.x*7.);}
float saltEdge(float y){return .98+.32*(y+.6)+.05*sin(y*9.);}
float tableY(float x){return -.60+.035*sin(x*1.4);}
// How well the ground carries current, 0 to 1. Clay and salty water both carry it well.
float carries(vec2 q){
  float wetGround=smoothstep(.03,-.05,q.y-tableY(q.x)),c=mix(.20,.46,wetGround);
  c=mix(c,.92,wetGround*smoothstep(-.10,.14,q.x-saltEdge(q.y)));
  c=mix(c,.84,smoothstep(-.12,.22,clayLens(q)));
  return mix(c,.10,smoothstep(.05,-.07,q.y-hardRock(q.x)));
}
float blurred(vec2 c,vec2 s){return .30*carries(c)+.175*(carries(c+vec2(s.x,0.))+carries(c-vec2(s.x,0.))+carries(c+vec2(0.,s.y))+carries(c-vec2(0.,s.y)));}
vec3 below(vec3 q,out float shine){
  float g=grain(q*9.),fine=grain(q*44.),stones=smoothstep(.70,.78,noise(q*vec3(24.,30.,24.)));shine=.9;
  float top=tableY(q.x),soaked=smoothstep(.012,-.012,q.y-top+.02*(g-.5));
  vec3 c=vec3(.42,.29,.175)*(.62+.72*g)*(.70+.6*fine);
  c=mix(c,vec3(.50,.43,.34)*(.65+.6*fine),stones*.85);
  float salty=smoothstep(-.015,.015,q.x-saltEdge(q.y)+.05*(g-.5));
  vec3 fresh=mix(c,vec3(.018,.085,.72),.80)*(.80+.5*fine),brine=mix(c*.55,vec3(.36,.40,.34),.55)*(.75+.5*fine);
  brine=mix(brine,vec3(.92),smoothstep(.70,.76,noise(q*70.))*.75);
  c=mix(c,mix(fresh,brine,salty),soaked);shine=mix(.9,.28,soaked);
  float clay=smoothstep(-.02,.03,clayLens(q.xy)+.06*(g-.5));
  c=mix(c,vec3(.235,.075,.045)*(.80+.4*noise(q*vec3(5.,60.,5.))),clay);shine=mix(shine,.55,clay);
  float hard=smoothstep(.012,-.012,q.y-hardRock(q.x)+.03*(g-.5));
  float crack=smoothstep(.055,.0,abs(noise(q*vec3(4.2,5.4,4.))-.5))*.8;
  c=mix(c,vec3(.165,.175,.205)*(.66+.62*g)*(.8+.35*fine)*(1.-.55*crack),hard);shine=mix(shine,.7,hard);
  return c;
}
// Unknown ground: an engraving that thins out with depth until only paper is left.
vec3 unknown(vec3 q,float shade){
  float deep=clamp(-q.y/1.52,0.,1.),f=(q.y+.10*sin(q.x*1.3+q.z*2.)+.05*noise(q*2.1)+.012*noise(q*12.))*34.,w=fwidth(f);
  float width=mix(.40,.0,pow(deep,.85))*shade,d=abs(fract(f)-.5)*2.;
  float line=mix(1.-smoothstep(width-w,width+w,d),width,clamp(w*1.6-.5,0.,1.))*step(.001,width);
  return mix(vec3(1.),vec3(.180,.227,.910),line*mix(.85,.35,deep));
}
float dashes(float along){float w=fwidth(along)*1.2;float f=abs(fract(along)-.5);return smoothstep(.29+w,.29-w,f);}
float strokeAt(float d,float w){float e=fwidth(d);return smoothstep(w+e,w-e,abs(d));}
vec4 cutFace(vec3 q,vec3 N,float light,float open){
  vec3 c=unknown(q,1.),ink=vec3(.180,.227,.910);float depth=-q.y;
  if(inferred>.001){ // contacts carried down from the rock map, less certain with depth
    float fade=inferred*smoothstep(1.35,.15,depth);
    float a=q.y-(.10-.62*(q.x+1.95)),b=q.y-(.02-.34*(q.x+.72)),f=(q.x+.30)-.22*(q.y);
    float seen=smoothstep(-.02,.02,q.x+1.90)*dashes(q.x*7.)*strokeAt(a*.85,.0085)+smoothstep(-.02,.02,q.x+.66)*dashes(q.x*7.+.3)*strokeAt(b*.95,.0085);
    seen+=dashes(q.y*7.)*strokeAt(f,.0085);
    c=mix(c,vec3(.09,.095,.105),min(1.,seen)*fade);
  }
  if(cells>.001){ // one electrical line: coarse blocks of resistance, blurrier with depth
    float row=depth<.13?0.:depth<.28?1.:depth<.46?2.:depth<.68?3.:depth<.95?4.:5.;
    float a=row<.5?0.:row<1.5?.13:row<2.5?.28:row<3.5?.46:row<4.5?.68:.95,b=row<.5?.13:row<1.5?.28:row<2.5?.46:row<3.5?.68:row<4.5?.95:1.27;
    float wide=.20,col=floor(q.x/wide+.5),mid=.5*(a+b);vec2 centre=vec2(col*wide,-mid);
    float inside=step(abs(centre.x),2.42-mid*1.42)*step(depth,1.27),done=step((centre.x+2.6)/5.2*.62+row*.076,cells);
    float v=blurred(centre,vec2(.17,.06+.10*mid));v=floor(v*7.+.5)/7.;
    vec2 e=vec2(abs(fract(q.x/wide+.5)-.5)*wide,min(depth-a,b-depth)),fw=fwidth(q.xy);
    float gap=step(e.x,wide*.5-.0045-fw.x*.5)*step(.0045+fw.y*.5,e.y);
    vec3 tone=mix(vec3(.90,.915,.955),vec3(.10,.145,.80),pow(v,1.25));
    c=mix(c,mix(vec3(1.),tone,gap),inside*done*mix(1.,.86,clamp(mid,0.,1.)));
  }
  if(sounding>.001){ // one electromagnetic sounding: a stack of layers below the loop, and nothing to either side
    float dx=abs(q.x-station),row=floor(depth/.21),mid=(row+.5)*.21,half_=.30;
    float v=blurred(vec2(station,-mid),vec2(.20,.08));v=floor(v*7.+.5)/7.;
    vec3 tone=mix(vec3(.90,.915,.955),vec3(.10,.145,.80),pow(v,1.25));
    float on=step(dx,half_)*step(depth,1.26)*step(depth,sounding*1.3)*step(.006,min(fract(depth/.21),1.-fract(depth/.21))*.21);
    c=mix(c,tone,on);
    for(int i=0;i<3;i++){float t=fract(ringTime*.22+float(i)/3.),r=.30+.75*t;vec2 m=vec2((q.x-station)/r,(q.y+.05+1.05*t)/(r*.20));
      c=mix(c,ink,strokeAt((length(m)-1.)*r*.42,.007)*(1.-t)*sounding*.95);}
  }
  if(listening>.001){ // one listening point: a depth to hard rock, and only there
    float dx=q.x-station,rock=hardRock(station),t=clamp(q.y/rock,0.,1.);
    float sway=.085*sin(t*1.5708)*sin(ringTime*5.);sway=.085*cos(t*1.5708)*sin(ringTime*4.);
    float within=step(rock,q.y)*step(q.y,.4);
    for(int i=-2;i<=2;i++)c=mix(c,ink,strokeAt(dx-float(i)*.055-sway,.0045)*within*listening*(i==0?1.:.45));
    c=mix(c,vec3(.09,.095,.105),step(abs(dx),.30)*strokeAt(q.y-rock,.012)*listening);
  }
  // Boreholes. The true ground appears only within arm's reach of each one.
  float near=0.;vec3 holes[3]=vec3[3](holeDry,holeFresh,holeSalty);
  for(int i=0;i<3;i++){vec3 h=holes[i];float rough=.034*(noise(vec3(q.xy*13.,float(i)*7.))-.5)+.02*(noise(vec3(q.xy*37.,3.))-.5);
    float side=h.z-abs(q.x-h.x)+rough,end=q.y-h.y+rough*1.4;near=max(near,smoothstep(-.004,.006,min(side,end))*step(.001,h.z));}
  if(near>0.){
    float shine;vec3 g=below(q,shine);vec3 L=sun,V=normalize(eye-q);
    vec3 e=vec3(.004,0,0);float k=grain(q*50.);vec3 M=normalize(N+.7*vec3(k-grain((q+e.xyy)*50.),k-grain((q+e.yxy)*50.),0.));
    float nl=max(dot(M,L),0.),sp=pow(max(dot(M,normalize(L+V)),0.),mix(90.,8.,shine))*(1.-shine)*.9;
    vec3 lit=g*(nl*light*1.15*vec3(1.05,1.,.95)+mix(vec3(.60,.62,.70),vec3(.8),.4)*mix(.45,1.,open)*.95)+sp*light;
    lit=(lit*(2.51*lit+.03))/(lit*(2.43*lit+.59)+.14);lit=pow(clamp(lit,0.,1.),vec3(1./2.2));
    c=mix(c,lit,near);
  }
  return vec4(c,1.);
}
vec3 landColor(vec3 q,vec3 N,out float rough){
  float slope=1.-N.y,g=grain(q*7.),fine=grain(q*38.),high=smoothstep(.16,.62,q.y);
  vec3 sand=mix(vec3(.56,.375,.205),vec3(.44,.27,.135),g)*(.76+.42*fine);
  sand*=.93+.10*sin((q.x*1.3+q.z*2.2+.18*noise(q*4.))*46.)*smoothstep(.14,.0,slope)*smoothstep(1.2,2.4,q.x);
  float bands=.5+.5*sin((q.y*1.0+.10*noise(q*3.)+.05*q.x)*58.);
  vec3 stone=mix(vec3(.27,.155,.095),vec3(.50,.335,.21),bands)*(.58+.72*fine);
  vec3 c=mix(sand,stone,smoothstep(.10,.34,slope+.16*(g-.5)+.10*high));
  float bed=smoothstep(-.055,-.10,q.y+.02*(g-.5));
  c=mix(c,vec3(.66,.58,.47)*(.62+.62*fine),bed);
  float pebble=smoothstep(.74,.80,noise(q*vec3(52.,40.,52.)));c=mix(c,vec3(.42,.36,.30)*(.7+.6*fine),pebble*(.35+.5*bed));
  rough=.93;return c*.84;
}
float uvAlong(){return local.y;}
float ring(vec2 q,float tight,float speed){float d=length(q);return smoothstep(.15,.95,sin(d*tight-time*speed))*exp(-d*1.55)*smoothstep(.03,.09,d);}
void main(){
  if(p.y<floorY-.0005&&mat.z!=4.)discard;
  vec3 N=normalize(n),V=normalize(eye-p),base=color;float rough=mat.x,metal=mat.y,glow=0.;vec3 emit=vec3(0.);
  if(dot(N,V)<0.)N=-N;
  float kind=mat.z;
  if(kind==8.){pixel=vec4(color*tint.a,tint.a)*mix(.35,1.,smoothstep(0.,1.,uvAlong()));return;}
  float light=lookup(sunMap,inSun,.0035,.0016),open=lookup(skyMap,inSky,.045,.004);
  if(kind==4.){ // paper-white floor that only receives shadow
    float d=length((p.xz-eye.xz*0.)/1.);
    float shade=(.30*(1.-light)+.34*(1.-open))*mix(1.,.25,smoothstep(-.3,.3,p.x-reveal));
    pixel=vec4(vec3(.10,.11,.15)*shade*alpha,shade*alpha);return;
  }
  if(kind==2.){ // phone display
    pixel=vec4(mix(texture(screen,color.xy).rgb,vec3(1.),.8*step(reveal,p.x))*alpha,alpha);return;
  }
  if(kind==10.){pixel=cutFace(p,N,light,open);return;}
  if(kind==11.){pixel=vec4(unknown(p,.8),1.);return;}
  if(kind==7.){
    vec3 e=vec3(.004,0,0);float k=grain(p*44.);
    base=landColor(p,N,rough);
    float seen=mapped*step(p.x+.02*sin(p.z*40.),sweep);
    if(seen>.001){vec3 m=pow(texture(screen,vec2((p.x+3.)/6.,(p.z+2.)/2.7)).rgb,vec3(2.2));base=mix(base,m*.92,seen*.93);}
    N=normalize(N+(.55-.35*seen)*vec3(k-grain((p+e.xyy)*44.),k-grain((p+e.yxy)*44.),k-grain((p+e.yyx)*44.)));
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
  if(reveal<50.&&kind!=9.)c=engrave(c,N);
  if(kind==7.&&reveal<50.){float d=p.x-reveal;c=mix(c,vec3(.180,.227,.910),.55*exp(-d*d*900.));}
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
