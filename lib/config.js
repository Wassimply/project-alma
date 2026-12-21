import { parseEnv } from 'node:util';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = dirname(fileURLToPath(new URL('../server.js', import.meta.url)));

// Read dotenv as data. Never inherit provider URLs or executable settings from it.
export function readKey(dir = root) {
  if (process.env.OPENAI_API_KEY?.trim()) return process.env.OPENAI_API_KEY.trim();
  const config = resolve(dir, '.env');
  if (!existsSync(config)) return '';
  const local = parseEnv(readFileSync(config, 'utf8'));
  if (local.OPENAI_API_KEY?.trim()) return local.OPENAI_API_KEY.trim();
  if (!local.ALMA_KEY_FILE) return '';
  const ref = resolve(dir, local.ALMA_KEY_FILE);
  if (!existsSync(ref)) return '';
  return parseEnv(readFileSync(ref, 'utf8')).OPENAI_API_KEY?.trim() || '';
}
