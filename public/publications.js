// The PDF catalogue is shared by the research page, paper library and static build.
// Document identifiers are stable. Notebook numbers and study numbers are independent.
import {groundCopy} from './groundcopy.js';

const pubBase = 'https://wassimply.github.io/project-alma/';
const pubRows = [
  // file stem, group, pages, original title, format, signed author, optional HTML brief
  ['study-11',1,6,'Which groundwater survey sites were drilled in Ethiopia?',0],
  ['study-10',1,6,'Can electrical surveys help rank borehole flow?',0],
  ['study-09',1,6,'Choosing where to look for groundwater in MENA and Africa',0],
  ['study-08',1,5,'How multimodal AI reads ground vibrations',0],
  ['study-06',1,2,'Does the method hold up in dry country?',1],
  ['study-05',1,1,'Can the shape of the land help us rank wells?',1],
  ['study-04',1,1,'Can we rank flow at 50 unseen wells?',1],
  ['study-03',1,1,'How long should we record ground motion?',1],
  ['study-02',1,1,'Does the signal travel across aquifers?',1],
  ['study-01',1,1,'Can ground motion improve an estimate of well flow?',1],
  ['ALMA-prospectivity',2,10,'Groundwater Prospectivity Mapping with SI and Earth Observation',0,true,'groundwater-prospectivity'],
  ['ALMA-groundwater',2,7,'Where the Wells Already Are: A Position-Only Baseline and the Strength of Planned Tests for Groundwater Mapping',0,true],
  ['ALMA-groundwater-proposal',2,6,'Do satellites, geology, ground sensing and AI, combined, identify promising groundwater better than existing methods? A stepwise test on real boreholes, including the failures.',2,true],
  ['tunisia-field',3,1,'A field test for usable groundwater in Tunisia',3],
  ['ALMA-paper',4,5,'Let Each Pipe Be Its Own Control: Layout Shift in Acoustic Leak Detection and a Pressure–Rest Survey for Buried Irrigation Lines',4,true],
  ['ALMA-evaluation',4,5,'Testing irrigation reasoning across records, charts and sound',5],
  ['ALMA-proposal',4,6,'Let each pipe be its own control',2],
  ['ALMA-trial',4,3,'Measuring irrigation savings while preserving tomato yield',3],
];
export const publications = pubRows.map(([id,group,pages,title,kind,signed,brief])=>{
  const study = id.startsWith('study-') ? id.slice(6) : '';
  const slug = brief || (study || id === 'tunisia-field' ? id : '');
  const author = signed ? 'Wassim Zoghlami' : 'Project ALMA';
  return {id,group,pages,title,kind,author,study,pdf:pubBase+id+'.pdf',html:slug ? pubBase+slug+'.html' : ''};
});
export function paperBib(p) {
  const author = p.author === 'Wassim Zoghlami' ? 'Zoghlami, Wassim' : '{Project ALMA}';
  return `@misc{alma2026${p.id.replace(/^ALMA-|-/g,'')},
  author = {${author}},
  title = {{${p.title}}},
  year = {2026},
  month = dec,
  url = {${p.pdf}}
}`;
}

const publicationText=[
  {
    nav:['Overview','Papers','Notebooks'], label:'Research navigation',
    groups:['All','Studies','Foundations','Field protocol','ALMA Flow'],
    formats:['Working paper','Research brief','Proposal','Field protocol','Preprint','Technical report'],
    recent:'Recent papers', collection:'All publications', list:'Search by title, country or topic',
    sub:'Browse the complete collection. Papers are in English. Each entry includes a PDF and a BibTeX citation.',
    read:'Read study',cite:'Cite',noResults:'No papers match. Try another term or select all categories.',reset:'Show all papers',
    partner:'Independent validation', partnerTitle:'Can your archive help test a survey method?',
    partnerAction:'Partner with ALMA', partnerNote:'We welcome records linking dated survey recommendations to drilling attempts, including dry holes. Start by describing the records. Keep well locations private.',
    archive:'Earlier results and methods',notes:'Study 07 is a development pilot. Its results are outside this published series.',
    highlights:['Seven of 14 drilling records match planned sites within 50 metres. Two more match if they share the same map datum.','In Ghana, a simple electrical rule ranked higher-flow wells correctly in 84.9% of comparisons, averaged across two districts.','In Tunisia, 12 of the 16 deepest wells met a conductivity screen. Two had no reading.'],
    titles:[publications[0].title,'Can electrical surveys help rank borehole flow?', 'Choosing where to look for groundwater in MENA and Africa'],
    scope:['Ethiopia','Ghana, Kenya and Iraq','MENA and Africa','Madagascar and the US','South Australia','New York','New York','Tunisia and New York','New York','New York'],
    related:'Related studies', openStudy:'Study 11 · Ethiopia', tunisia:'Tunisia',
    earthIntro:'Our map tests span New York, South Australia and Kenya. Terrain helped in some areas. In Turkana, adding rainfall, drainage, faults and rock type selected fewer sites with reported yield.',
    senseIntro:'ALMA compares ground vibrations and electrical surveys with drilling records. In Ethiopia we traced the path from an expert’s recommendation to the drilling report.',
  },
  {
    nav:['Synthèse','Articles','Notebooks'], label:'Navigation de la recherche',
    groups:['Tous','Études','Fondements','Protocole','ALMA Flow'],
    formats:['Document de travail','Note de recherche','Proposition','Protocole de terrain','Prépublication','Rapport technique'],
    recent:'Articles récents',collection:'Toutes les publications',list:'Rechercher par titre, pays ou sujet',
    sub:'Les documents sont en anglais. Chaque référence comprend le PDF et une citation BibTeX.',
    read:'Lire l’étude',cite:'Citer',noResults:'Aucun document trouvé. Essayez un autre terme ou affichez toutes les catégories.',reset:'Tout afficher',
    partner:'Validation indépendante', partnerTitle:'Vos archives peuvent-elles aider à évaluer une méthode de prospection ?',
    partnerAction:'Collaborer avec ALMA', partnerNote:'Nous recherchons des recommandations datées et les rapports de forage correspondants, y compris les forages secs. Décrivez les dossiers disponibles sans publier les coordonnées des puits.',
    archive:'Résultats antérieurs et méthodes',notes:'L’étude 07 reste une étude pilote interne, en dehors de la série publiée.',
    highlights:['Sept des 14 forages correspondent à un site prévu à 50 mètres près. Deux autres correspondances dépendent du référentiel géodésique.','Au Ghana, un critère électrique a classé correctement les débits dans 84,9 % des comparaisons en moyenne sur deux districts.','En Tunisie, 12 des 16 puits les plus profonds respectaient un seuil de conductivité. Deux mesures manquaient.'],
    titles:['En Éthiopie, quels sites de prospection ont fait l’objet d’un forage ?','Les sondages électriques permettent-ils de classer les débits ?','Où chercher de l’eau souterraine dans la région MENA et en Afrique ?'],
    scope:['Éthiopie','Ghana, Kenya et Irak','Région MENA et Afrique','Madagascar et États-Unis','Australie-Méridionale','New York','New York','Tunisie et New York','New York','New York'],
    related:'Études associées', openStudy:'Étude 11 · Éthiopie', tunisia:'Tunisie',
    earthIntro:'Nos tests couvrent New York, l’Australie-Méridionale et le Kenya. Au Turkana, le relief seul a sélectionné plus de sites avec débit déclaré que la carte enrichie.',
    senseIntro:'ALMA compare les vibrations du sol et les sondages électriques aux données de forage. En Éthiopie, nous avons suivi les décisions depuis la recommandation des experts jusqu’au rapport de forage.',
  },
  {
    nav:['نظرة عامة','الأوراق','دفاتر التحليل'],label:'تصفّح الأبحاث',
    groups:['الكل','الدراسات','الأسس','البروتوكول','ALMA Flow'],
    formats:['ورقة عمل','موجز بحثي','مقترح','بروتوكول ميداني','نسخة أولية','تقرير تقني'],
    recent:'أحدث الأوراق',collection:'جميع المنشورات',list:'ابحث بالعنوان أو البلد أو الموضوع',
    sub:'المنشورات باللغة الإنجليزية. يتوفر لكل منها ملف PDF ومرجع بصيغة BibTeX.',
    read:'اقرأ الدراسة',cite:'اقتباس',noResults:'لا توجد نتائج مطابقة. جرّب عبارة أخرى أو اعرض كل الفئات.',reset:'عرض الكل',
    partner:'تحقّق مستقلّ', partnerTitle:'هل يمكن لأرشيفكم أن يساعد في تقييم طرق التنقيب؟',
    partnerAction:'تعاونوا مع ألما', partnerNote:'نبحث عن توصيات مؤرّخة وتقارير الحفر المرتبطة بها، بما فيها الآبار الجافة. ابدؤوا بوصف السجلات المتاحة من دون نشر إحداثيات الآبار.',
    archive:'نتائج سابقة ومنهجية البحث',notes:'الدراسة 07 تجربة داخلية قيد التطوير وخارج سلسلة المنشورات الحالية.',
    highlights:['تطابقت 7 مواقع حفر من أصل 14 مع المواقع المقترحة ضمن مسافة 50 مترًا. ويتوقف تطابق موقعين آخرين على تأكيد المرجع الجغرافي.','في غانا، رتّب معيار كهربائي بسيط الآبار حسب التدفّق بشكل صحيح في 84.9٪ من المقارنات في المتوسط عبر منطقتين.','في تونس، استوفت 12 بئرًا من أعمق 16 بئرًا معيار التوصيل الكهربائي، وغابت القياسات عن بئرين.'],
    titles:['في أيّ من مواقع التنقيب عن المياه الجوفية في إثيوبيا حُفرت آبار؟','هل يساعد السبر الكهربائي في ترتيب الآبار حسب التدفّق؟','أين نبحث عن المياه الجوفية في الشرق الأوسط وأفريقيا؟'],
    scope:['إثيوبيا','غانا وكينيا والعراق','الشرق الأوسط وأفريقيا','مدغشقر والولايات المتحدة','جنوب أستراليا','نيويورك','نيويورك','تونس ونيويورك','نيويورك','نيويورك'],
    related:'دراسات مرتبطة', openStudy:'الدراسة 11 · إثيوبيا', tunisia:'تونس',
    earthIntro:'تشمل اختباراتنا نيويورك وجنوب أستراليا وكينيا. في توركانا، اختارت خريطة التضاريس وحدها مواقع أكثر ذات تدفّق مسجّل مقارنة بالخريطة الموسّعة.',
    senseIntro:'يقارن مشروع ألما اهتزازات الأرض وقياسات السبر الكهربائي بسجلات الحفر. وفي إثيوبيا تتبّعنا القرارات من توصيات الخبراء إلى تقارير الحفر.',
  },
];

export const pubText = w => publicationText[groundCopy.indexOf(w)] ?? publicationText[0];
export const recentStudies = publications.filter(p=>p.study).slice(0,3);
export function researchNav(w,x,current) {
  const t=pubText(w);
  return `<nav class="research-nav" aria-label="${t.label}"><div>${['research','papers','notebooks'].map((key,i)=>
    `<a href="#${key}" ${key===current?'aria-current="page"':''}>${t.nav[i]}${i===1?`<bdi>${publications.length}</bdi>`:''}</a>`).join('')}</div>
    <a class="plan-nav" href="${recentStudies[0].html}">${t.openStudy}${x.icon('out',14)}</a></nav>`;
}
export function partnerFeature(w,x) {
  const t=pubText(w);
  return `<section class="study-plan"><div><small>${t.partner}</small><h2>${t.partnerTitle}</h2><p>${t.partnerNote}</p></div><a class="secondary" href="#contribute">${t.partnerAction}${x.icon('arrow',17)}</a></section>`;
}
export function recentPapers(w,x) {
  const t=pubText(w);
  return `<section class="recent-papers" aria-labelledby="latest-papers"><div class="recent-title"><h2 id="latest-papers">${t.recent}</h2><a href="#papers">${t.collection}${x.icon('arrow',14)}</a></div>
  <div class="paper-grid">${recentStudies.map((p,i)=>`<article>
    <a href="${p.pdf}" target="_blank" rel="noopener" class="journal-cover" aria-label="PDF · ${p.title}"><img width="580" height="820" alt="" src="${x.art.paperCovers?.[p.study]??'cover-'+p.study+'.jpg'}"></a>
    <div><small><bdi>${p.study}</bdi> / ${t.scope[i]}</small>
    <h3><a href="${p.html}">${t.titles[i]}</a></h3><p>${t.highlights[i]}</p></div>
    <div class="paper-actions"><a href="${p.html}">${t.read}${x.icon('arrow',15)}</a><a href="${p.pdf}" target="_blank" rel="noopener" aria-label="PDF · ${p.title}">PDF ${x.icon('out',14)}</a></div>
  </article>`).join('')}</div></section>`;
}
export function relatedPapers(w,x,ids) {
  const t=pubText(w);
  return `<section class="pub-related"><h2>${t.related}</h2><div>${ids.map(id=>{
    const p=publications.find(v=>v.study===id);
    return `<a href="${p.html}" dir="ltr" lang="en"><bdi>${id}</bdi><span>${p.title}</span>${x.icon('out',15)}</a>`;
  }).join('')}</div></section>`;
}

// Metadata, including alternate spellings and countries, participates in the search.
const pubKeywords = [
  'Ethiopia Éthiopie إثيوبيا GW4E drilling records boreholes site selection expert recommendations geophysics electrical VES forage sites hydrogéologie حفر الآبار السبر الكهربائي',
  'Ghana Kenya Iraq resistivity electrical VES flow hydraulic yield salinity conductivity Turkana Mosul Lodwar توركانا الموصل لودوار résistivité débit مقاومية التدفّق',
  'Tunisia Iraq South Africa Malawi Madagascar Tanzania Côte d’Ivoire salinity conductivity Oussja electrical Tunisie Tanzanie Irak Afrique du Sud ملوحة تونس تنزانيا',
  'Madagascar California New York acoustic seismic audio resonance salinity electrical vibrations séisme رنين',
  'Australia arid satellite geology drylands dry hole Australie géologie أستراليا',
  'USA terrain drainage geology elevation hydrology New York',
  'USA vibration New York yield seismic flow depth',
  'Tunisia Tunisie تونس New York recording seismic depth duration',
  'New York vibration acoustic seismic transfer audio',
  'USGS Tug Hill New York vibration seismic satellite geology AI',
  'New York satellite AI wells terrain map 05',
  'South Australia baseline spatial statistics',
  'groundwater proposal MENA Africa research methods',
  'Tunisia Tunisie تونس survey protocol groundwater',
  'leak detection acoustic pipe irrigation','irrigation evaluation pump','leak research proposal','irrigation field trial tomato'
];
export function publicationList(w,x){
  const t=pubText(w);
  return `<section class="pub-index" data-library aria-labelledby="publication-list">
  <div class="pub-heading"><h2 id="publication-list">${t.collection}</h2><label class="pub-search">
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.8"/><path d="m16 16 5 5"/></svg>
  <input type="search" autocomplete="off" placeholder="${t.list}" aria-label="${t.list}"></label></div>
  <div class="pub-tools"><div class="pub-filters" role="group" aria-label="${t.collection}">${t.groups.map((label,i)=>
    `<button type="button" data-category="${i}" aria-pressed="${i===0}">${label}</button>`).join('')}</div>
    <output dir="ltr" aria-live="polite">${publications.length} / ${publications.length}</output></div>
  <div class="publication-rows">${publications.map((p,i)=>{
    const label=p.study ? t.scope[i] : p.group===4?'ALMA Flow':p.id==='tunisia-field'?t.tunisia:'ALMA';
    return `<article class="pub-row" data-publication="${i}">
    <bdi class="doc-serial">${p.study||`<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M5 3h9l5 5v13H5zM14 3v6h5M8 13h8M8 17h6"/></svg>`}</bdi>
    <div><h3 lang="en" dir="ltr"><a href="${p.html||p.pdf}" ${p.html?'':'target="_blank" rel="noopener"'}>${p.title}</a></h3>
    <span>${t.formats[p.kind]} · ${label} · <bdi dir="ltr">${p.pages} p.</bdi></span></div>
    <div class="pub-actions"><a href="${p.pdf}" target="_blank" rel="noopener" aria-label="PDF · ${p.title}">PDF ${x.icon('out',14)}</a>
    <button type="button" data-bib="${i}" aria-label="${t.cite} · ${p.title}" title="BibTeX">${t.cite}</button></div></article>`;
  }).join('')}</div>
  <div class="pub-empty" hidden><p>${t.noResults}</p><button class="textLink" type="button">${t.reset}</button></div>
  <p class="pub-note">${t.notes}</p></section>`;
}

export function mountLibrary(root,cite) {
  const box=root.querySelector('[data-library]');
  if(!box)return;
  const input=box.querySelector('input'),empty=box.querySelector('.pub-empty');
  const buttons=[...box.querySelectorAll('[data-category]')];
  const clean=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const rows=[...box.querySelectorAll('[data-publication]')].map((row,i)=>{
    const p=publications[i];
    cite(row.querySelector('[data-bib]'),paperBib(p),p.id+'.bib');
    const words=clean([p.id,p.title,p.author,pubKeywords[i],row.textContent,p.study&&'Study '+Number(p.study),...publicationText.flatMap(t=>[t.scope[i],t.titles[i],t.formats[p.kind],t.groups[p.group]])].join(' '));
    return {row,words,group:p.group};
  });
  let active=0;
  function show(category){
    active=category;
    const query=clean(input.value);
    const tokens=query.split(' ');
    buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===active)));
    let count=0;
    for(const {row,words,group} of rows){
      row.hidden=Boolean((active&&group!==active)||(query.includes('alma flow')&&group!==4)||tokens.some(s=>!words.includes(s)));
      if(!row.hidden) count++;
    }
    empty.hidden=count!==0;
    box.querySelector('output').textContent=count+' / '+rows.length;
  }
  input.addEventListener('input',()=>show(active));
  buttons.forEach((b,i)=>b.onclick=()=>show(i));
  empty.querySelector('button').onclick=()=>{input.value='';show(0);input.focus();};
}
