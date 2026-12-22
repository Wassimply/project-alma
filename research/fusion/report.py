"""Produce a self-contained, offline study brief from aggregate results."""
import base64
import json
from signals import OUT

s = json.loads((OUT/'summary.json').read_text())
score = s['pooled']['scores']
def error(k):
    return score[k]['log_mae']
def pct(x):
    return f'{x*100:.1f}%'

chart = base64.b64encode((OUT/'comparison.png').read_bytes()).decode()
rows = ''
for key,label in [('satellite','Satellite'),('vibration','Vibrations'),('satellite_geology','Satellite + geology'),('fusion','All three')]:
    rows += f'<tr><td>{label}</td>'
    for m in [key,'astra_'+key]:
        rows += f"<td>{error(m):.4f}</td><td>{pct(s['within_block']['concordance'][m])}</td>"
    rows += '</tr>'
reduction = 1-error('astra_fusion')/error('astra_satellite_geology')
rotations = ', '.join(f"{x['log_mae']:.4f}" for x in s['rotations'])
top = s['highest_flow']
html = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Project ALMA | Ground vibrations and well discharge</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;color:#171818;font:17px/1.56 'Helvetica Neue',Arial,sans-serif}}
main{{width:min(94%,900px);margin:36px auto 70px;padding:0 2%}}
nav,small{{font:13px/1.6 ui-monospace,monospace;letter-spacing:.03em;color:#2e3ae8}}
nav{{border-bottom:1px solid #ddd;padding-bottom:18px;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}}
h1{{font-size:clamp(36px,6vw,61px);letter-spacing:-.045em;line-height:1.05;margin:40px 0 22px}}
h2{{font-size:25px;letter-spacing:-.03em;margin:30px 0 8px}}p{{margin:10px 0 16px}}.lead{{font-size:21px;line-height:1.43}}
a{{color:#2e3ae8}}img{{width:100%;height:auto;display:block}}figure{{margin:24px 0;border:1px solid #eee}}
table{{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums}}td,th{{padding:9px;text-align:right;border-bottom:1px solid #e8e8e8}}
th:first-child,td:first-child{{text-align:left}}tr:last-child td{{color:#2e3ae8;font-weight:600}}
aside{{background:#fafafa;padding:18px 22px;border-left:3px solid #2e3ae8}}footer{{font-size:14px;margin-top:30px;color:#555}}
@media(max-width:580px){{table{{font-size:12px}}td,th{{padding:6px 3px}}}}@media print{{figure,table,aside{{break-inside:avoid}}h2{{break-after:avoid}}body{{font-size:14px}}}}
</style><main>
<nav><b>ALMA / WATER SECURITY IN MENA</b><span>RESEARCH NOTE 07 · 22 DEC 2026</span></nav>
<h1>Can ground vibrations help predict well discharge?</h1>
<p class="lead">Adding ground vibrations to satellite imagery and geology improved Astra’s estimates in all three test regions. Across {s['pooled']['n']} producing wells, average log error fell by <b>{pct(reduction)}</b>. A conventional random forest achieved the lowest pooled error. Both struggled to rank sites.</p>
<aside><b>What the pilot can tell us</b><br>It tests estimated pumping rates at known wells using a professional instrument nearby. No dry holes were in the matched sample. The ability to discover water in MENA remains an open question.</aside>
<figure><img src="data:image/png;base64,{chart}" alt="Comparison of Astra and random forest errors across four input combinations"></figure>
<h2>Which well would you investigate?</h2>
<p>We checked whether each model ranked the stronger well first in pairs from the same test region. With all three inputs Astra got {pct(s['within_block']['concordance']['astra_fusion'])} and the forest {pct(s['within_block']['concordance']['fusion'])}. The 54 comparisons share wells. Ties get half credit. Chance is 50%.</p>
<table><thead><tr><th rowspan="2">Input</th><th colspan="2">Random forest</th><th colspan="2">GPT-6.3 Astra</th></tr><tr><th style="text-align:right">Error ↓</th><th>Order ↑</th><th>Error ↓</th><th>Order ↑</th></tr></thead><tbody>{rows}</tbody></table>
<p>Astra’s predictions missed the largest discharge by a wide margin. The well produced {top['observed']:g} US gallons per minute in its test. Astra predicted {top['astra']:g}, and the forest predicted {top['forest']:.2f}.</p>
<h2>How the test worked</h2>
<p>We processed 139 three-axis recording files, screened for duplicates, checked dates and positions, and linked each eligible station to a different measured well within 250 m. Median distance was {s['matches_m'][1]:g} m. Each station was paired with a Landsat 5 image from May 1999 and mapped surface geology. The ground recordings may postdate drilling.</p>
<p>We held out three geographic groups in turn. No well or station in a test group was within 1 km of a training well or station. The models received examples with known outcomes and test inputs with the outcomes hidden. The northern group was our primary holdout. The satellite-only forest did best there.</p>
<h2>Did the correct recording matter?</h2>
<p>We deliberately paired test sites with other sites’ vibration data in three follow-up controls. Astra’s errors rose to {rotations}, compared with {error('astra_fusion'):.4f} for correctly paired inputs. The forest’s advantage from adding vibrations disappeared in a separate leave-one-site-out test at 250 m. The findings need independent replication.</p>
<p>Five of the initial 25 matches failed a subsequent audit of recording headers and duplicate data. We rebuilt every comparison on the remaining 20. Only the corrected results appear here.</p>
<aside><b>Next test</b><br>Record vibrations at the exact sites before drilling, include dry and saline outcomes, compare affordable and professional sensors side by side and reserve an entire new basin for testing.</aside>
<footer><a href="https://wassimply.github.io/project-alma/">Project ALMA</a> · <a href="https://github.com/Wassimply/project-alma/blob/main/notebooks/07_groundwater_fusion.ipynb">Executed notebook</a> · <a href="https://github.com/Wassimply/project-alma/tree/main/research/fusion">Methods and code</a><br>Sources · <a href="https://doi.org/10.5066/P9WBXE5F">USGS Tug Hill</a> · <a href="https://data.ny.gov/d/6gke-uhe4">NY DEC wells</a> · <a href="https://nysm.nysed.gov/research-collections/geology/gis">NY State Museum</a> · <a href="https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l2/items/LT05_L2SP_015030_19990517_02_T1">Landsat 5</a><br>Exploratory research. No drilling recommendation.</footer>
</main></html>"""
(OUT/'brief.html').write_text(html)
