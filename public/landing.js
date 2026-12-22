import {lampFigure} from './findings.js';
// The landing page and the table of results. The page passes in its icons, links and data.
const landingBooks=['shift','pipes','pumps','controls'];
export function landingPage(w,{icon,paper,pipes,clips,cover,farmArt,words}){
  const clip=(name,i)=>`<div class="quiz-clip"><span>${w.clip} <b>${name}</b></span><audio aria-label="${w.clip} ${name}" controls preload="none" src="${clips[i]}"></audio>
    <button type="button" class="secondary" data-pick="${name}" aria-pressed="false" aria-label="${w.choose}: ${w.clip} ${name}">${w.choose}</button></div>`;
  return `<section class="lead bleed">
    <div class="container lead-text"><h1>${w.headline}</h1>
      <div><p>${w.deck}</p><div class="line"><a class="primary" href="#recorder-3d">${w.openSurvey}${icon('arrow')}</a><a class="secondary" href="#papers">${w.readPaper}</a></div></div></div>
    <div class="lead-stage"><canvas role="img" aria-label="${w.sceneLabel}"></canvas><img class="lead-still" src="${farmArt}" alt="${w.sceneLabel}"><div class="stage-marks" aria-hidden="true"></div></div>
    <div class="container lead-steps"><div class="lead-phases" role="group" aria-label="${w.stepLabel}">${w.steps.map(([name,text],i)=>`<button type="button" data-phase="${i}" aria-pressed="${i===0}"><i></i><strong>${name}</strong><span>${text}</span></button>`).join('')}</div>
      <p class="fine"><button type="button" class="lead-toggle" aria-label="${w.pause}">${icon('pause',16)}${icon('play',16)}</button>${w.sceneNote}</p></div>
  </section>
  <section class="finding cobalt bleed"><div class="container"><div class="finding-text"><h2>${w.shiftTitle}</h2><p>${w.shiftText(pipes.movement.layout_exceeds_leak,pipes.movement.comparisons)}</p>
    <a class="textLink" href="#flow/results">${w.allResults}${icon('arrow',16)}</a></div><div id="shift"></div></div></section>
  <section class="finding wide"><div class="finding-text"><h2>${w.lampsTitle}</h2><p>${w.lampsText}</p><a class="textLink" href="#research/pipes">${w.study}${icon('arrow',16)}</a></div>${lampFigure(w,pipes.tests)}</section>
  <section class="finding stacked"><div class="finding-text"><h2>${w.repeatTitle}</h2><p>${w.repeatText}</p></div><div id="repeat"></div></section>
  <section class="quiz bleed"><div class="container"><div><h2>${w.pumpTitle}</h2><p>${w.pumpText}</p></div>
    <div class="quiz-clips">${clip('A',0)}${clip('B',1)}</div>
    <div class="quiz-answer" hidden><p class="quiz-verdict" role="status"></p><p>${w.pumpAnswer}</p><div class="line"><a class="textLink" href="#research/pumps">${w.study}${icon('arrow',16)}</a><button type="button" class="textLink" id="hide-answer">${w.pumpAgain}</button></div></div>
    <p class="fine quiz-source"><a href="https://doi.org/10.5281/zenodo.3384388" target="_blank" rel="noopener">MIMII, Hitachi, Ltd.</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a></p></div></section>
  ${paperFeature(w,{icon,paper,cover,more:true})}
  <section class="books-home"><div class="finding-text"><h2>${w.booksTitle}</h2><p>${w.booksText}</p></div>${bookList(w,icon)}</section>
  <section class="closing">
    <figure class="plate"><div class="art"><canvas hidden width="1300" height="878" aria-hidden="true"></canvas><img src="river.png" width="1300" height="867" alt="" loading="lazy"></div>
      <figcaption><span>${words.fig}</span><div class="plate-controls"><button type="button">ASCII</button><button type="button">${words.atlas}</button><button type="button" data-play="${words.play}" data-pause="${words.pause}">Ⅱ</button></div></figcaption></figure>
    <div><h2>${w.whyTitle}</h2><p>${w.whyText}</p><div class="line"><a class="primary" href="#contribute">${w.whyLink}${icon('arrow')}</a><a class="secondary" href="#about">${w.brief}</a></div>
      <div class="closing-farm"><h3>${w.farmTitle}</h3><p>${w.farmText}</p><a class="textLink" href="#overview">${w.farmLink}${icon('arrow',16)}</a></div></div>
  </section>`;
}
export function paperFeature(w,{icon,paper,cover,more}){
  return `<section class="paper-feature"><a class="paper-cover" ${paper('paper')}><img src="${cover}" width="620" height="877" alt="${w.paperAlt}" loading="lazy"></a>
    <div><h2 lang="en" dir="ltr">${w.paperTitle}</h2><p class="paper-sub" lang="en" dir="ltr">${w.paperSub}</p>
      <p class="paper-author"><a href="https://de.linkedin.com/in/wassimzoghlami" target="_blank" rel="noopener author">Wassim Zoghlami</a><span>${w.paperState}</span></p>
      <p>${w.paperText}</p>
      <div class="line"><a class="primary" ${paper('paper')}>${icon('export',16)}${w.download}</a><button type="button" class="secondary" id="cite">${w.cite}</button>${more?`<a class="textLink" href="#papers">${w.morePapers}${icon('arrow',16)}</a>`:''}</div></div></section>`;
}
export function bookList(w,icon,keys=landingBooks){
  return `<ul class="book-list">${keys.map(key=>`<li><a href="#notebooks/${key}"><strong>${w.books[key][0]}</strong><span>${w.books[key][1]}</span></a>
    <a class="textLink" href="#notebooks/${key}" aria-label="${w.readBook}: ${w.books[key][0]}">${w.readBook}${icon('arrow',16)}</a><a class="textLink" href="${colabLink(key)}" target="_blank" rel="noopener" aria-label="${w.colab}: ${w.books[key][0]}">${w.colab}${icon('out',15)}</a></li>`).join('')}</ul>`;
}
export const groundBooks=['position','strength'];
export const bookFiles={position:'05_position_baseline.ipynb',strength:'06_test_strength.ipynb',shift:'04_layout_shift.ipynb',pipes:'03_pipe_transfer.ipynb',pumps:'02_pumps.ipynb',controls:'01_evaluation.ipynb'};
export const colabLink=key=>`https://colab.research.google.com/github/Wassimply/project-alma/blob/main/notebooks/${bookFiles[key]}`;
export function resultLedger(w,icon){
  return `<table class="ledger"><thead><tr>${w.ledgerHead.map(h=>`<th scope="col">${h}</th>`).join('')}<td></td></tr></thead><tbody>${w.ledger.map(([question,answer,source,key])=>
    `<tr><th scope="row">${question}</th><td>${answer}</td><td>${source}</td><td>${key?`<a class="textLink" href="#notebooks/${key}" aria-label="${w.openBook}: ${question}">${w.openBook}${icon('arrow',15)}</a>`:''}</td></tr>`).join('')}</tbody></table>`;
}
export const paperCitation=`@misc{zoghlami2026pipe,
  author = {Zoghlami, Wassim},
  title  = {Let Each Pipe Be Its Own Control: Layout Shift in Acoustic Leak Detection and a Pressure--Rest Survey for Buried Irrigation Lines},
  year   = {2026},
  month  = dec,
  note   = {Preprint, not peer reviewed},
  url    = {https://github.com/Wassimply/project-alma}
}`;
