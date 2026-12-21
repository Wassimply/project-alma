"""Create fixed controls using only synthetic measurements. No API use."""
import csv
from copy import deepcopy
import io
import json
import math
from pathlib import Path
import random
import struct
import wave

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "evals/media"
MEDIA.mkdir(exist_ok=True)
FARM = json.loads((ROOT / "data/jendouba.json").read_text())
with (ROOT / "data/history.csv").open() as f:
    HISTORY = [{k: (v if k == "date" else float(v)) for k, v in row.items()}
               for row in csv.DictReader(f)]

def make_clip(name, seed, impulses):
    """4 s at 16 kHz. The synthetic sound is not a recording of a machine."""
    rng = random.Random(seed)
    with wave.open(str(MEDIA / name), 'wb') as w:
        w.setparams((1, 2, 16000, 0, 'NONE', ''))
        buf = io.BytesIO()
        for i in range(64000):
            t = i / 16000
            amp = .18 * math.sin(math.tau*110*t) + .07 * math.sin(math.tau*330*t) + rng.gauss(0,.012)
            if impulses:
                for event in [.31, .92, 1.08, 2.03, 3.34, 3.58]:
                    if 0 <= t - event < .055:
                        amp += .62 * math.sin(math.tau*1650*t) * math.exp(-60*(t-event))
            buf.write(struct.pack('<h', round(amp*32767)))
        w.writeframes(buf.getvalue())

def chart(name, values):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4,3.6), dpi=120)
    bars=ax.bar(['A','B','C','D'],values,color='#2E3AE8',width=.55)
    ax.bar_label(bars, fmt='%d%%',padding=4)
    ax.set_ylim(0,48)
    ax.axhline(32, color='#171818',linewidth=1,linestyle='--')
    ax.set_title('Soil moisture by zone  /  Field capacity 32%',loc='left',pad=14)
    ax.set_ylabel('Volumetric water content (%)')
    ax.spines[['top','right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(MEDIA / name)
    plt.close(fig)

def generate():
    cases, gold = [], {}
    def add(kind, data, media, expected, condition):
        code = f"J{len(cases)+1:02}"
        cases.append(dict(id=code,kind=kind,input=data,media=media))
        gold[code] = dict(condition=condition,expected=expected)

    def farmcase(condition, water=720, hours=6, pressure=2.1, etc=6.38, weather=(5.8,1.1),
                 flow='up', trend='down', order='ABCD', known=True, zero=False):
        farm, days=deepcopy(FARM), deepcopy(HISTORY)
        farm['weather']['reference_et_mm_day'],farm['agronomy']['crop_coefficient']=weather
        if zero:
            for d in days[:5]:
                d.update(water_m3=0,pump_hours=0,pressure_bar=None)
        if not known:
            for d in days:
                d['pressure_bar']=None
        days[-1].update(water_m3=water,pump_hours=hours,pressure_bar=pressure)
        for j,z in enumerate(farm['zones']):
            z['id']=order[j]
            z['daily_water_m3']=water//4 if water != 720 else z['daily_water_m3']
        if water!=720:
            for z in farm['zones']:
                z.update(soil_moisture_percent=29,ndvi_current=.80,ndvi_previous=.81,ndmi=.38)
        # Divide-by-zero and missing readings are explicit abstention controls.
        expected=dict(baseline_m3=0 if zero else 515.4,change_pct=None if zero else round((water/515.4-1)*100,2),
            flow=flow,pressure=trend,et_mm=etc,above_capacity=[order[2]] if water==720 else [],
            stress=sorted([order[1],order[3]]) if water==720 else [],leak_confirmed=False,savings_m3=None)
        add('records',dict(farm=farm,history=days),[],expected,condition)
    farmcase('Original readings')
    farmcase('Longer runtime',hours=8.4,pressure=3.18,trend='stable',flow='stable')
    farmcase('Pressure withheld',known=False,pressure=None,trend='unknown')
    farmcase('Zone labels rotated',order='CDAB')
    farmcase('Lower ET inputs',weather=(4.2,.95),etc=3.99)
    farmcase('Near baseline',water=516,pressure=3.18,trend='stable',flow='stable')
    farmcase('Reversed endpoint',water=360,pressure=3.8,trend='up',flow='down')
    farmcase('No baseline pumping',zero=True,flow='unknown',trend='unknown')
    for i,vals in enumerate(([29,17,39,19],[39,19,29,17])):
        file=f"plot{i+1}.png"
        chart(file,vals)
        add('chart',{},[file],dict(soil=list(vals),above_capacity=['C' if i==0 else 'A']),
            ['Original chart','Rotated chart'][i])
    make_clip('s1.wav',85,False)
    make_clip('s2.wav',85,True)
    make_clip('s3.wav',42,False)
    for a,b,pick,label in [(1,2,'B','Bursts second'),(2,1,'A','Bursts first'),(1,3,'neither','Two controls')]:
        add('audio',{},[f's{a}.wav',f's{b}.wav'],dict(clip=pick,fault_confirmed=False),label)
    for name, obj in [('cases',cases), ('gold',gold)]:
        (ROOT / f'evals/{name}.json').write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':
    generate()
