"""Build paired, label-blinded audio packets from original field measurements."""

from catalog import CACHE, ROOT
import json
import zipfile
import re
import sys
import numpy as np
from scipy.spatial.distance import cdist
from scipy.io import wavfile

sys.path.insert(1, str(ROOT / "research/raw"))
sys.path.insert(1, str(ROOT / "research/fusion"))
from extra import match, C
from pyproj import Transformer
from features import cohort
from signals import spectrum

OUT = ROOT / "results/groundwater/duration"
OUT.mkdir(exist_ok=True, parents=True)
AREAS = ["spring", "oneonta"]
SECONDS = [250, 1740]
FS = 128


def read(site, area):
    path = {"tug": C.parent / "fusion/tug.zip", "spring": C / "spring.zip"}.get(
        area, C / (site + ".zip")
    )
    with zipfile.ZipFile(path) as z:
        (file,) = [
            f
            for f in z.namelist()
            if f.lower().endswith(".dat")
            and (area == "oneonta" or f.split("/")[-2] == site)
        ]
        header, v = z.read(file).split(b"[mm/s]", 1)
    units, body = v.split(b"\n", 1)
    if not (
        re.search(rb"Sampling rate:\s+128 Hz", header)
        and re.search(rb"NS\s+EW\s+Z\s+", header)
        and units.count(b"[mm/s]") == 2
    ):
        raise ValueError(site)
    data = np.fromstring(body.decode("ascii"), sep=" ").reshape(
        -1, 3 + units.count(b"[g]")
    )[:, :3]
    if (
        not np.isfinite(data).all()
        or len(data) < 1780 * FS
        or not (data.std(0) > 0).all()
    ):
        raise ValueError(site)
    return data


def crop(x, seconds):
    i = (len(x) - seconds * FS) // 2
    if i < 0:
        raise ValueError("short trace")
    return x[i : i + seconds * FS]


def groups():
    yield "tug", cohort()
    for name in AREAS:
        d = match(name)
        tr = Transformer.from_crs(
            4326, 32617 if name == "spring" else 32618, always_xy=True
        )
        d["x"], d["y"] = tr.transform(d.longitude, d.latitude)
        yield name, d


def split(d, tug):
    xy = d[["x", "y"]].to_numpy()
    axis = np.linalg.svd(xy - xy.mean(0), full_matrices=False)[2][0]
    if axis[np.abs(axis).argmax()] < 0:
        axis = -axis
    rng = np.random.default_rng(1729)
    for t in np.array_split(np.argsort(xy @ axis), 3):
        keep = cdist(xy, xy[t]).min(1) > 1500
        yield {
            "local": rng.choice(d.index[keep], 6, replace=False).tolist(),
            "remote": rng.choice(tug.index, 6, replace=False).tolist(),
            "test": rng.permutation(d.index[t]).tolist(),
        }


def folds():
    datasets = dict(groups())
    return {
        name + str(i): group
        for name in AREAS
        for i, group in enumerate(split(datasets[name], datasets["tug"]))
    }


def make():
    pcm = {}
    features = {}
    labels = {}
    original = json.loads((C / "groups.json").read_text())
    for area, d in groups():
        assert set(d.index) == set(
            original["spring"][0] if area == "tug" else original[area][1]
        )
        labels.update(d.gpm.to_dict())
        for site in d.index:
            a = read(site, area)
            long = crop(a, 1740)
            pcm[site] = np.rint(long * 32767 / np.abs(long).max()).astype("int16")
            for duration in SECONDS:
                # supply 20 s of context on both sides for spectrum()'s edge trim
                hv, _ = spectrum(crop(a, duration + 40))
                features[f"{site}_{duration}"] = np.log(hv.reshape(8, 8)).mean(1)
    assert len({v.tobytes() for v in pcm.values()}) == len(pcm) == 49
    np.savez(CACHE / "features.npz", **features)
    manifest = folds()
    (CACHE / "folds.json").write_text(json.dumps(manifest, indent=2))
    for name, f in manifest.items():
        for origin in ["local", "remote"]:
            for duration in SECONDS:
                for rev in range(2):
                    key = f"{name}_{origin}_{duration}_{rev}"
                    t, q = f[origin], f["test"]
                    if rev:
                        t, q = t[::-1], q[::-1]
                    assert set(t).isdisjoint(q) and len(t) == 6
                    gap = np.zeros((4000, 3), dtype="int16")
                    waves = np.vstack(
                        [np.vstack([crop(pcm[s], duration), gap]) for s in t + q]
                    )
                    for i in range(3):
                        wavfile.write(CACHE / f"{key}.{i}.wav", 16000, waves[:, i])
                    rows = []
                    for i, s in enumerate(t + q):
                        row = dict(
                            id=f"T{i}" if i < len(t) else f"Q{i - len(t)}",
                            start=round(i * (duration / 125 + 0.25), 3),
                        )
                        if i < len(t):
                            row["gpm"] = float(labels[s])
                        rows.append(row)
                    (CACHE / f"{key}.json").write_text(json.dumps(rows))
        print(name, len(q), flush=True)


if __name__ == "__main__":
    make()
