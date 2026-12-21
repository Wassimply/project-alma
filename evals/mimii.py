"""Fetch selected members of Hitachi's +6 dB pump archive. No full ZIP or credentials."""
from pathlib import Path
import hashlib, io, json, struct, subprocess, tempfile, time, wave, zipfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT/'evals/mimii'
URL = 'https://zenodo.org/records/3384388/files/6_dB_pump.zip?download=1'
SIZE = 7659077508
IDS = ('00','02','04','06')

def get_range(lo,hi):
    length=hi-lo+1
    data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','75',
        '--max-filesize',str(length),'--range',f'{lo}-{hi}',URL])
    if len(data)!=length:
        raise IOError(f'Expected {length} bytes, got {len(data)}')
    return data

def mono(data):
    src=io.BytesIO(data)
    # The WAV header may specify WAVE_FORMAT_EXTENSIBLE.
    if data[:4]!=b'RIFF' or data[8:12]!=b'WAVE':
        raise ValueError('Not RIFF/WAVE')
    src.seek(12)
    while True:
        name,length=struct.unpack('<4sI',src.read(8))
        chunk=src.read(length)
        if length%2: src.read(1)
        if name==b'fmt ':
            kind,ch,sr,_,stride,bits=struct.unpack_from('<HHIIHH',chunk)
            if kind==65534:
                kind=struct.unpack_from('<H',chunk,24)[0]
            assert (kind,ch,sr,stride,bits)==(1,8,16000,16,16)
        if name==b'data':
            assert len(chunk)==160000*stride
            pcm=bytearray(len(chunk)//ch)
            pcm[0::2]=chunk[0::stride]
            pcm[1::2]=chunk[1::stride]
            out=io.BytesIO()
            with wave.open(out,'wb') as wav:
                wav.setparams((1,2,sr,0,'NONE',''))
                wav.writeframes(pcm)
            return out.getvalue()

def retrieve():
    DEST.mkdir(exist_ok=True)
    samples={}
    tail=get_range(SIZE-524288,SIZE-1)
    with tempfile.TemporaryFile() as f:
        f.seek(SIZE-len(tail))
        f.write(tail)
        with zipfile.ZipFile(f) as z:
            for machine in IDS:
                for label,count in [('normal',3),('abnormal',1)]:
                    folder=f'pump/id_{machine}/{label}/'
                    selected=[z.getinfo(folder+f'{n:08d}.wav') for n in range(count)]
                    start=selected[0].header_offset
                    end=selected[-1].header_offset+selected[-1].compress_size+256
                    assert 0<end-start<9000000
                    names=[f'p{machine}-{label}-{i}.wav' for i in range(count)]
                    cached=all((DEST/name).exists() for name in names)
                    if not cached:
                        time.sleep(1)
                        content=get_range(start,end)
                        f.seek(start)
                        f.write(content)
                        f.flush()
                    for s,name in zip(selected,names):
                        dest=DEST/name
                        if not cached:
                            data=mono(z.read(s)) # ZipFile verifies the member CRC.
                            dest.write_bytes(data)
                        samples[name]=dict(member=s.filename,crc32=f'{s.CRC:08x}',
                            sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
                    print(machine,label,'ready',flush=True)
    file=DEST/'manifest.json'
    doc=dict(source=URL,license='CC-BY-SA-4.0',channel=1,samples=samples)
    if file.exists() and json.loads(file.read_text())!=doc:
        raise ValueError('Selection differs from recorded manifest')
    file.write_text(json.dumps(doc,indent=2)+'\n')

if __name__=='__main__': retrieve()
