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

test('all six notebooks parse and ran without errors',()=>{
  assert.deepEqual(books.map(([key,b])=>[key,b.number]),[['position','05'],['strength','06'],['pipes','03'],['pumps','02'],['controls','01'],['shift','04']]);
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
  const size=list=>list.reduce((n,b)=>n+readFileSync(new URL('notebooks/'+b.file,root)).length,0);
  assert.ok(size(books.map(([,b])=>b))<1.33e6);
  assert.ok(size([notebooks.position,notebooks.strength])<250e3);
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

// Rounded the way Python prints a percentage: an exact half goes to the even number.
const percent=v=>{const x=Number((v*100).toFixed(6)),down=Math.floor(x);return x-down===.5?down+down%2:Math.round(x);};
const span=pair=>{const [low,high]=pair.toSorted((a,b)=>a-b);return `${percent(low)} to ${percent(high)}%`;};
const plain=html=>(html??'').replace(/<[^>]+>/g,'').replaceAll('&#34;','"').replaceAll('&#39;',"'");
const prose=book=>book.cells.map(c=>plain(c.html)).join(' ');
const tables=book=>book.cells.flatMap(c=>c.outputs??[]).filter(o=>o.kind==='table');
const alts=book=>book.cells.flatMap(c=>c.outputs??[]).filter(o=>o.kind==='image').map(o=>o.alt);
const holds=(text,claims)=>{for(const claim of claims)assert.ok(text.includes(claim),claim);};
// One cell by its id: its text, what it printed, its image description and its table.
const at=book=>{
  const ids=raw(book).cells.map(c=>c.id),cell=id=>book.cells[ids.indexOf(id)],of=(id,kind)=>cell(id).outputs.filter(o=>o.kind===kind);
  return {text:id=>plain(cell(id).html),out:id=>of(id,'print').map(o=>o.text).join('\n'),alt:id=>of(id,'image')[0].alt,table:id=>of(id,'table')[0]};
};
const count=n=>n.toLocaleString('en-US');
// Every number in a text, in order. A changed, missing or extra number fails.
const figures=text=>text.match(/\d+(?:[.,]\d+)*%?/g);
const states=(text,...expected)=>assert.deepEqual(figures(text),expected.flat().map(String),text.slice(0,90));
const found=(text,pattern)=>{const match=pattern.exec(text);assert.ok(match,`${pattern} in ${text.slice(0,200)}`);return match.slice(1);};

test('the position notebook states the stored numbers and its limits',()=>{
  const stored=JSON.parse(readFileSync(new URL('results/groundwater/position.json',root)));
  const {'South Australia':sizes}=JSON.parse(readFileSync(new URL('research/area_sizes.json',root)));
  const book=notebooks.position,text=prose(book),{out}=at(book);
  const [random,near,mid,far]=stored.splits,auc=v=>v.toFixed(2),{later,thresholds,likeness}=stored;
  assert.deepEqual(stored.splits.map(s=>s.block_km),[0,50,100,300]);
  holds(text,[`With wells hidden at random, position alone scores ${auc(random.auc)}`,`it scores ${auc(near.auc)}, and in 300 km squares ${auc(far.auc)}`,
    `the score fell by about ${auc(random.auc-far.auc)} before rounding`,`The split by date scores ${auc(later.auc)}, but on fewer and different wells`,
    `The ${count(later.tested)} later wells are harder to rank in every test`,`well depth alone scores ${auc(stored.depth_alone.auc)}`,`hidden 100 km squares (${auc(mid.auc)})`,
    `falls from ${auc(later.auc)} to ${auc(thresholds[0].later)} when ${thresholds[0].at_least} L/s`,
    `clearly alike (${auc(likeness[0].value)})`,`still ${auc(likeness[2].value)} between 180 and 300 km`,`close to nothing beyond that (${auc(likeness[3].value)})`,
    `for ${count(stored.wells-later.trained-later.tested)} wells`,`${percent(stored.drilled_since[2014])}% are recorded as drilled since 2014`,
    `the nearest known well is typically only ${Math.round(random.nearest_km)} km away`]);
  holds(text,['Our result. A planning check, made before any experiment.','Guessing gives 0.50','the chance that a stronger well is ranked above a weaker one',
    'not evidence about finding water, and it is not about the Middle East or North Africa','re-ranking of places people already chose to drill','It does not show that new water was found',
    'It has not started','No hydrogeologist has reviewed this yet','Government of South Australia, CC BY','about twenty requests',
    'Part of that fall may come from learning from fewer wells','do not show that a split by date is harder than hiding whole squares','Scores are compared only on the same wells']);
  // The notebook carries on when the open records change. The saved copy must be the one that matches.
  holds(out('position-01'),['It equals the stored report.',`${count(stored.water_wells)} water wells on record. ${count(stored.wells)} are used`,`${stored.dry} are marked dry`]);
  assert.ok(book.cells.every(c=>!c.outputs?.some(o=>o.text?.includes('NOTE.'))));
  holds(out('position-16'),[`${auc(stored.depth_alone.auc)} on ${count(stored.depth_alone.wells)} wells with a known depth`]);
  // Counts per square only, and the same counts the test-strength simulations use.
  let half=0;
  for(let sum=0;sum<stored.wells/2;half++)sum+=sizes[half];
  const few=sizes.filter(n=>n<5).length;
  holds(out('position-04'),[`${count(stored.wells)} wells in ${sizes.length} squares. The fullest holds ${sizes[0]},`,`first ${half} squares hold half`,`last ${few} hold fewer than five`,'the same counts that notebook 06 uses']);
  states(at(book).alt('position-04'),sizes.length,50,sizes[0],half,count(stored.wells),few);
  assert.deepEqual(tables(book)[0].rows.map(row=>row.slice(1)),[['50%',...[random,near,mid,far,later].map(s=>auc(s.auc))],
    ...thresholds.map(t=>[`${percent(t.share)}%`,...[...t.auc,t.later].map(auc)])]);
  for(const t of thresholds)assert.ok(Math.max(...t.auc.slice(1))<t.auc[0]);
  states(at(book).text('position-14'),auc(Math.max(...thresholds.flatMap(t=>[...t.auc,t.later].map((v,i)=>Math.abs(v-[random,near,mid,far,later][i].auc))))),auc(later.auc),auc(thresholds[0].later),thresholds[0].at_least);
  states(at(book).text('position-06'),3,stored.splits.slice(1).map(s=>s.block_km),2000,20);
  states(at(book).text('position-05'),Math.round(random.nearest_km));
  states(at(book).text('position-15'),6,auc(stored.depth_alone.auc));
  states(at(book).text('position-17'),auc(stored.depth_alone.auc),100,auc(mid.auc));
  states(at(book).text('position-20'),auc(likeness[0].value),auc(likeness[2].value),likeness[2].from_km,likeness[2].to_km,auc(likeness[3].value),50,100,'06');
  states(at(book).alt('position-19'),likeness.flatMap(l=>[auc(l.value),l.from_km,l.to_km]));
});

test('figures worked out only in the position notebook match what it printed',()=>{
  const stored=JSON.parse(readFileSync(new URL('results/groundwater/position.json',root)));
  const {text,out,alt}=at(notebooks.position),{later}=stored,auc=v=>v.toFixed(2),all=stored.splits.map(s=>auc(s.auc));
  // The same later wells, scored in every test.
  const rows=[...out('position-07').matchAll(/all wells (\S+), 20 repeats from \S+ to \S+ +later wells alone (\S+)/g)],alone=rows.map(r=>r[2]);
  assert.deepEqual(rows.map(r=>r[1]),all);
  assert.ok(rows.every(r=>Number(r[2])<Number(r[1])));
  const [date,low,high,trained,tested]=found(out('position-07'),/Split by date +later wells alone (\S+), 95% range (\S+) to (\S+)\nThe split by date learned from (\S+) older wells and was tested on (\S+)\./);
  assert.deepEqual([date,trained,tested],[auc(later.auc),count(later.trained),count(later.tested)]);
  const [drop]=found(out('position-07'),/300 km squares, all wells: (\S+)/),least=alone.at(-1),most=alone[1];
  assert.ok(Number(low)<Number(least)&&Number(most)<Number(high)&&Number(high)<Number(alone[0]));
  states(text('position-08'),all[0],50,all[1],300,all[3],drop,date,tested,alone[0],all[0],alone[0],date,date,'95%',low,high,least,most,'0.03','0.05',all[0]);
  states(alt('position-07'),count(stored.wells),tested,all[0],alone[0],50,all[1],alone[1],100,all[2],alone[2],300,all[3],alone[3],date,'95%',low,high,'0.50',20);
  const [reach,own]=['All wells','Later wells alone'].map(name=>[...found(out('position-10'),new RegExp(`${name}: (.+)`))[0].matchAll(/(\S+) at (\d+) km/g)].map(m=>[m[1],m[2]]));
  assert.deepEqual(reach,stored.splits.map(s=>[auc(s.auc),String(Math.round(s.nearest_km))]));
  assert.deepEqual(own.map(o=>o[0]),alone);
  const [,away]=found(out('position-10'),/Split by date: (\S+) at (\d+) km/),[older,newer]=found(out('position-10'),/Strong wells: (\d+%) of the older wells, (\d+%) of the later/);
  states(alt('position-10'),reach.flat(),own.flat(),date,away);
  states(text('position-11'),away,2000,newer,older);
  const [since,before,undated,missing]=found(out('position-10'),/dates: (\d+%) since 2014, (\d+)% before 2014, (\d+%) \((\S+) wells\) with no date/);
  assert.ok(Math.abs(before-200/3)<1);
  states(text('position-21').replace(/Rerun\.[\s\S]*/,''),8,missing,since,2014,undated);
  assert.ok(text('position-21').includes('the other two thirds are recorded as older'));
  // Depth groups: the edges and the shares.
  const [groups,overall]=found(out('position-16'),/by depth: (.+)\. All of them (\d+%)/);
  states(alt('position-16'),figures(groups),overall);
  assert.equal(overall,'50%');
});

test('the strength notebook is marked as simulated and matches the stored chances',()=>{
  const stored=JSON.parse(readFileSync(new URL('results/groundwater/strength.json',root)));
  const book=notebooks.strength,text=prose(book),pictures=alts(book),{out,alt}=at(book);
  const map=(test,km,place='South Australia')=>stored.maps.find(r=>r.test===test&&r.area_km===km&&r.place===place);
  const other=key=>stored.other.find(r=>r.key===key),pairs=stored.pairs.find(p=>p.pairs===42),step=right=>stored.two_step.find(r=>r.right===right);
  const frome=map('HC',50,'Frome, South Australia'),small=map('HB',100),large=other('HB larger gain');
  holds(text,[`in ${span(map('HB',50).shows)} of studies`,`the chance falls to ${span(map('HB',300).shows)}`,
    `could be as low as ${percent(map('HC',100,'Frome, South Australia').shows[0])}%`,
    `"supported" only ${percent(frome.shows[0])}%`,`"rejected" ${percent(frome.none_said[0])}% of the time`,
    `${percent(frome.shows[1])}% supported when the gain is real, and ${percent(frome.none_said[1])}% rejected`,
    `in only about ${span(small.useful)} of studies`,`the chance rises to ${span(large.useful)}`,
    `"${span(small.shows)}" means ${percent(small.shows[0])}% with the cautious guesses and ${percent(small.shows[1])}% with the hopeful ones`,
    `falls from ${percent(small.shows[0])}% to ${percent(other('HB one good in five').shows[0])}% in the stored runs`,
    `passes by luck ${percent(pairs.passes['0.5'])}% of the time, and is clearly rejected ${percent(stored.rejected_42['0.5'])}%`,
    `right 70% of the time passes ${percent(pairs.passes['0.7'])}% of the time`,`passes only ${percent(pairs.passes['0.6'])}% of the time`,
    `would pass about ${percent(stored.places.find(p=>p.places===7).passes)}% of the time`,
    `right 70% of the time passes ${percent(step(.7).passes)}% of the time`,`A useless one passes ${percent(step(.5).passes)}% of the time`,
    `after the first 20 pairs ${percent(step(.5).fails_at_once)}% of the time`]);
  holds(text,['SIMULATED. Every number here comes from a model of a test, made before any experiment.','None of these tests has run','not evidence for or against any method',
    '27 or more right: supported','21 or fewer right: rejected','the chance that a stronger well is ranked above a weaker one','Guessing gives 0.50',
    'Nothing here says that satellites, geology, sensors or AI help find groundwater','No hydrogeologist has reviewed this yet',
    'Geophysics means measuring the ground without digging','The table below it counts all 500 of each kind','HA uses more cautious guesses than HB and HC']);
  // Terms are explained before they are used.
  for(const [term,meaning] of [['cautious guesses','Two things had to be guessed'],['HC','One planned test, called HC'],['geophysics','One planned test, called HC']])assert.ok(text.indexOf(meaning)>=0&&text.indexOf(meaning)<=text.indexOf(term),term);
  assert.equal(pairs.to_pass,27);
  assert.equal(stored.no_use_below,.03);
  assert.equal(out('strength-01').match(/It equals the stored row\./g).length,3);
  // Sections are numbered in order, and the text points to them by number.
  for(const b of [notebooks.position,book])assert.deepEqual([...prose({cells:b.cells.map(c=>({html:c.html?.match(/^<h2>.*?<\/h2>/)?.[0]}))}).matchAll(/(\d+) · /g)].map(m=>Number(m[1])),Array.from({length:b===book?7:8},(_,i)=>i+1));
  holds(text,['the false alarms in section 1, the three answers in section 2 and the imagined instrument that is right 60% of the time in section 6']);
  // Every chart says so twice: in its description and in its own title.
  for(const alt of pictures)assert.match(alt,/^Simulated /);
  const drawn=book.cells.filter(c=>c.outputs?.some(o=>o.kind==='image'));
  assert.equal(drawn.length,pictures.length);
  for(const cell of drawn)assert.match(cell.source,/title\('SIMULATED · /);
  for(const place of ['South Australia','California','Frome, South Australia'])for(const test of ['HA','HB','HC']){
    const rows=stored.maps.filter(r=>r.test===test&&r.place===place);
    if(rows.length)holds(alt('strength-09'),[`${span(rows[0].shows)} and ${span(rows.at(-1).shows)}`]);
  }
  const ends=pair=>figures(span(pair));
  states(alt('strength-09'),[['HA','South Australia'],['HB','South Australia'],['HC','California'],['HC','Frome, South Australia']].flatMap(([test,place])=>{
    const rows=stored.maps.filter(r=>r.test===test&&r.place===place);
    return [...ends(rows[0].shows),...ends(rows.at(-1).shows)];
  }));
  states(alt('strength-12'),small.areas,small.area_km,'0.03',ends(small.shows),ends(small.useful),'0.05',ends(large.shows),ends(large.useful));
  holds(alt('strength-12'),[small.shows,small.useful,large.shows,large.useful].map(span));
  states(at(book).text('strength-10'),'0.03',ends(map('HB',50).shows),map('HB',50).areas,map('HB',300).areas,ends(map('HB',300).shows),`${percent(map('HC',100,'Frome, South Australia').shows[0])}%`);
  states(at(book).text('strength-13'),'0.03','0.03','0.03',ends(small.useful),'0.05',ends(large.useful));
  const table=tables(book).find(t=>t.columns.includes('areas'));
  const spelled=pair=>span(pair).replace(' to','% to');
  assert.deepEqual(table.rows,stored.maps.map(r=>[`${r.test}, ${r.place}`,`${r.area_km} km`,String(r.areas),count(r.wells),spelled(r.shows),spelled(r.none_said)]));
});

test('figures worked out only in the strength notebook match what it printed',()=>{
  const stored=JSON.parse(readFileSync(new URL('results/groundwater/strength.json',root)));
  const {text,out,alt,table}=at(notebooks.strength),whole=v=>`${percent(v/100)}%`;
  const map=(test,km,place)=>stored.maps.find(r=>r.test===test&&r.area_km===km&&r.place.startsWith(place)),frome=map('HC',50,'Frome'),large=map('HB',300,'South'),fine=map('HB',50,'South');
  // Section 1: worthless maps called a gain, counting wells and then areas.
  const [[wells50,areas50],[wells300,areas300]]=[50,300].map(km=>found(out('strength-03'),new RegExp(`^${km} km squares: fooled (\\S+)% of the time counting wells, (\\S+)% counting areas`,'m')).map(v=>whole(Number(v))));
  states(text('strength-04'),wells50,50,wells300,300,areas50,areas300,'2.5%',count(fine.wells));
  states(alt('strength-03'),wells50,50,wells300,300,areas50,areas300,'2.5%');
  // The guesses, as research/layouts.py holds them.
  const [shared,alike]=found(out('strength-01'),/HB and HC, cautious to hopeful: neighbours share (\S+ to \S+) of the error, and the two maps are (\S+ to \S+) alike/).map(figures);
  const [sharedHA,alikeHA]=found(out('strength-01'),/HA, cautious to hopeful: neighbours share (\S+ to \S+) of the error, and the two maps are (\S+ to \S+) alike/).map(figures);
  assert.deepEqual(sharedHA,shared);
  states(text('strength-02'),1,'0.50',25,25,shared,0,1,alike,count(fine.wells),fine.areas,50,large.areas,300,'1,000','2.5%');
  states(text('strength-08'),3,'0.05','0.03','0.03',figures(span(map('HB',100,'South').shows)),figures(span(map('HB',100,'South').shows)).map(v=>v.replace(/%?$/,'%')),alikeHA,alike,'05',50);
  // Section 2: the table counts 500 studies of each kind, the chart shows the first 25.
  const [real,none]=table('strength-06').rows.map(row=>row.slice(1));
  assert.deepEqual([real[0],none[2]],[frome.shows[0],frome.none_said[0]].map(v=>`${percent(v)}%`));
  states(text('strength-05'),2,'95%','0.03','0.03','0.03',frome.wells,frome.areas,'0.03',25,500);
  states(text('strength-07'),500,'0.03',real[0],real[2],real[1],none[2],none[0],`${percent(frome.shows[1])}%`,`${percent(frome.none_said[1])}%`);
  const [a,b]=['If the true gain is 0\\.03','If there is no gain'].map(name=>found(out('strength-06'),new RegExp(`${name}: (\\d+) supported, (\\d+) no answer, (\\d+) rejected`)));
  for(const kind of [a,b])assert.equal(kind.reduce((n,v)=>n+Number(v),0),25);
  assert.equal(a[2],'0');
  states(alt('strength-06'),25,500,'0.03',a[0],a[1],b);
  states(text('strength-11'),4,'0.03',map('HB',100,'South').areas,100,'0.03','0.05');
  // Section 5: the rule and the exact sums.
  const {pairs,to_pass:pass}=stored.pairs.find(p=>p.pairs===42),first=stored.pairs.find(p=>p.pairs===20);
  states(text('strength-14'),5,pass,pairs,pairs,pass,21,22,pass-1,'90%');
  const exact=Object.fromEntries(table('strength-15').rows.map(([name,...row])=>[figures(name)[0],row]));
  states(text('strength-16'),exact['50%'][0],exact['50%'][2],'70%',exact['70%'][0],'60%',exact['60%'][0],42,7,`${percent(stored.places.find(p=>p.places===7).passes)}%`);
  states(alt('strength-15'),42,50,'90%','50%',exact['50%'][0],exact['50%'][2],'70%',exact['70%'][0],'80%');
  assert.equal(exact['80%'][0],'99%');
  // Section 6: the two steps.
  states(text('strength-17'),6,first.pairs,first.to_pass,10,11,first.to_pass-1,pairs-first.pairs,pass,pairs);
  const passes=Object.fromEntries([50,60,70,80].map(p=>[p,found(out('strength-18'),new RegExp(`Right ${p}% of the time: passes (\\d+%) in all`))[0]]));
  const fails=`${percent(stored.two_step.find(r=>r.right===.5).fails_at_once)}%`;
  states(text('strength-19'),'70%',passes[70],passes[50],20,fails,'60%',passes[60]);
  states(alt('strength-18'),'50%',passes[50],20,fails,'60%',passes[60],'70%',passes[70],20,'80%',passes[80]);
  // Section 7: noise, the rerun pair and the full rule.
  const off=[200,500].map(n=>[n,found(out('strength-09'),new RegExp(`from ${n} studies can be off by up to about (\\d+) points`))[0]]);
  const [[half,again],[fifth,fifthAgain]]=['half of the wells','one well in five'].map(name=>found(out('strength-09'),new RegExp(`cautious, ${name} strong: stored (\\d+%), with 1,000 new studies (\\d+%)`)));
  const [[above,both],[above300,both300]]=[fine,large].map(r=>found(out('strength-09'),new RegExp(`HB in ${r.areas} areas: above zero (\\d+%), and the top also reaches 0\\.03 (\\d+%)`)));
  const position=JSON.parse(readFileSync(new URL('results/groundwater/position.json',root))),three=position.thresholds.find(t=>t.at_least===3);
  states(text('strength-20').replace(/Rerun\.[\s\S]*/,''),7,shared,alike,alikeHA,off.flat(),'0.70',`${percent(three.share)}%`,3,100,half,fifth,'1,000',again,fifthAgain,
    '0.03',above,both,fine.areas,above300,both300,large.areas);
});

test('no saved notebook holds or draws the position of a well',()=>{
  for(const book of [notebooks.position,notebooks.strength]){
    const cells=raw(book).cells;
    const text=cells.flatMap(c=>[c.source,...(c.outputs??[]).flatMap(o=>[o.text??[],...Object.entries(o.data??{}).filter(([type])=>!type.startsWith('image/')).map(([,v])=>v)])])
      .map(v=>Array.isArray(v)?v.join(''):v).join('\n');
    // Degrees inside the study region, with or without decimals.
    assert.doesNotMatch(text,/-(?:2[6-9]|3[0-2])(?:\.\d+)?(?![\d%])|(?<![\d.,])1(?:29|3\d|4[01])(?:\.\d+)?(?![\d%]| km)/);
    assert.doesNotMatch(text,/°|\b(?:latitude|longitude|geojson|folium|cartopy|basemap)\b/i);
    // No chart takes positions as its data.
    assert.doesNotMatch(text,/\.(?:scatter|plot|hexbin|hist2d|imshow|pcolormesh)\([^)]*\b(?:xy|lat|lon)\b/);
    assert.doesNotMatch(text,/(?:print|display)\([^\n]*\b(?:(?:xy|lat|lon)\b|(?:wells|records)\[)/);
  }
  assert.match(readFileSync(new URL('.gitignore',root),'utf8'),/^data\/cache\/$/m);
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
