"""Build all six offline Study 09 notebooks from the anonymous research release.

Run with the project's Python interpreter. A private temporary Jupyter kernel
spec points to that interpreter. Saved notebooks retain the common python3 spec.
No refit, protected locations, source cache, credentials or remote calls required.
"""

import json
import os
import sys
import tempfile
from pathlib import Path
from textwrap import dedent

import nbformat as nb
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[2]
NAMES = [
    "13_sources_and_cohorts",
    "14_study09_design",
    "15_regional_benchmark",
    "16_multimodal_astra",
    "17_validation_and_cost",
    "18_study09_report",
]

BOOT = """
import hashlib, json, math
from pathlib import Path
from io import BytesIO
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from IPython.display import Image, display

root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / "results/groundwater/study09").is_dir())
out = root / "results/groundwater/study09"
study = root / "research/study09"
read = lambda name: json.loads((out / f"{name}.json").read_text(encoding="utf8"))
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
blue, ink, gray, pale = "#2E3AE8", "#171818", "#737474", "#D9DCFA"
mpl.rcParams.update({"font.family":"DejaVu Sans", "font.size":10, "axes.spines.top":False,
                     "axes.spines.right":False, "axes.spines.left":False, "axes.edgecolor":"#ddd",
                     "axes.labelcolor":ink, "ytick.major.size":0, "xtick.color":gray, "ytick.color":ink})
def chart(title, w=8.6, h=3.2):
    fig, ax = plt.subplots(figsize=(w,h), layout="constrained")
    ax.set_title(title, loc="left", weight="bold", color=ink, pad=14, fontsize=12)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#ECECEC")
    return fig, ax

def show(fig):
    stream = BytesIO()
    fig.savefig(stream, format="png", dpi=145, facecolor="white", metadata={"Software":"ALMA"})
    plt.close(fig)
    display(Image(data=stream.getvalue(), width=820))
"""

LOCK = """
def locked(arm):
    scores = read(arm + "_lock")
    record = read("pilots")[arm]
    assert scores["private_lock_sha256"] == record["prediction_sha256"]
    assert digest(study / "PROTOCOL.md") == scores["design"]
    assert digest(out / ("astra_" + arm + ".json")) == scores["astra"]
    assert "outcomes" not in scores
    group = np.asarray(scores["groups"])
    priority = np.asarray(scores["tie"])
    assert len(set(priority)) == len(group) == record["n"]
    values = {name:np.asarray(s,float) for name,s in scores["methods"].items()}
    assert all(len(x)==len(group) and np.isfinite(x).all() for x in values.values())
    return record, values, group, priority

def rank_sites(score, group, priority, rate=0.0):
    # Rank BEFORE touching outcomes. A follow-up costs one unit. Screening applies to all sites.
    pick = np.zeros(len(score), bool)
    for g in np.unique(group):
        pos = np.flatnonzero(group==g)
        if len(pos)<4:
            continue
        quota = math.ceil(len(pos)/4)
        left = math.floor(quota-rate*len(pos)+1e-9)
        assert left>=0
        order = sorted(pos, key=lambda i: (-score[i], priority[i]))
        pick[order[:left]] = True
    return pick
"""


def cells(number):
    page = nb.v4.new_notebook(
        metadata={
            "kernelspec": {
                "name": "python3",
                "display_name": "Python 3",
                "language": "python",
            }
        }
    )

    def md(text):
        page.cells.append(nb.v4.new_markdown_cell(dedent(text).strip()))

    def code(text):
        page.cells.append(nb.v4.new_code_cell(dedent(text).strip()))

    def begin(title, question):
        md(f"""**PROJECT ALMA   /   STUDY 09   /   {number - 12:02} OF 06**

# {title}

{question}

[Study design](../research/study09/DESIGN.md) · [Analysis rules](../research/study09/PROTOCOL.md) · [Saved evidence](../results/groundwater/study09/)

Run from the project root or the notebooks directory. This offline audit reads the saved research outputs. Source reconstruction and live inference are separate operations.""")
        code(BOOT)

    if number == 13:
        begin(
            "Which records answer a groundwater question?",
            "A water strike, a pump test, a suitability judgment and a sensor reading answer different questions. This inventory keeps the units and the reasons for exclusions visible.",
        )
        md("""## 1 · Follow the denominator

The two regional drilling reports are from South Africa. Mapumulo provides six earlier examples. Bedford and Adelaide form one later evaluation campaign. In Tanzania we link electrical soundings to individual drilling attempts. For Madagascar we check whether the same station has two measurements.""")
        code("""
        p, sa, tz, j, q = map(read, ["pilots","south_africa","tanzania","jangany","quality"])
        mw, ta, jq = p["malawi"]["audit"], tz["audit"], j["qc"]
        inv = sa["inventory"]
        assert ta["drilling_attempts"] == ta["matched"] + sum(ta["excluded"].values())
        assert sum(tz["labels"][k] for k in ("confirmed_water","explicit_no_groundwater","unresolved")) == ta["matched"]
        assert sum(j["line_sizes"]) == jq["matched"] == jq["waveforms"] - jq["unmatched_waveforms"]
        assert sum(x["reported"] for x in inv.values()) == 36
        assert not any(mw["nonempty"].values())
        later = [inv[k] for k in ("Bedford", "Adelaide")]
        groups = [
            ("Malawi",mw["n_raw"],p["malawi"]["n"],"Later southern suitability judgments"),
            ("South Africa",sum(t["reported"] for t in later),sum(t["within_town"] for t in later),"Located attempts, 2010"),
            ("Tanzania",ta["drilling_attempts"],ta["matched"],"Dated electrical links"),
            ("Madagascar",jq["waveforms"],jq["matched"],"Matched geophysical stations"),
            ("Bagoué",431,p["electrical"]["n"],"Previously studied rock subset"),
            ("Tunisia and Iraq",sum(s["rows"] for s in q["surveys"].values()),
             sum(s["included"] for s in q["surveys"].values()),"Initial quality comparisons"),
        ]
        cohort = pd.DataFrame(groups, columns=["Area","Inventory","Used","Definition"]).set_index("Area")
        display(cohort)
        print("Malawi after date, location and grouping checks", mw["distinct_groups"])
        print("Tanzania exclusions", ta["excluded"])
        print("Tanzania exact matches", ta["exact_coordinates"], "of",ta["matched"])
        """)
        code("""
        fig,ax = chart("Records used in each comparison", h=3.5)
        y = np.arange(len(cohort))
        pct = 100 * cohort.Used / cohort.Inventory
        ax.barh(y, [100]*len(y), color="#F2F2F2", height=.52)
        ax.barh(y,pct,color=blue,height=.52)
        for i,(raw,used) in enumerate(zip(cohort.Inventory,cohort.Used)):
            ax.text(102,i,f"{used} / {raw}",va="center",fontsize=9)
        ax.set(yticks=y,yticklabels=cohort.index,xlim=(0,120),xticks=[0,25,50,75,100],
               xlabel="Share of source records used (%)")
        ax.invert_yaxis()
        show(fig)
        """)
        md("""Different designs account for much of the variation. Malawi intentionally reserves a later southern sample. The electrical comparison in Côte d’Ivoire holds out one rock class. The bars are coverage fractions and say nothing about prediction accuracy.

## 2 · What can we test?

An independent confirmation requires an eligible outcome, known timing, a matched comparison and adequate independent surveys. No pilot meets this standard. We can still learn from the component tests.""")
        code("""
        cells = []
        for arm in ["09A · regional","09B · all sensors"]:
            for outcome in ["Discovery","Quality"]:
                for setting in ["No examples","Five earlier examples"]:
                    if arm.startswith("09B"):
                        limit = "No full sensor cohort with verified outcomes"
                    elif outcome=="Discovery":
                        limit = "No adequate independent planned-depth labels"
                    else:
                        limit = "Quality proxies and timing limits" if setting=="No examples" else "No confirmed local chemistry history"
                    cells.append((arm,outcome,setting,limit))
        assert len(cells)==8
        display(pd.DataFrame(cells,columns=["Arm","Outcome","Setting","Barrier to confirmation"]))
        print("Unused Malawi measurements", mw["nonempty"])
        """)
        md("""## 3 · Source register and privacy

The exported inputs retain source fingerprints without exposing precise well locations. South Africa’s hash concerns the normalized transcription because direct access to the PDF files failed. The supplied drilling totals cannot establish a complete registry of unselected places.

[Source review](../research/study09/EVIDENCE.md) · [Malawi records](https://github.com/openwashdata/drillingdata) · [South African reports](../research/study09/south_africa.md) · [Tanzania links](../research/study09/tanzania.md) · [Jangany archive](https://zenodo.org/records/12570786) · [Bagoué archive](https://zenodo.org/records/5571534) · [Quality surveys](../research/study09/quality.md)""")
        code("""
        hashes = {"Jangany archive":jq["archive_sha256"], **sa["sources"]["input_sha256"],
                  **q["sources"], **{f"Tanzania {k}":v["sha256"] for k,v in ta["sources"].items() if "sha256" in v}}
        assert all(len(bytes.fromhex(h))==32 for h in hashes.values())
        assert digest(out/"south_africa_picks.csv")==sa["sources"]["audit_sha256"]
        print(len(hashes),"source digests recorded. The table below shows their prefixes.")
        display(pd.DataFrame([(k,h[:16]) for k,h in hashes.items()],columns=["Source","SHA-256 prefix"]))
        """)
    elif number == 14:
        begin(
            "Freeze the comparison before scoring",
            "This audit checks group counts, separation, request fingerprints and how much independent evidence the proposed test would need. The original source audit exposed some outcomes. These pilots remain exploratory.",
        )
        md("""## 1 · Define the outcome before selecting candidates

| Task | Observable event | Main limitation |
| --- | --- | --- |
| Discovery | A recorded strike by a known planned depth | Dry status later in a well’s life is ambiguous |
| Productivity | A comparable pump test reaches the required flow | Airlift readings are a separate proxy |
| Quality | A sample passes a defined salinity screen | Reported conductivity and dissolved solids stay separate |
| Instrument test | A reading predicts a separate geophysical estimate | The target is a physical measurement |

The two score files contain anonymized ranks or probabilities. Each file is linked to its saved reader responses and local analysis rules. Private source coordinates are unavailable to this offline notebook.""")
        code(LOCK)
        code("""
        m, mv, group, priority = locked("malawi")
        e, ev, rock, second = locked("electrical")
        tr = read("malawi_lock")["training"]
        assert tr["local"]["n_train"] - tr["external"]["n_train"] == m["audit"]["support"] == 5
        assert min(row["min_distance_metres"] for row in tr.values()) > 1000
        assert set(group)=={2022,2023,2024}
        assert len(rock)==read("electrical_lock")["training"]["held"]==82
        display(pd.DataFrame(tr).T.rename(index={"external":"No local examples","local":"Five local examples"}))
        quotas = pd.Series(group).value_counts().sort_index().rename("Candidates").to_frame()
        quotas["Quota"] = np.ceil(quotas.Candidates / 4).astype(int)
        display(quotas)
        print("Bagoué training and evaluation records", read("electrical_lock")["training"])
        """)
        md("""The 30 Malawi targets are held fixed in both settings. No local example comes from a test year. The training process checks site overlap and dates before releasing the summary. The anonymous exports support checks on counts and reported distances, but a new location audit requires the source files.

## 2 · Power comes from independent surveys

A win requires improvement even under the least favourable missing outcomes. A tie counts as a non-win. We compare against a 50% probability of a strict win with a one-sided exact binomial tail. The eight proposed comparisons divide the 5% family allowance equally.""")
        code("""
        from scipy.stats import binom
        design = read("power")
        n = np.arange(1,401)
        results = {}
        for family in ("single_test","full_family"):
            study_power = design[family]
            alpha = .05 / study_power["claims"]
            # Enumerate the smallest number of wins whose upper tail clears alpha.
            threshold = np.array([np.count_nonzero(binom.sf(np.arange(i+1)-1,i,.5)>alpha) for i in n])
            assert n[np.flatnonzero(threshold<=n)[0]] == study_power["first_possible"]
            for rate,record in study_power["rates"].items():
                p = binom.sf(threshold-1,n,float(rate))
                np.testing.assert_allclose([p[int(k)-1] for k in record["power"]],list(record["power"].values()))
                first = int(n[np.flatnonzero(p>=.80)[0]])
                assert first==record["first_n_at_80pct"]
                results[(float(rate),study_power["claims"])] = first
        display(pd.Series(results).unstack().rename(columns={1:"Single test",8:"Eight tests"}).rename_axis("True survey win rate"))
        print("Four wins out of four under chance",binom.sf(3,4,.5))
        """)
        code("""
        fig,ax=chart("Independent surveys first reaching 80% power")
        table = pd.Series(results).unstack().sort_index()
        for i,(rate,row) in enumerate(table.iterrows()):
            ax.plot([row[1],row[8]],[i,i],color=pale,lw=4)
            ax.scatter([row[1],row[8]],[i,i],c=[gray,blue],s=55,zorder=3)
            ax.annotate(str(row[8]),(row[8],i),xytext=(9,0),textcoords="offset points",va="center",color=blue)
        ax.set(yticks=range(len(table)),yticklabels=[f"{v:.0%} win rate" for v in table.index],
               xlabel="Survey count    ·    Gray = single test    /    Blue = eight tests", xlim=(0,310),ylim=(-.55,3.55))
        show(fig)
        """)
        md(
            """A perfect count of eight wins can clear the eight-test threshold. Reliable planning needs more surveys if wins are less common. Exact power changes in steps as the number of required wins increases. The table gives the first sample size that reaches 80% for each scenario. No observed pilot win rate was used to choose these scenarios."""
        )
    elif number == 15:
        begin(
            "Rank sites with and without local records",
            "The regional test compares a fixed survey budget across methods. A Malawi survey judgment, a South African drilling observation and a Tunisian salinity measurement remain separate outcomes.",
        )
        md("""## 1 · Malawi • A decision on further development

Suitability is a published judgment about whether to proceed. The archive has no populated strike or discharge column. A successful pick here means the team recorded a positive judgment. The original proposed comparison uses Extra Trees with all map inputs against a rule favouring lower terrain.""")
        code(LOCK)
        code("""
        m,x,gr,tie=locked("malawi")
        chosen={k:rank_sites(v,gr,tie) for k,v in x.items()}
        y=np.array(m["outcomes"],float)
        assert len(y)==30 and sum(y==1)==15
        rows=[]
        for name,a in chosen.items():
            row=m["methods"][name]
            hits=int(np.nansum(y[a]))
            assert a.sum()==row["picks"]==8 and hits==row["confirmed"]
            rows.append((name,hits,*row["tie_range"],row["auc"],row.get("brier")))
        results=pd.DataFrame(rows,columns=["Method","Picks passing","Tie low","Tie high","AUC","Brier"]).set_index("Method")
        display(results.round(3).fillna("—"))
        print("Expected confirmed picks under uniform selection", round(m["uniform_expected_confirmed"],2))
        """)
        code("""
        fig,ax=chart("Malawi  /  Positive survey judgments in eight selections",h=4.25)
        keys=["all","logistic","terrain","satellite","rainfall","neighbors","astra","hybrid"]
        labels=["All inputs · trees","All inputs · logistic","Terrain","Terrain + imagery","Terrain + rain","Nearby records","Astra","Trees + Astra"]
        for group,color,offset,label in [("external",ink,-.16,"No local records"),("local",blue,.16,"Five earlier records")]:
            s=results.loc[[group+"_"+k for k in keys]]
            pos=np.arange(len(keys))+offset
            ax.hlines(pos,s["Tie low"],s["Tie high"],color=color,alpha=.32,lw=3)
            ax.scatter(s["Picks passing"],pos,c=color,s=40,label=label)
        ax.axvline(results.loc["relief","Picks passing"],c=gray,ls="--",lw=1,label="Relief rule")
        ax.set(xlim=(-.15,8.15),xticks=range(9),yticks=range(len(keys)),yticklabels=labels)
        ax.invert_yaxis()
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.08),frameon=False,ncol=3,fontsize=9)
        show(fig)
        """)
        md(
            """The horizontal segments span all ways of resolving tied scores. These **tie ranges** show how much the cutoff depends on ordering. The logistic model’s six positive picks are a secondary finding among several tested methods. Inspect the frozen selections by year below. The numbers index the anonymous score file only."""
        )
        code("""
        audit=[]
        for k in ("relief","external_all","external_logistic","external_astra","local_astra"):
            for year in sorted(set(gr)):
                ix=np.flatnonzero(chosen[k] & (gr==year))
                ix=sorted(ix,key=lambda i:(-x[k][i],tie[i]))
                audit.append((year,k,", ".join(str(i+1) for i in ix),len(ix),int(np.nansum(y[ix]))))
        display(pd.DataFrame(audit,columns=["Year","Method","Ranked anonymous rows","Selected","Positive"]))
        """)
        md("""### How well did the probabilities match the judgments?

Each dot averages one occupied probability bin of width 0.2. Larger dots contain more sites. The diagonal indicates equality. All 30 labels were available, so a false positive here means a selected site judged unsuitable. These are small descriptive checks. Average precision summarizes the precision–recall curve over all thresholds.""")
        code("""
        from sklearn.metrics import average_precision_score
        fig,ax=chart("Malawi  /  Predicted probability and observed share", h=4.1)
        ax.plot([0,1],[0,1],ls="--",color=gray,lw=1)
        diagnostics=[]
        for key, label, color, marker in [
            ("external_all","Trees",ink,"o"),("external_logistic","Logistic","#168074","^"),
            ("external_astra","Astra",blue,"s"),("local_astra","Astra with five examples","#AE5C17","D")]:
            scores=np.array(x[key],float)
            bins=np.minimum(4,(scores*5).astype(int))
            b=np.array([(scores[bins==k].mean(), y[bins==k].mean(), sum(bins==k)) for k in sorted(set(bins))])
            saved=m["methods"][key]
            np.testing.assert_allclose(b,[[r["mean_p"],r["actual"],r["n"]] for r in saved["calibration"]])
            ap=average_precision_score(y,scores)
            np.testing.assert_allclose(ap,saved["ap"])
            ax.scatter(b[:,0],b[:,1],s=14*b[:,2],facecolors="none",edgecolors=color,marker=marker,label=label)
            tp=int(y[chosen[key]].sum())
            diagnostics.append((label,tp,8-tp,tp/8,tp/15,ap))
        ax.set(xlim=(-.04,1.04),ylim=(-.06,1.06),xlabel="Mean predicted probability",ylabel="Share judged suitable")
        ax.legend(frameon=False,bbox_to_anchor=(1.02,1),loc="upper left",fontsize=9)
        show(fig)
        display(pd.DataFrame(diagnostics,columns=["Method","True positives","False positives","Precision","Recall","Average precision"]).round(3))
        """)
        md("""## 2 · South Africa • What six earlier records can teach us

Mapumulo provides four measured or dry airlift examples and five resolved strike outcomes. Check the later campaign against its anonymous joint counts. Tied constant scores make the tree model’s choices identical to the seeded draw. [Study design](../research/study09/south_africa.md) · [Interpretation](../research/study09/south_africa_results.md)""")
        code("""
        from scipy.stats import hypergeom
        sa=read("south_africa")
        csv=out/"south_africa_picks.csv"
        assert digest(csv)==sa["sources"]["audit_sha256"]
        counts=pd.read_csv(csv,na_values=["unresolved"])
        counts["hit"]=counts.n*counts.pick*counts.observed
        counts["quota"]=counts.n*counts.pick
        counts["unknown"]=counts.n*counts.pick*counts.observed.isna()
        display(counts.query("scenario=='all'").groupby(["outcome","method"])[["hit","quota","unknown"]].sum().astype(int))
        pmf=np.array([1.])
        for t in ["Bedford","Adelaide"]:
            inv=sa["inventory"][t]
            n=inv["within_town"]
            positive=inv["counts_geolocated"]["airlift_positive"]["positive"]
            q=math.ceil(n/4)
            pmf=np.convolve(pmf,hypergeom.pmf(np.arange(q+1),n,positive,q))
        np.testing.assert_allclose(pmf,sa["uniform_reference"]["pmf_by_count"],atol=1e-8)
        print(f"Random chance of at least six positive airlift results in eight picks  {pmf[6:].sum():.1%}")
        display(counts.query("scenario=='april' and town=='Adelaide' and outcome=='airlift_positive'").groupby("method")[["hit","quota"]].sum().astype(int))
        """)
        md("""Only Adelaide had five independent earlier local examples for the April comparison. Local calibration reduced logistic selections with positive airlift from two to one in two picks. That is too small to infer a general effect. Neither airlift nor water by depth reached establishes discovery by a planned depth.

## 3 · Tunisia and Iraq • Prioritize existing wells for sampling

The initial comparison excludes incomplete records. Expected hit counts split ties evenly. Dissolved solids use a 2,000 mg/L screen. Conductivity uses 3,000 µS/cm. Keep them separate. [Methods and source tables](../research/study09/quality.md)""")
        code("""
        quality=read("quality")
        rows=[]
        for area,v in quality["surveys"].items():
            uniform=v["quota"]*v["passes"]/v["included"]
            assert np.isclose(uniform,v["methods"]["uniform"]["expected_hits"])
            rows.append((area,v["target"],v["included"],v["passes"],v["quota"],uniform,
                         v["methods"]["relative_depth"]["expected_hits"],v["methods"]["deeper"]["expected_hits"]))
        water=pd.DataFrame(rows,columns=["Area","Screen","Wells","Passing","Quota","Uniform","Depth percentile","Deepest"])
        display(water.set_index("Area").round(2))
        for kind,block in water.groupby("Screen"):
            saved=quality["by_screen"][kind]
            assert block.Wells.sum()==saved["included"] and block.Passing.sum()==saved["passes"]
            np.testing.assert_allclose(block["Depth percentile"].sum(),saved["expected_hits"]["relative_depth"])
        checks=read("quality_checks")
        seasons=pd.DataFrame([{"Period":k,"Wells":v["n"],"Quota":v["quota"],
                              "Uniform":v["hits"]["uniform"]["lower"],
                              "Depth percentile":v["hits"]["relative_depth"]["lower"]}
                             for k,v in checks["mosul"].items()]).set_index("Period")
        display(seasons)
        """)
        md(
            """All 16 Erbil samples passed, so there was no scope for the model to improve selection. The Mosul follow-up reused the same eight wells. Its four campaigns are repeated observations. Notebook 17 restores the Oussja candidates with missing measurements."""
        )
    elif number == 16:
        begin(
            "What does Astra add to ground measurements?",
            "Audit new model requests, reconstruct the electrical shortlist and compare numerical processing with archived Astra readings. The Madagascar experiment predicts an electrical measurement. Tanzania links electrical soundings to drilling records. Neither provides a complete map, seismic and groundwater validation cohort.",
        )
        md("""## 1 · Verify the API receipts offline

Repeated identical requests count once toward spend. The two arms use separate saved responses. Anonymized score rows need not be in request order. The public audit checks the saved design, model, unique payloads and usage. Reconstructing the original media requires the restricted input preparation process.""")
        code(LOCK)
        code("""
        plans=json.loads((study/"reader_hashes.json").read_text())
        ledger=[]
        for arm in ("electrical","malawi"):
            record, values, groups, priority=locked(arm)
            data=read("astra_"+arm)
            assert plans[arm]==data["plan"] and data["design"]==digest(study/"PROTOCOL.md")
            unique={}
            for row in data["rows"]:
                assert row["model"]=="gpt-6.3-astra" and row["answer"]["valid"] and 0<=row["answer"]["p"]<=1
                assert unique.setdefault(row["request"],row)==row
            usage=[x["usage"] for x in unique.values()]
            ti=sum(x["input_tokens"] for x in usage)
            to=sum(x["output_tokens"] for x in usage)
            assert (len(unique),ti,to)==tuple(data["usage"][k] for k in ("calls","input","output"))
            assert data["usage"]["cached"]==data["usage"]["cacheWrite"]==0
            usd=(8*ti+40*to)/1e6  # Study-time assumptions, not an invoice
            np.testing.assert_allclose(usd,data["usage"]["estimatedUSD"])
            ledger.append((arm,len(data["rows"]),len(unique),ti,to,usd))
        costs=pd.DataFrame(ledger,columns=["Arm","Scored inputs","Unique calls","Input tokens","Output tokens","Estimated USD"])
        display(costs.set_index("Arm"))
        print(f"{costs['Unique calls'].sum()} unique requests, estimated USD {costs['Estimated USD'].sum():.4f}")
        """)
        md("""## 2 · Bagoué • Electrical width and contrast

The volcanic and sedimentary schist subset contains 82 historical sites. The task is to find records reporting flow above 1 m³/h. Study 08 had already studied this archive. Masked coordinates prevent independent geographic validation. The reader saw two interpreted values and no test outcomes.""")
        code("""
        e,x,g,tie=locked("electrical")
        np.testing.assert_allclose(x["hybrid"],(x["astra"]+x["tree"])/2)
        picks={k:rank_sites(v,g,tie) for k,v in x.items()}
        y=np.array(e["outcomes"],float)
        rows=[]
        for method,s in x.items():
            a=picks[method]
            assert a.sum()==21 and y[a].sum()==e["methods"][method]["confirmed"]
            # Pair concordance counts a tied positive and negative as half.
            delta=s[y==1][:,None]-s[y==0]
            auc=((delta>0)+.5*(delta==0)).mean()
            assert np.isclose(auc,e["methods"][method]["auc"])
            rows.append((method,int(y[a].sum()),*e["methods"][method]["tie_range"],auc))
        display(pd.DataFrame(rows,columns=["Method","Above 1 m³/h","Tie low","Tie high","Pair AUC"]).set_index("Method").round(3))
        """)
        md("""A perfect fixed shortlist can coexist with errors lower in the ranking. The product rule already reached the ceiling on these 21 choices. This experiment cannot establish a further gain from AI.

## 3 · Jangany • Predict an independent instrument reading

Study 08 supplied archived Astra estimates of ground resonance from a ten-minute H/V plot and accelerated waveform. Here an additional ridge model predicts log resistivity at 10–40 m from that frequency. Each fold holds out a complete survey line. [Matched analysis](../research/study09/jangany.md)""")
        code("""
        j=read("jangany")
        assert j["qc"]["used_astra_records"]==70 and j["qc"]["new_calls"]==0
        for name,h in j["inputs"].items():
            assert digest(root/name)==h
        sizes=np.array(j["line_sizes"])
        assert sizes.sum()==35
        errors=pd.DataFrame({k:r["line_mae"] for k,r in j["methods"].items()}).T
        pooled=np.average(errors.values,axis=1,weights=sizes)
        np.testing.assert_allclose(pooled,[v["mae_log"] for v in j["methods"].values()])
        stats=pd.DataFrame({"MAE":pooled,"Equal line MAE":errors.mean(axis=1),
                            "Lines improved":errors.lt(errors.loc["training_median"],axis=1).sum(axis=1)})
        stats["Error change (%)"]=100*(stats.MAE/stats.at["training_median","MAE"]-1)
        display(stats.round(4))
        """)
        code("""
        order=["curve_250","curve_600","curve_1200","astra_audio_600","astra_plot_600","hybrid_600"]
        labels=["H/V, 250 s","H/V, 600 s · primary","H/V, 1,200 s","Astra audio peak","Astra plot peak","Plot + H/V curve"]
        fig,ax=chart("Log-resistivity error change against the training median",h=3.9)
        for i,k in enumerate(order):
            omit=j["methods"][k]["change_omit_line_pct"]
            ax.hlines(i,min(omit),max(omit),lw=2.5,color=pale)
            ax.scatter(omit,[i]*5,color=gray,s=16,zorder=3)
            ax.scatter(stats.at[k,"Error change (%)"],i,color=blue,s=54,zorder=4)
        ax.axvline(0,lw=.8,c=ink)
        ax.set(yticks=range(len(order)),yticklabels=labels,xlabel="Change in error (%)    ·    Lower is better")
        ax.invert_yaxis()
        show(fig)
        """)
        md("""Blue marks use all lines. Gray marks refit after removing one line. The plot model improved only two of five individual lines. The hybrid lost its advantage under one omission. The five lines belong to one campaign.

## 4 · Tanzania • Match electrical soundings to actual drilling

The electrical profiles predate drilling. There are no matched seismic records. Only three groups contain enough candidates for selection. Missing outcomes are retained. Fractional scores reflect equal weighting among tied choices. [Tanzania analysis](../research/study09/tanzania.md)""")
        code("""
        t=read("tanzania")
        comp=t["comparisons"]["within_100m_encounter"]
        assert sum(math.ceil(n/4) for n in comp["shortlist_group_sizes"])==comp["selected"]
        assert t["audit"]["min_lead_days"]>0 and t["labels"]["regions_with_confirmed_dry"]==1
        bounds=pd.DataFrame({k:v["expected_hit_bounds"] for k,v in comp["methods"].items()},index=["Lower","Upper"]).T
        display(bounds)
        print("Combined minus terrain, paired bounds",comp["combined_minus_hits"]["terrain"])
        print("Combined minus conductivity rule",comp["combined_minus_hits"]["more_conductive"])
        """)
        md(
            """The combined model gained zero selections over terrain under every assignment of the missing outcomes. Holding out the only region with explicit dry attempts left that training fold without a dry example."""
        )
    elif number == 17:
        begin(
            "Could the gain survive uncertainty and cost?",
            "Rebuild counts, ties, missing-outcome bounds and equal-spend scenarios independently of the model-fitting code. The illustrative budget uses the price of one follow-up as its unit.",
        )
        md("""## 1 · Distinguish ties from missing outcomes

First count every way of resolving a tie at the quota boundary. Then calculate the best and worst effects of missing outcomes for the actual selected lists. If both methods picked an unknown site, its outcome cancels in the difference.""")
        code(LOCK)
        code("""
        def tie_span(x,g,y):
            lo=hi=0
            for place in set(g):
                q=g==place
                if q.sum()<4:
                    continue
                k=math.ceil(q.sum()/4)
                threshold=sorted(x[q],reverse=True)[k-1]
                certain=q & (x>threshold)
                slots=k-int(certain.sum())
                tied=sorted(np.nan_to_num(y[q & (x==threshold)]))
                lo+=int(np.nansum(y[certain])+sum(tied[:slots]))
                hi+=int(np.nansum(y[certain])+sum(tied[-slots:]))
            return [lo,hi]

        def paired(y,a,b):
            only_a=a & ~b
            only_b=b & ~a
            known=np.nansum(y[only_a])-np.nansum(y[only_b])
            return np.array([known-np.isnan(y[only_b]).sum(),known+np.isnan(y[only_a]).sum()])

        # A shared unresolved pick must cancel.
        np.testing.assert_array_equal(paired(np.array([np.nan,1,0]), np.array([1,1,0],bool),np.array([1,0,1],bool)),[1,1])
        rows=[]
        for arm in ("malawi","electrical"):
            d,x,g,tie=locked(arm)
            ref=rank_sites(x[d["reference"]],g,tie)
            y=np.array(d["outcomes"],float)
            for key,v in x.items():
                selected=rank_sites(v,g,tie)
                assert selected.sum()==ref.sum()
                bounds=100*paired(y,selected,ref)/ref.sum()
                span=tie_span(v,g,y)
                row=d["methods"][key]
                assert span==row["tie_range"]
                np.testing.assert_allclose(bounds,row["gain_bounds_per100"])
                assert np.nansum(y[selected])==row["confirmed"]
                rows.append([arm,key,row["confirmed"],*span,*bounds])
        table=pd.DataFrame(rows,columns=["Arm","Method","Hits","Tie min","Tie max","Low / 100","High / 100"])
        display(table.set_index(["Arm","Method"]).round(2))
        """)
        md("""## 2 · Restore wells without measured conductivity

Oussja had 70 records. Seven lacked needed predictors. Keep the eight unknown conductivity measurements among the 63 otherwise eligible sites. The possible outcomes below reflect missing observations. Sampling uncertainty is separate.""")
        code("""
        qa=read("quality_checks")
        o=qa["oussja_missing"]
        assert o["n"]==63 and o["quota"]==16 and o["unknown"]==8
        limits=pd.DataFrame(o["hits"]).T
        expected=np.array([o["passes"],o["passes"]+o["unknown"]])*o["quota"]/o["n"]
        np.testing.assert_allclose(expected,limits.loc["uniform",["lower","upper"]].values)
        display(limits.round(2))
        print("Depth and elevation rank correlation among the 55 complete records",round(qa["oussja_depth_elevation_spearman"],3))
        print("Common selections in the two 14-well lists of complete records",int(qa["oussja_overlap_deep_high"]))
        """)
        code("""
        methods=["uniform","raw_depth","relative_depth","deeper","higher"]
        fig,ax=chart("Oussja  /  Possible conductivity passes among 16 picks")
        for i,key in enumerate(methods):
            lo,hi=limits.loc[key,["lower","upper"]]
            ax.plot([lo,hi],[i,i],c=blue,lw=3,marker="o",markersize=5)
            ax.text(hi+.35,i,f"{lo:.1f}–{hi:.1f}",va="center",fontsize=9)
        ax.set(yticks=range(len(methods)),yticklabels=["Uniform expectation","Depth model","Local percentile","Deepest first","Highest first"],
               xlim=(0,17.2),xticks=range(0,17,2),xlabel="Wells passing 3,000 µS/cm screen")
        ax.invert_yaxis()
        show(fig)
        """)
        md("""Depth and elevation select many of the same wells. This one inventory cannot identify which variable explains the pattern. The result merits a test at different locations.

## 3 · Charge for screening every candidate

Suppose the reference can inspect one quarter of each group and pays no incremental screening fee. A new approach pays its screening cost on the whole list before it can inspect any candidate. Only whole follow-ups are affordable. The resulting steps can matter a great deal in small groups.""")
        code("""
        budgets=[]
        for arm in ("malawi","electrical"):
            d,x,g,tie=locked(arm)
            a=rank_sites(x[d["reference"]],g,tie)
            y=np.array(d["outcomes"],float)
            for key,v in x.items():
                metrics=d["methods"][key]
                for rate,sv in metrics["equal_budget"].items():
                    unit=float(rate)
                    b=rank_sites(v,g,tie,unit)
                    hits=int(np.nansum(y[b]))
                    expense=b.sum()+len(g)*unit
                    assert [b.sum(),a.sum()]==sv["picks"]
                    assert [hits,int(np.nansum(y[a]))]==sv["hits"]
                    np.testing.assert_allclose(paired(y,b,a),sv["net_bounds"])
                    np.testing.assert_allclose(expense,sv["cost"][0])
                    if hits:
                        np.testing.assert_allclose(expense/hits,sv["cost_per_confirmed"][0])
                    budgets.append([arm,key,unit,b.sum(),hits,hits-int(np.nansum(y[a])),expense/hits if hits else np.nan])
        costs=pd.DataFrame(budgets,columns=["Arm","Method","Fee","Picks","Hits","Extra hits","Cost per hit"])
        selected=["external_all","external_logistic","local_astra","astra","hybrid"]
        display(costs[costs.Method.isin(selected)].set_index(["Arm","Method","Fee"]).round(3))
        """)
        md(
            """The cost per success is undefined when no selections pass. The fixed-quota break-even ratio is challenger successes divided by reference successes. It compares total campaign budgets at the same cost per success. It is separate from the equal-spend comparison above."""
        )
        code("""
        threshold=[]
        for arm,r in read("pilots").items():
            base=r["methods"][r["reference"]]["confirmed"]
            for key,row in r["methods"].items():
                ratio=row["confirmed"]/base
                np.testing.assert_allclose(ratio,row["confirmed_break_even_ratio"])
                if key in selected:
                    threshold.append((arm,key,row["confirmed"],base,round(ratio,3)))
        display(pd.DataFrame(threshold,columns=["Pilot","Method","Hits","Reference hits","Break-even spend ratio"]))
        """)
        md(
            """These prices are scenarios. Actual local costs, verified outcomes and independent campaigns are required for advancement. A high break-even ratio on a proxy judgment cannot establish an economic benefit for groundwater discovery."""
        )
    elif number == 18:
        begin(
            "What Study 09 can support",
            "This is the evidence sheet for the working paper. It rebuilds the main comparisons from local exports and checks the status of the research claims. Each panel answers a different question. The study has no pooled discovery accuracy.",
        )
        md("""## 1 · Rebuild the shortlist table

Use the common tie order to recover every selected set in Malawi and Bagoué. Numerical comparisons and AI readers faced exactly the same candidates within each experiment.""")
        code(LOCK)
        code("""
        report=[]
        for arm in ("malawi","electrical"):
            d,x,g,tie=locked(arm)
            y=np.array(d["outcomes"],float)
            for name,v in x.items():
                pick=rank_sites(v,g,tie)
                r=d["methods"][name]
                hit=int(np.nansum(y[pick]))
                assert hit==r["confirmed"] and pick.sum()==r["picks"]
                if "brier" in r:
                    np.testing.assert_allclose(np.nanmean((y-v)**2),r["brier"])
                report.append([arm,name,len(v),pick.sum(),hit,*r["tie_range"],r.get("brier")])
        results=pd.DataFrame(report,columns=["Pilot","Method","Cases","Picks","Hits","Tie min","Tie max","Brier"])
        display(results.set_index(["Pilot","Method"]).round(3).fillna("—"))
        """)
        code("""
        fig,axes=plt.subplots(1,2,figsize=(10.3,3.35),layout="constrained")
        for ax,(arm,keys,names,title) in zip(axes,[
            ("malawi",["relief","external_all","external_logistic","external_astra","local_astra"],
             ["Terrain rule","Extra Trees","Logistic","Astra","Astra + 5 local"],"Malawi  /  Suitability judgment"),
            ("electrical",["product","logistic","tree","astra","hybrid"],
             ["Product rule","Logistic","Extra Trees","Astra","Hybrid"],"Bagoué  /  Flow above 1 m³/h")]):
            r=results[results.Pilot==arm].set_index("Method").loc[keys]
            count=int(r.Picks.iloc[0])
            pos=np.arange(len(r))
            ax.barh(pos,r.Hits,color=[ink,blue,blue,blue,blue],height=.5)
            for i,h in enumerate(r.Hits):
                ax.text(h+count*.03,i,f"{h}/{count}",va="center",fontsize=9)
            ax.set(xlim=(0,count*1.25),yticks=pos,yticklabels=names,xticks=[0,count])
            ax.set_title(title,loc="left",fontsize=11,fontweight="bold",pad=14)
            ax.invert_yaxis()
        show(fig)
        """)
        md("""The Malawi logistic result is a secondary observation. The planned tree comparison did worse than the terrain rule. In Bagoué the simple product rule matched the best learned model, and Astra alone selected one fewer successful site. Neither evaluation contains new verified dry-hole outcomes at a planned depth.

## 2 · Summarize the other experiments""")
        code("""
        q,checks,tz,j,sa=map(read,["quality","quality_checks","tanzania","jangany","south_africa"])
        o=checks["oussja_missing"]
        table=pd.DataFrame([
            ("Oussja", "Conductivity passes among 16 picks", o["hits"]["deeper"]["lower"], o["hits"]["deeper"]["upper"]),
            ("Tanzania", "Encounters among 3 selections, combined", *tz["comparisons"]["within_100m_encounter"]["methods"]["combined"]["expected_hit_bounds"]),
        ],columns=["Inventory","Question","Lower","Upper"])
        display(table.set_index("Inventory"))
        strikes=[row["counts_geolocated"]["strike_by_reached_depth"] for town,row in sa["inventory"].items() if town!="Mapumulo"]
        print("South African attempts by reached depth")
        display(pd.DataFrame(strikes).sum().to_frame("Count").T)
        print("Chance of matching or exceeding six positive South African airlift observations",f'{sa["uniform_reference"]["chance_of_at_least_logistic_count"]:.1%}')
        methods=j["methods"]
        for name in ["curve_600","astra_audio_600","astra_plot_600","hybrid_600"]:
            model=methods[name]
            diff=100*(np.average(model["line_mae"],weights=j["line_sizes"])/methods["training_median"]["mae_log"]-1)
            np.testing.assert_allclose(diff,model["change_vs_median_pct"])
            print(f'{name:20s} {diff:+.2f}% log-resistivity error, {model["lines_improved"]}/5 lines improved')
        print("Three Tunisian TDS inventories", q["by_screen"]["tds"]["included"], "eligible wells")
        """)
        md("""In Madagascar the strongest pooled result predicted log resistivity. It did not measure groundwater presence. In Tunisia, conductivity selection improved locally with depth and elevation, yet the dissolved solids test showed no consistent gain. Tanzania recorded only three eligible shortlist groups and one region with confirmed dry holes.

## 3 · Release and interpretation checks""")
        code("""
        inputs = ["pilots","malawi_lock","electrical_lock","astra_malawi","astra_electrical","power",
                  "south_africa","jangany","tanzania","quality","quality_checks"]
        registry=pd.DataFrame([(n,digest(out/(n+".json"))[:16]) for n in inputs],columns=["Evidence file","SHA-256 prefix"])
        display(registry)
        assert checks["parent_sha256"]==q["predictions_sha256"]
        assert sa["test_campaigns"]==1 and tz["labels"]["regions_with_confirmed_dry"]==1
        assert j["qc"]["matched"]==35 and j["qc"]["new_calls"]==0
        print("Required minimum for any success across eight proposed tests",read("power")["full_family"]["first_possible"],"independent surveys")
        print("Field advancement    Deferred")
        """)
        md("""**Next evidence.** Seek independent planned-depth drilling registers with explicit dry holes and dated, colocated measurements. Repeat the quality comparison with independent chemistry and known sampling dates. A new campaign should retain unsuccessful attempts and measure productivity independently of first strikes.

**Before release.** Reconcile all claim denominators, review site privacy and permissions, distinguish original tests from follow-ups and document actual publication status. The digest list fingerprints saved inputs. Full refits require access to the original sources.

**Credits** · [Malawi](https://github.com/openwashdata/drillingdata) · [Bagoué](https://zenodo.org/records/5571534) · [Jangany](https://zenodo.org/records/12570786) · [JICA](https://openjicareport.jica.go.jp/pdf/11873395_03.pdf) · [DWS source notes](../research/study09/south_africa.md) · [Quality studies](../research/study09/quality.md)""")
    if number < 18:
        md(f"[Continue to notebook {number + 1} →]({NAMES[number - 12]}.ipynb)")
    for i, cell in enumerate(page.cells):
        cell["id"] = f"alma09-{number}-{i:02d}"
    return page


def generate():
    root = ROOT / "data/cache/study09"
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        p = Path(tmp) / "kernels/python3"
        p.mkdir(parents=True)
        (p / "kernel.json").write_text(
            json.dumps(
                {
                    "argv": [
                        sys.executable,
                        "-m",
                        "ipykernel_launcher",
                        "-f",
                        "{connection_file}",
                    ],
                    "display_name": "Python 3",
                    "language": "python",
                }
            )
        )
        os.environ.update(
            JUPYTER_PATH=tmp,
            JUPYTER_RUNTIME_DIR=tmp,
            IPYTHONDIR=tmp,
            MPLCONFIGDIR=tmp,
            PYTHONHASHSEED="0",
            MPLBACKEND="Agg",
        )
        # Build the font cache before launching the first kernel so the
        # one-time Matplotlib progress notice stays outside this notebook.
        from matplotlib import font_manager

        font_manager.findfont("DejaVu Sans")
        for idx, name in enumerate(NAMES, 13):
            b = cells(idx)
            NotebookClient(
                b,
                timeout=90,
                kernel_name="python3",
                record_timing=False,
                resources={"metadata": {"path": str(ROOT / "notebooks")}},
            ).execute()
            b.metadata["language_info"] = {
                "name": "python",
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "pygments_lexer": "ipython3",
            }
            nb.validate(b)
            assert any(
                "image/png" in o.get("data", {})
                for c in b.cells
                for o in c.get("outputs", [])
            )
            assert all(
                "error" != o.output_type for c in b.cells for o in c.get("outputs", [])
            )
            nb.write(b, ROOT / "notebooks" / (name + ".ipynb"))
            print(name, len(b.cells), "cells executed", flush=True)


if __name__ == "__main__":
    generate()
