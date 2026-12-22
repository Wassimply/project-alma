// Writes docs/field-kit.glb from the same solids the website draws. Run: node hardware/field-kit.mjs
import {writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {Solid,paintOf} from '../public/solids.js';
import {fieldKitParts,fieldSheetMarks} from '../public/fieldkit.js';
import {solidsGlb} from './solids-glb.mjs';

// A GLB cannot use the page's live display, so the field sheet is laid on the glass as flat shapes, without its words.
function sheetSolid(){
  const s=new Solid(),n=[0,1,0],scaleX=.065/512,scaleZ=.143/1126,steps=4;
  const over=([x,z,w,d],[a,b,c,e])=>x<a+c&&a<x+w&&z<b+e&&b<z+d;
  fieldSheetMarks.forEach(([x,z,w,d,r,color],layer)=>{
    // A shape drawn on top of another lies 0.06 mm higher, so the two never share a plane after rounding.
    const mark=fieldSheetMarks[layer],below=fieldSheetMarks.slice(0,layer).filter(other=>over(mark,other)).length;
    const ink=paintOf(color,.35),y=.00822+below*.00006,ring=[],place=(u,v)=>[(u-256)*scaleX,y,(v-563)*scaleZ];
    for(let q=0;q<4;q++)for(let i=0;i<=steps;i++){
      const a=(q+i/steps)*Math.PI/2;
      ring.push(place((q===0||q===3?x+w-r:x+r)+r*Math.cos(a),(q<2?z+d-r:z+r)+r*Math.sin(a)));
    }
    const mid=place(x+w/2,z+d/2);
    ring.forEach((p,i)=>s.tri(mid,p,ring[(i+1)%ring.length],n,n,n,ink));
  });
  return s;
}
export function fieldKitGlb(){
  const parts=fieldKitParts(),phone=parts.find(part=>part.name==='phone');
  parts.push({name:'phone field sheet',group:'phone',solid:sheetSolid(),frame:phone.frame,lift:phone.lift});
  return solidsGlb(parts,{title:'ALMA proposed field kit',clip:'Open the cases',
    note:'A proposed design. Unbuilt and untested. It does not find groundwater by itself. Not for manufacture.'});
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  const bytes=fieldKitGlb();
  writeFileSync(new URL('../docs/field-kit.glb',import.meta.url),bytes);
  console.log(`docs/field-kit.glb  ${(bytes.length/1e6).toFixed(2)} MB`);
}
