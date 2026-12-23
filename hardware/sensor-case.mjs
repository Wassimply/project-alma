// Writes docs/sensor-case.glb from the same shapes the website draws. Run: node hardware/sensor-case.mjs
import {writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {caseParts} from '../public/sensorcase.js';
import {solidsGlb} from './solids-glb.mjs';

export const sensorCaseGlb=()=>solidsGlb(caseParts(),{title:'ALMA proposed sensor case',clip:'Take the case apart',
  note:'A proposed design. Never printed or tested. It does not find groundwater. Print from hardware/sensor-case, not from this model.'});
if(import.meta.url===pathToFileURL(process.argv[1]??'').href){
  const model=sensorCaseGlb();
  writeFileSync(new URL('../docs/sensor-case.glb',import.meta.url),model);
  console.log('docs/sensor-case.glb',Math.round(model.length/1024),'KB');
}
