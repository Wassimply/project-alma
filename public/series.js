import { groundCopy, projectRepo } from './groundcopy.js';
import { pubText, recentStudies } from './publications.js';

const seriesLanguages = [
  {
    drilling: [
      'What happened at the 14 boreholes?',
      'Water flowed during testing',
      'Dry at 408 m',
      'Drilling stopped early',
      'To compare siting methods, we also need drilling records for the alternative sites.'
    ],
    feature: [
      "Study 10 · Northern Ghana",
      "Can electrical surveys help rank well flow?",
      "We looked back at 46 producing wells. All 12 shortlisted by a simple electrical rule reached 60 litres per minute in their initial tests.",
      "Which well produced more water?",
      "Terrain and drainage",
      "Astra on electrical plots",
      "Lower resistivity",
      "Explore the results",
      "Correct pair rankings across 46 producing wells. Random ordering averages 50%.",
      "Which sites should a survey team prioritize?"
    ],
    sensing: ['How AI reads ground vibrations', 'Study 08', 'Ground vibration and salinity'],
    latest: [
      'Study 05 · New York',
      'Can terrain point to higher-flow wells?',
      'Adding terrain, drainage and geology improved rankings in nine of ten areas. Across 3,016 wells held out of training, the model ranked 56.0% of pairs correctly, up from 51.8%.',
      'Wells yielding at least 20 US gal/min',
      'All 3,016 wells',
      'Top 10% in each area',
      'We pooled the top tenth from each area. The earlier model’s top tenth reached 25.2%. The next test needs drilling records from Tunisia, including dry holes.',
      'Explore Study 05',
      'Landscape and well flow',
    ],
    label: 'Field research · Tunisia and New York',
    title: 'What can ground vibrations tell us about water?',
    intro:
      'In Tunisia, longer recordings gave us a steadier measurement. In New York, vibrations helped us compare bedrock depths. Predicting how much water a well will produce remains harder.',
    metrics: [
      'Reduction in variation between repeat measurements at three Tunisian stations when we extended recordings from 4 min 10 s to 29 min.',
      'Correct rankings of bedrock depth across 66 pairs of sites. We checked the signal against 21 borehole records.',
      'Correct flow rankings on 50 new wells with maps and a short vibration sample. Maps alone scored 62.0%. The gain needs replication.',
    ],
    limits:
      'Across the first four studies we used records from 99 producing wells in New York. We still need dry holes and salinity measurements to assess water discovery in MENA.',
    lab: 'Open research laboratory',
    books: [
      'Satellite and vibration pilot',
      'Raw recordings and geographic transfer',
      'Recording duration and independent validation',
    ],
    results: 'Results',
    code: 'Methods',
    tests: 'Tests',
  },
  {
    drilling: [
      'Quels résultats pour les 14 forages ?',
      'Débit mesuré lors des essais',
      'Forage sec à 408 m',
      'Forage interrompu',
      'Pour comparer les méthodes de sélection, il faut aussi connaître les résultats des autres sites envisagés.'
    ],
    feature: [
      "Étude 10 · Nord du Ghana",
      "Peut-on classer les forages par débit grâce aux sondages électriques ?",
      "Dans deux districts, les 12 forages retenus par un critère électrique simple ont tous atteint 60 litres par minute au premier essai.",
      "Quel forage a fourni le plus d’eau ?",
      "Relief et drainage",
      "Astra sur les graphiques",
      "Résistivité plus faible",
      "Voir les résultats",
      "Classements corrects par paire sur 46 forages productifs. Le hasard donne 50 % en moyenne.",
      "Quels sites examiner en priorité ?"
    ],
    sensing: ['Comment l’IA interprète les vibrations du sol', 'Étude 08', 'Vibrations du sol et salinité'],
    latest: [
      'Étude 05 · État de New York',
      'Le relief aide-t-il à repérer les puits à fort débit ?',
      'Le relief, le drainage et la géologie ont amélioré le classement dans neuf zones sur dix. Sur 3 016 puits exclus de l’entraînement, le modèle a classé correctement 56,0 % des paires, contre 51,8 % auparavant.',
      'Part des puits atteignant 20 gallons US par minute',
      'Les 3 016 puits',
      'Les 10 % les mieux classés par zone',
      'Nous avons regroupé les 10 % de puits les mieux classés de chaque zone. Avec l’ancien modèle, la proportion atteignait 25,2 %. La prochaine étape nécessite des données de forage en Tunisie, y compris les forages secs.',
      'Lire l’étude 05',
      'Relief et débit des puits',
    ],
    label: 'Recherche de terrain · Tunisie et État de New York',
    title: 'Que révèlent les vibrations du sol sur l’eau ?',
    intro:
      'En Tunisie, les enregistrements longs ont donné des mesures plus stables. Dans l’État de New York, les vibrations ont aidé à comparer la profondeur du substratum rocheux. Prévoir le débit reste plus difficile.',
    metrics: [
      'Baisse de la variation entre les mesures répétées dans trois stations tunisiennes avec 29 minutes de données au lieu de 4 min 10 s.',
      'Classements corrects de la profondeur du substratum sur 66 paires de sites à partir de 21 relevés de forage.',
      'Classements corrects des débits de 50 puits avec les cartes et un court enregistrement, contre 62,0 % avec les cartes seules. Ce gain reste à confirmer.',
    ],
    limits:
      'Nos quatre premières études utilisent les données de 99 puits productifs de l’État de New York. Il faut aussi des forages secs et des mesures de salinité pour évaluer cette approche dans la région MENA.',
    lab: 'Laboratoire de recherche ouvert',
    books: [
      'Images satellite et vibrations',
      'Enregistrements bruts et transfert géographique',
      'Durée des mesures et validation indépendante',
    ],
    results: 'Résultats',
    code: 'Méthodes',
    tests: 'Tests',
  },
  {
    drilling: [
      'ماذا سجّلت تقارير الحفر الأربعة عشر؟',
      'تدفّقت المياه أثناء الاختبار',
      'بئر جافّة على عمق 408 أمتار',
      'توقّف الحفر مبكّرًا',
      'لمقارنة طرق اختيار المواقع نحتاج أيضًا إلى نتائج الحفر في المواقع البديلة.'
    ],
    feature: [
      "الدراسة 10 · شمال غانا",
      "هل يساعد السبر الكهربائي في ترتيب الآبار حسب التدفّق؟",
      "في منطقتين، بلغ تدفّق كلّ بئر من الآبار الـ12 التي اختارها معيار كهربائي بسيط 60 لترًا في الدقيقة على الأقل في الاختبار الأولي.",
      "أيّ البئرين أعطت مياهًا أكثر؟",
      "التضاريس والتصريف",
      "قراءة أسترا للرسوم الكهربائية",
      "المقاومية الأقل",
      "استكشف النتائج",
      "نسبة المقارنات الصحيحة بين أزواج من 46 بئرًا منتجة. يبلغ متوسط الترتيب العشوائي 50٪.",
      "أيّ المواقع تستحقّ الأولوية في المسح؟"
    ],
    sensing: ['كيف يقرأ الذكاء الاصطناعي اهتزازات الأرض؟', 'الدراسة 08', 'اهتزازات الأرض والملوحة'],
    latest: [
      'الدراسة 05 · ولاية نيويورك',
      'هل تساعد التضاريس في تحديد الآبار الأعلى تدفّقًا؟',
      'تحسّن الترتيب في تسع مناطق من أصل عشر بفضل التضاريس وشبكة التصريف والجيولوجيا. شمل الاختبار 3,016 بئرًا لم تُستخدم في التدريب. ارتفعت نسبة المقارنات الصحيحة من 51.8٪ إلى 56.0٪.',
      'نسبة الآبار التي بلغ تدفّقها 20 غالونًا أمريكيًا في الدقيقة على الأقل',
      'جميع الآبار وعددها 3,016',
      'أعلى 10٪ في كل منطقة',
      'جمعنا أعلى 10٪ من الآبار ترتيبًا في كل منطقة. بلغت النسبة 25.2٪ عند استخدام النموذج السابق. نحتاج في الاختبار المقبل إلى سجلات حفر تونسية تشمل الآبار الجافة.',
      'اقرأ الدراسة 05',
      'التضاريس وتدفّق الآبار',
    ],
    label: 'أبحاث ميدانية · تونس وولاية نيويورك',
    title: 'ماذا تخبرنا اهتزازات الأرض عن المياه؟',
    intro:
      'في تونس أعطت التسجيلات الأطول قياسات أكثر استقرارًا. وفي نيويورك ساعدتنا الاهتزازات على مقارنة أعماق الصخر الأساس. ويبقى توقّع تدفّق المياه من البئر أصعب.',
    metrics: [
      'انخفاض التفاوت بين القياسات المتكررة في ثلاث محطات تونسية عند استخدام 29 دقيقة بدلًا من 4 دقائق و10 ثوانٍ.',
      'نسبة المقارنات التي حدّدت الموقع الأعمق للصخر الأساس بين 21 قياسًا مسجّلًا في آبار نيويورك.',
      'نسبة المقارنات الصحيحة لتدفّق الآبار باستخدام الخرائط وتسجيل قصير للاهتزازات. بلغت النسبة 62٪ بالخرائط وحدها.',
    ],
    limits:
      'استخدمنا في الدراسات الأربع الأولى سجلات 99 بئرًا منتجة في ولاية نيويورك. نحتاج إلى بيانات الآبار الجافة وقياسات الملوحة لتقييم قدرة هذه الطريقة على تحديد مصادر المياه في المنطقة.',
    lab: 'مختبر الأبحاث المفتوح',
    books: [
      'تجربة صور الأقمار الصناعية والاهتزازات',
      'التسجيلات الخام واختبار مناطق جديدة',
      'مدة التسجيل والتحقق المستقل',
    ],
    results: 'النتائج',
    code: 'المنهجية',
    tests: 'الاختبارات',
  },
];
const seriesBase = 'https://wassimply.github.io/project-alma/';
export const seriesText = (w) => seriesLanguages[groundCopy.indexOf(w)] ?? seriesLanguages[0];
export function seriesLibrary(w, x, view = 'overview') {
  const t = seriesText(w);
  if (view === 'home') {
    const paper = recentStudies[0], text = pubText(w), labels = t.drilling;
    const counts = [12, 1, 1], total = counts.reduce((sum, n) => sum + n, 0);
    return `<section class="series home-study"><div class="landscape-lead">
  <div><small>${text.openStudy}</small><h2>${text.titles[0]}</h2><p>${text.highlights[0]}</p>
  <div class="study-links"><a class="textLink" href="${paper.html}">${text.read}${x.icon('out',15)}</a>
  <a class="textLink" href="${paper.pdf}">PDF${x.icon('out',15)}</a></div></div>
  <figure><figcaption>${labels[0]}</figcaption>
  ${counts.map((count,i)=>`<div><span>${labels[i+1]}</span><bdi dir="ltr">${count}</bdi></div><div class="yield-track"><i style="width:${(100*count/total).toFixed(2)}%"></i></div>`).join('')}
  <p>${labels[4]}</p></figure></div></section>`;
  }
  if (view === 'lab') {
    const f = t.feature;
    const link = (url, txt) => `<a href="${url}" target="_blank" rel="noopener">${txt}${x.icon('out', 15)}</a>`;
    const n = Math.max(0,groundCopy.indexOf(w));
    const recent = [
      ['20_study11_ethiopia', 'study11', pubText(w).titles[0]],
      ['19_study10_benchmark', 'study10', f[1]],
      ['18_study09_report', 'study09', f[9]],
      ['17_validation_and_cost','study09',['Validation and cost','Validation et coûts','التحقّق والتكلفة'][n]],
      ['16_multimodal_astra','study09',['Multimodal AI comparisons','Comparaisons des modèles multimodaux','مقارنة نماذج الذكاء الاصطناعي متعدّدة الوسائط'][n]],
      ['15_regional_benchmark','study09',['Regional benchmarks','Comparaisons régionales','المقارنات الإقليمية'][n]],
      ['14_study09_design','study09',['Study 09 design','Protocole de l’étude 09','تصميم الدراسة 09'][n]],
      ['13_sources_and_cohorts','study09',['Data sources and eligibility','Sources et critères de sélection','مصادر البيانات ومعايير الاختيار'][n]],
    ].map(([book,dir,title]) =>
      `<div class="series-row">${link(projectRepo+'/blob/main/notebooks/'+book+'.ipynb', `<small>${book.slice(0,2)}</small><span>${title}</span>`)}<div>${link(projectRepo+'/tree/main/research/'+dir,t.code)}${link(projectRepo+'/tree/main/results/groundwater/'+dir,t.results)}</div></div>`
    ).join('');
    const fieldStudy = `<div class="series-row">${link(projectRepo + '/blob/main/notebooks/12_field_benchmarks.ipynb', `<small>12</small><span>${t.sensing[2]}</span>`)}<div>${link(projectRepo + '/tree/main/research/fieldbench/astra', t.code)}${link(projectRepo + '/tree/main/results/groundwater/fieldbench/astra', t.results)}${link(projectRepo + '/blob/main/test/test_fieldbench.py', t.tests)}</div></div>`;
    const resources = ['fusion', 'raw', 'duration', 'landscape']
      .map((folder, i) => {
        const file = [
          '07_groundwater_fusion',
          '08_raw_ground_motion',
          '09_duration_and_transfer',
          '10_landscape',
        ][i];
        const testfile = ['test_fusion', 'test_raw', 'test_duration', 'test_landscape'][i];
        return `<div class="series-row">${link(projectRepo + '/blob/main/notebooks/' + file + '.ipynb', `<small>${String(i + 7).padStart(2, '0')}</small><span>${t.books[i] ?? t.latest[8]}</span>`)}<div>${link(projectRepo + '/tree/main/research/' + folder, t.code)}${link(projectRepo + '/tree/main/results/groundwater/' + folder, t.results)}${link(projectRepo + '/blob/main/research/' + folder + '/' + testfile + '.py', t.tests)}</div></div>`;
      })
      .reverse().join('');
    return `<section class="series"><h2>${t.lab}</h2>${recent}${fieldStudy}${resources}</section>`;
  }
  const f = t.feature;
  const ghana = `<div class="landscape-lead">
  <div><small>${f[0]}</small><h2>${f[1]}</h2><p>${f[2]}</p>
  <div class="study-links"><a class="textLink" href="${seriesBase}study-10.html">${f[7]}${x.icon('out',15)}</a>
  <a class="textLink" href="${seriesBase}study-10.pdf">PDF${x.icon('out',15)}</a></div></div>
  <figure><figcaption>${f[3]}</figcaption>
  ${[42.3,48.9,84.9].map((v,i)=>`<div><span>${f[4+i]}</span><bdi dir="ltr">${x.dec(v,1)}%</bdi></div><div class="yield-track"><i style="width:${v}%"></i></div>`).join('')}
  <p>${f[8]}</p></figure></div>`;
  const values = (x.ground.signalMetrics ?? []).map((v, i) => x.dec(v * 100, i === 1 ? 0 : 1) + '%');
  const latest = `<div class="landscape-lead">
<div><small>${t.latest[0]}</small><h2>${t.latest[1]}</h2><p>${t.latest[2]}</p>
<a class="textLink" href="${seriesBase}study-05.html">${t.latest[7]}${x.icon('out', 15)}</a></div>
<figure><figcaption>${t.latest[3]}</figcaption>
${[3, 4].map((i) => `<div><span>${t.latest[i + 1]}</span><bdi dir="ltr">${values[i]}</bdi></div><div class="yield-track"><i style="width:${100 * x.ground.signalMetrics[i]}%"></i></div>`).join('')}
<p>${t.latest[6]}</p></figure></div>`;
  return `<section class="series archive-results">${ghana}${latest}
<div class="series-top"><div><small>${t.label}</small><h2>${t.title}</h2></div><p>${t.intro}</p></div>
    <div class="series-stats">${t.metrics.map((s, i) => `<a href="${seriesBase}study-0${i === 2 ? 4 : 3}.html" target="_blank" rel="noopener"><bdi dir="ltr">${values[i]}</bdi><span>${s}</span></a>`).join('')}</div>
    <p class="series-note">${t.limits}</p></section>`;
}
