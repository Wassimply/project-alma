"""Measure the finished files of the sensor case. Run after case.py, with Blender 5:
  blender -b --factory-startup -P hardware/sensor-case/check.py
It reloads the STL files, puts them and stand-ins for the bought parts together, and reports what touches.
"""
import json, math, struct, sys, zipfile
from xml.etree import ElementTree
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import case as C

def read(name):
    raw = (C.HERE/f'{name}.stl').read_bytes(); n = struct.unpack_from('<I', raw, 80)[0]; ids, faces = {}, []
    for i in range(n):
        v = struct.unpack_from('<12f', raw, 84+50*i)[3:]
        faces.append([ids.setdefault(tuple(round(c, 4) for c in v[k:k+3]), len(ids)) for k in (0, 3, 6)])
    return list(ids), faces

def closed(verts, faces):
    """Every edge used once in each direction, one connected body, positive volume."""
    seen = {}
    for f in faces:
        for a, b in zip(f, f[1:]+f[:1]): seen[a, b] = seen.get((a, b), 0)+1
    bad = sum(1 for (a, b), n in seen.items() if n != 1 or seen.get((b, a)) != 1)
    up = list(range(len(verts)))
    def find(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for a, b, c in faces: up[find(a)] = find(b); up[find(b)] = find(c)
    return bad, len({find(i) for i in range(len(verts))}), volume(verts, faces)

def volume(verts, faces): return sum(Vector(verts[a]).dot(Vector(verts[b]).cross(Vector(verts[c]))) for a, b, c in faces)/6

def common(a, b):
    """Shared volume of two solids in cubic millimetres."""
    x = a.copy(); x.data = a.data.copy(); y = b.copy(); y.data = b.data.copy()
    for o in (x, y): bpy.context.scene.collection.objects.link(o); o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    C.boolean(x, y, 'INTERSECT'); v, f = C.triangles(x); bpy.data.objects.remove(x, do_unlink=True)
    return abs(volume(v, f)) if f else 0.0

def overlap(a, b):
    boxes = [[[f([(o.matrix_world @ Vector(c))[k] for c in o.bound_box]) for k in range(3)] for f in (min, max)] for o in (a, b)]
    return all(boxes[0][0][k] <= boxes[1][1][k] and boxes[1][0][k] <= boxes[0][1][k] for k in range(3))

def stand_ins():
    """Bought parts as plain solids, at their listed sizes."""
    R, h, F = C.R, C.ELEMENT['h'], C.FLOOR; out = {}
    lie = lambda ob, turn, at: C.put(C.put(ob, tip=('Y', 90)), *at, C.AXIS, turn)
    out['east element'] = lie(C.rod(R, -h/2, h/2), 0, C.EAST); out['north element'] = lie(C.rod(R, -h/2, h/2), 90, C.NORTH)
    out['upright element'] = C.put(C.rod(R, F, F+h), *C.UPRIGHT)
    t = C.ELEMENT['terminals']
    out['east terminals'] = lie(C.rod(8, h/2+.01, h/2+t), 0, C.EAST); out['north terminals'] = lie(C.rod(8, h/2+.01, h/2+t), 90, C.NORTH)
    out['upright terminals'] = C.put(C.rod(8, F+h+.01, F+h+t), *C.UPRIGHT)
    top = C.AXIS+R+C.STRAP['thick']
    screw = lambda under: C.add(C.rod(1.5, under-16, under+.5), C.rod(2.75, under, under+3))
    for n, c, a in (('east', C.EAST, 0), ('north', C.NORTH, 90)):
        for i, (x, y) in enumerate(C.clamps(c, a)): out[f'{n} clamp screw {i+1}'] = C.put(screw(top), x, y)
    for i, (x, y) in enumerate(C.clamps(C.UPRIGHT, C.UPRIGHT_TURN)): out[f'upright clamp screw {i+1}'] = C.put(screw(F+h+C.STRAP['thick']), x, y)
    for i, a in enumerate(C.SCREWS): out[f'lid screw {i+1}'] = C.put(screw(C.TOP+C.LID), *C.polar(C.OUTSIDE+3, a))
    for i, a in enumerate(C.FEET):
        x, y = C.polar(C.FOOT_R, a); web = 10-C.M6['head_high']; under = C.KNOB_Z+web
        out[f'foot bolt {i+1}'] = C.put(C.add(C.rod(3, under-60, under+.5), C.prism(C.hexagon(10), under, under+4)), x, y)
        out[f'foot nut in slot {i+1}'] = C.put(C.cut(C.prism(C.hexagon(10), 5.2, 10.4), C.rod(3.05, 5, 11)), x, y, 0, a)
        out[f'nut under knob {i+1}'] = C.put(C.cut(C.prism(C.hexagon(10), C.KNOB_Z-5.2, C.KNOB_Z), C.rod(3.05, 0, 60)), x, y)
        out[f'lock nut {i+1}'] = C.put(C.cut(C.prism(C.hexagon(10), C.LUG_HIGH, C.LUG_HIGH+5.2), C.rod(3.05, 0, 60)), x, y)
    out['bubble level'] = C.rod(C.LEVEL['d']/2, C.TOP+C.LID-1, C.TOP+C.LID-1+C.LEVEL['h'])
    wall = -(C.OUTSIDE+2); g = C.GLAND
    out['gland body'] = C.put(C.rod(g['thread']/2, -20, 8), 0, wall, 18, 0, ('X', -90))
    out['gland nut'] = C.put(C.cut(C.prism(C.hexagon(g['nut'], 30), g['wall'], g['wall']+5), C.rod(g['thread']/2+.05, 0, 20)), 0, wall, 18, 0, ('X', -90))
    return out

def bridges(verts, faces, step=.4, bed=.05):
    """For every flat underside above the bed: the longest stretch that must be printed over air.
    Each spot may be crossed in its best direction, and a crossing counts only if both of its ends rest on plastic."""
    tri = np.array(verts)[np.array(faces)]; n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); size = np.linalg.norm(n, axis=1); out = {}
    flat = (size > 1e-9) & (n[:, 2] < -.999*size) & (tri[:, :, 2].min(1) > bed); low = tri.reshape(-1, 3).min(0)-2
    dims = np.ceil((tri.reshape(-1, 3).max(0)+2-low)[:2]/step).astype(int); at = lambda q: ((q-low[:2])/step).astype(int)
    def paint(ts, grid, flip):
        for t in ts:
            i0, i1 = np.maximum(at(t[:, :2].min(0))-1, 0), at(t[:, :2].max(0))+2
            X, Y = np.meshgrid(low[0]+(np.arange(i0[0], i1[0])+.503)*step, low[1]+(np.arange(i0[1], i1[1])+.507)*step, indexing='ij')
            (ax, ay), (bx, by), (cx, cy) = t[:, :2]; d = (by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
            if abs(d) < 1e-12: continue
            u, v = ((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/d, ((cy-ay)*(X-cx)+(ax-cx)*(Y-cy))/d; hit = (u >= 0) & (v >= 0) & (u+v <= 1)
            part = grid[i0[0]:i1[0], i0[1]:i1[1]]; hit = hit[:part.shape[0], :part.shape[1]]; part[...] = part ^ hit if flip else part | hit
    for z in np.unique(np.round(tri[flat][:, :, 2].mean(1), 1)):
        air = np.zeros(dims, bool); paint(tri[flat & (abs(tri[:, :, 2].mean(1)-z) < .06)], air, False)
        under = np.zeros(dims, bool); paint([np.array([p, q, r]) for p, q, r in cut_above(tri, z-.1)], under, True)   # plastic just below this height
        edge = ~air & ~under                                # the outermost line runs along the edge, so start one line in
        for _ in range(2): edge[1:-1, 1:-1] |= edge[:-2, 1:-1] | edge[2:, 1:-1] | edge[1:-1, :-2] | edge[1:-1, 2:]
        spots = np.argwhere(air & ~under & ~edge); best = np.full(len(spots), 99.0)
        if len(spots)*step**2 < 1: continue
        for turn in np.radians(np.arange(0, 180, 7.5)):
            run = np.zeros(len(spots)); held = np.ones(len(spots), bool)
            for sign in (1, -1):
                live = np.ones(len(spots), bool); reach = np.full(len(spots), 99.0)
                for k in range(1, int(30/step)):
                    p = np.round(spots+sign*k*np.array([math.cos(turn), math.sin(turn)])).astype(int); p = np.clip(p, 0, np.array(dims)-1)
                    on = under[p[:, 0], p[:, 1]]; off = ~on & ~air[p[:, 0], p[:, 1]]
                    reach[live & on] = (k-.5)*step; held &= ~(live & off); live &= ~(on | off)
                run += reach
            best = np.where(held, np.minimum(best, run), best)
        # Narrow ledges need no second support.
        lip = np.zeros(dims, bool); lip[under] = True
        for _ in range(int(1.2/step)): lip[1:-1, 1:-1] |= lip[:-2, 1:-1] | lip[2:, 1:-1] | lip[1:-1, :-2] | lip[1:-1, 2:]
        best = np.where(lip[spots[:, 0], spots[:, 1]], np.minimum(best, 1.2), best)
        out[float(z)] = round(float(best.max()), 1)
    return out

def cut_above(tri, z):
    """The surface seen from below z, as triangles: a spot is inside the solid when an odd number of them lie above it."""
    for t in tri:
        up = [p for p in t if p[2] > z]
        if len(up) == 3: yield t
        elif up:
            ring = []
            for p, q in zip(t, np.roll(t, -1, 0)):
                if p[2] > z: ring.append(p)
                if (p[2] > z) != (q[2] > z): ring.append(p+(q-p)*(z-p[2])/(q[2]-p[2]))
            for i in range(1, len(ring)-1): yield ring[0], ring[i], ring[i+1]

if __name__ == '__main__':
    C.empty(); report = {'parts': {}, 'overlaps': [], 'gaps': {}, 'touching': {}}; scene = {}; fails = []
    for name, (_, frames) in C.placed().items():
        v, f = read(name); bad, bodies, vol = closed(v, f)
        size = [round(max(p[k] for p in v)-min(p[k] for p in v), 1) for k in range(3)]
        report['parts'][name] = dict(size=size, volume_cm3=round(vol/1000, 1), open_edges=bad, bodies=bodies, longest_bridge_mm_by_height=bridges(v, f))
        if bad or bodies != 1 or vol <= 0 or max(size[:2]) > 180: fails.append(f'{name} is not one closed solid that fits a 180 mm bed')
        if any(b > 11 for b in report['parts'][name]['longest_bridge_mm_by_height'].values()): fails.append(f'{name} needs supports')
        for i, m in enumerate(frames):
            ob = C.solid([(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)], [[0, 2, 1], [0, 1, 3], [1, 2, 3], [0, 3, 2]])
            ob.data = bpy.data.meshes.new(name); ob.data.from_pydata(v, [], f); ob.data.transform(m)
            scene[name+(f' {i+1}' if len(frames) > 1 else '')] = ob
    printed = list(scene); scene.update(stand_ins()); names = list(scene)
    bpy.context.view_layer.update()
    # Screws bite into inserts and bolts pierce the two-layer skin on purpose; those pairs are checked by their size.
    meant = lambda a, b: a == 'base' and b.startswith('foot bolt') or 'bolt' in a+b and 'nut' in a+b or 'gland' in a and 'gland' in b
    for i, a in enumerate(names):
        for b in names[i+1:]:
            if not overlap(scene[a], scene[b]): continue
            v = common(scene[a], scene[b])
            if v > .05:
                report['overlaps'].append([a, b, round(v, 2), 'meant' if meant(a, b) else 'NOT MEANT'])
                if not meant(a, b): fails.append(f'{a} and {b} share {v:.2f} mm3')
    trees = {n: BVHTree.FromPolygons([tuple(v.co) for v in scene[n].data.vertices], [tuple(p.vertices) for p in scene[n].data.polygons]) for n in names}
    def gap(a, b): return min(trees[b].find_nearest(v.co)[3] for v in scene[a].data.vertices)
    pairs = [('strap 1', 'base'), ('strap 2', 'base'), ('ring', 'base'),
             ('upright terminals', 'ring'), ('upright terminals', 'lid'), ('east element', 'north element'), ('east terminals', 'north element'), ('knob 1', 'base'), ('knob 1', 'lid')]
    for a, b in pairs: report['gaps'][f'{a} to {b}'] = round(min(gap(a, b), gap(b, a)), 2)
    # Nothing may overlap, but these pairs must touch: pushed together by 0.05 mm they have to meet.
    for a, b, way in (('upright element', 'base', (0, 0, -1)), ('east element', 'base', (0, 0, -1)), ('north element', 'base', (0, 0, -1)), ('strap 1', 'east element', (0, 0, -1)), ('strap 2', 'north element', (0, 0, -1)),
                      ('ring', 'upright element', (0, 0, -1)), ('lid', 'base', (0, 0, -1)), ('bubble level', 'lid', (0, 0, -1)), *((f'knob {i}', f'nut under knob {i}', (0, 0, -1)) for i in (1, 2, 3)), ('gland nut', 'base', (0, -1, 0))):
        o = scene[a].copy(); o.data = scene[a].data.copy(); o.data.transform(Matrix.Translation(Vector(way)*.05)); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
        report['touching'][f'{a} on {b}'] = round(common(o, scene[b]), 2)
        if common(o, scene[b]) < .01: fails.append(f'{a} does not rest on {b}')
        bpy.data.objects.remove(o, do_unlink=True)
    # The 3MF must hold the same solids, in millimetres.
    with zipfile.ZipFile(C.HERE/'sensor-case.3mf') as z: root = ElementTree.fromstring(z.read('3D/3dmodel.model'))
    n = '{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'; report['pieces_in_3mf'] = len(root.findall(f'.//{n}item'))
    for ob in root.iter(n+'object'):
        v = [tuple(float(p.get(k)) for k in 'xyz') for p in ob.iter(n+'vertex')]; f = [tuple(int(t.get(k)) for k in ('v1', 'v2', 'v3')) for t in ob.iter(n+'triangle')]
        if root.get('unit') != 'millimeter' or abs(volume(v, f)/1000-report['parts'][ob.get('name')]['volume_cm3']) > .1: fails.append(f"{ob.get('name')} differs in the 3MF")
    # The lid must fit one way only, or its north mark could be wrong.
    holes = [Vector(C.polar(C.OUTSIDE+3, a)) for a in C.SCREWS]
    for turn in range(3, 360, 3):
        if all(min((Matrix.Rotation(math.radians(turn), 2) @ h-k).length for k in holes) < 1 for h in holes): fails.append(f'the lid also fits turned by {turn} degrees')
    # A straight screwdriver, 7 mm wide, must reach every screw from above with the lid off.
    for n in names:
        if 'screw' not in n: continue
        ob = scene[n]; top = max(v.co.z for v in ob.data.vertices); cx = sum(v.co.x for v in ob.data.vertices)/len(ob.data.vertices); cy = sum(v.co.y for v in ob.data.vertices)/len(ob.data.vertices)
        tool = C.put(C.rod(3.5, top+.1, 140), cx, cy); bpy.context.view_layer.update()
        for o in names:
            if o in (n, 'lid', 'bubble level') and 'lid screw' not in n: continue
            if o != n and overlap(tool, scene[o]) and common(tool, scene[o]) > .05: fails.append(f'a screwdriver for {n} hits {o}')
        bpy.data.objects.remove(tool, do_unlink=True)
    # Each element must drop straight in from above.
    for n in ('upright element', 'east element', 'north element'):
        for lift in range(1, 60, 2):
            o = scene[n].copy(); o.data = scene[n].data.copy(); o.data.transform(Matrix.Translation((0, 0, lift))); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
            for b in ('base', *(e for e in ('upright element', 'east element', 'north element') if e != n)):
                if overlap(o, scene[b]) and common(o, scene[b]) > .05: fails.append(f'{n} hits {b} on the way in, {lift} mm up'); break
            bpy.data.objects.remove(o, do_unlink=True)
    report['problems'] = fails
    print(json.dumps(report, indent=1)); print('PASS' if not fails else f'{len(fails)} PROBLEMS')
