"""Post hoc check of whether assigning the right site's inferred depth matters."""

from transfer import models, query, REGIONS, OUT, json, np, pd
from catalog import CACHE


def run():
    frozen = json.loads((OUT / "frozen.json").read_text())
    actual = json.loads((OUT / "holdout.json").read_text())["scores"]["combined"]
    truth = (
        pd.read_csv(CACHE / "heldout.csv")
        .set_index("dec_well_number")
        .yield_test_average_discharge
    )
    rng = np.random.default_rng(32618)
    draws = 20000
    scores = {t: np.zeros(draws) for t in ["250", "1740"]}
    for area in REGIONS:
        g = {}
        model = models(area, grids=g)
        d = query(area)
        y = truth.loc[d.well].to_numpy()
        col = np.arange(len(y))
        shuffled = rng.permuted(np.tile(col, (draws, 1)), axis=1)
        i, j = np.triu_indices(len(y), 1)
        keep = y[i] != y[j]
        i, j = i[keep], j[keep]
        for t, values in g.items():
            expected = frozen[area]["predictions"]["depth_" + t]
            np.testing.assert_allclose(values.diagonal(), expected, rtol=0, atol=1e-9)
            p = values[col, shuffled]
            scores[t] += (
                (1 + np.sign(y[i] - y[j]) * np.sign(p[:, i] - p[:, j])) / 2
            ).sum(axis=1)
    result = {}
    for t, s in scores.items():
        a = actual["depth_" + t]
        result[t] = dict(
            draws=draws,
            observed=a["concordance"],
            mean_shuffled=float(s.mean() / a["pairs"]),
            fraction_ge=float((1 + (s >= a["credit"]).sum()) / (1 + draws)),
        )
    print(result)
    (OUT / "shuffle.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    run()
