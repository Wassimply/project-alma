import {Solid,mat} from './solids.js';
import {studioRenderer} from './light.js';
import {caseParts,caseArrow,caseLift,caseFeet} from './sensorcase.js';
import {turntable,kitHold} from './kitview.js';
// The sensor case goes together in five steps: set, clamp, close, level, listen. The last movement is exaggerated.
export const caseTimes=[5.4,4.4,4.6,5.4,8.6];                       // seconds
export const caseStarts=caseTimes.map((_,i)=>caseTimes.slice(0,i).reduce((a,b)=>a+b,0)),caseLength=caseTimes.reduce((a,b)=>a+b,0);
const scRun=(t,a,b)=>{const x=kitHold((t-a)/(b-a),0,1);return x*x*x*(x*(x*6-15)+10);},scBump=(t,a,b)=>scRun(t,a,a+.35)*(1-scRun(t,b-.35,b));
// Where every moving layer should be at time t. 1 is lifted away, 0 is in place.
export function casePose(t){
  const [,clamp,close,level,listen]=caseStarts,pose={};
  [.8,2.0,3.2].forEach((a,i)=>{pose['sensor'+i]=1-scRun(t,a,a+1.4);});
  [.2,.75,1.3].forEach((a,i)=>{pose['clamp'+i]=1-scRun(t,clamp+a,clamp+a+1.2);pose['clampScrew'+i]=1-scRun(t,clamp+a+.9,clamp+a+2.4);});
  pose.lid=1-scRun(t,close+.2,close+1.9);
  for(let i=0;i<6;i++)pose['lidScrew'+i]=1-scRun(t,close+1.4+i*.14,close+3.2+i*.14);
  pose.roll=scRun(t,level+.1,level+.9)*(1-scRun(t,level+1.3,level+3.2));
  pose.pitch=scRun(t,level+.1,level+.9)*(1-scRun(t,level+3.0,level+4.6));
  pose.ghost=scRun(t,listen,listen+.8);
  const all=scRun(t,listen+7.6,listen+8.1);
  for(let i=0;i<3;i++)pose['axis'+i]=Math.max(scBump(t,listen+.9+i*2.2,listen+3.1+i*2.2),all);
  return pose;
}
const scShake=t=>{const u=t-caseStarts[4]-.9,i=Math.floor(u/2.2);return u<0||i>2?null:[i,Math.sin((u-i*2.2)*2*Math.PI*1.364)*scBump(u-i*2.2,0,2.2)];};
// The case is drawn five times larger than life, so that it is about as big in the scene as the field kit.
const scSize=5,scAxes=[[0,1,0],[1,0,0],[0,0,1]],scBlue=[.022,.036,.80],scPale=[.36,.40,.48],scTilt=[.075,.030];
const scArrows=[mat.mul(mat.move(-.021,.123,.019),mat.turnZ(Math.PI/2)),mat.move(-.014,.099,-.023),mat.mul(mat.move(.024,.099,.012),mat.turnY(Math.PI/2))];
const scViews=[
  {at:.112,yaw:-.46,pitch:.40,far:3.0},{at:.088,yaw:-.30,pitch:.62,far:2.72},{at:.070,yaw:-.52,pitch:.52,far:2.62},{at:.042,yaw:-.62,pitch:.40,far:2.25},{at:.056,yaw:-.40,pitch:.80,far:2.30}];
const scHeld=[[-.021,.068,.019],[-.014,.056,-.023],[.024,.056,.012]];   // label points above the three sensors
export function mountCase(root,w){
  const canvas=root.querySelector('canvas'),marks=root.querySelector('.stage-marks'),toggle=root.querySelector('.lead-toggle'),buttons=[...root.querySelectorAll('[data-step]')],bars=buttons.map(b=>b.querySelector('i'));
  const still=matchMedia('(prefers-reduced-motion: reduce)').matches,flat=()=>{root.classList.add('flat');buttons.forEach((b,i)=>{b.disabled=true;b.setAttribute('aria-pressed','false');bars[i].style.scale='0 1';});};
  let gfx;
  try{gfx=studioRenderer(canvas);}catch(error){console.warn(error);flat();return ()=>{};}
  const parts=caseParts(),meshes=new Map(),n=[0,1,0],plane=new Solid();
  for(const part of parts)if(!meshes.has(part.solid))meshes.set(part.solid,gfx.upload(part.solid));
  plane.quad([-6,0,-6],[-6,0,6],[6,0,6],[6,0,-6],n,n,n,n,[1,1,1,1,0,4]);
  const ground=gfx.upload(plane),arrow=gfx.upload(caseArrow());
  const spin={turn:0,tip:0,zoom:1},look={turn:0,tip:0,zoom:1,...scViews[0]};
  let clock=still?caseLength:0,until=caseLength,step=still?4:0,playing=!still,pose=casePose(clock),frame=0,last=0,settled=0,visible=false,stopped=false,fresh=true;
  const end=i=>caseStarts[i]+caseTimes[i]-.02;
  // Labels: words, the steps that show them, the point they belong to, and whether they are lit.
  const lifted=(p,does,i)=>[p[0],p[1]+pose[does+i]*caseLift[does],p[2]],names=[w.caseMarks.upright,w.caseMarks.east,w.caseMarks.north];
  const labels=[
    ...names.map((text,i)=>({text,show:()=>step===0&&i===[0,1,2].find(k=>pose['sensor'+k]>.06),at:()=>lifted(scHeld[i],'sensor',i)})),
    {text:w.caseMarks.clamp,show:()=>step===1,at:()=>lifted([.024,.060,-.006],'clamp',2)},
    {text:w.caseMarks.bubble,show:()=>step===3,at:()=>[0,.104,0]},{text:w.caseMarks.bolt,show:()=>step===3,at:()=>[caseFeet[1][0],.066,caseFeet[1][1]]},
    ...names.map((text,i)=>({text,lit:true,show:()=>step===4&&pose['axis'+i]>.5,at:()=>[[-.021,.153,.019],[-.044,.103,-.023],[.024,.103,.042]][i]}))
  ].map(label=>{const node=document.createElement('span');node.textContent=label.text;if(label.lit)node.className='call';marks.append(node);return {...label,node};});
  const mark=()=>buttons.forEach((b,i)=>{b.setAttribute('aria-pressed',String(i===step));if(i!==step)bars[i].style.scale='0 1';});
  function draw(time){
    frame=0;if(stopped||!visible)return;
    const dt=Math.max(0,Math.min(.25,(time-last)/1000||.016));last=time;   // a slow device drops frames but keeps the pace
    const running=clock<until||playing;
    if(running){
      clock=Math.min(until,clock+dt);if(!playing&&clock>=until)shown(false);
      if(playing&&clock>=caseLength)clock=0;
      const now=Math.max(0,caseStarts.findLastIndex(s=>clock>=s));if(now!==step){step=now;mark();}
    }
    bars[step].style.scale=`${kitHold((clock-caseStarts[step])/(caseTimes[step]-.02),0,1).toFixed(3)} 1`;
    const ease=(a,b,speed)=>fresh||still?b:a+(b-a)*(1-Math.exp(-dt*speed)),goal=casePose(clock);
    let moving=0;for(const key in goal){moving=Math.max(moving,Math.abs(goal[key]-pose[key]));pose[key]=ease(pose[key],goal[key],7);}
    const ratio=Math.min(devicePixelRatio||1,2),W=Math.round(canvas.clientWidth*ratio),H=Math.round(canvas.clientHeight*ratio);
    if(W&&H&&(canvas.width!==W||canvas.height!==H)){canvas.width=W;canvas.height=H;}
    const aspect=canvas.width/Math.max(1,canvas.height),wide=scViews[step];
    for(const key of ['at','yaw','pitch'])look[key]=ease(look[key],wide[key],1.9);
    look.far=ease(look.far,wide.far*kitHold(.98/aspect,1,1.5),1.9);
    look.turn=ease(look.turn,spin.turn,10);look.tip=ease(look.tip,spin.tip,10);look.zoom=ease(look.zoom,spin.zoom,9);fresh=false;
    const yaw=look.yaw+look.turn,pitch=kitHold(look.pitch+look.tip,.08,1.45),far=look.far*look.zoom,at=[0,look.at*scSize,.02];
    const view={eye:[far*Math.sin(yaw)*Math.cos(pitch),at[1]+far*Math.sin(pitch),at[2]+far*Math.cos(yaw)*Math.cos(pitch)]};
    view.matrix=mat.mul(mat.lens(.46,aspect,.05,12),mat.look(view.eye,at));
    const shake=still?null:scShake(clock),push=shake?scAxes[shake[0]].map(v=>v*shake[1]*.0034*(running?1:0)):[0,0,0];
    const world=mat.mul(mat.size(scSize),mat.move(...push)),roll=pose.roll*scTilt[0],pitched=pose.pitch*scTilt[1];
    const lean=mat.chain(world,mat.turnZ(roll),mat.turnX(pitched));
    // Each bolt reaches the ground from its own height. One full turn moves it one millimetre.
    const reach=caseFeet.map(([x,z])=>-(x*Math.sin(roll)-z*Math.sin(pitched)));
    const place=p=>{
      const up=p.lift*(pose[p.does+(p.does==='lid'?'':p.n)]??0),local=
        p.does==='foot'?mat.chain(mat.move(0,reach[p.n],0),p.frame,mat.turnY(reach[p.n]*1000*2*Math.PI)):
        p.does.endsWith('Screw')?mat.chain(mat.move(0,up,0),p.frame,mat.turnY(up*300)):
        p.name==='bubble'?mat.chain(mat.move(-Math.sin(roll)*-.085,up,-Math.sin(pitched)*.085),p.frame):
        up?mat.mul(mat.move(0,up,0),p.frame):p.frame;
      const clear=p.does==='lid'||p.does==='lidScrew'?1-.86*pose.ghost:1;
      return {mesh:meshes.get(p.solid),model:mat.mul(p.does==='cable'?world:lean,local),alpha:clear,casts:clear>.6,tint:p.does==='sensor'?[...scBlue,.92*pose['axis'+p.n]]:p.does==='clamp'?[...scPale,.92*pose.ghost]:undefined};
    };
    const arrows=scArrows.map((m,i)=>({mesh:arrow,model:mat.mul(mat.size(scSize),m),alpha:pose.ghost*(.10+.90*pose['axis'+i]),casts:false}));
    gfx.frame([{mesh:ground,model:mat.mul(world,mat.id()),casts:false},...parts.map(place),...arrows],view,{focus:[0,.42,0],extent:.98,time:0,sway:0,reveal:99});
    const boxes=labels.map(({node,show,at:spot})=>{
      const p=spot(),[x,y,,d]=mat.point(view.matrix,[p[0]*scSize,p[1]*scSize,p[2]*scSize,1]),half=node.offsetWidth/2,tall=node.offsetHeight;
      return {node,half,tall,on:show(),x:kitHold((x/d*.5+.5)*canvas.clientWidth,half+8,Math.max(half+8,canvas.clientWidth-half-8)),y:(.5-y/d*.5)*canvas.clientHeight-10-tall};
    });
    const placed=[];
    for(const box of [...boxes].sort((a,b)=>b.y-a.y)){
      for(let tries=0;box.on&&tries<6;tries++){const hit=placed.find(p=>Math.abs(p.x-box.x)<p.half+box.half+4&&Math.abs(p.y-box.y)<box.tall+4);if(!hit)break;box.y=hit.y-box.tall-5;}
      if(box.on)placed.push(box);
      box.node.style.opacity=box.on?1:0;box.node.style.transform=`translate(${(box.x-box.half).toFixed(1)}px,${Math.max(2,box.y).toFixed(1)}px)`;
    }
    settled=running||moving>.002?0:settled+1;
    if(settled<150)frame=requestAnimationFrame(draw);
  }
  const wake=()=>{settled=0;if(!frame&&visible&&!stopped){last=performance.now();frame=requestAnimationFrame(draw);}};
  const shown=on=>{root.classList.toggle('paused',!on);toggle.setAttribute('aria-label',on?w.pause:w.play);toggle.title=on?w.pause:w.play;};
  function play(on){
    playing=on;shown(on);
    until=on?caseLength:clock;if(on&&clock>=caseLength-.1)clock=0;mark();wake();
  }
  // Picking a step plays it once and then holds. On a phone the model may be off screen by then, so bring it back.
  buttons.forEach((b,i)=>b.onclick=()=>{play(false);step=i;clock=still?end(i):caseStarts[i];until=end(i);shown(clock<until);mark();if(!visible)canvas.scrollIntoView({block:'nearest',behavior:still?'auto':'smooth'});wake();});
  toggle.onclick=()=>play(!(playing||clock<until));
  turntable(root,canvas,spin,wake);
  const watch=new IntersectionObserver(([e])=>{visible=e.isIntersecting;wake();},{threshold:.3}),sized=new ResizeObserver(wake);watch.observe(canvas);sized.observe(canvas);
  canvas.addEventListener('webglcontextlost',()=>{stopped=true;flat();},{once:true});
  play(playing);
  return ()=>{stopped=true;cancelAnimationFrame(frame);watch.disconnect();sized.disconnect();gfx.stop();};
}
