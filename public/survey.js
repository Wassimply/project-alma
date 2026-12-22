// Planning model for a walking survey above a buried irrigation line.
// Every number here is an assumption, in dB above a quiet background. Nothing was measured in soil.
export const surveyDefaults={
  depth:.45,        // m, pipe axis below the surface
  frequency:80,     // Hz, stands in for one low band
  soilSpeed:180,    // m/s
  quality:8,        // dimensionless, sets absorption
  leak:15,          // dB at 1 m, whenever the line is under pressure
  fitting:14,       // dB at 1 m, turbulence at a sound fitting, only while water flows
  flow:3,           // dB along the whole line while water flows
  pump:15,          // dB at the manifold, reaching the probe in every valve state
  pumpLoss:4.5,     // dB lost per metre from the manifold
  placement:4,      // dB, spread from planting the spike again
  repeat:1.5,       // dB, spread between captures without touching the probe
  threshold:7       // dB above the median station of the same line
};

const surveyPower=db=>10**(db/10);
export const surveyMedian=list=>{
  const s=[...list].sort((a,b)=>a-b),m=s.length>>1;
  return s.length%2?s[m]:(s[m-1]+s[m])/2;
};
export function seededRandom(seed){
  let a=seed>>>0;
  const uniform=()=>{
    a=a+0x6D2B79F5>>>0;
    let t=Math.imul(a^a>>>15,1|a);
    t=t+Math.imul(t^t>>>7,61|t)^t;
    return ((t^t>>>14)>>>0)/4294967296;
  };
  const normal=()=>Math.sqrt(-2*Math.log(1-uniform()))*Math.cos(2*Math.PI*uniform());
  return {uniform,normal};
}
function buriedSource(db,x,at,p){
  const r=Math.hypot(x-at,p.depth);
  const absorbed=8.686*Math.PI*p.frequency*r/(p.quality*p.soilSpeed);
  return surveyPower(db-20*Math.log10(r)-absorbed);
}
// flow: irrigating. hold: inlet open, outlets shut, full pressure. rest: inlet shut, pressure released.
export const lineStates=['flow','hold','rest'];
export function stationLevel(x,state,line,options={}){
  if(!lineStates.includes(state))throw Error('Unknown line state');
  const p={...surveyDefaults,...options};
  let power=1+surveyPower(p.pump-p.pumpLoss*x);
  if(state!=='rest'&&line.leakAt!=null)power+=buriedSource(p.leak,x,line.leakAt,p);
  if(state==='flow'){
    power+=surveyPower(p.flow);
    if(line.fittingAt!=null)power+=buriedSource(p.fitting,x,line.fittingAt,p);
  }
  return 10*Math.log10(power);
}
export function walkLine(line,stations,options={},random=seededRandom(1)){
  const p={...surveyDefaults,...options};
  return stations.map(x=>{
    const row={x},planted=p.placement*random.normal();   // shared by every capture at one station
    for(const state of lineStates)row[state]=stationLevel(x,state,line,p)+planted+p.repeat*random.normal();
    row.irrigating=row.flow-row.rest;
    row.change=row.hold-row.rest;
    return row;
  });
}
// Score each station against others on the same line. One flag per line at most.
// local: compare with stations 1.5 to 6 m away, which removes a smooth pump gradient.
export function readLine(rows,key,threshold=surveyDefaults.threshold,local=false){
  const scores=rows.map(r=>{
    const near=local?rows.filter(q=>Math.abs(q.x-r.x)>=1.5&&Math.abs(q.x-r.x)<=6):rows;
    return r[key]-surveyMedian(near.map(q=>q[key]));
  });
  const best=scores.indexOf(Math.max(...scores));
  return {scores,best,score:scores[best],flagged:scores[best]>threshold};
}
