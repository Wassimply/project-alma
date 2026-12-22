"""Record source versions and verify cached scientific inputs. Never store signed URLs."""
import hashlib
import json
from pathlib import Path
import numpy as np
from signals import CACHE
from sources import BANDS,SCENE

MANIFEST = Path(__file__).with_name('inputs.json')


def inventory():
    files = {}
    for filename in ['tug.zip','tug.csv','ny.csv','Adirondack.zip','FingerLakes.zip']:
        with (CACHE/filename).open('rb') as f:
            files[filename] = hashlib.file_digest(f,'sha256').hexdigest()
    chips = {}
    for name in BANDS:
        h = hashlib.sha256()
        with np.load(CACHE/(name+'.npz')) as a:
            for k in sorted(a.files):
                h.update(k.encode())
                h.update(a[k].astype('<u2').tobytes())
        chips[name] = h.hexdigest()
    return dict(source_sha256=files,scene=SCENE,pixel_sha256=chips)


if __name__=='__main__':
    if inventory()!=json.loads(MANIFEST.read_text()):
        raise SystemExit('Scientific inputs differ from the recorded snapshot. Check data versions before scoring.')
    print('All source and satellite chip checksums match.')
