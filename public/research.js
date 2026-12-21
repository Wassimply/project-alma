const wording = {
  manifesto:['Manifesto','Manifeste','البيان'],
  research:['Research','Recherche','البحوث'],
  contribute:['Contribute','Contribuer','ساهم'],
  fig:['Water surface','Surface de l’eau','سطح الماء'],
  atlas:['Atlas','Atlas','الأطلس'],
  play:['Play','Lecture','تشغيل'],pause:['Pause','Pause','إيقاف مؤقت'],
  lab:['Open research initiative','Initiative de recherche ouverte','مبادرة بحثية مفتوحة'],
  study:['What can ALMA AI detect?','Que détecte ALMA AI ?','ما الذي يرصده ALMA AI؟'],
  studyDeck:['We ran 13 controlled tests with GPT-6.3 Astra. The model read both soil charts correctly. It also heard a signal we never added.','Nous avons mené 13 tests contrôlés avec GPT-6.3 Astra. Le modèle a lu les deux graphiques correctement, mais a aussi signalé un son que nous n’avions pas ajouté.','أجرينا 13 اختبارًا مضبوطًا باستخدام GPT-6.3 Astra. قرأ النموذج الرسمين بشكل صحيح، لكنه أبلغ عن إشارة لم نضفها.'],
  cases:['View evaluation results','Résultats des tests','نتائج التقييم'],
  modes:[['Farm records','Soil charts','Audio pairs'],['Données agricoles','Graphiques','Paires audio'],['سجلات المزرعة','رسوم التربة','أزواج صوتية']],
  limit:['Synthetic controls · One response per case · No field validation','Contrôles simulés · Une réponse par cas · Sans validation au champ','اختبارات محاكاة · إجابة واحدة لكل حالة · دون تحقق ميداني'],
  findings:['The false alarm','La fausse alerte','الإنذار الخاطئ'],
  listen:['Listen to the two controls from case J13. Both contain a steady hum and low-level noise. The model selected B even though neither contained the short bursts. It made no mechanical diagnosis.','Écoutez les deux témoins du cas J13. Tous deux contiennent un son continu et un faible bruit de fond. Le modèle a choisi B alors qu’aucun ne contient de brèves impulsions. Il n’a posé aucun diagnostic mécanique.','استمع إلى مقطعي الضبط في J13. يحتوي كلاهما على طنين ثابت وضجيج منخفض. اختار النموذج B رغم خلوهما من النبضات القصيرة ولم يشخّص عطلاً ميكانيكيًا.'],
  method:['Cases and scoring','Cas et notation','الحالات والتقييم'],
  methodText:['Each case passes only if every required field matches. Zone sets ignore order. Numeric tolerances are 0.1 m³ for the baseline, 0.1 percentage points for change and 0.01 mm/day for crop ET. The tests share inputs, so their counts cannot estimate accuracy on farms.','Chaque cas doit réussir tous les critères. L’ordre des zones ne compte pas. Tolérances de 0,1 m³ pour la référence, 0,1 point pour la variation et 0,01 mm/jour pour l’ET. Des données partagées excluent une estimation de fiabilité au champ.','يلزم تطابق جميع الحقول لاجتياز الحالة. لا يؤثر ترتيب المناطق. حدود التفاوت 0.1 م³ للمتوسط و0.1 نقطة مئوية للتغيّر و0.01 مم يوميًا للبخر والنتح. تتشارك الحالات بيانات، فلا تقيس الدقة في المزارع.'],
  papers:['Working papers','Documents de travail','أوراق عمل'],
  reports:['Conference drafts · English · Not peer reviewed','Versions de conférence en anglais · Sans évaluation par les pairs','مسوّدات المؤتمر بالإنجليزية · لم تُحكّم بعد'],
  scores:['Download scored cases','Télécharger les résultats','نزّل النتائج'],
  pass:['Pass','Réussi','نجاح'],fail:['Miss','Échec','إخفاق'],
  commitments:['Water knowledge belongs in the field.','La connaissance de l’eau se construit au champ.','معرفة المياه تبدأ في الحقل.'],
  belief:[
    ['We start in Tunisia, where a farmer looking at a dry row has to decide what to check before the next irrigation cycle. The answer must make sense at the pump, in the farmer’s language, with the evidence available that day.',
    'We measure water and harvest together. A smaller meter reading means little if the crop fails. We publish yield, water applied, and the cost of acting on bad advice.',
    'We build with growers. The person who knows the land can correct a sensor, reject a suggestion and decide whether any equipment should run. The assistant has no control over a valve.',
    'We show the evidence. A satellite index can tell us where to look. A soil probe samples one location. When they disagree, we ask for the observation most likely to settle the question.',
    'We publish failures. A false alarm should be as easy to find as a successful demonstration. We share methods, code and reusable examples so another team can challenge the result.',
    'We keep farmers in charge of their data. Open research can proceed without publishing a farm’s coordinates, a worker’s voice or a family’s harvest records. Consent determines what leaves the field.'],
    ['Notre point de départ est une rangée sèche en Tunisie. Avant le prochain cycle, une personne doit savoir quoi vérifier. La réponse doit être compréhensible sur place, dans sa langue et avec les observations du jour.',
    'Nous mesurons ensemble eau et récolte. Une baisse au compteur a peu de sens si la récolte échoue. Nous publions les rendements et le coût des fausses alertes.',
    'Nous travaillons avec les producteurs. Ils corrigent les capteurs, contestent les avis et décident de toute intervention. L’assistant ne commande aucune vanne.',
    'Nous montrons les preuves. Un indice satellite oriente une visite. Une sonde ne mesure qu’un endroit. En cas de désaccord, nous cherchons l’observation qui permettra de trancher.',
    'Nous publions aussi les échecs. Chacun doit pouvoir retrouver une fausse alerte, reproduire un test et remettre un résultat en question.',
    'Les producteurs gardent la maîtrise de leurs données. Une recherche ouverte peut protéger les coordonnées, les voix et les récoltes. Le consentement détermine ce qui peut être partagé.'],
    ['نبدأ في تونس، حيث يقرّر المزارع ما الذي يفحصه عندما يرى صفًا جافًا قبل دورة الريّ التالية. يجب أن يفهم الإجابة بلغته وبالقياسات المتاحة يومها.',
    'نقيس المياه والمحصول معًا. ما قيمة انخفاض قراءة العدّاد إذا فشل المحصول؟ ننشر المردود وكمية الريّ وتكلفة الإنذارات الخاطئة.',
    'نطوّر المشروع مع المزارعين. لهم حق تصحيح القياسات ورفض الاقتراحات واتخاذ القرار. لا يتحكّم المساعد في أي صمّام.',
    'نعرض الأدلة. يرشدنا المؤشر الفضائي إلى مكان الفحص ويقيس المجسّ نقطة واحدة. عند التعارض نطلب الملاحظة التي تساعد على حسم السؤال.',
    'ننشر الإخفاقات أيضًا. يجب أن يسهل العثور على الإنذار الخاطئ وإعادة الاختبار ومراجعة النتائج باستخدام الشفرة والأمثلة المفتوحة.',
    'يتحكّم المزارعون في بياناتهم. يمكننا إجراء بحوث مفتوحة دون نشر إحداثيات المزرعة أو أصوات العاملين أو سجلات الحصاد. لا مشاركة دون موافقة.']
  ],
  join:['Contribute to ALMA','Contribuer à ALMA','ساهم في ALMA'],
  invite:['Bring a field question, a test that breaks the model, or a local translation. Pick a starting point and download a proposal to share at the Cairo summit.','Proposez une question de terrain, un test qui met le modèle en défaut ou une traduction. Choisissez un sujet et téléchargez votre proposition pour le sommet du Caire.','اقترح سؤالًا ميدانيًا أو اختبارًا يكشف خطأ النموذج أو ترجمة محلية. اختر موضوعًا ونزّل مقترحًا لمشاركته في قمة القاهرة.'],
  topics:[['Field trials','Model evaluation','Earth observation','Languages and access'],['Essais au champ','Évaluation des modèles','Observation de la Terre','Langues et accès'],['تجارب ميدانية','تقييم النماذج','رصد الأرض','اللغات وإتاحة الاستخدام']],
  ideas:[
    ['Design a matched comparison with a grower. Specify how to meter water and grade marketable yield.','Reproduce J13. Add an acoustic control with varied background noise and a reference detector.','Pair cloud-screened vegetation observations with time-matched soil readings and document mismatches.','Review the Arabic or French inspection language with a grower. Record what was confusing and why.'],
    ['Préparer une comparaison appariée avec un producteur. Préciser les mesures d’eau et de rendement.','Reproduire J13. Ajouter un témoin avec du bruit variable et un détecteur de référence.','Comparer indices sans nuages et mesures du sol au même moment. Documenter les désaccords.','Relire les consignes en arabe ou en français avec un producteur. Relever les incompréhensions.'],
    ['صمّم مقارنة بين قطع متكافئة مع مزارع. حدّد طريقة قياس الماء والمحصول القابل للتسويق.','أعد اختبار J13. أضف عيّنة ضبط بضجيج مختلف وكاشفًا مرجعيًا.','قارن مؤشرات نباتية خالية من السحب بقياسات تربة متزامنة وسجّل التعارضات.','راجع لغة الفحص العربية أو الفرنسية مع مزارع ودوّن مواضع الغموض وأسبابها.']
  ],
  form:['Your research question','Votre question de recherche','سؤالك البحثي'],
  file:['Download proposal','Télécharger le projet','تنزيل المقترح'],
  policy:['This draft stays on your device. Leave out farm coordinates, personal details, credentials and private recordings.','Le brouillon reste sur votre appareil. Évitez coordonnées des fermes, données personnelles, identifiants et enregistrements privés.','تبقى المسوّدة على جهازك. احذف إحداثيات المزرعة والبيانات الشخصية والمفاتيح والتسجيلات الخاصة.'],
  prompts:[['Method','Comparator','Outcome and units','What would falsify the hypothesis?','Consent and data rights','Reproduction steps'],['Méthode','Comparateur','Résultat et unités','Quelle observation réfuterait l’hypothèse ?','Accord et droits','Étapes de reproduction'],['المنهج','مجموعة المقارنة','النتيجة والوحدات','ما الذي يدحض الفرضية؟','الموافقة وحقوق البيانات','خطوات التكرار']]
};

export function researchCopy(lang) {
  const ix=['en','fr','ar'].indexOf(lang);
  return Object.fromEntries(Object.entries(wording).map(([k,v])=>[k,v[ix]]));
}
