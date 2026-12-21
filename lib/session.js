import {createInterface} from 'node:readline';
import {Writable} from 'node:stream';

// Only the person running the local process can supply the session key.
// Neither shell history, command-line arguments nor the web page receive it.
export async function sessionKey(input = process.stdin, output = process.stdout) {
  if (!input.isTTY || !output.isTTY) return '';
  const silent = new Writable({write(_data, _enc, next) { next(); }});
  const prompt = createInterface({input, output: silent, terminal: true, historySize: 0});
  try {
    output.write('Your OpenAI API key (hidden, this session only) > ');
    const line = await new Promise(resolve => {
      prompt.once('SIGINT', () => resolve(''));
      prompt.once('close', () => resolve(''));
      prompt.question('', resolve);
    });
    return line.trim();
  } finally {
    prompt.close();
    output.write('\n');
  }
}
