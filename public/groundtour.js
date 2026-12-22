import {setMark} from './mark.js';
import {groundStage,groundHoles,groundStations} from './ground.js';
import {paintGroundMap,rockColors} from './groundmaps.js';
// What the valley shows for each way of looking. Water appears only beside a borehole.
const quiet={layer:'',inferred:0,cells:0,sounding:0,listening:0,gear:'',drill:[0,0,0]};
const groundLooks={
  height:{view:'land',layer:'height'},green:{view:'land',layer:'green'},radar:{view:'land',layer:'radar'},rock:{view:'cut',layer:'rock',inferred:1},
  electrodes:{view:'cut',gear:'electrodes',cells:1.1},loop:{view:'point',gear:'loop',sounding:1},listener:{view:'point',gear:'listener',listening:1},borehole:{view:'deep',drill:[1,1,1]}
};
const faceZ=.72;
// Labels: words, place in the scene, and when they may show.
const groundLabels=w=>{
  const m=w.marks,hole=(i,text)=>[text,[groundHoles[i].x,groundHoles[i].bottom-.10,faceZ],n=>n.drill[i]>.985,'center'];
  return [
    [m.unknown,[-.2,-.62,faceZ],n=>n.seen>.8&&n.inferred<.2&&n.cells<.05&&n.sounding<.05&&n.listening<.2&&Math.max(...n.drill)<.02,'center'],
    [m.inferred,[-.05,-.40,faceZ],n=>n.inferred>.75,'center'],
    [m.clay,[-1.36,-.37,faceZ],n=>n.cells>.62,'center'],[m.salt,[1.42,-.80,faceZ],n=>n.cells>.95,'center'],
    [m.rock,[groundStations.listening+.05,-.72,faceZ],n=>n.listening>.8,'center'],
    hole(0,m.dry),hole(1,m.fresh),hole(2,m.salty)
  ];
};
function labelLayer(box,canvas,labels){
  const nodes=labels.map(([text])=>{const node=document.createElement('span');node.textContent=text;box.append(node);return node;});
  return (stage,now)=>labels.forEach(([,point,when],i)=>{
    const p=when(now)&&stage.place(point),node=nodes[i],half=node.offsetWidth/2;
    node.style.opacity=p?1:0;
    if(p)node.style.transform=`translate(${Math.min(Math.max(p[0],half+8),canvas.clientWidth-half-8).toFixed(1)}px,${Math.min(p[1],canvas.clientHeight-22).toFixed(1)}px) translate(-50%,-50%)`;
  });
}
// The opening scene: from above, rock map, on the ground, borehole.
const groundTimes=[9200,6000,8200,9000];
export function mountGroundHero(root,w){
  const canvas=root.querySelector('canvas'),marks=root.querySelector('.stage-marks'),toggle=root.querySelector('.lead-toggle'),buttons=[...root.querySelectorAll('[data-phase]')];
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches,show={phase:reduced?3:0,playing:!reduced};
  let stage=null,timers=[],stopped=false,visible=true;
  const later=(ms,fn)=>timers.push(setTimeout(fn,ms)),set=change=>stage?.set({...quiet,seen:3.4,...change,moving:show.playing});
  function enter(phase,first){
    timers.forEach(clearTimeout);timers=[];
    buttons.forEach(b=>b.setAttribute('aria-pressed','false'));root.offsetWidth;           // restart the progress bar
    show.phase=phase;setMark(phase===3?1:0);
    buttons.forEach((b,i)=>{b.setAttribute('aria-pressed',String(i===phase));b.style.setProperty('--time',groundTimes[phase]+'ms');});
    if(phase===0){
      if(show.playing){if(!first)set({view:'land',seen:-3.4});later(first?0:900,()=>set({view:'land'}));later(first?4700:5600,()=>set({view:'land',layer:'green'}));}
      else set({view:'land',layer:'green'});
    }
    if(phase===1)set(groundLooks.rock);
    if(phase===2)set(groundLooks.electrodes);
    if(phase===3){
      if(show.playing)[[1,0,0],[1,1,0],[1,1,1]].forEach((drill,i)=>later(i*1100,()=>set({view:'deep',drill})));
      else set(groundLooks.borehole);
    }
    if(show.playing)later(groundTimes[phase],()=>enter((phase+1)%4));
  }
  function play(on,first){
    show.playing=on;root.classList.toggle('paused',!on);
    toggle.setAttribute('aria-label',on?w.pause:w.play);toggle.title=on?w.pause:w.play;enter(show.phase,first);
  }
  buttons.forEach((b,i)=>b.onclick=()=>{show.phase=i;play(false);});
  toggle.onclick=()=>play(!show.playing);
  const watch=new IntersectionObserver(([entry])=>{
    if(entry.isIntersecting===visible)return;
    visible=entry.isIntersecting;
    if(show.playing)visible?enter(show.phase):timers.forEach(clearTimeout);
  });
  // Words first. The scene is built once they are on screen.
  const start=requestAnimationFrame(()=>setTimeout(()=>{
    if(stopped)return;
    try{
      stage=groundStage(canvas,{showcase:true,paintMap:paintGroundMap});
      const place=labelLayer(marks,canvas,groundLabels(w));stage.each(now=>place(stage,now));watch.observe(canvas);
      canvas.addEventListener('webglcontextlost',()=>{stage?.stop();stage=null;root.classList.add('flat');},{once:true});
    }catch(error){console.warn(error);root.classList.add('flat');}
    play(show.playing,true);
  },30));
  return ()=>{stopped=true;cancelAnimationFrame(start);timers.forEach(clearTimeout);watch.disconnect();stage?.stop();setMark(1);};
}
// The same valley on the Earth and Sense pages, one layer or method at a time.
export function mountGroundExplorer(root,w,kind){
  const box=root.querySelector('.explore'),canvas=box.querySelector('canvas'),text=box.querySelector('.explore-text'),buttons=[...box.querySelectorAll('[data-show]')];
  let stage=null;
  const words=key=>{
    if(kind==='sense'){const [name,does,not,reach]=w.methods[key];return `<h2>${name}</h2><dl><div><dt>${w.layerShows}</dt><dd>${does}</dd></div><div><dt>${w.layerLimit}</dt><dd>${not}</dd></div><div><dt>${w.reach}</dt><dd>${reach}</dd></div></dl>`;}
    const [name,does,not]=w.layers[key],keys=w.layerKey[key];
    const legend=key==='rock'?`<ul class="map-key">${keys.map((k,i)=>`<li><i style="background:${[rockColors.loose,rockColors.bedded,rockColors.hard,'#c0261f'][i]}"${i===3?' class="fault"':''}></i>${k}</li>`).join('')}</ul>`:`<div class="map-ramp ${key}"><span>${keys[0]}</span><i aria-hidden="true"></i><span>${keys[1]}</span></div>`;
    return `<h2>${name}</h2>${legend}<dl><div><dt>${w.layerShows}</dt><dd>${does}</dd></div><div><dt>${w.layerLimit}</dt><dd>${not}</dd></div></dl>`;
  };
  const choose=key=>{buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.show===key)));text.innerHTML=words(key);stage?.set({...quiet,seen:3.4,...groundLooks[key],moving:true});};
  const first=buttons[0].dataset.show;
  try{
    stage=groundStage(canvas,{paintMap:paintGroundMap});
    const place=labelLayer(box.querySelector('.stage-marks'),canvas,groundLabels(w));stage.each(now=>place(stage,now));
    stage.jump({...quiet,view:groundLooks[first].view});
    canvas.addEventListener('webglcontextlost',()=>{stage?.stop();stage=null;box.classList.add('flat');},{once:true});
  }catch(error){console.warn(error);box.classList.add('flat');}
  buttons.forEach(b=>b.onclick=()=>choose(b.dataset.show));
  box.querySelectorAll('[data-zoom]').forEach(b=>b.onclick=()=>stage?.zoom(Number(b.dataset.zoom)));
  box.querySelector('[data-recentre]').onclick=()=>stage?.reset();
  choose(first);
  return ()=>stage?.stop();
}
