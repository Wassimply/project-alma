import {publications} from '../public/publications.js';
import {readFileSync, writeFileSync} from 'node:fs';
import {withAnalytics} from './analytics.js';
import {almaAuthor, prospectivityTitle} from '../public/groundpages.js';
import {groundCopy, projectRepo} from '../public/groundcopy.js';

const base='https://wassimply.github.io/project-alma/';
const write=(path,data)=>writeFileSync(new URL('../docs/'+path,import.meta.url),data);
const paper='groundwater-prospectivity.html';
const about=['about.html','about-fr.html','about-ar.html'];
const languages=['en','fr','ar'];
const people=[
  ['About Project ALMA','People','Founding researcher','Join the research','We welcome hydrogeologists, field teams and open-source contributors. Help us connect field observations in Tunisia with satellite data and test predictions against drilling records.','Contribute'],
  ['À propos du projet ALMA','Équipe','Chercheur fondateur','Participer à la recherche','Hydrogéologues, équipes de terrain et développeurs sont les bienvenus. Aidez-nous à relier les observations de terrain en Tunisie aux données satellites et à vérifier les prévisions à partir des résultats de forage.','Contribuer'],
  ['عن مشروع ألما','الفريق','الباحث المؤسس','شارك في البحث','ندعو خبراء المياه الجوفية والفرق الميدانية ومطوّري البرمجيات مفتوحة المصدر إلى ربط الملاحظات الميدانية في تونس ببيانات الأقمار الصناعية واختبار التوقعات باستخدام سجلات الحفر.','ساهم معنا']
];
const schema=data=>`<script type="application/ld+json">${JSON.stringify({'@context':'https://schema.org',...data})}</script>`;
function metadata(path,title,description,type='website'){
  return `<link rel="canonical" href="${base+path}">
<meta property="og:type" content="${type}">
<meta property="og:title" content="${title}">
<meta property="og:description" content="${description}">
<meta property="og:url" content="${base+path}">
<meta property="og:image" content="${base}valley.jpg">
<meta name="twitter:card" content="summary_large_image">`;
}
function publish(path,title,description,extra,content,i=0){
  const lang=languages[i];
  write(path,withAnalytics(`<!doctype html><html lang="${lang}" dir="${i===2?'rtl':'ltr'}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${title}</title><meta name="description" content="${description}">
${metadata(path,title,description,path===paper?'article':'website')}
${extra}<link rel="stylesheet" href="studies.css"><link rel="icon" href="mark.svg"><style>header{flex-wrap:wrap}main{padding-top:clamp(32px,5vw,64px)}.meta{margin-top:0}h1{overflow-wrap:anywhere}body[dir=rtl] .logo{margin-right:0;margin-left:auto}body[dir=rtl] :is(h1,h2,.lead){letter-spacing:normal;line-height:1.5}</style></head>
<body><header><a class="logo" href="./" dir="ltr"><img src="mark.svg" alt="">ALMA</a>
${!about.includes(path)?'<a href="./#research">Research</a><a href="./#papers">Papers</a>':about.map((a,j)=>`<a href="${a}" hreflang="${languages[j]}">${['English','Français','العربية'][j]}</a>`).join('')}</header>
<main>${content}</main><footer><a href="./">Project ALMA</a><a href="${projectRepo}">GitHub ↗</a></footer></body></html>`));
}
// The site plan and the repository share one source. Only headings, paragraphs and HTTPS links are used.
const escapePlan = value => value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
function buildResearchIndex() {
  const sources = publications.map(p=>`<section><h2>${p.study?'Study '+p.study:['','Study','Foundations','Field protocol','ALMA Flow'][p.group]}</h2><div>
    <a href="${p.html ? p.html.split('/').pop() : p.id+'.pdf'}">${escapePlan(p.title)}</a>
    <p>${p.author} · 2026 · <a href="${p.id}.pdf">PDF · ${p.pages} p.</a></p></div></section>`).join('');
  const schemaData={'@type':'ItemList',name:'Project ALMA publications',numberOfItems:publications.length,
    itemListElement:publications.map((p,i)=>({'@type':'ListItem',position:i+1,name:p.title,url:p.html||p.pdf}))};
  publish('publications.html','Project ALMA publications','Research papers, study briefs, proposals and field protocols for groundwater exploration and water security in MENA and Africa.',schema(schemaData),
    `<div class="meta">Research library / December 2026</div><h1>Project ALMA publications</h1>
    <p class="lead"><a href="./#papers">Search papers and export citations</a> · <a href="./#notebooks">Notebooks</a> · <a href="study-11.html">Study 11 plan</a></p>${sources}`);

  const plan=readFileSync(new URL('../research/study11/PLAN.md',import.meta.url),'utf8').trim();
  const [intro,...sections]=plan.split(/^## /m);
  const [title,deck]=intro.trim().split('\n\n');
  const body=sections.map(block=>{
    const [label,...paragraphs]=block.trim().split('\n\n');
    return `<section><h2>${escapePlan(label)}</h2><div>${paragraphs.map(p=>`<p>${escapePlan(p).replace(/\[([^\]]+)\]\((https:\/\/[^\s)]+)\)/g,'<a href="$2">$1</a>')}</p>`).join('')}</div></section>`;
  }).join('\n');
  publish('study-11.html',title.slice(2)+' · Project ALMA',deck,'<style>section p+p{margin-top:16px}</style>',
    `<div class="meta">Study 11 &nbsp; / &nbsp; Proposed research · December 2026</div><h1>${escapePlan(title.slice(2))}</h1>
    <p class="lead">${escapePlan(deck)}</p>${body}
    <p class="cite"><a href="study-10.html">← Study 10</a> &nbsp; / &nbsp; <a href="publications.html">All publications</a></p>`);
}


export function buildSearchPages(html,brief,studies){
  buildResearchIndex();
  const home=groundCopy[0];
  const title='Project ALMA — '+home.title;
  const head=metadata('',title,home.deck)+schema({'@type':'WebSite',name:'Project ALMA',url:base,description:home.deck,publisher:{'@type':'Organization',name:'Project ALMA',url:base,sameAs:[projectRepo]}});
  const intro=`<h1>${home.headline}</h1><p>${home.deck}</p>
<p><a href="about.html">About Project ALMA</a></p>
<h2><a href="${paper}">${prospectivityTitle}</a></h2><p>${home.prospectivitySummary}</p>
<h2><a href="publications.html">All papers and field protocols</a></h2>
<p><a href="study-11.html">Study 11 · Proposed pre-drilling comparison</a></p>
${studies.toReversed().map(d=>`<p><a href="${d.slug}.html">${d.title}</a></p>`).join('')}
<p><a href="tug-hill.html">Tug Hill ground vibration pilot</a></p>`;
  write('index.html',withAnalytics(html.replace('<title>',()=>head+'<title>').replace('<main id="main" class="container">',m=>m+intro)));
  const summary='How much did ground vibration recordings improve estimates of well discharge? Explore the Tug Hill pilot in New York.';
  write('tug-hill.html',withAnalytics(brief.replace('<style>',`<meta name="description" content="${summary}">${metadata('tug-hill.html','Project ALMA | Ground vibrations and well discharge',summary,'article')}<style>`)));
  const alternatives=about.map((a,j)=>`<link rel="alternate" hreflang="${languages[j]}" href="${base+a}">`).join('');
  people.forEach(([heading,team,role,join,invite,cta],i)=>{
    const deck=groundCopy[i].deck;
    publish(about[i],heading,deck,alternatives,`<h1>${heading}</h1><p class="lead">${deck}</p>
<section><h2>${team}</h2><p>${almaAuthor} · ${role}</p></section>
<section><h2>${join}</h2><div><p>${invite}</p><a href="${projectRepo}/blob/main/CONTRIBUTING.md">${cta} ↗</a></div></section>
<section class="links"><h2>${groundCopy[i].papersTitle}</h2><div><a href="publications.html">${groundCopy[i].allPapers}</a><a lang="en" dir="ltr" href="study-10.html">${publications[0].title}</a><a lang="en" dir="ltr" href="${paper}">${prospectivityTitle}</a></div></section>`,i);
  });
  const pdf=base+'ALMA-prospectivity.pdf';
  const abstract='Can terrain and drainage maps help identify higher-flow wells? We compared two models on 3,016 wells in New York State held out of training.';
  publish(paper,prospectivityTitle+' · Project ALMA',abstract,`
<meta name="citation_title" content="${prospectivityTitle}">
<meta name="citation_author" content="Wassim Zoghlami">
<meta name="citation_publication_date" content="2026/12">
<meta name="citation_pdf_url" content="${pdf}">
${schema({'@type':'ScholarlyArticle',headline:prospectivityTitle,author:{'@type':'Person',name:'Wassim Zoghlami'},url:base+paper,description:abstract,encoding:{'@type':'MediaObject',contentUrl:pdf,encodingFormat:'application/pdf'}})}`,
`<div class="meta">Working paper · December 2026</div><h1>${prospectivityTitle}</h1>
<p>${almaAuthor} · <a href="${pdf}">Read the full paper (PDF) ↓</a></p>
<h2>Abstract</h2><p class="lead">${abstract}</p>
<p>Adding landscape features to location and surface geology improved rankings in nine of ten areas. The model correctly ranked 56.0% of well pairs by flow, up from 51.8%. Among wells ranked in the top tenth of each area, 34.4% reached 20 US gallons per minute, compared with 20.8% of all test wells.</p>
<section><h2>Relevance to MENA</h2><p>The New York results give us a method to test in Tunisia. Predicting whether a site will yield usable groundwater requires local records that include dry holes and salinity measurements.</p></section>
<section><h2>Follow-up in drylands</h2><p>In December 2026 we retrained the method on South Australian well records and scored it once on 15,953 sealed dryland wells. It ranked 56.3% of pairs correctly inside an area, one point above the Study 05 recipe (95% range +0.1 to +2.1). The model trained in New York, applied unchanged, scored 50.0%. In arid country no method beat chance.</p></section>
<section class="links"><h2>Open research</h2><div><a href="publications.html">All papers</a><a href="study-10.html">Study 10 · Electrical surveys</a><a href="study-05.html">Study 05 · Methods and charts</a><a href="study-06.html">Study 06 · Dryland follow-up</a><a href="tunisia-field.html">Tunisia field protocol</a><a href="${projectRepo}/blob/main/results/groundwater/landscape/paper.json">Analysis tables</a></div></section>`);
  const pages=['',...about,paper,'publications.html','study-11.html','tug-hill.html',...studies.map(d=>d.slug+'.html')];
  write('sitemap.xml',`<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${pages.map(p=>`  <url><loc>${base+p}</loc></url>`).join('\n')}
</urlset>\n`);
}
