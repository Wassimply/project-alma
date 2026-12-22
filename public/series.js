import { groundCopy, projectRepo } from './groundcopy.js';

const seriesLanguages = [
  {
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
      'Across the four studies we used records from 99 producing wells in New York. We still need dry holes and salinity measurements to assess water discovery in MENA.',
    studies: [
      'Satellite imagery, geology and ground motion',
      'Does the signal travel across aquifers?',
      'How long should we record?',
      'Predicting flow at 50 unseen wells',
      'A field protocol for Tunisia',
    ],
    tag: 'Research briefs · English',
    field: 'Next',
    read: 'Explore the Tunisia study',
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
      'Nos quatre études utilisent les données de 99 puits productifs de l’État de New York. Il faut aussi des forages secs et des mesures de salinité pour évaluer cette approche dans la région MENA.',
    studies: [
      'Images satellite, géologie et vibrations',
      'Le signal se généralise-t-il à d’autres aquifères ?',
      'Combien de temps faut-il enregistrer ?',
      'Prévoir le débit de 50 nouveaux puits',
      'Protocole de terrain pour la Tunisie',
    ],
    tag: 'Notes de recherche · en anglais',
    field: 'Suite',
    read: 'Voir l’étude tunisienne',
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
      'استخدمنا في الدراسات الأربع سجلات 99 بئرًا منتجة في ولاية نيويورك. نحتاج إلى بيانات الآبار الجافة وقياسات الملوحة لتقييم قدرة هذه الطريقة على تحديد مصادر المياه في المنطقة.',
    studies: [
      'صور الأقمار الصناعية والجيولوجيا واهتزازات الأرض',
      'هل تتكرّر النتائج في أحواض أخرى؟',
      'كم من الوقت ينبغي أن نسجّل؟',
      'توقّع التدفّق في 50 بئرًا جديدة',
      'بروتوكول الدراسة الميدانية في تونس',
    ],
    tag: 'ملخّصات بحثية · بالإنجليزية',
    field: 'لاحقًا',
    read: 'استكشف دراسة تونس',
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
  const link = (url, txt) => `<a href="${url}" target="_blank" rel="noopener">${txt}${x.icon('out', 15)}</a>`;
  const rows = t.studies
    .map((title, i) => {
      const slug = i === 4 ? 'tunisia-field' : 'study-0' + (i + 1);
      return `<div class="series-row">${link(seriesBase + slug + '.html', `<small>${i === 4 ? t.field : '0' + (i + 1)}</small><span>${title}</span>`)}${link(seriesBase + slug + '.pdf', 'PDF')}</div>`;
    })
    .join('');
  const resources = ['fusion', 'raw', 'duration']
    .map((folder, i) => {
      const file = ['07_groundwater_fusion', '08_raw_ground_motion', '09_duration_and_transfer'][i];
      const testfile = ['test_fusion', 'test_raw', 'test_duration'][i];
      return `<div class="series-row">${link(projectRepo + '/blob/main/notebooks/' + file + '.ipynb', `<small>0${7 + i}</small><span>${t.books[i]}</span>`)}<div>${link(projectRepo + '/tree/main/research/' + folder, t.code)}${link(projectRepo + '/tree/main/results/groundwater/' + folder, t.results)}${link(projectRepo + '/blob/main/research/' + folder + '/' + testfile + '.py', t.tests)}</div></div>`;
    })
    .join('');
  if (view === 'lab') return `<section class="series"><h2>${t.lab}</h2>${resources}</section>`;
  const values = (x.ground.signalMetrics ?? []).map((v, i) => x.dec(v * 100, i === 1 ? 0 : 1) + '%');
  return `<section class="series">${
    view === 'overview'
      ? `<div class="series-top"><div><small>${t.label}</small><h2>${t.title}</h2></div><p>${t.intro}</p></div>
    <div class="series-stats">${t.metrics.map((s, i) => `<a href="${seriesBase}study-0${i === 2 ? 4 : 3}.html" target="_blank" rel="noopener"><bdi dir="ltr">${values[i]}</bdi><span>${s}</span></a>`).join('')}</div>
    <p class="series-note">${t.limits}</p>`
      : ''
  }<h3>${t.tag}</h3>${rows}</section>`;
}
