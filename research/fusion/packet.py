"""Blinded fusion packets: sites have random row IDs, no locations or test outcomes."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import matplotlib

from features import cohort, blocks, matrices, CACHE, F

PROMPT = """Predict the yield test average discharge (US gallons per minute, gpm) at an existing water well within 250 m of each survey station. These are anonymous sites in a glaciated region. This is a small spatial extrapolation experiment, not advice. Test locations are in a separate part of the region at least 1 km from examples. Use only the supplied features. Optimize mean absolute error of ln(1+gpm). With weak evidence shrink toward typical training values. Images show a 750 m square Landsat 5 May 1999 patch (NIR,red,green as RGB, fixed scale), and a single station three-axis ground vibration H/V curve (0.6 to 40 Hz log frequency, log amplitude 0.25 to 16, line at H/V=1). The table also gives median and standard deviation of reflectances R,G,NIR,SWIR, mapped surficial geology category, 8 equal log-frequency bin geometric means of H/V, peak frequency Hz and peak H/V. No true water outcomes are given for query rows. Predict a finite nonnegative gpm value for each query ID. Return only the requested JSON."""


def packet(d, train, test, mode="fusion", shift=0):
    rng = np.random.default_rng(1729)
    rows = list(rng.permutation(train))+list(rng.permutation(test))
    signals = rows[:len(train)]+list(np.roll(rows[len(train):],shift))
    labels = [f'T{i+1:02d}' for i in range(len(train))]+[f'Q{i+1:02d}' for i in range(len(test))]
    image = Image.new('RGB',(1160,((len(rows)+3)//4)*122),'white')
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(str(Path(matplotlib.get_data_path())/'fonts/ttf/DejaVuSans.ttf'),15)
    features = matrices(d)
    table = []
    for j,(tag,i) in enumerate(zip(labels,rows)):
        x,y = j%4*290,j//4*122
        sample = d.iloc[i]
        pixels = np.nan_to_num(sample.patch[:,:,[2,0,1]])
        chip = Image.fromarray((255*np.clip(pixels/[.5,.27,.25],0,1)).astype('uint8'))
        image.paste(chip.resize((88,88),Image.Resampling.NEAREST),(x+5,y+25))
        draw.text((x+5,y+3),tag+'   unit '+sample.unit,font=font,fill='#16294b')
        draw.rectangle([x+102,y+25,x+282,y+113],fill='#f1f4f8')
        def level(v):
            return y+113-88*np.clip((np.log2(v)+2)/6,0,1)
        draw.line([(x+102,level(1)),(x+282,level(1))],fill='#959dac')
        draw.line(list(zip(np.linspace(x+102,x+282,len(F)),level(d.iloc[signals[j]].curve))),fill='#1349b2',width=2)
        vib = features['vibration'][signals[j]]
        line = dict(id=tag,unit=sample.unit,reflectance=features['satellite'][i].round(4).tolist(),
                    hv=np.exp(vib[:8]).round(2).tolist(),peak=vib[-2:].round(2).tolist())
        if i in train:
            line['gpm'] = float(sample.gpm)
        table.append(line)
    if mode not in ('fusion','satellite','satellite_geology','vibration'):
        raise ValueError(mode)
    prompt = PROMPT
    if mode != 'fusion':
        for j,line in enumerate(table):
            x,y = j%4*290,j//4*122
            if mode != 'satellite_geology':
                del line['unit']
                draw.rectangle((x,y,x+289,y+24),fill='white')
                draw.text((x+5,y+3),line['id'],font=font,fill='#16294b')
            if mode == 'vibration':
                del line['reflectance']
                draw.rectangle((x,y+25,x+98,y+115),fill='white')
            else:
                del line['hv'],line['peak']
                draw.rectangle((x+99,y+25,x+288,y+115),fill='white')
        desc = {'vibration': 'Images show a single station three-axis ground vibration H/V curve (0.6 to 40 Hz log frequency, log amplitude 0.25 to 16, line at H/V=1). The table gives 8 equal log-frequency bin geometric means of H/V, peak frequency Hz and peak H/V.',
                'satellite': 'Images show a 750 m square Landsat 5 May 1999 patch (NIR,red,green as RGB, fixed scale). The table gives median and standard deviation of reflectances R,G,NIR,SWIR.'}
        desc['satellite_geology'] = desc['satellite']+' Also use the mapped surficial geology category.'
        prompt = PROMPT.split('Images show')[0]+desc[mode]+' No true'+PROMPT.split(' No true')[1]
    return image, dict(prompt=prompt, rows=table),rows[len(train):]


def prepare():
    d = cohort()
    for name,(train,test) in blocks(d).items():
        for mode in ['fusion','satellite','satellite_geology','vibration']:
            image,data,order = packet(d,train,test,mode)
            stem = name if mode=='fusion' else name+'_'+mode
            image.save(CACHE/(stem+'.png'))
            (CACHE/(stem+'.json')).write_text(json.dumps(data,allow_nan=False))
        for shift in [1,2,3]:
            image,data,order = packet(d,train,test,shift=shift)
            stem = f'{name}_shift{shift}'
            image.save(CACHE/(stem+'.png'))
            (CACHE/(stem+'.json')).write_text(json.dumps(data,allow_nan=False))
        print(name,len(train),'training,',len(order),'test')
    print('Sensitivity cohorts:',[len(cohort(r)) for r in (100,250,500)])


if __name__=='__main__':
    prepare()
