"""Build a planning inventory in memory from local, fingerprinted PDFs."""
import hashlib
import re
from io import BytesIO
from pathlib import Path

CACHE = Path(__file__).resolve().parents[2] / "data/cache/study11/verify"
# Documents 53, 131 and 139 in the GW4E public catalogue.
PLANS = {
    53: ("AW_077.2_AV_180856_MAIN_Report_Phase_2-01092020.pdf",
         "71bd4bbc45e0ffc2d3c5c294b3eb749915ea0b3c014427a9e231d22b70bb009a"),
    131: ("Annex_3_AW_173_KG_180856__Technical_Report_6_Geophysic_survey_31032020.pdf",
          "5c33440c192dfa71c6a761745d79dbe27a66e255819915fb68d73e6c07d4efc0"),
    139: ("AW_138.2_DB_180856_Annex_14_Drilling_site_marking_-280820_KG.pdf",
          "16536ec891fc065d377db60ba819b83e3e06d1120a48a080644e9a9f287e2786"),
}
# Chapter 6 recommendation tables only. Tables 6.5 and 6.7 are water quality.
# Tuples give table, cluster, first PDF page, lengths of priority sequences.
TABLES = [
    (1, 1, 60, [3]), (2, 1, 61, [3]), (3, 2, 62, [3]), (4, 2, 64, [3]),
    (6, 3, 69, [3, 3]), (8, 4, 74, [2]), (9, 4, 78, [3]),
    (10, 5, 79, [3]), (11, 5, 80, [3]), (12, 6, 82, [3]), (13, 6, 83, [3]),
    (14, 7, 85, [3]), (15, 7, 86, [3]), (16, 8, 88, [3, 3]), (17, 8, 90, [3]),
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def planning_document(number):
    from pypdf import PdfReader

    data = (CACHE / f"{number}.pdf").read_bytes()
    require(hashlib.sha256(data).hexdigest() == PLANS[number][1], "Planning document changed")
    return PdfReader(BytesIO(data))


def priorities(report):
    for number, cluster, page, lengths in TABLES:
        raw = report.pages[page - 1].extract_text(extraction_mode="layout")
        match = re.search(rf"Table +6[.]{number}[.]?\s+Recommended\s+drilling\s+sites", raw)
        require(match, f"Check table 6.{number}")
        table = raw[match.end():]
        if number == 3:
            table += "\n" + report.pages[page].extract_text(extraction_mode="layout")
        # A VES code may sit one text line above its priority. Keep source order.
        # The paired reference in 6.9 describes one recommendation.
        codes = re.findall(r"(?<!\w)V(?:ES)?\d+(?: +& +V\d+)?\b", table)
        ranks = [int(x) for x in re.findall(r"\b\d{5,} +\d{5,}\b.*?\b([123])\b", table)]
        expected = [n for size in lengths for n in range(1, size + 1)]
        require(len(codes) == sum(lengths) and ranks == expected, f"Check ranks in 6.{number}")
        start = 0
        for seq, size in enumerate(lengths, 1):
            yield {"table": f"6.{number}", "pdf_page": page, "cluster": cluster,
                   "sequence": seq, "ves_in_priority_order": [
                       " ".join(x.split()) for x in codes[start:start + size]]}
            start += size


def audit():
    report = planning_document(53)
    geo = planning_document(131)
    marks = planning_document(139)
    sequences = list(priorities(report))
    require("Jul 15, 2019" in geo.pages[0].extract_text(), "Check geophysics cover")
    require("51 sites" in marks.pages[3].extract_text(), "Check Annex 14 inventory")
    overrides = {}
    for number, page, references in [(3, 8, [12, 10, 16]), (17, 26, [3, 1, 21])]:
        lines = marks.pages[page - 1].extract_text()
        for rank, reference in enumerate(references, 1):
            require(re.search(rf"\bV{reference} +{rank}\b", lines), "Check field priorities")
        overrides[f"6.{number}"] = {"annex_14_page": page, "ves_in_priority_order": [
            f"V{ref}" for ref in references]}
    return dict(planning_sources=[dict(document=k,sha256=v[1]) for k,v in PLANS.items()],
                main_report_sequences=sequences, recommendation_rows=50,
                annex_14_stated_sites=51, annex_14_conflicts_checked=overrides)


def check(a):
    rows = a["main_report_sequences"]
    require(len(rows) == 17 and set(s["cluster"] for s in rows) == set(range(1, 9)), "Scope")
    require(a["recommendation_rows"] == sum(len(s["ves_in_priority_order"]) for s in rows)
            == 50 and a["annex_14_stated_sites"] == 51, "Count discrepancy")
    for s in rows:
        names = s["ves_in_priority_order"]
        require(all(re.fullmatch(r"V(?:ES)?\d{1,2}(?: & V\d{1,2})?", v) for v in names),
                "Check VES codes")
        if s["table"] in a["annex_14_conflicts_checked"]:
            field = a["annex_14_conflicts_checked"][s["table"]]["ves_in_priority_order"]
            require(names[0] != field[0] and sorted(names) == sorted(field), "Priority change")
