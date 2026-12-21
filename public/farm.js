// Schematic only. The geometry below has no coordinates or satellite pixels.
const angle = -0.125;
const w = 1500, h = 880;
export const cells = ['A','B','C','D'].map((id,i) => {
  const x = i % 2 ? 264 : -264, y = i < 2 ? -151 : 151;
  const cx = w/2 + x*Math.cos(angle) - y*Math.sin(angle);
  const cy = h/2 + x*Math.sin(angle) + y*Math.cos(angle);
  return { id, x, y, left:cx/w*100, top:cy/h*100 };
});

export function paint(canvas) {
  const ctx = canvas.getContext('2d', {alpha:false});
  canvas.width=w; canvas.height=h;
  let seed=74;
  function rand() { seed = (Math.imul(seed,1664525)+1013904223)>>>0; return seed/4294967296; }
  const pick = arr => arr[Math.floor(rand()*arr.length)];
  const fill = (c,x,y,a,b) => {ctx.fillStyle=c;ctx.fillRect(x,y,a,b);};
  function dot(c,x,y,r) {
    ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fillStyle=c;ctx.fill();
  }
  function line(c, size, ...coords) {
    ctx.beginPath();ctx.moveTo(coords[0],coords[1]);
    for(let i=2;i<coords.length;i+=2) ctx.lineTo(coords[i],coords[i+1]);
    ctx.lineWidth=size;ctx.strokeStyle=c;ctx.stroke();
  }
  ctx.translate(w/2,h/2); ctx.rotate(angle);
  fill('#b19360',-900,-700,1800,1400);
  function field(x,y,a,b,base,stripe,spacing,tilt=0) {
    ctx.save();ctx.beginPath();ctx.rect(x,y,a,b);ctx.clip();
    fill(base,x,y,a,b);
    ctx.translate(x+a/2,y+b/2); ctx.rotate(tilt);
    const d=Math.hypot(a,b)/2;
    for(let k=-d;k<=d;k+=spacing){
      fill('#35271468',k-1,-d,spacing*.43,d*2);
      fill(stripe,k+1,-d,spacing*.62,d*2);
      fill('#f6ef993a',k+1,-d,1.6,d*2);
      for(let j=-d;j<d;j+=3+rand()*2){
        dot(pick(['#081d1045','#f5f7ac30','#3f360c25','#edf52214']),k+rand()*spacing*.85,j,rand()*spacing*.39);
      }
    }
    ctx.restore();
  }
  field(-830,-641,610,312,'#746239','#ccaa66',6,.11);
  field(-211,-630,477,309,'#695229','#967845',10,-.04);
  field(277,-665,630,342,'#989655','#616f37',6,.02);
  field(-924,339,583,301,'#b6995b','#81743d',5,.12);
  field(-331,335,676,260,'#8e9148','#6e7738',7,.05);
  field(355,340,487,311,'#896c3e','#b88b4f',10,-.18);
  field(-933,-296,320,612,'#727237','#8b9846',6,-.18);
  field(560,-298,400,384,'#9f7950','#b99659',5);
  field(559,98,394,211,'#746634','#84903c',10,-.05);
  // Central terrace, irrigation tracks and four equal blocks.
  fill('#746037',-548,-318,1096,629);
  for(const [cx,cy,length,breadth] of [[-540,-10,1080,20],[-10,-330,20,660],[-570,301,1140,28],[-570,-324,1140,22],[-560,-322,36,646],[525,-322,26,642]]){
    fill('#bea06a',cx,cy,length,breadth);
    for(let i=0;i<900;i++) fill('#58452528',cx+rand()*length,cy+rand()*breadth,3,3);
  }
  const colors=[['#52632c','#86a447'],['#96743c','#a49b47'],['#37542e','#679440'],['#876839','#8a903f']];
  cells.forEach(({x,y},i) => {
    field(x-254,y-141,508,282,...colors[i],8.3,0);
    for(let k=0;k<12;k++){
      const u=x+(rand()-.5)*430,v=y+(rand()-.5)*248;
      const g=ctx.createRadialGradient(u,v,5,u,v,72);
      g.addColorStop(0,pick(i%2?['#ecaf3859','#7246113d','#275a2652']:['#042e1f45','#cdd4333b','#3560204a']));
      g.addColorStop(1,'#84742500');fill(g,x-254,y-141,508,282);
    }
    for(let k=1;k<5;k++) fill('#49372155',x-255+k*99.6,y-141,3.4,282);
  });
  function tree(x,y,r) {
    dot('#28250fb0',x+r*.59,y+r*.73,r*1.15);dot('#374128',x,y,r);
    for(let i=0;i<11;i++){
      const a=rand()*6.28, b=r*rand()*.9;
      dot(pick(['#465525','#58682e','#4d642f','#697a3d','#78864a']),x+Math.cos(a)*b,y+Math.sin(a)*b,r*(.3+rand()*.39));
    }
    dot('#a2a95c90',x-r*.32,y-r*.42,r*.49);
  }
  for(let i=0;i<9;i++)for(let j=0;j<13;j++){
    tree(588+i*31+rand()*3,-289+j*29+rand()*3,7+rand()*4);
  }
  for(let i=0;i<31;i++)for(let j=0;j<6;j++){
    tree(-308+i*33+rand()*3,360+j*36+rand()*3,8+rand()*5);
  }
  const route=[-660,-620,-639,-362,-630,-308,-596,-107,-601,149,-660,364,-685,603];
  for(const [size,c] of [[94,'#856d44'],[78,'#c6aa7a'],[62,'#717747'],[47,'#394b3c'],[42,'#456c62'],[34,'#598078'],[29,'#537a72']])line(c,size,...route);
  for(let i=0;i<420;i++){
    const x=rand()*1480-760, y=rand()*900-470;
    if (i<218) tree(x, (i%2? -338:293)+rand()*12,rand()*10+3);
    else {
      const xx=y<-310?-635+(y+310)*.1:y<120?-602+Math.min(0,y+100)*.15:-602-(y-120)*.21;
      tree(xx+(i%2? -37:37)+rand()*16-8,y,rand()*13+4);
    }
  }
  for(let j=0;j<85;j++) tree(551+rand()*13,-300+rand()*608,rand()*9+3);
  for(const [x,y,a,b] of [[605,137,83,31],[608,194,43,80],[660,208,39,23],[-437,-436,125,44]]){
    fill('#3c331d98',x+6,y+9,a,b);fill('#e2d5ba',x,y,a,b);
    fill('#a8a194',x,y+b/2,a,b/2);
    line('#efe8dc',2,x,y+b/2,x+a,y+b/2);
  }
  const pixels=ctx.getImageData(0,0,w,h);
  for(let k=0;k<pixels.data.length;k+=4){
    const delta=(rand()+rand()-.96)*28;
    for(let c=0;c<3;c++) pixels.data[k+c]+=delta;
  }
  ctx.putImageData(pixels,0,0);
}
