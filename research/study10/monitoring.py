"""Chronological, within-site persistence versus information from other sites."""

import re

import numpy as np
from scipy.stats import spearmanr

from research.study09.quality_checks import src

from .common import HERE, OUT, SEED, B, check, digest, write
from .lodwar import audit, row_values, workbook


def compare(x, y):
    # Rows are campaigns, columns are site identities. Keep all rounds together per site.
    x, y = np.atleast_2d(x, y)
    assert x.shape == y.shape and np.isfinite(x + y).all()
    n = x.shape[1]
    names = np.arange(n)
    med = np.column_stack([np.median(x[:, names != i], axis=1) for i in names])
    own = np.abs(x - y)
    other = np.abs(med - y)
    draw = np.random.default_rng(SEED).integers(n, size=(B, n))
    diff = (other - own).mean(0)[draw].mean(1)

    def score(p):
        return dict(
            mae=float(np.mean(abs(p - y))),
            above_correct=int(((y > 3000) & (p > 3000)).sum()),
            below_or_equal_correct=int(((y <= 3000) & (p <= 3000)).sum()),
            classification_agreement=int(((y > 3000) == (p > 3000)).sum()),
        )

    return dict(
        sites=n,
        visits=y.size,
        above=int((y > 3000).sum()),
        previous=score(x),
        others=score(med),
        mean_saving=(other - own).mean(),
        site_interval=np.percentile(diff, [2.5, 97.5]),
        rank_same_site_by_round=[spearmanr(a, b).statistic for a, b in zip(x, y)],
    )


def run():
    check("quality")
    chem = workbook("quality", False)
    wet = chem["Part 1_Wet season May 2018"][1:]
    dry = chem["Part 2_Dry season Feb 2019"][1:]
    pairs = [(r, s) for r in wet for s in dry if r["A"] == s["A"] and r["J"] == s["C"]]
    stable = [
        (r, s)
        for r, s in pairs
        if not (r.get("B") and s.get("B")) or float(r["B"]) == float(s["B"])
    ]

    def lod(pairs):
        return compare(
            row_values([r for r, s in pairs], "V"),
            row_values([s for r, s in pairs], "J"),
        )

    locations = [line for line in src.lines("mosul", 4) if re.match("^W[1-8] ", line)]
    assert len(locations) == 8 and "winter campaigns (Series 1 and 3)" in " ".join(
        src.lines("mosul", 4)
    )
    rows = [
        line.split()
        for line in src.lines("mosul", 8, 9)
        if re.match("^W[1-8] Mean ", line)
    ]
    assert [r[0] for r in rows] == [f"W{i}" for i in range(1, 9)] * 4
    ec = np.array([float(r[3]) for r in rows]).reshape(4, 8)
    d = dict(
        protocol=digest(HERE / "PROTOCOL.md"),
        lodwar=lod(pairs),
        lodwar_depth_check=lod(stable),
        linkage=audit(),
        mosul=compare(ec[:-1], ec[1:]),
        transitions=[compare(x, y) for x, y in zip(ec[:-1], ec[1:])],
    )
    write(OUT / "monitoring.json", d)
    for k in ["lodwar", "lodwar_depth_check", "mosul"]:
        a = d[k]
        print(
            k, a["visits"], a["above"], a["previous"], a["others"], a["site_interval"]
        )
    print("types", d["linkage"]["matched_type_counts"])


if __name__ == "__main__":
    run()
