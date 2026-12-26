import {seriesLibrary} from './series.js';
import {groundSources,projectRepo} from './groundcopy.js';
// The groundwater pages. Every statement about results carries one of four labels.
export const groundTag=(w,key)=>`<span class="tag ${key}"><i aria-hidden="true"></i>${w.labels[key]}</span>`;
const outward=(x,href,text)=>`<a class="textLink" href="${href}" target="_blank" rel="noopener">${text}${x.icon('out',15)}</a>`;
const onward=(x,href,text)=>`<a class="textLink" href="${href}">${text}${x.icon('arrow',16)}</a>`;

// ---- Figures ----
// How far well positions alone go. The axis starts at 0.50 because that is what guessing scores.
export function positionFigure(w,x){
  const {splits,later}=x.ground.position,values=[...splits.map(s=>s.auc),later.auc],at=v=>((v-.5)/.35*100).toFixed(1)+'%';
  return `<figure class="scoreplot"><figcaption>${w.barAxis}</figcaption>
    <ul>${values.map((v,i)=>`<li><span>${w.barRows[i]}</span><div aria-hidden="true"><i style="width:${at(v)}"></i></div><bdi>${x.dec(v)}</bdi></li>`).join('')}</ul>
    <div class="scoreplot-axis" aria-hidden="true"><div>${[.5,.6,.7,.8].map(v=>`<span style="inset-inline-start:${at(v)}">${x.dec(v)}${v===.5?`<b>${w.barGuess}</b>`:''}</span>`).join('')}</div></div>
    <p class="fine">${w.barNote}</p>
    <p class="fine source"><bdi><a href="https://www.waterconnect.sa.gov.au/Systems/GD" target="_blank" rel="noopener">WaterConnect, Government of South Australia</a> · <a href="https://creativecommons.org/licenses/by/3.0/au/" target="_blank" rel="noopener">CC BY 3.0 AU</a></bdi></p></figure>`;
}
export function strengthFigure(w,x){
  const rows=x.ground.strength.maps.filter(r=>r.place!=='Frome, South Australia'),percent=v=>{const x=100*v,r=Math.round(x);return Math.abs(x-Math.floor(x)-.5)<1e-6&&r%2?r-1:r;};   // halves go to the even number, as in the research documents
  return `<figure class="rangeplot"><figcaption>${w.strengthAxis}</figcaption>${['HA','HB','HC'].map(test=>`<div class="range-group"><strong>${w.strengthNames[test]}</strong>
      ${rows.filter(r=>r.test===test).map(r=>{const [a,b]=r.shows.map(percent);return `<div class="range-row${test==='HB'?' main':''}"><span>${w.strengthArea(r.area_km)}</span><div aria-hidden="true"><i style="inset-inline-start:${a}%;width:${b-a}%"></i></div><bdi dir="ltr">${a}–${b}${w.percent}</bdi></div>`;}).join('')}</div>`).join('')}
    <div class="range-row range-axis" aria-hidden="true"><span></span><div>${[0,50,100].map(v=>`<em style="inset-inline-start:${v}%">${v}${w.percent}</em>`).join('')}</div><bdi></bdi></div>
    <p class="fine">${w.strengthNote(x.dec(.05),x.dec(.03))}</p></figure>`;
}
// Exact odds for 42 hidden pairs: 27 right or more passes, 21 or fewer is rejected.
export function pairOdds(right,pairs=42,pass=27,reject=21){
  let choose=1,passes=0,rejected=0;
  for(let k=0;k<=pairs;k++){
    const chance=choose*right**k*(1-right)**(pairs-k);
    if(k>=pass)passes+=chance;
    if(k<=reject)rejected+=chance;
    choose=choose*(pairs-k)/(k+1);
  }
  const p=Math.round(100*passes),r=Math.round(100*rejected);
  return [p,100-p-r,r];
}
export const pairFigure=w=>`<div class="pairs"><label for="pair-right"><span>${w.pairLabel}</span><output id="pair-value" for="pair-right"></output></label>
  <input id="pair-right" type="range" min="50" max="90" step="5" value="50">
  <div class="pair-dots" aria-hidden="true">${'<i></i>'.repeat(100)}</div>
  <ul class="pair-key" aria-hidden="true">${w.pairParts.map((name,i)=>`<li class="${['pass','none','reject'][i]}"><i></i>${name}<b></b></li>`).join('')}</ul>
  <p role="status" class="pair-say"></p><p class="fine">${w.pairNote}</p></div>`;
export function mountPairs(root,w,num){
  const range=root.querySelector('#pair-right');if(!range)return;
  const dots=[...root.querySelectorAll('.pair-dots i')],counts=[...root.querySelectorAll('.pair-key b')],say=root.querySelector('.pair-say');
  const show=()=>{
    const [p,n,r]=pairOdds(range.value/100);
    dots.forEach((d,i)=>d.className=i<p?'pass':i<p+n?'none':'reject');
    [p,n,r].forEach((v,i)=>counts[i].textContent=num(v));
    root.querySelector('#pair-value').textContent=num(Number(range.value))+w.percent;say.textContent=w.pairSay(p,n,r);
    range.setAttribute('aria-valuetext',range.value+w.percent);
  };
  range.oninput=show;show();
}

// ---- Shared blocks ----
export const almaAuthor = `<a class="alma-author" href="https://www.linkedin.com/in/wassimzoghlami/" target="_blank" rel="noopener author"><bdi>Wassim Zoghlami</bdi></a>`;
export const prospectivityTitle = 'Groundwater Prospectivity Mapping with SI and Earth Observation';
export const prospectivityCitation = `@techreport{zoghlami2026prospectivity,
  author = {Zoghlami, Wassim},
  title = {{${prospectivityTitle}}},
  institution = {Project ALMA},
  type = {Working paper},
  year = {2026},
  month = dec,
  url = {https://wassimply.github.io/project-alma/ALMA-prospectivity.pdf}
}`;
export function prospectivityPaper(w,x,library=false){
  const link=x.paper('prospectivity');
  const more=library
    ? `<button type="button" class="textLink" id="cite-prospectivity">${w.cite}</button>`
    : onward(x,'#papers',w.allPapers);
  return `<section class="home-paper" aria-labelledby="home-paper-title">
    <div><small>${w.paperLabel} · ${almaAuthor}</small>
      <h2 id="home-paper-title" lang="en" dir="ltr"><a href="https://wassimply.github.io/project-alma/groundwater-prospectivity.html">${prospectivityTitle}</a></h2>
      <p>${w.prospectivitySummary}</p>
      <div class="line"><a class="primary" ${link}>${x.icon('export',16)}${w.download}</a>${more}</div></div>
    <a class="paper-cover" ${link} aria-label="${w.download} · ${prospectivityTitle}"><img src="${x.art.prospectivityCover}" width="620" height="877" alt="" loading="lazy"></a></section>`;
}
export function workingPaper(w,x){
  const cover=`<a class="paper-cover" ${x.paper('groundwater')}><img src="${x.art.groundCover}" width="620" height="877" alt="${w.paperAlt}" loading="lazy"></a>`;
  const download=`<a class="primary" ${x.paper('groundwater')}>${x.icon('export',16)}${w.download}</a>`;
  return `<section class="paper-feature">${cover}
    <div><h2 lang="en" dir="ltr">${w.paperTitle}</h2><p class="paper-sub" lang="en" dir="ltr">${w.paperSub}</p>
      <p class="paper-author"><a href="https://de.linkedin.com/in/wassimzoghlami" target="_blank" rel="noopener author">Wassim Zoghlami</a><span>${w.paperState}</span></p>
      <p>${w.paperText}</p>
      <div class="line">${download}<a class="secondary" ${x.paper('groundwater-proposal')}>${w.proposal}</a><button type="button" class="textLink" id="cite-ground">${w.cite}</button></div></div></section>`;
}
export const groundCitation=`@misc{zoghlami2026wells,
  author = {Zoghlami, Wassim},
  title  = {Where the Wells Already Are: A Position-Only Baseline and the Strength of Planned Tests for Groundwater Mapping},
  year   = {2026},
  month  = dec,
  note   = {Working paper, not peer reviewed},
  url    = {https://github.com/Wassimply/project-alma}
}`;
const simpleTable=(head,rows,cls='')=>`<div class="tablewrap"><table class="ledger plain ${cls}"><thead><tr>${head.map(h=>`<th scope="col">${h}</th>`).join('')}</tr></thead>
  <tbody>${rows.map(([first,...rest])=>`<tr><th scope="row">${first}</th>${rest.map((cell,i)=>`<td data-head="${head[i+1]}">${cell}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const viewTools=(w,x)=>{const tool=(attrs,label,name)=>`<button type="button" ${attrs} aria-label="${label}" title="${label}">${x.icon(name,16)}</button>`;
  return `<div class="stage-tools" dir="ltr">${tool('data-zoom=".85"',w.explorer.closer,'plus')}${tool('data-zoom="1.18"',w.explorer.farther,'minus')}${tool('data-recentre',w.explorer.recentre,'reset')}</div>`;};
function explorer(w,x,label,options){
  return `<section class="explore"><div class="explore-view"><canvas tabindex="0" role="img" aria-label="${w.sceneLabel}"></canvas><img class="explore-still" src="${x.art.valley}" alt="${w.sceneLabel}"><div class="stage-marks" aria-hidden="true"></div>
      <small class="stage-note">${w.dragNote}</small>${viewTools(w,x)}</div>
    <div class="explore-side"><fieldset class="segmented pills"><legend>${label}</legend><div>${options.map(([key,name],i)=>`<button type="button" data-show="${key}" aria-pressed="${i===0}">${name}</button>`).join('')}</div></fieldset>
      <div class="explore-text" aria-live="polite"></div></div></section>`;
}

export const starLink=w=>`<a class="textLink repo-star" href="${projectRepo}" target="_blank" rel="noopener" aria-label="${w.starLabel}" title="${w.starLabel}">
  <svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="m12 2 3.1 6.4 7 1-5.1 5 1.2 7-6.2-3.3-6.2 3.3 1.2-7-5.1-5 7-1Z"/></svg>
  <span>${w.starLabel}</span></a>`;

// ---- Pages ----
const pilotReport='https://wassimply.github.io/project-alma/tug-hill.html';
export function pilotStudy(w,x){
  const t=w.pilot, {n,scores,vibration_added}=x.ground.fusion.pooled;
  const before=scores.astra_satellite_geology.log_mae, after=scores.astra_fusion.log_mae;
  const gain=x.num(Math.round(100*(1-after/before)));
  const row=(label,value)=>`<li><span>${label}</span><bdi>${x.dec(value,4)}</bdi></li>`;
  return `<section class="pilot-study">
    <div><span class="pilot-place">${t.place}</span>
      <h2>${t.title}</h2><p>${t.intro(x.num(n),x.num(vibration_added.astra_fusion.better))}</p>
      <div class="line">${outward(x,pilotReport,t.read)}${outward(x,projectRepo+'/tree/main/research/fusion',t.method)}</div></div>
    <figure><strong dir="ltr">${gain}%</strong><figcaption>${t.metric}</figcaption>
      <ul>${row(t.before,before)}${row(t.after,after)}</ul><p class="fine">${t.unit}</p>
      <p class="pilot-limit">${t.limits}</p></figure>
    <a class="pilot-plot" href="https://wassimply.github.io/project-alma/tug-hill.png" target="_blank" rel="noopener">
      <img width="1600" height="904" loading="lazy" src="${x.art.pilotChart}" alt="${t.chart}">
      <span class="textLink">${t.zoom}${x.icon('out',15)}</span>
    </a>
    </section>`;
}

// The film. Nothing loads until someone presses play. Phones get the tall version.
const filmTall='(max-width:610px)';
function filmSection(w,x){
  return `<section class="film" id="film"><div class="film-text"><h2>${w.filmTitle}</h2><p>${w.filmText}</p></div>
    <div class="film-frame"><video data-wide="${x.art.film}" data-tall="${x.art.filmTall}" preload="none" playsinline aria-label="${w.filmLabel}" hidden></video>
      <button type="button" class="film-play" aria-label="${w.filmPlay}"><picture><source media="${filmTall}" srcset="${x.art.filmTallCover}"><img src="${x.art.filmCover}" width="1600" height="900" alt=""></picture>
        <span class="primary">${x.icon('play',18)}${w.filmWatch}<bdi>1:34</bdi></span></button></div>
    <p class="fine">${w.filmNote}</p></section>`;
}
export function mountFilm(root,w,say){
  const video=root.querySelector('.film video'),cover=root.querySelector('.film-play'),jump=root.querySelector('.film-jump');
  const close=()=>{video.hidden=true;video.controls=false;video.removeAttribute('src');video.load();cover.hidden=false;};
  const play=()=>{
    if(!cover.hidden){
      video.src=video.dataset[matchMedia(filmTall).matches?'tall':'wide'];
      cover.hidden=true;video.hidden=false;video.controls=true;
    }
    video.focus({preventScroll:true});
    video.play().catch(()=>{});   // a refused autoplay still leaves the controls
  };
  cover.onclick=play;
  video.onended=()=>{if(document.fullscreenElement===video)document.exitFullscreen();close();cover.focus({preventScroll:true});};
  video.onerror=()=>{if(video.getAttribute('src')){close();say(w.filmError);}};
  jump.onclick=()=>{root.querySelector('.film-frame').scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});play();};
  return ()=>{video.pause();video.onerror=null;video.removeAttribute('src');video.load();};
}

// The animated sensor case. The homepage shows the step names only.
function sensorCase(w,x,home=false){
  return `<section class="kit case${home?' home-case':''}" id="case"><div class="kit-side">${groundTag(w,'proposed')}<h2>${w.caseTitle}</h2><p>${w.caseText}</p>
        <ol class="lead-phases case-steps" aria-label="${w.caseStepLabel}">${w.caseSteps.map(([name,text],i)=>`<li><button type="button" data-step="${i}" aria-pressed="${i===0}"><i></i><strong>${name}</strong>${home?'':`<span>${text}</span>`}</button></li>`).join('')}</ol>
        <div class="line"><button type="button" class="lead-toggle" aria-label="${w.pause}">${x.icon('pause',16)}${x.icon('play',16)}</button>${home?onward(x,'#sense/case',w.caseLink):`<a class="textLink" download="ALMA-sensor-case.glb" href="${x.art.sensorCaseModel}">${x.icon('export',16)}${w.kitModel}</a>${outward(x,groundSources.sensorCase,w.caseDoc)}`}</div><p class="fine">${w.caseNote}</p></div>
      <div class="kit-view"><canvas tabindex="0" role="img" aria-label="${w.caseLabel}"></canvas><img class="explore-still" src="${x.art.sensorCase}" alt="${w.caseLabel}" loading="lazy"><div class="stage-marks" aria-hidden="true"></div>${viewTools(w,x)}</div></section>`;
}
export function groundHomePage(w,x){
  return `<section class="lead ground bleed">
    <div class="container lead-text"><h1>${w.headline}</h1><div><p>${w.deck}</p>
      <div class="line"><a class="primary" href="#research">${w.toResearch}${x.icon('arrow')}</a><a class="secondary" href="#manifesto">${w.manifesto}</a><button type="button" class="textLink film-jump">${x.icon('play',16)}${w.filmWatch}</button></div></div></div>
    <div class="lead-stage"><canvas role="img" aria-label="${w.sceneLabel}"></canvas><img class="lead-still" src="${x.art.valley}" alt="${w.sceneLabel}"><div class="stage-marks" aria-hidden="true"></div></div>
    <div class="container lead-steps"><div class="lead-phases four" role="group" aria-label="${w.stepLabel}">${w.steps.map(([name,text],i)=>`<button type="button" data-phase="${i}" aria-pressed="${i===0}"><i></i><strong>${name}</strong><span>${text}</span></button>`).join('')}</div>
      <p class="fine"><button type="button" class="lead-toggle" aria-label="${w.pause}">${x.icon('pause',16)}${x.icon('play',16)}</button>${w.sceneNote}</p></div>
  </section>
  ${filmSection(w,x)}
  ${seriesLibrary(w,x,'home')}
  ${prospectivityPaper(w,x)}
  <section class="parts home-kit">
    <a href="#sense/kit" aria-label="${w.viewKit}"><img src="${x.art.fieldKit}" width="1600" height="1000" alt="${w.kitLabel}" loading="lazy"></a>
    <div><h2>${w.kitIntro}</h2><p>${w.kitSummary}</p>${onward(x,'#sense/kit',w.viewKit)}</div>
  </section>
  ${sensorCase(w,x,true)}
  <section class="help bleed"><div class="container"><h2>${w.helpTitle}</h2><div><p>${w.helpText}</p><div class="line"><a class="primary" href="#contribute">${w.help}${x.icon('arrow')}</a></div></div></div></section>`;
}
export function experimentsPage(w,x){
  const {position}=x.ground;
  return `<article class="research ground-page"><h1>${w.researchTitle}</h1><p class="lead">${w.researchDeck}</p>
    ${seriesLibrary(w,x)}
  ${pilotStudy(w,x)}
    <details class="research-background"><summary>${w.backgroundTitle}</summary>
  <section class="finding cobalt bleed"><div class="container"><div class="finding-text">${groundTag(w,'result')}<h2>${w.barTitle(x.dec(position.splits[0].auc))}</h2><p>${w.barText(x.num(position.wells),x.num(Math.round(100*position.splits[0].auc)))}</p>
    ${onward(x,'#notebooks/position',w.barLink)}</div>${positionFigure(w,x)}</div></section>
  <section class="known"><div><h2>${w.knownTitle}</h2><ul>${w.known.map(([text,source,name])=>`<li>${groundTag(w,source==='review'?'result':'established')}<p>${text}</p>${outward(x,groundSources[source],name)}</li>`).join('')}</ul></div>
    <div><h2>${w.unknownTitle}</h2><ul>${w.unknown.map(text=>`<li>${groundTag(w,'hypothesis')}<p>${text}</p></li>`).join('')}</ul></div></section>
    </details>
    <dl class="tag-key"><dt class="sr">${w.labelTitle}</dt>${Object.keys(w.labels).map(key=>`<div><dt>${groundTag(w,key)}</dt><dd>${w.labelNotes[key]}</dd></div>`).join('')}</dl>
    <div class="trials">${w.tests.map(([code,name,ask,against,where,yes,no],i)=>`<section class="trial-row"><div><h2><b class="code">${code}</b>${name}</h2><p class="trial-state">${groundTag(w,'proposed')}<span>${w.notStarted}</span>${i===1?`<strong>${w.mainTest}</strong>`:''}</p></div>
      <div><p class="trial-ask">${ask}</p><dl><div><dt>${w.against}</dt><dd>${against}</dd></div><div><dt>${w.where}</dt><dd>${where}</dd></div><div><dt>${w.passes}</dt><dd>${yes}</dd></div><div><dt>${w.rejects}</dt><dd>${no}</dd></div></dl></div></section>`).join('')}</div>
    <section class="split"><div><h2>${w.ruleTitle}</h2><p>${w.ruleText}</p></div><dl class="rules">${w.rules.map(([name,text])=>`<div><dt>${name}</dt><dd>${text}</dd></div>`).join('')}</dl></section>
    <section class="split"><div><h2>${w.strengthTitle}</h2><p>${w.strengthText}</p>${onward(x,'#notebooks/strength',w.strengthBook)}</div>${strengthFigure(w,x)}</section>
    <section class="split" id="pair-test"><div><h2>${w.pairTitle}</h2><p>${w.pairText}</p></div>${pairFigure(w)}</section>
    <section class="split" id="intelligence"><div>${groundTag(w,'proposed')}<h2><bdi>${w.intelTitle}</bdi></h2><p>${w.intelText}</p></div><dl class="rules">${w.intel.map(([name,text])=>`<div><dt>${name}</dt><dd>${text}</dd></div>`).join('')}</dl></section>
    <section class="split"><div><h2>${w.limitsTitle}</h2></div><ul class="plain-list">${w.limits.map(t=>`<li>${t}</li>`).join('')}</ul></section>
    <section class="split"><div><h2>${w.documents}</h2></div><div class="doc-links">${w.docs.map(([key,name])=>outward(x,groundSources[key],name)).join('')}</div></section></article>`;
}
export function earthPage(w,x){
  return `<article class="ground-page wide-page"><div class="page-head"><h1>${w.earthTitle}</h1><p class="lead">${w.earthDeck}</p></div>
    ${explorer(w,x,w.layerLabel,Object.entries(w.layers).map(([key,[name]])=>[key,name]))}
    <section class="split"><div>${groundTag(w,'proposed')}<h2>${w.methodTitle}</h2><p>${w.methodText}</p></div><ol class="step-list">${w.method.map(t=>`<li>${t}</li>`).join('')}</ol></section>
    <section class="full"><div class="full-head"><h2>${w.wellsTitle}</h2><p>${w.wellsText}</p></div>${simpleTable(w.wellsHead,w.wells)}${outward(x,groundSources.datasets,w.wellsLink)}</section>
    <section class="split"><div><h2>${w.mapRulesTitle}</h2></div><ul class="plain-list">${w.mapRules.map(t=>`<li>${t}</li>`).join('')}</ul></section></article>`;
}
export function sensePage(w,x){
  return `<article class="ground-page wide-page"><div class="page-head"><h1>${w.senseTitle}</h1><p class="lead">${w.senseDeck}</p></div>
    ${explorer(w,x,w.methodLabel,Object.entries(w.methods).map(([key,[name]])=>[key,name]))}
    <section class="full"><div class="full-head"><h2>${w.tableTitle}</h2></div>${simpleTable(w.tableHead,w.table)}${outward(x,groundSources.sensing,w.tableLink)}</section>
    <section class="kit" id="kit"><div class="kit-view"><canvas tabindex="0" role="img" aria-label="${w.kitLabel}"></canvas><img class="explore-still" src="${x.art.fieldKit}" alt="${w.kitLabel}"><div class="stage-marks" aria-hidden="true"></div>${viewTools(w,x)}</div>
      <div class="kit-side">${groundTag(w,'proposed')}<h2>${w.kitTitle}</h2><p>${w.kitText}</p>
        <ul class="kit-parts">${Object.entries(w.kitParts).map(([key,[name,text]])=>`<li><button type="button" data-part="${key}" aria-pressed="false"><strong>${name}</strong><span>${text}</span></button></li>`).join('')}</ul>
        <div class="line"><button type="button" class="secondary" id="kit-open" aria-pressed="false">${w.kitOpen}</button><a class="textLink" download="ALMA-field-kit.glb" href="${x.art.fieldKitModel}">${x.icon('export',16)}${w.kitModel}</a>${outward(x,groundSources.kit,w.kitDoc)}</div><p class="fine">${w.kitNote}</p></div></section>
    ${sensorCase(w,x)}
    <section class="full"><div class="full-head"><h2>${w.gatesTitle}</h2><p>${w.gatesText}</p></div>${simpleTable(w.gatesHead,w.gates)}</section>
    <section class="split"><div><h2>${w.pairTitle}</h2><p>${w.pairText}</p></div>${pairFigure(w)}</section>
    <aside class="aside">${groundTag(w,'hypothesis')}<p>${w.recorderNote}</p>${onward(x,'#recorder-3d',w.recorderLink)}</aside></article>`;
}
export function openPage(w,x,books){
  return `<article class="research ground-page"><h1>${w.openTitle}</h1><p class="lead">${w.openDeck}</p>
    <ul class="open-list">${w.openRows.map(([key,name,text])=>{const away=key==='folder';return `<li><a href="${away?groundSources.folder:'#'+key}"${away?' target="_blank" rel="noopener"':''}><strong>${name}${x.icon(away?'out':'arrow',20)}</strong><span>${text}</span></a></li>`;}).join('')}</ul>
    ${prospectivityPaper(w,x,true)}
    ${workingPaper(w,x)}<section class="full"><div class="full-head"><h2>${w.booksTitle}</h2><p>${w.booksText}</p></div>${books}</section></article>`;
}
export function principlesPage(w,x){
  return `<article class="reading ground-page"><h1>${w.manifestoTitle}</h1>${w.principles.map(([name,text])=>`<section class="creed"><h2>${name}</h2><p>${text}</p></section>`).join('')}
    <div class="line"><a class="primary" href="#contribute">${w.help}${x.icon('arrow')}</a>${onward(x,'#manifesto/flow',w.flowManifesto)}</div></article>`;
}
export const needsList=w=>`<dl class="rules needs">${w.needs.map(([name,text])=>`<div><dt>${name}</dt><dd>${text}</dd></div>`).join('')}</dl>`;
export function flowBar(w,active){
  const links={flow:'#flow',results:'#flow/results',recorder:'#recorder-3d',overview:'#overview',about:'#about'};
  return `<div class="flow-bar bleed"><div class="container"><p><a href="#flow" dir="ltr">${w.flowName}</a><span>${w.flowNote}</span></p><nav aria-label="${w.flowName}">${Object.entries(links).map(([key,href])=>`<a href="${href}"${key===active?' aria-current="page"':''}>${w.flowNav[key]}</a>`).join('')}</nav></div></div>`;
}
