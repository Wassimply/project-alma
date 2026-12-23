import {Solid,paintOf,mat} from './solids.js';
import {caseMesh} from './casemesh.js';
// The PROPOSED sensor case at true size, in metres, Y up, ground at y=0. Never printed or tested.
// The printed parts come from hardware/sensor-case/case.py. Bought parts are drawn here at the sizes listed there.
const scInk={
  shell:paintOf('#c6cdd9',.52),mark:paintOf('#6c768b',.6),blue:paintOf('#2e3ae8',.42),clamp:paintOf('#2e3ae8',.42,0,'tinted'),steel:paintOf('#c4c9d1',.28,1),dark:paintOf('#20242c',.45),
  sensor:paintOf('#3a4150',.4,0,'tinted'),band:paintOf('#5a6375',.35,.2,'tinted'),gold:paintOf('#d8b15a',.3,1),gland:paintOf('#262a33',.6),cable:paintOf('#1a1d23',.6),
  fluid:paintOf('#c2db4b',.12),bubble:paintOf('#fbffe6',.08),ring:paintOf('#2b3212',.4)
};
const scGround=20.3,scR=12.7,scAxis=18.7,scSide=17.4,scTop=54,scLid=6,scFoot=70,scKnob=34;   // mm, as in case.py
const scEast=[-14,23],scNorth=[24,-12],scUpright=[-21,-19],scTurn=Math.atan2(-19,-21),scScrews=[0,66,120,180,240,300],scFeet=[90,210,330];
const scAt=(x,y,z)=>mat.move(x/1000,z/1000,-y/1000),scRound=(r,deg)=>[r*Math.cos(deg*Math.PI/180),r*Math.sin(deg*Math.PI/180)];
const scPins=([x,y],turn)=>[-1,1].map(k=>[x-k*scSide*Math.sin(turn),y+k*scSide*Math.cos(turn)]);

// A printed part. Edges sharper than 35 degrees stay crisp.
function scPrinted(name,ink,inkOf){
  const {low,size,points,corners}=caseMesh[name],read=text=>new Uint16Array(Uint8Array.from(atob(text),c=>c.charCodeAt(0)).buffer);
  const raw=read(points),index=read(corners),spots=[];
  for(let i=0;i<raw.length;i+=3){const [x,y,z]=[0,1,2].map(k=>low[k]+raw[i+k]/65535*size[k]);spots.push([x/1000,z/1000,-y/1000]);}
  const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],norm=v=>{const n=Math.hypot(...v)||1;return [v[0]/n,v[1]/n,v[2]/n];};
  const faces=[],around=spots.map(()=>[]);
  for(let i=0;i<index.length;i+=3){
    const ids=[index[i],index[i+1],index[i+2]],[a,b,c]=ids.map(k=>spots[k]),u=sub(b,a),v=sub(c,a);
    const n=norm([u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]),face={ids,n};
    ids.forEach((id,k)=>{const p=spots[id],e=norm(sub(spots[ids[(k+1)%3]],p)),f=norm(sub(spots[ids[(k+2)%3]],p));around[id].push([n,Math.acos(Math.min(1,Math.max(-1,dot(e,f))))]);});
    faces.push(face);
  }
  const s=new Solid();
  for(const {ids,n} of faces){
    const paint=inkOf?.(ids.map(id=>spots[id]),n)??ink;
    s.tri(...ids.map(id=>spots[id]),...ids.map(id=>norm(around[id].reduce((sum,[m,w])=>dot(m,n)>.819?[sum[0]+m[0]*w,sum[1]+m[1]*w,sum[2]+m[2]*w]:sum,[0,0,0]))),paint);
  }
  return s;
}
const scHex=flat=>Array.from({length:6},(_,i)=>i).flatMap(i=>{
  const a=i*Math.PI/3,b=a+Math.PI/3,m=a+Math.PI/6,r=flat/Math.sqrt(3);
  return [a,b].map(t=>[r*Math.cos(t),r*Math.sin(t),Math.cos(m),Math.sin(m)]);
});
const scNut=(flat,high)=>new Solid().prism(scHex(flat/1000),high/1000,.0003,scInk.steel,2);
const scScrew=()=>new Solid().lathe([[-.016,0],[-.016,.0013],[-.0155,.0015],[0,.0015],[0,.0025],[.0003,.00275],[.0027,.00275],[.003,.0024],[.003,.0014]],scInk.steel,20)
  .lathe([[.003,.0014],[.0014,.0013],[.0014,0]],scInk.dark,6);
function scBolt(){
  const s=new Solid(),line=[[-.060,0],[-.060,.0022]];
  for(let mm=59.4;mm>1.4;mm-=1)line.push([-mm/1000,.003],[-(mm-.5)/1000,.00262]);
  s.lathe([...line,[0,.003]],scInk.steel,18);
  return s.prism(scHex(.010),.004,.0004,scInk.steel,2);
}
// One geophone element. It stands on y=0 and its terminals point up.
function scElement(){
  const s=new Solid();
  s.lathe([[0,0],[0,.0118],[.0009,.0127],[.0052,.0127],[.0055,.0122],[.0066,.0122],[.0069,.0127],[.0291,.0127],[.0294,.0122],[.0305,.0122],[.0308,.0127],[.0351,.0127],[.036,.0118],[.036,0]],scInk.sensor,44);
  s.lathe([[.036,.0074],[.0372,.0070],[.0372,0]],scInk.band,30);
  for(const x of [-.0036,.0036])s.within(mat.move(x,.0372,0),g=>g.lathe([[0,.0014],[.0052,.0014],[.0058,.0009],[.0058,0]],scInk.gold,14));
  return s;
}
function scGland(){
  const s=new Solid();
  s.lathe([[-.020,0],[-.020,.0062],[0,.0062]],scInk.gland,24);
  s.prism(scHex(.0165),.005,.0006,scInk.gland,2);
  s.lathe([[.005,.0076],[.0135,.0076],[.0165,.0062],[.0178,.0042],[.0178,.0024]],scInk.gland,30);
  return s.within(mat.move(0,-.0145,0),g=>g.prism(scHex(.019),.005,.0004,scInk.gland,2));
}
function scCable(){
  const s=new Solid(),low=.0026,line=[];
  const p=[[0,.0383,.074],[0,.0383,.088],[.001,.034,.104],[.006,.019,.122],[.017,.006,.138],[.036,low,.150],[.062,low,.155],[.088,low,.150],[.112,low,.138]];
  for(let i=0;i<p.length-1;i++)for(let j=0;j<8;j++){
    const t=j/8,[a,b,c,d]=[p[Math.max(0,i-1)],p[i],p[i+1],p[Math.min(p.length-1,i+2)]];
    line.push(b.map((v,k)=>.5*(2*v+(c[k]-a[k])*t+(2*a[k]-5*v+4*c[k]-d[k])*t*t+(3*v-a[k]-3*c[k]+d[k])*t**3)));
  }
  line.push(p.at(-1));
  return s.tube(line,.0025,scInk.cable,14);
}
const scVial=()=>new Solid().lathe([[0,0],[0,.0122],[.0005,.0127],[.0108,.0127],[.0115,.0120],[.0115,0]],scInk.fluid,44)
  .lathe([[.0115,.0058],[.0118,.0058],[.0118,.0052],[.0115,.0052]],scInk.ring,36);
const scBubble=()=>new Solid().lathe([[0,.0042],[.0006,.0040],[.0011,.0030],[.0013,.0014],[.0013,0]],scInk.bubble,26);
// A double arrow along x, centred on the origin.
export function caseArrow(){
  const s=new Solid();
  s.within(mat.turnZ(-Math.PI/2),g=>{
    g.lathe([[-.017,.0017],[.017,.0017]],scInk.blue,16);
    for(const k of [1,-1])g.within(k>0?mat.id():mat.turnX(Math.PI),h=>h.lathe([[.015,0],[.015,.0052],[.0155,.0054],[.027,.0002],[.027,0]],scInk.blue,24));
  });
  return s;
}
// How far each layer lifts when the case comes apart, in metres.
export const caseLift={sensor:.056,clamp:.074,clampScrew:.094,lid:.106,lidScrew:.128};
// [{name, group, solid, frame, lift, does, n}]. does and n say how the website moves the part.
export function caseParts(){
  const parts=[],put=(name,group,solid,frame,does='still',n=0)=>parts.push({name,group,solid,frame:mat.mul(mat.move(0,scGround/1000,0),frame),lift:caseLift[does]??0,does,n});
  const screw=scScrew(),bolt=scBolt(),nut=scNut(10,5.2),knob=scPrinted('knob',scInk.blue),strap=scPrinted('strap',scInk.clamp),element=scElement(),on=(xy,z,turn=0)=>mat.mul(scAt(...xy,z),mat.turnY(turn));
  put('base','printed',scPrinted('base',scInk.shell),mat.id());
  // 0 is the upright sensor, 1 lies east to west, 2 lies north to south.
  put('upright sensor','sensors',element,on(scUpright,5),'sensor',0);
  put('east to west sensor','sensors',element,mat.mul(scAt(scEast[0]-18,scEast[1],scAxis),mat.turnZ(-Math.PI/2)),'sensor',1);
  put('north to south sensor','sensors',element,mat.mul(scAt(scNorth[0],scNorth[1]-18,scAxis),mat.turnX(-Math.PI/2)),'sensor',2);
  put('ring clamp','printed',scPrinted('ring',scInk.clamp),on(scUpright,41,scTurn),'clamp',0);
  put('strap 1','printed',strap,on(scEast,scAxis+scR),'clamp',1);
  put('strap 2','printed',strap,on(scNorth,scAxis+scR,Math.PI/2),'clamp',2);
  [[scUpright,scTurn,47],[scEast,0,37.4],[scNorth,Math.PI/2,37.4]].forEach(([at,turn,z],i)=>scPins(at,turn).forEach((xy,j)=>put(`clamp screw ${2*i+j+1}`,'bought',screw,on(xy,z),'clampScrew',i)));
  scFeet.forEach((deg,i)=>{
    const xy=scRound(scFoot,deg),turn=deg*Math.PI/180;
    put(`nut in foot ${i+1}`,'bought',nut,on(xy,5.2,turn));put(`lock nut ${i+1}`,'bought',nut,on(xy,16,turn+.2));
    put(`foot bolt ${i+1}`,'bought',bolt,on(xy,scKnob+5.7),'foot',i);put(`nut under knob ${i+1}`,'bought',nut,on(xy,scKnob-5.2),'foot',i);put(`knob ${i+1}`,'printed',knob,on(xy,scKnob),'foot',i);
  });
  put('cable gland','bought',scGland(),mat.mul(scAt(0,-59,18),mat.turnX(Math.PI/2)));
  parts.push({name:'cable',group:'bought',solid:scCable(),frame:mat.id(),lift:0,does:'cable',n:0});
  // The bottoms of the letters and arrows are shaded so that they can be read.
  put('lid','printed',scPrinted('lid',scInk.shell,(p,n)=>n[1]>.99&&p.every(q=>Math.abs(q[1]-.005)<2e-5&&Math.hypot(q[0],q[2])>.014)?scInk.mark:null),scAt(0,0,scTop),'lid');
  put('bubble level','bought',scVial(),scAt(0,0,scTop+scLid-1),'lid');
  put('bubble','bought',scBubble(),scAt(0,0,scTop+scLid+10.5),'lid',1);
  scScrews.forEach((deg,i)=>put(`lid screw ${i+1}`,'bought',screw,on(scRound(60,deg),scTop+scLid),'lidScrew',i));
  return parts;
}
export const caseFeet=scFeet.map(deg=>{const [x,y]=scRound(scFoot,deg);return [x/1000,-y/1000];});
