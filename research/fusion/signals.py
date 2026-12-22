"""Read the three Tromino velocity channels and estimate ambient H/V spectra."""
import hashlib
import re
import zipfile
from pathlib import Path

import numpy as np
from scipy.signal import detrend

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / 'data/cache/fusion'
OUT = ROOT / 'results/groundwater/fusion'
F = np.geomspace(.6, 40, 64)


def check(path, expected):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'md5').hexdigest() != expected:
            raise ValueError(f'Unexpected version of {path.name}')


def spectrum(velocity, fs=128):
    # Exclude instrument start/end transients. Independent 20 s windows.
    width = fs * 20
    a = velocity[width:-width]
    n = len(a) // width
    if n < 6 or not np.isfinite(a).all():
        raise ValueError('short or nonfinite trace')
    win = a[:n*width].reshape(n, width, 3)
    win = detrend(win, axis=1, type='constant')
    power = abs(np.fft.rfft(win*np.hanning(width)[None, :, None], axis=1))**2
    freq = np.fft.rfftfreq(width, 1/fs)
    # Smooth powers over log frequency before taking RMS horizontal / vertical.
    weights = np.exp(-.5 * (np.log(np.maximum(freq, 1e-6)[None, :]/F[:, None])/.09)**2)
    smooth = np.einsum('ij,kjc->kic', weights, power, optimize=True)
    good = (smooth > 0).all(axis=(1, 2))
    if good.sum() < 6:
        raise ValueError('too few live windows')
    hv = np.sqrt(smooth[good, :, :2].mean(axis=2)/smooth[good, :, 2])
    return np.median(hv, axis=0), len(hv)


def extract():
    check(CACHE/'tug.csv', '278a4c558789416a7b760284c3cf09e6')
    check(CACHE/'tug.zip', '2390cb3bdb3037fbf09fbccfbf9a83f7')
    traces = {}
    with zipfile.ZipFile(CACHE/'tug.zip') as z:
        for name in z.namelist():
            if not name.endswith('.dat'):
                continue
            site = name.split('/')[-2]
            data = z.read(name)
            head, values = data.split(b'[mm/s]', 1)
            units, values = values.split(b'\n', 1)
            assert units.count(b'[mm/s]') == 2
            channels = 3 + units.count(b'[g]')
            if not re.search(rb'Sampling rate:\s+128 Hz', head) or not re.search(rb'NS\s+EW\s+Z\s+', head):
                raise ValueError(name)
            v = np.fromstring(values.decode('ascii'), sep=' ').reshape(-1, channels)[:, :3]
            curve, count = spectrum(v)
            traces[site] = np.r_[count, curve]
    if len(traces) != 139:
        raise ValueError('unexpected number of sites')
    np.savez_compressed(CACHE/'spectra.npz', **traces)
    print(len(traces), 'traces processed,', int(sum(a[0] for a in traces.values())), 'windows')


if __name__ == '__main__':
    extract()
