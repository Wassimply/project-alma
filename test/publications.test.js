import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,readdirSync,existsSync} from 'node:fs';
import {groundCopy} from '../public/groundcopy.js';
import {publications,publicationList,paperBib,recentPapers,researchNav,planFeature} from '../public/publications.js';
import {seriesLibrary} from '../public/series.js';
import {bookFiles} from '../public/landing.js';

const root=new URL('../',import.meta.url);
const read=name=>readFileSync(new URL(name,root),'utf8');
const x={icon:()=>'',art:{},dec:v=>String(v),ground:{}};

test('The paper library covers each public PDF exactly once, with a matching citation',()=>{
  const files=readdirSync(new URL('docs/',root)).filter(f=>f.endsWith('.pdf')).sort();
  assert.deepEqual(publications.map(p=>p.id+'.pdf').sort(),files);
  assert.equal(new Set(publications.map(p=>paperBib(p).split(',')[0])).size,files.length);
  const index=read('docs/publications.html');
  for(const p of publications){
    assert.ok(p.pages>0);
    assert.ok(index.includes('href="'+p.id+'.pdf"'));
    const bib=paperBib(p);
    assert.ok(bib.includes(p.title)&&bib.includes(p.pdf));
    assert.equal((bib.match(/{/g)||[]).length,(bib.match(/}/g)||[]).length);
    if(p.html){
      const page=read('docs/'+p.html.split('/').pop());
      assert.ok(page.includes('citation_pdf_url" content="'+p.pdf+'"'),p.id);
    }
  }
  assert.ok(!files.includes('study-07.pdf'));
});

test('All languages expose the newest papers, the complete index and notebook sources',()=>{
  for(const w of groundCopy){
    const cards=recentPapers(w,x),list=publicationList(w,x),nav=researchNav(w,x,'research');
    for(const html of [cards,list,nav,planFeature(w,x)])assert.doesNotMatch(html,/undefined|NaN|\[object/);
    assert.equal((list.match(/data-publication=/g)||[]).length,publications.length);
    assert.equal((list.match(/data-bib=/g)||[]).length,publications.length);
    assert.match(nav,/href="#papers"/);
    assert.match(nav,/href="#notebooks"/);
    assert.match(nav,/href="[^"]+study-11\.html"/);
    assert.match(cards,/cover-10\.jpg[\s\S]*cover-09\.jpg[\s\S]*cover-08\.jpg/);
    for(const p of publications)assert.ok(list.includes(p.pdf));
    const links=seriesLibrary(w,x,'lab');
    const remote=[...links.matchAll(/notebooks\/([^"]+\.ipynb)/g)].map(m=>m[1]);
    const released=[...remote,...Object.values(bookFiles)];
    assert.equal(new Set(released).size,18);
    for(const name of released)assert.ok(existsSync(new URL('notebooks/'+name,root)),name);
    assert.deepEqual(released.map(f=>Number(f.slice(0,2))).sort((a,b)=>a-b),[1,2,3,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19]);
  }
});

test('The proposed study is distinct from published outcomes and links to the design',()=>{
  const plan=read('docs/study-11.html');
  assert.match(plan,/Proposed research/);
  assert.match(plan,/study11\/DESIGN.md/);
  assert.match(plan,/study11\/power.py/);
  assert.doesNotMatch(plan,/citation_pdf_url|study-11\.pdf|undefined/);
  assert.match(read('docs/study-10.html'),/study-11.html/);
  assert.ok(read('docs/index.html').includes('publications.html'));
});
