"""Build the fixed, anonymous Bagoué reader inputs. No outcome is read here."""

import io
import zipfile

import pandas as pd
from malawi_earth import HERE, ROOT, dump, sha

CACHE = ROOT / "data/cache/study09/reader"


def bag(cols):
    archive = ROOT / "data/cache/round8/bagoue.zip"
    assert (
        sha(archive)
        == "11e51c5d04fc5e0b80417ce30f88122212e9bbda8e30c680865b1a432f97af34"
    )
    with zipfile.ZipFile(archive) as z:
        return pd.read_csv(
            io.BytesIO(next(z.read(x) for x in z.namelist() if x.endswith(".csv"))),
            usecols=cols,
        )


def freeze(pilot, prompt, tasks):
    CACHE.mkdir(parents=True, exist_ok=True)
    plan = dict(
        model="gpt-6.3-astra",
        pilot=pilot,
        design=sha(HERE / "PROTOCOL.md"),
        prompt=prompt,
        tasks=tasks,
    )
    target = CACHE / (pilot + ".json")
    if target.exists():
        import json

        if json.loads(target.read_text()) != plan:
            raise ValueError("Do not alter a locked plan")
    else:
        dump(target, plan)
    print(pilot, len(tasks), "inputs, plan", sha(target))


def electrical():
    d = bag(["power", "magnitude", "geol"])
    a = d[d.geol == "VOLCANO-SEDIM. SCHISTS"]
    assert len(a) == 82
    prompt = (
        "You are scoring a blinded research pilot in a weathered, fractured volcano-sedimentary schist setting. "
        "Estimate the probability that a borehole at this electrical anomaly reported discharge above 1 cubic metre per hour. "
        "The inputs are interpreted lateral width in metres and apparent resistivity contrast magnitude in ohm-metres. "
        "The actual outcome is unknown. Use only the two given features. Report a probability from 0 to 1. Use valid=false only if the input is unreadable."
    )
    freeze(
        "electrical",
        prompt,
        [
            {"facts": f"Width {w:g} m, magnitude {m:g} ohm m."}
            for w, m in a[["power", "magnitude"]].values
        ],
    )


def malawi():
    import hashlib
    import io

    from malawi_earth import GEO, RAIN_COLS, SAT, labels, load
    from PIL import Image, ImageDraw, ImageFont

    _, _, support, test = load()
    cols = GEO + SAT + RAIN_COLS

    def facts(row):
        return ", ".join(
            f"{key} {row[key]:.2f}" if pd.notna(row[key]) else f"{key} missing"
            for key in cols
        )

    examples = "\n".join(
        facts(row) + f" => {int(a)}"
        for (_, row), a in zip(support.iterrows(), labels(support.index), strict=True)
    )

    def chart(row):
        im = Image.new("RGB", (520, 272), "white")
        draw = ImageDraw.Draw(im)
        title = ImageFont.load_default(size=16)
        draw.text(
            (16, 12),
            "Sentinel-2  |  median index by season",
            fill="#171818",
            font=title,
        )
        for i, key in enumerate(SAT):
            y = 54 + i * 46
            draw.text((16, y), key, fill="#171818", font=title)
            draw.line([(125, y + 10), (415, y + 10)], fill="#dddddd", width=2)
            draw.line([(270, y), (270, y + 20)], fill="#888888", width=1)
            v = row[key]
            if pd.notna(v):
                draw.line(
                    [(270, y + 10), (270 + 145 * v, y + 10)], fill="#2E3AE8", width=12
                )
                draw.text((428, y), f"{v:.2f}", fill="#171818", font=title)
            else:
                draw.text((428, y), "missing", fill="#888888", font=title)
        draw.text((120, 233), "-1", fill="#777777", font=title)
        draw.text((265, 233), "0", fill="#777777", font=title)
        draw.text((410, 233), "1", fill="#777777", font=title)
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        name = hashlib.sha256(buf.getvalue()).hexdigest()
        CACHE.mkdir(parents=True, exist_ok=True)
        (CACHE / (name + ".png")).write_bytes(buf.getvalue())
        return name

    prompt = (
        "Blind retrospective research. Estimate p that field staff classified a drilled borehole as suitable for further use (pump or further development), "
        "based only on this site's earlier environmental measurements. This judgment may depend on factors absent here. "
        "1 means suitable, 0 means unsuitable. In metres: relief is site elevation minus surrounding mean, sd is topographic variation at the named radius. "
        "NDVI and NDMI summarize vegetation and moisture from an earlier wet and dry season. Rainfall in mm: preceding Dec, Oct through Dec, year total and annual departure from prior five years. "
        "Return probability 0 to 1, valid=false only for unreadable input."
    )
    tasks = []
    for setting in ["external", "local"]:
        for _, row in test.iterrows():
            txt = (
                (
                    "No local examples."
                    if setting == "external"
                    else "Five earlier examples in this area:\n" + examples
                )
                + "\nTarget site: "
                + facts(row)
            )
            tasks.append(dict(facts=txt, image=chart(row)))
    freeze("malawi", prompt, tasks)


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["electrical"]:
        electrical()
    elif sys.argv[1:] == ["malawi"]:
        malawi()
    else:
        raise SystemExit("Choose electrical or malawi")
