import {Solid,paintOf,mat,elbows} from './solids.js';
import {recorderParts,recorderAnchors} from './unit.js';
import {studioRenderer} from './light.js';
// A tomato field above a buried PVC line. The model puts markers 1.2 m apart. The drawing shortens that to 0.45 m
// and enlarges the recorder so both fit on screen. Leak and fitting are marker numbers, counted from zero.
export const fieldLine={start:-1.8,step:.45,spacing:1.2,stations:9,pipeY:-.45,leakAt:5,fittingAt:2};
const worldX=marker=>fieldLine.start+marker*fieldLine.step;
const halfLength=2.75,backZ=-1.35,frontZ=.72,bottomY=-.86,labX=40;
const rowsZ=[-.62,-1.08];
const sceneInk={
  soil:paintOf('#ffffff',.95,0,'soil'),pipe:paintOf('#e9ecf0',.3,0,'pipe'),fitting:paintOf('#d3d8e0',.36),hose:paintOf('#1a1c20',.7),
  steel:paintOf('#c4c9d1',.3,1),dark:paintOf('#22262e',.5),white:paintOf('#f4f5f7',.5),pin:paintOf('#f0f1f4',.5,0,'tinted'),
  stem:paintOf('#6f8a45',.7),cane:paintOf('#c7a873',.75),red:paintOf('#c23b22',.3),orange:paintOf('#d9812f',.35),green:paintOf('#8fa84c',.4),
  water:paintOf('#3b55f0',.12),lever:paintOf('#2e3ae8',.4),plinth:paintOf('#d5d9e1',.6),floor:[1,1,1,1,0,4]
};
const hill=(x,z)=>{
  let y=.012*Math.sin(x*3.1+z*5)+.008*Math.sin(x*7.7-z*4.1)+.006*Math.sin(x*17+z*13)*Math.sin(z*19);
  y*=Math.min(1,Math.abs(z)*6+.25);
  for(const row of rowsZ)y+=.085*Math.exp(-(((z-row)/.15)**2));
  return y;
};
function scatter(seed){let a=seed;return ()=>{a=(a*16807)%2147483647;return a/2147483647;};}

function soilSolid(z0,z1){
  const s=new Solid(),nx=170,nz=Math.round((z1-z0)*36),ink=sceneInk.soil;
  const X=i=>-halfLength+i/nx*2*halfLength,Z=j=>z0+j/nz*(z1-z0);
  const at=(i,j)=>[X(i),hill(X(i),Z(j)),Z(j)];
  const normal=([x,,z])=>{const e=.004,a=(hill(x+e,z)-hill(x-e,z))/(2*e),b=(hill(x,z+e)-hill(x,z-e))/(2*e),n=Math.hypot(a,1,b);return [-a/n,1/n,-b/n];};
  for(let i=0;i<nx;i++)for(let j=0;j<nz;j++){
    const q=[at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)];s.quad(...q,...q.map(normal),ink);
  }
  const wall=(a,b,n)=>{const low=p=>[p[0],bottomY,p[2]];s.quad(low(a),low(b),b,a,n,n,n,n,ink);};
  for(let i=0;i<nx;i++){wall(at(i,nz),at(i+1,nz),[0,0,1]);wall(at(i+1,0),at(i,0),[0,0,-1]);}
  for(let j=0;j<nz;j++){wall(at(0,j),at(0,j+1),[-1,0,0]);wall(at(nx,j+1),at(nx,j),[1,0,0]);}
  return s;
}
// Loose clods and pebbles, so the surface reads at close range.
function clodSolid(){
  const s=new Solid(),r=scatter(4211),inks=['#6d5038','#7b5b40','#5d4430','#9a8a76'].map(c=>paintOf(c,.95));
  for(let i=0;i<620;i++){
    const x=(r()*2-1)*2.7,z=i%3?-.34+r()*.42-.08:backZ+r()*(0-backZ),size=.0035+.012*r()**3;
    if(z>-.012)continue;
    s.within(mat.chain(mat.move(x,hill(x,z)+size*.25,z),mat.turnY(r()*6),mat.turnZ(r()),mat.size(size)),g=>g.lathe([[-.8,0],[-.5,.75],[.1,1],[.6,.62],[.8,0]],inks[Math.floor(r()*4)],7));
  }
  return s;
}
function leaflet(s,origin,yaw,pitch,length,width,shade){
  const ink=paintOf(shade,.6,0,'leaf');
  s.within(mat.chain(mat.move(...origin),mat.turnY(yaw),mat.turnZ(pitch)),g=>{
    const rows=[[0,0,0],[.32,1,.05],[.68,.72,.03],[1,0,-.10]].map(([t,w,y])=>[[t*length,y*length,-w*width/2],[t*length,y*length-.018*w,0],[t*length,y*length,w*width/2]]);
    for(let i=1;i<rows.length;i++)for(const [a,b,tilt] of [[0,1,.42],[1,2,-.42]]){
      const n=[.05,.9,tilt];g.quad(rows[i-1][a],rows[i][a],rows[i][b],rows[i-1][b],n,n,n,n,ink);
    }
  });
}
function plantSolid(s,x,z,seed){
  const r=scatter(seed),ground=hill(x,z),tall=.80+.22*r();
  s.within(mat.move(x+.03,ground-.02,z),g=>g.tube([[0,0,0],[.01*(r()-.5),tall+.12,0]],.006,sceneInk.cane,7));
  const stem=Array.from({length:7},(_,i)=>[x+.02*Math.sin(i*1.4+seed),ground+i/6*tall,z+.018*Math.cos(i*1.9+seed)]);
  s.tube(stem,t=>.008-.005*t,sceneInk.stem,7);
  const greens=['#5d7f3c','#6b8d45','#547537','#7a9b4e'];
  for(let k=0;k<19;k++){
    const t=.10+.88*k/18,i=Math.min(5,Math.floor(t*6)),p=stem[i].map((v,q)=>v+(stem[i+1][q]-v)*(t*6-i));
    const yaw=k*2.4+r()*.7,reach=(.25-.13*t)*(.82+.4*r()),drop=-.10-.35*r();
    s.within(mat.chain(mat.move(...p),mat.turnY(yaw),mat.turnZ(.30+.3*t)),g=>{
      const rib=Array.from({length:5},(_,i)=>[i/4*reach,drop*(i/4)**2*reach*2,0]);
      g.tube(rib,.0021,sceneInk.stem,4);
      for(let j=1;j<=4;j++)for(const side of [-1,1]){
        const q=rib[j].map((v,m)=>j===4?v:v),size=(.068+.03*r())*(1-.25*Math.abs(j-2.5)/2.5);
        leaflet(g,q,side*(j===4?.35:1.15)+.2*(r()-.5),-.18-.3*r(),size,size*.62,greens[Math.floor(r()*4)]);
      }
    });
  }
  for(let k=0;k<4;k++){
    const a=r()*6.28,y=ground+(.20+.42*r())*tall,ink=[sceneInk.red,sceneInk.red,sceneInk.orange,sceneInk.green][Math.floor(r()*4)];
    for(let j=0;j<3;j++)s.within(mat.chain(mat.move(x+.055*Math.cos(a)+.018*Math.cos(j*2.1),y-.028*j,z+.055*Math.sin(a)+.018*Math.sin(j*2.1)),mat.size(.8+.35*r())),g=>g.ball(.020,ink,12));
  }
}
function valveBody(s,frame){
  s.within(frame,g=>{
    g.lathe([[-.075,.040],[-.075,.056],[-.050,.056],[-.046,.049],[.046,.049],[.050,.056],[.075,.056],[.075,.040]],sceneInk.fitting,36);
    g.within(mat.chain(mat.turnX(Math.PI/2)),q=>q.lathe([[.03,.020],[.066,.020],[.066,0]],sceneInk.dark,20));
  });
}
function leverSolid(){
  const s=new Solid();
  s.lathe([[0,.020],[.014,.020],[.016,.017],[.016,0]],sceneInk.lever,22);
  s.within(mat.move(.055,.002,0),g=>g.slab(.130,.026,.011,.012,.003,sceneInk.lever,6));
  return s;
}
function plumbingSolids(){
  const y=fieldLine.pipeY,line=new Solid(),still=new Solid();
  line.tube(elbows([[-halfLength,.32,0],[-2.25,.32,0],[-2.25,y,0],[2.25,y,0],[2.25,.27,0]],.085),.040,sceneInk.pipe,28);
  const collar=(frame,k=1)=>still.within(frame,g=>g.lathe([[-.055*k,.040],[-.055*k,.0505],[-.045*k,.052],[.045*k,.052],[.055*k,.0505],[.055*k,.040]],sceneInk.fitting,32));
  const along=mat.turnZ(Math.PI/2);
  collar(mat.chain(mat.move(worldX(fieldLine.fittingAt),y,0),along),1.25);
  collar(mat.chain(mat.move(-2.25,-.08,0)));collar(mat.chain(mat.move(2.25,-.12,0)));
  collar(mat.chain(mat.move(-2.10,y,0),along),.7);collar(mat.chain(mat.move(2.10,y,0),along),.7);
  valveBody(still,mat.chain(mat.move(-2.50,.32,0),along));
  valveBody(still,mat.move(2.25,.14,0));
  // Gauge on the riser.
  still.within(mat.chain(mat.move(-2.25,.36,0)),g=>{
    g.tube([[0,-.02,0],[0,.08,0]],.009,sceneInk.steel,14);
    g.within(mat.chain(mat.move(0,.145,-.018),mat.turnX(Math.PI/2)),q=>{
      q.lathe([[0,0],[0,.068],[.004,.072],[.030,.072],[.035,.067],[.035,.062],[.031,.061]],sceneInk.steel,44);
      q.lathe([[.0305,.0615],[.031,.0615],[.031,0]],sceneInk.white,40);
      for(let i=0;i<=10;i++){const a=(-.75+i*.15)*Math.PI;q.within(mat.chain(mat.move(.050*Math.sin(a),.031,-.050*Math.cos(a)),mat.turnY(-a)),t=>t.box(.0024,i%5?.008:.014,.0008,sceneInk.dark,.0002));}
    });
  });
  // Header hose and one dripline per bed.
  still.tube(elbows([[2.25,.25,0],[2.25,.27,0],[2.25,.27,-.30],[2.25,.10,-.44],[2.25,.10,rowsZ[1]]],.07),.021,sceneInk.hose,14);
  for(const z of rowsZ){
    still.tube(Array.from({length:60},(_,i)=>{const x=2.25-i/59*4.8;return [x,hill(x,z+.05)+.010+(i===0?.02:0),z+.05];}),.0085,sceneInk.hose,8);
    for(let x=-2.4;x<2.1;x+=.4)still.within(mat.chain(mat.move(x,hill(x,z+.05)+.010,z+.05),along),g=>g.lathe([[-.018,.0085],[-.016,.0125],[.016,.0125],[.018,.0085]],sceneInk.dark,12));
  }
  return {line,still};
}
function columnSolid(){return new Solid().lathe([[0,.040],[.975,.040],[.992,.036],[1,.028],[1,0]],sceneInk.pin,36);}
function pinSolid(){
  const s=new Solid();
  s.tube([[0,-.05,0],[0,.150,0]],.0032,sceneInk.white,8);
  s.within(mat.move(0,.160,0),g=>g.ball(.0165,sceneInk.pin,20));
  return s;
}
const floorSolid=(size,y,x=0)=>{const s=new Solid(),n=[0,1,0];s.quad([x-size,y,-size],[x-size,y,size],[x+size,y,size],[x+size,y,-size],n,n,n,n,sceneInk.floor);return s;};

// The two layouts of the published lab rig, drawn schematically. The real testbed has 47 m of pipe.
function labSolid(){
  const s=new Solid(),pipe=paintOf('#7f8ca8',.32),r=.021,h=.17;
  s.within(mat.move(labX,0,0),g=>{
    for(const x of [-.86,.86]){
      g.within(mat.move(x,0,0),q=>q.slab(1.56,1.20,.055,.06,.008,sceneInk.plinth,10));
    }
    const run=(points,x)=>{
      g.within(mat.move(x,h,-.12),q=>{
        q.tube(elbows(points,.05),r,pipe,20);
        for(const p of points)q.within(mat.move(...p),t=>t.ball(r*1.5,sceneInk.fitting,16));
        for(const p of [points[0],points.at(-1)])q.tube([[p[0],-h+.05,p[2]],p],.009,sceneInk.steel,10);
      });
    };
    const tank=x=>g.within(mat.move(x,.055,-.12),q=>q.lathe([[0,.080],[.005,.085],[.24,.085],[.25,.078],[.25,.070],[.235,.068],[.235,0]],sceneInk.white,40));
    // Branched: one trunk, three dead ends.
    const a=-.86;tank(a-.60);
    run([[-.52,0,0],[.60,0,0]],a);
    for(const [x,z] of [[-.18,-.34],[.12,.30],[.42,-.34]])run([[x,0,0],[x,0,z]],a);
    // Looped: closed paths, so sound and water arrive from two sides.
    const b=.86;tank(b-.60);
    run([[-.52,0,0],[-.26,0,0]],b);
    run([[-.26,0,0],[-.26,0,-.34],[.60,0,-.34],[.60,0,.30],[-.26,0,.30],[-.26,0,0]],b);
    run([[.17,0,-.34],[.17,0,.30]],b);run([[-.26,0,0],[.60,0,0]],b);
  });
  return s;
}
function lampSolid(){
  const s=new Solid();
  s.lathe([[0,.052],[.012,.052],[.016,.048],[.016,.036],[.022,.034],[.022,0]],sceneInk.steel,32);
  s.within(mat.move(0,.030,0),g=>g.lathe([[-.008,.034],[.010,.034],[.026,.028],[.036,.015],[.039,0]],sceneInk.pin,32));
  return s;
}
export const labLamps=[-.86,.86].flatMap(x=>[-.57,-.19,.19,.57].map(dx=>[labX+x+dx,.055,.44]));

const clampTo=(v,a,b)=>Math.min(b,Math.max(a,v));
const ease=(from,to,dt,speed)=>from+(to-from)*(1-Math.exp(-dt*speed));
export const viewpoints={
  recorder:{at:[.195,.085,-.01],yaw:.36,pitch:.36,far:.86,extent:.42},
  plant:{at:[.16,.02,0],yaw:.30,pitch:.13,far:2.7,extent:1.7},
  line:{at:[0,.06,-.2],yaw:.10,pitch:.19,far:7.5,extent:3.6},
  hero:{at:[.02,-.04,-.2],yaw:.07,pitch:.15,far:4.45,extent:3.6},
  dig:{at:[.42,-.13,0],yaw:-.24,pitch:.12,far:4.3,extent:2.4},
  lab:{at:[labX,.08,.02],yaw:0,pitch:.72,far:4.7,extent:2.2}
};

// showcase: no dragging, a slight turn with the pointer, and a drawing that develops into the field.
export function fieldStage(canvas,drawDisplay,showcase=false){
  const gfx=studioRenderer(canvas),up=solid=>gfx.upload(solid);
  const plumbing=plumbingSolids(),plants=new Solid();
  rowsZ.forEach((z,row)=>{for(let i=0;i<12;i++)plantSolid(plants,-2.45+i*.41+row*.16,z,37+i*13+row*101);});
  const crack=new Solid();
  crack.within(mat.move(worldX(fieldLine.leakAt),fieldLine.pipeY,.0375),g=>{for(let i=0;i<5;i++)g.within(mat.chain(mat.move(-.018+i*.009,(i%2-.5)*.007,0),mat.turnZ((i%2?-1:1)*.7)),q=>q.box(.013,.006,.0032,sceneInk.dark,.0004));});
  const mesh={
    back:up(soilSolid(backZ,0)),front:up(soilSolid(0,frontZ)),line:up(plumbing.line),still:up(plumbing.still),plants:up(plants),clods:up(clodSolid()),
    lever:up(leverSolid()),needle:up(new Solid().box(.0035,.054,.002,paintOf('#2e3ae8',.5),.0005)),pin:up(pinSolid()),crack:up(crack),
    column:up(columnSolid()),
    drop:up(new Solid().ball(.0085,sceneInk.water,12)),floor:up(floorSolid(9,bottomY)),labFloor:up(floorSolid(9,0,labX)),lab:up(labSolid()),lamp:up(lampSolid())
  };
  const kit=recorderParts().map(({solid,...part})=>({...part,mesh:up(solid)}));
  const display=document.createElement('canvas');display.width=512;display.height=1080;
  // Target values come from the page. Shown values ease towards them.
  const want={view:'recorder',station:4,open:0,cut:0,state:'hold',scenario:'leak',scale:1,lamps:[],flag:-1,done:[],bars:null,moving:true};
  const now={x:worldX(4),hop:0,open:0,cut:0,scale:1,pressure:1,flow:0,leak:0,fit:0,pump:0,inlet:0,outlet:0,wet:0,lamps:Array(8).fill(0),pins:Array(fieldLine.stations).fill(0),bars:Array(fieldLine.stations).fill(0),reveal:showcase?-3.3:99};
  const eye=showcase?{...viewpoints.hero,at:[...viewpoints.hero.at],fresh:true,turn:0,tip:0,zoom:1}:{at:[...viewpoints.recorder.at],yaw:.95,pitch:.55,far:1.5,extent:.42,turn:0,tip:0,zoom:1};
  const spin={turn:0,tip:0,zoom:1};
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let frameId=0,last=0,clock=0,visible=true,stopped=false,view=null,displayAge=1,settled=0,fromX=now.x;
  const apart=()=>clampTo(1-(now.scale-1)/1.4,0,1);
  const kitFrame=()=>mat.chain(mat.move(now.x,hill(now.x,0)+.13*now.hop*now.scale,0),mat.size(now.scale));

  // Slow graphics get fewer pixels instead of fewer frames.
  let sharpness=1,pace=16,paced=0;
  function measure(gap){
    if(gap>250){paced=0;return;}
    pace+=(gap-pace)*.08;
    if(++paced>45&&pace>27&&sharpness>.5){sharpness=Math.max(.5,sharpness*.8);paced=0;pace=16;}
  }
  function resize(){
    const ratio=Math.min(devicePixelRatio||1,2)*sharpness,w=Math.round(canvas.clientWidth*ratio),h=Math.round(canvas.clientHeight*ratio);
    if(w&&h&&(canvas.width!==w||canvas.height!==h)){canvas.width=w;canvas.height=h;}
  }
  function step(dt){
    const jump=reduced.matches,to=(a,b,speed)=>jump?b:ease(a,b,dt,speed);
    const target=worldX(want.station);
    now.x=to(now.x,target,7);
    const left=Math.abs(target-now.x),whole=Math.max(.01,Math.abs(target-fromX));
    now.hop=jump?0:Math.sin(Math.PI*clampTo(1-left/whole,0,1))*(left>.004?1:0);
    if(left<.004)fromX=target;
    now.open=to(now.open,want.open,5);now.cut=to(now.cut,want.cut,3.2);now.scale=to(now.scale,want.scale,4);
    const wet=want.scenario==='leak',pressed=want.state!=='rest';
    now.pressure=to(now.pressure,pressed?1:0,3.4);now.flow=to(now.flow,want.state==='flow'?1:0,4);
    now.leak=to(now.leak,wet&&pressed?1:0,3.4);now.fit=to(now.fit,want.scenario==='fitting'&&want.state==='flow'?1:0,4);
    now.wet=to(now.wet,wet?1:0,1.6);now.pump=to(now.pump,1,3);
    now.inlet=to(now.inlet,want.state==='rest'?1:0,6);now.outlet=to(now.outlet,want.state==='hold'?1:0,6);
    now.lamps=now.lamps.map((v,i)=>to(v,want.lamps[i]?1:0,6));
    now.pins=now.pins.map((v,i)=>to(v,i===want.flag?1:want.done.includes(i)?.42:0,6));
    now.bars=now.bars.map((v,i)=>to(v,want.bars?.[i]??0,7));
    if(now.reveal<50){now.reveal+=dt*2.5;if(jump||now.reveal>3.4)now.reveal=99;}
    // Camera. Labs and field stand apart, so the page cross-fades and the camera jumps between them.
    const v=viewpoints[want.view],aspect=canvas.width/Math.max(1,canvas.height),fit=Math.max(1,1.5/aspect);
    const at=[...v.at],hero=want.view==='hero',wide=want.view==='line'||want.view==='lab';
    if(want.view==='recorder'||want.view==='plant')at[0]+=worldX(want.station);
    const far=v.far*(wide?fit*(want.view==='line'&&aspect<1.35?.94:1):hero?Math.max(1,Math.min(1.42,2.35/aspect)):Math.min(fit,1.7)),snap=jump||eye.fresh||Math.abs(at[0]-eye.at[0])>20;eye.fresh=false;
    const k=(a,b,s=3.1)=>snap?b:ease(a,b,dt,s);
    eye.at=eye.at.map((a,i)=>k(a,at[i]));eye.far=k(eye.far,far);eye.extent=k(eye.extent,v.extent,4);
    // On a narrow screen the line is seen at an angle, so it fills the height too.
    if(hero&&aspect<1.9)at[0]+=.34*clampTo((1.9-aspect)*1.4,0,1);
    const slant=want.view==='line'?clampTo((1.35-aspect)*1.6,0,1):0;
    eye.yaw=k(eye.yaw,v.yaw+.42*slant);eye.pitch=k(eye.pitch,v.pitch+.13*slant);
    eye.turn=k(eye.turn,spin.turn,11);eye.tip=k(eye.tip,spin.tip,11);eye.zoom=k(eye.zoom,spin.zoom,9);
  }
  function camera(){
    const yaw=eye.yaw+eye.turn,pitch=clampTo(eye.pitch+eye.tip,.03,1.45),far=eye.far*eye.zoom;
    const from=[eye.at[0]+far*Math.sin(yaw)*Math.cos(pitch),eye.at[1]+far*Math.sin(pitch),eye.at[2]+far*Math.cos(yaw)*Math.cos(pitch)];
    return {eye:from,matrix:mat.mul(mat.lens(.56,canvas.width/Math.max(1,canvas.height),Math.max(.05,far*.08),far*5+6),mat.look(from,eye.at))};
  }
  function parts(){
    const id=mat.id();
    if(eye.at[0]>20)return [
      {mesh:mesh.labFloor,model:id,casts:false},{mesh:mesh.lab,model:id},
      ...labLamps.map((p,i)=>({mesh:mesh.lamp,model:mat.move(...p),tint:[.030,.050,.80,now.lamps[i]]}))
    ];
    const list=[
      {mesh:mesh.floor,model:id,casts:false},{mesh:mesh.back,model:id},{mesh:mesh.line,model:id},{mesh:mesh.still,model:id},{mesh:mesh.plants,model:id},{mesh:mesh.clods,model:id},
      {mesh:mesh.front,model:mat.move(0,-1.02*now.cut,0),floor:bottomY,alpha:now.cut>.995?0:1},
      {mesh:mesh.lever,model:mat.chain(mat.move(-2.50,.32,.062),mat.turnX(Math.PI/2),mat.turnY(now.inlet*Math.PI/2))},
      {mesh:mesh.lever,model:mat.chain(mat.move(2.25,.14,.062),mat.turnX(Math.PI/2),mat.turnY(Math.PI/2*(1-now.outlet)))},
      {mesh:mesh.needle,model:mat.chain(mat.move(-2.25,.505,.0145),mat.turnZ((.62-1.24*now.pressure)*Math.PI),mat.move(0,.020,0),mat.turnX(Math.PI/2))},
      ...(want.bars?[]:now.pins).map((p,i)=>({mesh:mesh.pin,model:mat.move(worldX(i),hill(worldX(i),-.17),-.17),tint:[.030,.050,.80,p]}))
    ];
    now.bars.forEach((h,i)=>{
      if(h<.012)return;
      const x=worldX(i),lit=i===want.flag;
      list.push({mesh:mesh.column,model:[1,0,0,0, 0,h,0,0, 0,0,1,0, x,hill(x,-.17)-.01,-.17,1],tint:lit?[.030,.050,.80,1]:[.60,.64,.76,.75]});
    });
    if(now.wet>.5&&now.cut>.3){
      list.push({mesh:mesh.crack,model:id});
      for(let i=0;i<14;i++){
        const t=(clock*.9+i/14)%1,a=i*2.4,reach=.11*t*now.leak;
        if(now.leak>.05)list.push({mesh:mesh.drop,casts:false,model:mat.chain(mat.move(worldX(fieldLine.leakAt)+reach*Math.cos(a)*.75,fieldLine.pipeY-.006+reach*Math.sin(a)*.4-.16*t*t*now.leak,.042+.045*t),mat.size((1-t*.7)*now.leak))});
      }
    }
    const root=kitFrame();
    for(const part of kit)list.push({mesh:part.mesh,model:mat.chain(root,mat.move((part.apart??0)*apart(),part.lift*now.open,0),part.frame)});
    return list;
  }
  function draw(time){
    frameId=0;
    if(stopped||!visible)return;
    if(last)measure(time-last);
    const dt=Math.min(.05,(time-last)/1000||.016);last=time;
    if(want.moving&&!reduced.matches)clock+=dt;
    resize();step(dt);view=camera();
    if((displayAge+=dt)>.066){displayAge=0;drawDisplay(display,clock);gfx.setDisplay(display);}
    gfx.frame(parts(),view,{focus:eye.at[0]>20?eye.at:[eye.at[0],-.1,eye.at[2]],extent:Math.max(eye.extent,['line','hero'].includes(want.view)?3.6:0),time:clock,sway:want.moving?1:0,
      wet:now.wet,leakWave:now.leak*now.cut,fitWave:now.fit,pumpWave:now.pump*.62*now.cut,pressure:now.pressure,flowing:now.flow,reveal:now.reveal,
      leak:[worldX(fieldLine.leakAt),fieldLine.pipeY,0],fitting:[worldX(fieldLine.fittingAt),fieldLine.pipeY,0]});
    onFrame?.();
    // Keep drawing while something moves. With motion off, stop once the view has settled.
    settled=want.moving&&!reduced.matches?0:settled+1;
    if(settled<90)request();
  }
  function request(){if(!frameId&&visible&&!stopped)frameId=requestAnimationFrame(draw);}
  const wake=()=>{if(!frameId)last=0;settled=0;request();};
  let onFrame=null;
  const watch=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;wake();});watch.observe(canvas);
  const sized=new ResizeObserver(wake);sized.observe(canvas);
  const pointers=new Map();
  const turn=(dx,dy)=>{spin.turn+=dx;spin.tip=clampTo(spin.tip+dy,-1.1,1.3);wake();};
  const zoom=k=>{spin.zoom=clampTo(spin.zoom*k,.45,1.6);wake();};
  if(showcase){
    const area=canvas.parentElement;
    area.onpointermove=e=>{if(e.pointerType==='touch'||reduced.matches)return;const r=area.getBoundingClientRect();spin.turn=-.11*((e.clientX-r.left)/r.width-.5);spin.tip=.05*((e.clientY-r.top)/r.height-.5);wake();};
    area.onpointerleave=()=>{spin.turn=spin.tip=0;wake();};
  }else canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY]);};
  if(!showcase)canvas.onpointermove=e=>{
    const before=pointers.get(e.pointerId);if(!before)return;
    const spread=()=>{const [a,b]=[...pointers.values()];return Math.hypot(a[0]-b[0],a[1]-b[1]);};
    if(pointers.size===2){const old=spread();pointers.set(e.pointerId,[e.clientX,e.clientY]);zoom(clampTo(old/Math.max(1,spread()),.8,1.25));return;}
    turn(-(e.clientX-before[0])*.007,(e.clientY-before[1])*.006);pointers.set(e.pointerId,[e.clientX,e.clientY]);
  };
  canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>pointers.delete(e.pointerId);
  if(!showcase)canvas.onkeydown=e=>{
    const arrows={ArrowLeft:[.16,0],ArrowRight:[-.16,0],ArrowUp:[0,.12],ArrowDown:[0,-.12]}[e.key];
    if(arrows){e.preventDefault();turn(...arrows);}
    if(e.key==='+'||e.key==='=')zoom(.88);
    if(e.key==='-')zoom(1.14);
  };
  return {
    set(change){Object.assign(want,change);if(change.view)Object.assign(spin,{turn:0,tip:0,zoom:1});wake();},
    zoom,reset(){Object.assign(spin,{turn:0,tip:0,zoom:1});wake();},
    each(fn){onFrame=fn;},
    // Page position of a point in the scene, or in the recorder's own frame.
    place(point,inKit=false){
      if(!view)return null;
      const w=inKit?mat.point(kitFrame(),point):[...point,1],[x,y,,d]=mat.point(view.matrix,w);
      return d>0?[(x/d*.5+.5)*canvas.clientWidth,(.5-y/d*.5)*canvas.clientHeight]:null;
    },
    anchor(name){
      const lifts={battery:.030,pi:.066,converter:.066,lid:.112},[x,y,z]=recorderAnchors[name];
      return this.place([x+(name==='phone'?.075*apart():0),y+(lifts[name]??0)*now.open,z],true);
    },
    worldX,
    barTop(i){const x=worldX(i);return [x,hill(x,-.17)+now.bars[i],-.17];},
    stop(){stopped=true;cancelAnimationFrame(frameId);watch.disconnect();sized.disconnect();gfx.stop();}
  };
}
