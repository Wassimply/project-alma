import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { farm, history, stats } from './lib/flow.js';
import { model, exportPrompt, sections } from './lib/prompt.js';
import { investigate, validate, Issue, sizeLimit } from './lib/astra.js';
import { readKey } from './lib/config.js';
import sample from './data/astra-sample.json' with { type: 'json' };
import pumps from './results/pumps/baseline/scores.json' with { type: 'json' };
import scores from './results/baseline/scores.json' with { type: 'json' };

const files = { '/':'index.html', '/app.js':'app.js', '/farm.js':'farm.js', '/copy.js':'copy.js', '/styles.css':'styles.css', '/mark.svg':'mark.svg' };
const types = {html:'text/html', js:'text/javascript', css:'text/css', svg:'image/svg+xml'};
Object.assign(files,{'/plate.js':'plate.js','/research.js':'research.js'});
const resources = {
  '/pump-A.wav':['evals/mimii/p00-normal-0.wav','audio/wav'],
  '/pump-B.wav':['evals/mimii/p00-abnormal-0.wav','audio/wav'],
  '/river.png':['public/river.png','image/png'],
  '/s1.wav':['evals/media/s1.wav','audio/wav'],
  '/s3.wav':['evals/media/s3.wav','audio/wav'],
  '/evaluation.pdf':['output/pdf/ALMA-evaluation.pdf','application/pdf'],
  '/trial.pdf':['output/pdf/ALMA-trial.pdf','application/pdf']
};

export function serve(key = readKey(), run = investigate) {
  let busy = false;
  return createServer(async (req,res) => {
    const send = (status, value, mime='application/json') => {
      const body=mime==='application/json'?JSON.stringify(value):value;
      const text=mime.startsWith('text/') || mime==='application/json';
      res.writeHead(status, {
        'Content-Type': text ? mime+'; charset=utf-8':mime, 'X-Content-Type-Options':'nosniff',
        'Content-Length':Buffer.byteLength(body),
        'Cache-Control':'no-store', 'Referrer-Policy':'no-referrer',
        'Content-Security-Policy': "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'; style-src 'self' 'unsafe-inline'"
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
          if(mime==='audio/wav'){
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
        if (path === '/api/farm') return send(200, { farm, history, stats, model, sections, sample, scores, pumps, configured: Boolean(key?.trim()) });
        if (Object.hasOwn(files,path)) {
          const file = files[path];
          return send(200, await readFile(new URL('./public/' + file, import.meta.url)), types[file.split('.').pop()]);
        }
      }
      if (req.method !== 'POST' || !['/api/investigate','/api/prompt'].includes(path)) throw new Issue(404, 'missing');
      if (req.headers.origin !== 'http://' + host || req.headers['x-alma'] !== '1') throw new Issue(403, 'origin');
      const limit = sizeLimit + 32768;
      if (!(Number(req.headers['content-length']) <= limit)) throw new Issue(413, 'size');
      const body = new Request('http://' + host + path, {method:'POST', headers:req.headers, body:req, duplex:'half'});
      const form = await body.formData().catch(() => { throw new Issue(400, 'invalid'); });
      const options = {lang:form.get('lang'),zone:form.get('zone'),question:form.get('question')};
      validate(options);
      if (path === '/api/prompt') return send(200, {text:exportPrompt(options)});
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

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const port = Number(process.env.PORT || 4173);
  serve().listen(port, '127.0.0.1', () => console.log('Project ALMA • http://127.0.0.1:' + port));
}
