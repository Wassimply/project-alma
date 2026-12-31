import {siteToken} from '../lib/analytics.js';
import {signalMetrics} from '../lib/signals.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {translate} from '../public/copy.js';
import {researchCopy} from '../public/research.js';
import {tourCopy} from '../public/tourcopy.js';
import {landingCopy} from '../public/landingcopy.js';
import {groundCopy,groundSources} from '../public/groundcopy.js';
import {starLink,pairOdds,groundHomePage,experimentsPage,earthPage,sensePage,openPage,principlesPage} from '../public/groundpages.js';
import {rockAt,rockColors} from '../public/groundmaps.js';

const read=path=>readFileSync(new URL('../'+path,import.meta.url));
const html=read('docs/index.html').toString();
const script=html.split('<script type="module">')[1].split('</script>')[0];

test('the web module parses and links to the current papers',()=>{
  const {status,stderr}=spawnSync(process.execPath,['--input-type=module','--check'],{input:script,encoding:'utf8'});
  assert.equal(status,0,stderr.slice(-300));
  for(const key of ['prospectivity','groundwater','groundwater-proposal','evaluation','trial','proposal','paper']){
    assert.ok(html.includes('ALMA-'+key+'.pdf'),key);
    assert.deepEqual(read('docs/ALMA-'+key+'.pdf'),read('output/pdf/ALMA-'+key+'.pdf'));
  }
  assert.deepEqual(read('docs/ALMA-prospectivity.pdf'),read('output/pdf/ALMA-prospectivity.pdf'));
  assert.ok(read('docs/study-05.html').toString().includes('ALMA-prospectivity.pdf'));
  assert.ok(html.includes(siteToken ? "connect-src https://cloudflareinsights.com/cdn-cgi/rum;" : "connect-src 'none';"));
  assert.equal(html.includes("beacon.dataset.cfBeacon"), Boolean(siteToken));
  assert.ok(script.includes('"configured":false'));
});

test('translations keep map and recorder labels distinct in each language',()=>{
  for(const lang of ['en','fr','ar']){
    const farm=translate(lang),research=researchCopy(lang);
    assert.deepEqual(Object.keys(farm).filter(key=>Object.hasOwn(research,key)),[]);
    assert.ok(farm.mapIllustration && research.illustration);
    assert.notEqual(farm.mapIllustration,research.illustration);
    for(const key of ['studyTitles','studySize','studyTypes','studyNotes','plans']){
      assert.equal(research[key].length,3);
      assert.ok(research[key].every(s=>typeof s==='string'&&s.trim()));
    }
    assert.doesNotMatch(JSON.stringify({...farm,...research}),/Astra|gpt-6|Cairo|conference|summit|Caire|القاهرة|المؤتمر/i);
  }
});

test('the survey tour has the same words in every language',()=>{
  const shape=v=>typeof v==='object'?Object.fromEntries(Object.entries(v).map(([k,x])=>[k,shape(x)])):typeof v;
  assert.equal(tourCopy.length,3);
  for(const copy of tourCopy){
    assert.deepEqual(shape(copy),shape(tourCopy[0]));
    assert.doesNotMatch(JSON.stringify(copy),/""/);
  }
});

test('the bundled scripts share one scope without name clashes',()=>{
  const names=[...script.matchAll(/^(?:const|let|class|function|async function) +([\w$]+)/gm)].map(m=>m[1]);
  assert.deepEqual(names.filter((n,i)=>names.indexOf(n)!==i),[]);
  assert.ok(!/^import /m.test(script));
});

test('the language model cited in methods matches all archived baseline runs',()=>{
  const ids=new Set();
  for(const [path,prefix,count] of [['results/baseline','J',13],['results/pumps/baseline','P',12]]){
    for(let n=1;n<=count;n++){
      const record=JSON.parse(read(path+'/'+prefix+String(n).padStart(2,'0')+'.json'));
      ids.add(record.model);
    }
  }
  assert.equal(ids.size,1);
  const methods=script.split('function research(index)')[1].split('function papers()')[0];
  assert.equal(methods.match(/<code dir="ltr">([^<]+)<\/code>/)?.[1],[...ids][0]);
});

test('the landing page has the same words in every language',()=>{
  const shape=v=>Array.isArray(v)?v.map(shape):v&&typeof v==='object'?Object.fromEntries(Object.entries(v).map(([k,x])=>[k,shape(x)])):typeof v;
  assert.equal(landingCopy.length,3);
  for(const copy of landingCopy)assert.deepEqual(shape(copy),shape(landingCopy[0]));
});

test('numbers in the landing copy match the stored results',()=>{
  const shift=JSON.parse(read('results/pipes/shift.json')),scores=JSON.parse(read('results/pipes/scores.json')),plan=JSON.parse(read('results/survey/plan.json'));
  const located=plan.repeat.filter(r=>[1.5,2,3].includes(r.repeat)).map(r=>Math.round(100*r.held.located));
  assert.deepEqual([shift.all.layout_exceeds_leak,shift.all.check.same_leak_layout_exceeds,scores.splits.layout.nearest.false_alarms],[29,25,7]);
  for(const copy of landingCopy){
    const text=JSON.stringify(copy);
    for(const n of [29,25,...located])assert.match(text,new RegExp(`(^|\\D)${n}(\\D|$)`),String(n));
  }
});

const fusion=JSON.parse(read('results/groundwater/fusion/summary.json'));
const position=JSON.parse(read('results/groundwater/position.json')),strength=JSON.parse(read('results/groundwater/strength.json'));
const context=lang=>({icon:()=>'',paper:k=>k+'.pdf',num:n=>new Intl.NumberFormat(lang==='fr'?'fr-FR':'en-US').format(n),dec:(n,digits=2)=>new Intl.NumberFormat(lang==='fr'?'fr-FR':'en-US',{minimumFractionDigits:digits,maximumFractionDigits:digits}).format(n),
  ground:{position,strength,fusion,signalMetrics},art:{prospectivityCover:'prospectivity.jpg',pilotChart:'tug-hill.png',valley:'v',fieldKit:'k',fieldKitModel:'g',sensorCase:'s',sensorCaseModel:'m',groundCover:'c',film:'film.mp4',filmTall:'film-tall.mp4',filmCover:'film.jpg',filmTallCover:'film-tall.jpg'}});
const groundPages=(w,x)=>({home:groundHomePage(w,x),research:experimentsPage(w,x),earth:earthPage(w,x),sense:sensePage(w,x),open:openPage(w,x,''),manifesto:principlesPage(w,x)});

test('the groundwater pages have the same words in every language',()=>{
  const shape=v=>Array.isArray(v)?v.map(shape):v&&typeof v==='object'?Object.fromEntries(Object.entries(v).map(([k,x])=>[k,shape(x)])):typeof v;
  assert.equal(groundCopy.length,3);
  for(const copy of groundCopy)assert.deepEqual(shape(copy),shape(groundCopy[0]));
});

test('every groundwater page fills its text and shows the stored scores',()=>{
  ['en','fr','ar'].forEach((lang,i)=>{
    const x=context(lang),pages=groundPages(groundCopy[i],x);
    assert.ok(starLink(groundCopy[i]).includes('class="textLink repo-star" href="https://github.com/Wassimply/project-alma"'));
    assert.ok(starLink(groundCopy[i]).includes(groundCopy[i].starLabel));
    assert.ok(script.includes("$('#header-star').innerHTML=starLink(g)"));
    for(const href of ['#manifesto','#contribute','#research','#sense/kit','https://wassimply.github.io/project-alma/study-11.html'])assert.ok(pages.home.includes('href="'+href+'"'));
    assert.ok(pages.home.includes(groundCopy[i].sceneNote));
    assert.ok(pages.home.includes('href="https://wassimply.github.io/project-alma/study-11.pdf"'));
    assert.equal((pages.home.match(/data-phase=/g)??[]).length,4);
    const scores=JSON.parse(read('results/groundwater/study10/ghana.json')).transfer.macro;
    for(const value of [scores.map,scores.profile,scores.resistivity])assert.ok(pages.research.includes(x.dec(value*100,1)+'%'));
    assert.ok(pages.home.includes('Groundwater Prospectivity Mapping with SI and Earth Observation'));
    assert.ok(pages.open.includes(groundCopy[i].paperTitle));
    assert.ok(pages.open.includes('cite-prospectivity'));
    assert.ok(pages.home.includes('prospectivity.jpg'));
    assert.ok(pages.home.includes(groundCopy[i].prospectivitySummary));
    for(const page of [pages.home,pages.open])assert.ok(page.includes('href="https://www.linkedin.com/in/wassimzoghlami/"'));
    assert.ok(groundCopy[i].aboutLabel);
    assert.ok(pages.home.includes('href="#papers"'));
    assert.equal((pages.home.match(/prospectivity\.pdf/g)??[]).length,2);
    assert.ok(!pages.home.includes(groundCopy[i].paperState));
    assert.ok(pages.open.includes(groundCopy[i].paperText));
    assert.doesNotMatch(pages.home,/series-stats|series-row|pilot-study|scoreplot|paper-feature|tests-table/);
    {
      const html=pages.research;
      for (const value of [x.dec(34.4,1)+'%', x.dec(20.8,1)+'%', x.dec(56.8,1)+'%', '75%', x.dec(65.2,1)+'%']) assert.ok(html.includes(value));
      for (const id of ['study-01','study-02','study-03','study-04','study-05','study-06','study-08','study-09','study-10','study-11','tunisia-field']){
        for (const ext of ['html','pdf']) {
          assert.ok(html.includes('/'+id+'.'+ext));
          assert.ok(read('docs/'+id+'.'+ext).subarray(0,24).toString().startsWith(ext==='pdf'?'%PDF':'<!doctype html>'));
        }
      }
      assert.ok(html.includes(groundCopy[i].pilot.limits));
      assert.ok(html.includes('src="tug-hill.png"'));
      assert.ok(html.includes(groundCopy[i].pilot.chart));
      assert.ok(html.includes('12%') && html.includes('tug-hill.html'));
      for(const m of ['astra_satellite_geology','astra_fusion'])assert.ok(html.includes(fusion.pooled.scores[m].log_mae.toFixed(4).replace('.',lang==='fr'?',':'.')));
    }
    for(const [name,page] of Object.entries(pages))assert.doesNotMatch(page,/undefined|NaN|\[object/,lang+' '+name);
    for(const score of [...position.splits.map(r=>r.auc),position.later.auc])assert.ok(pages.research.includes(x.dec(score)),lang+' '+score);
    assert.match(JSON.stringify(groundCopy[i]),lang==='fr'?/6\s539/:/6,539/,lang);
  });
});

test('claims about groundwater stay within the evidence',()=>{
  const pages=groundPages(groundCopy[0],context('en')),all=Object.values(pages).join(' ');
  assert.match(pages.home,/Open research for water security in MENA/);
  assert.match(pages.home,/Help test ALMA in MENA and Africa/);
  assert.match(pages.open,/Working paper · December 2026/);
  assert.doesNotMatch(all,/no hydrogeologist has reviewed|nobody has reviewed|not yet reviewed by/i);
  assert.match(pages.home,/Illustrated cross-section/);
  assert.doesNotMatch(pages.home,/not peer reviewed|the valley is invented|nothing was measured/i);
  assert.match(pages.sense,/This kit does not find groundwater/);
  assert.doesNotMatch(pages.research,/trial-state|<span>Planned<|Not started/);
  assert.match(pages.research,/study-11\.html/);
  assert.match(pages.earth,/Turkana/);
  assert.match(pages.sense,/study-10\.html/);
  for(const name of ['earth','sense','research'])assert.match(pages[name],/study-11\.html/);
  assert.doesNotMatch(all,/dig here|detects? (?:ground)?water|(?<!No sensor )finds water|proven|breakthrough|guarantee/i);
  for(const copy of groundCopy)assert.doesNotMatch(JSON.stringify(copy),/Creusez ici|احفر هنا/);
  for(const link of Object.values(groundSources).flat())assert.match(typeof link==='string'?link:link.href??'https://',/^https:\/\//);
});

test('the hidden pairs follow the written rule',()=>{
  const odds=pairOdds(.5);
  assert.equal(odds.reduce((a,b)=>a+b,0),100);
  assert.deepEqual(odds,[4,40,56]);
  for(const p of [.55,.6,.7,.8,.9])assert.equal(pairOdds(p).reduce((a,b)=>a+b,0),100);
});

test('old addresses still open the pages they used to',()=>{
  const app=read('public/app.js').toString();
  for(const old of ['papers','notebooks','manifesto','contribute','recorder','overview','assistant','analysis','about'])assert.match(app,new RegExp(`(openRoutes|flowRoutes)=\\[[^\\]]*'${old}'`),old);
  assert.match(app,/studies\.includes\(study\)/);
});

test('the homepage film loads only when asked, in both shapes',()=>{
  ['en','fr','ar'].forEach((lang,i)=>{
    const {home}=groundPages(groundCopy[i],context(lang));
    assert.equal(home.match(/<video /g)?.length,1);
    assert.match(home,/<video data-wide="film\.mp4" data-tall="film-tall\.mp4" preload="none" playsinline/);
    for(const word of ['filmTitle','filmText','filmPlay','filmNote'])assert.ok(home.includes(groundCopy[i][word]),lang+' '+word);
    assert.ok(home.includes('film-jump'));
  });
  for(const name of ['film','film-tall']){
    const film=read('docs/'+name+'.mp4');
    assert.equal(film.subarray(4,8).toString(),'ftyp');
    assert.ok(film.indexOf('moov')<film.indexOf('mdat'),name+' starts before it has fully loaded');
    assert.ok(film.length<3e7,name+' stays light enough for the web');
  }
});

test('the homepage and the Sense page both carry the animated sensor case',()=>{
  ['en','fr','ar'].forEach((lang,i)=>{
    const {home,sense}=groundPages(groundCopy[i],context(lang));
    for(const page of [home,sense]){
      assert.equal(page.match(/id="case"/g)?.length,1);assert.equal(page.match(/data-step=/g)?.length,5);assert.ok(page.includes(groundCopy[i].caseNote));
    }
    assert.ok(home.includes('href="#sense/case"'));
  });
});

test('published URLs expose canonical research content without JavaScript',()=>{
  const read=name=>readFileSync(new URL('../docs/'+name,import.meta.url),'utf8');
  assert.ok(Buffer.byteLength(html)<2_000_000,'Keep the homepage within Googlebot’s crawl limit');
  assert.ok(html.indexOf('<main')<html.indexOf('<script type="module">'));
  const urls=[...read('sitemap.xml').matchAll(/<loc>(.*?)<\/loc>/g)].map(m=>m[1]);
  assert.equal(urls.length,18);
  assert.equal(new Set(urls).size,urls.length);
  for(const name of ['study-11.html','publications.html'])assert.ok(urls.some(url=>url.endsWith('/'+name)));
  for(const url of urls){
    assert.ok(!url.includes('#'));
    const page=read(url.split('/').pop()||'index.html');
    assert.ok(page.includes('<link rel="canonical" href="'+url+'">'),url);
    assert.match(page,/<meta name="description" content="[^"]+"/);
    assert.match(page,/<main[^>]*>[\s\S]*?<h1[ >]/);
    for(const m of page.matchAll(/<script type="application\/ld\+json">(.*?)<\/script>/g))JSON.parse(m[1]);
  }
  assert.ok(read('index.html').includes('href="groundwater-prospectivity.html"'));
  assert.ok(read('about.html').includes('Founding researcher'));
  for(const file of ['index.html','about.html','about-fr.html','about-ar.html','groundwater-prospectivity.html']){
    assert.ok(read(file).includes('href="study-11.html"'),file);
  }
  assert.ok(read('groundwater-prospectivity.html').includes('name="citation_pdf_url"'));
  assert.ok(!script.includes('g.foundedBy'));
});
