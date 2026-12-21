"""Fit small acoustic leak detectors with grouped evaluation. Standard library only."""
import argparse
import csv
import hashlib
from itertools import product
import json
import math
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
TABLE = HERE / 'features.csv'
RESULTS = HERE.parents[1] / 'results' / 'pipes'
LAYOUTS = ('BR', 'LO')
FLOWS = ('ND', '0.18 LPS', '0.47 LPS', 'Transient')
STATES = ('NL', 'CC', 'LC', 'GL', 'OL')
SENSORS = ('H1', 'H2', 'A1', 'A2', 'P1', 'P2')
BANDS = ('db_8_16', 'db_16_32', 'db_32_64', 'db_64_125', 'db_125_250',
         'db_250_500', 'db_500_1000', 'db_1000_2000', 'db_2000_3800')
# Each method is fixed before splitting. No evaluation labels enter the feature vector.
MODELS = ('always', 'level', 'H', 'A', 'P', 'all', 'shape', 'nearest', 'nearest_shape')
SPLITS = ('layout', 'demand', 'both')


def load(path=TABLE):
    data = {k: {} for k in product(LAYOUTS, FLOWS, STATES)}
    hashes = set()
    with path.open() as f:
        for row in csv.DictReader(f):
            k = row['layout'], row['flow'], row['state']
            s, n = row['sensor'], row['noise']
            target = s + ('_quiet' if n == 'NN' else '')
            if (k not in data or s not in SENSORS or target in data[k]
                    or n not in (('NN', 'N') if s.startswith('H') else ('-',))):
                raise ValueError(f'Unexpected condition {k}, {s}, {n}')
            digest = row['sha256']
            if len(digest) != 64 or digest in hashes:
                raise ValueError('Missing or repeated audio fingerprint')
            hashes.add(digest)
            rate = int(row['rate'])
            if int(row['samples']) < 30 * rate or rate != (8000 if s[0] == 'H' else 25600):
                raise ValueError('Review sampling grid')
            x = tuple(float(row[b]) for b in BANDS)
            if not all(map(math.isfinite, x)):
                raise ValueError('Non-finite band')
            data[k][target] = x
    for k, channels in data.items():
        quiet = {'H1_quiet', 'H2_quiet'} if k[1] in ('ND', 'Transient') else set()
        if set(channels) != set(SENSORS) | quiet:
            raise ValueError(f'Incomplete scenario {k}')
    return data


def features(channels, model, quiet=False):
    if model not in MODELS:
        raise ValueError(model)
    values = []
    for s in SENSORS:
        if model in ('H', 'A', 'P', 'level') and s[0] != ('H' if model == 'level' else model):
            continue
        bands = channels[s + ('_quiet' if quiet and s[0] == 'H' else '')]
        if model == 'level':
            values.append(10 * math.log10(sum(10 ** (x / 10) for x in bands)))
        elif model in ('shape', 'nearest_shape'):
            center = fmean(bands)
            values.extend(x - center for x in bands)
        else:
            values.extend(bands)
    return (fmean(values),) if model == 'level' else tuple(values)


def fit(samples, model):
    """Return a signed margin. Positive favors inspection. Ties favor no alarm."""
    if model == 'always':
        return lambda _: 1.0
    classes = [[], []]
    for channels, leak in samples:
        classes[int(leak)].append(features(channels, model))
    if not all(classes):
        raise ValueError('Both classes required')
    if model not in ('nearest', 'nearest_shape'):
        classes = [[tuple(map(fmean, zip(*group)))] for group in classes]

    def margin(channels):
        x = features(channels, model)
        intact, leak = [min(math.dist(x, template) for template in group) for group in classes]
        return intact - leak
    return margin


def folds(keys, split):
    if split not in SPLITS:
        raise ValueError(split)
    axes = {'layout': (0,), 'demand': (1,), 'both': (0, 1)}[split]
    groups = sorted({tuple(k[i] for i in axes) for k in keys})
    for g in groups:
        train = [k for k in keys if all(k[i] != v for i, v in zip(axes, g))]
        test = [k for k in keys if all(k[i] == v for i, v in zip(axes, g))]
        yield '/'.join(g), train, test


def metrics(rows):
    tp = sum(r['leak'] and r['alarm'] for r in rows)
    fp = sum(not r['leak'] and r['alarm'] for r in rows)
    positives = sum(r['leak'] for r in rows)
    negatives = len(rows) - positives
    recall = tp / positives
    specificity = 1 - fp / negatives
    return dict(detected=tp, leaks=positives, missed=positives-tp, false_alarms=fp,
                controls=negatives, recall=recall, specificity=specificity,
                balanced_accuracy=(recall+specificity)/2, accuracy=(tp+negatives-fp)/len(rows))


def evaluate(data, model, split, noise=None):
    if noise is not None and (model != 'H' or noise not in ('quiet', 'noisy')):
        raise ValueError('Noise diagnostic uses hydrophones only')
    rows, scores = [], {}
    for group, train, test in folds(list(data), split):
        predict = fit([(data[k], k[2] != 'NL') for k in train], model)
        block = []
        for k in test:
            channels = data[k]
            if noise:
                if 'H1_quiet' not in channels:
                    continue
                if noise == 'quiet':
                    channels = {s: channels[s+'_quiet'] for s in ('H1', 'H2')}
            value = predict(channels)
            block.append(dict(fold=group, layout=k[0], flow=k[1], state=k[2],
                              leak=k[2] != 'NL', alarm=value > 0, margin=round(value, 6)))
        if block:
            scores[group] = metrics(block)
            rows.extend(block)
    return dict(**metrics(rows), folds=scores, predictions=rows)


def commissioned(data):
    """Only references from other flows may correct the target layout."""
    outputs = {m: [] for m in ('vote', 'shift')}
    for group, train, test in folds(list(data), 'both'):
        source, target = train[0][0], test[0][0]
        refs = [k for k in train if k[2] == 'NL']
        offsets = []
        for k in refs:
            anchor = target, k[1], 'NL'
            if anchor in test or k[0] != source or len(refs) != 3:
                raise ValueError('Invalid calibration split')
            offsets.append({s: tuple(a-b for a, b in zip(data[k][s], data[anchor][s]))
                            for s in SENSORS})
        mean = {s: tuple(map(fmean, zip(*(o[s] for o in offsets)))) for s in SENSORS}
        predict = fit([(data[k], k[2] != 'NL') for k in train], 'nearest')
        for k in test:
            def shifted(o):
                return predict({s: tuple(x+d for x, d in zip(data[k][s], o[s]))
                                for s in SENSORS})
            votes = [shifted(o) > 0 for o in offsets]
            for m, alert in [('vote', sum(votes) >= 2), ('shift', shifted(mean) > 0)]:
                outputs[m].append(dict(fold=group, layout=k[0], flow=k[1], state=k[2],
                                       leak=k[2] != 'NL', alarm=alert,
                                       reference_votes={r[1]: v for r, v in zip(refs, votes)}))
    return {m: dict(**metrics(rows), predictions=rows) for m, rows in outputs.items()}


def local_reference(data, model):
    """One-class detector trained only on three other intact flows at this layout."""
    rows = []
    for k, channels in data.items():
        refs = [features(data[k[0], flow, 'NL'], model) for flow in FLOWS if flow != k[1]]
        radius = max(min(math.dist(x, y) for j, y in enumerate(refs) if j != i)
                     for i, x in enumerate(refs))
        x = features(channels, model)
        distance = min(math.dist(x, ref) for ref in refs)
        rows.append(dict(layout=k[0], flow=k[1], state=k[2], leak=k[2] != 'NL',
                         alarm=distance > radius, distance=round(distance, 6),
                         radius=round(radius, 6)))
    return dict(**metrics(rows), predictions=rows)


def report():
    data = load()
    return dict(features_sha256=hashlib.sha256(TABLE.read_bytes()).hexdigest(),
                local={m:local_reference(data, m) for m in ('all','H','A','P')},
                calibration=commissioned(data), scenarios=len(data), channels=sum(map(len, data.values())),
                splits={s: {m: evaluate(data, m, s) for m in MODELS} for s in SPLITS},
                noise={n: evaluate(data, 'H', 'layout', n) for n in ('noisy', 'quiet')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = report()
    for name, models in [*result['splits'].items(), ('matched', result['noise']), ('commissioned', result['calibration']), ('local',result['local'])]:
        print(name, '          hits  false alarms  balanced accuracy')
        for model, m in models.items():
            print(f"{model:14} {m['detected']:2}/{m['leaks']}   {m['false_alarms']}/{m['controls']}           {m['balanced_accuracy']:.1%}")
    path = RESULTS / 'scores.json'
    if args.write:
        path.write_text(json.dumps(result, indent=2) + '\n')
    elif result != json.loads(path.read_text()):
        raise ValueError('Stored results differ from grouped evaluation')
