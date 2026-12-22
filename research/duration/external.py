"""Build the unseen survey inputs without the new well flow values."""

from build import crop, read
from catalog import CACHE, REGIONS
from features import cohort
import json
import zipfile
import numpy as np
from scipy.io import wavfile
from screen import candidates


def valid():
    return json.loads((CACHE / "verified.json").read_text())


def query(name):
    a = candidates(name)
    return a.loc[a.index.isin(valid()[name])].sort_index()


def order(name):
    return np.random.default_rng(1729).permutation(query(name).index).tolist()


def velocity(name, site):
    path = {
        "salmon": "FHVSRXX.zip",
        "fallcreek": "HVSR_LowerFallCreek_reports.zip",
        "newfield": "TMHVSRxx.zip",
        "enfield": site + ".zip",
    }[name]
    with zipfile.ZipFile(CACHE / path) as z:
        (f,) = [
            f
            for f in z.namelist()
            if f.lower().endswith(".dat")
            and f.split("/")[-2].replace(" ", "").upper() == site
        ]
        _, v = z.read(f).split(b"[mm/s]", 1)
    units, body = v.split(b"\n", 1)
    return np.fromstring(body.decode("ascii"), sep=" ").reshape(
        -1, 3 + units.count(b"[g]")
    )[:, :3]


def audio(x):
    a = crop(x, 1740)
    return np.rint(a * 32767 / np.abs(a).max()).astype("int16")


def make():
    train = cohort()
    t = np.random.default_rng(1729).choice(train.index, 6, replace=False).tolist()
    pcm = {s: audio(read(s, "tug")) for s in t}
    gap = np.zeros((4000, 3), dtype="int16")
    for name in REGIONS:
        q = order(name)
        print(name, len(q), flush=True)
        assert set(q).isdisjoint(t)
        for s in q:
            pcm[s] = audio(velocity(name, s))
        for rev in range(2):
            key = f"{name}0_remote_1740_{rev}"
            sites = t + q if not rev else t[::-1] + q[::-1]
            arr = np.vstack([np.vstack([pcm[s], gap]) for s in sites])
            rows = []
            for j, s in enumerate(sites):
                row = dict(
                    id=f"T{j}" if j < 6 else f"Q{j - 6}", start=round(j * 14.17, 3)
                )
                if j < 6:
                    row["gpm"] = float(train.loc[s, "gpm"])
                rows.append(row)
            for i in range(3):
                wavfile.write(CACHE / f"{key}.{i}.wav", 16000, arr[:, i])
            (CACHE / f"{key}.json").write_text(json.dumps(rows))


if __name__ == "__main__":
    make()
