import {readFileSync} from 'node:fs';

// Turn the committed notebooks into plain data for the site. No raw HTML from a notebook passes through.
const repository='https://github.com/Wassimply/project-alma/blob/main/';
const books={position:'05_position_baseline.ipynb',strength:'06_test_strength.ipynb',
  pipes:'03_pipe_transfer.ipynb',pumps:'02_pumps.ipynb',controls:'01_evaluation.ipynb',shift:'04_layout_shift.ipynb'};
// One description per image, in output order, keyed by the id of its cell.
const descriptions={
  'position-04':['Bar chart of wells in each of 269 squares of 50 km, fullest first. The fullest holds 238 wells. The first 36 squares hold half of the 6,539 wells, and the last 75 squares hold fewer than five each.'],
  'position-07':['Dot plot of the score from position alone in five tests, for all 6,539 wells and then for the 1,798 later wells alone. Hidden at random 0.79 and 0.75, 50 km squares 0.71 and 0.65, 100 km squares 0.69 and 0.63, 300 km squares 0.65 and 0.60. The split by date covers only the later wells: 0.63, with a 95% range of 0.58 to 0.68. Guessing is marked at 0.50. Small dots show 20 repeats of the first four tests.'],
  'position-10':['Line chart of the score against the median distance to the nearest known well. For all wells it falls from 0.79 at 1 km to 0.71 at 15 km, 0.69 at 24 km and 0.65 at 62 km. For the later wells alone it falls from 0.75 at 1 km to 0.65 at 15 km, 0.63 at 24 km and 0.60 at 59 km. The split by date sits below both lines, with 0.63 at only 4 km.'],
  'position-16':['Bar chart of the share of wells with a yield above the median, by depth. Under 26 m 32%, 26 to 40 m 40%, 40 to 62 m 43%, 62 to 105 m 60%, over 105 m 75%. A dotted line marks the share for all wells with a known depth, 50%.'],
  'position-19':['Bar chart of how alike the average yields of two squares are, by the distance between them. 0.48 at 40 to 90 km, 0.39 at 90 to 180 km, 0.19 at 180 to 300 km and 0.02 at 300 to 400 km.'],
  'strength-03':['Simulated bar chart of how often a worthless map is called a gain. Counting wells, 17% in 50 km squares and 32% in 300 km squares. Counting areas, 4% and 3%. A fair test is marked at 2.5%.'],
  'strength-06':['Simulated ranges from the first 25 of 500 imagined studies in each of two panels. With a true gain of 0.03, 8 are supported, 17 give no answer and none is rejected. With no gain, 2 are supported by mistake, 16 give no answer and 7 are rejected.'],
  'strength-09':['Simulated chances of showing a real gain, from cautious to hopeful guesses, in the smallest and then the largest squares. HA in South Australia 96 to 100% and 54 to 90%. HB in South Australia 88 to 100% and 42 to 90%. HC in California 52 to 100% and 44 to 98%. HC near Frome 33 to 83% and 27 to 72%.'],
  'strength-12':['Simulated chances for test HB in 91 areas of 100 km. If the true gain is 0.03, any gain shows in 62 to 100% of studies and a useful gain in 3 to 4%. If the true gain is 0.05, the chances are 93 to 100% and 36 to 97%.'],
  'strength-15':['Simulated area chart of the answers from 42 hidden pairs, for an imagined sensor that is right 50 to 90% of the time. At 50% it is supported 4% of the time, rejected 56%, and otherwise gives no answer. At 70% it is supported 84% of the time, and at 80% almost always.'],
  'strength-18':['Simulated stacked bars for a two-step test of an imagined instrument. Right 50% of the time, it passes 5% of the time and fails after 20 pairs 59% of the time. Right 60%, it passes 36%. Right 70%, it passes 83%, half of that after 20 pairs. Right 80%, it passes 99%.'],
  'alma-03':['Two line charts, June 2026, simulated farm. Metered water stays near 515 m³ a day until 10 June, then climbs to 720. Line pressure stays near 3.2 bar, then falls to 2.1.'],
  'alma-07':['Bar chart of soil moisture. Zone A 29%, B 17%, C 39%, D 19%. Only zone C is above the field capacity line at 32%.',
    'The same bar chart with the labels rotated. Zone A 39%, B 19%, C 29%, D 17%. Only zone A is above the field capacity line at 32%.'],
  'alma-09':['Three line charts of short-term loudness over four seconds. Clips s1 and s3 stay flat near 1. Clip s2 has six bursts that rise to about 8 or 9, well above the threshold of 3.'],
  'pump-05':['Eight spectrograms of ten seconds each, for pump IDs 00, 02, 04 and 06, normal on the left and abnormal on the right. Abnormal pump 00 has recurring low-frequency bursts. The low bands of abnormal pump 06 fade after about 7.5 seconds.'],
  '0621d544':['Bar chart of balanced accuracy for nine detection rules. The two nearest-example rules reach about 94% when only demand is new, and fall to between 48% and 56% when the layout is new. Always raising an alarm scores 50%.'],
  'shift-05':['Dot plot of every distance. A new leak moves the sound by a median 9.6 dB over 32 pairs, a demand change by 7.9 dB over 12 pairs and a layout change by 13.2 dB over 4 pairs. The leak and demand dots are widely spread.'],
  'shift-07':['Dot plot by demand setting. In 29 of 32 comparisons the leak moved the sound less than the layout change did. Three dots on the looped layout pass the layout mark. Leaks on the branched layout all stay below 10 dB.'],
  'shift-09':['Paired dots showing in how many of 32 comparisons the layout moved the sound more, for intact lines and then for the same condition. All sensors 29 and 25, loudness removed 31 and 26, hydrophones 32 and 15, accelerometers 18 and 25, pressure 31 and 28.'],
  'shift-11':['Dot plot of two sets of distances. Leak against intact has a median of 9.6 dB over 32 pairs. Leak against another leak has a median of 6.6 dB over 48 pairs. The two ranges are nearly the same.'],
  'shift-13':['Simulated line chart. As repeated captures spread from 0.5 to 6 dB, leaks located fall from 100% to 9% for pressure minus rest, from 99% to 4% for irrigating minus rest, and from 5% to 2% for a single listen.']
};

const escape=s=>s.replace(/[&<>"']/g,c=>`&#${c.charCodeAt()};`);
const unescape=s=>s.replace(/&(?:#(\d+)|#x([\da-f]+)|(amp|lt|gt|quot|apos|nbsp));/gi,(_,n,x,name)=>
  name?{amp:'&',lt:'<',gt:'>',quot:'"',apos:"'",nbsp:' '}[name.toLowerCase()]:String.fromCodePoint(n?Number(n):parseInt(x,16)));
const join=value=>Array.isArray(value)?value.join(''):value??'';

function address(href){
  if(/^https?:\/\//i.test(href))return URL.canParse(href)?href:null;
  if(/^[a-z][a-z\d+.-]*:|^[/\\#]/i.test(href))return null;
  const url=new URL(href,repository+'notebooks/').href;
  return url.startsWith(repository)?url:null;
}
// The text is escaped before any markup is added. Finished tags are parked so later rules cannot touch them.
function inline(text){
  const parked=[],park=html=>`\0${parked.push(html)-1}\0`;
  return escape(text.replaceAll('\0',''))
    .replace(/`([^`]+)`/g,(_,code)=>park(`<code>${code}</code>`))
    .replace(/\[([^\]]+)\]\(([^\s()]+)\)/g,(_,label,href)=>{
      const url=address(unescape(href));
      return url?park(`<a href="${escape(url)}" target="_blank" rel="noopener">`)+label+park('</a>'):label;
    })
    .replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>')
    .replace(/\*([^\s*](?:[^*]*[^\s*])?)\*/g,'<em>$1</em>')
    .replace(/\0(\d+)\0/g,(_,i)=>parked[i]);
}
export function markdown(source){
  const out=[];
  let words=[],list=null;
  const flush=()=>{
    if(words.length)out.push(`<p>${inline(words.join(' '))}</p>`);
    if(list)out.push(`<${list.tag}>${list.items.map(item=>`<li>${inline(item)}</li>`).join('')}</${list.tag}>`);
    words=[];list=null;
  };
  for(const line of source.split(/\r?\n/)){
    const heading=/^(#{1,6})\s+(.+)$/.exec(line),item=/^\s*(?:[-*]|(\d+)[.)])\s+(.+)$/.exec(line);
    if(heading){
      flush();
      out.push(`<h${heading[1].length}>${inline(heading[2])}</h${heading[1].length}>`);
    }else if(item){
      const tag=item[1]?'ol':'ul';
      if(list?.tag!==tag){flush();list={tag,items:[]};}
      list.items.push(item[2]);
    }else if(!line.trim())flush();
    else if(list)list.items.push(list.items.pop()+' '+line.trim());
    else words.push(line.trim());
  }
  flush();
  return out.join('\n');
}

// Lay out the cells of one table section on a grid, repeating anything that spans.
function grid(html){
  const rows=[];
  for(const [y,[,row]] of [...html.matchAll(/<tr\b[^>]*>([\s\S]*?)<\/tr>/g)].entries()){
    rows[y]??=[];
    let x=0;
    for(const [,tag,attributes,content] of row.matchAll(/<(t[hd])\b([^>]*)>([\s\S]*?)<\/\1>/g)){
      while(rows[y][x])x++;
      const span=name=>Number(new RegExp(name+'="(\\d+)"').exec(attributes)?.[1]??1);
      const text=unescape(content.replace(/<[^>]*>/g,'')).trim();
      for(let i=0;i<span('rowspan');i++)for(let j=0;j<span('colspan');j++)(rows[y+i]??=[])[x+j]={text,head:tag==='th'};
    }
  }
  return rows;
}
function table(html){
  const [head,body]=['thead','tbody'].map(tag=>grid(new RegExp(`<${tag}>([\\s\\S]*?)</${tag}>`).exec(html)?.[1]??''));
  if(!head.length||!body.length)throw Error('Unreadable notebook table');
  let rows=body.map(row=>row.map(cell=>cell.text));
  let heads=body[0].filter(cell=>cell.head).length;
  // pandas names the index on a second header row, below the name of the column axis.
  let columns=head[0].map((_,x)=>{
    const names=head.map(row=>row[x]?.text).filter(Boolean);
    return x<heads?names.at(-1)??'':[...new Set(names)].join(' · ');
  });
  // A nameless 0, 1, 2 index carries no information.
  if(heads===1&&!columns[0]&&rows.every((row,i)=>row[0]===String(i))){
    columns=columns.slice(1);rows=rows.map(row=>row.slice(1));heads=0;
  }
  if(rows.some(row=>row.length!==columns.length))throw Error('Uneven notebook table');
  return {kind:'table',columns,rows,heads};
}
function outputs(cell){
  const result=[],alts=[...descriptions[cell.id]??[]];
  for(const output of cell.outputs){
    if(output.output_type==='error')throw Error(`Notebook cell ${cell.id} failed`);
    const data=output.data??{},html=join(data['text/html']);
    const image=['image/png','image/jpeg'].find(type=>data[type]);
    if(output.output_type==='stream'){
      const text=join(output.text),last=result.at(-1);
      if(last?.kind==='print')last.text+=text;
      else result.push({kind:'print',text});
    }else if(image){
      const alt=alts.shift();
      if(!alt)throw Error(`Describe the image in notebook cell ${cell.id}`);
      const width=output.metadata?.[image]?.width;
      result.push({kind:'image',src:`data:${image};base64,${join(data[image]).replace(/\s/g,'')}`,alt,...(width?{width}:{})});
    }else if(/<audio\b/.test(html)){
      const listen='Open the notebook in Colab or Jupyter to listen.',last=result.at(-1);
      if(last?.kind==='audio')last.note='Audio clips. '+listen;
      else result.push({kind:'audio',note:'Audio clip. '+listen});
    }
    else if(/<table\b/.test(html))result.push(table(html));
    else result.push({kind:'print',text:join(data['text/plain'])});
  }
  if(alts.length)throw Error(`Unused image description in notebook cell ${cell.id}`);
  return result.map(o=>o.kind==='print'?{...o,text:o.text.replace(/\s+$/,'')}:o);
}
export function readNotebook(file,source){
  const {cells:[first,...rest]}=JSON.parse(source);
  const [,number,title]=/^# ALMA (\d+) · (.+)$/m.exec(join(first.source))??[];
  if(!title)throw Error('Notebook title missing');
  const intro={...first,source:join(first.source).replace(/^# .+\n*/,'')};
  return {file,number,title,cells:[intro,...rest].map(cell=>cell.cell_type==='markdown'
    ?{kind:'text',html:markdown(join(cell.source))}
    :{kind:'code',source:join(cell.source),outputs:outputs(cell),...(cell.metadata.tags?.includes('setup')?{setup:true}:{})})};
}
export const notebooks=Object.fromEntries(Object.entries(books).map(([key,file])=>
  [key,readNotebook(file,readFileSync(new URL('../notebooks/'+file,import.meta.url),'utf8'))]));
