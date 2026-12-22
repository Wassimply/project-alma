# Text and figures of the research paper. Executed by paper.py, which defines the helpers and the numbers.
TITLE = 'Let Each Pipe Be Its Own Control: Layout Shift in Acoustic Leak Detection and a Pressure–Rest Survey for Buried Irrigation Lines'
KEYWORDS = 'acoustic leak detection, domain shift, buried irrigation pipe, geophone, paired measurement, Tunisia'
BR, LO = A['values']['leak'][:16], A['values']['leak'][16:]
over = lambda values: sum(A['values']['layout'][i // 4] > v for i, v in enumerate(values))
assert over(BR) + over(LO) == 29
ABSTRACT = (
    'A leak in a buried irrigation line wastes water that has already been pumped, and it is hard to find. Acoustic detectors look promising in the laboratory, '
    'but a detector is useful to a farm only if it works on a pipe it has never heard. We re-analysed a public laboratory dataset recorded on one PVC rig in two layouts. '
    f'A nearest-neighbour detector raised {near["demand"]["false_alarms"]} false alarm in 8 intact scenarios when the demand was new, and {near["layout"]["false_alarms"]} in 8 when the layout was new. '
    f'Changing the layout altered the spectra more than a leak did in {A["layout_exceeds_leak"]} of {N} matched comparisons. When both layouts carried the same leak the count was {A["check"]["same_leak_layout_exceeds"]} of {N}, and for hydrophones alone it was {shift["hydrophone"]["check"]["same_leak_layout_exceeds"]}. '
    'We therefore propose a survey that compares each pipe with itself. A ground sensor stays planted while the line is recorded under pressure with its outlets shut, and again after the pressure is released. '
    'The difference at each marker is compared with the median of the same line. The parts of this idea have precedents, but in a limited search we found no published test of the combination on irrigation lines. '
    f'In a planning simulation with assumed sound levels, tuned to about one false alarm in a hundred intact lines, the survey located {per(held(1.5))} of leaks when a single recording varied by 1.5 dB (standard deviation) and {per(held(3))} at 3 dB. '
    'The recorder has not been built and no field data exist. We set out the tests that would show the method does not work.')

h1('1. Introduction')
p('The World Bank puts Tunisia’s renewable fresh water at about 380 m³ per person each year, below the 500 m³ often used to mark absolute scarcity. Agriculture takes about 75% of withdrawals in normal years, and losses in public irrigation networks are reported to reach 30% [@worldbank]. '
  'Measurements at one scheme in the Medjerda Valley found that pressurised systems delivered on average 59% of the water billed at the farm gate to the edge of the field. The authors blamed worn pipes between the two points [@hanafi].')
p('A meter can show that a buried line loses water. It cannot show where to dig. Listening for the leak is an old answer, and recent studies apply machine learning to the recordings. Their usefulness on a farm depends on whether a detector works on a pipe that was not in its training data.')
p('This paper makes three contributions.')
bullets(['A re-analysis of public recordings that measures how far a leak, a change in demand and a change in pipe layout each move the sound (Sections 3 and 4).',
         'A survey procedure in which every marker on a line serves as its own control (Section 5).',
         'A simulation of what the recorder must achieve, and stopping rules fixed before any data are collected (Sections 5 and 6).'], True)
p('Finding a leak is not the same as saving water for a region. Water lost on one farm may be recovered downstream or from an aquifer [@grafton]. In a review of irrigation technology, water use at the farm often fell while total consumption rose [@perez]. We make no claim about water saved.')

h1('2. Related work')
h2('2.1 Leak noise in plastic pipe')
p('In a buried PVC main, most leak energy lay below 50 Hz and faded with distance along the pipe [@hunaidi]. Noise comes mainly from turbulence in the escaping jet. It does not always grow with pressure, because one small drilled hole became almost silent when its jet turned laminar [@papastefanou]. '
  'In another laboratory test, raising the pressure from 2.8 to 4.2 bar increased leak vibration 5.5 times [@shekofteh]. The usable frequency band also depends on the soil, the pipe and the sensor [@scussel]. This is a reason not to carry a fixed threshold from one field to the next.')
p('Leaks have been measured from the ground surface. On a 50 mm PVC pipe buried 0.5 m deep, accelerometers recorded a 3 mm leak, and the signal levelled off beyond about 0.8 m [@salmazo]. A thesis using geophones and accelerometers found that a survey of vibration level alone worked only near the leak and without a strong competing source. It failed on a rig where a hose was louder than the leak [@iwanaga]. Acoustic location has also been used on farm pipelines. On a buried PVC irrigation main in Japan, a listening survey and a tracer gas pointed to nearly the same place, and digging there found a leaking joint [@morioka].')
h2('2.2 Detectors on unfamiliar pipes')
p('Accuracy looks better than it should when pieces of one recording appear in both training and test data [@wu]. Across several water networks, differences in pipe material and diameter hindered direct reuse of a detector, although retraining with some local data recovered high accuracy [@wang]. '
  'An independent code repository, not peer reviewed, audits the dataset used here. It reports balanced accuracy of 0.51 for hydrophones on an unseen layout, close to chance [@leakaudit]. We therefore do not claim to be the first to see this gap. Our addition is to compare the size of each change across three sensor types.')
h2('2.3 Pressure as a control')
p('Comparing one fixed sensor before and during pressurisation is established in acoustic emission testing of buried oil pipelines [@kourousis]. Laboratory studies compare leak and no-leak spectra at one position [@butterfield], including at the ground surface [@salmazo]. Patent documents describe deliberate pressure changes in utility networks [@kamstrup] and comparing noise with a valve open and closed [@valve].')
p('There is also a warning. When the pump on a sewage main stopped, the line fell below atmospheric pressure and drew air or fluid in through the leak, which then made noise [@forcemain]. A line at rest is not automatically quiet.')
p('In a limited search of the web, a literature index and patent pages, we found no published test that records a buried irrigation line from the ground under pressure and at rest, then compares each marker with the median of its own line. This was not a systematic review or a legal patent search.')

h1('3. Laboratory data and methods')
h2('3.1 Recordings')
p('We used the public recordings of Aghashahi, Sela and Banks [@data, datapaper], made on a 47 m PVC rig arranged as a branched and then a looped network. We formed 40 scenarios from two layouts, four demand settings and five states. The states are an intact pipe, a circumferential crack, a longitudinal crack, a gasket leak and an orifice leak. Each scenario has two hydrophones, two accelerometers and two dynamic pressure sensors. For hydrophones we used the recordings with added background noise, because quiet versions exist for only two of the four demands. No geophone or soil was involved.')
h2('3.2 Features and detector')
p('We split the first 30 seconds of each file into one-second frames, measured the power in nine bands from 8 to 3,800 Hz and kept the median over the frames, in decibels. Six sensors give 54 features per scenario. The detector labels a scenario with the state, leaking or intact, of its nearest training example by Euclidean distance. '
  'We held out one demand setting at a time, then one layout, then every scenario that shared either with the test. We tried eight detectors and report one of the two that tied for best when only demand was new. The repository holds all the results.')
h2('3.3 Size of a change')
p('For two scenarios <i>x</i> and <i>y</i> with <i>n</i> features, we define the change in sound as')
p('d(x, y) = √[ mean<sub rise="2" size="6">i</sub> (x<sub rise="2" size="6">i</sub> − y<sub rise="2" size="6">i</sub>)² ]&nbsp;&nbsp;&nbsp;&nbsp;(1)', EQ)
p(f'in dB per feature. We measured it for {A["leak"]["pairs"]} pairs that differ only by a leak, {A["demand"]["pairs"]} intact pairs that differ only in demand and {A["layout"]["pairs"]} intact pairs that differ only in layout. Each leak pair is then set against the layout pair at the same demand. '
  'We designed this analysis after seeing the detector fail, so it is exploratory. The 32 comparisons share four layout pairs and are not independent. We therefore report counts and no significance test.')

h1('4. Laboratory results')
h2('4.1 The detector failed on a new layout')
table([['Not seen in training', 'Training size', 'Leaks found', 'False alarms', 'Balanced accuracy']] +
      [[label, size, f'{near[k]["detected"]}/32', f'{near[k]["false_alarms"]}/8', per(near[k]['balanced_accuracy'])] for k, label, size in
       [('demand', 'Demand', 30), ('layout', 'Layout', 20), ('both', 'Layout and demand', 15)]] + [['Always signal a leak', '–', '32/32', '8/8', '50%']],
      [.36, .15, .15, .15, .19], '<font name="Bold">Table 1.</font> Nearest-neighbour detector on the same 40 scenarios.', (1, 2, 3, 4))
p('The detector found nearly every leak in all three tests, but on a new layout it did little better than an alarm that never stops (Table 1). Removing overall loudness from each sensor did not change the count of seven. '
  'All 40 nearest neighbours in the demand test came from the same layout as the query. The training set also shrinks between rows, and four in five training examples are leaks, so a neighbour picked at random would raise about six false alarms in eight. We cannot put the drop down to layout alone.')
h2('4.2 Layout moved the sound more than a leak')


def strip(d):
    left, right, top = 62, COL - 34, 6
    X = lambda v: left + (right - left) * v / 24
    for row, (key, label) in enumerate([('leak', 'Leak'), ('demand', 'Demand'), ('layout', 'Layout')]):
        mid = top + 22 + row * 45
        d.text(0, mid + 1, label, 8.4, 'Bold')
        d.text(0, mid + 11, f'{A[key]["pairs"]} pairs', 7.2, color=GRAY)
        placed = []
        for v in sorted(A['values'][key]):
            for lane in (0, 1, -1, 2, -2, 3, -3, 4, -4):
                if all(q != lane or abs(X(v) - X(u)) > 5.1 for u, q in placed):
                    break
            placed.append((v, lane))
            d.dot(X(v), mid + lane * 4.6, 2.2, BLUE if key == 'layout' else PALE)
        m = X(A[key]['median'])
        d.line(m, mid - 16, m, mid + 16, INK, 1.3)
        d.text(COL, mid + 3, f'{A[key]["median"]:.1f}', 9, 'Bold', align='r')
        d.line(left, mid + 22, right, mid + 22)
    for v in range(0, 25, 6):
        d.text(X(v), top + 146, str(v), 7.2, color=GRAY, align='c')
    d.text((left + right) / 2, top + 157, 'Change in sound, dB per feature', 7.4, color=GRAY, align='c')
    d.text(COL, top + 146, 'median', 7.2, color=GRAY, align='r')


figure(167, strip, '<font name="Bold">Figure 1.</font> Change in the spectra of all six sensors when one condition changes. Each dot is one pair of scenarios and the vertical line is the median.')
p(f'The median change was {one(A["leak"]["median"])} dB for a leak, {one(A["demand"]["median"])} dB for demand and {one(A["layout"]["median"])} dB for layout (Figure 1). Layout exceeded the leak in {A["layout_exceeds_leak"]} of {N} comparisons. '
  f'The count was {over(BR)} of 16 in the branched network and {over(LO)} of 16 in the looped one, where leaks moved the spectra further from the intact recording. That does not mean they were louder. On one accelerometer every leak in the looped network was quieter than the intact pipe. The four leaks at each demand share one intact recording, so we cannot say why the two layouts differ.')
names = [('all', 'All six'), ('shape', 'Loudness removed'), ('hydrophone', 'Hydrophones'), ('accelerometer', 'Accelerometers'), ('pressure', 'Pressure')]
table([['Sensors', 'Leak', 'Demand', 'Layout', 'Layout larger', 'Same leak']] +
      [[label, one(shift[k]['leak']['median']), one(shift[k]['demand']['median']), one(shift[k]['layout']['median']), f'{shift[k]["layout_exceeds_leak"]}/32', f'{shift[k]["check"]["same_leak_layout_exceeds"]}/32'] for k, label in names],
      [.29, .11, .15, .13, .17, .15], '<font name="Bold">Table 2.</font> Median change in dB, and how often layout exceeded the leak. “Same leak” compares two layouts that carry the same leak.', (1, 2, 3, 4, 5))
p(f'The headline count compares intact pipes. We also asked what happens when both layouts carry the same leak. The count fell to {A["check"]["same_leak_layout_exceeds"]} of {N}, and for hydrophones it fell from 32 to {shift["hydrophone"]["check"]["same_leak_layout_exceeds"]}. '
  'For accelerometers it rose from 18 to 25. Pressure sensors were the most consistent, at 31 and 28. With all six sensors the direction holds. For hydrophones it does not, because layout exceeded the leak in fewer than half of the matched comparisons. For accelerometers a change in demand moved the sound more than a change in layout.')
p(f'No condition was recorded twice. Two different leaks in the same pipe already differed by a median of {one(A["check"]["between_leaks"]["median"])} dB. We cannot say how much of the {one(A["leak"]["median"])} dB leak effect, or of the {one(A["layout"]["median"])} dB layout effect, is ordinary variation between recordings.')
h2('4.3 An old reference was not enough')
p(f'Local intact recordings at other demands did not repair the detector. Correcting each sensor with the average offset missed {offset["missed"]} of 32 leaks, and a vote over three corrections missed {vote["missed"]}. A detector built only from local intact recordings did best with hydrophones. It found {local["detected"]} of 32 leaks with {local["false_alarms"]} false alarms in 8. '
  'Such a reference still mixes demand with leakage. This motivates a reference taken minutes later, at the same spot, after changing only the valves and the pressure.')

h1('5. The pressure–rest survey')
h2('5.1 Procedure')


def scene(d):
    d.canv.drawImage(ImageReader('docs/survey.jpg'), 0, 0, COL, COL / 2)


figure(COL / 2, scene, '<font name="Bold">Figure 2.</font> The proposed survey, drawn by computer. The recorder is enlarged 2.4 times and the line is shortened. No unit has been built.')
bullets(['Mark the line every 1.2 m and clear the route for other buried services.',
         'Shut the outlets with the inlet open. Read the meter. Steady flow into a closed line points to leakage or to a valve that does not seal.',
         'Plant the sensor at a marker and record 60 seconds under pressure.',
         'Shut the inlet, release the pressure and check that the gauge reads zero. Record 60 seconds at rest without touching the sensor.',
         'Repeat at each marker, then compute the score below.'], True)
p('Let P<sub rise="2" size="6">m</sub> and R<sub rise="2" size="6">m</sub> be the levels in dB at marker <i>m</i> under pressure and at rest. The score is')
p('S<sub rise="2" size="6">m</sub> = (P<sub rise="2" size="6">m</sub> − R<sub rise="2" size="6">m</sub>) − median<sub rise="2" size="6">j</sub>(P<sub rise="2" size="6">j</sub> − R<sub rise="2" size="6">j</sub>)&nbsp;&nbsp;&nbsp;&nbsp;(2)', EQ)
p('Dig at the marker with the highest score, if it passes a threshold fixed in advance. If contact with the soil acts as a fixed gain and the recorder’s own noise is negligible, the first subtraction cancels it. Steady background then adds nothing to the score, but it can still hide a quiet leak. The second subtraction removes what the whole line shares. The threshold carries over from other lines, so Section 6 tests it on farms that were not used to set it. Both recordings are made without flow, so a healthy fitting that hisses during irrigation should be silent in each.')
p('Subtracting a baseline is common in structural monitoring, where a known weakness is that conditions drift between readings [@mariani]. The two recordings should therefore be minutes apart, and their order should alternate during testing.')
h2('5.2 What the recorder must achieve')
p('We simulated 24 m lines with markers every 1.2 m, using 2,000 lines per condition. Leaks and fittings lose 20 log<sub rise="2" size="6">10</sub>(r) dB with distance <i>r</i>, plus soil absorption at 80 Hz (pipe 0.45 m deep, wave speed 180 m/s, quality factor 8). Their strengths varied independently from 5 to 20 dB above a quiet background at 1 m. A pump added 6 to 20 dB at the start of the line in every state and faded by 4.5 dB per metre. Flow added 3 dB along the line. Sensor contact varied between markers with a standard deviation of 4 dB and was the same for every recording at one marker. Each recording also varied at random. The standard deviation of that variation is the spread in Figure 3. Every one of these values is an assumption.')
p('Three reading rules saw the same lines. They were one recording while irrigating, compared with markers 1.5 to 6 m away, irrigating minus rest, and pressure minus rest. The last two are compared with the median of the line. Each threshold was set on 10,000 other intact lines to raise an alarm on about one in a hundred. A leak counted as located if the flagged marker lay within one spacing of it.')


def curves(d):
    left, right, top, bottom = 24, COL - 4, 8, 118
    X = lambda v: left + (right - left) * v / 6
    Y = lambda v: bottom - (bottom - top) * v
    for v in (0, .5, 1):
        d.line(left, Y(v), right, Y(v))
        d.text(left - 4, Y(v) + 2.5, f'{100 * v:.0f}%', 7.2, color=GRAY, align='r')
    for key, color, dash in [('single', PALE, ()), ('irrigating', GRAY, (3, 2)), ('held', BLUE, ())]:
        points = [(X(r['repeat']), Y(r[key]['located'])) for r in plan['repeat']]
        for a, b in zip(points, points[1:]):
            d.line(*a, *b, color, 1.6, dash)
        for q in points:
            d.dot(*q, 2, color)
    d.text(X(3.25), Y(.83), 'Pressure minus rest', 7.8, 'Bold', BLUE)
    d.text(X(.42), Y(.3), 'Irrigating minus rest', 7.8, 'Bold', GRAY)
    d.text(X(.42), Y(.09), 'One recording', 7.8, 'Bold', GRAY)
    for v in range(7):
        d.text(X(v), bottom + 11, str(v), 7.2, color=GRAY, align='c')
    d.text((left + right) / 2, bottom + 22, 'Spread of one recording (standard deviation), dB', 7.4, color=GRAY, align='c')


figure(142, curves, '<font name="Bold">Figure 3.</font> Simulated share of leaks located. All sound levels are assumed, so this sets a target for the recorder and does not predict accuracy.')
noisy = row('repeat', 'repeat', 1.5)
quiet = row('loudness', 'leak', -5)['held']['located']
p(f'Repeatability decided the outcome (Figure 3). The survey located {per(held(1.5))} of leaks at a 1.5 dB spread, {per(held(2))} at 2 dB and {per(held(3))} at 3 dB. Comparing irrigation with rest raised an alarm on {per(noisy["irrigating"]["fitting_alarms"])} of lines with a noisy but healthy fitting. Pressure minus rest did so on {per(noisy["held"]["fitting_alarms"])}, because the model assumes that fittings are silent without flow. '
  f'Loudness set a second limit. For a leak 5 dB below the background at 1 m, the survey located {per(quiet)}. The strict threshold has a cost. A looser one would find more leaks at a given spread but would not survive the farm test in Section 6.')

h1('6. How the method could be proved wrong')
p('Each stage has a limit that is fixed before its data are collected. Failing any of them stops the work, and a negative result would be published.')
table([['Stage', 'Test', 'Stop if'],
       ['Bench', '30 pairs of recordings of an unchanged source, sensor untouched', 'The spread of one recording may exceed 2 dB (upper 95% limit)'],
       ['Test line', '20 buried leaks at positions unknown to the surveyor', 'Fewer than 15 are located'],
       ['Healthy fitting', '20 runs with a fitting that is noisy during flow, outlets shut, no leak', 'Any run raises an alarm'],
       ['Farms', '29 intact lines checked by someone who has not seen the recordings', 'Any line raises an alarm']],
      [.2, .43, .37], '<font name="Bold">Table 3.</font> Planned tests and stopping rules.')
p('Fifteen of 20 rules out a true success rate of one half or less at the 5% level. No alarm on 29 intact lines rules out a true false alarm rate of 10% or more at the same level. No alarm in 20 runs rules out 15% or more at the healthy fitting. On the bench, the spread of one recording is the standard deviation of the paired differences divided by √2, and 1.5 dB or less over 30 pairs meets the limit. '
  f'A survey with the simulated alarm rate of {100 * noisy["held"]["intact_alarms"]:.1f}% would pass the farm test about {100 * (1 - noisy["held"]["intact_alarms"]) ** 29:.0f} times in 100, so a sound method could still fail it. '
  'The bench test comes first because it supplies the repeat recordings that the laboratory dataset lacks.')

h1('7. Limitations')
bullets(['<b>One rig.</b> All laboratory evidence comes from one apparatus with two layouts and eight intact scenarios.',
         '<b>Different sensors.</b> The recordings were made on or in the pipe. They cannot show what a geophone would record through soil.',
         '<b>Exploratory analysis.</b> We chose the comparison after seeing the detector fail.',
         '<b>No repeats.</b> Neither the leak effect nor the layout effect can be separated from variation between recordings. The layout effect rests on four pairs and includes anything else that changed when the rig was rebuilt.',
         '<b>Assumed simulation.</b> The model uses one frequency band, uniform soil and normal errors. It assumes that sensor contact cancels exactly, and ignores reflections, resonance and wind gusts.',
         '<b>Quiet leaks.</b> A leak can escape without much noise, so a flat survey does not prove that a line is intact.',
         '<b>Rest may not be quiet.</b> A draining line, trapped air or suction can keep a leak sounding after the inlet closes.'])

h1('8. Conclusion')
p('On one laboratory rig, moving to a new pipe layout changed the sound more than most leaks did, and a detector trained on the old layout raised alarms on intact pipe. The size of the effect, and for hydrophones its direction, depends on the sensor and on how the comparison is made. '
  'Instead of asking a detector to generalise from one pipe to another, the proposed survey compares each marker with itself and each line with itself. Whether this works in soil is unknown. The first test needs one recorder and an unchanged source.')

h1('Data, code and disclosure')
p('The derived features, code, results and notebooks are public in the <a href="https://github.com/Wassimply/project-alma" color="' + BLUE + '">project repository</a>. The source recordings are licensed CC BY 4.0. No farm has taken part.')
p('Claude, an AI model made by Anthropic, was used for analysis code, literature search and drafting. This is a working preprint and has not been peer reviewed.')
