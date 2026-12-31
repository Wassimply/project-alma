import {publications} from '../public/publications.js';
import {withAnalytics} from './analytics.js';
// Generate independent, printable research pages from the published score files.
import { readFileSync, writeFileSync } from 'node:fs';
const repo = 'https://github.com/Wassimply/project-alma';
const web = 'https://wassimply.github.io/project-alma/';
const root = new URL('../', import.meta.url);
const json = (k) => JSON.parse(readFileSync(new URL('results/groundwater/' + k + '.json', root)));
const land = json('landscape/flow');
const arid = json('arid/sealed').sets,
  dry = arid.drylands;
const poolLabel = (label, set) =>
  label + ' · ' + set.wells_in_scored_squares.toLocaleString('en-US') + ' scored';
const aridRows = (set, keys) =>
  keys.map(([name, key]) => rank(name, set.methods[key].inside / 100));
const aridMain = [
  ['New York model, unchanged', 'ny_transfer'],
  ['Position only', 'position'],
  ['Study 05 recipe', 'study05'],
  ['New method', 'new'],
];
const fusion = json('fusion/summary'),
  raw = json('raw/summary'),
  local = json('raw/local');
const st = json('duration/stability'),
  test = json('duration/holdout'),
  depth = json('duration/audit'),
  shuffle = json('duration/shuffle');
const percent = (x) => (100 * x).toFixed(1) + '%';
const median = (a) => a.sort((x, y) => x - y)[Math.floor(a.length / 2)];
const rank = (name, v) => [name, 100 * v, percent(v)];
const areas = ['tug', 'spring', 'oneonta'],
  places = ['Tug Hill', 'Springville', 'Oneonta'];
const zones = ['combined', 'enfield', 'newfield', 'fallcreek', 'salmon'],
  names = ['All pairs', 'Enfield', 'Newfield', 'Lower Fall Creek', 'Salmon River'];
const tones = ['TAMR', 'TATN', 'THTN'];
const wells = ['New York well records', 'https://data.ny.gov/d/6gke-uhe4'];
const usgs = (label, id) => [label, 'https://doi.org/10.5066/' + id];
const notes = ['07_groundwater_fusion', '08_raw_ground_motion', '09_duration_and_transfer', '10_landscape'];
const chart = (tab, rows) => ({ tab, rows });
const sensing = json('fieldbench/astra/transfer');
const tracks = json('fieldbench/astra/tracks');
const quality = json('fieldbench/astra/summary').pair_checks;
const counts = (name, hits, total) => [name, 100 * hits / total, hits + '/' + total];
function resonanceChart(place, group) {
  const a = group.agree;
  return chart(place, [
    counts('Astra · audio', a.audio_hz, group.n),
    counts('Highest value', a.maximum, group.n),
    counts('Highest interior peak', a.interior, group.n),
    counts('Peak prominence', a.prominence, group.n),
    counts('Astra · frequency plot', a.curve_hz, group.n),
  ]);
}
const tunis = json('study09/quality_checks').oussja_missing;
const ghana = json('study10/ghana').transfer;
const ethiopia = json('study11/web');
if (!Number.isFinite(ethiopia.scale) || ethiopia.scale <= 0 ||
    !ethiopia.charts.length || ethiopia.charts.some(({rows}) => !rows.length ||
      rows.some(([,n]) => !Number.isFinite(n) || n < 0 || n > ethiopia.scale))) {
  throw new Error('Study 11 needs chart values within the published scale.');
}
if (ethiopia.sources.some(([,url]) => new URL(url).protocol !== 'https:')) {
  throw new Error('Study 11 external sources must use HTTPS.');
}

function flowChart(label, s) {
  return chart(label, [
    rank('Terrain and drainage', s.map),
    rank('Astra · electrical plot', s.profile),
    rank('Astra · plot and terrain', s.landscape),
    rank('Astra + electrical ranks', s.hybrid),
    rank('Map + electrical model', s.combined),
    rank('Electrical regression', s.numeric),
    rank('Lower layer-3 resistivity', s.resistivity),
  ]);
}
export const studies = [
  {
    slug: 'study-01',
    study: '01',
    place: 'Tug Hill, New York',
    folder: 'fusion',
    book: 0,
    title: 'Can ground motion improve an estimate of well flow?',
    lead: 'Across three geographic groups, adding local ground vibration spectra to satellite imagery and geological maps reduced the model’s average log error by 12%.',
    caption: 'Mean absolute error in log flow · lower is better',
    scale: 1.2,
    charts: ['pooled', 'north', 'middle', 'south'].map((key, i) =>
      chart(
        ['All 20 wells', 'North', 'Middle', 'South'][i],
        [
          ['Maps + imagery', 'astra_satellite_geology'],
          ['With vibrations', 'astra_fusion'],
          ['Random forest¹', 'fusion'],
        ].map(([title, m]) => {
          const x = fusion[key].scores[m].log_mae;
          return [title, x, x.toFixed(4)];
        }),
      ),
    ),
    foot: '¹ The random forest used all three inputs. A shorter bar indicates a closer estimate of measured flow.',
    sections: [
      [
        'How we tested it',
        'We matched USGS seismic stations to 20 producing wells within 250 m. GPT-6.3 Astra received Landsat imagery, mapped surface materials and, in one condition, a chart of horizontal versus vertical ground motion. Each geographic test group had a one-kilometre buffer from training examples.',
      ],
      [
        'Where it helped',
        'Adding the vibration chart reduced average error from 0.9521 to 0.8379 on the natural log of one plus flow in US gallons per minute. Estimates improved at 13 wells. Swapping the recordings between sites raised error in each of three follow-up checks.',
      ],
      [
        'Can it pick the stronger well?',
        'The model put the higher-flow well first in just 53.7% of 54 unequal pairs. The random forest achieved a slightly smaller average error. Study 02 tested whether using audio directly could help the model rank sites.',
      ],
    ],
    sources: [usgs('USGS · Tug Hill', 'P9WBXE5F'), wells, ['Full pilot report', web + 'tug-hill.html']],
  },
  {
    slug: 'study-02',
    study: '02',
    place: 'Three New York aquifers',
    folder: 'raw',
    book: 1,
    title: 'Does the signal travel across aquifers?',
    lead: 'At Tug Hill, the audio model correctly ranked 75% of well pairs. The result fell close to chance at Springville and below chance at Oneonta.',
    caption: 'Share of well pairs ranked correctly · higher is better',
    charts: [
      chart(
        'Astra audio',
        areas.map((k, i) => rank(places[i], raw[k].results.raw.concordance)),
      ),
      chart(
        'Regional model',
        areas.map((k, i) => rank(places[i], local[k].results.mapped_rain.concordance)),
      ),
      chart(
        'Combined ranks',
        areas.map((k, i) => rank(places[i], local[k].results.blend.concordance)),
      ),
    ],
    foot: 'The vertical line marks chance at 50%. The regional model used additional local wells, geology, coordinates and historical precipitation.',
    sections: [
      [
        'From charts to audio',
        'We took the middle 250 seconds of three synchronized velocity tracks at each station. We played them 125 times faster for GPT-6.3 Astra, keeping the relative amplitudes of the three axes. We reversed the presentation order and averaged the two rankings.',
      ],
      [
        'The transfer test',
        'We reused the original 20 Tug Hill wells and added 12 at Springville and 17 at Oneonta. At Tug Hill, examples came from other parts of the same area. For both new surveys the examples came entirely from Tug Hill. Across the two new areas the audio model earned 79 of 182 points, or 43.4%.',
      ],
      [
        'What changed',
        'We also changed the prompt to optimize ranking. Study 01 targeted estimation error. A later audit found a column parsing error in two Oneonta files. Excluding them moves the original 38.6% to 41.1%. The transfer conclusion holds.',
      ],
    ],
    sources: [usgs('USGS · Springville', 'P9IJEDA2'), usgs('USGS · Oneonta', 'P92NSO7T'), wells],
  },
  {
    slug: 'study-03',
    study: '03',
    place: 'Tamra, Tataouine and Thala',
    folder: 'duration',
    book: 2,
    title: 'How long should we record ground motion?',
    lead:
      'Across three Tunisian stations, 29-minute recordings reduced disagreement between repeated measurements by ' +
      percent(st.median_relative_drop) +
      ' compared with 4 minutes 10 seconds.',
    caption: 'Difference between repeat measurements · lower is better',
    scale: 0.13,
    charts: [null, ...tones].map((id, i) =>
      chart(
        ['All stations', 'Tamra', 'Tataouine', 'Thala'][i],
        ['250', '600', '1740'].map((sec, j) => {
          const v = median(st.days.filter((r) => !id || id === r.station).map((r) => r[sec]));
          return [['4 min 10 s', '10 min', '29 min'][j], v, v.toFixed(3)];
        }),
      ),
    ),
    foot: 'Each bar shows the median absolute difference in log horizontal-to-vertical vibration ratios across station-days. The reported reduction uses paired differences for each station and date.',
    sections: [
      [
        'Nine station-days',
        'We used the Tunisian seismic network’s three-axis recordings from 2 January, 2 May and 2 August 2014. After excluding incomplete intervals, we compared adjacent half-hours within 50 complete hours. The longer recordings gave steadier measurements on all nine station-days.',
      ],
      [
        'What the ground revealed',
        'We checked a separate geological question against 21 reported borehole depths in New York. Lower peak resonance correctly identified deeper bedrock in ' +
          percent(depth.combined['1740'].concordance) +
          ' of 66 within-survey pairs, compared with 71.2% for short windows. Only Lower Fall Creek improved with duration.',
      ],
      [
        'A starting point for Tunisia',
        'The station archive has no matched drilling outcomes. With local examples at 29 New York wells, longer audio reduced Astra’s ranking score by 2.1 percentage points on average. Two Oneonta recordings had a column parsing error. The original flow comparison is provisional. The Tunisian measurements used a separate reader.',
      ],
    ],
    sources: [
      ['GEOFON · Tunisia', 'https://geofon.gfz.de/waveform/archive/network.php?ncode=TT'],
      ['USGS · H/V method', 'https://water.usgs.gov/ogw/bgas/hvseismic/'],
      ['Station results', repo + '/blob/main/results/groundwater/duration/stability.json'],
    ],
  },
  {
    slug: 'study-04',
    study: '04',
    place: 'Four new surveys · New York',
    folder: 'duration',
    book: 2,
    title: 'Can we rank flow at 50 unseen wells?',
    lead: 'Maps ranked 62.0% of well pairs correctly. Adding a bedrock depth estimate from a short vibration sample raised that score to 65.2%. The 29-minute version scored 61.5%.',
    caption: 'Share of well pairs ranked correctly · higher is better',
    charts: zones.map((k, i) =>
      chart(
        names[i],
        [
          ['Maps alone', 'map_matched'],
          ['Maps + 4 min 10 s', 'depth_250'],
          ['Maps + 29 min', 'depth_1740'],
          ['Astra audio only', 'astra'],
        ].map(([label, key]) => rank(label, test.scores[k][key].concordance)),
      ),
    ),
    foot: 'Chance is 50%. The map and depth models used the same training wells. The pooled score weights each pair equally. Lower Fall Creek supplied 199 of the 325 pairs.',
    sections: [
      [
        'A blind comparison',
        'We saved predictions before retrieving the 50 measured flow rates. The regional model used coordinates, geology and historical precipitation. We excluded training wells within 1,250 m of any candidate station. Each depth estimate used a calibration from other survey areas.',
      ],
      [
        'How much did the recording add?',
        'The planned 29-minute comparison missed our criterion. The shorter sample helped in three areas. In a follow-up check, we shuffled the inferred depths within each area 20,000 times while keeping the maps fixed. Random assignments matched or beat the short-window score ' +
          percent(shuffle['250'].fraction_ge) +
          ' of the time. The gain needs replication.',
      ],
      [
        'What this means for water security',
        'Every test well produced water. Pairs share wells, and readings came from nearby stations up to 250 m away. A prospective test at the drilling point, including dry and saline outcomes, is needed to measure the chance of finding usable water.',
      ],
    ],
    sources: [
      wells,
      usgs('Enfield', 'P9ZFTDFY'),
      usgs('Newfield', 'P9N6AZ4E'),
      usgs('Lower Fall Creek', 'P13MDJSF'),
      usgs('Salmon River', 'P946DA5G'),
    ],
  },
  {
    slug: 'study-05',
    study: '05',
    place: 'New York · 3,016 held-out wells',
    folder: 'landscape',
    book: 3,
    title: 'Can the shape of the land help us rank wells?',
    lead: 'Terrain, geology and drainage improved flow rankings in nine of ten areas. Among the top-ranked tenth of wells, 34.4% reached 20 US gallons per minute, compared with 25.2% for the earlier model’s top tenth and 20.8% overall.',
    caption: 'Share of well pairs ranked correctly · 50% is chance',
    charts: [
      chart('All 3,016 wells', [
        rank('Earlier maps', land.ranked_correctly.earlier[0] / 100),
        rank('Landscape model', land.ranked_correctly.new[0] / 100),
      ]),
      ...[
        ['flows_never_held_by_alma', '2,072-well check'],
        ['without_orange', 'Without Orange'],
      ].map(([key, tab]) =>
        chart(tab, [
          rank('Earlier maps', land.checks[key].earlier / 100),
          rank('Landscape model', land.checks[key].new / 100),
        ]),
      ),
      ...Object.entries(land.by_area).map(([area, v]) =>
        chart(
          (area === 'nyc_longisland' ? 'NYC + Long Island' : area[0].toUpperCase() + area.slice(1)) +
            ' · ' +
            v.wells,
          [rank('Earlier maps', v.earlier / 100), rank('Landscape model', v.new / 100)],
        ),
      ),
    ],
    foot: 'We compared 833,721 pairs with different flows within the same areas. The gain from unrounded scores was 4.3 percentage points (95% interval +2.1 to +6.4), resampling 2.5 km blocks. Franklin was the exception.',
    sections: [
      [
        'A larger test',
        'The training pool contained 107,077 wells. One exceeded the flow cutoff. The earlier model used location and surface geology. Older files already contained 944 test flows. Excluding those wells, the new model gained 5.2 points. Without Orange, which contributed about half the pairs, the gain was 2.9 points.',
      ],
      [
        'What helped',
        'Radar elevation helped describe the landscape. Adding satellite image features gave an uncertain 0.8-point gain. Ground recordings showed no added flow benefit in a separate 60-site check. The depth and resonance tests missed their targets.',
      ],
      [
        'Where to test next',
        'With local flow records available, averaging log flow from five nearby test wells scored 61.3%. Using only distant training wells, that method scored 50.8%. A model using globally available inputs scored 54.2% in a later New York check. Tunisia is the proposed next test. These rankings do not predict the probability of finding water.',
      ],
    ],
    sources: [
      wells,
      ['Full working paper', web + 'ALMA-prospectivity.pdf'],
      ['Study plan', repo + '/blob/main/research/landscape/PLAN.md'],
      ['Checks and corrections', repo + '/tree/main/research/landscape#corrections'],
    ],
  },
  {
    slug: 'study-06',
    study: '06',
    place: 'South Australia · 15,953 sealed dryland wells',
    title: 'Does the method hold up in dry country?',
    lead: 'Retrained on South Australian drylands, the method ranked 56.3% of well pairs correctly inside areas it had never seen, one point above the Study 05 recipe. In truly arid country no method beat chance, and the New York model did not transfer.',
    caption: 'Share of well pairs ranked correctly inside a 50 km area · 50% is chance',
    charts: [
      chart(poolLabel('Drylands', dry), aridRows(dry, aridMain)),
      chart(poolLabel('Arid', arid['arid (index under 0.2)']), aridRows(arid['arid (index under 0.2)'], aridMain)),
      chart(poolLabel('Semi-arid', arid['semi-arid (0.2 to 0.5)']), aridRows(arid['semi-arid (0.2 to 0.5)'], aridMain)),
      chart(poolLabel('All sealed wells', arid['all sealed wells']), aridRows(arid['all sealed wells'], aridMain)),
      chart(poolLabel('Drilled 2019 or later', arid['drylands, drilled 2019 or later']), aridRows(arid['drylands, drilled 2019 or later'], [
        ['Study 05 recipe', 'study05'],
        ['New method', 'new'],
        ['New method plus 2018 satellite', 'new_plus_satellite'],
      ])),
    ],
    foot: `The dryland pool held 15,953 wells. Of these, 15,871 contributed within 49 eligible areas. The gain over the Study 05 recipe was ${dry.new_minus['new - study05'][0].toFixed(1)} percentage points (95% range +${dry.new_minus['new - study05'][1].toFixed(1)} to +${dry.new_minus['new - study05'][2].toFixed(1)}), resampling whole areas. Predictions were locked before the sealed wells were scored, and they were scored once.`,
    sections: [
      [
        'A new place, sealed in advance',
        'We split 107,146 South Australian well records by position into 50 km squares. The method was developed on 241 squares and scored once on 88 sealed squares. A further 88 squares remain unread for a test designed with a hydrogeologist. The model trained in New York, applied unchanged, scored 50.0%. The Study 05 recipe retrained on local wells scored 55.3%.',
      ],
      [
        'What helped',
        'Airborne geophysics, relief measured over 10 to 50 km, state geology and a more robust learner added a little. Rock attributes that blind AI readers assigned to 552 rock-unit descriptions added about a third of a point. Of the wells the new method placed in the best tenth of an area, 37.7% were in that area’s best fifth by yield, compared with 35.3% for the Study 05 recipe and 30.8% for position alone.',
      ],
      [
        'What did not',
        'Vegetation cover across seasons and decades gave an uncertain 0.5-point gain. Satellite image features from 2018 added 1.8 points overall but only 0.3 points (−0.7 to +1.4) on wells drilled after the imagery, so the picture may show irrigation from existing bores. It stays out of the main method. An AI reader asked to judge 300 pairs of sites directly matched the trained model and did not beat it.',
      ],
      [
        'Why the gain is fragile',
        'An independent check reproduced every score. It also found that three areas hold half the wells. Without the largest area the gain is 0.9 points and its range includes zero. Most scored wells lie in semi-arid farming country. Across 2,098 of the 2,175 arid wells in 30 eligible areas the new method scored 51.6% (48.5 to 55.1). One training seed was used. These rankings do not predict the probability of finding water, and they do not show the method works in MENA.',
      ],
    ],
    sources: [
      ['Methods and independent check', repo + '/tree/main/research/arid'],
      ['Scores', repo + '/tree/main/results/groundwater/arid'],
      ['Study plan and changes', repo + '/blob/main/research/arid/PLAN.md'],
      ['South Australian well records', 'https://www.waterconnect.sa.gov.au/Systems/GD/Pages/Default.aspx'],
    ],
  },
  {
    slug: 'study-08',
    study: '08',
    place: 'Madagascar, New York and California',
    folder: 'fieldbench',
    title: 'How multimodal AI reads ground vibrations',
    lead: 'We gave GPT-6.3 Astra the same ten minutes of ground motion in two forms. It matched the reported resonance at 137 of 160 stations using frequency plots and at 17 using audio. A numerical peak rule matched 133.',
    scale: 100,
    caption: 'How often did each method match the reported frequency?',
    charts: [
      resonanceChart('New York · 122 stations', sensing.ny),
      resonanceChart('Madagascar · 38 stations', sensing.jangany),
      chart('Separate audio tracks', [
        counts('One file · 10 min', sensing.jangany.agree.audio_hz, 38),
        counts('Three files · 10 min', tracks.axes_600.within_20pct, 38),
        counts('Three files · 20 min', tracks.axes_1200.within_20pct, 38),
        counts('Frequency plot · 10 min', sensing.jangany.agree.curve_hz, 38),
      ]),
    ],
    foot: 'Each bar counts estimates within 20% of a published resonance frequency. This measures how well the method reads ground motion. Water yield requires a separate test against drilling records.',
    sections: [
      [
        'What Astra received',
        'A seismometer records up-and-down, north-south and east-west motion. In one request, Astra received all three axes in sequence as accelerated WAV audio. In a second, it saw a graph comparing horizontal and vertical motion at each frequency. We also sent the three axes as separate recordings in Madagascar.',
      ],
      [
        'The strongest comparison',
        'A simple rule picks the peak that stands out most from its surroundings. It matched 34 of 38 peaks in Madagascar, one more than Astra. In New York, Astra matched 104 of 122 and the rule matched 99. The five-station lead depended on which surveys we included.',
      ],
      [
        'A separate salinity test',
        `In California, Astra used electrical survey images to choose the less saline well in ${quality.both_correct} of ${quality.pairs} pairs. It kept the same choice when we reversed every pair. A simple resistivity rule scored 15.5 out of 24 with half credit for ties. Asked to shortlist 14 wells under a specific salinity limit, Astra missed all three that qualified.`,
      ],
      [
        'What this means for MENA',
        'A low-cost recorder could preserve three channels and produce a plot for review. The next test is to compare those measurements with a reference instrument and link them to independent drilling outcomes, including dry holes. The surveys here used professional instruments.',
      ],
    ],
    sources: [
      ['Working paper (PDF)', 'study-08.pdf'],
      ['Notebook 12', repo + '/blob/main/notebooks/12_field_benchmarks.ipynb'],
      ['Methods and reproduction', repo + '/tree/main/research/fieldbench/astra'],
      ['Predictions and results', repo + '/tree/main/results/groundwater/fieldbench/astra'],
      ['All data sources', repo + '/blob/main/research/fieldbench/SOURCES.md'],
      ['Jangany recordings', 'https://doi.org/10.5281/zenodo.12570786'],
      usgs('California survey', 'F7G44PKR'),
    ],
  },
  {
    slug: 'study-09',
    study: '09',
    place: 'MENA and Africa',
    folder: 'study09',
    title: 'Choosing where to look for groundwater in MENA and Africa',
    lead: 'In Tunisia’s Oussja plain, 12 of the 16 deepest wells met our conductivity screen. Two exceeded it and two had no reading. A model trained in Iraq could at best match this simple rule.',
    scale: 100,
    caption: 'Oussja · How many of 16 selected wells met the conductivity screen?',
    charts: [
      ...[['Confirmed', 'lower'], ['If all missing pass', 'upper']].map(([label, bound]) =>
        chart(label, [['Deepest first','deeper'],['Highest elevation','higher'],['Iraq model · relative depth','relative_depth'],['Shallowest first','shallower']].map(
          ([name,key]) => counts(name, tunis.hits[key][bound], tunis.quota)
        ))
      ),
    ],
    foot: 'We used a research threshold of 3,000 µS/cm. The two views show the bounds created by missing measurements. Conductivity alone cannot establish drinking-water safety.',
    sections: [
      ['Separate questions for a field team', 'A survey team may need to decide where to drill, which boreholes to develop or which existing wells to sample. These decisions need different observations. We scored each separately across seven countries.'],
      ['Where site rankings remain uncertain', 'In Tanzania we linked 16 drilling attempts to earlier soundings. Nine encountered water, three were dry and four were unresolved. The missing outcomes could change the order of methods.'],
      ['What electrical measurements could add', 'In Côte d’Ivoire a simple electrical rule selected 21 of 21 wells above 1 m³/h, tied with several trained models. Study 10 asks whether an electrical measurement also helps rank higher flows across districts in Ghana.'],
    ],
    sources: [
      ['Working paper (PDF)', 'study-09.pdf'],
      ['Next experiment · Study 10', 'study-10.html'],
      ['Report notebook', repo + '/blob/main/notebooks/18_study09_report.ipynb'],
      ['Methods and sources', repo + '/tree/main/research/study09'],
      ['Benchmark results', repo + '/tree/main/results/groundwater/study09'],
    ],
  },
  {
    slug: 'study-10',
    study: '10',
    place: 'Ghana, Kenya and Iraq',
    folder: 'study10',
    title: 'Can electrical surveys help rank borehole flow?',
    lead: 'Across 46 producing wells in northern Ghana, a simple electrical rule ranked the higher-flow well first 84.9% of the time on average across two districts. All 12 wells it shortlisted reached 60 litres per minute in an initial flow test.',
    caption: 'How often did each method rank the higher-flow well first?',
    charts: [
      flowChart('District average', ghana.macro),
      ...Object.entries(ghana.districts).map(([district, data]) =>
        flowChart(district, Object.fromEntries(Object.entries(data.scores).map(([key,v]) => [key, v.concordance])))
      ),
    ],
    foot: 'We compared wells within each district and gave both districts equal weight. A random order averages 50%. All these wells yielded water. The experiment tells us about initial flow, leaving dry-hole risk and sustained yield open.',
    sections: [
      ['What made the difference?', 'The original Ghana study identified fractured bedrock as a possible source of water. In its data, wells with lower apparent electrical resistivity in that layer tended to produce more. Of 12 shortlist places, the rule filled all 12 with wells at or above 60 L/min. Terrain and drainage alone found four. A random draw would average 6.5.'],
      ['Where AI helped less', 'GPT-6.3 Astra saw anonymous plots of two interpreted layers. We withheld coordinates and outcomes. The reader ranked pairs correctly 48.9% of the time. A regression trained on electrical values in the other district scored 84.4%. Combining their rankings reduced that to 71.1%.'],
      ['Could the rule work before drilling?', 'In Garu Tempane all 33 third-layer values also appear in the drill-log table. We cannot confirm that the interpretation was fixed before drilling. In Bawku West the thesis describes a separate electrical-only table. The rule scored 85.3% there on 16 wells. Both districts come from the same thesis.'],
      ['Kenya · Testing additional map layers', 'In Turkana, terrain alone selected 72 sites with reported yield in 81 picks. Adding drainage, rainfall, geology and mapped faults selected 68. Only four records explicitly described a dry hole, and 165 lacked a resolved outcome. That makes a drilling success rate impossible to estimate here.'],
      ['Kenya and Iraq · Returning to an existing well', 'In Lodwar, using the same site’s earlier conductivity reading reduced mean absolute error from 844 to 209 µS/cm compared with the median of other sites. Mosul showed a smaller, less certain gain across eight wells. These readings help plan repeat sampling.'],
      ['The next field test', 'We are looking for independently dated electrical surveys, the original expert ranking and all drilling outcomes, including failures. We would compare equal budgets for reaching water, sustaining flow and meeting local quality requirements.'],
    ],
    sources: [
      ['Working paper (PDF)', 'study-10.pdf'],
      ['Study 11 · Drilling records in Ethiopia', 'study-11.html'],
      ['Notebook 19', repo + '/blob/main/notebooks/19_study10_benchmark.ipynb'],
      ['Benchmark results', repo + '/tree/main/results/groundwater/study10'],
      ['Protocol and methods', repo + '/tree/main/research/study10'],
      ['Acheampong · KNUST thesis', 'https://ir.knust.edu.gh/server/api/core/bitstreams/2cfbf71f-e0fe-43bb-8899-65123fc22b14/content'],
      ['Contribute a survey', web + '#contribute'],
    ],
  },
  {
    slug: 'study-11',
    study: '11',
    place: 'Ethiopia',
    folder: 'study11',
    title: publications.find(p => p.id === 'study-11').title,
    cover: 'cover-11.jpg',
    lead: ethiopia.lead,
    caption: ethiopia.caption,
    scale: ethiopia.scale,
    charts: ethiopia.charts,
    foot: ethiopia.foot,
    sections: ethiopia.sections,
    sources: [
      ['Working paper (PDF)', 'study-11.pdf'],
      ['Notebook 20', repo + '/blob/main/notebooks/20_study11_ethiopia.ipynb'],
      ['Methods and evidence', repo + '/tree/main/research/study11'],
      ['Results', repo + '/tree/main/results/groundwater/study11'],
      ['Ethiopia protocol', repo + '/blob/main/research/study11/ETHIOPIA_PROTOCOL.md'],
      ['Original plan', repo + '/blob/main/research/study11/PLAN.md'],
      ['Study design', repo + '/blob/main/research/study11/DESIGN.md'],
      ...ethiopia.sources,
      ['Contribute a survey', web + '#contribute'],
    ],
  },
  {
    slug: 'tunisia-field',
    study: 'Next',
    place: 'Tunisia · Proposed field programme',
    folder: 'duration',
    title: 'A field test for usable groundwater in Tunisia',
    lead: 'Would adding ground measurements to existing maps help a community identify which proposed boreholes will deliver enough water at an acceptable salinity?',
    caption: 'Proposed recording session · before drilling',
    steps: [
      'Record three axes at the proposed drilling point for at least 30 minutes.',
      'Repeat on a subset of sites with both a reference instrument and the low-cost recorder.',
      'Save the full trace and log noise, sensor orientation, clock and location uncertainty.',
    ],
    foot: 'This is a proposed protocol. The earlier Tunisian recordings came from professional seismic stations.',
    sections: [
      [
        'Define success with local partners',
        'Agree on minimum flow and maximum salinity for the intended use before reviewing drilling results. Enrol consecutive planned boreholes, including unsuccessful attempts. Reserve a separate geographic area for testing.',
      ],
      [
        'Compare predictions fairly',
        'Save predictions from maps alone and from maps with ground motion before drilling. Add a separate resistivity comparison where coverage permits. Keep results hidden from drilling teams during validation.',
      ],
      [
        'Measure the outcome',
        'Record test flow, pumping duration, drawdown, conductivity, temperature and completion status. Separate dry holes from mechanical failures. Report missed productive wells, false positives and abstentions. Measure salinity independently.',
      ],
      [
        'Partner with ALMA',
        'We welcome Tunisian drilling teams, hydrogeologists and research groups with pre-drilling access and outcome records. Please share a description of your dataset first and keep private coordinates out of public issues.',
      ],
    ],
    sources: [
      ['Full protocol', repo + '/blob/main/research/duration/FIELD.md'],
      ['Contribute', web + '#contribute'],
    ],
  },
];

const escape = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;')
  .replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const anchors = (links) => links.map(([label, url]) => `<a href="${escape(url)}">${escape(label)} ↗</a>`).join('');
function plot(d) {
  if (d.steps) return `<ol>${d.steps.map((line) => `<li>${escape(line)}</li>`).join('')}</ol>`;
  const filters = d.charts.length > 1 ? `<div class="filters" role="group" aria-label="Change comparison">${d.charts.map(({ tab }, i) => `<button type="button" aria-pressed="${!i}">${escape(tab)}</button>`).join('')}</div>` : '';
  return `${filters}
  <div aria-live="polite">${d.charts.map(({ tab, rows }, i) => `<div class="chart" ${i ? 'hidden' : ''} aria-label="${escape(tab)}">${rows.map(([label, v, score]) => `<div class="row"><span>${escape(label)}</span><div class="track ${d.scale ? '' : 'chance'}"><i style="width:${((100 * v) / (d.scale ?? 100)).toFixed(2)}%"></i></div><strong>${escape(score)}</strong></div>`).join('')}</div>`).join('')}</div>`;
}
function page(d, index) {
  const doc = web + d.slug + '.html';
  const links =
    d.book === undefined
      ? d.sources
      : [
          [
            'Notebook ' + String(d.book + 7).padStart(2, '0'),
            repo + '/blob/main/notebooks/' + notes[d.book] + '.ipynb',
          ],
          ['Methods', repo + '/tree/main/research/' + d.folder],
          ['Scores', repo + '/tree/main/results/groundwater/' + d.folder],
          ...d.sources,
        ];
  const next = studies[index + 1];
  const back = d.slug === 'study-11' ? '<a href="study-10.html">← Study 10</a>' : '<a href="./#research">← Research</a>';
  const day = {'study-08':'29','study-09':'30','study-10':'31','study-11':'31'}[d.slug];
  const paper=publications.find(p=>p.id===d.slug);
  const date=day?'2026/12/'+day:'2026/12';
  const article = d.cover ? {
    '@context':'https://schema.org', '@type':'ScholarlyArticle', headline:paper.title, description:d.lead,
    author:{'@type':'Organization', name:paper.author}, datePublished:date.replaceAll('/', '-'),
    inLanguage:'en', url:doc, image:web+d.cover, encoding:{'@type':'MediaObject', contentUrl:paper.pdf, encodingFormat:'application/pdf'},
  } : null;
  const sharing = article ? `<meta property="og:type" content="article">
<meta property="og:title" content="${escape(paper.title)}">
<meta property="og:description" content="${escape(d.lead)}">
<meta property="og:url" content="${doc}"><meta property="og:image" content="${article.image}">
<meta name="twitter:card" content="summary">
<script type="application/ld+json">${JSON.stringify(article).replaceAll('<','\\u003c')}</script>` : '';
  const paperMeta = `<meta name="citation_title" content="${escape(paper.title)}"><meta name="citation_author" content="${paper.author}"><meta name="citation_publication_date" content="${date}"><meta name="citation_pdf_url" content="${paper.pdf}"><meta name="citation_language" content="en">`;
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${escape(d.title)} · Project ALMA</title><meta name="description" content="${escape(d.lead)}"><link rel="canonical" href="${doc}">${paperMeta}${sharing}<link rel="stylesheet" href="studies.css"><link rel="icon" href="mark.svg"></head>
<body><header><a class="logo" href="https://wassimply.github.io/project-alma/#home"><img src="mark.svg" alt="">ALMA</a><a href="./#research">Research</a><a href="./#papers">Papers</a><a href="${d.slug}.pdf" download>PDF ↓</a></header>
<main><div class="meta">${d.study === 'Next' ? 'Field protocol' : 'Study ' + d.study} &nbsp; / &nbsp; ${d.place}</div>
<h1>${escape(d.title)}</h1><p class="lead">${escape(d.lead)}</p>
<figure><figcaption>${escape(d.caption)}</figcaption>${plot(d)}<p>${escape(d.foot)}</p></figure>
${d.sections.map(([heading, text]) => `<section><h2>${escape(heading)}</h2><p>${escape(text)}</p></section>`).join('')}
<section class="links"><h2>Open materials</h2><div>${anchors(links)}<a href="publications.html">All publications ↗</a></div></section>
<p class="cite">Project ALMA &nbsp; / &nbsp; ${d.steps ? 'Proposed protocol' : day ? 'Working paper' : 'Research brief'} &nbsp; / &nbsp; December 2026<br><a href="${doc}">${doc}</a></p>
</main><footer>${back}<a href="${next ? next.slug + '.html' : './#contribute'}">${next ? next.title : 'Contribute to ALMA'} →</a></footer>
<script>
const buttons=document.querySelectorAll('.filters button'), charts=document.querySelectorAll('.chart');
buttons.forEach((b,i)=>b.onclick=()=>{buttons.forEach((a,j)=>{a.setAttribute('aria-pressed',i===j);charts[j].hidden=i!==j})});
</script></body></html>`;
}
export function buildStudies() {
  for (const [i, d] of studies.entries())
    writeFileSync(new URL('docs/' + d.slug + '.html', root), withAnalytics(page(d, i)));
  const css = readFileSync(new URL('public/studies.css', root), 'utf8').replace(
    /fonts\/[\w-]+\.woff2/g,
    (p) => 'data:font/woff2;base64,' + readFileSync(new URL('public/' + p, root)).toString('base64'),
  );
  const license = readFileSync(new URL('public/fonts/LICENSE.txt', root), 'utf8');
  writeFileSync(new URL('docs/studies.css', root), '/*' + license + '*/\n' + css);
  writeFileSync(new URL('docs/mark.svg', root), readFileSync(new URL('public/mark.svg', root)));
}
