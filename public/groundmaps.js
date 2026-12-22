import {land,channelAt} from './ground.js';
// What each survey from above, or a geologist's map, would show of the invented valley. Every value describes the surface.
// Pixel widths are in scene units. They are chosen to be visible, not to scale.
export const groundLayers={
  height:{pixel:.10,low:[236,240,253],high:[24,33,150]},
  green:{pixel:.055,low:[240,236,222],high:[30,112,52]},
  radar:{pixel:.075,low:[34,38,52],high:[240,242,248]},
  rock:{pixel:0}
};
export const rockColors={hard:'#7fa3d9',bedded:'#d9a86c',loose:'#f2e6b8'};
const mapSpan={left:-3,wide:6,back:-2,deep:2.7};
const speck=(i,j)=>{const s=Math.sin(i*53.3+j*97.1)*24634.6345;return s-Math.floor(s);};
const within=(v,a,b)=>Math.min(1,Math.max(0,(v-a)/(b-a)));
export function rockAt(x,z){
  const y=land(x,z);
  if(Math.abs(x-channelAt(z))<.30||y<.055)return 'loose';
  return x+.30+.25*z<0&&y>.30?'hard':'bedded';
}
function surfaceValue(kind,x,z,i,j){
  const y=land(x,z);
  if(kind==='height')return within(y,-.12,.92);
  if(kind==='green'){const d=Math.abs(x-channelAt(z));return within(.92*Math.exp(-((d-.30)**2)/.045)*(y<.25?1:.2)+.12*speck(i,j)-.02,0,.95);}
  const e=.03,slope=Math.hypot(land(x+e,z)-land(x-e,z),land(x,z+e)-land(x,z-e))/(2*e);          // rough or steep ground returns more radar
  return within(.16+.62*slope+.26*(speck(i,j)-.4)-(Math.abs(x-channelAt(z))<.22?.12:0),0,1);
}
export function paintGroundMap(sheet,kind){
  const g=sheet.getContext('2d'),W=sheet.width,H=sheet.height,layer=groundLayers[kind],sx=W/mapSpan.wide,sz=H/mapSpan.deep;
  g.clearRect(0,0,W,H);
  if(kind!=='rock'){
    const size=layer.pixel,nx=Math.ceil(mapSpan.wide/size),nz=Math.ceil(mapSpan.deep/size);
    for(let i=0;i<nx;i++)for(let j=0;j<nz;j++){
      const v=surfaceValue(kind,mapSpan.left+(i+.5)*size,mapSpan.back+(j+.5)*size,i,j);
      g.fillStyle=`rgb(${layer.low.map((a,k)=>Math.round(a+(layer.high[k]-a)*v))})`;
      g.fillRect(Math.floor(i*size*sx),Math.floor(j*size*sz),Math.ceil(size*sx)+1,Math.ceil(size*sz)+1);
    }
    return;
  }
  const step=5,cell=(x,y)=>rockAt(mapSpan.left+x/sx,mapSpan.back+y/sz);
  for(let x=0;x<W;x+=step)for(let y=0;y<H;y+=step){
    const kindHere=cell(x,y);g.fillStyle=rockColors[kindHere];g.fillRect(x,y,step,step);
    if(kindHere!==cell(x+step,y)||kindHere!==cell(x,y+step)){g.fillStyle='#20242c';g.fillRect(x,y,step,step);}
  }
  // One fault, followed across the surface and dashed where sand hides it.
  g.strokeStyle='#c0261f';g.lineWidth=9;g.lineCap='butt';
  for(let k=0;k<54;k++){
    const z=mapSpan.back+k/54*mapSpan.deep,x=q=>(-.30-.25*(q-.7)-mapSpan.left)*sx,hidden=land(-.30-.25*(z-.7),z)<.055;
    if(hidden&&k%4>1)continue;
    g.beginPath();g.moveTo(x(z),(z-mapSpan.back)*sz);g.lineTo(x(z+mapSpan.deep/54),(z+mapSpan.deep/54-mapSpan.back)*sz);g.stroke();
  }
}
