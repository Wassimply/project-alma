"""Build and execute the offline audit notebook with the invoking Python environment."""

import json
import os
import sys
import tempfile
from pathlib import Path

import nbformat as nb
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "notebooks/12_field_benchmarks.ipynb"
book = nb.v4.new_notebook()
book.metadata.kernelspec = {"name": "python3", "language": "python", "display_name": "Python 3"}


def md(s):
    book.cells.append(nb.v4.new_markdown_cell(s.strip()))


def code(s):
    book.cells.append(nb.v4.new_code_cell(s.strip()))


md("""# ALMA · Study 08
## Which measurements help us find water?

We test groundwater discovery and salinity screening separately. The practical measure is how many successes a method selects for a fixed number of attempts. The results below come from open field records and a GPT-6.3 Astra API study. Every comparison is retrospective.

[Methods and source register](../research/fieldbench/README.md) · [Design](../research/fieldbench/PROTOCOL.md) · [Kenya transfer rules](../research/fieldbench/KENYA.md)

This notebook recomputes the selections, uncertainty and sensitivity checks from saved results. No network, credentials, raw well coordinates or model runtime are needed. The full fitting scripts are linked above.""")
code("""import json
from pathlib import Path
import numpy as np
import pandas as pd
from IPython.display import Image, display
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p/'results/groundwater/fieldbench').is_dir())
out = root/'results/groundwater/fieldbench'
def read(name):
    return json.loads((out/(name+'.json')).read_text())
bench = read('benchmarks')
api = read('astra/summary')
external = read('astra/transfer')
tracks = read('astra/tracks')
for k in ['california_em', 'madagascar', 'pair_checks']:
    bench[k] = api[k]
ke = read('kenya')
au = read('australia')['australia']
sensitivity = read('sensitivity')
display(Image(filename=str(out/'shortlists.png'),width=830))""")
md("""## 1 · Reconstruct the shortlists

Keep groups with at least four known outcomes. Give each method the same quota of a quarter rounded up. Break ties with a seeded permutation. For near-equal scores the original full precision picks are authoritative. Each site belongs to one test fold. The Bagoué groups are artificial because locations were masked.""")
code("""def audit(name, expected):
    df = pd.read_csv((out/'astra' if name=='california_em' else out)/(name+'.csv'))
    assert df.groupby('area').fold.nunique().max() == 1
    df = df[df.eligible].copy()
    n = df.groupby('area').size()
    assert n.min() >= 4
    rows = []
    for key, stats in expected['methods'].items():
        picks = df[key+'_pick']
        assert picks.groupby(df.area).sum().eq((n+3)//4).all()
        hits = int(df.loc[picks,'outcome'].sum())
        assert hits == stats['wins'] and picks.sum() == stats['selected']
        rows.append([name, key, len(df), int(df.outcome.sum()), int(picks.sum()), hits,
                     round(stats['gain_per_100'], 1)])
    return rows
rows = []
for name in ['bagoue','california','california_em','maysan','maysan_unflagged']:
    rows.extend(audit(name,bench[name]))
for name, result in [('australia',au),('transfer',read('transfer')),
                     ('bagoue_above_one',sensitivity['ablation']['above_one'])]:
    rows.extend(audit(name,result))
results = pd.DataFrame(rows,columns=['survey','method','eligible','positive','picks','hits','gain per 100'])
results[results.survey.isin(['bagoue','bagoue_above_one'])]""")
md("""## 2 · What explains the electrical result?

The zero or missing fracture index almost separates dry from producing records by itself. We challenged the result by removing that index, then the ohmic-area calculation. A separate test held out each rock class and excluded training rows with the same masked coordinate or width–magnitude pair. None of these is a new geographic survey.""")
code("""print('Fracture index by positive reported flow')
display(pd.DataFrame(sensitivity['ablation']['sfi']['zero_by_flow']))
c = read('challenge')['electrical']
display(pd.DataFrame({key:{name:f"{row['wins']}/{row['selected']}" for name,row in group['methods'].items()}
                      for key,group in c.items()}).fillna('—'))
print('The second outcome is reported discharge above 1 cubic metre per hour.')""")
md("""## 3 · Salinity in Maysan and California

We compare existing wells against 2,000 mg/L of reported total dissolved solids. Check whether using depth, two satellite seasons or electrical readings increases the number selected within that limit. The California-to-Iraq test applies the fixed terrain model without retraining.""")
code("""display(results[results.survey.isin(['maysan','maysan_unflagged','california_em','transfer'])])
print('Maysan gain with known depth relative to the five-well method')
print('The random tie expectation for the five-well reference is',
      round(sensitivity['ties']['maysan']['nearby_5']['tie_mean'],2),'qualifying wells.')
d = pd.read_csv(out/'maysan.csv').query('eligible').copy()
d['extra'] = (d.depth_pick.astype(int)-d.nearby_5_pick.astype(int))*d.outcome
by_area = d.groupby('area').agg(extra=('extra','sum'), n=('depth_pick','sum'))
draw = np.random.default_rng(82026).integers(len(by_area),size=(10000,len(by_area)))
gain = 100*by_area.extra.to_numpy()[draw].sum(1)/by_area.n.to_numpy()[draw].sum(1)
ci = np.percentile(gain,[2.5,97.5])
np.testing.assert_allclose(ci,bench['maysan']['methods']['depth']['interval'])
print('95% area interval per 100 tests', ci.round(1))""")
md("""## 4 · Does the method travel?

The Australian model uses development records only. Kenya is a separate historical survey. A dry status may be recorded after construction. Our uncertainty check resamples areas and compares the same picks budget. The Kenyan TDS check uses the lab's ppm scale and remains separate from the Iraqi mg/L comparison.""")
code("""display(results[results.survey=='australia'])
print('Kenyan status evidence', {k:ke['audit'][k] for k in ('attempts','known_positive','dry_strict','dry_hole_wording')})
for name in ['status','chemistry','known_depth']:
    print(name,ke[name]['eligible'],'eligible')
    display(pd.DataFrame(ke[name]['methods']).T[['wins','selected','groups','interval']])
print('Status gain bounds including unknowns',np.round(ke['status']['methods']['australia']['unknown_bounds_per_100'],1))
print('JICA drilling audit',sensitivity['kenya'])""")
md("""## 5 · How Astra received the recordings

The audio requests contained sampled ground velocity converted to PCM WAV, with one gain per station, mean removal and accelerated playback. The original three axes were played in sequence. Additional Madagascar requests sent three separate files of equal duration. The chart requests instead showed the horizontal-to-vertical spectral ratio from the same ten minutes. These are tests of signal interpretation. The reference was derived from the same recording.

[First comparison](../research/fieldbench/astra/DESIGN.md) · [New York check](../research/fieldbench/astra/TRANSFER.md) · [Separate channels](../research/fieldbench/astra/TRACKS.md)""")
code("""from collections import Counter
import hashlib
counts = Counter()
tokens = np.zeros(2, dtype=int)
writes = 0
fingerprints = set()
for prefix in ['', 'transfer_', 'tracks_']:
    plan = read('astra/'+prefix+'plan')
    responses = read('astra/'+prefix+'responses')
    assert responses['plan'] == hashlib.sha256((out/'astra'/(prefix+'plan.json')).read_bytes()).hexdigest()
    for t, r in zip(plan['tasks'], responses['rows'], strict=True):
        assert r['model'] == plan['model'] == 'gpt-6.3-astra'
        assert (r['task'],r['file']) == (t['task'],t['file'])
        assert r['sha256'] not in fingerprints
        fingerprints.add(r['sha256'])
        counts[r['task']] += 1
        writes += r['usage']['input_tokens_details']['cache_write_tokens']
        tokens += [r['usage'][k] for k in ['input_tokens','output_tokens']]
print('GPT-6.3 Astra requests', len(fingerprints), dict(counts))
print('Input and output tokens', *tokens)
print('Estimated standard API cost in USD', round((tokens @ np.array([8,40]) + 2*writes)/1e6,2))""")
md("""### Plot versus audio on matched stations

Compare the original maximum with two additional rules that ignore endpoints. The extra rules were chosen after inspecting the Madagascar results and before scoring New York. A hit means a peak within 20% of the reference. The two regions have different recording systems and geology.""")
code("""methods = ['audio_hz','curve_hz','maximum','interior','prominence']
for file, key in [('jangany','jangany'),('new_york','ny')]:
    d = pd.read_csv(out/'astra'/(file+'.csv'))
    ratio = d[methods].div(d.reference,axis=0)
    agree = (ratio-1).abs() <= .2
    assert agree.sum().to_dict() == external[key]['agree']
    diff = agree.curve_hz.astype(int) - agree.maximum.astype(int)
    omit = [diff[d.region!=k].mean() for k in d.region.unique()]
    np.testing.assert_allclose([min(omit),max(omit)], external[key]['contrasts']['maximum']['leave_one'])
    print(file, len(d), 'stations. Agreement counts by survey or line')
    display(agree.groupby(d.region).sum().assign(n=d.groupby('region').size()))
    display(pd.DataFrame({'within 20%':agree.sum(), 'median octave error':np.log2(ratio).abs().median()}))
record = pd.read_csv(out/'astra/madagascar.csv')
assert (record.samples / record.hz == 1200).all()
for name in ['peak_250','peak_600','peak_1200','audio_hz','curve_hz']:
    within = int(((record[name]/record.processed_hz - 1).abs() <= .2).sum())
    assert within == bench['madagascar'][name]['within_20pct']
    print(name,within,'of',len(record))
three = pd.read_csv(out/'astra/tracks.csv')
for key in ['axes_600','axes_1200']:
    count = int(((three[key]/three.processed_hz-1).abs() <= .2).sum())
    assert count == tracks[key]['within_20pct']
    print(key, count, 'of',len(three))
display(Image(filename=str(out/'recordings.png'),width=830))""")
md("""### Does the order of the two electrical sections matter?

The experimental unit is a pair of wells. Reversing the order checks stability. On this smaller dataset we can also compare the same target cells with the simple higher-resistivity rule. Predicting relative salinity differs from selecting wells below a concentration threshold.""")
code("""p = pd.read_csv(out/'astra/pair_checks.csv')
assert p.valid.all() and not p.tie.any()
assert (p.groupby('pair').size()==2).all()
pairs = p.groupby('pair')[['right','centre_rule','learner']].mean()
assert pairs.right.mean() == api['pair_checks']['right']
assert int(p.read_cells.sum()) == api['pair_checks']['exact_cells']
consistent = int((p.groupby('pair').chose_A.sum()==1).sum())
assert consistent == api['pair_checks']['consistency']
print('Consistent choices', consistent, 'of', len(pairs))
display(pairs.agg(['count','mean']))
print('Restricted to pairs scored in the same test fold')
display(pairs.dropna().agg(['count','mean']))
display(results[results.survey=='california_em'])""")
md("""## 6 · The break-even calculation

An alternative becomes more expensive per success once its total campaign cost divided by reference cost exceeds the ratio of successes. Those totals include the cost of screening every candidate, unsuccessful work and confirmation tests. The extra budget here is illustrative. Price quotes and reliable independent gains are still required.""")
code("""extra_cost = .10  # Change this fraction to test another scenario.
for place, row in [('Kenya',ke['status']['methods']['australia']),
                   ('Maysan depth',bench['maysan']['methods']['depth']),
                   ('Bagoué vs width × magnitude',c['positive_groups']['methods']['grouped_learner'])]:
    n,b = row['wins'],row['reference_wins']
    print(f"{place}  |  break-even premium {n/b-1:.1%}  |  cost per success changes by {(1+extra_cost)*b/n-1:+.1%}")""")
md(
    """**Decision.** Seek an independent, geolocated electrical campaign with dry attempts and pre-drilling measurements. Check the depth finding in a separate MENA water-quality inventory. A field campaign in Tunisia remains deferred."""
)
for i, cell in enumerate(book.cells):
    cell["id"] = f"fieldbench-{i:02}"
if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=ROOT / "data/cache/round8") as tmp:
        p = Path(tmp) / "kernels" / "python3"
        p.mkdir(parents=True)
        (p / "kernel.json").write_text(
            json.dumps(
                {
                    "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
                    "display_name": "Python 3",
                    "language": "python",
                }
            )
        )
        os.environ.update(JUPYTER_PATH=tmp, JUPYTER_RUNTIME_DIR=tmp, IPYTHONDIR=tmp, MPLCONFIGDIR=tmp)
        NotebookClient(
            book,
            timeout=120,
            kernel_name="python3",
            resources={"metadata": {"path": str(ROOT)}},
            record_timing=False,
        ).execute()
    nb.validate(book)
    nb.write(book, OUT)
    print(OUT.name, len(book.cells), "cells executed")
