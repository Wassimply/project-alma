import {fieldStage,fieldLine,labLamps} from './scene.js';
import {surveyDefaults,seededRandom,walkLine,readLine} from './survey.js';

const tourViews=['recorder','plant','line','line','dig','lab'];
export const markers=Array.from({length:fieldLine.stations},(_,i)=>Number((i*fieldLine.spacing).toFixed(1)));
const buried={leak:{leakAt:markers[fieldLine.leakAt]},sound:{},fitting:{fittingAt:markers[fieldLine.fittingAt]}};
// Seed 2 gives the most common outcome of 500 seeds in every scenario. See test/survey.test.js.
export const firstNoise=2;
// The same model sizes the study in evals/survey/plan.js.
export function tourReadings(scenario,noise=firstNoise){
  return walkLine(buried[scenario],markers,{placement:surveyDefaults.placement,repeat:surveyDefaults.repeat},seededRandom(noise));
}
export function tourVerdicts(scenario,rows){
  return [['flow',true],['irrigating',false],['change',false]].map(([key,local])=>{
    const r=readLine(rows,key,surveyDefaults.threshold,local),x=rows[r.best].x;
    const outcome=!r.flagged?(scenario==='leak'?'misses':'quiet'):scenario==='leak'&&Math.abs(r.best-fieldLine.leakAt)<=1?'finds':'wrong';
    return {key,x,station:r.best,outcome,scores:r.scores};
  });
}
export const wholeDb=v=>`${Math.round(v)||0} dB`;
const segmented=(name,label,entries,current)=>`<fieldset class="segmented"><legend>${label}</legend><div>${entries.map(([value,text])=>
  `<button type="button" data-${name}="${value}" aria-pressed="${String(value)===String(current)}">${text}</button>`).join('')}</div></fieldset>`;

// Two small plots share one row of markers: levels above, difference from the line's own middle below.
function levelChart(w,rows,walked,station,scores,format){
  const X=i=>34+i*36.5,Y=v=>104-(v+4)*2.95,Z=v=>214-Math.max(-3,v)*3.6;
  const path=key=>rows.slice(0,walked).map((r,i)=>(i?'L':'M')+X(i)+' '+Y(r[key]).toFixed(1)).join('');
  const best=scores?scores.indexOf(Math.max(...scores)):-1,limit=surveyDefaults.threshold,flagged=scores&&scores[best]>limit;
  return `<svg class="levels" viewBox="0 0 350 246" role="img" aria-label="${w.level}. ${w.change}">
    ${[0,10,20,30].map(v=>`<path d="M26 ${Y(v)}H342" class="gridline"/><text x="20" y="${Y(v)+3.5}" text-anchor="end">${v}</text>`).join('')}
    <path d="${path('rest')}" class="trace at-rest"/><path d="${path('hold')}" class="trace pressed"/>
    ${rows.slice(0,walked).map((r,i)=>`<circle cx="${X(i)}" cy="${Y(r.rest)}" r="3.2" class="dot at-rest"/><circle cx="${X(i)}" cy="${Y(r.hold)}" r="3.6" class="dot pressed"/>`).join('')}
    <path d="M26 ${Z(0)}H342" class="axis"/>
    ${scores?scores.map((v,i)=>`<path class="${flagged&&i===best?'bar flagged':'bar'}" d="M${X(i)-8} ${Z(0)}V${Z(v)+(v>0?3:-3)}q0 ${v>0?-3:3} 3 ${v>0?-3:3}h10q3 0 3 ${v>0?3:-3}V${Z(0)}Z"/>`).join('')
      +`<path d="M26 ${Z(limit)}H342" class="limit"/><text x="342" y="${Z(limit)-5}" text-anchor="end">${w.limit}</text>`:''}
    ${markers.map((x,i)=>`<g data-marker="${i}" class="${i===station?'here':''}"><rect x="${X(i)-18}" y="0" width="36" height="246"/><text x="${X(i)}" y="240" text-anchor="middle">${format(x)}</text></g>`).join('')}
  </svg>`;
}

export function phoneDisplay(screen,time,{rtl,moving,state,level,name,place}){
  const c=screen.getContext('2d'),W=screen.width,H=screen.height;
  c.direction=rtl?'rtl':'ltr';
  const font=(size,weight=500)=>c.font=`${weight} ${size}px Geist,Arial,sans-serif`,edge=rtl?W-40:40;
  c.fillStyle='#fff';c.fillRect(0,0,W,H);c.textAlign='start';c.fillStyle='#171818';
  font(30,700);c.fillText('ALMA',edge,92);
  c.fillStyle='#737474';font(29);c.fillText(place,edge,158);
  c.fillStyle='#171818';font(50,600);c.fillText(name,edge,220);
  c.fillStyle='#f3f4f6';c.beginPath();c.roundRect(28,262,W-56,330,22);c.fill();
  const loud=Math.min(1,10**((level-24)/20))*.9+.05;
  c.strokeStyle=state==='rest'?'#737474':'#2e3ae8';c.lineWidth=3.4;c.beginPath();
  for(let x=0;x<=W-84;x+=2){
    const t=time*2.1+x*.055,y=(Math.sin(t*3.1)+.7*Math.sin(t*7.3+1)+.5*Math.sin(t*13.7+2)+.35*Math.sin(t*23.1))*.42*(.65+.35*Math.sin(t*.61));
    c[x?'lineTo':'moveTo'](42+x,427-y*150*loud);
  }
  c.stroke();
  c.fillStyle='#171818';font(112,600);c.textAlign='center';c.direction='ltr';c.fillText(wholeDb(level),W/2,742);
  c.fillStyle='#e8e8e8';c.beginPath();c.roundRect(40,806,W-80,12,6);c.fill();
  c.fillStyle='#2e3ae8';c.beginPath();c.roundRect(40,806,Math.max(12,(W-80)*(moving?(time/6)%1:.6)),12,6);c.fill();
  c.beginPath();c.arc(W/2,930,58,0,7);c.fill();c.fillStyle='#fff';c.beginPath();c.roundRect(W/2-19,911,38,38,7);c.fill();
}

export function mountTour(root,words,pipes,rtl,format){
  const w=words.tour,$=s=>root.querySelector(s),canvas=$('canvas'),panel=$('.stage-panel'),marks=$('.stage-marks');
  const duration=$('#duration'),size=$('#payload-size');
  duration.oninput=()=>{const n=Number(duration.value)*2000;const local=v=>v.toLocaleString(document.documentElement.lang);size.innerHTML=`<bdi>${duration.value} s</bdi>  ·  <bdi>${local(n)} ${words.samples}</bdi>  ·  <bdi>${local(n*3/1000)} ${w.kb}</bdi>`;};
  duration.oninput();
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const tour={step:0,scenario:'leak',state:'hold',station:4,open:false,split:1,noise:firstNoise,walked:0,walking:false,moving:!reduced};
  const showMotion=()=>{const b=root.querySelector('#motion');b.classList.toggle('stopped',!tour.moving);b.title=tour.moving?w.pause:w.play;b.setAttribute('aria-label',b.title);};
  showMotion();$('#motion').hidden=reduced;
  let rows=tourReadings(tour.scenario,tour.noise),stage=null,timer=0;

  // The phone shows the same reading as the panel.
  const display=(screen,time)=>phoneDisplay(screen,time,{rtl,moving:tour.moving,state:tour.state,level:rows[tour.station][tour.state],name:w.states[tour.state],place:`${w.marker} ${tour.station+1} · ${format(markers[tour.station])} m`});
  const flagNow=()=>{
    if(tour.step<4||tour.walked<markers.length)return -1;
    const v=tourVerdicts(tour.scenario,rows)[2];return ['finds','wrong'].includes(v.outcome)?v.station:-1;
  };
  function push(extra={}){
    const lamps=tour.step===5?labLamps.map((_,i)=>pipes.alarms[tour.split][i*5]==='1'):[];
    stage?.set({station:tour.station,open:tour.open&&tour.step===0?1:0,cut:tour.step===0?0:1,state:tour.state,scenario:tour.scenario,scale:tour.step===0?1:2.4,
      lamps,flag:flagNow(),done:tour.step>=2?Array.from({length:tour.walked},(_,i)=>i):[],moving:tour.moving,...extra});
  }
  const labels=()=>{
    if(!stage)return [];
    const l=w.labels,x=stage.worldX,y=fieldLine.pipeY;
    if(tour.step===0)return [['probe',l.probe,-1],['phone',l.phone,2],...(tour.open?[['lid',l.lid,-1],['pi',l.pi,-1],['converter',l.converter,1],['battery',l.battery,1]]:[['case',l.lid,3]])].map(([k,text,side])=>({text,at:()=>stage.anchor(k),side}));
    const here=(text,point,tone='',side=0)=>({text,at:()=>stage.place(point),tone,side});
    if(tour.step===5)return [...[-.86,.86].map((dx,i)=>here(w.tank[i],[40+dx,.42,-.62])),...labLamps.map((p,i)=>here((canvas.clientWidth<760?w.shortDemands:w.demands)[i%4],[p[0],p[1]-.05,p[2]+.13],'small'))];
    const list=tour.step===1?[here(l.pipe,[x(tour.station)-.42,y-.14,.04])]:
      [here(l.inlet,[-2.42,.62,0]),here(l.outlet,[2.42,.46,0]),here(l.pump,[-2.62,-.12,0],'small')];
    if(tour.scenario==='leak'&&tour.step>1)list.push(here(l.leak,[x(fieldLine.leakAt),y-.17,.04]));
    if(tour.scenario==='fitting'&&tour.step>1)list.push(here(l.fitting,[x(fieldLine.fittingAt),y-.12,.04]));
    if(flagNow()>=0)list.push(here(l.dig,[x(flagNow()),.34,-.17],'call'));
    return list;
  };
  let shown=[];
  function placeLabels(){
    shown.forEach(({at,node,side})=>{
      const p=at(),half=side===-1||side===1?0:node.offsetWidth/2;
      if(p&&side===-1)p[0]=Math.max(p[0],node.offsetWidth+36);
      node.hidden=false;node.style.visibility=!p||p[0]<half+4||p[0]>canvas.clientWidth-half-4||p[1]<8||p[1]>canvas.clientHeight-6?'hidden':'';
      if(p)node.style.transform=`translate(${p[0].toFixed(1)}px,${p[1].toFixed(1)}px) translate(${side===-1?'-100%':side===1?'0':'-50%'},${side===2?'calc(-100% - 8px)':side===3?'12px':'-50%'})`;
    });
  }
  function drawLabels(){
    shown=labels().map(label=>{const node=document.createElement('span');node.textContent=label.text;node.className=[label.tone??'',label.side===-1?'before':label.side===1?'after':''].join(' ').trim();return {...label,node};});
    marks.replaceChildren(...shown.map(l=>l.node));placeLabels();
  }
  function controls(){
    if(tour.step===0)return `<button type="button" class="secondary" id="open-case" aria-pressed="${tour.open}">${tour.open?w.closeCase:w.openCase}</button>
      <dl class="specs">${w.specs.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`;
    const slider=`<label class="slide">${w.marker} <bdi id="marker-name">${tour.station+1}</bdi><input id="marker" type="range" min="1" max="${markers.length}" value="${tour.station+1}"></label>`;
    if(tour.step===1)return slider;
    const meter=`<figure class="state-bars"><figcaption>${w.marker} ${tour.station+1} · <bdi>${format(markers[tour.station])} m</bdi></figcaption>${Object.entries(w.states).map(([key,name])=>{
      const v=rows[tour.station][key];return `<div class="${key===tour.state?'on':''}"><span>${name}</span><i dir="ltr"><b style="width:${Math.max(1,Math.min(100,v*3.1)).toFixed(1)}%"></b></i><bdi>${wholeDb(v)}</bdi></div>`;}).join('')}<small>${w.level}</small></figure>`;
    if(tour.step===5){
      const r=pipes.tests[tour.split];
      return segmented('split',w.splitLabel,w.splits.map((s,i)=>[i,s]),tour.split)+`<p class="outcome-line" aria-live="polite"><b>${w.lampCount(r.false_alarms,r.controls)}</b><span>${w.leakCount(r.detected,r.leaks)}</span></p><a class="textLink" href="#research/pipes">${words.cases}</a>`;
    }
    const states=segmented('state',w.stateLabel,Object.entries(w.states),tour.state);
    if(tour.step<4)return states+meter+`<p class="fine">${w.simulated}</p>`;
    const done=tour.walked===markers.length,verdicts=done?tourVerdicts(tour.scenario,rows):null;
    return segmented('scenario',w.scenarioLabel,Object.entries(w.scenarios),tour.scenario)
      +`<div class="line walk"><button type="button" class="primary" id="walk" aria-disabled="${tour.walking}">${tour.walking?w.walking:w.walk}</button><button type="button" class="secondary" id="noise" aria-disabled="${tour.walking}">${w.again}</button></div>`
      +`<figure class="readings-plot"><figcaption><span class="key water"><i></i>${w.states.hold}</span><span class="key pressure"><i></i>${w.states.rest}</span></figcaption>
        <small>${w.level}</small>${levelChart(w,rows,tour.walked,tour.station,verdicts?.[2].scores,format)}<small>${w.change}</small></figure>`+(done?slider:'')
      +(verdicts?`<dl class="verdicts" aria-live="polite">${verdicts.map((v,i)=>`<div class="${v.outcome}"><dt>${w.rules[i]}</dt><dd>${['finds','wrong'].includes(v.outcome)?w[v.outcome](format(v.x)):w[v.outcome]}</dd></div>`).join('')}</dl>
        <details><summary>${w.table}</summary><table><thead><tr>${w.columns.map(c=>`<th scope="col">${c}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr><th scope="row"><bdi>${format(r.x)} m</bdi></th>${[r.hold,r.rest,r.change].map(v=>`<td dir="ltr">${format(v.toFixed(1))}</td>`).join('')}</tr>`).join('')}</tbody></table></details>`:'')
      +`<p class="fine">${w.simulated}</p>`;
  }
  function draw(){
    // The panel is rebuilt, so put the focus back on the same control afterwards.
    const i=tour.step,active=panel.contains(document.activeElement)?document.activeElement:null;
    const kind=active&&['state','scenario','split'].find(k=>active.dataset[k]!=null),key=active&&(active.id?'#'+active.id:kind&&`[data-${kind}="${active.dataset[kind]}"]`);
    panel.innerHTML=`<div class="stage-text"><h2>${w.heads[i]}</h2><p>${w.texts[i]}</p></div><div class="stage-controls">${controls()}</div>
      <div class="stage-steps"><button type="button" class="textLink" id="previous" ${i?'':'disabled'}>${w.back}</button><button type="button" class="secondary" id="next" ${i<5?'':'disabled'}>${w.next}</button></div>`;
    for(const b of root.querySelectorAll('[data-step]'))Number(b.dataset.step)===i?b.setAttribute('aria-current','step'):b.removeAttribute('aria-current');
    $('.stage-note').textContent=i===0?w.trueScale:i===5?w.schematic:w.scale;
    if(active){const same=key&&panel.querySelector(key);(same&&!same.disabled?same:panel.querySelector('#next:enabled,#previous:enabled')).focus({preventScroll:true});}
    drawLabels();push();
  }
  function goto(step){
    cancelWalk();
    const lab=(tour.step===5)!==(step===5);
    tour.step=step;
    if(step===2)tour.state='hold';
    if(step===3)tour.state='rest';
    if(step<2){tour.station=4;tour.state=step?'rest':'hold';}
    if(step===4){tour.state='hold';if(!tour.walked)tour.walked=0;}
    if(step===2||step===3){
      tour.station=fieldLine.leakAt;
      if(tour.scenario!=='leak'){tour.scenario='leak';rows=tourReadings('leak',tour.noise);tour.walked=0;}
    }
    draw();push({view:tourViews[step]});
    if(lab&&!reduced)canvas.animate([{opacity:0},{opacity:1}],{duration:420,easing:'ease-out'});
    if(step===4&&!tour.walked)walk();
  }
  function cancelWalk(){clearTimeout(timer);if(tour.walking){tour.walking=false;tour.walked=markers.length;}}
  function walk(){
    clearTimeout(timer);
    if(reduced||!stage){tour.walked=markers.length;tour.station=fieldLine.stations-1;draw();return;}
    tour.walking=true;tour.walked=0;tour.station=0;tour.state='hold';draw();push({view:'line'});
    const wait=(ms,fn)=>timer=setTimeout(fn,ms);
    const visit=()=>{
      tour.state='hold';push();
      wait(520,()=>{tour.state='rest';push();wait(300,()=>{
        tour.walked=tour.station+1;
        if(tour.walked===markers.length){
          tour.walking=false;tour.state='hold';
          const flag=flagNow();if(flag>=0)tour.station=flag;
          draw();push({view:tour.scenario==='sound'||flag<0?'line':'dig'});return;
        }
        // Redraw only the chart, so the panel keeps its focus and clicks.
        tour.station++;panel.querySelector('.readings-plot svg').outerHTML=levelChart(w,rows,tour.walked,tour.station,null,format);visit();
      });});
    };
    wait(700,visit);
  }
  const restart=()=>{rows=tourReadings(tour.scenario,tour.noise);walk();};
  root.onclick=e=>{
    const b=e.target.closest('button,[data-marker]');if(!b||!root.contains(b))return;
    const d=b.dataset,focus=b.id?'#'+b.id:null;
    if(d.step)goto(Number(d.step));
    else if(d.state){tour.state=d.state;draw();panel.querySelector(`[data-state="${d.state}"]`)?.focus();}
    else if(d.scenario){tour.scenario=d.scenario;restart();panel.querySelector(`[data-scenario="${d.scenario}"]`)?.focus();}
    else if(d.split){tour.split=Number(d.split);draw();panel.querySelector(`[data-split="${d.split}"]`)?.focus();}
    else if(d.marker&&!tour.walking){tour.station=Number(d.marker);draw();}
    else if(b.id==='open-case'){tour.open=!tour.open;draw();}
    else if(b.getAttribute('aria-disabled')==='true')return;
    else if(b.id==='walk')restart();
    else if(b.id==='noise'){tour.noise++;restart();}
    else if(b.id==='next')goto(tour.step+1);
    else if(b.id==='previous')goto(tour.step-1);
    else if(b.id==='motion'){tour.moving=!tour.moving;showMotion();push();}
    else if(d.zoom)stage?.zoom(Number(d.zoom));
    else if(b.id==='recentre')stage?.reset();
    if(focus&&!root.contains(document.activeElement))root.querySelector(focus)?.focus();
  };
  root.oninput=e=>{if(e.target.id==='marker'){tour.station=Number(e.target.value)-1;$('#marker-name').textContent=tour.station+1;
    panel.querySelectorAll('[data-marker]').forEach((g,i)=>g.classList.toggle('here',i===tour.station));drawLabels();push();}};
  const flat=()=>{stage?.stop();stage=null;root.classList.add('flat');$('.stage-fallback').hidden=false;};
  try{stage=fieldStage(canvas,display);stage.each(placeLabels);canvas.addEventListener('webglcontextlost',flat,{once:true});}
  catch(error){console.warn(error);flat();}
  document.fonts?.ready.then(()=>stage&&push());
  draw();
  return ()=>{clearTimeout(timer);stage?.stop();};
}
