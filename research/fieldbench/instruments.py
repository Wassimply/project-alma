"""Prepare measurement-only inputs. No site, chemistry or answer metadata in model media."""

import hashlib
import io
import re
import wave
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from fetch import CACHE, digest
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
from scipy.spatial import cKDTree

SEED = 82026
MEDIA = CACHE / "inputs"


def named(z, end):
    [path] = [p for p in z.namelist() if p.endswith(end)]
    return z.read(path)


def raw(z, key):
    head, body = z.read(key).split(b"####------------------------", 1)
    fields = {
        k.strip(): v.strip()
        for k, v in re.findall(r"^([A-Z0-9_]+)\s*= *([^\r\n]*)", head.decode(), re.MULTILINE)
    }
    assert [fields[f"CH{i}_ID"] for i in range(3)] == ["UD", "NS", "EW"]
    assert (
        fields["UNITS"] == "mm/s" and float(fields["CONV_FACTOR"]) == float(fields["TRANS_FACTOR"]) == 1
    )
    n = int(fields["NDAT"])
    hz = int(float(fields["SAMP_FREQ"]))
    signal = np.fromstring(body.decode(), dtype=np.float64, sep=" ").reshape(n, 3)
    assert len(body.strip().splitlines()) == n and np.isfinite(signal).all()
    assert min(signal.std(axis=0)) > 0 and len({v.tobytes() for v in signal.T}) == 3
    assert hz == 200 and n == 240000
    return signal, hz, fields


def centered(signal, length):
    if length > len(signal):
        raise ValueError("Recording too short")
    start = (len(signal) - length) // 2
    return signal[start : start + length]


def as_audio(signal, hz):
    # Ten minutes per channel at 80x, 0.25 s silence between channels. Common gain.
    sig = centered(signal, 600 * hz)
    sig = sig - sig.mean(axis=0)
    sig = np.rint(32000 * sig / np.abs(sig).max()).astype("<i2")
    out = io.BytesIO()
    with wave.open(out, "wb") as f:
        f.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        f.writeframes(bytes(8000).join(x.tobytes() for x in sig.T))
    return out.getvalue()


def caldata():
    wells = pd.read_csv(CACHE / "lost.csv")
    # One screen per point. Take the shallowest top, then bottom and ID.
    wells = wells.loc[wells.TDSType.eq(1)].sort_values(["TOP_m", "BOP_m", "WellName"])
    return wells.drop_duplicates(["X_UTM11N_m", "Y_UTM11N_m"]).reset_index(drop=True)


def sections(wells):
    """Sample log resistivity relative to the screened interval. Respect inversion masks."""
    em = pd.read_csv(CACHE / "res.csv")
    xy = np.array(
        Transformer.from_crs(26911, 32611, always_xy=True).transform(
            wells.X_UTM11N_m.to_numpy(), wells.Y_UTM11N_m.to_numpy()
        )
    ).T
    pos = em[["X_UTM11N", "Y_UTM11N"]].to_numpy()
    rho = em.filter(regex=r"^RHO\[").to_numpy()
    err = em.filter(regex=r"^RHO_STD\[").to_numpy()
    top = em.filter(regex=r"^DEP_TOP").to_numpy()
    bot = np.minimum(em.filter(regex=r"^DEP_BOT").to_numpy(), em.DOI_STAN.to_numpy()[:, None])
    ok = (rho > 0) & (err < 98) & (err >= 0) & (bot > top)
    dist = cKDTree(pos).query_ball_point(xy, 300)
    rows = []
    for i, js in enumerate(dist):
        a, b = wells.loc[i, ["TOP_m", "BOP_m"]].astype(float)
        assert 0 <= a < b
        js = np.asarray(js, dtype=int)
        delta = np.linalg.norm(pos[js] - xy[i], axis=1)
        overlap = np.maximum(0, np.minimum(bot[js], b) - np.maximum(top[js], a)) * ok[js]
        valid = np.where(overlap.sum(axis=1) >= (b - a) * 0.5)[0]
        if not len(valid):
            continue
        k = js[valid[np.argmin(delta[valid])]]
        line = em.LINE.iloc[k]
        same = np.flatnonzero(em.LINE.to_numpy() == line)
        order = np.where(same == k)[0].item()
        # Seven positions along the profile. Do not fill large gaps.
        card = np.full((5, 7), np.nan)
        for c, idx in enumerate(range(order - 3, order + 4)):
            if idx < 0 or idx >= len(same):
                continue
            j = same[idx]
            if np.linalg.norm(pos[k] - pos[j]) > 250:
                continue
            for r, (u, v) in enumerate(
                [
                    (max(0, a - 30), max(0, a - 10)),
                    (max(0, a - 10), a),
                    (a, b),
                    (b, b + 10),
                    (b + 10, b + 30),
                ]
            ):
                w = np.maximum(0, np.minimum(bot[j], v) - np.maximum(top[j], u)) * ok[j]
                if v > u and w.sum() >= (v - u) * 0.5:
                    card[r, c] = np.average(np.log10(np.clip(rho[j], 0.1, 1000)), weights=w)
        # 0..40 represent tenths of a decade from -1 to 3, -1 is missing.
        quant = np.where(np.isfinite(card), np.rint((card + 1) * 10), -1).astype(int)
        assert quant[2, 3] >= 0
        rows.append((i, int(line), float(np.linalg.norm(pos[k] - xy[i])), quant))
    return rows


def render(q):
    img = Image.new("RGB", (640, 430), "white")
    d = ImageDraw.Draw(img)
    f = ImageFont.load_default(size=21)
    d.text((18, 14), "Resistivity (ohm m)     |     well at centre", fill="black", font=f)
    for r in range(5):
        for c in range(7):
            val = q[r, c]
            t = np.clip(val / 28, 0, 1)
            x, y = 92 + c * 77, 60 + r * 59
            bg = (
                (int(34 + 212 * t), int(61 + 166 * t), int(160 - 100 * t))
                if val >= 0
                else (240, 240, 240)
            )
            d.rectangle((x, y, x + 75, y + 57), bg)
            label = f"{10 ** (val / 10 - 1):.2g}" if val >= 0 else "-"
            d.text(
                (x + 38, y + 28),
                label,
                fill="white" if val >= 0 and t < 0.53 else "black",
                font=f,
                anchor="mm",
            )
            if r == 2 and c == 3:
                d.rectangle((x, y, x + 75, y + 57), outline="black", width=4)
    d.text((5, 207), "screen", fill="black", font=f, anchor="lm")
    d.text((18, 373), "Depth increases downwards. Grey = no estimate.", fill="black", font=f)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def prepare():
    MEDIA.mkdir(exist_ok=True)
    manifest = []

    def add(task, key, payload):
        h = hashlib.sha256(payload).hexdigest()
        path = MEDIA / (h + (".wav" if task == "audio" else ".png"))
        path.write_bytes(payload)
        manifest.append({"task": task, "idx": key, "file": path.name})

    for idx, _, _, mat in sections(caldata()):
        add("vision", idx, render(mat))
    with zipfile.ZipFile(CACHE / "madagascar.zip") as z:
        for k in sorted(z.namelist()):
            if "/2-Raw_HVSR_Data/" in k and k.endswith(".SAF"):
                sig, hz, _ = raw(z, k)
                add("audio", Path(k).stem, as_audio(sig, hz))
    frame = pd.DataFrame(manifest).sample(frac=1, random_state=SEED)
    frame.to_csv(MEDIA / "index.csv", index=False)
    print(frame.task.value_counts(), digest(MEDIA / "index.csv"))


if __name__ == "__main__":
    prepare()
