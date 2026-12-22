// Evidence figures drawn from results/pipes and results/survey.
const spanPercent=(v,top)=>`${(100*v/top).toFixed(2)}%`;
export function movementFigure(w,movement,format){
  const top=25,rows=['leak','demand','layout'];
  return `<figure class="movement"><figcaption>${w.moveChart}</figcaption>
    ${rows.map((key,i)=>{const r=movement[key];return `<div class="move-row ${key==='layout'?'main':''}"><span>${w.moveRows[i]}<small>${w.pairs(r.pairs)}</small></span>
      <div class="move-track" dir="ltr" title="${format(r.low)} – ${format(r.high)} dB"><i style="left:${spanPercent(r.low,top)};width:${spanPercent(r.high-r.low,top)}"></i><b style="left:${spanPercent(r.median,top)}"></b></div>
      <bdi>${format(r.median.toFixed(1))} dB</bdi></div>`;}).join('')}
    <div class="move-row move-scale" aria-hidden="true"><span></span><div class="move-axis" dir="ltr">${[0,5,10,15,20,25].map(v=>`<span style="left:${spanPercent(v,top)}">${v}</span>`).join('')}</div><span></span></div>
    <p class="fine">${w.moveNote}</p></figure>`;
}
export function planFigure(w,survey,format){
  const X=v=>46+v*78,Y=v=>196-v*176,rows=survey.repeat,keys=['held','irrigating','single'];
  const line=key=>rows.map((r,i)=>(i?'L':'M')+X(r.repeat).toFixed(1)+' '+Y(r[key].located).toFixed(1)).join('');
  return `<figure class="plan-plot"><figcaption>${w.planChart}</figcaption>
    <svg viewBox="0 0 540 236" role="img" aria-label="${w.planChart}" dir="ltr">
      ${[0,.25,.5,.75,1].map(v=>`<path d="M46 ${Y(v)}H514" class="gridline"/><text x="38" y="${Y(v)+4}" text-anchor="end">${v*100}%</text>`).join('')}
      <path d="M${X(2)} ${Y(1)}V${Y(0)}" class="limit"/>
      ${[...keys].reverse().map(key=>`<path d="${line(key)}" class="trace ${key}"/>${rows.map(r=>`<circle cx="${X(r.repeat)}" cy="${Y(r[key].located)}" r="4" class="dot ${key}"><title>${format(r.repeat)} dB · ${format((100*r[key].located).toFixed(1))}%</title></circle>`).join('')}`).join('')}
      ${[1,2,3,4,5,6].map(v=>`<text x="${X(v)}" y="216" text-anchor="middle">${v}</text>`).join('')}
    </svg>
    <small class="axis-name">${w.planAxis}</small>
    <div class="plan-keys">${[2,1,0].map((r,i)=>`<span class="${keys[i]}"><i></i>${w.rules[r]}</span>`).join('')}</div>
    <p class="fine">${w.planNote}</p></figure>`;
}
export const evidenceView={sensor:'H',layout:0,demand:1,defect:1};
export function spectrumFigure(w,spectra,format){
  const v=evidenceView,group=spectra[v.sensor];
  const lines=[['other',group[1-v.layout][v.demand][0],w.otherIntact],['intact',group[v.layout][v.demand][0],w.intact],['leak',group[v.layout][v.demand][v.defect],w.leaking]];
  const all=group.flat(3),low=Math.floor(Math.min(...all)/20)*20,high=Math.ceil(Math.max(...all)/20)*20;
  const X=i=>52+i*56,Y=d=>18+(high-d)/(high-low)*186,bands=['8','16','32','64','125','250','500','1k','2k'];
  const pick=(name,label,list,current)=>`<label>${label}<select data-pick="${name}">${list.map(([value,text])=>`<option value="${value}" ${String(value)===String(current)?'selected':''}>${text}</option>`).join('')}</select></label>`;
  return `<div class="spectrum-tools">${pick('sensor',w.sensorLabel,Object.entries(w.sensors),v.sensor)}${pick('layout',w.layoutLabel,w.tank.map((t,i)=>[i,t]),v.layout)}
      ${pick('demand',w.demandLabel,w.demands.map((t,i)=>[i,t]),v.demand)}${pick('defect',w.defectLabel,w.defects.map((t,i)=>[i+1,t]),v.defect)}</div>
    <figure class="spectrum"><div class="plan-keys">${lines.map(([key,,text])=>`<span class="${key}"><i></i>${text}</span>`).join('')}</div>
    <small>${w.spectrumUnit}</small>
    <svg viewBox="0 0 520 240" role="img" aria-label="${w.spectrumTitle}" dir="ltr">
      ${Array.from({length:(high-low)/20+1},(_,i)=>high-20*i).map(d=>`<path d="M44 ${Y(d)}H508" class="gridline"/><text x="38" y="${Y(d)+4}" text-anchor="end">${d}</text>`).join('')}
      ${lines.map(([key,values])=>`<path class="trace ${key}" d="${values.map((d,i)=>(i?'L':'M')+X(i)+' '+Y(d).toFixed(1)).join('')}"/>${values.map((d,i)=>`<circle class="dot ${key}" cx="${X(i)}" cy="${Y(d)}" r="3.6"><title>${bands[i]} Hz · ${format(d)} dB</title></circle>`).join('')}`).join('')}
      ${bands.map((b,i)=>`<text x="${X(i)}" y="226" text-anchor="middle">${b}</text>`).join('')}
    </svg><small class="axis-name">${w.spectrumAxis}</small></figure>`;
}
export function alarmMatrix(w,alarms,split){
  const kinds=[w.intact,...w.defects];
  return `<table class="matrix"><thead><tr><td class="corner"></td>${kinds.map(k=>`<th scope="col">${k}</th>`).join('')}</tr></thead><tbody>${[0,1].flatMap(l=>[0,1,2,3].map(d=>
    `<tr${d===0?' class="group"':''}><th scope="row">${w.tank[l]}<small>${w.demands[d]}</small></th>${kinds.map((_,s)=>{
      const alarm=alarms[split][l*20+d*5+s]==='1',leak=s>0,kind=alarm===leak?0:alarm?1:2;
      return `<td><i class="${['right','false','missed'][kind]}" title="${w.matrixKey[kind]}"><span>${w.matrixKey[kind]}</span></i></td>`;
    }).join('')}</tr>`)).join('')}</tbody></table>
    <div class="plan-keys matrix-key">${['right','false','missed'].map((k,i)=>`<span class="${k}"><i></i>${w.matrixKey[i]}</span>`).join('')}</div>`;
}
