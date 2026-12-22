import {Solid,paintOf,mat,curveThrough} from './solids.js';
// The PROPOSED groundwater field kit at true size, in metres, Y up, ground at y=0. Nothing here has been built or tested.
// It shows the common kit and two modules from research/SENSING.md. No sensor in it finds water by itself.
// The high-voltage transmitter is left out on purpose: a trained crew brings a certified one. See hardware/FIELD-KIT.md.
const fkInk={
  shell:paintOf('#e1e4ea',.42),lid:paintOf('#eceef3',.38),trim:paintOf('#c3c9d3',.5),boot:paintOf('#262a33',.72),rubber:paintOf('#15181e',.82),
  inside:paintOf('#343a46',.7),panel:paintOf('#20242c',.5),dark:paintOf('#20242c',.45),cable:paintOf('#1a1d23',.6),coil:paintOf('#272b34',.42),
  blue:paintOf('#2e3ae8',.34),pale:paintOf('#9aabf6',.4),white:paintOf('#f7f8fa',.42),grey:paintOf('#8b94a3',.45),light:paintOf('#3d4bff',.12),
  steel:paintOf('#c4c9d1',.26,1),alloy:paintOf('#dde1e8',.33,.85),tin:paintOf('#b9bfc9',.4,.35),dull:paintOf('#aab0ba',.42,1),gold:paintOf('#d8b15a',.3,1),
  board:paintOf('#a9b7cf',.5),slate:paintOf('#3b4459',.46),chip:paintOf('#20242c',.4),plate:paintOf('#d3d8e1',.55),wrap:paintOf('#dce1ea',.4),
  fluid:paintOf('#8f9ff5',.05),glass:paintOf('#0c0e13',.08)
};
// Four lead shades that also differ in lightness, so they can be told apart without seeing colour.
const fkLeads=[fkInk.blue,fkInk.white,fkInk.pale,fkInk.grey];
// Where each piece stands on the ground, [x,z].
const fkSpot={hub:[-.075,-.150],battery:[-.355,-.185],seismic:[-.385,.105],receiver:[.285,-.020],reelA:[.190,-.250],reelB:[.392,-.250],rods:[.283,.172],phone:[-.105,.185]};
const fkHub={w:.180,d:.130,r:.018,h:.050},fkPack={w:.162,d:.100,r:.016,h:.052},fkReceiver={w:.216,d:.162,r:.014,step:.044,h:.066,back:.112,shift:-.025};
const fkGap=.0016,fkPhone={w:.0715,h:.1495};

// --- Modelling helpers ---
const fkUnit=(x,y)=>{const n=Math.hypot(x,y)||1;return [x/n,y/n];};
// Finer steps on larger curves.
const fkFine=(r,list)=>list.find(([limit])=>r<limit)[1];
// A profile is a list of corners [out, y, fillet]. Walk it up the outside and back in over the top: normals then point out.
function fkProfile(corners){
  const list=[];let last=null;
  corners.forEach(([x,y,r=0],i)=>{
    const a=corners[i-1],b=corners[i+1],arc=[];
    if(r&&a&&b){
      const u=fkUnit(a[0]-x,a[1]-y),v=fkUnit(b[0]-x,b[1]-y),half=Math.acos(Math.max(-1,Math.min(1,u[0]*v[0]+u[1]*v[1])))/2;
      const run=r/Math.tan(half),far=r/Math.sin(half),m=fkUnit(u[0]+v[0],u[1]+v[1]),mid=[x+m[0]*far,y+m[1]*far];
      const side=u[1]*v[0]-u[0]*v[1]>0?1:-1,first=Math.atan2(y+u[1]*run-mid[1],x+u[0]*run-mid[0]),sweep=(Math.PI-2*half)*side;
      const n=Math.max(1,Math.ceil(Math.abs(sweep)/(Math.PI/2)*fkFine(r,[[.0013,1],[.0025,2],[.0044,3],[9,4]])-.01));
      for(let j=0;j<=n;j++){const t=first+sweep*j/n,c=Math.cos(t),s=Math.sin(t);arc.push([mid[0]+r*c,mid[1]+r*s,side*c,side*s]);}
    }else arc.push([x,y]);
    if(last&&Math.hypot(arc[0][0]-last[0],arc[0][1]-last[1])>1e-8){
      const [dx,dy]=fkUnit(arc[0][0]-last[0],arc[0][1]-last[1]);
      list.push([[last[0],last[1],dy,-dx],[arc[0][0],arc[0][1],dy,-dx]]);
    }
    for(let j=1;j<arc.length;j++)list.push([arc[j-1],arc[j]]);
    last=arc.at(-1);
  });
  return list;
}
// Turn profile pieces around the y axis.
function fkSpin(s,pieces,ink,sides=fkFine(Math.max(...pieces.map(([p,q])=>Math.max(p[0],q[0]))),[[.0020,7],[.0042,10],[.0080,14],[.0130,18],[.0320,26],[.0600,40],[9,56]])){
  for(const [p,q] of pieces)for(let j=0;j<sides;j++){
    const [a,b]=[j,j+1].map(k=>k/sides*2*Math.PI),at=([r,y],t)=>[r*Math.cos(t),y,r*Math.sin(t)],out=([,,n,m],t)=>[n*Math.cos(t),m,n*Math.sin(t)];
    if(q[0]>1e-7)s.tri(at(p,a),at(q,a),at(q,b),out(p,a),out(q,a),out(q,b),ink);
    if(p[0]>1e-7)s.tri(at(p,a),at(q,b),at(p,b),out(p,a),out(q,b),out(p,b),ink);
  }
}
// Ribs and threads: one smooth line, so neighbouring rings share corners.
function fkRibs(s,line,ink,sides){
  const slope=line.slice(1).map(([x,y],i)=>fkUnit(y-line[i][1],line[i][0]-x)),n=line.map((_,i)=>{const a=slope[i-1]??slope[i],b=slope[i]??a;return fkUnit(a[0]+b[0],a[1]+b[1]);});
  fkSpin(s,line.slice(1).map((q,i)=>[[...line[i],...n[i]],[...q,...n[i+1]]]),ink,sides);
}
const fkTurn=(s,corners,ink,sides)=>fkSpin(s,fkProfile(corners),ink,sides);
// The same idea around a rounded rectangle. Profile 'out' is measured from the nominal edge, negative inwards.
function fkRim(w,d,r,out){
  const rr=Math.max(r+out,.0006),corner=fkFine(r,[[.0009,1],[.0021,2],[.0050,3],[.0090,4],[9,5]]),list=[];
  for(let q=0;q<4;q++)for(let i=0;i<=corner;i++){
    const a=(q+i/corner)*Math.PI/2,c=Math.cos(a),n=Math.sin(a);
    list.push([(q===0||q===3?1:-1)*(w/2+out-rr)+rr*c,(q<2?1:-1)*(d/2+out-rr)+rr*n,c,n]);
  }
  return list;
}
function fkWrap(s,w,d,r,corners,ink){
  for(const [p,q] of fkProfile(corners)){
    const low=fkRim(w,d,r,p[0]),high=fkRim(w,d,r,q[0]),n=low.length;
    const at=(ring,i,y)=>[ring[i][0],y,ring[i][1]],out=(ring,i,v)=>[v[2]*ring[i][2],v[3],v[2]*ring[i][3]];
    for(let i=0;i<n;i++){
      const k=(i+1)%n;
      s.quad(at(low,i,p[1]),at(high,i,q[1]),at(high,k,q[1]),at(low,k,p[1]),out(low,i,p),out(high,i,q),out(high,k,q),out(low,k,p),ink);
    }
  }
}
function fkPlate(s,w,d,r,out,y,up,ink){
  const ring=fkRim(w,d,r,out),n=[0,up?1:-1,0];
  ring.forEach(([x,z],i)=>{const [a,b]=ring[(i+1)%ring.length];s.tri([0,y,0],[x,y,z],[a,y,b],n,n,n,ink);});
}
// A rounded block standing on y=0, open below. The crisp one is for pins and legs.
function fkBlock(s,w,d,h,soft,ink,r=soft*1.2){
  fkWrap(s,w,d,r,[[0,0],[0,h,soft],[-soft*1.4,h]],ink);fkPlate(s,w,d,r,-soft*1.4,h,true,ink);
}
function fkCrisp(s,w,d,h,ink){
  const p=(i,y)=>[(i&1?1:-1)*w/2,y,(i&2?1:-1)*d/2],n=(i,y)=>{const x=i&1?1:-1,z=i&2?1:-1,m=Math.hypot(x,y,z);return [x/m,y/m,z/m];};
  for(const [i,k] of [[2,3],[3,1],[1,0],[0,2]])s.quad(p(i,0),p(k,0),p(k,h),p(i,h),n(i,0),n(k,0),n(k,.6),n(i,.6),ink);
  s.quad(p(0,h),p(2,h),p(3,h),p(1,h),n(0,.6),n(2,.6),n(3,.6),n(1,.6),ink);
}
const fkOn=(s,x,y,z,fn,turn=0)=>s.within(turn?mat.chain(mat.move(x,y,z),mat.turnY(turn)):mat.move(x,y,z),fn);
// Local Y points sideways, at an angle from +x towards +z.
const fkFace=(x,y,z,angle)=>mat.chain(mat.move(x,y,z),mat.turnY(-angle),mat.turnZ(-Math.PI/2));
const fkFour=(x,z,fn)=>{for(const a of [-1,1])for(const b of [-1,1])fn(a*x,b*z);};
function fkKnurl(s,r,depth,ribs,h,soft,ink){
  const n=ribs*4,outline=Array.from({length:n},(_,i)=>{
    const a=i/n*2*Math.PI,k=r-depth*(.5-.5*Math.cos(ribs*a)),dk=-depth*.5*ribs*Math.sin(ribs*a),[nx,nz]=fkUnit(k*Math.cos(a)+dk*Math.sin(a),k*Math.sin(a)-dk*Math.cos(a));
    return [k*Math.cos(a),k*Math.sin(a),nx,nz];
  });
  const rings=[[0,0,0],[h-soft,0,0],[h,soft,1]],at=([y,inset],[x,z,nx,nz])=>[x-nx*inset,y,z-nz*inset],up=[0,1,0];
  outline.forEach((a,i)=>{
    const b=outline[(i+1)%n],na=[a[2],0,a[3]],nb=[b[2],0,b[3]],lean=([x,,z])=>[x*.7071,.7071,z*.7071];
    s.quad(at(rings[0],a),at(rings[1],a),at(rings[1],b),at(rings[0],b),na,na,nb,nb,ink);
    s.quad(at(rings[1],a),at(rings[2],a),at(rings[2],b),at(rings[1],b),na,lean(na),lean(nb),nb,ink);
    s.tri([0,h,0],at(rings[2],b),at(rings[2],a),up,up,up,ink);
  });
}
function fkScrew(s,r=.0033,h=.0013,ink=fkInk.steel){
  if(r<.0028){fkTurn(s,[[r,0],[r,h,h*.8],[0,h]],ink);fkTurn(s,[[r*.5,h+.00006],[0,h+.00006]],fkInk.dark,6);return;}
  fkTurn(s,[[r,0],[r,h,h*.7],[r*.52,h],[r*.52,h*.3]],ink);
  fkTurn(s,[[r*.52,h*.3],[0,h*.3]],fkInk.dark,6);
}

// --- Shared case language: rubber boot, white shell, dark gasket line, white lid with a raised centre ---
function fkBoot(s,w,d,r){
  fkFour(w/2-.020,d/2-.020,(x,z)=>fkOn(s,x,0,z,g=>fkTurn(g,[[.0085,0],[.0085,.004]],fkInk.rubber)));
  fkPlate(s,w,d,r,-.003,.003,false,fkInk.boot);
  fkWrap(s,w,d,r,[[-.003,.003],[.0012,.003,.003],[.0012,.0150,.0010],[-.001,.0150]],fkInk.boot);
}
function fkTray(s,w,d,r,h,from=.014){
  fkWrap(s,w,d,r,[[0,from],[0,h,.0010],[-.0014,h]],fkInk.shell);
  fkWrap(s,w,d,r,[[-.0012,h-.0006],[-.0012,h+fkGap,.0005],[-.0038,h+fkGap,.0005],[-.0038,h]],fkInk.rubber);
  fkWrap(s,w,d,r,[[-.0036,h],[-.0048,h,.0004],[-.0048,.010,.002],[-.0080,.010]],fkInk.inside);
  fkPlate(s,w,d,r,-.0080,.010,true,fkInk.inside);
}
function fkLid(s,w,d,r,inset=.017){
  fkPlate(s,w,d,r,-.0008,0,false,fkInk.trim);
  fkWrap(s,w,d,r,[[-.0008,0],[0,0,.0006],[0,.0150,.0045],[-.009,.0150]],fkInk.lid);
  fkPlate(s,w,d,r,-.009,.0150,true,fkInk.lid);
  const a=w-2*inset,b=d-2*inset;
  fkWrap(s,a,b,r*.75,[[0,.0146],[0,.0166,.0012],[-.003,.0166]],fkInk.lid);fkPlate(s,a,b,r*.75,-.003,.0166,true,fkInk.lid);
  fkFour(w/2-.0115,d/2-.0115,(x,z)=>fkOn(s,x,.0150,z,g=>fkScrew(g)));
}
const fkLidTop=.0166;

// --- Sealed round connectors and cables ---
function fkSocket(s,frame){
  s.within(frame,g=>{
    fkTurn(g,[[.0100,-.0010],[.0100,.0026,.0008],[.0074,.0026]],fkInk.dark);
  });
}
function fkPlug(s,frame,band=fkInk.trim){
  s.within(frame,g=>{
    fkOn(g,0,.0020,0,q=>fkKnurl(q,.0088,.0008,14,.0108,.0009,fkInk.boot));
    fkTurn(g,[[.0076,.0126],[.0076,.0150,.0005],[.0060,.0150]],band);
    fkTurn(g,[[.0062,.0146],[.0062,.0186,.0012],[.0040,.0186]],fkInk.rubber);
    const relief=[];
    for(let i=0;i<5;i++){const r=.0054-i*.00036,y=.0182+i*.0031;relief.push([r,y],[r-.0001,y+.0019],[r-.0010,y+.0026]);}
    fkRibs(g,[...relief,[.0037,.0338],[.0035,.0350],[.0024,.0354]],fkInk.rubber,14);
  });
}
function fkCover(s,frame){
  fkSocket(s,frame);
  s.within(frame,g=>{
    fkOn(g,0,.0022,0,q=>fkKnurl(q,.0090,.0008,14,.0090,.0010,fkInk.boot));
    fkTurn(g,[[.0068,.0110],[.0068,.0124,.0010],[0,.0124]],fkInk.boot);
    g.tube(curveThrough([[.0080,.0070,0],[.0118,.0086,0],[.0146,.0060,0],[.0142,.0004,0]],6),.0010,fkInk.rubber,8);
    fkOn(g,.0142,0,0,q=>fkTurn(q,[[.0022,0],[.0022,.0010,.0004],[0,.0010]],fkInk.steel));
  });
}
// A lead leaves both connectors straight, then follows the way points along the ground.
function fkCable(s,from,to,way,radius=.0026){
  const step=([x,y,z,angle],d)=>[x+d*Math.cos(angle),y,z+d*Math.sin(angle)];
  const points=[step(from,.032),step(from,.046),...way,step(to,.046),step(to,.032)];
  s.tube(curveThrough(points,6).map(([x,y,z])=>[x,Math.max(radius,y),z]),radius,fkInk.cable,10);
}
// Sockets as [x, y, z, angle] in the scene.
const fkFront=Math.PI/2,fkPorts={
  hubPower:[fkSpot.hub[0]-.060,.0325,fkSpot.hub[1]+fkHub.d/2,fkFront],hubSeismic:[fkSpot.hub[0]-.020,.0325,fkSpot.hub[1]+fkHub.d/2,fkFront],
  hubReceiver:[fkSpot.hub[0]+.020,.0325,fkSpot.hub[1]+fkHub.d/2,fkFront],hubSpare:[fkSpot.hub[0]+.060,.0325,fkSpot.hub[1]+fkHub.d/2,fkFront],
  pack:[fkSpot.battery[0]+.040,.0330,fkSpot.battery[1]+fkPack.d/2,fkFront],
  seismic:[fkSpot.seismic[0]+.0652,.0390,fkSpot.seismic[1],0],
  receiver:[fkSpot.receiver[0]-fkReceiver.w/2,.0290,fkSpot.receiver[1]-.036,Math.PI]
};
const fkPort=name=>{const [x,y,z,angle]=fkPorts[name];return fkFace(x,y,z,angle);};

// --- Hub ---
function fkHubCase(){
  const s=new Solid(),{w,d,r,h}=fkHub;
  fkBoot(s,w,d,r);fkTray(s,w,d,r,h);
  const local=name=>mat.chain(mat.move(-fkSpot.hub[0],0,-fkSpot.hub[1]),fkPort(name));
  for(const name of ['hubPower','hubSeismic','hubReceiver'])fkSocket(s,local(name));
  fkCover(s,local('hubSpare'));
  return s;
}
function fkBoardBase(s,w,d,ink,hole=.0035){
  fkBlock(s,w,d,.0016,.0003,ink,.003);fkPlate(s,w,d,.003,0,0,false,ink);
  fkFour(w/2-hole,d/2-hole,(x,z)=>fkOn(s,x,.0016,z,g=>{fkTurn(g,[[.0029,.0002],[0,.0002]],fkInk.gold);fkOn(g,0,.0002,0,q=>fkScrew(q,.0022,.0010));}));
}
function fkChip(s,x,z,w,d,h=.0014,legs=0){
  fkOn(s,x,.0018,z,g=>{
    fkBlock(g,w,d,h,.0002,fkInk.chip,.0003);
    for(let i=0;i<legs;i++)for(const side of [-1,1])fkOn(g,(i-(legs-1)/2)*w*.9/legs,-.0002,side*(d/2+.0005),q=>fkCrisp(q,w*.42/legs,.0014,.0007,fkInk.steel));
  });
}
const fkCan=(s,x,z,w,d,h)=>fkOn(s,x,.0016,z,g=>fkBlock(g,w,d,h,.0004,fkInk.dull,.0008));
function fkPins(s,x,z,n,rows=2,ink=fkInk.dark){
  fkOn(s,x,.0016,z,g=>{
    fkBlock(g,n*.00254,rows*.00254,.0025,.0002,ink,.0003);
    for(let i=0;i<n;i++)for(let j=0;j<rows;j++)fkOn(g,(i-(n-1)/2)*.00254,.0025,(j-(rows-1)/2)*.00254,q=>fkCrisp(q,.0007,.0007,.0056,fkInk.gold));
  });
}
function fkSmall(s,list){for(const [x,z,turn] of list)fkOn(s,x,.0016,z,g=>{fkCrisp(g,.0016,.0009,.0006,fkInk.dull);fkCrisp(g,.0009,.00095,.00065,fkInk.chip);},turn?Math.PI/2:0);}
function fkPi(){
  const s=new Solid();
  fkBoardBase(s,.065,.030,fkInk.board);
  fkPins(s,0,-.0105,20);
  fkChip(s,-.0045,.0022,.0135,.0125,.0014);fkCan(s,.0135,.0012,.0120,.0100,.0018);
  fkOn(s,-.0280,.0016,.0010,g=>{fkBlock(g,.0125,.0120,.0014,.0003,fkInk.dull,.0005);fkOn(g,-.0060,.0002,0,q=>fkBlock(q,.0030,.0106,.0009,.0002,fkInk.chip,.0004));});
  for(const [x,w,h] of [[-.0195,.0112,.0032],[.0095,.0078,.0026],[.0215,.0078,.0026]])fkOn(s,x,.0016,.0128,g=>{
    fkBlock(g,w,.0062,h,.0005,fkInk.steel,.0008);
    g.within(mat.chain(mat.move(0,h*.52,.0031),mat.turnX(Math.PI/2)),q=>fkCrisp(q,w*.78,h*.42,.00008,fkInk.dark));
  });
  fkOn(s,.0300,.0016,.0010,g=>fkBlock(g,.0036,.0130,.0016,.0002,fkInk.white,.0004));
  fkSmall(s,[[.0045,-.0045],[.0045,.0060,1],[.0228,-.0040],[.0228,.0060,1],[-.0145,-.0040],[-.0145,.0070,1],[.0010,.0118],[.0150,.0098]]);
  return s;
}
function fkSampler(){
  const s=new Solid();
  fkBlock(s,.0510,.0210,.0016,.0003,fkInk.slate,.0010);fkPlate(s,.0510,.0210,.0010,0,0,false,fkInk.slate);
  for(let i=0;i<20;i++)for(const z of [-1,1])fkOn(s,(i-9.5)*.00254,.0003,z*.0098,g=>fkCrisp(g,.0015,.0018,.00145,fkInk.gold));
  fkChip(s,.0035,0,.0072,.0072,.0010);fkChip(s,-.0070,-.0010,.0050,.0040,.0010,4);
  fkOn(s,-.0235,.0016,0,g=>fkBlock(g,.0060,.0078,.0026,.0005,fkInk.steel,.0008));
  fkOn(s,-.0135,.0016,.0030,g=>{fkBlock(g,.0036,.0042,.0014,.0002,fkInk.white,.0004);fkTurn(g,[[.0010,.0014],[.0010,.0021,.0002],[0,.0021]],fkInk.dark);});
  fkOn(s,.0120,.0016,-.0010,g=>fkBlock(g,.0032,.0025,.0009,.0002,fkInk.steel,.0005));
  fkSmall(s,[[.0095,.0040],[.0095,-.0045],[-.0020,.0055,1],[-.0020,-.0050,1],[.0165,.0030],[.0200,-.0020,1],[-.0115,-.0045]]);
  return s;
}
function fkGps(){
  const s=new Solid();
  fkBoardBase(s,.036,.028,fkInk.board,.0032);
  fkCan(s,-.0010,.0010,.0160,.0122,.0024);
  fkPins(s,0,-.0112,8,1);
  fkOn(s,.0120,.0016,.0035,g=>{fkBlock(g,.0036,.0036,.0010,.0002,fkInk.dull,.0004);fkTurn(g,[[.0013,.0010],[.0013,.0020,.0002],[0,.0020]],fkInk.gold);});
  fkOn(s,-.0132,.0016,-.0010,g=>fkTurn(g,[[.0026,0],[.0026,.0016,.0003],[0,.0016]],fkInk.steel));
  fkSmall(s,[[.0118,-.0045],[-.0130,.0052],[.0030,.0105],[-.0040,.0105]]);
  s.tube(curveThrough([[.0120,.0034,.0035],[.0150,.0048,.0040],[.0200,.0050,.0090],[.0165,.0040,.0165],[.0040,.0036,.0185],[-.0120,.0038,.0180]],5),.0008,fkInk.rubber,6);
  // The far end plugs into the antenna on the lid, and is loose while the lid is off.
  s.within(mat.chain(mat.move(-.0118,.0038,.0180),mat.turnZ(Math.PI/2)),g=>fkTurn(g,[[.0014,0],[.0014,.0036],[0,.0036]],fkInk.gold));
  return s;
}
function fkSupply(){
  const s=new Solid();
  fkBoardBase(s,.044,.028,fkInk.slate,.0032);
  fkOn(s,-.0040,.0016,.0010,g=>{fkBlock(g,.0104,.0104,.0052,.0008,fkInk.grey,.0016);});
  for(const x of [.0070,.0140])fkOn(s,x,.0016,.0030,g=>{fkTurn(g,[[.0030,0],[.0030,.0062,.0005],[0,.0062]],fkInk.trim);fkTurn(g,[[.0031,0],[.0031,.0010],[.0029,.0010]],fkInk.dark);});
  fkChip(s,-.0145,.0010,.0050,.0040,.0014,4);
  for(const x of [-.0070,.0060])fkOn(s,x,.0016,-.0095,g=>{
    fkBlock(g,.0102,.0070,.0072,.0004,fkInk.dark,.0006);
    for(const k of [-.0025,.0025])fkOn(g,k,.0072,0,q=>fkScrew(q,.0016,.0005));
  });
  return s;
}
// Boards sit on one service tray, so the electronics lift out together.
const fkDeck=.0128,fkBoardsAt={pi:[-.0400,-.0240],sampler:[-.0440,.0250],gps:[.0420,.0250],supply:[.0420,-.0230]};
function fkService(){
  const s=new Solid(),post=(x,z,h=.0050)=>fkOn(s,x,.0020,z,g=>fkTurn(g,[[.0024,0],[.0024,h]],fkInk.gold));
  fkBlock(s,.160,.110,.0020,.0006,fkInk.plate,.010);fkPlate(s,.160,.110,.010,0,0,false,fkInk.plate);
  const around=(name,x,z)=>{const [u,v]=fkBoardsAt[name];fkFour(x,z,(a,b)=>post(u+a,v+b));};
  around('pi',.0290,.0115);around('sampler',.0225,.0072);around('gps',.0148,.0108);around('supply',.0188,.0108);
  fkFour(.074,.049,(x,z)=>fkOn(s,x,.0020,z,g=>fkScrew(g,.0026,.0011)));
  return s;
}
function fkWires(){
  const s=new Solid(),[a,b]=fkBoardsAt.pi,[c,d]=fkBoardsAt.sampler,[e,f]=fkBoardsAt.gps,[g,h]=fkBoardsAt.supply;
  const lead=(points,ink,r=.0007)=>s.tube(curveThrough(points,4),r,ink,5);
  // Six data wires from the sampler to the end of the Pi header.
  for(let i=0;i<6;i++){
    const x=a-.0241+i*.00254,u=c-.0241+i*.00254+.0127;
    lead([[u,.0020,d-.0098],[u,.0056,d-.0118],[u-.004,.0126,(b+d)/2+.004],[x,.0148,b-.0030],[x,.0112,b-.0092],[x,.0078,b-.0092]],i%3?fkInk.cable:fkInk.blue);
  }
  // Two power leads leave the back of the terminal block, each under its own screw, and run side by side to the other end of the header.
  for(const k of [0,1]){
    const x=a+.0241-k*.00508;
    lead([[g-.0095+k*.0050,.0050,h-.0126],[g-.0098+k*.0047,.0052,h-.0160-k*.0024],[g-.0200+k*.0020,.0078,h-.0182-k*.0028],[a+.0320,.0110,b-.0138-k*.0030],[x,.0112,b-.0118],[x,.0078,b-.0118]],k?fkInk.cable:fkInk.grey,.0008);
  }
  lead([[e-.0064,.0078,f-.0112],[e-.0068,.0120,f-.0115],[e-.0300,.0120,f-.0100],[c+.0200,.0060,d-.0118],[c+.0191,.0020,d-.0098]],fkInk.blue);
  return s;
}
function fkHubLid(){
  const s=new Solid(),{w,d,r}=fkHub;
  fkLid(s,w,d,r);
  fkOn(s,.0570,fkLidTop,.0320,g=>{
    fkTurn(g,[[.0052,0],[.0052,.0012,.0005],[.0034,.0012],[.0034,.0004]],fkInk.steel);
    fkTurn(g,[[.0033,.0004],[.0033,.0010,.0006],[0,.0020]],fkInk.light);
  });
  return s;
}
function fkAntenna(){
  const s=new Solid();
  fkWrap(s,.052,.046,.012,[[.0010,0],[.0010,.0016,.0006],[-.0010,.0016]],fkInk.rubber);
  fkWrap(s,.052,.046,.012,[[0,.0010],[0,.0130,.0042],[-.0070,.0138]],fkInk.boot);fkPlate(s,.052,.046,.012,-.0070,.0138,true,fkInk.boot);
  return s;
}

// --- Battery ---
function fkPackCase(){
  const s=new Solid(),{w,d,r,h}=fkPack;
  fkBoot(s,w,d,r);fkTray(s,w,d,r,h);
  fkSocket(s,mat.chain(mat.move(-fkSpot.battery[0],0,-fkSpot.battery[1]),fkPort('pack')));
  return s;
}
// Four 3.2 V cells in series make the usual 12.8 V pack. Every second cell is turned end for end.
const fkPitch=.0345,fkCellFrame=i=>mat.chain(mat.move((i-1.5)*fkPitch,.0178,0),mat.turnX(i%2?Math.PI/2:-Math.PI/2));
function fkCell(){
  const s=new Solid(),long=.0350;
  fkTurn(s,[[.0100,-long],[.0160,-long,.0012],[.0160,long,.0012],[.0100,long]],fkInk.wrap);
  fkTurn(s,[[.0162,.0130],[.0162,.0215],[.0159,.0215]],fkInk.blue);
  fkTurn(s,[[0,-long-.0002],[.0118,-long-.0002]],fkInk.trim);
  fkTurn(s,[[.0118,long+.0002],[.0052,long+.0002],[.0052,long+.0012],[0,long+.0012]],fkInk.trim);
  return s;
}
function fkPackFrame(){
  const s=new Solid();
  for(const z of [-.0265,.0265])fkOn(s,0,0,z,g=>{fkBlock(g,.1410,.0060,.0245,.0012,fkInk.boot,.0016);fkPlate(g,.1410,.0060,.0016,0,0,false,fkInk.boot);});
  const strip=(x,z,w)=>s.within(mat.chain(mat.move(x,.0178,z),mat.turnX(z>0?Math.PI/2:-Math.PI/2)),g=>fkBlock(g,w,.0085,.0010,.0003,fkInk.tin,.0030));
  strip(-fkPitch,.0360,.0480);strip(fkPitch,.0360,.0480);strip(0,-.0360,.0480);
  fkOn(s,0,.0338,0,g=>{fkBlock(g,.0560,.0210,.0014,.0003,fkInk.slate,.0020);g.within(mat.move(0,-.0002,0),q=>{for(let i=0;i<4;i++)fkChip(q,-.0165+i*.0110,-.0030,.0052,.0060,.0012,3);});
    for(const x of [-.021,.021])fkOn(g,x,.0014,.0065,q=>fkBlock(q,.0080,.0040,.0010,.0003,fkInk.steel,.0008));});
  for(const [k,ink] of [[-1,fkInk.cable],[1,fkInk.blue]])s.tube(curveThrough([[k*.0210,.0358,.0065],[k*.0215+.0020,.0374,.0100],[.0220+k*.0060,.0386,.0135],[.0330+k*.0024,.0372,.0150],[.0345+k*.0020,.0350,.0190]],5),.0013,ink,7);
  fkOn(s,.0345,.0300,.0245,g=>{fkBlock(g,.0100,.0130,.0074,.0008,fkInk.dark,.0014);fkOn(g,0,.0070,.0020,q=>fkBlock(q,.0040,.0060,.0014,.0004,fkInk.boot,.0008));});
  return s;
}
function fkPackLid(){
  const s=new Solid(),{w,d,r}=fkPack,y=fkLidTop+.0040;
  fkLid(s,w,d,r,.018);
  // Carry handle, folded flat.
  const rail=[[-.0440,y,-.0110],[-.0440,y,.0125]],bend=.0085;
  for(let i=1;i<=6;i++){const a=i/6*Math.PI/2;rail.push([-.0440+bend*(1-Math.cos(a)),y,.0125+bend*Math.sin(a)]);}
  const path=[...rail,...rail.map(([x,q,z])=>[-x,q,z]).reverse()];
  s.tube(path,.0030,fkInk.steel,12);
  s.within(mat.chain(mat.move(0,y,.0210),mat.turnZ(Math.PI/2)),g=>{const ribs=[[.0030,-.0302],[.0044,-.0298]];for(let i=0;i<8;i++){const k=-.0288+i*.0076;ribs.push([.0047,k],[.0046,k+.0046],[.0040,k+.0058]);}fkRibs(g,[...ribs.slice(0,-1),[.0044,.0300],[.0030,.0304]],fkInk.rubber,12);});
  for(const x of [-.0440,.0440])fkOn(s,x,fkLidTop,-.0110,g=>{fkBlock(g,.0110,.0130,.0078,.0018,fkInk.boot,.0026);});
  return s;
}

// --- Module 1: three-direction seismic sensor ---
const fkLugs=[60,180,300].map(a=>a*Math.PI/180);
function fkDrum(){
  const s=new Solid(),top=.0600;
  fkTurn(s,[[0,.0165],[.0660,.0165,.0030],[.0660,.0274],[.0650,.0286],[.0660,.0298],[.0660,top,.0010],[.0645,top]],fkInk.alloy);
  fkTurn(s,[[.0648,top-.0006],[.0648,top+fkGap,.0005],[.0620,top+fkGap,.0005],[.0620,top]],fkInk.rubber);
  fkTurn(s,[[.0622,top],[.0605,top,.0004],[.0605,.0200,.0020],[0,.0200]],fkInk.inside);
  for(const a of fkLugs)s.within(mat.chain(mat.turnY(-a),mat.move(0,.0290,0)),g=>{
    // A lug with a flat root buried in the wall and a round nose.
    const half=.0135,nose=.0775,root=.0628,outline=[[root,-half,-1,0],[root,-half,0,-1]];
    for(let i=0;i<=11;i++){const t=(i/11-.5)*Math.PI;outline.push([nose+half*Math.cos(t),half*Math.sin(t),Math.cos(t),Math.sin(t)]);}
    outline.push([root,half,0,1],[root,half,-1,0]);
    g.prism(outline,.0130,.0018,fkInk.alloy,2);
  });
  fkSocket(s,mat.chain(mat.move(-fkSpot.seismic[0],0,-fkSpot.seismic[1]),fkPort('seismic')));
  // A pointer on the wall, below the north mark on the lid.
  s.within(mat.chain(mat.move(0,.0450,-.0657),mat.turnX(-Math.PI/2)),g=>fkBlock(g,.0040,.0200,.0009,.0004,fkInk.blue,.0019));
  return s;
}
const fkFootFrame=a=>mat.chain(mat.turnY(-a),mat.move(.0775,0,0));
function fkFoot(){
  const s=new Solid(),thread=[[.0033,.0084]];
  fkTurn(s,[[0,0],[.0095,0,.0008],[.0112,.0040,.0010],[.0052,.0062,.0010],[.0052,.0090]],fkInk.steel);
  for(let i=0;i<9;i++){const y=.0088+i*.0021;thread.push([.0034,y],[.0028,y+.0009]);}
  fkRibs(s,[...thread,[.0033,.0292]],fkInk.dull,11);
  fkOn(s,0,.0236,0,g=>fkTurn(g,[[.0040,0],[.0074,0,.0006],[.0074,.0050,.0006],[.0040,.0050]],fkInk.steel)); // lock ring under the lug
  fkTurn(s,[[.0052,.0420],[.0052,.0450],[.0040,.0450]],fkInk.steel);
  fkOn(s,0,.0448,0,g=>fkKnurl(g,.0104,.0010,14,.0092,.0011,fkInk.boot));
  fkTurn(s,[[.0060,.0538],[.0060,.0546,.0004],[0,.0546]],fkInk.steel);
  return s;
}
// One geophone element, standing on y=0 with its axis up. The same element is used three times, turned three ways.
function fkElement(){
  const s=new Solid();
  fkTurn(s,[[0,0],[.0118,0,.0008],[.0118,.0040],[.0127,.0044],[.0127,.0052]],fkInk.steel);
  fkTurn(s,[[.0123,.0050],[.0123,.0310]],fkInk.blue);
  fkTurn(s,[[.0127,.0308],[.0127,.0318],[.0118,.0322],[.0118,.0345,.0010],[.0086,.0345]],fkInk.steel);
  fkTurn(s,[[.0088,.0343],[0,.0343]],fkInk.dark);
  for(const x of [-.0042,.0042])fkOn(s,x,.0343,0,g=>fkTurn(g,[[.0011,0],[.0011,.0022,.0003],[0,.0022]],fkInk.gold));
  return s;
}
const fkElementFrame={east:mat.chain(mat.move(-.0140,.0175,.0320),mat.turnZ(-Math.PI/2)),north:mat.chain(mat.move(.0330,.0175,.0100),mat.turnX(-Math.PI/2)),vertical:mat.move(-.0200,.0030,-.0120)};
function fkElementPlate(){
  const s=new Solid(),deck=.0030,lie=deck+.0145;
  fkTurn(s,[[0,0],[.0555,0],[.0555,deck,.0006],[0,deck]],fkInk.dull);
  const saddle=(x,z,turn)=>fkOn(s,x,deck,z,g=>fkBlock(g,.0060,.0270,.0100,.0010,fkInk.boot,.0014),turn);
  // One lies east to west, one lies north to south, one stands upright.
  saddle(-.0060,.0320,0);saddle(.0140,.0320,0);
  saddle(.0330,-.0180,Math.PI/2);saddle(.0330,.0020,Math.PI/2);
  fkOn(s,-.0200,deck,-.0120,g=>{fkTurn(g,[[.0160,0],[.0160,.0060,.0010],[.0128,.0060]],fkInk.boot);});
  fkOn(s,.0050,deck,-.0430,g=>{fkBlock(g,.0240,.0100,.0085,.0008,fkInk.dark,.0012);for(let i=0;i<4;i++)fkOn(g,-.0084+i*.0056,.0085,0,q=>fkScrew(q,.0017,.0005));});
  const wire=points=>s.tube(curveThrough(points,5),.0009,fkInk.cable,6);
  wire([[-.0158,.0380,-.0120],[-.0115,.0392,-.0205],[-.0060,.0300,-.0360],[-.0034,.0120,-.0430]]);
  wire([[.0288,lie,-.0258],[.0282,lie+.0010,-.0325],[.0180,.0170,-.0400],[.0078,.0120,-.0430]]);
  wire([[.0218,lie+.0040,.0320],[.0290,.0230,.0310],[.0170,.0060,.0160],[.0100,.0050,-.0120],[.0060,.0140,-.0330],[.0022,.0120,-.0430]]);
  fkFour(.0360,.0360,(x,z)=>x<0&&fkOn(s,x-.0020,deck,z*.9,g=>fkScrew(g,.0026,.0012)));
  return s;
}
function fkDrumLid(){
  const s=new Solid(),y=.0130;
  fkTurn(s,[[0,0],[.0652,0],[.0660,.0006],[.0660,y,.0036],[.0590,y],[.0580,y-.0010],[.0570,y],[0,y]],fkInk.alloy);
  for(let i=0;i<6;i++){const a=(i+.5)*Math.PI/3;fkOn(s,.0500*Math.cos(a),y,.0500*Math.sin(a),g=>fkScrew(g,.0027,.0012));}
  // Round bubble level.
  fkOn(s,0,y,0,g=>{
    fkTurn(g,[[.0160,0],[.0160,.0044,.0012],[.0126,.0044,.0004],[.0126,.0030]],fkInk.boot);
    fkTurn(g,[[.0127,.0034],[.0090,.0040],[0,.0046]],fkInk.fluid);
    for(const r of [.0046,.0088])fkTurn(g,[[r+.0005,.0047-r*.028],[r,.0047-r*.026]],fkInk.dark);
    fkOn(g,.0007,.0043,-.0005,q=>fkTurn(q,[[.0033,0],[.0028,.0007],[.0014,.0011],[0,.0012]],fkInk.white));
  });
  // North mark: a needle whose cobalt half points to -z, the back of the scene.
  const half=(tip,root,ink)=>{const n=[0,1,0],h=y+.0006,w=.0052;
    s.tri([0,h,tip],[-w,h,root],[w,h,root],n,n,n,ink);
    for(const k of [-1,1]){const [a,b]=fkUnit(Math.abs(tip-root),w),q=[k*a,0,Math.sign(tip-root)*b];s.quad([0,h,tip],[k*w,h,root],[k*w,y,root],[0,y,tip],q,q,q,q,ink);}
  };
  half(-.0420,-.0195,fkInk.blue);
  return s;
}

// --- Module 2: resistivity receiver ---
function fkReceiverCase(){
  const s=new Solid(),{w,d,r,step,h,back,shift}=fkReceiver,n=[0,1,0];
  fkBoot(s,w,d,r);
  fkWrap(s,w,d,r,[[0,.014],[0,step,.0015],[-.0016,step]],fkInk.shell);
  fkOn(s,0,0,shift,g=>fkTray(g,w,back,r,h,step-.0015));
  // The socket shelf in front of the lid, cut so that it never shows inside the case.
  const cut=shift+back/2-.0040,rim=fkRim(w,d,r,-.0016).filter(([,z])=>z>cut+.0001).map(([x,z])=>[x,z]);
  const shelf=[[w/2-.0016,cut],...rim,[-w/2+.0016,cut]],mid=[0,step,(cut+d/2)/2];
  shelf.forEach(([x,z],i)=>{const [a,b]=shelf[(i+1)%shelf.length];s.tri(mid,[x,step,z],[a,step,b],n,n,n,fkInk.shell);});
  for(const k of [-1,1]){
    const cx=w/2-r,cz=shift+back/2-r,p=t=>[k*(cx+(r-.0008)*Math.cos(t)),step,cz+(r-.0008)*Math.sin(t)];
    const q=t=>{const m=Math.max(Math.cos(t),Math.sin(t));return [k*Math.min(cx+r*Math.cos(t)/m,w/2-.0014),step,cz+r*Math.sin(t)/m];};
    for(let i=0;i<8;i++){const [a,b]=[i,i+1].map(j=>j/8*Math.PI/2);s.quad(p(a),q(a),q(b),p(b),n,n,n,n,fkInk.shell);}
  }
  fkOn(s,0,step,.0560,g=>fkBlock(g,.1940,.0360,.0010,.0004,fkInk.panel,.0070));
  fkSocket(s,mat.chain(mat.move(-fkSpot.receiver[0],0,-fkSpot.receiver[1]),fkPort('receiver')));
  return s;
}
const fkPostX=i=>(i-1.5)*.0500;
function fkPosts(){
  const s=new Solid();
  fkLeads.forEach((ink,i)=>fkOn(s,fkPostX(i),0,0,g=>{
    fkTurn(g,[[.0118,0],[.0118,.0032,.0012],[.0080,.0032]],ink);
    fkOn(g,0,.0036,0,q=>fkKnurl(q,.0092,.0009,13,.0122,.0012,ink));
    fkTurn(g,[[.0052,.0150],[.0052,.0178,.0007],[.0027,.0178],[.0027,.0130]],fkInk.steel);
    fkTurn(g,[[.0027,.0130],[0,.0130]],fkInk.dark);
  }));
  return s;
}
function fkReceiverBoard(){
  const s=new Solid();
  fkBoardBase(s,.1860,.0820,fkInk.board,.0060);
  for(let i=0;i<4;i++)fkOn(s,fkPostX(i)*.86,0,0,g=>{
    // One protected input per socket.
    fkOn(g,0,.0016,.0310,q=>{fkBlock(q,.0120,.0080,.0088,.0006,fkInk.dark,.0010);fkTurn(q,[[.0024,.0088],[.0024,.0093],[0,.0093]],fkInk.steel);});
    fkOn(g,0,.0016,.0170,q=>fkBlock(q,.0150,.0100,.0070,.0007,fkInk.white,.0010));
    for(const x of [-.0045,0,.0045])fkOn(g,x,.0016,.0040,q=>fkCrisp(q,.0024,.0064,.0022,fkInk.trim));
  });
  fkChip(s,-.0200,-.0160,.0130,.0130,.0016,7);fkChip(s,.0060,-.0160,.0080,.0060,.0014,5);
  fkCan(s,.0480,-.0170,.0360,.0250,.0048);
  fkOn(s,-.0620,.0016,-.0170,g=>{fkBlock(g,.0220,.0180,.0090,.0010,fkInk.grey,.0016);});
  fkPins(s,-.0170,-.0345,12,2);
  fkSmall(s,[[-.0340,-.0060],[-.0300,-.0060],[-.0260,-.0060],[.0140,-.0060,1],[.0180,-.0060,1],[.0040,-.0270],[.0080,-.0270],[-.0420,-.0250,1],[-.0420,-.0190,1],[.0200,-.0270],[.0220,-.0150,1]]);
  fkFour(.0870,.0350,(x,z)=>fkOn(s,x,-.0055,z,g=>fkTurn(g,[[0,0],[.0026,0],[.0026,.0055]],fkInk.gold)));
  return s;
}
function fkReceiverLid(){
  const s=new Solid(),{w,back,r}=fkReceiver;
  fkLid(s,w,back,r);
  fkOn(s,.0740,fkLidTop,.0230,g=>{
    fkTurn(g,[[.0052,0],[.0052,.0012,.0005],[.0034,.0012],[.0034,.0004]],fkInk.steel);
    fkTurn(g,[[.0033,.0004],[.0033,.0010,.0006],[0,.0020]],fkInk.light);
  });
  return s;
}
// Stainless steel stake, 400 mm long, lying along x with its point to the left. A coloured collar names its lead.
function fkRod(){
  const s=new Solid();
  s.within(mat.turnZ(-Math.PI/2),g=>fkTurn(g,[[0,-.2000],[.0010,-.1994],[.0060,-.1660,.0060],[.0060,.1850],[.0100,.1850,.0010],[.0100,.2000,.0018],[0,.2000]],fkInk.steel,20));
  // Clamp stud for the lead.
  fkOn(s,.1740,.0040,0,g=>{fkTurn(g,[[.0060,0],[.0060,.0040,.0005],[.0022,.0040],[.0022,.0100]],fkInk.dull);fkOn(g,0,.0058,0,q=>fkKnurl(q,.0056,.0006,12,.0048,.0006,fkInk.steel));fkTurn(g,[[.0022,.0104],[.0022,.0118,.0004],[0,.0118]],fkInk.dull);});
  return s;
}
function fkCollar(ink){
  const s=new Solid();
  s.within(mat.turnZ(-Math.PI/2),g=>fkTurn(g,[[.0060,.1330],[.0074,.1330,.0010],[.0074,.1640,.0010],[.0060,.1640]],ink,16));
  return s;
}
const fkRodZ=i=>(i-1.5)*.0340,fkRodY=.0135;
function fkRack(){
  const s=new Solid();
  for(const x of [-.1120,.0980])fkOn(s,x,0,0,g=>{
    fkBlock(g,.0220,.1500,.0070,.0016,fkInk.rubber,.0040);
    for(let i=0;i<5;i++)fkOn(g,0,.0060,(i-2)*.0340,q=>fkBlock(q,.0200,i%4?.0195:.0110,.0095,.0012,fkInk.rubber,.0020));
  });
  return s;
}
// One cable reel. Its axle runs along z, 105 mm above the ground.
function fkReel(){
  const s=new Solid(),axle=.1050,pitch=.0050,tall=.0225,wide=.0600,coil=[];
  for(let i=0;i<5;i++)coil.push([.0360+i*pitch,-tall-.0008],[.0373+i*pitch,-tall-.0036],[.0397+i*pitch,-tall-.0036]);
  for(let i=0;i<10;i++)coil.push([wide-.0004,-tall+(i-.5)*pitch],[wide+.0024,-tall+(i-.24)*pitch],[wide+.0024,-tall+(i+.24)*pitch]);
  coil.push(...coil.slice(0,15).map(([x,y])=>[x,-y]).reverse());
  s.within(mat.chain(mat.move(0,axle,0),mat.turnX(Math.PI/2)),g=>{
    fkRibs(g,coil,fkInk.coil,40);
    fkTurn(g,[[.0360,-.0270],[.0360,.0270]],fkInk.dark);
    for(const y of [-.0300,.0300])fkOn(g,0,y,0,q=>{
      fkTurn(q,[[.0690,0],[.0690,-.0026],[.0825,-.0026,.0024],[.0825,.0026,.0024],[.0690,.0026,.0010],[.0690,0]],fkInk.shell);
      fkTurn(q,[[.0100,-.0026],[.0310,-.0026,.0010],[.0310,.0026,.0010],[.0100,.0026]],fkInk.shell);
      for(let i=0;i<6;i++)q.within(mat.chain(mat.turnY(i*Math.PI/3+Math.PI/6),mat.move(.0500,-.0020,0)),t=>{fkBlock(t,.0420,.0125,.0040,.0010,fkInk.shell,.0008);fkPlate(t,.0420,.0125,.0008,0,0,false,fkInk.shell);});
    });
    fkTurn(g,[[0,-.0580],[.0050,-.0580,.0008],[.0050,.0640,.0008],[0,.0640]],fkInk.steel);
    for(const y of [-.0540,.0420])fkOn(g,0,y,0,q=>fkTurn(q,[[.0050,0],[.0125,0,.0015],[.0125,.0120,.0015],[.0050,.0120]],fkInk.boot));
    // Crank.
    g.within(mat.turnY(.62),q=>{
      fkOn(q,.0240,.0570,0,t=>{fkBlock(t,.0660,.0150,.0045,.0010,fkInk.steel,.0074);fkPlate(t,.0660,.0150,.0074,0,0,false,fkInk.steel);});
      fkOn(q,.0490,.0610,0,t=>fkTurn(t,[[.0034,0],[.0034,.0030],[.0076,.0030,.0014],[.0068,.0150,.0100],[.0082,.0270,.0040],[0,.0280]],fkInk.boot));
    });
  });
  const bar=(points,bend)=>{
    const path=[points[0]];
    for(let i=1;i<points.length-1;i++){
      const p=points[i],toward=q=>{const d=q.map((v,k)=>v-p[k]),n=Math.hypot(...d);return p.map((v,k)=>v+d[k]/n*bend);},a=toward(points[i-1]),b=toward(points[i+1]);
      for(let j=0;j<=6;j++){const t=j/6;path.push(p.map((v,k)=>(1-t)**2*a[k]+2*t*(1-t)*v+t*t*b[k]));}
    }
    s.tube([...path,points.at(-1)],.0042,fkInk.steel,10);
  };
  for(const x of [-.0640,.0640]){
    bar([[0,axle,.0480],[x,.0062,.0480],[x,.0062,-.0480],[0,axle,-.0480]],.0110);
    for(const z of [-.0270,.0270])s.within(mat.chain(mat.move(x,.0062,z),mat.turnX(Math.PI/2)),g=>fkTurn(g,[[.0042,-.0080],[.0062,-.0080,.0012],[.0062,.0080,.0012],[.0042,.0080]],fkInk.rubber));
  }
  bar([[0,axle,.0480],[0,.2060,.0480],[0,.2060,-.0480],[0,axle,-.0480]],.0200);
  s.within(mat.chain(mat.move(0,.2060,0),mat.turnX(Math.PI/2)),g=>fkTurn(g,[[.0042,-.0270],[.0088,-.0270,.0024],[.0080,-.0090,.0300],[.0080,.0090,.0300],[.0088,.0270,.0024],[.0042,.0270]],fkInk.boot));
  return s;
}
// The two plugs of one reel, parked on its front flange. Their colours match two sockets and two stakes.
function fkParked(first,second){
  const s=new Solid();
  s.within(mat.chain(mat.move(0,.1050,.0326),mat.turnZ(Math.PI/6),mat.move(0,.0755,0)),g=>{
    g.within(mat.chain(mat.move(0,0,-.0004),mat.turnX(Math.PI/2)),q=>fkBlock(q,.0250,.0100,.0105,.0014,fkInk.dark,.0022));
    [[-.0060,first],[.0060,second]].forEach(([x,ink])=>{
      g.within(mat.chain(mat.move(x,-.0045,.0054),mat.turnX(Math.PI)),q=>{
        fkTurn(q,[[.0021,0],[.0021,.0030]],fkInk.gold);
        fkTurn(q,[[.0030,.0022],[.0045,.0022,.0008],[.0045,.0185,.0012],[.0033,.0200],[.0033,.0240,.0008],[.0014,.0240]],ink);
      });
      g.tube(curveThrough([[x,-.0275,.0054],[x*.98,-.0320,.0050],[x*.90,-.0375,.0010],[x*.80,-.0390,-.0060],[x*.76,-.0380,-.0110]],4),.0013,fkInk.cable,7);
    });
  });
  return s;
}

// --- Phone: screen and field sheet, never the sensor ---
function fkHandset(){
  const s=new Solid(),{w,h}=fkPhone,n=[0,1,0],a=(w-.0065)/2,b=(h-.0065)/2,y=.00815;
  fkPlate(s,w,h,.0118,-.0022,0,false,fkInk.dull);
  fkWrap(s,w,h,.0118,[[-.0022,0],[0,0,.0021],[0,.0078,.0018],[-.0024,.0078]],fkInk.alloy);
  fkOn(s,0,.0070,0,g=>{fkWrap(g,w-.0022,h-.0022,.0107,[[0,0],[0,.0010,.0004],[-.0008,.0010]],fkInk.glass);fkPlate(g,w-.0022,h-.0022,.0107,-.0008,.0010,true,fkInk.glass);});
  // Camera on the back.
  s.within(mat.chain(mat.move(.0165,.0002,-.0530),mat.turnX(Math.PI)),g=>{
    fkBlock(g,.0260,.0300,.0018,.0007,fkInk.alloy,.0070);
    for(const [x,z] of [[-.0050,-.0062],[-.0050,.0062],[.0062,0]])fkOn(g,x,.0016,z,q=>{fkTurn(q,[[.0048,0],[.0048,.0014],[.0038,.0014]],fkInk.dull);fkTurn(q,[[.0038,.0014],[0,.0014]],fkInk.glass);});
  });
  // The display carries its texture position in the colour channel, like the older recorder's phone.
  const ring=fkRim(2*a,2*b,.0085,0),ink=([x,z])=>[(x+a)/(2*a),(z+b)/(2*b),0,.2,0,2];
  ring.forEach((p,i)=>{const q=ring[(i+1)%ring.length];for(const v of [[0,0],q,p])s.vertex([v[0],y,v[1]],n,ink(v));});
  for(const [x,z,long] of [[1,-.0220,.0130],[-1,-.0290,.0095],[-1,-.0165,.0095]])s.within(mat.chain(mat.move(x*w/2-x*.0002,.0040,z),mat.turnZ(-x*Math.PI/2)),g=>fkBlock(g,.0024,long,.0010,.0004,fkInk.alloy,.0011));
  return s;
}
function fkStand(){
  const s=new Solid();
  fkBlock(s,.0620,.0560,.0060,.0018,fkInk.boot,.0090);
  // The phone stands on the base, behind this lip, and leans on the support.
  fkOn(s,0,.0040,.0228,g=>fkBlock(g,.0510,.0060,.0090,.0014,fkInk.boot,.0026));
  s.within(mat.chain(mat.move(0,.0030,.0107),mat.turnX(-.36)),g=>fkBlock(g,.0320,.0056,.0680,.0016,fkInk.boot,.0024));
  return s;
}
const fkPhoneTurn=.30,fkPhoneFrame=()=>mat.chain(mat.move(fkSpot.phone[0],0,fkSpot.phone[1]),mat.turnY(fkPhoneTurn));

// The field sheet on the phone, drawn on a 512 by 1126 page. It holds no reading, because nothing has been measured.
export const fieldSheetWords={title:'Field sheet',note:'Example. No readings.',site:'Site code',checks:['Level checked','North mark set','Photo taken','Wind noted'],point:'Point 1 of 3',start:'Start'};
export const fieldSheetMarks=[
  [28,196,456,128,22,'#eef0f4'],[56,268,210,16,8,'#c3c9d3'],
  ...[0,1,2].map(i=>[40,372+i*92,48,48,12,'#2e3ae8']),[40,648,48,48,12,'#c3c9d3'],[44,652,40,40,9,'#ffffff'],
  [40,832,136,14,7,'#2e3ae8'],[188,832,136,14,7,'#dfe3ea'],[336,832,136,14,7,'#dfe3ea'],
  [40,922,432,116,30,'#2e3ae8']
];
export function drawFieldSheet(canvas,words=fieldSheetWords,rtl=false){
  const c=canvas.getContext('2d'),edge=rtl?472:40,after=rtl?404:108;
  c.save();c.setTransform(canvas.width/512,0,0,canvas.height/1126,0,0);
  c.fillStyle='#ffffff';c.fillRect(0,0,512,1126);
  for(const [x,y,w,h,r,color] of fieldSheetMarks){c.fillStyle=color;c.beginPath();c.roundRect(rtl?512-x-w:x,y,w,h,r);c.fill();}
  c.strokeStyle='#ffffff';c.lineWidth=6;c.lineCap=c.lineJoin='round';
  for(let i=0;i<3;i++){const x=rtl?424:40,y=372+i*92;c.beginPath();c.moveTo(x+13,y+25);c.lineTo(x+21,y+33);c.lineTo(x+36,y+16);c.stroke();}
  c.direction=rtl?'rtl':'ltr';c.textAlign='start';c.textBaseline='alphabetic';
  const text=(value,x,y,size,weight,color)=>{if(!value)return;c.font=`${weight} ${size}px Geist,Arial,sans-serif`;c.fillStyle=color;c.fillText(value,x,y);};
  text(words.title,edge,108,54,600,'#171818');text(words.note,edge,156,28,500,'#6b7280');
  text(words.site,rtl?456:56,244,28,500,'#6b7280');
  (words.checks??[]).forEach((value,i)=>text(value,after,407+i*92,33,500,'#171818'));
  text(words.point,edge,804,30,500,'#6b7280');
  c.textAlign='center';text(words.start,256,994,42,600,'#ffffff');
  c.restore();
}

// Rise of each layer when the kit is opened.
export const fieldKitOpen={hubLid:.128,hubBoards:.054,batteryLid:.112,cells:.052,seismicLid:.106,elements:.050,receiverLid:.090,receiverBoard:.040};
// name, group, geometry, resting frame, rise when opened. Nothing moves sideways, because cables join the groups.
// Equal pieces share one Solid.
export function fieldKitParts(){
  const {hub,battery,seismic,receiver,reelA,reelB,rods}=fkSpot,o=fieldKitOpen,at=([x,z],y=0,u=0,v=0)=>mat.move(x+u,y,z+v);
  const board=name=>at(hub,fkDeck+.0070,...fkBoardsAt[name]),lidY=h=>h+fkGap,cable=(from,to,way)=>{const s=new Solid();fkCable(s,fkPorts[from],fkPorts[to],way);return s;};
  const [hx,hz]=hub,[bx,bz]=battery,[sx,sz]=seismic,[rx,rz]=receiver,reel=fkReel(),phone=fkPhoneFrame(),plug=new Solid(),cell=fkCell(),foot=fkFoot(),element=fkElement(),rod=fkRod();
  fkPlug(plug,mat.id());
  const list=[
    ['hub case','hub',fkHubCase(),at(hub)],
    ['hub tray','hub',fkService(),at(hub,fkDeck),o.hubBoards],
    ['hub computer','hub',fkPi(),board('pi'),o.hubBoards],
    ['hub sampler','hub',fkSampler(),board('sampler'),o.hubBoards],
    ['hub GPS receiver','hub',fkGps(),board('gps'),o.hubBoards],
    ['hub supply','hub',fkSupply(),board('supply'),o.hubBoards],
    ['hub wiring','hub',fkWires(),at(hub,fkDeck+.0070),o.hubBoards],
    ['hub lid','hub',fkHubLid(),at(hub,lidY(fkHub.h)),o.hubLid],
    ['hub GPS antenna','hub',fkAntenna(),at(hub,lidY(fkHub.h)+fkLidTop,-.0360,-.0140),o.hubLid],
    ['battery case','battery',fkPackCase(),at(battery)],
    ['battery frame','battery',fkPackFrame(),at(battery,.0108),o.cells],
    ...[0,1,2,3].map(i=>['battery cell '+(i+1),'battery',cell,mat.mul(at(battery,.0108),fkCellFrame(i)),o.cells]),
    ['battery lid','battery',fkPackLid(),at(battery,lidY(fkPack.h)),o.batteryLid],
    ['battery cable','battery',cable('hubPower','pack',[[hx-.0610,.0230,hz+.128],[hx-.0720,.0070,hz+.160],[hx-.1050,.0026,hz+.180],[bx+.1000,.0026,bz+.206],[bx+.0560,.0070,bz+.172],[bx+.0410,.0230,bz+.116]]),mat.id()],
    ['seismic case','seismic',fkDrum(),at(seismic)],
    ...fkLugs.map((a,i)=>['levelling foot '+(i+1),'seismic',foot,mat.mul(at(seismic),fkFootFrame(a))]),
    ['element plate','seismic',fkElementPlate(),at(seismic,.0205),o.elements],
    ...['east','north','vertical'].map(way=>[`geophone element, ${way}`,'seismic',element,mat.mul(at(seismic,.0205),fkElementFrame[way]),o.elements]),
    ['seismic lid','seismic',fkDrumLid(),at(seismic,lidY(.0600)),o.seismicLid],
    ['seismic cable','seismic',cable('hubSeismic','seismic',[[hx-.0200,.0230,hz+.130],[hx-.0230,.0060,hz+.170],[hx-.0480,.0026,hz+.214],[hx-.1000,.0026,sz-.0090],[sx+.1560,.0100,sz+.0010],[sx+.1300,.0290,sz+.0010]]),mat.id()],
    ['receiver case','receiver',fkReceiverCase(),at(receiver)],
    ['receiver sockets','receiver',fkPosts(),at(receiver,fkReceiver.step+.0010,0,.0560)],
    ['receiver board','receiver',fkReceiverBoard(),at(receiver,.0165,0,fkReceiver.shift),o.receiverBoard],
    ['receiver lid','receiver',fkReceiverLid(),at(receiver,lidY(fkReceiver.h),0,fkReceiver.shift),o.receiverLid],
    ['receiver cable','receiver',cable('hubReceiver','receiver',[[hx+.0210,.0230,hz+.130],[hx+.0300,.0060,hz+.162],[hx+.0660,.0026,hz+.176],[rx-.2080,.0040,rz-.0200],[rx-.1700,.0200,rz-.0350]]),mat.id()],
    ['cable reel 1','receiver',reel,at(reelA)],['cable reel 2','receiver',reel,at(reelB)],
    ['reel 1 plugs','receiver',fkParked(fkLeads[0],fkLeads[1]),at(reelA)],['reel 2 plugs','receiver',fkParked(fkLeads[2],fkLeads[3]),at(reelB)],
    ['electrode rack','receiver',fkRack(),at(rods)],
    ...fkLeads.flatMap((ink,i)=>[['electrode '+(i+1),rod],[`electrode ${i+1} collar`,fkCollar(ink)]].map(([name,solid])=>[name,'receiver',solid,at(rods,fkRodY,0,fkRodZ(i))])),
    ...[['hub plug, power','battery','hubPower'],['battery plug','battery','pack'],['hub plug, module 1','seismic','hubSeismic'],['seismic plug','seismic','seismic'],['hub plug, module 2','receiver','hubReceiver'],['receiver plug','receiver','receiver']].map(([name,group,port])=>[name,group,plug,fkPort(port)]),
    ['phone stand','phone',fkStand(),phone],
    ['phone','phone',fkHandset(),mat.chain(phone,mat.move(0,.0053,.0128),mat.turnX(Math.PI/2-.36),mat.move(0,0,-fkPhone.h/2))]
  ];
  return list.map(([name,group,solid,frame,lift=0])=>({name,group,solid,frame,lift,apart:0}));
}
// Label points on the closed kit, and how far each one rises when it is opened.
export const fieldKitAnchors={
  hub:[fkSpot.hub[0]+.030,.0682,fkSpot.hub[1]-.010],pi:[fkSpot.hub[0]-.040,.0260,fkSpot.hub[1]-.022],sampler:[fkSpot.hub[0]-.044,.0240,fkSpot.hub[1]+.025],
  gps:[fkSpot.hub[0]-.036,.0820,fkSpot.hub[1]-.014],battery:[fkSpot.battery[0],.0702,fkSpot.battery[1]-.020],
  seismic:[fkSpot.seismic[0],.0790,fkSpot.seismic[1]],elements:[fkSpot.seismic[0]+.004,.0500,fkSpot.seismic[1]+.032],
  receiver:[fkSpot.receiver[0],.0842,fkSpot.receiver[1]-.025],electrodes:[fkSpot.rods[0],.0190,fkSpot.rods[1]+.051],phone:[fkSpot.phone[0],.1461,fkSpot.phone[1]-.040]
};
export const fieldKitRise={hub:fieldKitOpen.hubLid,pi:fieldKitOpen.hubBoards,sampler:fieldKitOpen.hubBoards,gps:fieldKitOpen.hubLid,battery:fieldKitOpen.batteryLid,seismic:fieldKitOpen.seismicLid,elements:fieldKitOpen.elements,receiver:fieldKitOpen.receiverLid,electrodes:0,phone:0};
// Outer size of the closed kit as laid out, in metres.
export const fieldKitSize={width:.959,depth:.555,height:.215};
