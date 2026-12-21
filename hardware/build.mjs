// Inventory view in millimetres. The web illustration and GLB use the same solids.
import {writeFileSync} from 'node:fs';
import {homedir} from 'node:os';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {glb} from './glb.mjs';
const kit=process.env.ANATOMY_KIT||resolve(homedir(),'.codex/skills/anatomy/kit');
const [K,G,A]=await Promise.all(['iso-kit','lathe','audit'].map(n=>import(pathToFileURL(resolve(kit,n+'.mjs')))));
const colors={snow:'#f9fafc',metal:'#d9dee6',slate:'#667280',ink:'#252b36',chip:'#424b59',blue:'#2e3ae8',board:'#b7c3d6'};
const P=K.fitProjection([...K.boxCorners({x:0,y:0,w:232,d:168},0,20),[27,21,49]],880,615,{pad:28,azimuth:59,elevation:39});
const R=A.recorder(P),parts=[];
function put(title,at,ink,shape,paths,art=''){
  const name=R.nameFor(title);
  const svg=K.solidSvg(paths,{inner:art,className:'finish-'+ink});
  shape.name=name;
  R.put({name,piece:title.split('.')[0],at,shapes:[R.solid(shape)],svg});
  parts.push({name,ink,shape,art});
}
function box(id,x,y,w,d,z,h,r,ink,art='',ground=false){
  const plan={x,y,w,d,r};
  put(id,[x+w/2,y+d/2,z+h/2],ink,A.slab(plan,z,h,{ground}),K.slabOf(plan,z,h,P,8,Math.min(.45,r*.5)),art);
}
function round(id,x,y,r,z,h,ink,art='',ground=false){
  put(id,[x,y,z+h/2],ink,A.cylinder(x,y,r,z,h,{ground}),K.cylinder(x,y,r,z,h,P,48,Math.min(r*.2,.32)),art);
}
const face=(x,y,z,svg)=>'<g transform="'+K.topMatrix([x,y],z,P)+'" data-top="'+[x,y,z].join(',')+'">'+svg+'</g>';
const fill=(x,y,w,h,r,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+colors[c]+'"/>';
const many=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('');
const screw=(x,y,z)=>face(x,y,z,fill(-1.25,-.22,2.5,.44,.2,'chip')+fill(-.22,-1.25,.44,2.5,.2,'chip'));

// The open carry tray. No buried conductors or loose power leads in the transport view.
for(const x of [13,219])for(const y of [13,155])round('tray.foot',x,y,7,0,4,'ink','',true);
box('tray.shell',0,0,232,168,4,9,12,'metal',K.lineSvg(K.sideSeam({x:0,y:0,w:232,d:168,r:12},8,P),{tone:'lo'}));
box('tray.liner',3,3,226,162,13,2,9,'snow',face(3,3,15,
  many(2,i=>fill(53+i*84,7,.4,148,.2,'metal'))+
  many(23,i=>fill(63+i*2.8,144,1,5,0.5,'metal'))+
  '<text x="64" y="15" font-size="5" font-weight="700" letter-spacing="1.2" fill="#2e3ae8">ALMA</text>'));
for(const x of [9,223])for(const y of [9,159])round('tray.fastener',x,y,2.2,15,1,'metal',screw(x,y,16));
for(const y of [3,162])box('tray.trim',20,y,192,3,15,2,1.3,'metal');
for(const x of [7,48])box('tray.probe-stop',x,35,4,40,15,6,1.8,'slate');

// A cased, detachable geophone lying on two ribbed rings. Its point is removable.
const F=G.frameAlong([29,0,33],[0,1,0]);
function shaft(name,a,b,r,r2,ink,ribs=0){
  const profile=[[a,r],[b,r2]];
  const inner=ribs?K.lineSvg(G.ribsOf(F,a,b,r,ribs,P,{seams:true}),{tone:'lo'}):'';
  put('probe.'+name,[29,(a+b)/2,33],ink,A.solid(F,profile),G.solidOf(profile,F,P),inner);
}
shaft('connector',10,16,5,5,'ink',16);
shaft('neck',16,20,7.5,7.5,'metal');
shaft('shoulder',20,25,11,17,'slate');
shaft('grip',25,32,18,18,'ink',48);
shaft('jacket',32,37,16,16,'metal');
shaft('sleeve',37,65,16,16,'blue');
shaft('seal',65,68,16,16,'metal');
shaft('grip',68,75,18,18,'ink',48);
shaft('cap',75,80,17,12,'slate');
shaft('boss',80,86,8,8,'ink',22);
shaft('ferrule',86,90,5,5,'metal');
shaft('spike',90,140,3.7,3.7,'slate');
shaft('point',140,155,3.7,.15,'metal');

// Board mounts, metal screw heads and a visible two-row 2.54 mm pitch header.
function board(id,x,y,d){
  for(const u of [x+3.5,x+61.5])for(const v of [y+3.5,y+d-3.5]){
    round(id+'.spacer',u,v,2.5,15,5,'slate');
    round(id+'.bolt',u,v,2.1,21.5,1,'metal',screw(u,v,22.5));
  }
  box(id+'.pcb',x,y,65,d,20,1.5,3,'board',face(x,y,21.5,
    many(7,i=>fill(8+i*3.1,d-4,1.4,1.9,.35,'snow'))+
    many(9,i=>fill(2,8+i*1.55,2.1,.8,.25,'snow'))));
  box(id+'.gpio',x+7.1,y+1,50.8,5.1,21.5,5,.45,'ink',face(x+7.1,y+1,26.5,
    many(40,i=>fill(.66+i%20*2.54,.66+Math.floor(i/20)*2.54,1.2,1.2,.25,id==='pi'?'metal':'slate'))));
}
board('pi',65,25,30);
box('pi.processor',90,35,13,12,21.5,1.7,1,'ink',face(90,35,23.2,
  many(3,i=>fill(2,3.4+i*1.5,8-i,.55,.2,'slate'))));
box('pi.radio',108,34,12,9,21.5,1.8,.9,'metal');
box('pi.microSD',64,35,13,12,21.5,2,.6,'slate',face(64,35,23.5,many(6,i=>fill(6,1.5+1.55*i,5,.65,.2,'metal'))));
for(const [port,x,w] of [['HDMI',78,11],['USB',104,8],['power',115,8]]){
  box('pi.'+port,x,48,w,8,21.5,3,.45,'metal','<g transform="'+K.sideMatrix([x,56],24.5,P,'left')+'" data-side="'+[x,56,24.5].join(',')+'">'+fill(.8,.5,w-1.6,2,.7,'ink')+'</g>');
}
board('adc',65,78,56);
for(const [x,y,w,d,id] of [[86,98,17,12,'converter'],[107,92,10,9,'auxiliary'],[74,95,7,9,'reference']]){
  box('adc.'+id,x,y,w,d,21.5,2,.4,'ink',face(x,y,23.5,
    many(2,j=>many(8,i=>fill(.5+i*(w-1)/8,j*(d-1.4),.55,1.4,.15,'metal')))+
    fill(1.5,2.5,1,1,.5,'metal')+fill(2.5,d/2,w-5,.55,.2,'slate')));
}
for(const x of [109,118])round('adc.capacitor',x,112,3.1,21.5,7,'slate',face(x,112,28.5,fill(-2,-.22,4,.44,.18,'metal')));
round('adc.trim',77,112,3.2,21.5,4,'blue',screw(77,112,25.5));
for(let i=0;i<2;i++){
  const x=72+26*i;
  box('adc.terminal',x,122,25,12,21.5,10,1,i?'slate':'blue',
    face(x,122,31.5,many(5,j=>fill(1+j*5,4,3.2,3.2,1.6,'metal')+fill(1.5+j*5,5.35,2.2,.5,.25,'chip')))+
    '<g transform="'+K.sideMatrix([x,134],31.5,P,'left')+'" data-side="'+[x,134,31.5].join(',')+'">'+many(5,j=>fill(.8+j*5,3,3.5,4,.65,'ink'))+'</g>');
}

// Screen artwork is a synthetic preview. The four groups share the same readout.
box('phone.back',147,13,71,142,15,2,10,'slate');
box('phone.frame',147,13,71,142,17,5,10,'metal');
box('phone.bezel',147,13,71,142,22,1.2,10,'ink');
box('phone.glass',149,15,67,138,23.2,.5,8,'snow',face(149,15,23.7,
  many(4,i=>fill(7,48+i*9,53,.24,.12,'metal'))+
  many(3,i=>fill(8,17+3*i,24-4*i,1.2,.6,i?'metal':'ink'))+
  many(4,i=>fill(50+i*2.5,22-i*1.5,1.4,1.5+i*1.5,.5,'blue'))+
  '<g id="preview-bars">'+many(51,i=>{const h=2+31*Math.abs(Math.sin(.41*i)*Math.cos(.13*i));return fill(8+i,61-h/2,.82,h,.4,'blue')})+'</g>'+
  fill(9,89,49,2,1,'metal')+fill(9,89,19,2,1,'blue')+
  fill(9,97,14,1.25,.55,'slate')+fill(43,97,15,1.25,.55,'slate')+
  fill(21,132,25,1,.5,'slate')));
box('phone.speaker',172,19,17,3,23.7,.3,1.4,'ink');
round('phone.camera',193,20.5,1.35,23.7,.3,'ink');
round('phone.control',182.5,130,8.5,23.7,.3,'blue',face(182.5,130,24,fill(-3,-3,6,6,1,'snow')));
for(const y of [50,65])box('phone.volume',218,y,1.3,12,18,2,.5,'slate');

A.settle(R,P);
const art=R.items.sort((a,b)=>a.key-b.key).map(i=>'<g data-assembly="'+i.piece+'">'+i.svg+'</g>').join('');
const palette=Object.entries(colors).map(([name,color])=>'.finish-'+name+'{color:'+color+'}').join('');
const styles=palette+'.iso-fill,.iso-top,.iso-shade{fill:currentColor}.iso-shade{fill:#17213a;opacity:.12}.iso-shade[data-shade="0"]{opacity:.46}.iso-shade[data-shade="1"]{opacity:.32}.iso-shade[data-shade="2"]{opacity:.2}.iso-line{fill:none;stroke:#222937;stroke-width:.85;stroke-linecap:round;stroke-linejoin:round}.iso-crease{opacity:.33}.iso-bevel{stroke:white;opacity:.72}.iso-line[data-tone="lo"]{stroke:#454f60;stroke-width:.65}';
const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 615" width="880" height="615" role="img" aria-label="ALMA ground recorder concept"><style>'+styles+'</style>'+art+'</svg>';
writeFileSync(new URL('../docs/recorder.svg',import.meta.url),svg);
writeFileSync(new URL('../docs/recorder.glb',import.meta.url),glb(parts,colors));
A.auditOrExit(R,P);
