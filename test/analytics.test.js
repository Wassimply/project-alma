import test from 'node:test';
import assert from 'node:assert/strict';
import {runInNewContext} from 'node:vm';
import {withAnalytics} from '../lib/analytics.js';

test('analytics loads once on ALMA Pages only', () => {
  const html = `<html><head><meta content="connect-src 'none'; script-src 'unsafe-inline';"></head><body></body></html>`;
  assert.equal(withAnalytics(html, ''), html);
  assert.throws(() => withAnalytics(html, 'invalid'));
  const token = 'a'.repeat(32);
  const page = withAnalytics(html, token);
  assert.ok(page.includes('connect-src https://cloudflareinsights.com/cdn-cgi/rum;'));
  const code = page.match(/<script>([\s\S]*?)<\/script>/)[1];
  const loaded = [];
  const document = {createElement:()=>({dataset:{}}),head:{appendChild:s=>loaded.push(s)}};
  for(const url of ['file:///tmp/index.html','http://localhost/project-alma/','https://wassimply.github.io/other/','https://wassimply.github.io/project-alma/']){
    runInNewContext(code,{document,location:new URL(url)});
  }
  assert.equal(loaded.length,1);
  assert.equal(JSON.parse(loaded[0].dataset.cfBeacon).token,token);
});
