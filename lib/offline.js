import {recentStudies} from '../public/publications.js';
import {buildSearchPages} from './seo.js';
import {buildStudies,studies} from './studies.js';
import {pipes,survey} from './pipes.js';
import {notebooks} from './notebooks.js';
import {copyFileSync,readFileSync,writeFileSync} from 'node:fs';
import {farm,history,stats} from './flow.js';
import {exportPrompt,sections,languages} from './prompt.js';
import sample from '../data/astra-sample.json' with {type:'json'};
import pumps from '../results/pumps/baseline/scores.json' with { type:'json' };
import scores from '../results/baseline/scores.json' with {type:'json'};
import {signalMetrics} from './signals.js';
import fusion from '../results/groundwater/fusion/summary.json' with {type:'json'};
import position from '../results/groundwater/position.json' with {type:'json'};
import strength from '../results/groundwater/strength.json' with {type:'json'};

// Offline builds contain only the public exercise. No session data or credentials.
const read = name => readFileSync(new URL('../public/'+name, import.meta.url), 'utf8');
const mark = 'data:image/svg+xml;base64,'+Buffer.from(read('mark.svg')).toString('base64');
const river = 'data:image/png;base64,'+readFileSync(new URL('../public/river.png',import.meta.url)).toString('base64');
const prompts={};
for (const lang of Object.keys(languages)){
  prompts[lang]={};
  for (const zone of ['', ...farm.zones.map(z=>z.id)]){
    const prompt=exportPrompt({lang,zone});
    if(!prompt.endsWith('""'))throw Error('Review note interpolation');
    prompts[lang][zone]=prompt.slice(0,-2);
  }
}
// The offline edition embeds its assets. Pages serves the same files on demand.
const webAssets=new Map();
const inline=(path,type)=>{
  const source=new URL('../'+path,import.meta.url);
  const url='data:'+type+';base64,'+readFileSync(source).toString('base64');
  if(!type.startsWith('font/')){
    const name=path.split('/').pop();
    if(!path.startsWith('docs/')) copyFileSync(source,new URL('../docs/'+name,import.meta.url));
    webAssets.set(url,name);
  }
  return url;
};
const css=read('styles.css').replace(/fonts\/[\w-]+\.woff2/g, path=>inline('public/'+path,'font/woff2'));
const pumpClips=['normal','abnormal'].map(kind=>inline('evals/mimii/p00-'+kind+'-0.wav','audio/wav'));
const clips=[1,3].map(n=>inline('evals/media/s'+n+'.wav','audio/wav'));
const papers=Object.fromEntries(['prospectivity','groundwater','groundwater-proposal','evaluation','trial','proposal','paper'].map(k=>[k,inline('output/pdf/ALMA-'+k+'.pdf','application/pdf')]));
const kitArt=inline('docs/recorder.svg','image/svg+xml');
const surveyArt=inline('docs/survey.jpg','image/jpeg');
const prospectivityCover=inline('docs/prospectivity.jpg','image/jpeg');
const paperCover=inline('docs/paper.jpg','image/jpeg');
const kitModel=inline('docs/recorder.glb','model/gltf-binary');
const valley=inline('docs/valley.jpg','image/jpeg'),fieldKitArt=inline('docs/field-kit.jpg','image/jpeg'),groundCover=inline('docs/groundwater-paper.jpg','image/jpeg'),fieldKitModel=inline('docs/field-kit.glb','model/gltf-binary');
// The case's model is a download only, so the page links to it instead of carrying it.
const sensorCase=inline('docs/sensor-case.jpg','image/jpeg'),sensorCaseModel='https://wassimply.github.io/project-alma/sensor-case.glb';
// The film is too large to carry, so the page loads it from the site when someone presses play.
const film='https://wassimply.github.io/project-alma/film.mp4',filmTall='https://wassimply.github.io/project-alma/film-tall.mp4',filmCover=inline('docs/film.jpg','image/jpeg'),filmTallCover=inline('docs/film-tall.jpg','image/jpeg');
writeFileSync(new URL('../docs/tug-hill.png',import.meta.url),readFileSync(new URL('../results/groundwater/fusion/comparison.png',import.meta.url)));
const pilotChart=inline('docs/tug-hill.png','image/png');
const paperCovers=Object.fromEntries(recentStudies.map(({study:no})=>[no,inline('docs/cover-'+no+'.jpg','image/jpeg')]));
const payload={paperCovers,prospectivityCover,pilotChart,ground:{position,strength,fusion,signalMetrics},valley,fieldKitArt,fieldKitModel,sensorCase,sensorCaseModel,groundCover,film,filmTall,filmCover,filmTallCover,pipes,survey,notebooks,paperCover,kitArt,surveyArt,kitModel,farm,history,stats,sample,sections,prompts,configured:false,scores,pumps,pumpClips,clips,papers};
const serialize=(value,replacer)=>JSON.stringify(value,replacer).replaceAll('<','\\u003c');
const code=['farm.js','copy.js','plate.js','tourcopy.js','research.js','solids.js','unit.js','light.js','scene.js','survey.js','tour.js','mark.js','hero.js','figures.js','findings.js','landingcopy.js','landing.js','notebook.js','ground.js','groundmaps.js','groundcopy.js','publications.js','series.js','groundpages.js','groundtour.js','fieldkit.js','kitview.js','casemesh.js','sensorcase.js','caseview.js','app.js'].map(name=>read(name).replace(/^import .+;$/gm,'').replace(/^export /gm,'')).join('\n');
const stylesheet=`/*
${read('fonts/LICENSE.txt').trimEnd()}
*/
${css}`;
function render(offline){
  const data=serialize(payload,offline?undefined:(_,v)=>webAssets.get(v)??v);
  const assets=offline?'':"'self' ";
  const module=`<script type="module">
globalThis.almaDemo=${data};
${code}
</script>`;
  return read('index.html')
    .replace('<link rel="stylesheet" href="styles.css">',()=>offline?`<style>${stylesheet}</style>`:'<link rel="stylesheet" href="alma.css">')
    .replace('  <script type="module" src="app.js"></script>','')
    .replace('</body>',()=>module+'\n</body>')
    .replaceAll('mark.svg',offline?mark:'mark.svg')
    .replaceAll('river.png',offline?river:'river.png')
    .replace('<head>',`<head>
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; connect-src 'none'; img-src ${assets}data:; media-src ${assets}data: https://wassimply.github.io/project-alma/; font-src data:; script-src 'unsafe-inline'; style-src ${assets}'unsafe-inline'; base-uri 'none'; form-action 'none'">`);
}
writeFileSync(new URL('../docs/alma.css',import.meta.url),stylesheet);
copyFileSync(new URL('../public/river.png',import.meta.url),new URL('../docs/river.png',import.meta.url));
buildSearchPages(render(false),readFileSync(new URL('../results/groundwater/fusion/brief.html',import.meta.url),'utf8'),studies);
writeFileSync(new URL('../output/ALMA.html',import.meta.url),render(true));

for (const n of ['09', '10', '11']) {
  copyFileSync(new URL('../output/pdf/ALMA-Study-' + n + '.pdf', import.meta.url),
    new URL('../docs/study-' + n + '.pdf', import.meta.url));
}
buildStudies();
