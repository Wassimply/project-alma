import { mountTour } from './tour.js';
import { setMark } from './mark.js';
import { mountHero } from './hero.js';
import { mountFindings } from './findings.js';
import { landingCopy } from './landingcopy.js';
import { landingPage, paperFeature, bookList, resultLedger, paperCitation, bookFiles, groundBooks, colabLink } from './landing.js';
import { notebookPage, mountNotebook } from './notebook.js';
import { movementFigure, planFigure, spectrumFigure, alarmMatrix, evidenceView } from './figures.js';
import { mountPlate } from './plate.js';
import { researchCopy } from './research.js';
import { cells, paint } from './farm.js';
import { translate } from './copy.js';
import { seriesLibrary } from './series.js';
import { groundCopy } from './groundcopy.js';
import { starLink, groundHomePage, experimentsPage, earthPage, sensePage, openPage, principlesPage, prospectivityPaper, prospectivityCitation, workingPaper, needsList, flowBar, mountPairs, mountFilm, groundCitation } from './groundpages.js';
import { mountGroundHero, mountGroundExplorer } from './groundtour.js';
import { mountKit } from './kitview.js';
import { mountCase } from './caseview.js';

const $ = s => document.querySelector(s);
const icons = {
  globe:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM2 12h20M12 2c-5 5-5 15 0 20 5-5 5-15 0-20Z',
  export:'M12 3v12m-5-5 5 5 5-5M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4',
  pin:'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z',
  calendar:'M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2Zm-2 5h18M7 3v4m10-4v4',
  sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
  drop:'M12 2C8 8 5 11 5 15a7 7 0 0 0 14 0c0-4-3-7-7-13Z',
  layers:'m2 7 10-5 10 5-10 5Z M2 12l10 5 10-5M2 17l10 5 10-5',
  warn:'M10.2 4.5 2.3 18q-1.2 2.5 1.8 2.5H20q2.7 0 1.6-2.5L13.8 4.5q-1.8-3-3.6 0ZM12 10v4m0 3h.01',
  arrow:'M4 12h15m-6-6 6 6-6 6',
  out:'M7 17 17 7M8 7h9v9',
  pause:'M8 5v14M16 5v14',
  play:'M8 5v14l11-7Z',
  down:'m6 9 6 6 6-6',
  plus:'M5 12h14M12 5v14',
  minus:'M5 12h14',
  reset:'M4 5v5h5M4.5 10a8 8 0 1 1-.4 4',
  spark:'M10 4q1.4 8 8 9-7 1-8 9-1-8-8-9 7-1 8-9ZM19 2v6m-3-3h6',
  clip:'M20 11 11 20a6 6 0 0 1-8-8L13 2a4.3 4.3 0 0 1 6 6l-9 9a2 2 0 1 1-3-3l8-8',
  copy:'M9 8h11v13H9zM5 15H3V3h11v2',
  cloud:'M5 16A4 4 0 1 1 6 8a6 6 0 0 1 12 2 3 3 0 0 1 0 6ZM8 19l-1 2m6-2-1 2m6-2-1 2',
  leaf:'M20 3C15 6 5 3 4 12s9 10 13 5 3-11 3-14ZM3 22l11-11'
};
const icon = (name,size=18) => `<svg class="icon ${name}" aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linejoin="round" stroke-linecap="round"><path d="${icons[name]}"/></svg>`;
const demo=globalThis.almaDemo;
const {farm, history:days, stats:s, configured, model, sections, sample, scores, pumps, pipes, survey, ground} = demo ?? await fetch('/api/farm').then(r=>r.json());
const last=days.at(-1), pages=['research','earth','sense','flow','open'];
const wordsFor=code=>{
  const i=['en','fr','ar'].indexOf(code),g=groundCopy[i],land=landingCopy[i];
  return {...translate(code),...researchCopy(code),ground:g,land:{...land,books:{...land.books,...g.books}}};
};
let lang='en', t=wordsFor(lang), zone='C', layer='moisture', focus='', note='', attachments=[], result=null, pending=false;
const num = n=> new Intl.NumberFormat(lang==='fr'?'fr-FR':'en-US',{maximumFractionDigits:2}).format(n);
const dec = (n,digits=2)=> new Intl.NumberFormat(lang==='fr'?'fr-FR':'en-US',{minimumFractionDigits:digits,maximumFractionDigits:digits}).format(n);
const date = ()=>new Date(farm.date+'T12:00:00Z').toLocaleDateString(lang==='ar'?'ar-TN':lang==='fr'?'fr-FR':'en-GB',{timeZone:'UTC',day:'numeric',month:'long',year:'numeric'});
const status = z=>`<span class="badge ${z.flag}"><i></i>${t[z.flag]}</span>`;
const percentMark = ()=>lang==='fr'?'\u00a0%':'%';
const diff = n=>`${n>0?'+':'−'}${num(Math.abs(n).toFixed(1))}${percentMark()}`;
const sim = ()=>`<span class="badge sim"><i></i>${t.sim}</span>`;
const values = z=>({moisture:z.soil_moisture_percent+percentMark(),veg:num(z.ndvi_current),leaf:num(z.ndmi),water:z.daily_water_m3+' m³'});
function trend() {
  const x = i=>35+i*41.5;
  const y = d=>182-(d.water_m3-480)*.58;
  const p = d=>182-(d.pressure_bar-1.9)*116;
  const path = f=>days.map((d,i)=>(i?'L':'M')+x(i)+' '+f(d)).join(' ');
  const dot = (f,k)=>days.map((d,i)=>`<circle cx="${x(i)}" cy="${f(d)}" r="${i===9?5:3.6}" fill="${k}" stroke="white" stroke-width="1.6"/>`).join('');
  return `<div class="chart" dir="ltr"><svg viewBox="0 0 446 216" role="group" aria-label="${t.chartLabel}">
    ${[500,550,600,650,700,750].map((v,i)=>`<g transform="translate(0,${y({water_m3:v})})">
      <text x="1" dy="4">${v}</text><path d="M35 0H410" stroke="#E8E8E8" stroke-dasharray="3 3"/><text x="444" dy="4" text-anchor="end">${(2+i*.25).toFixed(i%2?2:1)}</text></g>`).join('')}
    <path d="${path(p)}" stroke="#737474" stroke-width="2.5" fill="none" stroke-linejoin="round"/>
    <path d="${path(y)}" stroke="#2E3AE8" stroke-width="2.7" fill="none" stroke-linejoin="round"/>
    ${dot(p,'#737474')+dot(y,'#2E3AE8')}
    ${days.map((d,i)=>`<g tabindex="0" data-index="${i}" aria-label="${d.date}, ${d.water_m3} m³, ${d.pressure_bar} bar">
        <text x="${x(i)}" y="205" text-anchor="middle">${d.date.slice(-2)}</text>
        <rect x="${x(i)-20}" y="0" width="41" height="210" fill="transparent"/>
      </g>`).join('')}
    </svg><output id="tip" hidden></output></div>`;
}

function mapContent() {
  return `<canvas aria-hidden="true"></canvas>${cells.map((cell,i)=>{
    const z=s.zones[i];
    return `<button class="plot ${z.flag}" data-zone="${cell.id}" aria-pressed="${zone===z.id}" style="left:${cell.left}%;top:${cell.top}%">
      <span class="marker"><i></i>${t.zone} ${z.id}<bdi>${values(z)[layer]}</bdi></span></button>`;
  }).join('')}<small class="illustration">${t.mapIllustration}</small>
  <svg class="north" viewBox="0 0 30 46" aria-hidden="true"><text x="15" y="12" fill="white" text-anchor="middle" font-size="13" font-weight="600">N</text><path fill="#fff" d="M15 16 5 42l10-6 10 6Z"/><path fill="#aec5bd" d="m15 16 10 26-10-6Z"/></svg>`;
}
function inspectZone() {
  const z=s.zones.find(z=>z.id===zone);
  $('#inspect').innerHTML=`<div class="between"><div class="line"><h3>${t.zone} ${z.id}</h3>${status(z)}</div><div class="allocation" dir="ltr">${z.daily_water_m3} m³ <span>·</span> ${num(z.area_ha)} ha</div></div>
    <p>${t[z.id]}</p>`;
  document.querySelectorAll('[data-zone]').forEach(b=>b.setAttribute('aria-pressed',String(zone===b.dataset.zone)));
}
const repo='https://github.com/Wassimply/project-alma';
function meterstrip(){
  return `<div class="scores">${Object.entries(scores.summary).map(([,v],i)=>`
    <div><bdi>${v.passed}<span> / ${v.cases}</span></bdi><p>${t.modes[i]}</p></div>`).join('')}</div>`;
}
function manifesto(){
  return `<article class="reading">
    <div class="eyebrow">${t.roots}</div>
    <h1>${t.commitments}</h1>
    <p class="lead">${t.belief[0]}</p>
    ${t.belief.slice(1).map((s,i)=>`<div class="principle"><code>0${i+1}</code><p>${s}</p></div>`).join('')}
    <div class="line"><a class="primary" href="#contribute">${t.contribute}${icon('arrow')}</a>
    <a class="secondary" href="#flow/results">${t.research}</a></div></article>`;
}
function kitPage(){
  const w=t.tour,tool=(attrs,label,text)=>`<button type="button" ${attrs} aria-label="${label}" title="${label}">${text}</button>`;
  const located=dB=>num(Math.round(100*survey.repeat.find(r=>r.repeat===dB).held.located));
  return `<article class="fieldwork">
    <div class="fieldwork-head"><div><div class="eyebrow">${t.concept}</div><h1>${t.kitTitle}</h1></div>
      <div><p>${w.deck}</p><div class="line"><a class="primary" ${paper('proposal')}>${icon('export',16)}${w.proposal}</a>
      <a class="secondary" href="${repo}/tree/main/hardware" target="_blank" rel="noopener">${w.parts}${icon('out',16)}</a></div></div></div>
    <section class="stage" aria-label="${t.kitTitle}">
      <ol class="stage-nav">${w.names.map((name,i)=>`<li><button type="button" data-step="${i}"><code>${i+1}</code>${name}</button></li>`).join('')}</ol>
      <div class="stage-view"><canvas tabindex="0" role="img" aria-label="${w.sceneLabel}"></canvas><div class="stage-marks" aria-hidden="true"></div>
        <p class="stage-fallback" hidden><img src="${demo?.kitArt??'recorder.svg'}" alt="${t.kitAlt}"><span>${w.unavailable}</span></p>
        <small class="stage-note"></small>
        <div class="stage-tools" dir="ltr">${tool('id="motion"',w.pause,icon('pause',16)+icon('play',16))}${tool('data-zoom=".85"',w.closer,icon('plus',16))}${tool('data-zoom="1.18"',w.farther,icon('minus',16))}${tool('id="recentre"',w.recentre,icon('reset',16))}</div></div>
      <div class="stage-panel"></div>
    </section>
    <section class="reason"><div><h2>${w.moveTitle}</h2><p>${w.moveText([pipes.movement.layout_exceeds_leak,pipes.movement.comparisons])}</p>
      <a class="textLink" href="#research/pipes">${t.cases}${icon('arrow')}</a></div>${movementFigure(w,pipes.movement,num)}</section>
    <section class="reason"><div><h2>${w.planTitle}</h2><p>${w.planText(...[1.5,2,3].map(located))}</p></div>${planFigure(w,survey,num)}</section>
    <section class="reason kit-list"><div><h2>${t.kitCost}</h2><p>${t.kitDetail}</p>
      <div class="payload"><label for="duration">${t.duration}</label><input id="duration" type="range" min="10" max="180" step="10" value="60">
      <output for="duration" id="payload-size" dir="ltr"></output><p class="fine">${t.kitCaveat}</p></div></div>
      <figure><img src="${demo?.kitArt??'recorder.svg'}" alt="${t.kitAlt}" loading="lazy"><figcaption><span>${t.illustration}</span><a class="textLink" download="ALMA-recorder.glb" href="${demo?.kitModel??'recorder.glb'}">${icon('export',16)} GLB</a></figcaption></figure></section>
  </article>`;
}
const surveyArt=demo?.surveyArt??'survey.jpg';
const paper=key=>`href="${demo?.papers[key]??'/'+key+'.pdf'}" download="ALMA-${key}.pdf"`;
const studies=['pipes','pumps','controls'];
const external=(url,title)=>`<a class="textLink" href="${url}" target="_blank" rel="noopener">${title}${icon('out',16)}</a>`;
function studyLinks(i){
  const [method,results]=[
    ['evals/pipes','results/pipes/scores.json'],
    ['evals/mimii','results/pumps/baseline'],
    ['evals','results/baseline']
  ][i];
  return `<div class="line study-links">
    <a class="textLink" href="#notebooks/${studies[i]}">${[t.pipeBook,t.resources[1],t.resources[0]][i]}${icon('arrow',16)}</a>
    ${external(repo+'/tree/main/'+method,t.studyLinks)}
    ${external(repo+(i===0?'/blob/main/':'/tree/main/')+results,t.resources[2])}
    <a class="textLink" href="#papers">${t.library}${icon('arrow',16)}</a>
  </div>`;
}
function pipeChart(){
  return `<figure class="alarms">
    <figcaption>${t.heldOut}</figcaption>
    ${pipes.tests.map((r,i)=>`<div class="alarm-row">
      <span>${t.holdouts[i]}</span>
      <div aria-hidden="true">${Array.from({length:r.controls},(_,k)=>`<i class="${k<r.false_alarms?'alarm':''}"></i>`).join('')}</div>
      <bdi>${r.false_alarms} / ${r.controls}</bdi>
    </div>`).join('')}
  </figure>`;
}
function pipeStudy(){
  return `<section class="recordings pipe-study">
    <div class="eyebrow">${t.studyTypes[0]} &nbsp; / &nbsp; <bdi>PVC · 1‑NN</bdi></div>
    <h2>${t.transfer}</h2><p class="finding">${t.newStory}</p>
    <div class="pipe-result">${pipeChart()}<div><p>${t.pipeIntro}</p><p>${t.splitNote}</p></div></div>
    <table><thead><tr>${t.columns.map(k=>`<th scope="col">${k}</th>`).join('')}</tr></thead>
    <tbody>${pipes.tests.map((r,i)=>`<tr><th scope="row">${t.holdouts[i]}</th>
      <td><bdi>${r.detected}/${r.leaks}</bdi></td>
      <td><bdi>${r.false_alarms}/${r.controls}</bdi></td>
      <td><bdi>${num(100*r.balanced_accuracy)}${percentMark()}</bdi></td></tr>`).join('')}</tbody></table>
    <p class="fine">${t.pipeNote}</p>
    <h3>${t.tour.matrixTitle}</h3><div id="matrix"></div>
    <h3>${t.tour.moveTitle}</h3><p>${t.tour.moveText([pipes.movement.layout_exceeds_leak,pipes.movement.comparisons])}</p>${movementFigure(t.tour,pipes.movement,num)}
    <h3>${t.tour.spectrumTitle}</h3><p>${t.tour.spectrumText}</p><div id="spectra"></div>
    <p>${t.followUp}</p>
    <p class="fine source"><a href="https://doi.org/10.17632/tbrnp6vrnj.1" target="_blank" rel="noopener">Aghashahi, Sela &amp; Banks (2022)</a> · <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a></p>
    <a class="textLink" href="#recorder-3d">${t.kitCTA}${icon('arrow')}</a>
  </section>`;
}


function pumpStudy(){
  const counts=[pumps.paired_correct,pumps.both_orders_correct,pumps.controls_correct];
  return `<section class="recordings"><div class="eyebrow">MIMII &nbsp; / &nbsp; +6 dB &nbsp; / &nbsp; P01</div>
    <h2>${t.pumps}</h2><p class="finding">${t.pumpFinding}</p><p>${t.pumpIntro}</p>
    <div class="clips">${['A','B'].map((k,i)=>`<label><b>${k}</b>
      <audio aria-label="MIMII ${k}" controls preload="metadata" src="${demo?.pumpClips[i]??'/pump-'+k+'.wav'}"></audio></label>`).join('')}</div>
    <details class="cases" id="pumpResults"><summary>${t.show}</summary>
      <p><bdi>A · ${t.normal} &nbsp; / &nbsp; B · ${t.abnormal} &nbsp; / &nbsp; ${t.baseline} · ${pumps.rows[0].observed}</bdi></p>
      <div class="scores">${counts.map((n,i)=>`<div><bdi>${n}<span> / ${i?4:8}</span></bdi><p>${t.realMetrics[i]}</p></div>`).join('')}</div>
      <p>${t.pumpCaveat}</p>
      <table><thead><tr>${t.pumpLabels.map(label=>`<th scope="col">${label}</th>`).join('')}</tr></thead><tbody>
        ${[0,3,6,9].map(i=>`<tr><th>${pumps.rows[i].pump}</th>${pumps.rows.slice(i,i+3).map(r=>`<td dir="ltr">${r.observed} ${r.passed?'✓':'×'}</td>`).join('')}</tr>`).join('')}</tbody></table>
      <p class="fine">${t.pumpScoring}</p>
    </details>
    <p class="fine source"><a href="https://doi.org/10.5281/zenodo.3384388" target="_blank" rel="noopener">MIMII · Hitachi, Ltd. · Purohit et al. (2019)</a> · ${t.derived} · <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a></p>
  </section>`;
}

function syntheticStudy(){
  return `<section class="recordings controls-study">
    <div class="eyebrow">${t.synthetic} &nbsp; / &nbsp; J01–J13</div>
    <h2>${t.reasoningTitle}</h2><p class="finding">${t.studyDeck}</p>
    ${meterstrip()}<p class="fine">${t.controlLimit}</p>
    <section class="research-row"><h3>${t.modes[0]}</h3><div><p>${t.compare}</p><a href="#overview" class="textLink">${t.back}${icon('arrow',16)}</a></div></section>
    <section class="research-row"><h3>${t.findings}</h3><div><p>${t.listen}</p>
    <div class="clips">${[1,3].map((a,i)=>`<label>${'AB'[i]}<audio aria-label="${'AB'[i]}" controls preload="metadata" src="${demo?.clips[i]??'/s'+a+'.wav'}"></audio></label>`).join('')}</div>
    </div></section>
    <section class="research-row"><h3>${t.method}</h3><div><p>${t.methodText}</p>
      <details class="cases"><summary>J01 – J13 &nbsp; / &nbsp; ${t.cases}</summary>${scores.rows.map(r=>`<div class="between"><code>${r.id}</code><span lang="en">${r.condition}</span><strong>${r.passed?t.pass:t.fail}</strong></div>`).join('')}</details>
    </div></section>
  </section>`;
}
function research(index){
  return `<article class="research studies">
    <h1>${t.studyTitles[index]}</h1><p class="study-status"><a class="textLink" href="#flow/results">${t.land.allResults}</a></p>
    <div class="study-nav">${studies.map((key,i)=>`<a href="#research/${key}" ${i===index?'aria-current="page"':''}>${t.studyTitles[i]}</a>`).join('')}</div>
    ${[pipeStudy,pumpStudy,syntheticStudy][index]()}
    ${index?`<details class="setup"><summary>${t.modelInfo}</summary><p><code dir="ltr">gpt-6.3-astra</code> · ${index===1?'MIMII P01–P12':'J01–J13'}</p><p>${t.modelDetails}</p></details>`:''}
    ${studyLinks(index)}
    <div class="between line"><button id="download-scores" class="secondary">${t.scores}${icon('export',16)}</button>
      <a class="primary" href="#contribute">${t.contribute}${icon('arrow')}</a></div>
  </article>`;
}
function papers(){
  const w=t.land,g=t.ground;
  return `<article class="research library">
    <h1>${g.papersTitle}</h1>${prospectivityPaper(g,scene(),true)}${seriesLibrary(g,scene(),"papers")}${workingPaper(g,scene())}
    <div class="group-head"><h2>${g.flowPapers}</h2><p>${g.flowPapersText}</p></div>${paperFeature(w,{icon,paper,cover:paperCover})}
    <section class="research-row"><div><h2>${t.papers}</h2><p class="fine">${t.reports}</p></div>
      <div>${[['proposal','Research proposal','Four stages to test the survey, with a stopping rule at each'],['evaluation','Technical report','Testing irrigation reasoning across records, charts and sound'],['trial','Proposed field protocol','Measuring irrigation savings while preserving tomato yield']].map(([key,kind,title])=>
        `<a class="paper" dir="ltr" lang="en" ${paper(key)}><span><small>${kind} · PDF</small>${title}</span>${icon('export',22)}</a>`).join('')}</div>
    </section>
    ${seriesLibrary(g,scene(),'lab')}<section class="research-row"><h2>${w.notebooks}</h2><div>${bookList(w,icon,[...groundBooks,'shift','pipes','pumps','controls'])}</div></section>
  </article>`;
}

function contribute(){
  const g=t.ground,all=[...g.topics,...t.topics];
  return `<article class="research ground-page">
    <h1>${g.joinTitle}</h1><p class="lead">${g.joinDeck}</p>${needsList(g)}
    <div class="line"><a class="primary" href="${repo}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener">${t.guidelines}${icon('out',16)}</a>
    <a class="secondary" href="${repo}/issues/new?template=research.md" target="_blank" rel="noopener">${t.proposalLink}${icon('out',16)}</a></div>
    <section class="case-study trial">
      <div class="topics">${all.map((v,i)=>`${i===0||i===g.topics.length?`<h2>${g.topicGroups[i?1:0]}</h2>`:''}<button type="button" data-topic="${i}" aria-pressed="${i===0}">${v}${icon('arrow')}</button>`).join('')}</div>
      <div class="proposal"><h2 id="topic"></h2><p id="idea"></p>
        <form id="draft"><label>${t.form}<textarea id="question" maxlength="1800" rows="3"></textarea></label>
        <p class="fine">${g.privacy}</p>
        <button class="primary" type="submit">${icon('export',16)}${t.file}</button></form>
      </div>
    </section>
  </article>`;
}
let matrixSplit=1;
function startPipes(){
  const matrix=$('#matrix'),spectra=$('#spectra');
  const drawMatrix=()=>{matrix.innerHTML=`<fieldset class="segmented"><legend>${t.tour.splitLabel}</legend><div>${t.tour.splits.map((label,i)=>`<button type="button" data-tests="${i}" aria-pressed="${i===matrixSplit}">${label}</button>`).join('')}</div></fieldset>`+alarmMatrix(t.tour,pipes.alarms,matrixSplit);};
  matrix.onclick=e=>{const b=e.target.closest('[data-tests]');if(b){matrixSplit=Number(b.dataset.tests);drawMatrix();matrix.querySelector(`[data-tests="${matrixSplit}"]`).focus();}};
  const drawSpectra=()=>spectra.innerHTML=spectrumFigure(t.tour,pipes.spectra,num);
  spectra.onchange=e=>{const key=e.target.dataset.pick;evidenceView[key]=key==='sensor'?e.target.value:Number(e.target.value);drawSpectra();spectra.querySelector(`[data-pick="${key}"]`).focus();};
  drawMatrix();drawSpectra();
}
let topic=0, draft='';
function startDraft(){
  const topics=[...t.ground.topics,...t.topics],ideas=[...t.ground.ideas,...t.ideas];
  const select=i=>{
    topic=i;
    $('#topic').textContent=topics[i];
    $('#idea').textContent=ideas[i];
    for(const el of document.querySelectorAll('[data-topic]'))el.setAttribute('aria-pressed',String(Number(el.dataset.topic)===i));
  };
  for(const el of document.querySelectorAll('[data-topic]'))el.onclick=()=>select(Number(el.dataset.topic));
  select(topic);$('#question').value=draft;
  $('#question').oninput=e=>draft=e.target.value;
  $('#draft').onsubmit=e=>{
    e.preventDefault();
    download([`# ALMA / ${topics[topic]}`,ideas[topic],`## ${t.form}`,draft,...t.prompts.map(s=>'## '+s+'\n\n'),t.ground.privacy,repo+'/issues'].join('\n\n'),'ALMA-proposal.md');
  };
}

const clipPair=()=>['A','B'].map((k,i)=>demo?.pumpClips[i]??'/pump-'+k+'.wav');
const paperCover=demo?.paperCover??'paper.jpg';
// What the groundwater pages need from this file.
const groundArt={prospectivityCover:demo?.prospectivityCover??'prospectivity.jpg',pilotChart:demo?.pilotChart??'tug-hill.png',valley:demo?.valley??'valley.jpg',fieldKit:demo?.fieldKitArt??'field-kit.jpg',fieldKitModel:demo?.fieldKitModel??'field-kit.glb',sensorCase:demo?.sensorCase??'sensor-case.jpg',sensorCaseModel:demo?.sensorCaseModel??'sensor-case.glb',groundCover:demo?.groundCover??'groundwater-paper.jpg',film:demo?.film??'film.mp4',filmTall:demo?.filmTall??'film-tall.mp4',filmCover:demo?.filmCover??'film.jpg',filmTallCover:demo?.filmTallCover??'film-tall.jpg'};
const scene=()=>({icon,paper,num,dec,ground,art:groundArt});
function flowHome(){
  return landingPage(t.land,{icon,paper,pipes,clips:clipPair(),cover:paperCover,farmArt:surveyArt,words:t});
}
function results(){
  const w=t.land;
  return `<article class="research results"><h1>${w.ledgerTitle}</h1><p class="lead">${w.ledgerDeck}</p>
    ${resultLedger(w,icon)}
    <section class="finding stacked"><div class="finding-text"><h2>${w.shiftTitle}</h2><p>${w.shiftText(pipes.movement.layout_exceeds_leak,pipes.movement.comparisons)}</p></div><div id="shift"></div></section>
    <section class="finding stacked"><div class="finding-text"><h2>${w.repeatTitle}</h2><p>${w.repeatText}</p></div><div id="repeat"></div></section>
    <h2>${w.details}</h2><div class="index-list">${studies.map((id,i)=>`<a href="#research/${id}"><h3>${t.studyTitles[i]}${icon('arrow',20)}</h3><p>${t.studyNotes[i]}</p></a>`).join('')}</div>
    <div class="between line"><button id="download-scores" class="secondary">${t.scores}${icon('export',16)}</button><a class="primary" href="#notebooks">${w.notebooks}${icon('arrow')}</a></div></article>`;
}
const groupedBooks=()=>[groundBooks,undefined].map((keys,i)=>`<h2 class="book-group">${t.ground.bookGroups[i]}</h2>${bookList(t.land,icon,keys)}`).join('');
let bookCache={};
function notebooksPage(key){
  const w=t.land;
  if(!Object.hasOwn(bookFiles,key))return `<article class="research books"><h1>${t.ground.booksTitle}</h1><p class="lead">${t.ground.booksText}</p>${seriesLibrary(t.ground,scene(),'lab')}${groupedBooks()}
    <section class="research-row"><h2>${t.replication}</h2><div><p>${t.reproduceNote}</p><div class="line resources">${external(repo+'#reproduce-the-evaluation',t.studyGuide)}
      ${['/tree/main/results','/tree/main/evals','/tree/main/test'].map((path,i)=>external(repo+path,t.resources[i+2])).join('')}</div></div></section></article>`;
  return `<div id="book" aria-busy="true"></div>`;
}
async function openBook(key){
  const w=t.land,box=$('#book');
  let book;
  try{book=demo?.notebooks[key]??(bookCache[key]??=await fetch(`/notebooks/${key}.json`).then(r=>r.ok?r.json():Promise.reject(Error(r.status))));}
  catch{
    if(box.isConnected){box.removeAttribute('aria-busy');box.innerHTML=`<p role="alert">${w.bookError}</p>${bookList(w,icon)}`;}
    return;
  }
  if(!box.isConnected)return;
  const file=bookFiles[key];
  box.innerHTML=notebookPage(book,{...w.bookWords,openColab:w.colab,github:w.github,download:w.downloadBook},{back:'#notebooks',colab:colabLink(key),github:`${repo}/blob/main/notebooks/${file}`,download:`https://raw.githubusercontent.com/Wassimply/project-alma/main/notebooks/${file}`});
  box.removeAttribute('aria-busy');mountNotebook(box);
  if(document.activeElement===$('#main'))focusPage();
}

function overview() {
  return `<div class="intro">
    <div><div class="line"><h1>${t.title}</h1>${sim()}</div>
    <div class="meta"><span>${icon('pin',16)}${t.location}</span><span>${t.size}</span><span>${t.crop}</span><span>${t.drip}</span></div></div>
    <div class="farm-tools">
      <div class="when"><span>${icon('sun',21)}<bdi>${farm.weather.temperature_c}°C</bdi></span><span>${icon('calendar',17)}${date()}</span></div>
      <a class="secondary farm-recorder" href="#recorder-3d">
        <img width="72" height="42" src="${surveyArt}" alt="">
        ${t.viewRecorder}${icon('arrow',16)}
      </a>
    </div>
  </div>
  <div class="grid">
    <section class="card map-card">
      <div class="between card-head"><h2>${t.map}</h2>
        <label class="select">${icon('layers',16)}<select aria-label="${t.layer}" id="layer">${Object.keys(values(s.zones[0])).map(k=>`<option value="${k}" ${k===layer?'selected':''}>${t[k]}</option>`).join('')}</select>${icon('down',15)}</label>
      </div>
      <div id="map">${mapContent()}</div>
      <div id="inspect"></div>
    </section>
    <section class="card trend">
      <div class="between card-head"><h2>${t.trends}</h2><span class="muted">${t.days}</span></div>
      <div class="metrics">
        ${[['water',last.water_m3,'m³',s.change],['pressure',num(last.pressure_bar),'bar',s.pressureChange]].map(([k,v,u,c])=>`
        <div><span class="key ${k}"><i></i>${t[k]}</span><div class="value"><bdi>${v} <small>${u}</small></bdi><bdi class="diff">${diff(c)}</bdi></div></div>`).join('')}
      </div>
      <small class="base">${t.base}</small>
      ${trend()}
      <div class="alert">${icon('warn',20)}<div><strong>${t.anomaly}</strong><p>${t.alert}</p><a class="textLink" href="#analysis">${t.saved}${icon('arrow',16)}</a></div></div>
    </section>
    <section class="card readings">
      <div class="between card-head"><h2>${t.readings}</h2><span class="muted">${t.each}</span></div>
      <div class="tablewrap"><table>
        <thead><tr>${[t.zone,t.moisture,'NDVI','Δ NDVI','NDMI',t.water,t.status].map(k=>`<th scope="col">${k}</th>`).join('')}</tr></thead>
        <tbody>${s.zones.map(z=>`<tr><th scope="row">${z.id}</th><td>${values(z).moisture}</td><td>${num(z.ndvi_current)}</td><td dir="ltr">${num(z.delta)}</td><td>${num(z.ndmi)}</td><td><bdi>${values(z).water}</bdi></td><td>${status(z)}</td></tr>`).join('')}</tbody>
      </table></div>
    </section>
    <section class="card balance">
      <div class="between card-head"><h2>${t.balance}</h2>${icon('leaf',22)}</div>
      <div class="metrics"><div><span class="key">${t.demand}</span><h3>${num(s.etc)} <small>${t.day}</small></h3></div>
      <div><span class="key">${t.rain}</span><h3><bdi>${farm.weather.forecast_rain_48h_mm} mm</bdi> <small>· ${farm.weather.rain_probability_percent}${percentMark()} ${t.possible}</small></h3></div></div>
      <p>${t.rainNote}</p>
      <details><summary>${t.detail}</summary><p><bdi>ET₀ × Kc = ${num(5.8)} × ${num(1.1)} = ${num(s.etc)} mm → ${num(s.volume)} m³</bdi></p><p>${t.formula}</p><p>${t.flow}</p></details>
      <a href="#assistant" class="primary investigate">${icon('spark')} ${t.view}${icon('arrow')}</a>
    </section>
  </div>`;
}
function startMap() {
  paint($('#map canvas'));
  inspectZone();
  $('#map').onclick=e=>{
    const hit=e.target.closest('[data-zone]');
    if(hit){zone=hit.dataset.zone;inspectZone();}
  };
  $('#layer').onchange=e=>{
    layer=e.target.value;
    document.querySelectorAll('.plot bdi').forEach((b,i)=>b.textContent=values(s.zones[i])[layer]);
  };
  activateChart();
  $('.investigate').onclick=()=>focus=zone;
}
function activateChart(){
  for(const el of document.querySelectorAll('[data-index]')){
    const show=()=>{
      const i=Number(el.dataset.index), d=days[i];
      $('#tip').textContent=`${d.date.slice(8)}/06  ·  ${d.water_m3} m³  ·  ${num(d.pressure_bar)} bar`;
      $('#tip').style.left=(27+i*5)+'%';
      $('#tip').hidden=false;
    };
    el.onmouseenter=el.onfocus=show;
    el.onmouseleave=el.onblur=()=>$('#tip').hidden=true;
  }
}

function setup(){
  return `<details class="setup">
    <summary>${t.byok}</summary>
    <p>${t.byokNote}</p>${external(repo+'#use-your-own-api-key',t.studyGuide)}
    <ol>
      ${demo?`<li><a class="textLink" target="_blank" rel="noopener" href="${repo}/archive/refs/heads/main.zip">${t.getCode}${icon('out',16)}</a></li>`:''}
      <li>${t.terminal}<pre dir="ltr"><code>npm run live</code></pre></li>
      <li>${t.session}</li>
    </ol>
  </details>`;
}

function assistant() {
  return `<div class="intro"><div><div class="line"><h1>ALMA AI</h1>${sim()}</div><p>${t.introduce}</p></div></div>
    <div class="grid assist">
      <section class="card padded">
        <div class="between"><h2 class="line">${icon('spark',22)}${t.guide}</h2><span class="badge ${configured?'stable':'sim'}"><i></i>${configured?t.ready:t.local}</span></div>
        <form>
          <label>${t.scope}<select id="scope">${['',...s.zones.map(z=>z.id)].map(k=>`<option value="${k}" ${focus===k?'selected':''}>${k?t.zone+' '+k:t.all}</option>`).join('')}</select></label>
          <label>${t.ask}<textarea id="note" maxlength="1800" rows="4" placeholder="${t.placeholder}"></textarea></label>
          ${configured?`<label class="upload"><input type="file" multiple accept=".jpg,.jpeg,.png,.webp,.mp3,.m4a,.ogg,.wav,.mp4" id="files"><strong>${icon('clip')}${t.add}</strong><small>${t.limit}</small></label><div id="chosen"></div>`:''}
          <p class="fine">${configured?`<bdi>${model}</bdi> · ${t.privacy}`:t.offline}</p>
          ${configured?`<label class="consent"><input type="checkbox" autocomplete="off" required id="consent"> ${t.billing}</label>`:''}
          <div class="line">${configured?`<button class="primary" type="submit" id="run" ${pending?'disabled':''}>${icon('spark')} ${pending?t.loading:t.run}</button>`:''}
          <button type="button" id="copy" class="${configured?'secondary':'primary'}">${icon('copy')}${t.copy}</button></div>
          <p role="alert" id="error"></p>
        </form>
        ${configured?'':setup()}
      </section>
      <section class="card padded packet">
        <div class="between"><h2>${t.packet}</h2>${icon('layers')}</div>
        <p>${t.evidenceNote}</p>
        <h3>${t.title}</h3>
        <small>${farm.farm_id} · ${date()}</small>
        <div class="summary">${s.zones.map(z=>`<div class="between"><b>${t.zone} ${z.id}</b><span>${values(z).moisture}</span><span dir="ltr">${values(z).water}</span>${status(z)}</div>`).join('')}</div>
        <a class="textLink" href="#analysis">${t.saved}${icon('arrow')}</a>
      </section>
    </div>
    <section class="card padded report" id="report" hidden aria-live="polite"></section>`;
}

function brief() {
  return `<article class="research brief">
    <div class="eyebrow section-tag">Project ALMA &nbsp; / &nbsp; ${t.read}</div>
    <h1>${t.titleBrief}</h1>
    <p class="lead">${t.pitch}</p>
    <section class="research-row"><h2>${t.verification}</h2>
      <div><p>${t.present}</p><p>${t.limits}</p>
        <a class="textLink" href="#flow/results">${t.cases}${icon('arrow')}</a></div>
    </section>
    <section class="research-row"><h2>${t.pipeline}</h2>
      <div>${t.plans.map((plan,i)=>`<div class="plan"><code dir="ltr">0${i+1}</code><p>${plan}</p></div>`).join('')}
        ${external(repo+'/blob/main/docs/RESEARCH.md',t.agenda)}</div>
    </section>
    <section class="research-row"><h2>${t.tour.headline}</h2>
      <div><p>${t.tour.deck}</p><h3>${t.tour.stagesTitle}</h3>
        <div class="stages">${t.tour.stages.map((stage,i)=>`<div class="plan"><code dir="ltr">0${i+1}</code><p>${stage}</p></div>`).join('')}</div>
        <div class="line"><a class="primary" ${paper('proposal')}>${icon('export',16)}${t.tour.proposal}</a><a class="secondary" href="#recorder-3d">${t.tour.open}</a></div></div>
    </section>
    <section class="research-row"><h2>${t.test}</h2><div>
      <p>${t.metric}</p><p>${t.partner}</p>
      <div class="line"><a class="primary" href="#contribute">${t.contribute}${icon('arrow')}</a>
      <a class="secondary" href="#papers">${t.libraryTitle}</a></div></div>
    </section>
    <section class="research-row"><h2>${t.nameNote}</h2>
      <div><p>${t.why}</p><div class="line"><a class="textLink" href="#manifesto/flow">${t.manifesto}${icon('arrow')}</a></div></div>
    </section>
  </article>`;
}

function download(text, filename) {
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));
  a.download=filename;
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
function reportText(result){
  const lines=[`# Project ALMA • ${t.title}`,`${t.demo} · ${date()} · ${t.size} · ${t.crop} · ${t.drip}`,
    `## ${t.trends}`,`${t.water} — ${last.water_m3} m³ (${diff(s.change)}) · ${num(s.baseline)} m³ ${t.base}`,
    `${t.pressure} — ${num(last.pressure_bar)} bar (${diff(s.pressureChange)}) · ${num(s.baselinePressure)} bar ${t.base}`,
    t.alert,t.flow,`## ${t.readings}`];
  for (const z of s.zones) {
    lines.push(`### ${t.zone} ${z.id} · ${t[z.flag]}`,
      `${t.moisture} ${values(z).moisture} · NDVI ${num(z.ndvi_previous)} → ${num(z.ndvi_current)} · NDMI ${values(z).leaf} · ${values(z).water}`,t[z.id]);
  }
  lines.push(`## ${t.balance}`,`ET₀ × Kc = 5.8 × 1.1 = ${s.etc} ${t.day} · ${s.volume} m³`,t.formula,
    `${t.rain} — 12 mm · 75% ${t.possible}. ${t.rainNote}`,t.metric);
  if (result) {
    const r=translate(result.lang);
    if(result===sample)lines.push(t.sampleNote,t.interpretation);
    lines.push(`## ${r.result} · ${result.model} · ${result.focus?r.zone+' '+result.focus:r.all}`);
    for (const [i,k] of sections.entries()) lines.push(`### ${r.headings[i]}`,result.report[k]);
  }
  return lines.join('\n\n')+'\n';
}
function showResult(result, el=$('#report')) {
  if(!result||!el)return;
  const r=translate(result.lang);
  el.hidden=false;el.lang=result.lang;el.dir=result.lang==='ar'?'rtl':'ltr';
  el.replaceChildren();
  function add(tag,str) {
    const n=document.createElement(tag);n.textContent=str;el.append(n);
  }
  add('h2',`${r.result} · ${result.focus?r.zone+' '+result.focus:r.all}`);
  add('small',r.demo+' · '+result.model);
  if(result.note)add('p',result.note);
  sections.forEach((k,i)=>{add('h3',r.headings[i]);add('p',result.report[k]);});
}
function analysis(){
  return `<div class="intro"><div><div class="line"><h1>${t.sample}</h1>${sim()}</div>
    <p>${t.sampleNote}</p></div><a href="#assistant" class="primary">${icon('spark')}${t.assistant}</a></div>
    <div class="card padded report" id="saved"></div>
    <aside class="note">${t.interpretation}</aside>
    <a class="textLink" href="#overview">${t.back}${icon('arrow')}</a>`;
}
function toast(text) {
  const el=$('#toast');
  el.textContent=text;el.hidden=false;
  clearTimeout(toast.timer); toast.timer=setTimeout(()=>el.hidden=true,4500);
}
async function request(path) {
  if(demo){
    if(path!=='prompt') throw Error('key');
    return {text:demo.prompts[lang][focus]+JSON.stringify(note)};
  }
  const form=new FormData();
  form.set('lang',lang);form.set('zone',focus);form.set('question',note);
  if(path==='investigate'){
    if(!configured || !$('#consent')?.checked)throw Error('billing');
    $('#consent').checked=false;
    form.set('confirmCharge','yes');
    for(const f of attachments)form.append('media',f);
  }
  const resp=await fetch('/api/'+path,{method:'POST',headers:{'X-Alma':'1'},body:form});
  const data=await resp.json();
  if(!resp.ok)throw Error(data.error);
  return data;
}
function issue(error) {
  const code=error.message;
  const msg=['media','size'].includes(code)?t.limit:['key','access','quota','input','busy','incomplete','billing'].includes(code)?t[code]:t.error;
  if($('#error'))$('#error').textContent=msg;
  else toast(msg);
}
function displayFiles(){
  const el=$('#chosen');
  if(!el)return;
  el.textContent=attachments.map(f=>f.name).join(' · ');
  if(attachments.length){
    const clear=document.createElement('button');
    clear.type='button';clear.className='textLink';clear.textContent=t.clear;
    clear.onclick=()=>{attachments=[];displayFiles();};
    el.append(clear);
  }
}
function startAssistant() {
  showResult(result);
  $('#scope').onchange=e=>focus=e.target.value;
  $('#note').value=note;
  $('#note').oninput=e=>note=e.target.value;
  $('#copy').onclick=async()=>{
    try {
      const {text}=await request('prompt');
      try {await navigator.clipboard.writeText(text);toast(t.copied);}
      catch {download(text,'ALMA-prompt.txt');}
    }catch(e){issue(e);}
  };
  if($('#files')){
    displayFiles();
    $('#files').onchange=e=>{
      const list=[...attachments,...e.target.files];e.target.value='';
      if(list.length>4 || list.filter(f=>/\.mp4$/i.test(f.name)).length>1 ||
        list.reduce((n,f)=>n+f.size,0)>20*1024*1024)return issue(Error('size'));
      $('#error').textContent='';attachments=list;displayFiles();
    };
  }
  $('form').onsubmit=async e=>{
    e.preventDefault();
    if(!configured||pending)return;
    const context={lang,focus,note};
    pending=true;$('#run').disabled=true;$('#run').textContent=t.loading;$('#error').textContent='';
    result=null;
    $('#report').hidden=true;
    try{
      result={...context,...await request('investigate')};
      showResult(result);
      if($('#report'))$('#report').scrollIntoView({block:'start'});
      else toast(t.result);
    }catch(error){issue(error);}
    finally{pending=false;if($('#run')){$('#consent').checked=false;$('#run').disabled=false;$('#run').innerHTML=icon('spark')+t.run;}}
  };
}
let disposePlate;
// Old links keep working. Pages about pipes, pumps and farms sit under Flow.
const openRoutes=['papers','notebooks','manifesto','contribute'],flowRoutes=['recorder','overview','assistant','analysis','about'];
function render(){
  disposePlate?.();disposePlate=null;
  const g=t.ground,showModel=location.hash==='#recorder-3d';
  const [route,study]=showModel?['recorder']:location.hash.slice(1).split('/');
  const page=[...pages,...openRoutes,...flowRoutes].includes(route)?route:'home';
  const index=Math.max(0,studies.indexOf(study)),oldStudy=page==='research'&&studies.includes(study),ledger=page==='flow'&&study==='results',oldManifesto=page==='manifesto'&&study==='flow';
  const inFlow=page==='flow'||flowRoutes.includes(page)||oldStudy||oldManifesto,section=inFlow?'flow':openRoutes.includes(page)?'open':page;
  const titles={home:g.title,research:oldStudy?t.studyTitles[index]:g.researchTitle,earth:g.earthTitle,sense:g.senseTitle,flow:ledger?t.land.ledgerTitle:g.flowName,open:g.openTitle,
    papers:g.papersTitle,notebooks:Object.hasOwn(bookFiles,study)?t.land.books[study][0]:t.land.notebooks,manifesto:g.manifestoTitle,contribute:g.joinTitle,recorder:t.land.survey,overview:t.land.farm,about:t.about,analysis:t.sample};
  document.title='Project ALMA — '+String(titles[page]??t[page]).replace(/<[^>]+>/g,'');
  document.documentElement.lang=lang;
  document.documentElement.dir=lang==='ar'?'rtl':'ltr';
  $('#nav').innerHTML=pages.map(p=>`<a href="#${p}" ${p===section?`aria-current="${p===page&&!study?'page':'true'}"`:''}>${g.nav[p]}</a>`).join('');
  $('#header-star').innerHTML=starLink(g);
  $('#globe').innerHTML=icon('globe',17);
  const exporting=['overview','assistant','analysis'].includes(page);
  $('#launch').hidden=exporting;
  $('#launch').href=page==='contribute'?repo:'#contribute';
  $('#launch').innerHTML=(page==='contribute'?'GitHub':t.contribute)+icon('arrow',16);
  $('#export').hidden=!exporting;
  $('#toast').hidden=true;
  $('#export').innerHTML=icon('export',16)+t.export;
  $('#foot').textContent=exporting?t.demo:g.footer;
  const aboutURL=(location.protocol==='file:'?'https://wassimply.github.io/project-alma/':'./')+'about'+(lang==='en'?'':'-'+lang)+'.html';
  $('#footer-links').innerHTML=`<a href="${aboutURL}">${g.aboutLabel}</a><a href="#manifesto">${g.manifestoTitle}</a><a href="#papers">${g.papersTitle}</a><a href="#notebooks">${t.land.notebooks}</a><a href="#assistant">ALMA AI</a>${starLink(g)}`;
  const active=ledger||oldStudy?'results':page;
  $('#main').innerHTML=(inFlow?flowBar(g,active):'')+({home:()=>groundHomePage(g,scene()),flow:()=>ledger?results():flowHome(),earth:()=>earthPage(g,scene()),sense:()=>sensePage(g,scene()),
    open:()=>openPage(g,scene(),bookList(t.land,icon,groundBooks)),overview,recorder:kitPage,assistant,about:brief,analysis,contribute,research:()=>oldStudy?research(index):experimentsPage(g,scene()),
    papers,manifesto:()=>oldManifesto?manifesto():principlesPage(g,scene()),notebooks:()=>notebooksPage(study)})[page]();
  mountPairs($('#main'),g,num);
  if(page==='home'){
    const stops=[mountGroundHero($('.lead'),g),mountFilm($('#main'),g,toast),mountCase($('#case'),g)];
    disposePlate=()=>stops.forEach(stop=>stop());
  }
  if(page==='flow'&&!ledger){
    const stopHero=mountHero($('.lead'),t.land,t.tour,lang==='ar',num),stopPlate=mountPlate($('.plate'));
    disposePlate=()=>{stopHero();stopPlate();};
  }
  if(page==='flow')mountFindings($('#main'),t.land,pipes,survey,num);
  if(page==='earth'||page==='sense'){
    const stops=[mountGroundExplorer($('#main'),g,page)];
    if(page==='sense')stops.push(mountKit($('#kit'),g,lang==='ar'),mountCase($('#case'),g));
    disposePlate=()=>stops.forEach(stop=>stop());
  }
  if(page==='notebooks'&&$('#book'))openBook(study);
  const citing=(button,text,name)=>{if(button)button.onclick=async()=>{try{await navigator.clipboard.writeText(text);toast(t.land.cited);}catch{download(text,name);}};};
  citing($('#cite-prospectivity'),prospectivityCitation,'zoghlami2026prospectivity.bib');
  citing($('#cite'),paperCitation,'zoghlami2026.bib');citing($('#cite-ground'),groundCitation,'zoghlami2026wells.bib');
  if(page==='recorder')disposePlate=mountTour($('.fieldwork'),t,pipes,lang==='ar',num);
  if(oldStudy&&index===0)startPipes();
  if($('#download-scores'))$('#download-scores').onclick=()=>download(JSON.stringify({synthetic:scores,mimii:pumps,pipes},null,2),'ALMA-scores.json');
  if(page==='contribute')startDraft();
  if(page==='analysis')showResult(sample,$('#saved'));
  if(page==='overview')startMap();
  if(page==='assistant')startAssistant();
}
// #research/intelligence, #sense/kit and #sense/case open the page at that part.
const jumpTo=()=>{const part=location.hash.slice(1).split('/')[1],target=part&&/^(research|sense)\//.test(location.hash.slice(1))&&document.getElementById(part);if(!target)return false;target.scrollIntoView();target.tabIndex=-1;target.focus({preventScroll:true});return true;};
$('.brand').onpointerenter=()=>{if(!$('.lead')){setMark(0);setTimeout(()=>setMark(1),420);}};
$('#export').onclick=()=>download(reportText(location.hash==='#analysis'?sample:result),`ALMA-${farm.farm_id}-${lang}.md`);
$('#language').onchange=e=>{lang=e.target.value;t=wordsFor(lang);render();};
const focusPage=()=>{const h=$('#main h1')??$('#main');h.tabIndex=-1;h.focus({preventScroll:true});};
window.onhashchange=()=>{render();if(!jumpTo()){window.scrollTo(0,0);focusPage();}};
render();jumpTo();
