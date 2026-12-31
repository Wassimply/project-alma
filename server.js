import {publications} from './public/publications.js';
import {pipes,survey} from './lib/pipes.js';
import {notebooks} from './lib/notebooks.js';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { farm, history, stats } from './lib/flow.js';
import { model, exportPrompt, sections } from './lib/prompt.js';
import { investigate, validate, Issue, sizeLimit } from './lib/astra.js';
import { sessionKey } from './lib/session.js';
import sample from './data/astra-sample.json' with { type: 'json' };
import pumps from './results/pumps/baseline/scores.json' with { type: 'json' };
import scores from './results/baseline/scores.json' with { type: 'json' };
import {signalMetrics} from './lib/signals.js';
import fusion from './results/groundwater/fusion/summary.json' with {type:'json'};
import position from './results/groundwater/position.json' with { type: 'json' };
import strength from './results/groundwater/strength.json' with { type: 'json' };

const files = { '/':'index.html', '/app.js':'app.js', '/farm.js':'farm.js', '/copy.js':'copy.js', '/styles.css':'styles.css', '/mark.svg':'mark.svg' };
const types = {html:'text/html', js:'text/javascript', css:'text/css', svg:'image/svg+xml'};
for(const name of ['plate','research','solids','unit','light','scene','survey','tour','tourcopy','figures','hero','findings','landing','landingcopy','notebook','mark','ground','groundmaps','groundcopy','publications','series','groundpages','groundtour','fieldkit','kitview','casemesh','sensorcase','caseview'])files[`/${name}.js`]=name+'.js';
const resources = {
  ...Object.fromEntries(publications.flatMap(p=>[[p.id+'.pdf','application/pdf'],...(p.study||p.id==='tunisia-field'?[[p.id+'.html','text/html']]:[])])
    .map(([name,type])=>['/'+name,['docs/'+name,type]])),
  ...Object.fromEntries(['08','09','10'].map(no=>['/cover-'+no+'.jpg',['docs/cover-'+no+'.jpg','image/jpeg']])),
  ...Object.fromEntries(['about.html','about-fr.html','about-ar.html','groundwater-prospectivity.html','publications.html','study-11.html','studies.css','sitemap.xml'].map(name=>['/'+name,['docs/'+name,name.endsWith('.css')?'text/css':name.endsWith('.xml')?'application/xml':'text/html']])),
  '/tug-hill.png':['results/groundwater/fusion/comparison.png','image/png'],
  '/valley.jpg':['docs/valley.jpg','image/jpeg'],
  '/field-kit.jpg':['docs/field-kit.jpg','image/jpeg'],
  '/field-kit.glb':['docs/field-kit.glb','model/gltf-binary'],
  '/sensor-case.jpg':['docs/sensor-case.jpg','image/jpeg'],
  '/sensor-case.glb':['docs/sensor-case.glb','model/gltf-binary'],
  '/film.mp4':['docs/film.mp4','video/mp4'],
  '/film-tall.mp4':['docs/film-tall.mp4','video/mp4'],
  '/film.jpg':['docs/film.jpg','image/jpeg'],
  '/film-tall.jpg':['docs/film-tall.jpg','image/jpeg'],
  '/prospectivity.jpg':['docs/prospectivity.jpg','image/jpeg'],
  '/prospectivity.pdf':['output/pdf/ALMA-prospectivity.pdf','application/pdf'],
  '/groundwater-paper.jpg':['docs/groundwater-paper.jpg','image/jpeg'],
  '/groundwater.pdf':['output/pdf/ALMA-groundwater.pdf','application/pdf'],
  '/groundwater-proposal.pdf':['output/pdf/ALMA-groundwater-proposal.pdf','application/pdf'],
  '/recorder.svg':['docs/recorder.svg','image/svg+xml'],
  '/paper.jpg':['docs/paper.jpg','image/jpeg'],
  '/paper.pdf':['output/pdf/ALMA-paper.pdf','application/pdf'],
  '/survey.jpg':['docs/survey.jpg','image/jpeg'],
  '/recorder.glb':['docs/recorder.glb','model/gltf-binary'],
  '/fonts/Geist-Variable.woff2':['public/fonts/Geist-Variable.woff2','font/woff2'],
  '/fonts/GeistMono-Variable.woff2':['public/fonts/GeistMono-Variable.woff2','font/woff2'],
  '/pump-A.wav':['evals/mimii/p00-normal-0.wav','audio/wav'],
  '/pump-B.wav':['evals/mimii/p00-abnormal-0.wav','audio/wav'],
  '/river.png':['public/river.png','image/png'],
  '/s1.wav':['evals/media/s1.wav','audio/wav'],
  '/s3.wav':['evals/media/s3.wav','audio/wav'],
  '/evaluation.pdf':['output/pdf/ALMA-evaluation.pdf','application/pdf'],
  '/proposal.pdf':['output/pdf/ALMA-proposal.pdf','application/pdf'],
  '/trial.pdf':['output/pdf/ALMA-trial.pdf','application/pdf']
};

// No automatic credential lookup, including when OPENAI_API_KEY is set.
export function serve(key = '', run = investigate) {
  const configured = Boolean(key.trim());
  let busy = false;
  return createServer(async (req,res) => {
    const send = (status, value, mime='application/json') => {
      const body=mime==='application/json'?JSON.stringify(value):value;
      const text=mime.startsWith('text/') || mime==='application/json';
      res.writeHead(status, {
        'Content-Type': text ? mime+'; charset=utf-8':mime, 'X-Content-Type-Options':'nosniff',
        'Content-Length':Buffer.byteLength(body),
        'Cache-Control':'no-store', 'Referrer-Policy':'no-referrer',
        'Content-Security-Policy': "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'; style-src 'self' 'unsafe-inline'"
      });
      res.end(body);
    };
    try {
      const port = req.socket.localPort;
      const host = req.headers.host;
      if (!['localhost:' + port, '127.0.0.1:' + port].includes(host)) throw new Issue(403, 'origin');
      const path = req.url.split('?')[0];
      if (req.method === 'GET') {
        if (Object.hasOwn(resources,path)){
          const [file,mime]=resources[path];
          const bytes=await readFile(new URL(file,import.meta.url));
          if(mime==='audio/wav'||mime==='video/mp4'){
            res.setHeader('Accept-Ranges','bytes');
            const range=/^bytes=(\d+)-(\d*)$/.exec(req.headers.range??'');
            if(range){
              const start=Number(range[1]),end=Math.min(bytes.length-1,Number(range[2]||bytes.length-1));
              if(start>end){
                res.setHeader('Content-Range','bytes */'+bytes.length);
                return send(416,'','text/plain');
              }
              res.setHeader('Content-Range',`bytes ${start}-${end}/${bytes.length}`);
              return send(206,bytes.subarray(start,end+1),mime);
            }
          }
          return send(200,bytes,mime);
        }
        if (path === '/api/farm') return send(200, { farm, history, stats, model, sections, sample, scores, pumps, pipes, survey, ground:{position,strength,fusion,signalMetrics}, configured });
        const book=/^\/notebooks\/(\w+)\.json$/.exec(path)?.[1];
        if (book && Object.hasOwn(notebooks,book)) return send(200, notebooks[book]);
        if (Object.hasOwn(files,path)) {
          const file = files[path];
          return send(200, await readFile(new URL('./public/' + file, import.meta.url)), types[file.split('.').pop()]);
        }
      }
      if (req.method !== 'POST' || !['/api/investigate','/api/prompt'].includes(path)) throw new Issue(404, 'missing');
      if (req.headers.origin !== 'http://' + host || req.headers['x-alma'] !== '1') throw new Issue(403, 'origin');
      if (path === '/api/investigate' && !configured) throw new Issue(403, 'key');
      const limit = sizeLimit + 32768;
      if (!(Number(req.headers['content-length']) <= limit)) throw new Issue(413, 'size');
      const body = new Request('http://' + host + path, {method:'POST', headers:req.headers, body:req, duplex:'half'});
      const form = await body.formData().catch(() => { throw new Issue(400, 'invalid'); });
      const options = {lang:form.get('lang'),zone:form.get('zone'),question:form.get('question')};
      validate(options);
      if (path === '/api/prompt') return send(200, {text:exportPrompt(options)});
      if (form.get('confirmCharge') !== 'yes') throw new Issue(403, 'billing');
      if (busy) throw new Issue(429, 'busy');
      busy = true;
      try { return send(200, await run(options, form.getAll('media'), key)); }
      finally { busy = false; }
    } catch (e) {
      if (e instanceof Issue) return send(e.status, {error:e.message});
      send(502, {error:'network'});
    }
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const live = process.argv.includes('--live');
  const key = live ? await sessionKey() : '';
  if (live && !key) {
    console.error('Live session cancelled. Run npm start for the free demo.');
    process.exitCode = 1;
  } else {
    const app = serve(key);
    // A fresh port separates each paid session from any existing demo tabs.
    app.listen(live ? 0 : Number(process.env.PORT || 4173), '127.0.0.1', () => {
      console.log('Project ALMA • http://127.0.0.1:' + app.address().port + (live ? '/#assistant' : '/'));
      if (live) console.log('Each confirmed analysis uses your OpenAI credits. Press Ctrl+C to end this session.');
    });
  }
}
