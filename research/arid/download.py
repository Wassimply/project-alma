"""Download every South Australian water well record (WaterConnect, CC BY) into the ignored cache.

The service silently stops at 10,000 rows, so any box that returns that many is split in four.
"""

import concurrent.futures as cf
import json
import subprocess
import time

from common import CACHE, EAST, NORTH, SOUTH, WEST

SOURCE = (
    "https://www.waterconnect.sa.gov.au/_layouts/15/DFW.SharePoint.WDD/WDDDMS.ashx/GetGridData?Box="
)


def fetch(south, west, north, east, depth=0):
    url = f"{SOURCE}{south},{west},{north},{east}"
    for k in range(6):
        raw = subprocess.run(
            ["curl", "-sSL", "-m", "170", "-A", "research-client", url], capture_output=True
        ).stdout
        try:
            rows = json.loads(raw)
            break
        except json.JSONDecodeError:
            time.sleep(5 + 5 * k)
    else:
        raise RuntimeError(f"no answer for {south},{west},{north},{east}")
    time.sleep(0.5)
    if len(rows) < 10000:
        return rows
    y, x = (south + north) / 2, (west + east) / 2
    boxes = [(south, west, y, x), (south, x, y, east), (y, west, north, x), (y, x, north, east)]
    return [r for b in boxes for r in fetch(*b, depth + 1)]


def main():
    path = CACHE / "wells_raw.json"
    step = 0.5
    boxes = []
    s = SOUTH
    while s < NORTH:
        w = WEST
        while w < EAST:
            boxes.append((round(s, 3), round(w, 3), round(s + step, 3), round(w + step, 3)))
            w += step
        s += step
    seen, counts = {}, []
    with cf.ThreadPoolExecutor(4) as p:
        for b, rows in zip(boxes, p.map(lambda b: fetch(*b), boxes)):
            counts.append((b, len(rows)))
            for r in rows:
                seen[r["DHNO"]] = r
            print(b, len(rows), len(seen), flush=True)
    path.write_text(json.dumps(list(seen.values())))
    (CACHE / "wells_boxes.json").write_text(json.dumps(counts))
    print("drillholes", len(seen))


if __name__ == "__main__":
    main()
