"""Write a four-site invented example for testing a custodian workstation."""
import argparse
import json
from pathlib import Path

from research.study11.benchmark import sha


def example():
    # Identifiers here are fictional. Assign IDs independently of labels in real work.
    names = ["q7", "r4", "z2", "k9"]
    labels = [dict(id=k, status="unknown", reached_m=None, strike_m=None,
                   sustained_m3h=None, hours=None, drawdown_m=None, ec25_us_cm=None)
              for k in names]
    labels[0].update(status="water", reached_m=70, strike_m=55, sustained_m3h=2.2,
                     hours=24, drawdown_m=6, ec25_us_cm=1500)
    labels[1].update(status="dry", reached_m=80)
    labels[2].update(status="early", reached_m=40)
    labels[3].update(status="mechanical", reached_m=31)
    outcomes = encode(labels)
    sites = []
    for i, k in enumerate(names):
        sites.append(dict(id=k, area="area1", choice_set="regionA", campaign="surveyA", profile="p" + k,
                          survey_date="2020-06-01", decision_date="2020-06-10",
                          expert_date="2020-06-09", drilling_date="2020-08-03",
                          depth_limit_m=80, geology_code="basement", attempt_cost=1,
                          scores=dict(position=0.5, terrain=[2, 1, 4, 3][i],
                                      conventional=[2, 4, 3, 1][i], expert=[3, 4, 2, 1][i],
                                      electrical_model=[4, 3, 1, 2][i]),
                          measurement=[20, 45, 80, None][i], readers_agree=i != 3))
    config = dict(case="development", endpoint="encounter", setting="transfer",
                  rule="ves", comparator="expert", depth_policy="common80",
                  threshold=None, pump_hours=None, max_drawdown_m=None,
                  budgets={"regionA": 2.2}, cost=dict(ves=0.04, electrical_model=0.04,
                  terrain=0, position=0, expert=0.04, conventional=0), sites=sites,
                  outcome_digest=sha(outcomes))
    for k in ("source", "settings", "training", "custody"):
        config[k + "_digest"] = sha(("fictional-" + k).encode())
    return config, outcomes


def encode(obj):
    return (json.dumps(obj, indent=2, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    folder = cli.parse_args().folder
    folder.mkdir(parents=True, exist_ok=False)
    draft, sealed = example()
    (folder/"predictors.json").write_bytes(encode(draft))
    (folder/"outcomes.json").write_bytes(sealed)
    print("Synthetic files created. These are engineering checks only.")
