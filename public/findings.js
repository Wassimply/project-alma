// Result figures that can be explored. Values come from results/pipes and results/survey.
const shiftTop=36,shiftKinds=['leak','demand','layout'];
export const findingView={group:'all',repeat:2};
// Stack dots that would overlap, working out from the middle line.
function dotRows(values,gap){
  const placed=[];
  return values.map((v,i)=>[v,i]).sort((a,b)=>a[0]-b[0]).map(([v,i])=>{
    let level=0;
    while(placed.some(p=>p.level===level&&Math.abs(p.v-v)<gap))level=level>0?-level:-level+1;
    placed.push({v,level});return {v,i,level};
  }).sort((a,b)=>a.i-b.i);
}
export function shiftFigure(w,movements,format){
  const m=movements[findingView.group],X=v=>`${(100*v/shiftTop).toFixed(2)}%`;
  return `<fieldset class="segmented pills"><legend>${w.groupLabel}</legend><div>${Object.entries(w.groups).map(([key,name])=>`<button type="button" data-group="${key}" aria-pressed="${key===findingView.group}">${name}</button>`).join('')}</div></fieldset>
    <figure class="strip"><figcaption>${w.unit}</figcaption>
    ${shiftKinds.map((kind,k)=>{const dots=dotRows(m.values[kind],.95);return `<div class="strip-row ${kind}"><span>${w.shiftRows[k]}</span>
      <div class="strip-track" style="--rows:${Math.max(...dots.map(d=>Math.abs(d.level)))}" dir="ltr" role="img" aria-label="${w.shiftRows[k]}: ${w.median} ${format(m[kind].median.toFixed(1))} dB, ${format(m[kind].low.toFixed(1))}–${format(m[kind].high.toFixed(1))} dB">
        ${dots.map(d=>`<i style="left:${X(d.v)};--level:${d.level}" title="${format(d.v)} dB"></i>`).join('')}
        <b style="left:${X(m[kind].median)}"></b></div>
      <bdi>${format(m[kind].median.toFixed(1))}<small> dB</small></bdi></div>`;}).join('')}
    <div class="strip-row strip-scale" aria-hidden="true"><span></span><div class="strip-axis" dir="ltr">${[0,10,20,30].map(v=>`<span style="left:${X(v)}">${v}</span>`).join('')}</div><span></span></div>
    <p class="strip-count" aria-live="polite">${w.shiftCount(m.layout_exceeds_leak,m.check.same_leak_layout_exceeds,m.comparisons)}</p>
    <p class="fine">${w.each}. ${w.shiftNote}</p></figure>`;
}
export function lampFigure(w,tests){
  return `<figure class="lamps"><figcaption>${w.lampUnit}</figcaption>
    ${tests.map((r,k)=>`<div class="lamp-row"><span>${w.lampRows[k]}</span><div role="img" aria-label="${w.lampKey[0]}: ${r.false_alarms} / ${r.controls}">${Array.from({length:r.controls},(_,i)=>`<i class="${i<r.false_alarms?'on':''}" style="--turn:${k*4+i}"></i>`).join('')}</div><bdi>${r.false_alarms} / ${r.controls}</bdi></div>`).join('')}
    <div class="lamp-keys"><span><i class="on"></i>${w.lampKey[0]}</span><span><i></i>${w.lampKey[1]}</span></div></figure>`;
}
export function repeatFigure(w,survey,format){
  const row=survey.repeat[findingView.repeat],keys=['held','irrigating','single'];
  return `<figure class="repeat"><label for="repeat-spread">${w.repeatLabel}<output for="repeat-spread" dir="ltr">${format(row.repeat)} dB</output></label>
    <input type="range" id="repeat-spread" min="0" max="${survey.repeat.length-1}" step="1" value="${findingView.repeat}" aria-valuetext="${format(row.repeat)} dB">
    <div class="repeat-ends" aria-hidden="true"><span dir="ltr">${format(survey.repeat[0].repeat)} dB</span><span dir="ltr">${format(survey.repeat.at(-1).repeat)} dB</span></div>
    <div class="repeat-grids">${keys.map((key,i)=>{const n=Math.round(100*row[key].located);
      return `<div class="${key}"><div class="hundred" aria-hidden="true">${Array.from({length:100},(_,k)=>`<i${k<n?' class="on"':''}></i>`).join('')}</div>
        <strong>${w.repeatRules[2-i]}</strong><span>${w.repeatCount(n)}</span></div>`;}).join('')}</div>
    <p class="fine">${w.repeatNote}</p></figure>`;
}
// Change values in place, so dots and columns move instead of being rebuilt.
export function mountFindings(root,w,pipes,survey,format){
  const shiftBox=root.querySelector('#shift'),repeatBox=root.querySelector('#repeat');
  if(shiftBox){
    shiftBox.onclick=e=>{
      const b=e.target.closest('[data-group]');if(!b)return;
      const before=[...shiftBox.querySelectorAll('.strip-track :is(i,b)')].map(n=>[n.style.left,n.style.getPropertyValue('--level')]);
      findingView.group=b.dataset.group;shiftBox.innerHTML=shiftFigure(w,pipes.movements,format);
      const after=[...shiftBox.querySelectorAll('.strip-track :is(i,b)')].map(n=>[n,n.style.left,n.style.getPropertyValue('--level')]);
      after.forEach(([n],i)=>{n.style.left=before[i][0];n.style.setProperty('--level',before[i][1]);});
      shiftBox.offsetWidth;   // commit the old places before moving on
      after.forEach(([n,left,level])=>{n.style.left=left;n.style.setProperty('--level',level);});
      shiftBox.querySelector(`[data-group="${findingView.group}"]`).focus({preventScroll:true});
    };
    shiftBox.innerHTML=shiftFigure(w,pipes.movements,format);
  }
  if(repeatBox){
    repeatBox.innerHTML=repeatFigure(w,survey,format);
    repeatBox.oninput=e=>{
      findingView.repeat=Number(e.target.value);
      const row=survey.repeat[findingView.repeat],value=`${format(row.repeat)} dB`;
      repeatBox.querySelector('output').textContent=value;e.target.setAttribute('aria-valuetext',value);
      for(const key of ['held','irrigating','single']){
        const n=Math.round(100*row[key].located),box=repeatBox.querySelector('.'+key);
        box.querySelectorAll('i').forEach((dot,i)=>dot.classList.toggle('on',i<n));
        box.querySelector('span').textContent=w.repeatCount(n);
      }
    };
  }
  const quiz=root.querySelector('.quiz');
  if(quiz)quiz.onclick=e=>{
    const pick=e.target.closest('[data-pick]')?.dataset.pick;
    if(!pick&&!e.target.closest('#hide-answer'))return;
    quiz.querySelector('.quiz-answer').hidden=!pick;
    quiz.querySelectorAll('[data-pick]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.pick===pick)));
    if(pick)quiz.querySelector('.quiz-verdict').textContent=pick==='B'?w.pumpRight:w.pumpWrong;
    else quiz.querySelector('[data-pick]').focus();
  };
}
