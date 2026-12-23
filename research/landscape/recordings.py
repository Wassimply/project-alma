"""Read ground recordings, describe every resonance peak, and learn from expert picks which one marks bedrock."""

import concurrent.futures as cf
import re
import sys
import zipfile

import numpy as np
import pandas as pd
from scipy.signal import detrend, find_peaks, peak_prominences

from common import CACHE, OLD
from stations import fresh, key, known

F = np.geomspace(0.3, 60, 160)
LOW, HIGH = 8, 150  # the earlier method looks for the tallest peak between 0.39 and 43 Hz
LETTERS = "ABCDEFGHIJ"


def numbers(b):
    """Text table to an array. Exports carry 3 to 9 columns, so count them in the first row."""
    b = b.lstrip()
    n = len(b.split(b"\n", 1)[0].split())
    a = np.fromstring(b.decode("latin1"), sep=" ")
    return a[: len(a) // n * n].reshape(-1, n)


def parse(b):
    """North, east and vertical velocity, and the sampling rate, from either published layout."""
    if b"[mm/s]" in b[:200000]:
        head, rest = b.split(b"[mm/s]", 1)
        assert re.search(rb"Sampling rate:\s+128 Hz", head)
        assert re.search(rb"NS\s+EW\s+Z\s+", head)
        return numbers(rest.split(b"\n", 1)[1])[:, :3], 128.0
    head = b[:6000].decode("latin1")
    assert "SESAME ASCII" in head
    rate = float(re.search(r"SAMP_FREQ\s*=\s*([\d.]+)", head)[1])
    ids = [re.search(rf"CH{k}_ID\s*=\s*(\S+)", head)[1].upper() for k in range(3)]
    start = re.search(rb"#+\s*-*\s*\r?\n(?=\s*-?\d)", b)
    if not start:
        raise ValueError("no samples in the file")
    order = [
        next(i for i, name in enumerate(ids) if name.startswith(t))
        for t in (("N", "X"), ("E", "Y"), ("V", "Z"))
    ]
    return numbers(b[start.end() :])[:, order], rate


def curve(v, rate, seconds=20):
    """Median horizontal-to-vertical ratio over quiet 20 s windows, with its spread and halves."""
    w = int(rate * seconds)
    a = v[w:-w]
    n = len(a) // w
    if n < 6 or not np.isfinite(a).all():
        raise ValueError("too short")
    win = detrend(a[: n * w].reshape(n, w, 3), axis=1)
    power = abs(np.fft.rfft(win * np.hanning(w)[None, :, None], axis=1)) ** 2
    f = np.maximum(np.fft.rfftfreq(w, 1 / rate), 1e-6)
    k = np.exp(-0.5 * (np.log(f[None] / F[:, None]) / 0.07) ** 2)
    k /= k.sum(1, keepdims=True)
    s = np.einsum("ij,kjc->kic", k, power, optimize=True)
    s = s[(s > 0).all((1, 2))]
    loud = s.sum((1, 2))
    s = s[loud <= np.quantile(loud, 0.85)]  # footsteps and cars
    ratio = np.log(np.sqrt(s[:, :, :2].mean(2) / s[:, :, 2]))
    first, second = np.array_split(ratio, 2)
    level = np.log(np.median(s, 0)) / 2
    tallest = np.clip(ratio[:, LOW:].argmax(1) + LOW, 0, len(F) - 1)
    return dict(
        m=np.median(ratio, 0),
        sd=ratio.std(0),
        a=np.median(first, 0),
        b=np.median(second, 0),
        h=np.logaddexp(level[:, 0], level[:, 1]),
        v=level[:, 2],
        ns=np.median(0.5 * np.log(s[:, :, 0] / s[:, :, 2]), 0),
        ew=np.median(0.5 * np.log(s[:, :, 1] / s[:, :, 2]), 0),
        share=np.bincount(tallest, minlength=len(F)) / len(ratio),
    )


def one(job):
    path, name, survey, site = job
    try:
        with zipfile.ZipFile(path) as z:
            return survey, site, curve(*parse(z.read(name)))
    except (ValueError, AssertionError) as e:
        return survey, site, repr(e)


def archives(kind):
    if kind == "known":
        d, r = OLD / "duration", OLD / "raw"
        yield "tug", OLD / "fusion/tug.zip"
        yield "spring", r / "spring.zip"
        yield "fallcreek", d / "HVSR_LowerFallCreek_reports.zip"
        yield "newfield", d / "TMHVSRxx.zip"
        yield "salmon", d / "FHVSRXX.zip"
        yield from (("oneonta", p) for p in sorted(r.glob("*HVSR*.zip")))
        yield from (("enfield", p) for p in sorted(d.glob("TMHVSR[0-9]*.zip")))
    else:
        for p in sorted((CACHE / "recordings").glob("*/*.zip")):
            yield p.parent.name, p


def curves(kind):
    path = CACHE / f"curves_{kind}.pkl"
    if path.exists():
        return pd.read_pickle(path)
    jobs = []
    for survey, p in archives(kind):
        names = [n for n in zipfile.ZipFile(p).namelist() if "__MACOSX" not in n]
        names = [n for n in names if n.lower().endswith((".dat", ".saf"))]
        for n in names:
            alone = len(names) == 1 and "HVSR" in p.stem.upper()
            jobs.append((p, n, survey, key(p.stem if alone else n.split("/")[-2])))
    rows = []
    with cf.ProcessPoolExecutor() as pool:
        for survey, site, c in pool.map(one, jobs, chunksize=2):
            if isinstance(c, str):
                print("left out", survey, site, c)
            else:
                rows.append(dict(survey=survey, site=site, **c))
    c = pd.DataFrame(rows).drop_duplicates(["survey", "site"])
    s = known() if kind == "known" else fresh().drop(columns=["rock", "f_usgs"])
    c = c.merge(s, on=["survey", "site"]).reset_index(drop=True)
    c.to_pickle(path)
    return c


SHAPE = (
    "lf amp prom rank n pos rel width sd below above agree pa pb vdip hbump dirn share "
    "nlow nhigh lowamp highamp sharp"
).split()


def candidates(c):
    """Every peak of one curve, with the features an interpreter would weigh."""
    m, end = np.asarray(c.m), len(F) - 1
    k = find_peaks(m, distance=3)[0]
    k = k[(k >= 4) & (k <= 154)]
    top = LOW + int(np.argmax(m[LOW:HIGH]))
    k = np.unique(np.r_[k, top])
    prominence = peak_prominences(m, k)[0]
    rank = np.empty(len(k))
    rank[np.argsort(-m[k])] = np.arange(len(k))
    keep = (prominence > 0.03) | (k == top)
    k, prominence, rank = k[keep], prominence[keep], rank[keep]
    tallest, rows = m[LOW:HIGH].max(), []
    for j, p in enumerate(k):
        lo, hi = max(p - 14, 0), min(p + 15, len(F))
        a = b = p
        while a > 0 and m[a] > m[p] - np.log(1.3):
            a -= 1
        while b < end and m[b] > m[p] - np.log(1.3):
            b += 1
        low, high = m[k[k < p]], m[k[k > p]]
        rows.append(
            dict(
                i=p,
                lf=np.log(F[p]),
                amp=m[p],
                prom=prominence[j],
                rank=rank[j],
                n=len(k),
                pos=j,
                rel=m[p] - tallest,
                width=np.log(F[b] / F[a]),
                sd=c.sd[p],
                below=m[p] - m[lo : p + 1].min(),
                above=m[p] - m[p:hi].min(),
                agree=abs(c.a[p] - c.b[p]),
                pa=c.a[p] - max(c.a[lo], c.a[hi - 1]),
                pb=c.b[p] - max(c.b[lo], c.b[hi - 1]),
                vdip=c.v[p] - 0.5 * (c.v[lo] + c.v[hi - 1]),
                hbump=c.h[p] - 0.5 * (c.h[lo] + c.h[hi - 1]),
                dirn=abs(c.ns[p] - c.ew[p]),
                share=c.share[max(p - 2, 0) : p + 3].sum(),
                nlow=int((low > np.log(2)).sum()),
                nhigh=int((high > np.log(2)).sum()),
                lowamp=low.max() if len(low) else -1,
                highamp=high.max() if len(high) else -1,
                sharp=m[p] - 0.5 * (m[max(p - 6, 0)] + m[min(p + 6, end)]),
            )
        )
    return pd.DataFrame(rows)


def peaks(c):
    t = [candidates(r).assign(s=i) for i, r in enumerate(c.itertuples())]
    return pd.concat(t, ignore_index=True)


def tallest(t):
    a = t.amp.where((t.i >= LOW) & (t.i < HIGH), -9)
    return t.loc[a.groupby(t.s).idxmax()].set_index("s").lf


if __name__ == "__main__":
    print(curves(sys.argv[1]).survey.value_counts().to_string())
