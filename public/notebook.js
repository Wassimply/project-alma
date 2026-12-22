// Shows one executed notebook. The data comes from lib/notebooks.js, where text cells are already escaped.
const notebookEscape=value=>String(value??'').replace(/[&<>"']/g,c=>`&#${c.charCodeAt()};`);

// The first line that says something: skip blanks, imports and the search for the repository. Comments lose their mark.
function notebookPeek(source){
  const lines=source.split('\n').map(line=>line.trim()).filter(Boolean);
  const line=lines.find(line=>!/^(import|from|root|if root\.|assert \(root|sys\.path)\b/.test(line))??lines[0]??'';
  return line.replace(/^#\s*/,'');
}
function notebookTable({columns,rows,heads=0}){
  const cell=(value,i)=>i<heads?`<th scope="row">${notebookEscape(value)}</th>`:`<td>${notebookEscape(value)}</td>`;
  return `<div class="nb-table" role="region" aria-label="Table" tabindex="0"><table>
    <thead><tr>${columns.map(name=>name?`<th scope="col">${notebookEscape(name)}</th>`:'<td></td>').join('')}</tr></thead>
    <tbody>${rows.map(row=>`<tr>${row.map(cell).join('')}</tr>`).join('')}</tbody></table></div>`;
}
function notebookOutput(output){
  if(output.kind==='image')return `<div class="nb-figure" tabindex="0" role="group" aria-label="Figure"><img src="${notebookEscape(output.src)}" alt="${notebookEscape(output.alt)}"${output.width?` width="${notebookEscape(output.width)}"`:''}></div>`;
  if(output.kind==='table')return notebookTable(output);
  if(output.kind==='audio')return `<p class="nb-note">${notebookEscape(output.note)}</p>`;
  return `<pre class="nb-print" tabindex="0">${notebookEscape(output.text)}</pre>`;
}
function notebookCell(cell,index,words){
  if(cell.kind==='text')return `<section class="nb-text" data-cell="${index}" tabindex="-1">${cell.html}</section>`;
  return `<section class="nb-code${cell.setup?' nb-setup':''}" data-cell="${index}">
    <details><summary><bdi>${notebookEscape(words.code)}</bdi><code>${notebookEscape(notebookPeek(cell.source))}</code></summary>
      <pre tabindex="0"><code>${notebookEscape(cell.source)}</code></pre></details>
    ${cell.outputs.length?`<div class="nb-output" role="group" aria-label="${notebookEscape(words.output)}">${cell.outputs.map(notebookOutput).join('')}</div>`:''}
  </section>`;
}
const notebookIcon=path=>`<svg class="icon" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${path}"/></svg>`;
// links: colab, github, download, and optionally back (the library by default).
export function notebookPage(book,words,links){
  const sections=book.cells.flatMap((cell,index)=>cell.kind==='text'
    ?[...cell.html.matchAll(/<h2>(.*?)<\/h2>/g)].map(([,html])=>({index,label:html.replace(/<[^>]*>/g,'')})):[]);
  const away=(href,label)=>href?`<a class="nb-action" href="${notebookEscape(href)}" target="_blank" rel="noopener">${notebookEscape(label)}${notebookIcon('M7 17 17 7M8 7h9v9')}</a>`:'';
  return `<article class="nb">
    <div class="nb-head">
      <a class="nb-back" href="${notebookEscape(links.back??'#papers')}">${notebookEscape(words.back)}</a>
      <p class="nb-number"><bdi>ALMA ${notebookEscape(book.number)}</bdi></p>
      <h1 dir="ltr" lang="en">${notebookEscape(book.title)}</h1>
      <div class="nb-actions">${away(links.colab,words.openColab)}${away(links.github,words.github)}
        ${links.download?`<a class="nb-action" href="${notebookEscape(links.download)}" download="${notebookEscape(book.file)}">${notebookEscape(words.download)}${notebookIcon('M12 3v12m-5-5 5 5 5-5M5 21h14')}</a>`:''}</div>
      <p class="nb-hint">${[words.rerun,words.english].filter(Boolean).map(notebookEscape).join(' ')}</p>
    </div>
    <div class="nb-layout">
      <div class="nb-sections" role="navigation" aria-label="${notebookEscape(words.sections)}"><p>${notebookEscape(words.sections)}</p>
        <ol dir="ltr" lang="en">${sections.map(({index,label})=>`<li><button type="button" data-jump="${index}">${label}</button></li>`).join('')}</ol></div>
      <div class="nb-body" dir="ltr" lang="en">${book.cells.map((cell,index)=>notebookCell(cell,index,words)).join('')}</div>
    </div>
  </article>`;
}
// Buttons, not hash links: the hash is the router.
export function mountNotebook(root){
  root.querySelector('.nb-sections')?.addEventListener('click',event=>{
    const button=event.target.closest('[data-jump]');
    if(!button)return;
    const target=root.querySelector(`[data-cell="${button.dataset.jump}"]`);
    const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
    target?.scrollIntoView({behavior:calm?'auto':'smooth',block:'start'});
    target?.focus({preventScroll:true});
  });
}
