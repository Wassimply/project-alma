"""Rebuild the compact CC BY feature table from the publisher's v1 Download All ZIP."""
import argparse
import csv
import hashlib
import io
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ARCHIVES = {
    'Hydrophone': 'd070b62306e1146072bc6929c64203af95e2a1df21a52ce6d93fe1a75395a38d',
    'Accelerometer': '8d6b3aa2daa8aa1378cb4cd52058b764b9abe335d3f1972921e050ba4e9f9ed4',
    'Dynamic Pressure Sensor': '763823c41373312513e225bb742b8e6d01f9e47bb4e9127d7f73256ee32525f6',
}
EDGES = (8, 16, 32, 64, 125, 250, 500, 1000, 2000, 3800)
SECONDS = 30


def read_signal(name, data):
    if name.endswith('.raw'):
        # Publisher's reader specifies mono, signed little-endian PCM32.
        return np.frombuffer(data, dtype='<i4').astype(float) / 2**31, 8000
    table = pd.read_csv(io.BytesIO(data), encoding='utf-8-sig')
    time = table['Sample'].to_numpy()
    # Check the full sample grid, allowing decimal rounding in the CSV.
    rate = round((len(time) - 1) / (time[-1] - time[0]))
    if rate not in (25600, 51200) or not np.allclose(
            time, np.arange(len(time)) / rate, rtol=0, atol=1e-6):
        raise ValueError(f'Review time grid for {name}, estimated {rate} Hz')
    return table['Value'].to_numpy(), rate


def spectrum(signal, rate):
    """One feature vector per recording, never one training row per window."""
    if len(signal) < rate * SECONDS or not np.isfinite(signal).all():
        raise ValueError(f'Invalid signal, duration {len(signal)/rate:.3f} s')
    x = signal[:rate * SECONDS].reshape(SECONDS, rate)
    window = np.hanning(rate)
    fft = np.fft.rfft((x - x.mean(axis=1, keepdims=True)) * window, axis=1)
    power = 2 * np.abs(fft)**2 / (rate * (window @ window))
    # One-second windows give 1 Hz bins. No DC or Nyquist bins enter the features.
    bands = [np.median(power[:, a:b].sum(axis=1)) for a, b in zip(EDGES, EDGES[1:])]
    if min(bands) <= 0:
        raise ValueError('No energy in a band')
    return [f'{v:.5f}' for v in 10 * np.log10(bands)]


def inner_rows(stream):
    with zipfile.ZipFile(stream) as inner:
        for member in sorted(inner.namelist()):
            if member.endswith('/') or '/Background Noise/' in member:
                continue
            path = Path(member)
            layout, state, flow, *noise, sensor = path.stem.split('_')
            if path.suffix != ('.raw' if sensor.startswith('H') else '.csv'):
                raise ValueError(member)
            data = inner.read(member)
            signal, rate = read_signal(member, data)
            yield [layout, state, flow, noise[0] if noise else '-', sensor,
                   member, hashlib.sha256(data).hexdigest(), len(signal), rate,
                   *spectrum(signal, rate)]


def extract(archive):
    rows = []
    with zipfile.ZipFile(archive) as outer:
        for name, expected in ARCHIVES.items():
            source, = [m for m in outer.namelist() if Path(m).name == name + '.zip']
            with tempfile.TemporaryFile() as f, outer.open(source) as src:
                digest = hashlib.sha256()
                while block := src.read(2**20):
                    f.write(block)
                    digest.update(block)
                if digest.hexdigest() != expected:
                    raise ValueError(f'Source changed: {source}')
                f.seek(0)
                rows.extend(inner_rows(f))
            print(name, 'verified and processed', flush=True)
    if len(rows) != 280 or len({r[6] for r in rows}) != len(rows):
        raise ValueError('Expected 280 unique source files')
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator='\n')
    writer.writerow(['layout', 'state', 'flow', 'noise', 'sensor', 'source', 'sha256',
                     'samples', 'rate', *[f'db_{a}_{b}' for a, b in zip(EDGES, EDGES[1:])]])
    writer.writerows(sorted(rows))
    return buffer.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = extract(args.archive)
    path = HERE / 'features.csv'
    if args.write:
        path.write_text(result)
    elif result != path.read_text():
        raise ValueError('Derived features differ')
    print('280 labeled sensor files checked')
