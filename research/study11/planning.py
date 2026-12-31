"""Reconstruct the two Ethiopian planning inventories, privately, before linkage.

Read ONLY the planning PDFs in data/cache/study11/verify. No outcomes,
network access or report-specific local corrections. Run with Python 3.12
and pypdf==7.4.2. The coordinate-bearing output must remain in that cache.
"""
import json
from hashlib import sha256
from io import BytesIO
from math import dist
from pathlib import Path
import re

if __package__:
    from .ethiopia import PLANS, TABLES, audit, require
else:
    from ethiopia import PLANS, TABLES, audit, require

CACHE = Path(__file__).resolve().parents[2] / "data/cache/study11/verify"
PAIR = re.compile(r"\b(\d{5,}) +(\d{5,})\b")
SOUNDING = re.compile(r"(?<!\w)V(?:ES)?\d+(?: +& +V\d+)?\b")
# Annex 14, PDF page -> (chapter 6 table, within-table priority run, rows).
BLOCKS = {
    5: [(1, 1, 3), (2, 1, 3)],
    8: [(3, 1, 3), (4, 1, 3)],
    12: [(6, 1, 3), (6, 2, 3)],
    14: [(8, 1, 2), (9, 1, 3)],
    17: [(10, 1, 3), (11, 1, 3)],
    20: [(12, 1, 3), (13, 1, 3)],
    23: [(14, 1, 3)],
    24: [(15, 1, 3)],
    26: [(16, 1, 3), (16, 2, 3), (17, 1, 3)],
}
# Latest field visit dates reported for the cluster, not certification of
# availability on that date. Cluster 7's two visits are on pp. 23 and 24.
VISITS = {1:"2019-12-28", 2:"2019-12-31", 3:"2020-02-12", 4:"2020-01-30",
          5:"2019-12-25", 6:"2019-12-20", 7:"2019-12-11", 8:"2020-02-26"}


def document(number):
    from pypdf import PdfReader

    require(number in (53, 139), "Planning documents only")
    raw = (CACHE / f"{number}.pdf").read_bytes()
    require(sha256(raw).hexdigest() == PLANS[number][1], "Unexpected planning PDF revision")
    reader = PdfReader(BytesIO(raw))
    return lambda n: reader.pages[n - 1].extract_text(extraction_mode="layout")


def tolerances(read):
    """Recommended displacement radius in metres. Table 6.0 on PDF page 58."""
    table = read(58).split("Table 6.0.", 1)[1]
    result = {int(i): int(radius) for i, radius in
              re.findall(r"^ *([1-8]) +[A-Za-z ]+?(\d+) *$", table, re.M)}
    require(result == {1:10, 2:100, 3:100, 4:10, 5:20, 6:50, 7:100, 8:10}, "Check local radii")
    return result


def main_rows(read):
    radius = tolerances(read)
    known = audit()["main_report_sequences"]
    for number, cluster, page, lengths in TABLES:
        text = read(page)
        title = re.search(rf"Table +6[.]{number}[.]? +Recommended +drilling +sites +for +(.+?) +\(", text)
        require(title, f"Check main planning table 6.{number}")
        target = " ".join(title[1].split())
        body = text[title.end():]
        require("UTM37N" in body, "Review UTM zone")
        pages = [(page, body)]
        if number == 3:
            pages.append((page + 1, read(page + 1)))
        # In table 6.16 VES references can sit on separate lines.
        codes = [" ".join(x.split()) for _, s in pages for x in SOUNDING.findall(s)]
        rows = [(p, line, pair) for p, s in pages for line in s.splitlines()
                if (pair := PAIR.search(line))]
        require(len(rows) == len(codes) == sum(lengths), "Unexpected table length")
        offset = 0
        for seq, count in enumerate(lengths, 1):
            ref = next(x for x in known if x["table"] == f"6.{number}" and x["sequence"] == seq)
            require(ref["ves_in_priority_order"] == codes[offset:offset+count], "Unexpected priority")
            for rank in range(1, count+1):
                p, line, pair = rows[offset]
                require(re.search(r"\b([123])\b", line[pair.end():])[1] == str(rank), "Main rank changed")
                value = re.search(r"\b(\d{2,3})(?: *\+ *20 *%)? *$", line)
                if number == 9 and rank == 1:  # right column above coordinate line
                    value = re.search(r"Alluvial +and +(\d{3})\s+underlying", body)
                require(value, "Check depth column")
                label = target.split(" and ")[seq - 1] if number == 6 else target
                yield dict(table=f"6.{number}", sequence=seq, target=label, cluster=cluster,
                           page=p, rank=rank, zone=37, ves=codes[offset], depth_m=int(value[1]),
                           depth_plus_pct=20 if number >= 6 else None, tolerance_m=radius[cluster],
                           easting=int(pair[1]), northing=int(pair[2]))
                offset += 1


def field_labels(page, text, lines):
    # Table rows only. VES numbers in the narrative and phone numbers in
    # participant lists must never be treated as candidate coordinates.
    if page == 5:
        return [("V"+re.search(r"(\d+) +P[123]", x)[1], int(re.findall(r"P([123])", x)[-1])) for x in lines]
    if page == 12:
        # Row 2 reads "ES2" in this export. The number, rank and XY agree.
        return [("VES"+re.search(r"ES(\d+) ", x)[1], int(re.search(r"Priority +([123])", x)[1])) for x in lines]
    if page in (23, 24):
        codes = SOUNDING.findall(text)
        require(len(codes) == len(lines), "Check handover table")
        return [(code, int(re.search(r"PDSP([123])", x)[1])) for code, x in zip(codes, lines)]
    out = []
    for line in lines:
        ves = SOUNDING.search(line)
        require(ves, "Check field VES")
        out.append((" ".join(ves[0].split()), int(re.search(r"\b([123])\b", line[ves.end():])[1])))
    return out


def field_rows(read, main):
    index = {(r["table"], r["sequence"], r["ves"]): r for r in main}
    require(len(index) == len(main) == 50, "Ambiguous main identity")
    for page, groups in BLOCKS.items():
        text = read(page)
        lines = [line for line in text.splitlines() if PAIR.search(line)]
        require(len(lines) == sum(x[2] for x in groups), "Unexpected field table length")
        labels = field_labels(page, text, lines)
        if page == 17:
            displaced = re.findall(r"\bX=(\d{5,})\s+Y=(\d{5,})\b", text)
            require(len(displaced) == 2, "Check alternate pegs")
        offset = 0
        for number, seq, count in groups:
            for rank in range(1, count+1):
                line = lines[offset]
                ves, reported = labels[offset]
                require(reported == rank, "Field rank conflict")
                ref = index.pop((f"6.{number}", seq, ves))
                pairs = [tuple(map(int, coords)) for coords in PAIR.findall(line)]
                require(len(pairs) == (2 if page in (23, 24) else 1), "Review peg columns")
                proposed = pairs[0]
                xy = pairs[-1]
                source = "annex_table"
                if number == 11 and rank in (1, 3):
                    xy = tuple(map(int, displaced[0 if rank == 1 else 1]))
                    source = "alternative_peg"
                if page in (23, 24):
                    source = "handed_over"
                # Inaccessible at the recorded visit. Keep alternatives in
                # the planning inventory, without calling any of them dry.
                access = (number, rank) in {(3, 3), (4, 3), (10, 3), (13, 2)}
                original = (ref["easting"], ref["northing"])
                yield dict(ref, page=page, rank=rank, main_rank=ref["rank"],
                           proposed_easting=proposed[0], proposed_northing=proposed[1],
                           easting=xy[0], northing=xy[1], location_source=source,
                           access_issue=access, main_offset_m=round(dist(original, xy), 2),
                           proposed_disagrees=proposed != original,
                           visit_end="2019-12-10" if page == 23 else VISITS[ref["cluster"]])
                offset += 1
    require(not index, "Omitted original candidates")


def extract():
    main = list(main_rows(document(53)))
    field = list(field_rows(document(139), main))
    return dict(main=main, field=field)


def summary(result):
    main, field = result["main"], result["field"]
    return dict(main_rows=len(main), field_rows=len(field),
                rank_differences=sum(r["rank"] != r["main_rank"] for r in field),
                first_differences=sum(r["rank"] == 1 and r["main_rank"] != 1 for r in field),
                table_disagreements=sum(r["proposed_disagrees"] for r in field),
                final_locations_changed=sum(r["main_offset_m"] > 0 for r in field),
                final_over_50m=sum(r["main_offset_m"] > 50 for r in field),
                final_over_local_radius=sum(r["main_offset_m"] > r["tolerance_m"] for r in field),
                first_over_local_radius=sum(r["rank"] == 1 and r["main_offset_m"] > r["tolerance_m"]
                                            for r in field),
                final_over_100m=sum(r["main_offset_m"] > 100 for r in field),
                access_flags=sum(r["access_issue"] for r in field))


if __name__ == "__main__":
    data = extract()
    print(json.dumps(summary(data), indent=2))
