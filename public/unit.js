import {Solid,paintOf,mat,curveThrough} from './solids.js';
// The proposed recorder at true size, in metres. The origin sits where the spike enters the ground.
const kitInk={
  shell:paintOf('#eef0f4',.42),trim:paintOf('#c9ced8',.5),dark:paintOf('#20242c',.5),rubber:paintOf('#15181e',.82),
  blue:paintOf('#2e3ae8',.38),steel:paintOf('#c4c9d1',.26,1),gold:paintOf('#d8b15a',.3,1),board:paintOf('#a9b7cf',.5),
  chip:paintOf('#2b303a',.4),slate:paintOf('#667280',.5),glass:paintOf('#0c0e13',.08),white:paintOf('#ffffff',.6),cell:paintOf('#3a414d',.45)
};
const boxAt=[.158,0,-.035],phoneAt=[.300,0,.018];

function probeSolid(){
  const s=new Solid();
  s.lathe([[-.112,0],[-.094,.0037],[-.002,.0042],[0,.0042]],kitInk.steel,24);
  s.lathe([[-.002,0],[-.002,.009],[.006,.009],[.0065,.0125],[.0115,.0165],[.013,.0165]],kitInk.slate);
  s.within(mat.move(0,.0125,0),g=>g.ribbed(.0186,.0012,40,.0085,.0012,kitInk.rubber));
  s.lathe([[.0205,.0158],[.0215,.0166],[.0235,.0166],[.0245,.0158]],kitInk.steel);
  s.lathe([[.024,.0158],[.0248,.0162],[.0535,.0162],[.0545,.0156]],kitInk.blue,56);
  s.lathe([[.0538,.0158],[.0545,.0166],[.0565,.0166],[.0575,.0158]],kitInk.steel);
  s.within(mat.move(0,.0572,0),g=>g.ribbed(.0186,.0012,40,.0085,.0012,kitInk.rubber));
  s.lathe([[.0652,.0165],[.0665,.0165],[.0715,.0125],[.0725,.0082],[.078,.0078],[.079,.006],[.079,0]],kitInk.slate);
  s.lathe([[.0785,.0052],[.0785,.0056],[.0895,.0056],[.091,.0042],[.0915,0]],kitInk.dark,28);
  return s;
}
function pcb(s,w,d){
  s.slab(w,d,.0016,.003,.0003,kitInk.board,5);
  for(const x of [-1,1])for(const z of [-1,1])s.within(mat.move(x*(w/2-.0035),.0016,z*(d/2-.0035)),g=>g.lathe([[0,.0027],[.0007,.0027],[.0009,.0022],[.0009,0]],kitInk.steel,18));
  s.within(mat.move(0,.0016,-d/2+.0045),g=>{
    g.box(.0508,.0051,.0025,kitInk.dark,.0003);
    for(let i=0;i<20;i++)for(const z of [-.00127,.00127])g.within(mat.move(-.02413+i*.00254,.0025,z),p=>p.box(.0007,.0007,.0058,kitInk.gold,.0001));
  });
}
function chip(s,x,z,w,d,h=.0016,legs=8){
  s.within(mat.move(x,.0016,z),g=>{
    g.within(mat.move(0,.0003,0),q=>q.box(w,d,h,kitInk.chip,.0002));
    for(let i=0;i<legs;i++)for(const side of [-1,1])g.within(mat.move((i-(legs-1)/2)*(w*.9/legs),0,side*(d/2+.0005)),q=>q.box(w*.4/legs,.0016,.0006,kitInk.steel,.0001));
  });
}
function piSolid(){
  const s=new Solid();
  pcb(s,.065,.030);
  chip(s,-.004,.0035,.012,.012,.0014,0);
  s.within(mat.move(.0125,.0016,.002),g=>g.box(.012,.010,.0018,kitInk.steel,.0003));
  s.within(mat.move(-.0285,.0016,.001),g=>g.box(.011,.012,.0014,kitInk.steel,.0003));
  for(const [x,w] of [[-.0195,.011],[.0095,.0078],[.0215,.0078]])s.within(mat.move(x,.0016,.0128),g=>{
    g.box(w,.0062,.0028,kitInk.steel,.0005);
    g.within(mat.move(0,.0007,.0029),q=>q.box(w*.8,.001,.0014,kitInk.dark,.0001));
  });
  return s;
}
function converterSolid(){
  const s=new Solid();
  pcb(s,.065,.056);
  chip(s,-.004,-.002,.0105,.0056,.0018,14);chip(s,.015,-.006,.007,.005,.0016,8);chip(s,-.021,-.006,.006,.005,.0016,6);
  for(const x of [.013,.0215])s.within(mat.move(x,.0016,.007),g=>g.lathe([[0,.0032],[.0066,.0032],[.0072,.0028],[.0072,0]],kitInk.slate,24));
  s.within(mat.move(-.021,.0016,.007),g=>{g.box(.0068,.0068,.0042,kitInk.blue,.0004);g.lathe([[.0042,.0021],[.0048,.0021],[.0048,0]],kitInk.gold,18);});
  for(const [x,ink] of [[-.0137,kitInk.blue],[.0137,kitInk.slate]])s.within(mat.move(x,.0016,.0205),g=>{
    g.box(.0256,.0102,.0098,ink,.0006);
    for(let i=0;i<5;i++){
      g.within(mat.move((i-2)*.005,.0098,-.0008),q=>q.lathe([[-.0004,.0018],[.0002,.0018],[.0002,0]],kitInk.steel,16));
      g.within(mat.move((i-2)*.005,.002,.0050),q=>q.box(.0036,.0006,.0042,kitInk.dark,.0001));
    }
  });
  return s;
}
function baseSolid(){
  const s=new Solid();
  for(const x of [-.062,.062])for(const z of [-.037,.037])s.within(mat.move(x,0,z),g=>g.lathe([[0,0],[0,.007],[.004,.0075],[.005,.007]],kitInk.rubber,24));
  s.within(mat.move(0,.004,0),g=>g.slab(.150,.100,.030,.013,.0035,kitInk.shell,10));
  s.within(mat.move(0,.0335,0),g=>g.slab(.140,.090,.0010,.009,.0004,kitInk.dark,10)); // dark interior
  // Cable gland on the probe side, power socket on the other.
  s.within(mat.chain(mat.move(-.074,.019,0),mat.turnZ(Math.PI/2)),g=>{g.lathe([[0,.0095],[.004,.0095],[.0045,.008],[.011,.0074],[.013,.005],[.013,0]],kitInk.dark,28);});
  s.within(mat.move(.0745,.013,.018),g=>g.box(.003,.017,.011,kitInk.rubber,.001));
  return s;
}
function batterySolid(){
  const s=new Solid();
  s.slab(.118,.066,.013,.006,.002,kitInk.cell,6);
  s.within(mat.move(-.036,.0129,0),g=>g.slab(.030,.044,.0003,.002,.0001,kitInk.blue,4));
  for(let i=0;i<4;i++)s.within(mat.move(.030+i*.006,.0129,.022),g=>g.lathe([[0,.0012],[.0004,.0012],[.0004,0]],kitInk.white,12));
  return s;
}
function lidSolid(){
  const s=new Solid();
  s.slab(.150,.100,.0105,.013,.0035,kitInk.shell,10);
  s.within(mat.move(0,-.0012,0),g=>g.slab(.146,.096,.0014,.011,.0004,kitInk.rubber,10)); // gasket
  for(const x of [-.064,.064])for(const z of [-.039,.039])s.within(mat.move(x,.0100,z),g=>g.lathe([[0,.0034],[.0011,.0034],[.0015,.0029],[.0015,0]],kitInk.steel,20));
  // Raised drop mark, a power light and three ribs.
  s.within(mat.move(-.032,.0104,.004),g=>g.prism(Array.from({length:48},(_,i)=>{
    const a=i/48*2*Math.PI,r=.0125*(1+.42*Math.max(0,-Math.sin(a))**5),x=r*Math.cos(a),z=r*Math.sin(a),n=Math.hypot(x,z);
    return [x,z,x/n,z/n];
  }),.0012,.0005,kitInk.blue));
  s.within(mat.move(.052,.0104,.028),g=>g.lathe([[0,.0022],[.0006,.0022],[.0009,.0014],[.0009,0]],kitInk.blue,18));
  for(let i=0;i<3;i++)s.within(mat.move(.030,.0104,-.018+i*.008),g=>g.box(.036,.0026,.0007,kitInk.trim,.0003));
  return s;
}
function phoneSolid(){
  const s=new Solid(),w=.0715,h=.1495;
  s.slab(w,h,.0078,.0118,.0022,kitInk.steel,12);
  s.within(mat.move(0,.0070,0),g=>g.slab(w-.0022,h-.0022,.0010,.0108,.0004,kitInk.glass,12));
  // The display quad carries its texture position in the colour channel.
  const a=(w-.0065)/2,b=(h-.0065)/2,y=.00815,n=[0,1,0],corner=.0085,points=[];
  for(let q=0;q<4;q++)for(let i=0;i<=8;i++){
    const t=(q+i/8)*Math.PI/2,x=(q===0||q===3?1:-1)*(a-corner)+corner*Math.cos(t),z=(q<2?1:-1)*(b-corner)+corner*Math.sin(t);
    points.push([x,z]);
  }
  const ink=([x,z])=>[(x+a)/(2*a),(z+b)/(2*b),0,.2,0,2];
  points.forEach((p,i)=>{const q=points[(i+1)%points.length];for(const [x,z] of [[0,0],q,p])s.vertex([x,y,z],n,ink([x,z]));});
  s.within(mat.move(w/2,.0032,-.022),g=>g.box(.0009,.013,.0024,kitInk.steel,.0004));
  return s;
}
function standSolid(){
  const s=new Solid();
  s.slab(.060,.052,.005,.008,.0015,kitInk.dark,6);
  s.within(mat.move(0,.004,.016),g=>g.box(.060,.008,.007,kitInk.dark,.001));
  s.within(mat.chain(mat.move(0,.004,-.012),mat.turnX(-.38)),g=>g.box(.030,.005,.062,kitInk.dark,.0015));
  return s;
}
function cableSolid(){
  const s=new Solid(),y=.019;
  s.tube(curveThrough([[0,.086,0],[0,.106,0],[.012,.120,-.003],[.032,.104,-.010],[.044,.050,-.018],[.050,.026,-.028],[.060,y,-.035],[.072,y,-.035]],12),.0022,kitInk.rubber,12);
  return s;
}
// name, geometry, resting frame, travel when the case is opened
export function recorderParts(){
  const [bx,by,bz]=boxAt,lay=(y,x=0,z=0)=>mat.move(bx+x,by+y,bz+z);
  return [
    {name:'probe',solid:probeSolid(),frame:mat.id(),lift:0},
    {name:'cable',solid:cableSolid(),frame:mat.id(),lift:0},
    {name:'case',solid:baseSolid(),frame:lay(0),lift:0},
    {name:'battery',solid:batterySolid(),frame:lay(.0185),lift:.030},
    {name:'pi',solid:piSolid(),frame:lay(.0190,-.036,0),lift:.066},
    {name:'converter',solid:converterSolid(),frame:lay(.0190,.034,0),lift:.066},
    {name:'lid',solid:lidSolid(),frame:lay(.0345),lift:.112},
    {name:'stand',solid:standSolid(),frame:mat.move(...phoneAt),lift:0,apart:.075},
    {name:'phone',solid:phoneSolid(),frame:mat.chain(mat.move(phoneAt[0],.0105,phoneAt[2]+.012),mat.turnX(Math.PI/2-.36),mat.move(0,0,-.0745)),lift:0,apart:.075}
  ];
}
export const recorderAnchors={
  probe:[0,.046,.017],lid:[.158-.074,.040,-.01],case:[.158,.004,.016],converter:[.158+.066,.022,-.02],pi:[.158-.036-.034,.022,-.02],battery:[.158+.060,.026,0],phone:[.300,.166,-.045]
};
