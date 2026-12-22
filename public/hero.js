import {setMark} from './mark.js';
import {fieldStage,fieldLine} from './scene.js';
import {markers,phoneDisplay,tourReadings,tourVerdicts,wholeDb} from './tour.js';
// The landing scene plays the survey: listen under pressure, listen at rest, then raise the difference at every marker.
const heroRows=tourReadings('leak'),heroResult=tourVerdicts('leak',heroRows)[2];
const heroHeights=heroResult.scores.map(v=>.02+Math.max(0,v)*.034);
const heroTimes=[4200,3600,9*340+5600];

export function mountHero(root,w,tour,rtl,format){
  const canvas=root.querySelector('canvas'),marks=root.querySelector('.stage-marks'),toggle=root.querySelector('.lead-toggle');
  const buttons=[...root.querySelectorAll('[data-phase]')],reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const show={phase:reduced?2:0,station:fieldLine.leakAt,state:'hold',raised:reduced?markers.length:0,playing:!reduced};
  let stage=null,timers=[],stopped=false,visible=true;
  const label=(tone='')=>{const node=document.createElement('span');node.className=tone;marks.append(node);return node;};
  const leak=label(),call=label('call');
  call.textContent=w.columnLabel(format(Math.round(heroResult.scores[heroResult.station])));
  function place(){
    const at=(node,point,on,lift)=>{
      const p=on&&stage.place(point),half=node.offsetWidth/2;
      node.style.opacity=p?1:0;
      if(p)node.style.transform=`translate(${Math.min(Math.max(p[0],half+8),canvas.clientWidth-half-8).toFixed(1)}px,${p[1].toFixed(1)}px) translate(-50%,${lift})`;
    };
    leak.textContent=show.state==='rest'?w.quietLabel:w.leakLabel;
    at(leak,[stage.worldX(fieldLine.leakAt),fieldLine.pipeY-.10,.04],true,'0');
    at(call,stage.barTop(heroResult.station),show.phase===2&&show.raised===markers.length,'calc(-100% - 10px)');
  }
  function push(){
    setMark(show.state==='rest'?0:1);
    stage?.set({view:'hero',station:show.station,cut:1,scale:2.1,state:show.state,scenario:'leak',moving:show.playing,
      bars:markers.map((_,i)=>show.phase===2&&i<show.raised?heroHeights[i]:0),
      flag:show.phase===2&&show.raised===markers.length?heroResult.station:-1});
  }
  const later=(ms,fn)=>timers.push(setTimeout(fn,ms));
  function enter(phase){
    timers.forEach(clearTimeout);timers=[];
    buttons.forEach(b=>b.setAttribute('aria-pressed','false'));root.offsetWidth;   // restart the progress bar
    show.phase=phase;show.state=phase===1?'rest':'hold';show.raised=0;
    show.station=phase===2?0:fieldLine.leakAt;
    buttons.forEach((b,i)=>{b.setAttribute('aria-pressed',String(i===phase));b.style.setProperty('--time',heroTimes[phase]+'ms');});
    if(phase===2){
      if(!show.playing){show.raised=markers.length;show.station=heroResult.station;}
      else markers.forEach((_,i)=>later(500+i*340,()=>{show.station=i;show.raised=i+1;if(i===markers.length-1)show.station=heroResult.station;push();}));
    }
    if(show.playing)later(heroTimes[phase],()=>enter((phase+1)%3));
    push();
  }
  function play(on){
    show.playing=on;root.classList.toggle('paused',!on);
    toggle.setAttribute('aria-label',on?w.pause:w.play);toggle.title=on?w.pause:w.play;
    enter(show.phase);
  }
  buttons.forEach((b,i)=>b.onclick=()=>{show.playing=false;show.phase=i;play(false);});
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
      stage=fieldStage(canvas,(screen,time)=>phoneDisplay(screen,time,{rtl,moving:show.playing,state:show.state,level:heroRows[show.station][show.state],
        name:tour.states[show.state],place:`${tour.marker} ${show.station+1} · ${format(markers[show.station])} m`}),true);
      stage.each(place);watch.observe(canvas);
      canvas.addEventListener('webglcontextlost',()=>{stage?.stop();stage=null;root.classList.add('flat');},{once:true});
    }catch(error){console.warn(error);root.classList.add('flat');}
    play(show.playing);
    document.fonts?.ready.then(()=>!stopped&&push());
  },30));
  return ()=>{stopped=true;cancelAnimationFrame(start);timers.forEach(clearTimeout);watch.disconnect();stage?.stop();setMark(1);};
}
