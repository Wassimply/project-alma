import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {translate} from '../public/copy.js';
import {researchCopy} from '../public/research.js';

const read=path=>readFileSync(new URL('../'+path,import.meta.url));
const html=read('docs/index.html').toString();
const script=html.split('<script type="module">')[1].split('</script>')[0];

test('the standalone module parses and bundles the current papers',()=>{
  const {status,stderr}=spawnSync(process.execPath,['--input-type=module','--check'],{input:script,encoding:'utf8'});
  assert.equal(status,0,stderr.slice(-300));
  for(const key of ['evaluation','trial']){
    assert.ok(html.includes(read('output/pdf/ALMA-'+key+'.pdf').toString('base64')),key);
  }
  assert.ok(html.includes("connect-src 'none'"));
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
