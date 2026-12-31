"""Post-plan checks. Use no new labels to change a prediction."""

import json
import re
from itertools import combinations

import numpy as np
from pypdf import PdfReader

from .common import CACHE, OUT, check, digest, write
from .ghana import tables


def verify_rule():
    book = PdfReader(CACHE / "gh.pdf")
    lines = book.pages[75].extract_text(extraction_mode="layout").splitlines()
    # Read the layer-3 column by its printed horizontal position, even on rows with gaps.
    rows = [line for line in lines if re.search(r"(?:\s+\d+(?:\.\d+)?){6}\s*$", line)]
    assert len(rows) == 33
    logs = [float(line[53:64].strip()) for line in rows]
    data = tables()
    count = sum(x == y[7] for x, y in zip(logs, data))
    scored = json.loads((OUT / "ghana.json").read_text())["transfer"]["districts"]
    areas = []
    for group, metrics in enumerate(scored.values()):
        sites = [r for r in data if r[4] == "ok" and r[0] == group]
        wins = losses = ties = 0
        for a, b in combinations(sites, 2):
            if a[5] == b[5]:
                continue
            if a[7] == b[7]:
                ties += 1
            elif (a[7] < b[7]) == (a[5] > b[5]):
                wins += 1
            else:
                losses += 1
        assert np.isclose(
            (wins + ties / 2) / (wins + losses + ties),
            metrics["scores"]["resistivity"]["concordance"],
        )
        k = (len(sites) + 3) // 4
        cut = sorted(r[7] for r in sites)[k - 1]
        guaranteed = sum(r[5] >= 60 and r[7] < cut for r in sites)
        tied = [r[5] >= 60 for r in sites if r[7] == cut]
        needed = k - sum(r[7] < cut for r in sites)
        areas.append(
            dict(
                correct=wins,
                incorrect=losses,
                tied=ties,
                slots=k,
                top_hits_range=[
                    guaranteed + sum(order[:needed])
                    for order in [sorted(tied), sorted(tied, reverse=True)]
                ],
            )
        )
    return dict(
        garu_rate_table_rows=len(rows),
        same_layer3_in_drill_log_and_ves=count,
        districts=areas,
    )


def future():
    check("register")
    file = CACHE / "batch.pdf"
    pdf = PdfReader(file)
    text = "\n".join(
        pdf.pages[i].extract_text(extraction_mode="layout") for i in [175, 176]
    )
    matches = re.findall(
        r"VES\s+\d\s+(\d{6})\s+[‡\s]*(\d{6})\s+[‡\s]*\d\.\d+\s+\d+\.\d+\s+(\d+)\s+",
        text,
    )
    assert len(matches) == 25
    points = [(x, y) for x, y, d in matches]
    ok = [points.count(p) == 1 for p in points]
    assert sum(ok) == 23
    depths = [int(d) for x, y, d in matches]
    return dict(
        source=digest(file),
        scheduled=len(matches),
        unique_schedule_positions=sum(ok),
        withhold=sum(not v for v in ok),
        planned_depth_m=[min(depths), max(depths)],
        scored=0,
        status="No as-built records in the schedule. Two locations share a reference point. All require field confirmation.",
    )


if __name__ == "__main__":
    d = dict(integrity=verify_rule(), turkana=future())
    print(d)
    write(OUT / "audit.json", d)
