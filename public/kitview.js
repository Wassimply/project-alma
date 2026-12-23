import {Solid,mat} from './solids.js';
import {studioRenderer} from './light.js';
import {fieldKitParts,fieldKitAnchors,fieldKitRise,drawFieldSheet} from './fieldkit.js';
// The proposed field kit. Drag to turn it, open the cases, or pick a part to move closer.
export const kitHold=(v,a,b)=>Math.min(b,Math.max(a,v)),kitEase=(a,b,dt,speed)=>a+(b-a)*(1-Math.exp(-dt*speed));
// Drag, pinch, arrow keys and zoom buttons for a 3D view. It changes spin and calls wake.
export function turntable(root,canvas,spin,wake,onReset){
  const turn=(dx,dy)=>{spin.turn+=dx;spin.tip=kitHold(spin.tip+dy,-.45,.8);wake();},zoom=v=>{spin.zoom=kitHold(spin.zoom*v,.4,1.4);wake();};
  const fingers=new Map(),spread=()=>{const [a,b]=[...fingers.values()];return Math.hypot(a[0]-b[0],a[1]-b[1]);};
  canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);fingers.set(e.pointerId,[e.clientX,e.clientY]);};
  canvas.onpointermove=e=>{
    const before=fingers.get(e.pointerId);if(!before)return;
    if(fingers.size===2){const old=spread();fingers.set(e.pointerId,[e.clientX,e.clientY]);zoom(kitHold(old/Math.max(1,spread()),.8,1.25));return;}
    turn(-(e.clientX-before[0])*.007,(e.clientY-before[1])*.005);fingers.set(e.pointerId,[e.clientX,e.clientY]);
  };
  canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>fingers.delete(e.pointerId);
  canvas.onkeydown=e=>{
    const arrows={ArrowLeft:[.16,0],ArrowRight:[-.16,0],ArrowUp:[0,.1],ArrowDown:[0,-.1]}[e.key];
    if(arrows){e.preventDefault();turn(...arrows);}
    if(e.key==='+'||e.key==='=')zoom(.88);if(e.key==='-')zoom(1.14);
  };
  root.querySelectorAll('[data-zoom]').forEach(b=>b.onclick=()=>zoom(Number(b.dataset.zoom)));
  root.querySelector('[data-recentre]').onclick=()=>{Object.assign(spin,{turn:0,tip:0,zoom:1});onReset?.();wake();};
}
const kitWide={at:[.02,.02,0],yaw:.3,pitch:.66,far:1.95};
export function mountKit(root,w,rtl){
  const canvas=root.querySelector('canvas'),marks=root.querySelector('.stage-marks'),opener=root.querySelector('#kit-open'),buttons=[...root.querySelectorAll('[data-part]')];
  const still=matchMedia('(prefers-reduced-motion: reduce)'),names=Object.keys(w.kitParts);
  const flat=()=>{root.classList.add('flat');opener.hidden=true;buttons.forEach(b=>{b.disabled=true;b.setAttribute('aria-pressed','false');});};
  let gfx;
  try{gfx=studioRenderer(canvas);}catch(error){console.warn(error);flat();return ()=>{};}
  const parts=fieldKitParts(),meshes=new Map(),n=[0,1,0];
  for(const part of parts)if(!meshes.has(part.solid))meshes.set(part.solid,gfx.upload(part.solid));
  const plane=new Solid();plane.quad([-6,0,-6],[-6,0,6],[6,0,6],[6,0,-6],n,n,n,n,[1,1,1,1,0,4]);
  const ground=gfx.upload(plane);
  const sheet=document.createElement('canvas');sheet.width=512;sheet.height=1126;
  const showSheet=()=>{drawFieldSheet(sheet,w.sheet,rtl);gfx.setDisplay(sheet);};showSheet();document.fonts?.ready.then(()=>{if(!stopped){showSheet();wake();}});
  let open=0,wantOpen=0,picked='',frame=0,last=0,settled=0,visible=true,stopped=false,view=null;
  const spin={turn:0,tip:0,zoom:1},look={...kitWide,at:[...kitWide.at],turn:0,tip:0,zoom:1,fresh:true};
  const labels=names.map(key=>{const node=document.createElement('span');node.textContent=w.kitParts[key][0];marks.append(node);return node;});
  const spot=key=>{const [x,y,z]=fieldKitAnchors[key];return [x,y+(fieldKitRise[key]??0)*open,z];};
  function draw(time){
    frame=0;if(stopped||!visible)return;
    const dt=Math.min(.05,(time-last)/1000||.016),jump=still.matches||look.fresh;last=time;
    const ratio=Math.min(devicePixelRatio||1,2),W=Math.round(canvas.clientWidth*ratio),H=Math.round(canvas.clientHeight*ratio);
    if(W&&H&&(canvas.width!==W||canvas.height!==H)){canvas.width=W;canvas.height=H;}
    const k=(a,b,s=3)=>jump?b:kitEase(a,b,dt,s),aspect=canvas.width/Math.max(1,canvas.height);
    open=still.matches?wantOpen:k(open,wantOpen,3.4);
    const near=picked?spot(picked):null,at=near?[near[0]*.92,.03+.04*open,near[2]*.92]:[kitWide.at[0],kitWide.at[1]+.03*open,kitWide.at[2]];
    look.at=look.at.map((v,i)=>k(v,at[i]));look.far=k(look.far,(near?1.02:kitWide.far)*kitHold(1.62/aspect,.9,1.5));
    look.turn=k(look.turn,spin.turn,10);look.tip=k(look.tip,spin.tip,10);look.zoom=k(look.zoom,spin.zoom,9);look.fresh=false;
    const yaw=kitWide.yaw+look.turn,pitch=kitHold(kitWide.pitch+look.tip,.12,1.45),far=look.far*look.zoom;
    const eye=[look.at[0]+far*Math.sin(yaw)*Math.cos(pitch),look.at[1]+far*Math.sin(pitch),look.at[2]+far*Math.cos(yaw)*Math.cos(pitch)];
    view={eye,matrix:mat.mul(mat.lens(.46,aspect,.05,12),mat.look(eye,look.at))};
    gfx.frame([{mesh:ground,model:mat.id(),casts:false},...parts.map(p=>({mesh:meshes.get(p.solid),model:mat.mul(mat.move(0,p.lift*open,0),p.frame)}))],view,{focus:[0,.05,0],extent:.72,time:0,sway:0,reveal:99});
    const boxes=labels.map((node,i)=>{
      const [x,y,,d]=mat.point(view.matrix,[...spot(names[i]),1]),half=node.offsetWidth/2,tall=node.offsetHeight;
      return {node,half,tall,on:picked?picked===names[i]:canvas.clientWidth>460,x:kitHold((x/d*.5+.5)*canvas.clientWidth,half+8,canvas.clientWidth-half-8),y:(.5-y/d*.5)*canvas.clientHeight-12-tall};
    });
    // Move a label up until it is clear of those already placed.
    const placed=[];
    for(const box of [...boxes].sort((a,b)=>b.y-a.y)){
      for(let tries=0;box.on&&tries<6;tries++){const hit=placed.find(p=>Math.abs(p.x-box.x)<p.half+box.half+4&&Math.abs(p.y-box.y)<box.tall+4);if(!hit)break;box.y=hit.y-box.tall-5;}
      if(box.on)placed.push(box);
      box.node.style.opacity=box.on?1:0;box.node.className=box.on&&picked?'call':'';
      box.node.style.transform=`translate(${(box.x-box.half).toFixed(1)}px,${Math.max(2,box.y).toFixed(1)}px)`;
    }
    if(++settled<130)frame=requestAnimationFrame(draw);
  }
  const wake=()=>{settled=0;if(!frame&&visible&&!stopped){last=performance.now();frame=requestAnimationFrame(draw);}};
  const watch=new IntersectionObserver(([e])=>{visible=e.isIntersecting;wake();}),sized=new ResizeObserver(wake);watch.observe(canvas);sized.observe(canvas);
  const pick=key=>{picked=picked===key?'':key;Object.assign(spin,{turn:0,tip:0,zoom:1});buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.part===picked)));wake();};
  buttons.forEach(b=>b.onclick=()=>pick(b.dataset.part));
  opener.onclick=()=>{wantOpen=wantOpen?0:1;opener.textContent=wantOpen?w.kitClose:w.kitOpen;opener.setAttribute('aria-pressed',String(!!wantOpen));wake();};
  turntable(root,canvas,spin,wake,()=>{if(picked)pick(picked);});
  canvas.addEventListener('webglcontextlost',()=>{stopped=true;flat();},{once:true});
  return ()=>{stopped=true;cancelAnimationFrame(frame);watch.disconnect();sized.disconnect();gfx.stop();};
}
