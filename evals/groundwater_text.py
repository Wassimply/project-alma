# Text and figures of the groundwater working paper. Executed by paper.py, which defines the helpers.
# Numbers come from results/groundwater/. Sentences about published work or the plan go through known(),
# which stops the build if a number in them is no longer in the research/ document it came from.
TITLE = 'Where the Wells Already Are: A Position-Only Baseline and the Strength of Planned Tests for Groundwater Mapping'
KEYWORDS = 'groundwater, borehole yield, spatial validation, baselines, statistical power, South Australia, North Africa'
place, strength = read('results/groundwater/position.json'), read('results/groundwater/strength.json')
two = lambda v: f'{v:.2f}'
big = lambda n: f'{n:,}'
span = lambda pair: f'{per(pair[0])[:-1]} to {per(pair[1])}'
random, near50, near100, near300 = place['splits']
later = place['later']
BODY.allowWidows = LIST.allowWidows = 0   # no single last line at the top of a column
NO_USE = two(strength['no_use_below'])
plan_row = lambda test, where, km: next(r for r in strength['maps'] if (r['test'], r['place'], r['area_km']) == (test, where, km))
extra = lambda key, wells=None: next(r for r in strength['other'] if r['key'] == key and wells in (None, r['wells']))
claim, wider = extra('HE claim'), extra('HE larger areas')
HB = {km: plan_row('HB', 'South Australia', km) for km in (50, 100, 300)}
pairs = {r['pairs']: r for r in strength['pairs']}
document = lambda file: Path('research', file).read_text()
# These four figures are worked out in notebook 05 and are not in the stored results.
assert all(x in Path('notebooks/05_position_baseline.ipynb').read_text() for x in ('Split by date: 0.63 at 4 km', '20 repeats from 0.78 to 0.79', '20 repeats from 0.62 to 0.69', '95% range 0.58 to 0.68')), 'Review the text'


def known(file, mark, text):
    """Return the text, after checking that each number in it stands in a line of research/<file> that holds the mark."""
    lines = [line for line in document(file).split('\n') if mark in line]
    for number in re.findall(r'\d+(?:,\d{3})*(?:\.\d+)?', re.sub(r'\[@[^\]]*\]|<[^>]+>|\((?:Table|Section) \d\)', '', text)):
        if not any(re.search(rf'(?<![\d.,]){re.escape(number)}(?!\d|[.,]\d)', line) for line in lines):
            raise ValueError(f'{number} is no longer in research/{file} near "{mark}"')
    return text


tag = lambda name: f'<font name="Bold" color="{BLUE}">{name}.</font> '
ESTABLISHED, OURS, PROPOSED, HYPOTHESIS = map(tag, ('Established', 'Our result', 'Proposed', 'Hypothesis'))

# The words below describe these numbers. If one changes, read the text again.
assert (place['water_wells'], place['wells'], place['dry'], place['median_flow']) == (16497, 6539, 240, .63), 'Review the text'
assert [s['block_km'] for s in place['splits']] == [0, 50, 100, 300] and later['trained'] + later['tested'] + 1337 == place['wells']
assert [two(s['auc']) for s in place['splits']] + [two(later['auc'])] == ['0.79', '0.71', '0.69', '0.65', '0.63']
assert [(x['from_km'], x['to_km']) for x in place['likeness']] == [(40, 90), (90, 180), (180, 300), (300, 400)]
assert (HB[50]['wells'], HB[50]['areas'], HB[100]['areas'], HB[300]['areas']) == (place['wells'], 269, 91, 15)
assert all(r['before'] == (.75 if 'HE' in r.get('key', '') else .7) and r['share_good'] == .5 for r in strength['maps'] + strength['other'] if r.get('key') != 'HB one good in five')
assert (pairs[42]['to_pass'], pairs[20]['to_pass'], pairs[76]['to_pass'], NO_USE) == (27, 15, 46, '0.03')
code = document('position_only.py')
assert all(x in code for x in ('k=10', 'folds=5', 'range(20)', 'w = 1 / (d + 1)', 'len(rows) < 10000', 'smallest=5', 'rankdata(flow)', 'two uranium mines', 'good = flow > np.median(flow)', 'year >= 2000'))
assert '26 to 32 S and 129 to 141 E' in place['source']
code = document('layouts.py')
assert all(x in code for x in ('SAME_KIND = (.3, .7), (.1, .9)', 'OTHER_KIND = (.3, .5), (.1, .7)', 'clump=.2', 'runs = 200 if sum(sizes) > 3000 else 500', 'binom.cdf(21, 42, p)', '1) <= .2)'))
QUESTION = ('Can multimodal AI combining satellite observations, geological information, geospatial features and locally acquired geophysical signals '
            'improve the identification of potential groundwater resources compared with existing approaches?')
assert QUESTION in document('PROPOSAL.md')

ABSTRACT = (
    'Maps of groundwater potential often report high scores. Few are tested on what wells gave, in areas the map has not seen. Project ALMA plans to test whether satellites, geology, affordable ground sensing and '
    'artificial intelligence (AI), combined, help find groundwater in the Middle East and North Africa. Before any such test, we asked two planning questions. '
    f'First, how well can a model do if it knows only where wells already are? We used open records of {big(place["wells"])} water wells in arid South Australia and judged each well from its ten nearest neighbours. '
    'The score is the area under the curve (AUC): the chance that a stronger well is ranked above a weaker one, where guessing gives 0.50. '
    f'Position alone scored {two(random["auc"])} on a random split, {two(near50["auc"])} in unseen blocks of 50 km and {two(near300["auc"])} in blocks of 300 km. On wells drilled later it scored {two(later["auc"])}. '
    f'Second, how strong are the planned tests? We simulated them with the real spread of wells over areas. If geology truly adds {two(HB[300]["gain"])}, our main test would show a gain {span(HB[300]["shows"])} of the time when areas are counted at 300 km. '
    'That range rests on two guesses and leaves out two further checks. Several other tests would often end without an answer. '
    'These results inform the design of groundwater studies in the Middle East and North Africa. They do not establish field performance in the region.')

h1('1. Introduction')
p('The project asks one question.')
p(f'“{QUESTION}”', style('quote', parent=BODY, fontName='Head', leftIndent=10, rightIndent=6, spaceBefore=1, spaceAfter=7))
p('Multimodal means that the model takes in several kinds of input, such as images, maps, readings and text. This paper does not answer the question. It reports two checks made while planning, and the rules we propose for the tests that would.')
p(ESTABLISHED + 'Boreholes often fail. ' + known('LITERATURE.md', 'Burkina Faso', 'In records of 2,347 boreholes from Burkina Faso, only 53% gave even 0.7 m³ per hour, about enough for a hand pump [@adeotan].') + ' '
  + known('LITERATURE.md', 'Benin', 'In Benin’s national records, 40% of 3,172 wells in hard rock were failures, in a country where geophysics is commonly used to choose the site [@vouillamoz].')
  + ' A failed hole costs money and brings little or no water. A map that lowered that risk would matter most where water is scarce.')
p('Many published maps aim at this, and many report scores near the top of the scale. Two habits make such scores hard to read. Some studies ask the map to tell known wells from random points, which is easier than telling a strong well from a weak one. '
  'Others split the wells at random. Then most test wells sit beside wells the model has already learned from, and wells that are close together tend to resemble each other. A model can score well by copying the neighbours.')
p('We therefore start with the simplest rival: a model that knows only where the wells are. This paper makes three contributions.')
bullets(['A position-only baseline on open well records, scored in several ways (Sections 3 and 4).',
         'A ladder of planned experiments with pass rules written before any result (Section 5).',
         'An estimate of how often each planned test would find a real gain, or rule one out (Section 6).'], True)
p('We label statements. <b>Established</b> means shown by published work we cite. <b>Our result</b> means computed here with open code. <b>Proposed</b> means planned and not started. <b>Hypothesis</b> means an idea a test could prove wrong.')

h1('2. Related work')
h2('2.1 How we searched')
p(known('LITERATURE.md', 'was searched on', 'This was a scoping search, not a systematic review. On 22 December 2026 we searched the Directory of Open Access Journals, Europe PMC and Semantic Scholar. The mapping search gave 930 unique records. '
        'About 308 titles were screened, about 200 records were read as abstracts, 47 studies were tabulated and about 21 were opened in full.')
  + ' The records were screened once, not by two people, with the help of an AI model (Section 8). '
  + known('LITERATURE.md', 'mentioned testing in separate areas', 'By a rough keyword count, 192 abstracts used machine learning and only 7 mentioned testing in separate areas. That count misses some.')
  + ' The largest free index, OpenAlex, refused our requests that day. “We found none” therefore never means that none exists.')
p('Each reference ends with how far it was read: full text, abstract only or title only. Full text means that the passages we rely on were read in the full paper. For data sources, the note says whether we have used the data.')
h2('2.2 What published scores mean')
p(ESTABLISHED + known('LITERATURE.md', 'Tests on **measured yield**', 'In the studies we tabulated, tests on measured yield mostly scored between 0.70 and 0.88 (Table 1). Nearly all used random splits or did not say how they split the wells.'))
study = lambda mark, *cells: [cite(known('LITERATURE.md', mark, c)) for c in cells]
table([['Study', 'Wells', 'What was tested', 'AUC'],
       study('[Mali, 2022]', 'Mali [@gomez]', '3,345 in 650 villages', 'Success rate of a village', 'About 0.89 to 0.91, no spatial split seen'),
       study('[Liberia, 2026]', 'Liberia [@paye]', '258', 'Yield of 1 L/s or more', '0.871 on one random test, 0.772 in cross-validation'),
       study('[Ethiopia, 2026]', 'Ethiopia [@endalew]', '1,903 hand-dug', 'Yield', '0.70 to 0.80'),
       study('[Iraq, Halabja', 'Iraq [@fatih]', '430', 'Top third of discharge', '0.751'),
       study('[Morocco, Lagnadiz', 'Morocco [@khachchabi]', '22', 'Yield of 5 m³/h or more', '0.795, range 0.58 to 0.95'),
       study('[Egypt, Wadi Hodein', 'Egypt, Wadi Hodein [@youssef]', '40 wet, 40 dry or barren', 'Presence of groundwater', '0.801 at random, 0.764 in separate blocks'),
       study('[Egypt, Eastern Desert', 'Egypt, Eastern Desert [@ezz]', '370', 'Presence of a well', '0.541'),
       study('Leigh Creek, 2025]', 'South Australia [@fildes]', '64 of 156', '5 L/s or more against random points. The 92 unproductive wells were left out', '0.85 to 0.94 on 19 wells, about 0.80 on all 64 for two expert models')],
      [.23, .21, .26, .3], '<font name="Bold">Table 1.</font> Published scores. The studies differ in place, target and test, so the scores cannot be ranked against each other. L/s is litres per second.')
p('The low score in the Eastern Desert is a useful warning. Its author suggests that some wells there tap deep fossil water, which a map of the surface says little about [@ezz]. That study had no well depths, so the idea is untested.')
h2('2.3 What ground geophysics adds')
p(ESTABLISHED + 'The evidence is mixed. ' + known('LITERATURE.md', '[USGS]', 'On the Mississippi plain, airborne electromagnetic data raised the share of variation that a salinity model explained (R²) from 0.617 to 0.626, on a random split [@killian].')
  + ' Work in South India found no satisfactory link between resistivity and yield [@ballukraya].')
p(known('LITERATURE.md', 'Chitsa and colleagues', 'A 2026 study from Zimbabwe by Chitsa and colleagues points the other way. Its abstract reports a rank correlation with borehole yield of 0.65 to 0.71 for mapping alone, 0.81 to 0.84 for ground geophysics alone and 0.92 to 0.94 for both [@chitsa].')
  + ' This is close to the comparison we plan. We could read only the abstract, so we do not know the number of boreholes, the scoring method or whether test areas were separate.')
h2('2.4 What may already be done')
p('Two papers could not be read in full, and either may already cover part of the ground claimed here. One is the Zimbabwe study above. The other, by Mahmud and colleagues, is a benchmark of satellite-only yield prediction in Ghana whose title calls it “spatially honest” [@mahmud]. '
  'We saw only its title. Both must be read before our design is fixed. Combining satellites, geology and ground surveys is not new, and we do not claim it.')
h2('2.5 What AI adds so far')
p(ESTABLISHED + known('LITERATURE.md', '[Denmark]', 'Ready-made summaries of satellite images, called embeddings, did about 3% worse than inputs chosen by experts in one Danish study of groundwater in peatland [@koch].')
  + ' In another study, a method built on language models matched or beat published satellite-based benchmarks on tasks such as population density and economic livelihoods [@manvi]. Such facts are widely described online. Borehole yields are not. '
  + known('LITERATURE.md', 'clean English drilling reports', 'Reading documents looks more promising. In one study, a mix of ordinary code and language models extracted 92.9% of fields correctly from clean English drilling reports on geothermal wells [@sahebi].')
  + ' Tables with a fixed layout were read by the code, not by a language model.'
  + ' We found no study in which a language model improved a groundwater prediction.')

h1('3. Data and method of the position check')
h2('3.1 Well records')
p(f'We used the open records of the South Australian government service WaterConnect [@waterconnect] for the arid zone between 26 and 32 degrees south and 129 and 141 degrees east. They hold {big(place["water_wells"])} water wells. '
  f'We kept wells with a recorded yield or marked dry, and left out two uranium mines, which hold hundreds of near-identical wells. That leaves {big(place["wells"])} wells in {HB[50]["areas"]} squares of 50 km. Of these, {place["dry"]} are marked dry.')
p(known('DATASETS.md', 'silently stops', 'The service silently stops at 10,000 rows. It gives no warning that rows are missing. Our script treats any reply of that length as incomplete, splits the area into four and asks again. '
        'An early download that did not do this missed 1,379 wells, and only a second, independent count caught it.') + ' Anyone who reuses such a service should count the rows.')
p('We call a well good if its yield is above the median of ' + f'{place["median_flow"]}&nbsp;L/s. A well marked dry without a yield counts as zero. '
  + known('DATASETS.md', '240 marked dry', '“Dry” may mean dried up later: 35 of the 240 have a recorded yield or salinity.')
  + ' The median is a convenience for planning. It says nothing about what a village or a farm needs. A hydrogeologist would set the real threshold by use.')
h2('3.2 The model')
p('For each test well we take its ten nearest training wells. The prediction is the share of good wells among them, with nearer wells counting more:')
p('prediction = sum(w<sub rise="2" size="6">i</sub> g<sub rise="2" size="6">i</sub>) / sum(w<sub rise="2" size="6">i</sub>),&nbsp;&nbsp; w<sub rise="2" size="6">i</sub> = 1 / (d<sub rise="2" size="6">i</sub> + 1)&nbsp;&nbsp;&nbsp;&nbsp;(1)', EQ)
p('where g<sub rise="2" size="6">i</sub> is 1 for a good neighbour and 0 otherwise, and d<sub rise="2" size="6">i</sub> is its distance in kilometres. The same settings are used throughout, and better ones may exist. The model sees no satellite image, rainfall, terrain, geology or geophysics.')
h2('3.3 Ways of holding wells out')
p('We scored the same model in five ways. The first is a random split in five parts. The next three hold out whole square blocks of 50, 100 and 300 km, again in five parts, so that every well in a test block is unseen. Each of these four was repeated 20 times with new random parts and block edges, and we report the average. '
  f'The last trains on the {big(later["trained"])} wells drilled before 2000 and tests on the {big(later["tested"])} drilled since. The other {big(place["wells"] - later["trained"] - later["tested"])} have no drilling date.')
p('We report scores and counts only. We publish no well position and no map of wells.')

h1('4. Results of the position check')
h2('4.1 Nearby wells explain the high score')
SPLITS = ['At random', '50 km', '100 km', '300 km', 'Later wells']


def baseline(d):
    left, right, top, bottom = 24, COL - 6, 12, 128
    X = [left + 20, left + 62, left + 104, left + 146, right - 22]
    Y = lambda v: bottom - (bottom - top) * (v - .5) / .32
    for v in (.5, .6, .7, .8):
        d.line(left, Y(v), right, Y(v), GRAY if v == .5 else RULE, .6, (2, 2) if v == .5 else ())
        d.text(left - 5, Y(v) + 2.5, two(v), 7.2, color=GRAY, align='r')
    d.text(left + 2, Y(.5) - 4, 'Guessing', 7.2, color=GRAY)
    for t in place['thresholds']:
        for a, b in zip(range(4), range(1, 4)):
            d.line(X[a], Y(t['auc'][a]), X[b], Y(t['auc'][b]), PALE, .9)
        for x, v in zip(X, t['auc'] + [t['later']]):
            d.dot(x, Y(v), 1.9, PALE)
    main = [s['auc'] for s in place['splits']]
    for a in range(3):
        d.line(X[a], Y(main[a]), X[a + 1], Y(main[a + 1]), BLUE, 1.7)
    for x, v in zip(X, main + [later['auc']]):
        d.dot(x, Y(v), 3, BLUE)
        d.text(x + 6, Y(v) - 6, two(v), 8.6, 'Bold', BLUE)
    for x, name in zip(X, SPLITS):
        d.text(x, bottom + 12, name, 7.4, align='c')
    for x, s in zip(X, place['splits']):
        d.text(x, bottom + 22, f'{s["nearest_km"]:.0f} km', 7.2, color=GRAY, align='c')
    d.text(X[4], bottom + 22, '4 km', 7.2, color=GRAY, align='c')
    d.text(left, bottom + 35, 'Second line: typical distance to the nearest training well', 7.2, color=GRAY)


figure(166, baseline, '<font name="Bold">Figure 1.</font> AUC of a model that knows only where wells are. Blue: good means above the median yield. Gray: four other thresholds, from 0.2 to 3 L/s.')
assert [t['at_least'] for t in place['thresholds']] == [.2, .5, 1, 3]
p(OURS + f'On a random split, position alone scored {two(random["auc"])} (Figure 1). The typical test well then had a training well about {random["nearest_km"]:.0f} km away. In unseen blocks of 50 km that distance grew to about {near50["nearest_km"]:.0f} km and the score fell to {two(near50["auc"])}. '
  f'It was {two(near100["auc"])} for 100 km blocks and {two(near300["auc"])} for 300 km blocks.')
gap, same = random['auc'] - later['auc'], random['auc'] - near300['auc']
p(f'On wells drilled later, it scored {two(later["auc"])}. That test is closest to real use, where a map made today is judged by tomorrow’s wells. The gap between the random split and the later wells is {two(gap)}. Not all of it comes from the split, because the two tests score different wells and the later test learns from fewer. '
  f'The random split and the 300 km blocks do score the same wells, and their gap is {two(same)}. The gains we hope to measure are 0.03 to 0.05. The way a map is tested can therefore matter more than what the map is made of.')
assert two(gap) == '0.16' and same > 2 * .05 and later['trained'] < .8 * place['wells'] and {r['gain'] for r in strength['maps']} == {.03, .05}
h2('4.2 The pattern holds at other thresholds')
assert all(t['auc'] == sorted(t['auc'], reverse=True) for t in place['thresholds'])
shifts = [abs(v - m) for t in place['thresholds'] for v, m in zip(t['auc'] + [t['later']], [s['auc'] for s in place['splits']] + [later['auc']])]
low = place['thresholds'][0]
assert max(shifts) == abs(low['later'] - later['auc']) and two(max(shifts)) == '0.05'
p(f'At every threshold the score falls as blocks grow (Table 2). Using a fixed threshold from 0.2 to 3 L/s instead of the median changes a score by up to about {two(max(shifts))}. The largest change is on the later wells, which fall from {two(later["auc"])} to {two(low["later"])} at 0.2 L/s.')
table([['Good means', 'Share', 'Random', '50 km', '100 km', '300 km', 'Later wells']] +
      [['Above median', '≤ 50%'] + [two(s['auc']) for s in place['splits']] + [two(later['auc'])]] +
      [[f'{t["at_least"]:g} L/s or more', per(t['share'])] + [two(v) for v in t['auc']] + [two(t['later'])] for t in place['thresholds']],
      [.27, .12, .16, .11, .11, .11, .12], '<font name="Bold">Table 2.</font> AUC of position alone, by threshold and by the way wells were held out. Share is the part of the wells that counts as good.', (1, 2, 3, 4, 5, 6))
h2('4.3 Depth alone also scores')
depth = place['depth_alone']
p(OURS + f'We also ranked wells by their depth and nothing else. For the {big(depth["wells"])} wells with a recorded depth, the AUC was {two(depth["auc"])}. Depth is a choice made by the driller and is not known beforehand. A map could therefore learn how wells were built, and look as if it had learned where water is.')
h2('4.4 Areas 50 km apart are not independent')


def alike(d):
    left, right, top, bottom = 24, COL - 8, 10, 78
    X = lambda km: left + (right - left) * km / 400
    Y = lambda v: bottom - (bottom - top) * v / .6
    for v in (0, .2, .4, .6):
        d.line(left, Y(v), right, Y(v))
        d.text(left - 5, Y(v) + 2.5, f'{v:.1f}', 7.2, color=GRAY, align='r')
    for r in place['likeness']:
        d.line(X(r['from_km']) + 1.2, Y(r['value']), X(r['to_km']) - 1.2, Y(r['value']), BLUE, 3)
        d.text((X(r['from_km']) + X(r['to_km'])) / 2, Y(r['value']) - 5, two(r['value']), 8.2, 'Bold', BLUE, 'c')
    for km in range(0, 401, 100):
        d.text(X(km), bottom + 12, str(km), 7.2, color=GRAY, align='c')
    d.text((left + right) / 2, bottom + 23, 'Distance between two areas, km', 7.4, color=GRAY, align='c')


figure(104, alike, '<font name="Bold">Figure 2.</font> How alike the average yields of two areas are, by distance, worked out on ranked yields: 1 is identical and 0 is unrelated. Areas are 50 km squares with at least five wells.')
like = [two(r['value']) for r in place['likeness']]
p(OURS + f'Average yields still resemble each other well beyond the edge of a 50 km block (Figure 2). The likeness is {like[0]} for areas 40 to 90 km apart, {like[2]} at 180 to 300 km and close to zero at 300 to 400 km, the furthest we measured. '
  'Neither 50 km nor 100 km blocks are fully separate. For this reason each planned map test is worked out at several block sizes, and the widest range of results decides.')

h1('5. Planned experiments')
h2('5.1 One source at a time')
p(PROPOSED + 'The plan adds one source of information at a time (Table 3). Each step is compared on the same wells, the same held-out areas and the same kind of model. Otherwise a difference between two scores could come from the place and not from the new input.')
SA = plan_row('HA', 'South Australia', 50)
CA, FROME = plan_row('HC', 'California', 50), plan_row('HC', 'Frome, South Australia', 50)
p(f'Steps A and B would use the {big(SA["wells"])} wells above and an open geological map at 1:100,000 [@sageology]. Step C would use {big(CA["wells"])} Californian wells close to lines of an airborne survey [@aem], once the state confirms the terms of reuse. '
  'Records from Nevada and Utah [@rafiei] may later show whether a result carries over to another dry region. These places test the method. They are not the Middle East or North Africa, where we found no open file that holds position, yield and failed wells at a useful scale.')
assert 'We found no open file for any MENA country that holds position, yield and failed wells at a useful scale' in document('DATASETS.md')
assert '1:100,000' in document('DATASETS.md') and big(CA['wells']) in document('DATASETS.md')
h2('5.2 One main result, named beforehand')
p(HYPOTHESIS + 'Step B is the only main result: mapped rock type and faults improve the prediction of yield beyond satellite, terrain and climate layers, for wells in shallow aquifers that rain still refills. Everything else is exploratory until repeated. '
  'With many comparisons, some would look like a success by luck, so naming one beforehand matters.')
p('Two conditions guard it. A rock unit also marks a place, so the gain must remain when both maps are given position. And the measured gain must be above zero in a region whose yields nobody on the project has looked at. '
  'A worthless input would pass this second condition about half the time, so it is a warning check and not a second proof. If it fails, the main result is reported as “no answer”.')
since = place['drilled_since']
h2('5.3 Keeping the answer out of the inputs')
trap = document('EVALUATION.md')
assert 'Greenness and farmland show where people already pump' in trap and 'Failed wells often go unrecorded' in trap and 'A working well often has a pump' in trap
p(PROPOSED + 'Green fields show where people already pump, so a satellite map could score well by finding farms. In these records, '
  f'only {per(since["2014"])} of the wells were drilled since 2014, when the Sentinel satellites began, and {per(since["1984"])} since 1984. Where images from before drilling exist, we would use those. Every test would be repeated with a ring around each well removed. '
  'Failed wells often go unrecorded. We would never fill that gap with random points in a main result.')
ladder = document('EVALUATION.md')
assert all(f'| **{step}**' in ladder for step in ('A0', 'A1', 'A2', 'B', 'C', 'D', 'E'))
table([['Step', 'Inputs', 'Compared with', 'Where'],
       ['A0', 'Position, rainfall or elevation alone. Average success per rock type. An expert’s map', 'Chance', 'Arid South Australia'],
       ['A1', 'Satellite, terrain and climate layers chosen by hand', 'Best of A0', 'Same wells'],
       ['A2', 'Satellite embeddings in place of the hand-chosen layers', 'A1', 'Same wells'],
       ['B', 'A1 with mapped rock type and faults', 'A1', 'Same wells'],
       ['C', 'B with existing professional geophysics', 'B', 'California, then Frome, Australia'],
       ['D', 'B with affordable ground sensors', 'Luck, map B and a professional instrument, on hidden pairs', 'Known wells, with a partner'],
       ['E', 'Best inputs with multimodal AI', 'A simple model with the same information, and hydrogeologists', 'Not chosen yet']],
      [.1, .34, .32, .24], '<font name="Bold">Table 3.</font> The ladder of experiments. None has started. Only the position part of A0 has been tried, as the planning check in Section 4.')
h2('5.4 Pass rules')
rules = document('PROPOSAL.md')
assert 'A worthless input would manage that about half the time' in rules and 'If it fails, HB is reported as "no answer"' in rules
assert 'The whole range is above zero, and its top reaches 0.03 or more' in rules and 'The whole range is below 0.03' in rules
p('Table 4 gives the proposed rules. They become fixed only when a hydrogeologist has reviewed them and they have been dated in public, before well results are joined to any map layer.')
table([['Result', 'Rule', 'What we may say'],
       ['Supported', f'The whole range is above zero and its top reaches {NO_USE}', f'There is a gain. We call it useful only if the whole range is above {NO_USE}'],
       ['Rejected', f'The whole range is below {NO_USE}', 'Any gain is too small to matter here'],
       ['No answer', 'Anything else', 'Published as such. The question stays open']],
      [.2, .4, .4], '<font name="Bold">Table 4.</font> Rules for every map test. The main result must also meet the two conditions in Section 5.2. The gain is the rise in AUC. The range holds the values that still fit the data, at 95% confidence.')
h2('5.5 Ground sensing and AI')
p(HYPOTHESIS + 'An affordable sensor can pick the fresher of two wells. We would test this on pairs of wells whose results are hidden from the crew. A working well often has a pump, pipes and green fields around it, so the crew first writes down its own guess, and the sensor must do better than that. The order is to hire a professional instrument, then compare a cheaper one beside it, then build only if there is a reason to. No ground sensor finds water by itself. Most measure a property of the ground, and a hydrogeologist infers water from it.')
p(ESTABLISHED + 'Passive listening records natural ground vibration in three directions. '
  + known('LITERATURE.md', 'fountain-creek', 'It can be used to estimate the depth to a hard layer. In one survey about 30% of readings were unusable [@terry].')
  + ' We found no published test that links it to well yield. The leak recorder in ALMA’s earlier paper is an unbuilt design for pipes, with a single vertical sensor. Nothing shows that it can find groundwater.')
p('Step E asks whether multimodal AI beats a good simple model that is given the same information. Without that comparison, a win could come from better data and not from better AI.')

h1('6. How strong each planned test is')
h2('6.1 Simulating the tests')
p('A test that rarely finds a real gain is not worth much, and neither is one that can never say no. We estimated both chances before any experiment.')
p(f'We simulated two maps scored on the same wells, using the real number of wells in each area. Half the wells count as good. The first map has an AUC of {two(HB[50]["before"])} ({two(claim["before"])} for step E), and the second is better by the target gain. '
  'Step E has no place yet, so its wells are spread evenly. Good wells bunch together, with a fifth of the variation in quality shared inside an area. The range is worked out by counting areas, not wells, as independent evidence.')
p('Two things had to be guessed: how much of a map’s error is shared by wells in one area, and how alike the errors of the two maps are. A cautious guess sets these to 0.3 and 0.7, and a hopeful one to 0.1 and 0.9. When two different kinds of map are compared, as in steps A and E, the second value drops to 0.5 and 0.7. '
  f'Each chance rests on 200 or 500 simulated studies, so its typical random error (one standard error) is up to about {100 * (.25 / 200) ** .5:.0f} percentage points. About one time in twenty it is off by more than twice its standard error.')
h2('6.2 What the map tests can show')
assert all(HB[300]['shows'][0] <= HB[k]['shows'][0] and HB[300]['shows'][1] <= HB[k]['shows'][1] for k in HB)
p(OURS + f'Counting larger areas weakens every test, because there are fewer of them (Figure 3). If geology truly adds {two(HB[50]["gain"])}, the main test shows a gain {span(HB[50]["shows"])} of the time with {HB[50]["areas"]} areas of 50 km, but {span(HB[300]["shows"])} with {HB[300]["areas"]} areas of 300 km. '
  f'If geology adds nothing, the chance of saying so clearly is {span(HB[300]["none_said"])} at 300 km. Since the widest range decides, the 300 km figures are the ones to plan with.')
GROUPS = [('Satellites (step A), South Australia', [plan_row('HA', 'South Australia', km) for km in (50, 100, 300)]),
          ('Geology (step B), the main result', [HB[km] for km in (50, 100, 300)]),
          ('Geophysics (step C), California', [plan_row('HC', 'California', km) for km in (50, 100)]),
          ('Geophysics (step C), near Frome', [plan_row('HC', 'Frome, South Australia', km) for km in (50, 100)]),
          ('Multimodal AI (step E), no place yet', [extra(key) for key in ('HE claim', 'HE larger areas', 'HE exploratory')])]


def chances(d):
    left, right, y = 98, COL - 8, 34
    X = lambda v: left + (right - left) * v
    bottom = d.height - 25
    for line, color, name in ((4, BLUE, 'Chance of showing a gain, if the gain is real'), (14, PALE, 'Chance of ruling out a useful gain, if there is none')):
        d.line(0, line, 13, line, color, 3.4)
        d.text(17, line + 2.6, name, 7.4)
    for name, rows in GROUPS:
        d.text(0, y, name, 7.8, 'Bold')
        d.text(COL, y, f'target {two(rows[0]["gain"])}', 7.2, color=GRAY, align='r')
        y += 11
        for v in (0, .25, .5, .75, 1):
            d.line(X(v), y - 6, X(v), y - 6 + 14 * len(rows))
        for r in rows:
            d.text(0, y + 3.4, f'{r["areas"]} areas of {r["area_km"]} km' if 'area_km' in r else f'{r["areas"]} areas, {big(r["wells"])} wells', 7.2)
            for (a, b), color, dy in ((r['shows'], BLUE, -1.6), (r['none_said'], PALE, 3)):
                d.line(X(a), y + dy, max(X(b), X(a) + 2), y + dy, color, 3.4)
            y += 14
        y += 9
    for v in (0, .25, .5, .75, 1):
        d.text(X(v), y + 1, f'{100 * v:.0f}%', 7.2, color=GRAY, align='c')
    d.text((left + right) / 2, y + 12, 'Chance, from cautious to hopeful guesses', 7.4, color=GRAY, align='c')
    assert y + 14 < d.height, y


figure(332, chances, '<font name="Bold">Figure 3.</font> Simulated strength of each planned map test. The target is the true gain a test is built to show. The two extra conditions for the main result are not included. These are planning estimates, not findings about groundwater.')
p('<b>These chances cover one condition only:</b> that the whole range is above zero. They leave out the two extra conditions in Section 5.2, so the chance that the main result is fully supported is lower.')
fr = plan_row('HC', 'Frome, South Australia', 100)
assert wider['wells'] == claim['wells']
p(f'Several other tests are weaker. The geophysics test near Frome, on wells beside an existing airborne survey [@frome], shows a real gain only {span(fr["shows"])} of the time when counted in {fr["areas"]} areas. If AI adds nothing, step E with {big(claim["wells"])} wells says so clearly only {span(claim["none_said"])} of the time in {claim["areas"]} areas, and {span(wider["none_said"])} when the same wells are counted in {wider["areas"]} larger areas. '
  '“No answer” would then be a common result, and it would not mean that the idea had failed.')
bigger, widest, rare = extra('HB larger gain'), extra('HB larger gain, 300 km'), extra('HB one good in five')
useful = [v for k in HB for v in HB[k]['useful']]
three = place['thresholds'][3]
p(f'<b>Showing a gain is easier than showing a useful one.</b> If the true gain from geology is exactly {two(HB[50]["gain"])}, about half of all measurements fall below that value. The test could then call the gain useful only about {100 * min(useful):.0f} to {per(max(useful))} of the time. '
  f'If the true gain is {two(bigger["gain"])}, that rises to {span(bigger["useful"])}, counted in {bigger["areas"]} areas of 100 km. At 300 km, the size to plan with, it is {span(widest["useful"])}.')
HA = [plan_row('HA', 'South Australia', km) for km in (50, 100, 300)]
assert (widest['areas'], widest['gain']) == (HB[300]['areas'], bigger['gain'])
p(f'<b>Few good wells make it harder.</b> The simulations assume that half the wells are good. In these records only {per(three["share"])} give {three["at_least"]}&nbsp;L/s or more. With one good well in five, the cautious chance for the main test at 100 km falls from {per(HB[100]["shows"][0])} to {per(rare["shows"][0])}.')
assert (rare['areas'], rare['gain'], rare['share_good'], bigger['areas']) == (HB[100]['areas'], HB[100]['gain'], .2, HB[100]['areas'])
h2('6.3 Pairs of wells for ground sensors')
assert strength['two_step'][1]['right'] == .7 and strength['places'][2]['places'] == 7
no = strength['rejected_42']
p(known('EVALUATION.md', 'D is a test on pairs', 'Showing a gain of 0.05 on a map would need a sensor reading at about 1,000 wells.') + ' Hidden pairs ask a simpler question: can the sensor tell the better of two wells? '
  f'We plan {42} pairs, which means 84 readings, with {pairs[42]["to_pass"]} right picks to pass.')
p(OURS + f'A sensor that is right 70% of the time passes {per(pairs[42]["passes"]["0.7"])} of the time (Table 5). One that is right 60% of the time passes only {per(pairs[42]["passes"]["0.6"])}, so a weak but real sensor would be missed about two times in three. A useless one passes {per(pairs[42]["passes"]["0.5"])} by luck. '
  f'It is clearly rejected, with 21 or fewer right, {per(no["0.5"])} of the time.')
assert 1 - pairs[42]['passes']['0.6'] > .63
p(f'Pairs must also be spread out. If all 42 came from {strength["places"][2]["places"]} places that share some luck, a useless sensor would pass {per(strength["places"][2]["passes"])} of the time, about twice as often.')
table([['Pairs', 'Right picks to pass', 'Luck (50%)', 'Right 60%', 'Right 70%', 'Right 80%']] +
      [[n, f'{r["to_pass"]} of {n}'] + [per(r['passes'][k]) for k in ('0.5', '0.6', '0.7', '0.8')] for n, r in pairs.items()],
      [.12, .24, .16, .16, .16, .16], '<font name="Bold">Table 5.</font> Chance that a sensor passes the pair test, by how often it truly picks the better well.', (1, 2, 3, 4, 5))
h2('6.4 The other tests')
hs, hp, hh = strength['depth'][1], strength['sealed_60'], strength['experts']
assert hs['boreholes'] == 20 and [x['failing'] for x in hp] == [.5, .3, .2] and 'Score of 0.70' in rules and 'smaller than simply assuming the usual rock depth nearby' in rules
bullets([f'<b>Listening for depth.</b> The pass mark is a median error of 20% or less on {hs["boreholes"]} hidden boreholes, and smaller than simply assuming the usual rock depth nearby. A method with a true median error of 15% meets the 20% mark {per(hs["passes"]["0.15"])} of the time, and one with 30% meets it {per(hs["passes"]["0.3"])}. The second condition can lower these chances.',
         f'<b>Predictions sealed before drilling.</b> With 60 holes, half of them failing, a map with an AUC of 0.70 is shown to beat chance {per(hp[0]["shows"])} of the time. If one hole in five fails, that drops to {per(hp[2]["shows"])}.',
         f'<b>AI against hydrogeologists.</b> With {hh["pairs"]} pairs, a lead is shown {per(hh["shows"])} of the time if the AI is right on {per(hh["ai_right"])} and the experts on {per(hh["experts_right"])}. Only a large lead can show.'])

h1('7. Limits, safeguards and next steps')
h2('7.1 What this does not show')
bullets(['<b>No groundwater was mapped or found.</b> No satellite, geology or geophysics layer was used, and no experiment has started.',
         '<b>Every well was placed by someone for a reason.</b> Past records test whether a model re-ranks those places well. They cannot show that new water was found, or that a method beats a hydrogeologist.',
         '<b>This is not the Middle East or North Africa.</b> A result from South Australia may not hold there.',
         '<b>The scores are uncertain.</b> Four of the five are averages over 20 random splits of one set of wells. Single splits ran from 0.78 to 0.79 at random, and from 0.62 to 0.69 in 300 km blocks. The later-wells score is a single test, with a 95% range of 0.58 to 0.68. Notebook 05 shows how these were worked out. The model is simple, so a stronger use of position may score higher and raise the bar.',
         '<b>A yield is one reading at one moment.</b> It depends on the depth, width and pump of the well. It says nothing about salt or about how long the supply will last.',
         '<b>Shallow and deep aquifers are mixed.</b> The main test will use the shallow group only, so its counts and chances will be worked out again.',
         '<b>We have already seen these yields.</b> They were used to plan the study, though never compared with a map layer. No part of this area can serve as the untouched check.',
         '<b>The simulations rest on guesses.</b> That is why every chance is given as a range.'])
h2('7.2 Safeguards')
p(PROPOSED + 'These rules apply before any work in the region.')
bullets(['<b>Aquifers.</b> Falling water levels and salt are shown beside potential. Areas where drilling is prohibited are left out. ALMA does not drill, pay for drilling or recommend a drilling site.',
         '<b>People.</b> Landowners and well owners give written permission. Some farm wells are unauthorised, so the public body first agrees in writing that our records will not be used against their owners. Only trained and insured crews put current into the ground.',
         '<b>Data.</b> We publish no well position and no owner’s name. Maps show broad areas with a range, never a drilling point. No map of an area in the region is made public without its water authority and a hydrogeologist.'])
h2('7.3 Next steps')
bullets(['Read the Ghana and Zimbabwe papers in full, and change the design if they already answer part of it.',
         'Find a hydrogeologist to set the thresholds, sort the wells by aquifer type and review the rules. Nobody has been contacted yet.',
         'Choose an untouched region for the final check before anyone looks at its yields.',
         'Date the protocol in public, then run steps A and B, and publish the outcome whichever way it falls.'], True)
p('Whether satellites, geology, ground sensing and AI help find groundwater remains an open question. What this paper adds is a bar to clear. ' + f'On these wells, a map that scores {two(random["auc"])} on a random split has not yet shown that it knows more than where its neighbours are.')

h1('8. Data, code and use of AI')
p('The code, stored results and research plan are in the <a href="https://github.com/Wassimply/project-alma" color="' + BLUE + '">project repository</a>. The scripts are research/position_only.py and research/layouts.py. The first fetches the well records from their source, because we do not store well positions. The records come from WaterConnect, Government of South Australia, under a <a href="https://creativecommons.org/licenses/by/3.0/au/" color="' + BLUE + '">Creative Commons Attribution 3.0 Australia licence</a>.')
p('Claude, an AI model made by Anthropic, helped with the literature search, the code and the drafting. The author is responsible for the content. The analysis and proposed tests are available for independent review.')
