"""Read unseen outcomes only after all four sets of predictions have been frozen."""

from external import query
from catalog import CACHE
from build import OUT
import numpy as np
import json
from regional import URL
from catalog import REGIONS, download
from evaluate import measure
import pandas as pd
import hashlib


def run():
    data = (OUT / "frozen.json").read_bytes()
    frozen = json.loads(data)
    sites = {n: query(n) for n in REGIONS}
    wells = pd.concat(list(sites.values())).well
    assert (
        wells.is_unique and len(wells) == 50 and wells.str.match(r"^[A-Z0-9]+$").all()
    )
    for name, a in sites.items():
        assert (
            hashlib.sha256(a.well.to_csv().encode()).hexdigest()
            == frozen[name]["matches_sha256"]
        )
        assert len(frozen[name]["predictions"]["astra"]) == len(a)
    params = {
        "$select": "dec_well_number,latitude,longitude,yield_test_average_discharge",
        "$where": "dec_well_number in ("
        + ",".join("'" + x + "'" for x in sorted(wells))
        + ")",
        "$order": "dec_well_number",
    }
    path = download("heldout.csv", URL, params=params)
    labels = pd.read_csv(path).set_index("dec_well_number")
    assert labels.index.is_unique and set(labels.index) == set(wells)
    assert labels.yield_test_average_discharge.ge(0).all()
    matched = pd.concat(
        [pd.read_csv(CACHE / (k + ".csv")) for k in ["north", "south"]]
    ).set_index("dec_well_number")
    assert np.allclose(
        labels[["latitude", "longitude"]],
        matched.loc[labels.index, ["latitude", "longitude"]],
        rtol=0,
        atol=1e-7,
    )
    scores = {}
    combined = {}
    for name, a in sites.items():
        y = labels.loc[a.well, "yield_test_average_discharge"].to_numpy()
        scores[name] = {}
        for k, p in frozen[name]["predictions"].items():
            pair = (y, np.array(p))
            combined.setdefault(k, []).append(pair)
            scores[name][k] = measure([pair])
    scores["combined"] = {k: measure(v) for k, v in combined.items()}
    for name, s in scores.items():
        print(name, {k: v["concordance"] for k, v in s.items()})

    def gain(n):
        s = scores[n]
        return (s["depth_1740"]["credit"] - s["map_matched"]["credit"]) / s[
            "map_matched"
        ]["pairs"]

    s = scores["combined"]
    ok = bool(
        gain("combined") >= 0.05
        and sum(gain(n) > 0 for n in REGIONS) >= 3
        and s["depth_1740"]["concordance"]
        > max(0.5, s["constant_depth"]["concordance"])
    )
    summary = dict(
        n=len(wells),
        reported_zero=int(labels.yield_test_average_discharge.eq(0).sum()),
        prediction_sha256=hashlib.sha256(data).hexdigest(),
        depth_gate_passed=ok,
        scores=scores,
    )
    (OUT / "holdout.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    run()
