import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,readFileSync} from 'node:fs';
import {notebooks,markdown,readNotebook} from '../lib/notebooks.js';
import {notebookPage} from '../public/notebook.js';

const root=new URL('../',import.meta.url),blob='https://github.com/Wassimply/project-alma/blob/main/';
const raw=book=>JSON.parse(readFileSync(new URL('notebooks/'+book.file,root),'utf8'));
const books=Object.entries(notebooks);
const words=Object.fromEntries(['code','output','sections','openColab','github','download','rerun','back','english'].map(k=>[k,`<${k}>`]));
const links={colab:'https://example.org/?a=1&b="2"',github:'https://example.org/g',download:'x.ipynb'};

test('all four notebooks parse and ran without errors',()=>{
  assert.deepEqual(books.map(([key,b])=>[key,b.number]),[['pipes','03'],['pumps','02'],['controls','01'],['shift','04']]);
  for(const [,book] of books){
    const {cells}=raw(book);
    assert.equal(book.cells.length,cells.length);
    assert.ok(book.title&&!book.title.includes('ALMA 0'));
    const code=cells.filter(c=>c.cell_type==='code');
    code.forEach((cell,i)=>{
      assert.equal(cell.execution_count,i+1,`${book.file} ${cell.id}`);
      assert.ok(cell.outputs.every(o=>o.output_type!=='error'&&o.name!=='stderr'),`${book.file} ${cell.id}`);
    });
  }
  assert.ok(books.reduce((n,[,b])=>n+readFileSync(new URL('notebooks/'+b.file,root)).length,0)<1.2e6);
});

test('the setup cell opens each notebook and stays silent',()=>{
  const setups=books.map(([,book])=>{
    assert.deepEqual(book.cells.flatMap((c,i)=>c.setup?[i]:[]),[1]);
    assert.deepEqual(book.cells[1].outputs,[]);
    return book.cells[1].source;
  });
  assert.equal(new Set(setups).size,1);
  assert.match(setups[0],/evals\/score\.py[\s\S]*'--depth', '1'[\s\S]*Wassimply\/project-alma\.git[\s\S]*project-alma\/notebooks/);
});

test('text cells contain only the markup the renderer writes',()=>{
  for(const [,book] of books)for(const {kind,html} of book.cells)if(kind==='text'){
    for(const [,tag,attributes] of html.matchAll(/<\/?([a-z]\w*)([^>]*)>/gi)){
      assert.ok(['p','h2','h3','ul','ol','li','strong','em','code','a'].includes(tag),tag);
      assert.ok(!attributes||/^ href="https?:\/\/[^"]+" target="_blank" rel="noopener"$/.test(attributes),attributes);
    }
    assert.doesNotMatch(html,/<script|\son\w+\s*=|javascript:|\0/i);
    assert.doesNotMatch(html,/\*\*|\]\(/);
  }
});

test('hostile markdown and tables come out inert',()=>{
  const html=markdown('# <img src=x onerror=a>\n\n<script>x</script> [a](javascript:alert) [b](//evil.test) [c](../../../../evil) [d](https://e.test/"onclick=x)\n\n- `**<b>**`');
  assert.doesNotMatch(html,/<(script|img|b)\b|javascript|evil/);
  assert.equal([...html.matchAll(/<a /g)].length,1);
  assert.ok(html.includes('href="https://e.test/&#34;onclick=x"'));
  assert.ok(html.includes('<code>**&#60;b&#62;**</code>'));
  const cell={cell_type:'code',id:'x',metadata:{},source:'1',outputs:[{output_type:'display_data',data:{'text/html':
    '<table onclick="x"><thead><tr><th></th><th>n</th></tr></thead><tbody><tr><th rowspan="2">a&lt;b</th><td>1<script>y</script></td></tr><tr><td>2</td></tr></tbody></table>'}}]};
  const book=readNotebook('t.ipynb',JSON.stringify({cells:[{cell_type:'markdown',source:'# ALMA 09 · T<i>'},cell]}));
  assert.deepEqual(book.cells[1].outputs,[{kind:'table',columns:['','n'],rows:[['a<b','1y'],['a<b','2']],heads:1}]);
  const page=notebookPage(book,words,links);
  assert.doesNotMatch(page,/<script|<i>|a<b/);
});

test('links into the repository point at files that exist',()=>{
  let count=0;
  for(const [,book] of books)for(const {html=''} of book.cells)for(const [,href] of html.matchAll(/href="([^"]+)"/g)){
    if(!href.startsWith(blob))continue;
    count++;
    assert.ok(existsSync(new URL(href.slice(blob.length),root)),href);
  }
  assert.ok(count>8);
});

test('outputs keep every table and image, and no audio data',()=>{
  const alts=[];
  for(const [,book] of books){
    const outputs=book.cells.flatMap(c=>c.outputs??[]),source=raw(book).cells.flatMap(c=>c.outputs??[]);
    const has=pattern=>source.filter(o=>pattern.test(JSON.stringify(o.data??{}))).length;
    assert.equal(outputs.filter(o=>o.kind==='image').length,has(/"image\//));
    assert.equal(outputs.filter(o=>o.kind==='table').length,has(/<table/));
    for(const o of outputs){
      if(o.kind==='image'){
        assert.match(o.src,/^data:image\/(png|jpeg);base64,[A-Za-z\d+/]+=*$/);
        assert.ok(o.alt.length>60);
        alts.push(o.alt);
      }
      if(o.kind==='table')assert.ok(o.rows.every(r=>r.length===o.columns.length));
      if(o.kind==='print')assert.ok(o.text);
    }
  }
  assert.equal(new Set(alts).size,alts.length);
  const text=JSON.stringify(notebooks);
  assert.doesNotMatch(text,/data:audio|<table|<div/);
  assert.ok(notebooks.controls.cells.some(c=>c.outputs?.some(o=>o.kind==='audio')));
});

test('the layout notebook states the stored numbers and its limits',()=>{
  const {all,shape,hydrophone,accelerometer}=JSON.parse(readFileSync(new URL('results/pipes/shift.json',root)));
  const {repeat}=JSON.parse(readFileSync(new URL('results/survey/plan.json',root)));
  const text=notebooks.shift.cells.map(c=>c.html??'').join(' ').replace(/<[^>]+>/g,'');
  for(const claim of [`${shape.layout_exceeds_leak} of 32`,`${all.check.same_leak_layout_exceeds} of 32`,
    `from ${hydrophone.layout_exceeds_leak} of 32 to ${hydrophone.check.same_leak_layout_exceeds} of 32`,
    `from ${accelerometer.layout_exceeds_leak} to ${accelerometer.check.same_leak_layout_exceeds}`,
    `median ${all.check.between_leaks.median.toFixed(1)} dB`,`${all.leak.median.toFixed(1)} dB between a leak and an intact line`,
    ...[1.5,2,3].map(v=>`${Math.round(100*repeat.find(r=>r.repeat===v).held.located)}%`),
    'SIMULATED','has not been built','exploratory'])assert.ok(text.includes(claim),claim);
  assert.equal(all.layout_exceeds_leak,29);
});

test('the page escapes its words, lists each section and avoids hash links',()=>{
  for(const [,book] of books){
    const page=notebookPage(book,words,links);
    assert.doesNotMatch(page,/<(code|sections|rerun|english)>(?:<|$)|undefined/);
    assert.ok(page.includes('&#60;openColab&#62;')&&page.includes('b=&#34;2&#34;'));
    const jumps=[...page.matchAll(/data-jump="(\d+)"/g)].map(m=>Number(m[1]));
    assert.equal(jumps.length,book.cells.map(c=>c.html??'').join('').match(/<h2>/g).length);
    // Each section starts its own cell, so a jump lands on the heading.
    for(const i of jumps)assert.ok(book.cells[i].html.startsWith('<h2>'));
    assert.deepEqual([...page.matchAll(/href="(#[^"]*)"/g)].map(m=>m[1]),['#papers']);
    assert.equal(page.match(/<details>/g).length,book.cells.filter(c=>c.kind==='code').length);
    assert.match(page,/class="nb-body" dir="ltr" lang="en"/);
  }
});
