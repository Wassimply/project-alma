import { instructions, inputText, model, sections, languages } from './prompt.js';

const format = {
  type: 'json_schema', name: 'alma_inspection', strict: true,
  schema: {
    type: 'object', additionalProperties: false, required: sections,
    properties: Object.fromEntries(sections.map(k => [k, { type: 'string' }]))
  }
};
const mime = {
  png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp',
  mp3: 'audio/mpeg', m4a: 'audio/mp4', wav: 'audio/wav', ogg: 'audio/ogg', mp4: 'video/mp4'
};
export const sizeLimit = 20 * 1024 * 1024;
export class Issue extends Error {
  constructor(status, code) {
    super(code);
    this.status = status;
  }
}

export function validate(options) {
  const { lang, zone, question } = options;
  if (!Object.hasOwn(languages, lang) || typeof lang !== 'string' ||
      !['', 'A', 'B', 'C', 'D'].includes(zone) ||
      typeof question !== 'string' || question.length > 1800) throw new Issue(400, 'invalid');
}

export async function investigate(options, files, key, send = fetch) {
  validate(options);
  if (!key?.trim()) throw new Issue(503, 'key');
  if (files.length > 4 || files.reduce((a, f) => a + f.size, 0) > sizeLimit) throw new Issue(413, 'size');
  const media = files.map(file => {
    const ext = file.name?.split('.').at(-1).toLowerCase();
    if (!Object.hasOwn(mime, ext) || !file.size) throw new Issue(400, 'media');
    return { file, ext, type: mime[ext] };
  });
  if (media.filter(f => f.type === 'video/mp4').length > 1) throw new Issue(400, 'media');

  async function api(path, init) {
    const r = await send('https://api.openai.com/v1/' + path, {
      redirect: 'error', ...init,
      headers: { Authorization: 'Bearer ' + key.trim(), ...init.headers }
    });
    if (!r.ok) {
      const code = ({401:'key', 403:'access', 404:'access', 429:'quota', 400:'input'})[r.status] || 'network';
      throw new Issue(502, code);
    }
    return r.json();
  }
  const signal = AbortSignal.timeout(150000);
  const content = [{ type: 'input_text', text: inputText({...options, mediaCount: media.length}) }];
  let videoId;
  try {
    for (const [index, {file, type, ext}] of media.entries()) {
      content.push({type: 'input_text', text: 'Attachment ' + (index + 1) + ' (' + type + ')'});
      if (type === 'video/mp4') {
        const form = new FormData();
        form.append('file', file, 'inspection.' + ext);
        form.append('purpose', 'user_data');
        form.append('expires_after[anchor]', 'created_at');
        form.append('expires_after[seconds]', '3600');
        const uploaded = await api('files', {method: 'POST', body: form, signal});
        if (!uploaded.id) throw new Issue(502, 'input');
        videoId = uploaded.id;
        content.push({type: 'input_video_reference', execution: 'server', file_id: videoId});
      } else {
        const url = 'data:' + type + ';base64,' + Buffer.from(await file.arrayBuffer()).toString('base64');
        content.push(type.startsWith('audio/') ? {type: 'input_audio', audio_url: url} :
          {type: 'input_image', image_url: url, detail: 'auto'});
      }
    }
    const reply = await api('responses', {
      method: 'POST', signal, headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        model, instructions, store: false, input: [{role:'user', content}],
        reasoning: {effort:'medium'}, max_output_tokens: 5500,
        ...(videoId ? {tools: [{type:'video_read', execution:'server'}]} : {}),
        text: {format}
      })
    });
    if (reply.status !== 'completed' || !reply.model?.startsWith(model)) throw new Issue(502, 'incomplete');
    const raw = reply.output?.filter(t => t.type === 'message')
      .flatMap(t => t.content).find(t => t.type === 'output_text')?.text;
    let report;
    try { report = JSON.parse(raw); } catch { throw new Issue(502, 'incomplete'); }
    if (!sections.every(k => typeof report?.[k] === 'string' && report[k].trim())) throw new Issue(502, 'incomplete');
    return {model:reply.model, report};
  } finally {
    if (videoId) {
      try {
        await api('files/' + encodeURIComponent(videoId), {method:'DELETE', signal:AbortSignal.timeout(10000)});
      } catch { console.warn('Video removal unconfirmed. One-hour file expiry requested.'); }
    }
  }
}
