"""The same printed parts with fewer facets, for the website. Run after case.py:
  blender -b --factory-startup -P hardware/sensor-case/web.py
It writes public/casemesh.js. test/sensor-case.test.js checks it against the STL files.
"""
import base64, struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import math, bmesh
import case as C

fine = C.turned
C.turned = lambda profile, steps=128: fine(profile, max(20, steps*7//16))   # rods, rims and holes with under half the facets

def flat(ob):
    """Merge triangles that lie in one plane, then cut the result into as few triangles as possible."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.2), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces, ngon_method='EAR_CLIP')
    bm.to_mesh(ob.data); bm.free(); return ob

C.empty(); rows = []
for name, (make, _) in C.placed().items():
    v, f = C.triangles(flat(C.clean(make())))
    low = [min(p[k] for p in v) for k in range(3)]; size = [max(p[k] for p in v)-low[k] for k in range(3)]
    assert len(v) < 65536
    points = struct.pack(f'<{3*len(v)}H', *(round((p[k]-low[k])/size[k]*65535) for p in v for k in range(3)))
    corners = struct.pack(f'<{3*len(f)}H', *(i for t in f for i in t))
    rows.append(f"  {name}:{{low:{[round(x, 4) for x in low]},size:{[round(x, 4) for x in size]},points:'{base64.b64encode(points).decode()}',corners:'{base64.b64encode(corners).decode()}'}}")
    print(f'{name}: {len(f)} triangles')
out = C.HERE.parent.parent/'public'/'casemesh.js'
out.write_text('// Made by hardware/sensor-case/web.py from the printable case. Millimetres, z up. Do not edit by hand.\nexport const caseMesh={\n'+',\n'.join(rows)+'\n};\n')
print(out.name, round(out.stat().st_size/1024), 'KB')
