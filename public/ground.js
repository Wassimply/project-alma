import {Solid,paintOf,mat,curveThrough} from './solids.js';
import {studioRenderer} from './light.js';
// An invented dry valley above ground that nobody has seen. The underground stays an engraving, which means unknown,
// until a method has measured something there. Only a borehole shows what is really below. Nothing is to scale.
export const groundSize={half:3,back:-2,front:.7,deep:-1.56};
export const groundHoles=[{key:'dry',x:-1.36,bottom:-1.02},{key:'fresh',x:.20,bottom:-1.02},{key:'salty',x:1.86,bottom:-1.02}];
export const groundStations={sounding:.22,listening:-1.98};
const groundInk={
  land:paintOf('#ffffff',.95,0,'land'),cut:paintOf('#ffffff',.95,0,'cut'),wall:paintOf('#ffffff',.95,0,'wall'),
  shell:paintOf('#f3f4f7',.42,0,'gear'),dark:paintOf('#22262e',.5,0,'gear'),steel:paintOf('#c4c9d1',.28,1,'gear'),blue:paintOf('#2e3ae8',.4,0,'gear'),
  gold:paintOf('#d7b46a',.32,1,'gear'),panel:paintOf('#1c2a8f',.22,.3,'gear'),cable:paintOf('#15181e',.7,0,'gear'),mud:paintOf('#6c5a45',.9,0,'gear'),
  bark:paintOf('#6a5540',.9),leaf:['#6d7f45','#7f8f50','#5c6f3a','#8d9a5e'].map(c=>paintOf(c,.7,0,'leaf')),stone:['#8b6d50','#a08262','#6f563f'].map(c=>paintOf(c,.92))
};
// Smooth random hills.
const cornerValue=(i,j)=>{const s=Math.sin(i*127.1+j*311.7)*43758.5453;return s-Math.floor(s);};
function hills(x,z){
  const i=Math.floor(x),j=Math.floor(z),f=x-i,g=z-j,u=f*f*(3-2*f),v=g*g*(3-2*g),mix=(a,b,t)=>a+(b-a)*t;
  return mix(mix(cornerValue(i,j),cornerValue(i+1,j),u),mix(cornerValue(i,j+1),cornerValue(i+1,j+1),u),v);
}
const rolling=(x,z)=>.5*hills(x,z)+.25*hills(x*2.03+9,z*2.03+4)+.125*hills(x*4.1+3,z*4.1+8)+.0625*hills(x*8.3,z*8.3);
const stepUp=(a,b,v)=>{const t=Math.min(1,Math.max(0,(v-a)/(b-a)));return t*t*(3-2*t);};
export const channelAt=z=>.98+.34*Math.sin(z*2.1+.4)-.20*z;
export function land(x,z){
  const toward=-(z+.30)*.92-.40*x-.42+.55*(rolling(x*.9+5,z*.9)-.45);           // grows towards the back left
  const rise=stepUp(0,1.55,toward),ridge=1-Math.abs(2*rolling(x*1.25+2,z*1.5+7)-.94);
  let y=rise*(.30+.62*ridge**1.6);
  y=y+(Math.round(y*13)/13-y)*.45*stepUp(.12,.3,y);                              // harder beds stand out as steps
  y+=.05*(rolling(x*2.2,z*2.2)-.45)+.011*Math.sin((x*.8+z*1.6)*17)*stepUp(1.5,2.4,x);
  const off=Math.abs(x-channelAt(z)),bank=stepUp(.42,.16,off);
  return y*(1-.9*bank)-.135*bank+.012*bank*Math.sin(x*41)*Math.sin(z*37);
}
const landNormal=(x,z)=>{const e=.006,a=(land(x+e,z)-land(x-e,z))/(2*e),b=(land(x,z+e)-land(x,z-e))/(2*e),n=Math.hypot(a,1,b);return [-a/n,1/n,-b/n];};
function randomFrom(seed){let a=seed;return ()=>{a=(a*16807)%2147483647;return a/2147483647;};}

function landSolid(){
  const s=new Solid(),{half,back,front,deep}=groundSize,nx=250,nz=112;
  const X=i=>-half+i/nx*2*half,Z=j=>back+j/nz*(front-back),grid=[],normals=[];
  for(let i=0;i<=nx;i++){grid.push([]);normals.push([]);for(let j=0;j<=nz;j++){grid[i].push([X(i),land(X(i),Z(j)),Z(j)]);normals[i].push(landNormal(X(i),Z(j)));}}
  for(let i=0;i<nx;i++)for(let j=0;j<nz;j++)
    s.quad(grid[i][j],grid[i][j+1],grid[i+1][j+1],grid[i+1][j],normals[i][j],normals[i][j+1],normals[i+1][j+1],normals[i+1][j],groundInk.land);
  const drop=(a,b,n,ink)=>s.quad([a[0],deep,a[2]],[b[0],deep,b[2]],b,a,n,n,n,n,ink);
  for(let i=0;i<nx;i++)drop(grid[i][nz],grid[i+1][nz],[0,0,1],groundInk.cut);
  for(let j=0;j<nz;j++){drop(grid[0][j],grid[0][j+1],[-1,0,0],groundInk.wall);drop(grid[nx][j+1],grid[nx][j],[1,0,0],groundInk.wall);}
  return s;
}
function boulderSolid(){
  const s=new Solid(),r=randomFrom(907);
  for(let i=0;i<230;i++){
    const x=(r()*2-1)*2.92,z=groundSize.back+.05+r()*(groundSize.front-groundSize.back-.12),y=land(x,z),bed=Math.abs(x-channelAt(z))<.24;
    if(!bed&&(y<.07||y>.5)&&r()>.16)continue;
    const size=(bed?.008:.012)+.036*r()**4;
    s.within(mat.chain(mat.move(x,y+size*.2,z),mat.turnY(r()*6),mat.turnZ(r()*.8),mat.size(size)),g=>g.lathe([[-.8,0],[-.55,.7],[0,1.05],[.5,.72],[.78,0]],groundInk.stone[Math.floor(r()*3)],8));
  }
  return s;
}
function tuft(s,x,y,z,size,r,inks){
  for(let i=0;i<9;i++){
    const a=i/9*6.28+r()*.6,lean=.35+.5*r(),h=size*(.7+.6*r()),w=size*.13,tip=[x+Math.cos(a)*h*lean,y+h*.8,z+Math.sin(a)*h*lean],side=[-Math.sin(a)*w,0,Math.cos(a)*w],n=[Math.cos(a)*.4,.85,Math.sin(a)*.4];
    s.quad([x-side[0],y,z-side[2]],[x+side[0],y,z+side[2]],tip,tip,n,n,n,n,inks[Math.floor(r()*inks.length)]);
  }
}
// A flat-topped acacia: a bent trunk, a few limbs and a canopy of small leaves.
function acacia(s,x,z,tall,seed){
  const r=randomFrom(seed),y=land(x,z)-.01,lean=(r()-.5)*.16,fork=[x+lean*tall,y+tall*.52,z+(r()-.5)*.05];
  s.tube(curveThrough([[x,y,z],[x+lean*tall*.3,y+tall*.25,z],fork],5),t=>tall*(.040-.016*t),groundInk.bark,8);
  for(let k=0;k<6;k++){
    const a=k*1.047+r()*.5,reach=tall*(.30+.26*r()),top=[fork[0]+Math.cos(a)*reach,y+tall*(.86+.10*r()),fork[2]+Math.sin(a)*reach];
    s.tube(curveThrough([fork,[fork[0]+Math.cos(a)*reach*.45,y+tall*.70,fork[2]+Math.sin(a)*reach*.45],top],4),t=>tall*(.020-.013*t),groundInk.bark,6);
  }
  for(let k=0;k<260;k++){
    const a=r()*6.28,d=Math.sqrt(r())*tall*.62,px=fork[0]+Math.cos(a)*d,pz=fork[2]+Math.sin(a)*d,py=y+tall*(.93+.13*r()-.16*(d/(tall*.62))**2),size=tall*(.055+.05*r()),t=r()*6.28,tilt=(r()-.5)*.7;
    const u=[Math.cos(t)*size,tilt*size*.6,Math.sin(t)*size],v=[-Math.sin(t)*size*.55,(r()-.5)*size*.4,Math.cos(t)*size*.55],n=[u[2]*.6,1,v[0]*.6];
    s.quad([px-u[0],py-u[1],pz-u[2]],[px-v[0],py-v[1],pz-v[2]],[px+u[0],py+u[1],pz+u[2]],[px+v[0],py+v[1],pz+v[2]],n,n,n,n,groundInk.leaf[Math.floor(r()*4)]);
  }
}
function growthSolid(){
  const s=new Solid(),r=randomFrom(5531);
  for(const [x,z,tall,seed] of [[1.52,-.62,.34,11],[.42,-.86,.40,29],[1.72,-1.42,.36,47],[2.42,-.98,.27,83],[.98,.38,.22,61]])acacia(s,x,z,tall,seed);
  for(let i=0;i<170;i++){
    const z=groundSize.back+.1+r()*(groundSize.front-groundSize.back-.18),near=r()<.72,x=near?channelAt(z)+(r()<.5?-1:1)*(.22+.34*r()**1.6):(r()*2-1)*2.85,y=land(x,z);
    if(Math.abs(x)>2.9||y>.3)continue;
    tuft(s,x,y-.004,z,.030+.040*r(),r,groundInk.leaf);
  }
  return s;
}
function satelliteSolid(){
  const s=new Solid(),k=groundInk;
  s.within(mat.move(0,-.055,0),g=>g.box(.105,.105,.12,k.gold,.006));
  s.within(mat.move(0,-.062,0),g=>g.box(.090,.090,.012,k.dark,.003));
  s.within(mat.move(.0,-.095,0),g=>g.lathe([[0,.026],[.036,.026],[.036,.020],[.006,.018],[.006,0]],k.shell,28));
  s.within(mat.move(-.032,.064,.02),g=>g.lathe([[0,.004],[.024,.004],[.026,.022],[.034,.030],[.033,.030],[.026,.018],[.026,0]],k.shell,24));
  for(const side of [-1,1]){
    s.tube([[0,.004,side*.05],[0,.004,side*.098]],.005,k.steel,10);
    s.within(mat.chain(mat.move(0,.004,side*.245),mat.turnZ(.22)),g=>{
      g.box(.112,.292,.006,k.steel,.0015);
      for(let i=0;i<6;i++)for(const x of [-.027,.027])g.within(mat.move(x,.0052,(i-2.5)*.0475),q=>q.box(.049,.043,.0018,k.panel,.0004));
    });
  }
  return s;
}
// A thin pyramid of light from the satellite to the strip it is measuring. local.y runs from 0 at the ground to 1 at the top.
function curtainSolid(){
  const s=new Solid(),ink=paintOf('#2e3ae8',.5,0,'beam'),n=[0,0,1],{back,front}=groundSize,w=.17,top=[0,1,-.45];
  const base=[[-w,0,front],[w,0,front],[w,0,back],[-w,0,back]];
  for(let i=0;i<4;i++)s.tri(base[i],base[(i+1)%4],top,n,n,n,ink);
  return s;
}
const sunkTo=(x,z,d=0)=>[x,land(x,z)+d,z];
const lineZ=groundSize.front-.035;
function electrodeSolid(){
  const s=new Solid(),k=groundInk,stakes=Array.from({length:19},(_,i)=>-2.34+i*.26);
  for(const x of stakes){
    const [,y]=sunkTo(x,lineZ);
    s.within(mat.move(x,y-.05,lineZ),g=>g.lathe([[0,.004],[.004,.0085],[.150,.0085],[.153,.013],[.163,.013],[.165,.006],[.165,0]],k.steel,14));
    s.within(mat.move(x,y+.072,lineZ),g=>g.box(.022,.022,.014,k.blue,.002));
  }
  const cable=[];
  for(let i=0;i<stakes.length;i++){const y=land(stakes[i],lineZ);cable.push([stakes[i],y+.076,lineZ-.012]);if(i<stakes.length-1){const m=stakes[i]+.13;cable.push([m,land(m,lineZ-.02)+.012,lineZ-.028]);}}
  s.tube(curveThrough(cable,5),.0055,k.cable,7);
  const x=.52,z=lineZ-.20,y=land(x,z);
  s.within(mat.move(x,y,z),g=>{g.slab(.20,.13,.075,.016,.004,k.shell,6);g.within(mat.move(0,.075,0),q=>q.slab(.19,.12,.012,.014,.003,k.blue,6));g.within(mat.move(.05,.087,0),q=>q.box(.05,.034,.004,k.dark,.001));});
  s.tube(curveThrough([[x,y+.03,z+.065],[x+.01,y+.02,z+.12],[.60,land(.60,lineZ)+.06,lineZ-.02]],8),.0055,k.cable,7);
  return s;
}
function loopSolid(){
  const s=new Solid(),k=groundInk,cx=groundStations.sounding,cz=.17,w=.62,d=.40,path=[];
  const corners=[[-1,-1],[1,-1],[1,1],[-1,1],[-1,-1]];
  for(let i=0;i<4;i++)for(let j=0;j<14;j++){const t=j/14,x=cx+w*(corners[i][0]+(corners[i+1][0]-corners[i][0])*t)*.5*1.55,z=cz+d*(corners[i][1]+(corners[i+1][1]-corners[i][1])*t)*.5*1.55;path.push([x,land(x,z)+.014,z]);}
  path.push(path[0]);
  s.tube(path,.0105,k.blue,9);
  s.within(mat.move(cx+.60,land(cx+.60,cz+.05),cz+.05),g=>{g.slab(.16,.11,.085,.014,.004,k.shell,6);g.within(mat.move(0,.085,0),q=>q.slab(.15,.10,.010,.012,.003,k.dark,6));});
  return s;
}
function listenerSolid(){
  const s=new Solid(),k=groundInk,x=groundStations.listening,z=lineZ-.03,y=land(x,z);
  s.within(mat.move(x,y+.018,z),g=>{
    for(let i=0;i<3;i++){const a=i*2.094+.5;g.within(mat.move(.058*Math.cos(a),-.05,.058*Math.sin(a)),q=>q.lathe([[0,0],[.022,.006],[.055,.006],[.056,.012],[.066,.012],[.066,0]],k.steel,14));}
    g.lathe([[0,.070],[.006,.078],[.012,.079],[.070,.079],[.076,.074],[.078,.066],[.078,.030],[.084,.028],[.086,.020],[.086,0]],k.shell,56);
    g.lathe([[.026,.0795],[.028,.0805],[.036,.0805],[.038,.0795]],k.blue,56);
  });
  s.tube(curveThrough([[x+.076,y+.05,z],[x+.15,y+.03,z-.02],[x+.24,land(x+.24,z-.12)+.02,z-.12]],8),.0055,k.cable,7);
  s.within(mat.move(x+.30,land(x+.30,z-.13),z-.13),g=>{g.slab(.13,.10,.06,.012,.003,k.dark,6);g.within(mat.move(0,.06,0),q=>q.slab(.12,.09,.008,.010,.002,k.shell,6));});
  return s;
}
// Tripod drilling rig. The string below it is drawn apart, so it can go down.
function rigSolid(){
  const s=new Solid(),k=groundInk;
  for(let i=0;i<3;i++){const a=i*2.094+.52;s.tube([[.155*Math.cos(a),0,.155*Math.sin(a)*.8],[.012*Math.cos(a),.50,.012*Math.sin(a)]],.0085,k.steel,10);
    s.within(mat.move(.155*Math.cos(a),0,.155*Math.sin(a)*.8),g=>g.lathe([[0,.026],[.007,.026],[.010,.012],[.010,0]],k.dark,16));}
  s.within(mat.move(0,.49,0),g=>g.lathe([[0,.020],[.018,.024],[.030,.016],[.030,0]],k.blue,24));
  s.within(mat.move(0,.18,0),g=>{g.lathe([[0,.030],[.004,.034],[.060,.034],[.064,.030],[.064,0]],k.shell,28);g.within(mat.move(.052,.012,0),q=>q.box(.055,.036,.038,k.blue,.004));});
  s.within(mat.move(0,-.004,0),g=>g.lathe([[0,.060],[.012,.052],[.014,.030],[.014,0]],k.mud,26));
  return s;
}
const stringSolid=()=>new Solid().lathe([[0,.0145],[1,.0145]],groundInk.steel,18);
const bitSolid=()=>new Solid().lathe([[-.05,0],[-.030,.020],[0,.024],[.012,.024],[.016,.0145],[.03,.0145]],groundInk.dark,18);
const casingSolid=()=>new Solid().lathe([[0,.022],[.075,.022],[.078,.030],[.090,.030],[.092,.024],[.092,0]],groundInk.blue,22);

const keep=(v,a,b)=>Math.min(b,Math.max(a,v)),glide=(a,b,dt,speed)=>a+(b-a)*(1-Math.exp(-dt*speed));
export const groundViews={
  land:{at:[0,-.10,-.30],yaw:.10,pitch:.36,far:6.05},
  cut:{at:[0,-.34,-.10],yaw:.07,pitch:.19,far:5.75},
  deep:{at:[.14,-.44,0],yaw:-.05,pitch:.13,far:5.55},
  point:{at:[0,-.36,.1],yaw:.04,pitch:.17,far:4.1}
};
// showcase: no dragging and a slight turn with the pointer. Otherwise drag, arrow keys and zoom move the view.
export function groundStage(canvas,{showcase=false,paintMap}={}){
  const gfx=studioRenderer(canvas),up=solid=>gfx.upload(solid);
  const mesh={land:up(landSolid()),stones:up(boulderSolid()),growth:up(growthSolid()),satellite:up(satelliteSolid()),curtain:up(curtainSolid()),electrodes:up(electrodeSolid()),
    loop:up(loopSolid()),listener:up(listenerSolid()),rig:up(rigSolid()),string:up(stringSolid()),bit:up(bitSolid()),casing:up(casingSolid())};
  const sheet=document.createElement('canvas');sheet.width=1200;sheet.height=540;
  const want={view:'land',seen:3.4,orbit:0,layer:'',map:0,inferred:0,cells:0,sounding:0,listening:0,gear:'',drill:[0,0,0],moving:true};
  const now={seen:showcase?-3.4:3.4,map:0,sweep:3.2,inferred:0,cells:0,sounding:0,listening:0,electrodes:0,loop:0,listener:0,drill:[0,0,0],orbit:0};
  const start=groundViews.land,spin={turn:0,tip:0,zoom:1},look={at:[...start.at],yaw:start.yaw,pitch:start.pitch,far:start.far,turn:0,tip:0,zoom:1,fresh:true};
  const still=matchMedia('(prefers-reduced-motion: reduce)');
  let frame=0,last=0,clock=0,visible=true,stopped=false,view=null,settled=0,painted=null,onFrame=null,sharp=1,pace=16,paced=0;
  function measure(gap){
    if(gap>250){paced=0;return;}
    pace+=(gap-pace)*.08;
    if(++paced>45&&pace>27&&sharp>.5){sharp=Math.max(.5,sharp*.8);paced=0;pace=16;}
  }
  function showLayer(){painted=want.layer;paintMap?.(sheet,painted);gfx.setDisplay(sheet);}
  function resize(){
    const ratio=Math.min(devicePixelRatio||1,2)*sharp,w=Math.round(canvas.clientWidth*ratio),h=Math.round(canvas.clientHeight*ratio);
    if(w&&h&&(canvas.width!==w||canvas.height!==h)){canvas.width=w;canvas.height=h;}
  }
  function step(dt){
    const jump=still.matches,to=(a,b,speed)=>jump?b:glide(a,b,dt,speed),walk=(a,b,rate)=>jump?b:a<b?Math.min(b,a+rate*dt):Math.max(b,a-rate*dt);
    now.seen=walk(now.seen,want.seen,want.seen<now.seen?9:1.55);
    if(want.layer&&want.layer!==painted){showLayer();now.sweep=jump?3.2:-3.1;}
    now.sweep=walk(now.sweep,3.2,3.4);
    now.map=to(now.map,want.layer?1:0,5);now.inferred=to(now.inferred,want.inferred,3);
    now.cells=walk(now.cells,want.cells,want.cells<now.cells?2.4:.34);now.sounding=walk(now.sounding,want.sounding,.8);now.listening=to(now.listening,want.listening,3);
    for(const part of ['electrodes','loop','listener'])now[part]=walk(now[part],want.gear===part?1:0,2.2);
    now.drill=now.drill.map((v,i)=>walk(v,want.drill[i],want.drill[i]<v?2.2:.42));
    const v=groundViews[want.view],aspect=canvas.width/Math.max(1,canvas.height),narrow=keep((1.75-aspect)*1.1,0,1);
    const at=[...v.at],far=v.far*keep(2.28/aspect,1,1.62);
    if(want.view==='point'){at[0]=want.gear==='loop'?groundStations.sounding:groundStations.listening+.55;}
    const k=(a,b,s=2.3)=>jump||look.fresh?b:glide(a,b,dt,s);
    look.at=look.at.map((a,i)=>k(a,at[i]));look.yaw=k(look.yaw,v.yaw+.30*narrow);look.pitch=k(look.pitch,v.pitch+.10*narrow);look.far=k(look.far,far);look.fresh=false;
    look.turn=k(look.turn,spin.turn,10);look.tip=k(look.tip,spin.tip,10);look.zoom=k(look.zoom,spin.zoom,9);
  }
  function camera(){
    const yaw=look.yaw+look.turn,pitch=keep(look.pitch+look.tip,.02,1.3),far=look.far*look.zoom;
    const from=[look.at[0]+far*Math.sin(yaw)*Math.cos(pitch),look.at[1]+far*Math.sin(pitch),look.at[2]+far*Math.cos(yaw)*Math.cos(pitch)];
    return {eye:from,matrix:mat.mul(mat.lens(.50,canvas.width/Math.max(1,canvas.height),Math.max(.05,far*.08),far*4+6),mat.look(from,look.at))};
  }
  const popped=t=>{const e=1-(1-t)**3;return mat.size(Math.max(.001,e));};
  const stringTop=i=>land(groundHoles[i].x,lineZ+.02);
  function parts(){
    const id=mat.id(),list=[{mesh:mesh.land,model:id},{mesh:mesh.stones,model:id},{mesh:mesh.growth,model:id}];
    if(now.electrodes>.01)list.push({mesh:mesh.electrodes,model:mat.chain(mat.move(0,(1-now.electrodes)**2*.35,0),id),alpha:1});
    if(now.loop>.01)list.push({mesh:mesh.loop,model:mat.move(0,(1-now.loop)**2*.35,0)});
    if(now.listener>.01)list.push({mesh:mesh.listener,model:mat.move(0,(1-now.listener)**2*.35,0)});
    now.drill.forEach((t,i)=>{
      if(t<.005)return;
      const x=groundHoles[i].x,y=stringTop(i),z=lineZ+.055,down=y-(y-groundHoles[i].bottom)*keep(t*1.08-.08,0,1),rise=Math.min(1,t*9);
      list.push({mesh:mesh.casing,model:mat.chain(mat.move(x,y-.02,z),popped(rise))},
        {mesh:mesh.string,model:[1,0,0,0, 0,y-down+.16,0,0, 0,0,1,0, x,down,z,1]},{mesh:mesh.bit,model:mat.chain(mat.move(x,down,z),mat.turnY(clock*(t<want.drill[i]?9:0)))},
        {mesh:mesh.rig,model:mat.chain(mat.move(x,y,z-.02),popped(rise))});
    });
    // The satellite crosses while the surface is being scanned.
    if(now.seen<3.25&&want.seen>0&&!still.matches){
      const x=now.seen,fade=keep(Math.min((x+3.3)*2.2,(3.25-x)*2.2),0,1);
      list.push({mesh:mesh.satellite,model:mat.chain(mat.move(x,1.02+.04*Math.sin(x),-.45),mat.turnY(.35),mat.turnZ(-.05),mat.size(1.25))});
      const low=-.16;
      list.push({mesh:mesh.curtain,model:[1,0,0,0, 0,1.02-low-.12,0,0, 0,0,1,0, x,low,0,1],tint:[0,0,0,.34*fade],casts:false});
    }
    return list;
  }
  function draw(time){
    frame=0;
    if(stopped||!visible)return;
    if(last)measure(time-last);
    const dt=Math.min(.05,(time-last)/1000||.016);last=time;
    if(want.moving&&!still.matches)clock+=dt;
    resize();step(dt);view=camera();
    const hole=i=>{const t=now.drill[i],y=stringTop(i),{x,bottom}=groundHoles[i];return [x,y-(y-bottom)*keep(t*1.08-.08,0,1)-.02,t>.02?.155:0];};
    gfx.frame(parts(),view,{focus:[0,-.1,-.6],extent:3.7,time:clock,sway:want.moving?.35:0,reveal:Math.min(now.seen,49),mapped:now.map,sweep:now.sweep,inferred:now.inferred,cells:now.cells,
      sounding:now.sounding,listening:now.listening,station:now.sounding>.01?groundStations.sounding:groundStations.listening,ringTime:clock,holeDry:hole(0),holeFresh:hole(1),holeSalty:hole(2)});
    onFrame?.(now);
    // Keep drawing until every slow change has arrived, even after a pause.
    const busy=now.seen!==want.seen||now.sweep!==3.2||now.cells!==want.cells||now.sounding!==want.sounding||['electrodes','loop','listener'].some(k=>now[k]!==(want.gear===k?1:0))||now.drill.some((v,i)=>v!==want.drill[i]);
    settled=busy||want.moving&&!still.matches?0:settled+1;
    if(settled<140)request();
  }
  function request(){if(!frame&&visible&&!stopped)frame=requestAnimationFrame(draw);}
  const wake=()=>{if(!frame)last=0;settled=0;request();};
  const watch=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;wake();});watch.observe(canvas);
  const sized=new ResizeObserver(wake);sized.observe(canvas);
  const turn=(dx,dy)=>{spin.turn=keep(spin.turn+dx,-1.15,1.15);spin.tip=keep(spin.tip+dy,-.3,.9);wake();},zoom=k=>{spin.zoom=keep(spin.zoom*k,.45,1.35);wake();};
  const area=canvas.parentElement,fingers=new Map();
  if(showcase){
    area.onpointermove=e=>{if(e.pointerType==='touch'||still.matches)return;const r=area.getBoundingClientRect();spin.turn=-.12*((e.clientX-r.left)/r.width-.5);spin.tip=.05*((e.clientY-r.top)/r.height-.5);wake();};
    area.onpointerleave=()=>{spin.turn=spin.tip=0;wake();};
  }else{
    canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);fingers.set(e.pointerId,[e.clientX,e.clientY]);};
    canvas.onpointermove=e=>{
      const before=fingers.get(e.pointerId);if(!before)return;
      const spread=()=>{const [a,b]=[...fingers.values()];return Math.hypot(a[0]-b[0],a[1]-b[1]);};
      if(fingers.size===2){const old=spread();fingers.set(e.pointerId,[e.clientX,e.clientY]);zoom(keep(old/Math.max(1,spread()),.8,1.25));return;}
      turn(-(e.clientX-before[0])*.006,(e.clientY-before[1])*.005);fingers.set(e.pointerId,[e.clientX,e.clientY]);
    };
    canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>fingers.delete(e.pointerId);
    canvas.onkeydown=e=>{
      const arrows={ArrowLeft:[.14,0],ArrowRight:[-.14,0],ArrowUp:[0,.1],ArrowDown:[0,-.1]}[e.key];
      if(arrows){e.preventDefault();turn(...arrows);}
      if(e.key==='+'||e.key==='=')zoom(.88);
      if(e.key==='-')zoom(1.14);
    };
  }
  return {
    now,
    set(change){if(change.view&&change.view!==want.view&&!showcase)Object.assign(spin,{turn:0,tip:0,zoom:1});Object.assign(want,change);wake();},
    jump(change){Object.assign(want,change);if(want.layer&&want.layer!==painted)showLayer();Object.assign(now,{seen:want.seen,map:want.layer?1:0,sweep:3.2,inferred:want.inferred,cells:want.cells,sounding:want.sounding,listening:want.listening,drill:[...want.drill]});for(const part of ['electrodes','loop','listener'])now[part]=want.gear===part?1:0;look.fresh=true;wake();},
    zoom,reset(){Object.assign(spin,{turn:0,tip:0,zoom:1});wake();},each(fn){onFrame=fn;},
    place(point){
      if(!view)return null;
      const [x,y,,d]=mat.point(view.matrix,[...point,1]);
      return d>0?[(x/d*.5+.5)*canvas.clientWidth,(.5-y/d*.5)*canvas.clientHeight]:null;
    },
    holeTop(i){return [groundHoles[i].x,stringTop(i)+.56,lineZ+.05];},
    stop(){stopped=true;cancelAnimationFrame(frame);watch.disconnect();sized.disconnect();gfx.stop();}
  };
}
