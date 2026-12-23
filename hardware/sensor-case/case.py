"""Three-direction sensor case, bench prototype. Proposed, unbuilt and untested.

Millimetres. x is east, y is north, z is up. Run from the repository root with Blender 5:
  blender -b --factory-startup -P hardware/sensor-case/case.py
It writes one STL per printed part, and sensor-case.3mf with all eight pieces on two 180 mm plates side by side.
"""
import math, struct, sys, zipfile
from pathlib import Path
import bmesh, bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent

# Bought parts. Measure yours and change these before printing.
ELEMENT = dict(d=25.4, h=36.0, terminals=10.0)   # PS-4.5B upright, PSH-4.5B flat. Room left for terminals is a guess.
LEVEL = dict(d=25.5, h=11.5)                     # round bubble level
GLAND = dict(thread=12.5, nut=19.0, wall=3.5)    # PG7. nut is the width across its flats, 15 to 19 depending on the maker. Set yours and the recess grips it
M3 = dict(insert=4.0, insert_deep=6.2, below=3.4, clear=3.4)
M6 = dict(clear=6.5, nut=10.4, nut_high=5.6, head=10.3, head_high=4.3)

# The drum.
FLOOR, INSIDE, OUTSIDE, TOP = 5.0, 52.0, 57.0, 54.0
SCREWS = [0, 66, 120, 180, 240, 300]             # lid screws, outside the seal. One is 6 degrees off, so the lid fits one way only
FEET, FOOT_R, LUG_HIGH = [90, 210, 330], 70.0, 16.0
SEAL_R, TONGUE, GROOVE, GROOVE_DEEP = 54.5, (1.6, 1.2), 2.8, 2.6
LID = 6.0
SKIN = 0.4                                       # two printed layers left over each nut slot, pierced by the bolt

# Where the three elements sit.
R = ELEMENT['d']/2
AXIS = FLOOR + 1.0 + R                           # height of the two flat elements
SIDE = R + 4.7                                   # clamp screws, measured from an element's axis
EAST, NORTH, UPRIGHT = (-14.0, 23.0), (24.0, -12.0), (-21.0, -19.0)
STRAP = dict(thick=6.0, wide=12.0, gap=0.6)      # clearance, so a strap presses on its element. A strap may crack before this closes

# --- solids -------------------------------------------------------------------
def solid(verts, faces):
    mesh = bpy.data.meshes.new('part'); bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces: bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    ob = bpy.data.objects.new('part', mesh); bpy.context.scene.collection.objects.link(ob)
    return ob

def prism(outline, low, high):
    """Extrude a flat outline [(x, y)] from z=low to z=high."""
    n = len(outline)
    return solid([(x, y, low) for x, y in outline] + [(x, y, high) for x, y in outline],
                 [list(range(n)), list(range(n, 2*n))] + [[i, (i+1) % n, n+(i+1) % n, n+i] for i in range(n)])

def turned(profile, steps=128):
    """Turn a closed profile [(r, z)] about z. Points with r=0 are on the axis."""
    verts, rows = [], []
    for r, z in profile:
        if r == 0: rows.append([len(verts)]*steps); verts.append((0, 0, z))
        else:
            rows.append(list(range(len(verts), len(verts)+steps)))
            verts += [(r*math.cos(2*math.pi*i/steps), r*math.sin(2*math.pi*i/steps), z) for i in range(steps)]
    faces = []
    for a, b in zip(rows, rows[1:]+rows[:1]):
        for i in range(steps):
            f = [a[i], a[(i+1) % steps], b[(i+1) % steps], b[i]]
            f = [v for k, v in enumerate(f) if v not in f[:k]]
            if len(f) > 2: faces.append(f)
    return solid(verts, faces)

def rod(r, low, high, foot=0.0, steps=64):
    """A cylinder. foot is a small chamfer at the bottom, so the first layer does not bulge."""
    bottom = [(0, low), (r-foot, low), (r, low+foot)] if foot else [(0, low), (r, low)]
    return turned(bottom+[(r, high), (0, high)], steps)

def stand(outline, inner, high):
    """Like prism from the bed up, but starting from a slightly smaller outline, so the edge slopes instead of stepping."""
    n = len(outline); rings = [[(x, y, z) for x, y in o] for o, z in ((inner, 0), (outline, .6), (outline, high))]
    return solid(sum(rings, []), [list(range(n)), list(range(2*n, 3*n))] + [[k*n+i, k*n+(i+1) % n, k*n+n+(i+1) % n, k*n+n+i] for k in (0, 1) for i in range(n)])

def box(x0, x1, y0, y1, z0, z1): return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

def put(ob, x=0, y=0, z=0, turn=0, tip=None):
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    if tip: m = m @ Matrix.Rotation(math.radians(tip[1]), 4, tip[0])
    ob.data.transform(m); return ob

def boolean(a, b, how):
    mod = a.modifiers.new('b', 'BOOLEAN'); mod.operation = how; mod.solver = 'MANIFOLD'; mod.object = b
    mesh = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    old = a.data; a.modifiers.clear(); a.data = mesh; bpy.data.meshes.remove(old)
    bpy.data.objects.remove(b, do_unlink=True); return a

def add(a, *more):
    for b in more: boolean(a, b, 'UNION')
    return a

def cut(a, *more):
    for b in more: boolean(a, b, 'DIFFERENCE')
    return a

def polar(r, deg): return r*math.cos(math.radians(deg)), r*math.sin(math.radians(deg))
def hexagon(flat, turn=0): return [polar(flat/2/math.cos(math.pi/6), 60*i+turn) for i in range(6)]

def insert_hole(x, y, top, deep):
    """Room for a heat-set M3 insert, then a narrower hole for the end of the screw."""
    s, p = M3['insert_deep'], M3
    return put(turned([(0, top-deep), (p['below']/2, top-deep), (p['below']/2, top-s-.3), (p['insert']/2, top-s),
                       (p['insert']/2, top-.4), (p['insert']/2+.4, top), (p['insert']/2+.4, top+1), (0, top+1)], 48), x, y)

LETTERS = {'N': (.7, [(0, 0, 0, 1), (0, 1, .7, 0), (.7, 0, .7, 1)]), 'E': (.6, [(0, 0, 0, 1), (0, 1, .6, 1), (0, .5, .5, .5), (0, 0, .6, 0)]),
           'A': (.8, [(0, 0, .4, 1), (.4, 1, .8, 0), (.17, .33, .63, .33)]), 'L': (.55, [(0, 1, 0, 0), (0, 0, .55, 0)]),
           'M': (.9, [(0, 0, 0, 1), (0, 1, .45, .3), (.45, .3, .9, 1), (.9, 1, .9, 0)])}
def words(text, size, x, y, low, high, line=1.6):
    """Round-ended strokes, each a separate solid. They print cleanly with a 0.4 mm nozzle."""
    gap, out = .32, []
    at = x-size*(sum(LETTERS[c][0] for c in text)+gap*(len(text)-1))/2
    for c in text:
        for x0, y0, x1, y1 in LETTERS[c][1]:
            ax, ay, bx, by = at+size*x0, y+size*(y0-.5), at+size*x1, y+size*(y1-.5)
            long, turn = math.hypot(bx-ax, by-ay), math.degrees(math.atan2(by-ay, bx-ax)); n = 12
            cap = [(long+line/2*math.cos(t), line/2*math.sin(t)) for t in (math.pi*(i/n-.5) for i in range(n+1))]
            cap += [(line/2*math.cos(t), line/2*math.sin(t)) for t in (math.pi*(i/n+.5) for i in range(n+1))]
            out.append(put(prism(cap, low, high), ax, ay, 0, turn))
        at += size*(LETTERS[c][0]+gap)
    return out

# --- printed parts, each drawn where it sits in the closed case ------------------
def rails(centre, turn):
    """A V-shaped bed for one flat element, with a column for a clamp screw on each side."""
    long, low = 26.0, FLOOR-1
    z = lambda half: AXIS - R*math.sqrt(2) + half         # height of the 45 degree face at this half width
    out = []
    for s in (-1, 1):
        half = [(z_ - z(0), z_) for z_ in (FLOOR, AXIS-3.4)]
        outline = [(s*half[0][0], FLOOR), (s*half[0][0], low), (s*(SIDE), low), (s*(SIDE), AXIS-3.4), (s*half[1][0], AXIS-3.4)]
        p = prism(outline, -long/2, long/2)                  # drawn in x and y, then stood up along the element's axis
        p.data.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        out += [p, put(rod(4.4, low, AXIS+R-STRAP['gap']), 0, s*SIDE)]
    for p in out: put(p, *centre, 0, turn)
    return out

def base():
    b = rod(OUTSIDE, 0, TOP, .6, 160)
    for a in SCREWS: add(b, put(rod(5.2, 0, TOP, .6), *polar(OUTSIDE+3, a)))
    for a in FEET:
        add(b, put(stand([(45, -11), (FOOT_R, -11), (FOOT_R, 11), (45, 11)], [(45, -10.4), (FOOT_R, -10.4), (FOOT_R, 10.4), (45, 10.4)], LUG_HIGH), turn=a), put(rod(11, 0, LUG_HIGH, .6), *polar(FOOT_R, a)))
    wall = -(OUTSIDE+2)
    add(b, stand([(-15, wall), (15, wall), (15, -50), (-15, -50)], [(-14.4, wall+.6), (14.4, wall+.6), (14.4, -50), (-14.4, -50)], 34))
    cut(b, turned([(0, FLOOR), (INSIDE-2, FLOOR), (INSIDE, FLOOR+2), (INSIDE, TOP+5), (0, TOP+5)], 160))
    add(b, turned([(SEAL_R-TONGUE[0]/2, TOP-1), (SEAL_R+TONGUE[0]/2, TOP-1), (SEAL_R+TONGUE[0]/2, TOP+TONGUE[1]-.3),
                   (SEAL_R+TONGUE[0]/2-.3, TOP+TONGUE[1]), (SEAL_R-TONGUE[0]/2+.3, TOP+TONGUE[1]), (SEAL_R-TONGUE[0]/2, TOP+TONGUE[1]-.3)], 160))
    # Beds for the three elements.
    add(b, *rails(EAST, 0), *rails(NORTH, 90))
    add(b, put(turned([(R-1, FLOOR-1), (R+3.6, FLOOR-1), (R+3.6, FLOOR+14), (R+1.25, FLOOR+14), (R+.25, FLOOR+13), (R-1, FLOOR+13)], 96), *UPRIGHT))
    for x, y in clamps(UPRIGHT, UPRIGHT_TURN): add(b, put(rod(4.4, FLOOR-1, FLOOR+30), x, y))
    cut(b, put(rod(R+.25, FLOOR, TOP, steps=96), *UPRIGHT))
    # A bar for a cable tie, behind the cable gland.
    add(b, box(-4, 8, -42, -34, FLOOR-1, FLOOR+8)); cut(b, box(-6, 10, -40.2, -35.8, FLOOR+2.2, FLOOR+4.8))
    # Screw, nut, bolt and cable holes.
    for a in SCREWS: cut(b, insert_hole(*polar(OUTSIDE+3, a), TOP, 12))
    for c, t in ((EAST, 0), (NORTH, 90)):
        for x, y in clamps(c, t): cut(b, insert_hole(x, y, AXIS+R-STRAP['gap'], 11))
    for x, y in clamps(UPRIGHT, UPRIGHT_TURN): cut(b, insert_hole(x, y, FLOOR+30, 11))
    n = M6['nut']; slot = 5.0
    for a in FEET:
        x, y = polar(FOOT_R, a)
        cut(b, put(rod(M6['clear']/2, -1, slot+.1), x, y), put(rod(M6['clear']/2, slot+M6['nut_high']+SKIN, LUG_HIGH+1), x, y))
        half = n/2/math.cos(math.pi/6)
        cut(b, put(box(FOOT_R+9.6, FOOT_R+20, -12, 12, -1, LUG_HIGH+1), turn=a))   # a flat end, so the slot's roof is held on both sides
        cut(b, put(prism([(FOOT_R-half, 0), (FOOT_R-half/2, -n/2), (FOOT_R+20, -n/2), (FOOT_R+20, n/2), (FOOT_R-half/2, n/2)], slot, slot+M6['nut_high']), turn=a))
    g = GLAND; gz = 18.0; inner = wall+g['wall']
    side, tall = g['nut']/2+.2, g['nut']/2/math.cos(math.pi/6)+.6     # flats against the sides, corners up and down
    recess = prism([(inner, gz-tall), (-45, gz-tall), (-45, gz+tall-inner-45), (inner, gz+tall)], -side, side)   # the roof slopes at 45 degrees
    recess.data.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); cut(b, recess)
    cut(b, put(rod(g['thread']/2+.2, -10, 10), 0, wall, gz, 0, ('X', 90)))
    return b

UPRIGHT_TURN = math.degrees(math.atan2(UPRIGHT[1], UPRIGHT[0]))
def clamps(centre, turn):
    c, s = math.cos(math.radians(turn+90)), math.sin(math.radians(turn+90))
    return [(centre[0]+k*SIDE*c, centre[1]+k*SIDE*s) for k in (-1, 1)]

def strap():
    """Flat clamp for one lying element. The screws pull it onto the top of the element."""
    t, w = STRAP['thick'], STRAP['wide']/2
    s = box(-w, w, -SIDE, SIDE, 0, t)
    for k in (-1, 1): add(s, put(rod(w, 0, t), 0, k*SIDE))
    for k in (-1, 1): cut(s, put(rod(M3['clear']/2, -1, t+1), 0, k*SIDE))
    return s

def ring():
    """Clamp for the upright element. It presses on the rim and leaves the terminals open."""
    t = STRAP['thick']
    s = add(rod(R+1, 0, t), box(-5, 5, -SIDE, SIDE, 0, t))
    for k in (-1, 1): add(s, put(rod(5, 0, t), 0, k*SIDE))
    cut(s, rod(8.5, -1, t+1))
    for k in (-1, 1): cut(s, put(rod(M3['clear']/2, -1, t+1), 0, k*SIDE))
    return s

def lid():
    s = rod(OUTSIDE, 0, LID, .2, 160)                # a small chamfer: the rim outside the groove is only 1.1 mm wide
    for a in SCREWS: add(s, put(rod(5.2, 0, LID, .2), *polar(OUTSIDE+3, a)))
    add(s, turned([(0, LID-1), (LEVEL['d']/2+4.5, LID-1), (LEVEL['d']/2+4.5, LID), (LEVEL['d']/2+2.5, LID+5), (0, LID+5)], 96))
    cut(s, turned([(0, LID-1), (LEVEL['d']/2+.2, LID-1), (LEVEL['d']/2+.2, LID+6), (0, LID+6)], 96))
    cut(s, turned([(SEAL_R-GROOVE/2, -1), (SEAL_R+GROOVE/2, -1), (SEAL_R+GROOVE/2, GROOVE_DEEP), (SEAL_R-GROOVE/2, GROOVE_DEEP)], 160))
    for a in SCREWS: cut(s, put(rod(M3['clear']/2, -1, LID+1), *polar(OUTSIDE+3, a)))
    deep = 1.0
    cut(s, prism([(0, 51), (-5, 42), (5, 42)], LID-deep, LID+1), prism([(51, 0), (45, 3.4), (45, -3.4)], LID-deep, LID+1))
    cut(s, *words('N', 9, 0, 33, LID-deep, LID+1), *words('E', 9, 34, 0, LID-deep, LID+1), *words('ALMA', 8, 0, -36, LID-deep, LID+1))
    return s

def knob():
    """Turns an M6 bolt by its head."""
    s = rod(11, 0, 10, .6)
    for i in range(8): cut(s, put(rod(2.4, -1, 11, steps=32), *polar(12.2, 45*i)))
    return cut(s, rod(M6['clear']/2, -1, 11), prism(hexagon(M6['head']), 10-M6['head_high'], 11))

# Printed part: maker, how many, and the frames where they sit in the closed case.
KNOB_Z = 34.0
def placed(): return {
    'base': (base, [Matrix.Identity(4)]),
    'lid': (lid, [Matrix.Translation((0, 0, TOP))]),
    'strap': (strap, [Matrix.Translation((*EAST, AXIS+R)), Matrix.Translation((*NORTH, AXIS+R)) @ Matrix.Rotation(math.pi/2, 4, 'Z')]),
    'ring': (ring, [Matrix.Translation((*UPRIGHT, FLOOR+ELEMENT['h'])) @ Matrix.Rotation(math.radians(UPRIGHT_TURN), 4, 'Z')]),
    'knob': (knob, [Matrix.Translation((*polar(FOOT_R, a), KNOB_Z)) for a in FEET]),
}

def triangles(ob):
    m = ob.data; m.calc_loop_triangles()
    return [tuple(v.co) for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles]

def clean(ob):
    """Weld points closer than 0.001 mm and drop triangles without area."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-3)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free(); return ob

def write_stl(path, verts, faces):
    out = bytearray(b'ALMA sensor case, proposed and untested, millimetres'.ljust(80, b' ')+struct.pack('<I', len(faces)))
    for f in faces:
        a, b, c = (Vector(verts[i]) for i in f); n = (b-a).cross(c-a); n = n.normalized() if n.length else n
        out += struct.pack('<12fH', *n, *a, *b, *c, 0)
    path.write_bytes(out)

def write_3mf(path, shapes, plates):
    """shapes {name: (verts, faces)}; plates [(name, x, y, z)]."""
    ids = {name: i+1 for i, name in enumerate(shapes)}
    body = ''.join(f'<object id="{ids[n]}" name="{n}" type="model"><mesh><vertices>'
                   + ''.join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in v) + '</vertices><triangles>'
                   + ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in f) + '</triangles></mesh></object>' for n, (v, f) in shapes.items())
    items = ''.join(f'<item objectid="{ids[n]}" transform="1 0 0 0 1 0 0 0 1 {x} {y} {z}"/>' for n, x, y, z in plates)
    model = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             '<metadata name="Title">ALMA three-direction sensor case</metadata><metadata name="Description">Proposed. Unbuilt and untested. It does not find groundwater.</metadata>'
             f'<resources>{body}</resources><build>{items}</build></model>')
    files = {'[Content_Types].xml': '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
             '_rels/.rels': '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="r0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
             '3D/3dmodel.model': model}
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            info = zipfile.ZipInfo(name, (2026, 12, 23, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, text)

def empty():
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)

if __name__ == '__main__':
    empty(); shapes = {}
    for name, (make, _) in placed().items():
        shapes[name] = triangles(clean(make()))
        write_stl(HERE/f'{name}.stl', *shapes[name])
        v = shapes[name][0]; size = [max(p[k] for p in v)-min(p[k] for p in v) for k in range(3)]
        print(f'{name}.stl  {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm  {len(shapes[name][1])} triangles')
    plates = [('base', 90, 69, 0), ('lid', 257, 60, 0), ('strap', 200, 148, 0), ('strap', 218, 148, 0), ('ring', 244, 148, 0), ('knob', 275, 145, 0), ('knob', 302, 145, 0), ('knob', 329, 145, 0)]
    write_3mf(HERE/'sensor-case.3mf', shapes, plates)
