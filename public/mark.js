// The mark is one line at rest and the same line under pressure. Level 1 is the printed logo, 0 is flat.
const crestAt=k=>`M3 15H5C14.5 15 16.02 ${15-13*k} 24 ${15-13*k}S33.5 15 43 15H45V21H43C31.98 21 31.03 ${21-9.4*k} 24 ${21-9.4*k}S16.02 21 5 21H3Z`;
const middleAt=k=>`M3 27H5C14.5 27 16.02 ${27-8.4*k} 24 ${27-8.4*k}S33.5 27 43 27H45V33H43C32.36 33 31.22 ${33-6*k} 24 ${33-6*k}S15.64 33 5 33H3Z`;
let markLevel=1,markFrame=0;
export function setMark(target){
  const paths=document.querySelectorAll('.brand path');
  if(paths.length<2)return;
  cancelAnimationFrame(markFrame);
  const from=markLevel,still=matchMedia('(prefers-reduced-motion: reduce)').matches;let begin;
  const draw=now=>{
    begin??=now;
    const t=still?1:Math.min(1,(now-begin)/700),eased=1-(1-t)**4;
    markLevel=from+(target-from)*eased;
    // Center the visible waves as the crest rises from y=15 to y=2.
    paths[0].ownerSVGElement.viewBox.baseVal.y=6-6.5*markLevel;
    paths[0].setAttribute('d',crestAt(markLevel));paths[1].setAttribute('d',middleAt(Math.min(1,markLevel)));
    if(t<1)markFrame=requestAnimationFrame(draw);
  };
  markFrame=requestAnimationFrame(draw);
}
