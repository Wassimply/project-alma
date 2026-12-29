"""Exploratory follow-up after the local model gave all 48 images the same score.
Choose neighbours using coordinates only. Reverse every pair and ask for a centre-cell
readout as a check that the image made it through. No labels or places are sent.
"""

import base64
import hashlib
import io
import itertools
import json
import time

import numpy as np
from fetch import OUT
from instruments import MEDIA, SEED, caldata, render, sections
from PIL import Image, ImageDraw, ImageFont
from reader import MODEL, OPTIONS, api

PROMPT = (
    "These are two separate airborne electrical cross sections. Read the black-outlined "
    "screen cell in each. Record its resistivity in ohm metres for the upper (A) and lower (B) sites. "
    "Then choose which well is more likely to have LOWER dissolved solids in groundwater, "
    "using the target cell and its surroundings. Higher resistivity may suggest fresher water, "
    "though clay can also conduct. Answer even if uncertain."
)
SCHEMA = {
    "type": "object",
    "properties": {
        "upper": {"type": "number"},
        "lower": {"type": "number"},
        "choice": {"type": "string", "enum": ["A", "B"]},
    },
    "required": ["upper", "lower", "choice"],
}


def pairs(wells):
    xy = wells[["X_UTM11N_m", "Y_UTM11N_m"]].to_numpy()
    edges = []
    for a, b in itertools.combinations(range(len(wells)), 2):
        d = np.linalg.norm(xy[a] - xy[b])
        if d >= 500:
            edges.append((d, a, b))
    used = set()
    rng = np.random.default_rng(SEED)
    for d, a, b in sorted(edges):
        if a in used or b in used:
            continue
        used.update((a, b))
        yield [int(i) for i in rng.permutation([a, b])]


def pair_card(q, r):
    img = Image.new("RGB", (640, 940), "white")
    pen = ImageDraw.Draw(img)
    f = ImageFont.load_default(size=28)
    for i, mat in enumerate([q, r]):
        pen.text((15, i * 470 + 5), "Site " + "AB"[i], font=f, fill="black")
        img.paste(Image.open(io.BytesIO(render(mat))), (0, i * 470 + 40))
    b = io.BytesIO()
    img.save(b, format="PNG")
    return b.getvalue()


def run():
    w = caldata()
    matched = sections(w)
    w = w.iloc[[m[0] for m in matched]]
    cards = list(pairs(w))
    assert len(cards) * 2 == len(w)
    arr = [m[-1] for m in matched]
    digest = next(v["digest"] for v in api("tags")["models"] if v["name"] == MODEL)
    assert digest == json.loads((OUT / "reader.json").read_text())["info"]["digest"]
    data = {"model": MODEL, "digest": digest, "prompt": PROMPT, "options": OPTIONS, "rows": []}
    dest = MEDIA / "pairs.json"
    if dest.exists():
        data = json.loads(dest.read_text())
        assert data["prompt"] == PROMPT and data["digest"] == digest and data["options"] == OPTIONS
    for i, (a, b) in enumerate(cards + [(y, x) for x, y in cards]):
        image = pair_card(arr[a], arr[b])
        key = hashlib.sha256(image).hexdigest()
        if i < len(data["rows"]):
            assert key == data["rows"][i]["image"]
            continue
        t = time.monotonic()
        msg = {"role": "user", "content": PROMPT, "images": [base64.b64encode(image).decode()]}
        result = api(
            "chat",
            {
                "model": MODEL,
                "messages": [msg],
                "format": SCHEMA,
                "think": False,
                "stream": False,
                "options": OPTIONS,
            },
        )
        try:
            ans = json.loads(result["message"]["content"])
            row = {"choice": ans["choice"], "upper": float(ans["upper"]), "lower": float(ans["lower"])}
        except (ValueError, KeyError, TypeError):
            row = {"choice": None, "upper": None, "lower": None}
        data["rows"].append(dict(**row, image=key, ms=round(1000 * (time.monotonic() - t))))
        dest.write_text(json.dumps(data, indent=2) + "\n")
        print(i + 1, flush=True)
    if not (OUT / "pairs.json").exists():
        (OUT / "pairs.json").write_bytes(dest.read_bytes())


if __name__ == "__main__":
    run()
