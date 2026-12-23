"""Estimate the lowest vibration of the case standing on its feet. A calculation, not a measurement. Needs numpy and scipy:
  python hardware/sensor-case/stiffness.py [cube size in mm] [foot reach in mm] [ground stiffness in MPa, or hard]
The printed parts become solid cubes and the elements stiff cubes of their listed weight. Each foot is a steel bolt whose tip
can pivot on the ground. Soft ground is a spring under each tip. Joints are treated as glued. Use 2.5 mm cubes: the 5 mm floor is then exact.
"""
import math, struct, sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh

HERE = Path(__file__).resolve().parent
PLASTIC, STEEL_LIKE = dict(E=2000.0, rho=1.27e-9), 70000.0   # typical PETG, in N/mm2 and tonnes/mm3
WEIGHT = 80e-6                                              # tonnes, one element
R, HIGH, FLOOR = 12.7, 36.0, 5.0
AXIS = FLOOR+1+R

def stl(name):
    raw = (HERE/f'{name}.stl').read_bytes(); n = struct.unpack_from('<I', raw, 80)[0]
    return np.frombuffer(raw, np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), n, 84)['v'].astype(float)

def inside(tri, xs, ys, zs):
    """Which grid centres are inside a closed mesh, by counting crossings along z."""
    out = np.zeros((len(xs), len(ys), len(zs)), bool)
    for t in tri:
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t; d = (by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d) < 1e-12: continue
        i = np.where((xs >= min(ax, bx, cx)) & (xs <= max(ax, bx, cx)))[0]; j = np.where((ys >= min(ay, by, cy)) & (ys <= max(ay, by, cy)))[0]
        if not len(i) or not len(j): continue
        X, Y = np.meshgrid(xs[i], ys[j], indexing='ij'); u = ((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/d; v = ((cy-ay)*(X-cx)+(ax-cx)*(Y-cy))/d
        hit = (u >= 0) & (v >= 0) & (u+v <= 1)
        for p, q in zip(*np.where(hit)): out[i[p], j[q]] ^= zs > u[p, q]*az+v[p, q]*bz+(1-u[p, q]-v[p, q])*cz
    return out

def cube(E, h, nu=.38):
    """Stiffness of an 8-corner cube, with extra bending shapes so that thin floors are not too stiff."""
    c = E/((1+nu)*(1-2*nu)); D = np.zeros((6, 6)); D[:3, :3] = c*nu; D[range(3), range(3)] = c*(1-nu); D[range(3, 6), range(3, 6)] = c*(1-2*nu)/2
    s = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]]); g = 1/math.sqrt(3); K = np.zeros((33, 33))
    for p in np.array(np.meshgrid([-g, g], [-g, g], [-g, g])).T.reshape(-1, 3):
        d = np.array([[s[a, k]*np.prod([1+s[a, m]*p[m] for m in range(3) if m != k])/8 for k in range(3)] for a in range(8)]+[[-2*p[k] if k == m else 0 for k in range(3)] for m in range(3)])*2/h
        B = np.zeros((6, 33))
        for a, (x, y, z) in enumerate(d): B[:, 3*a:3*a+3] = [[x, 0, 0], [0, y, 0], [0, 0, z], [y, x, 0], [0, z, y], [z, 0, x]]
        K += B.T@D@B*(h/2)**3
    return K[:24, :24]-K[:24, 24:]@np.linalg.solve(K[24:, 24:], K[24:, :24])

def run(h, reach, ground=None, lid=True):
    pad = .013; xs = np.arange(-72+pad, 74, h)+h/2; ys = np.arange(-61+pad, 82, h)+h/2; zs = np.arange(0, 66, h)+h/2+.001
    P = inside(stl('base'), xs, ys, zs)
    if lid: t = stl('lid'); t[:, :, 2] += 54; P |= inside(t, xs, ys, zs)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij')
    lying = lambda a, b, c: (abs(a) <= HIGH/2) & (b**2+(Z-AXIS)**2 <= (R+.4*h)**2)
    parts = [lying(X+14, Y-23, 0), lying(Y+12, X-24, 0), ((X+21)**2+(Y+19)**2 <= (R+.4*h)**2) & (Z > FLOOR-.2*h) & (Z < FLOOR+HIGH)]
    kind = np.where(P, 1, 0)
    for e in parts: kind[e] = 2
    cells = np.argwhere(kind); k = kind[tuple(cells.T)]; ny, nz = len(ys)+1, len(zs)+1
    corner = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]])
    ids = (cells[:, None]+corner)@np.array([ny*nz, nz, 1]); used, ids = np.unique(ids, return_inverse=True); ids = ids.reshape(-1, 8)
    dof = (3*ids[:, :, None]+np.arange(3)).reshape(-1, 24); n = 3*len(used)
    Ks = {1: cube(PLASTIC['E'], h), 2: cube(STEEL_LIKE, h, .3)}
    rho = np.where(k == 1, PLASTIC['rho'], 0.0)
    for e in parts: rho[e[tuple(cells.T)]] = WEIGHT/(e.sum()*h**3)
    K = coo_matrix((np.concatenate([np.tile(Ks[c].ravel(), (k == c).sum()) for c in (1, 2)]), tuple(np.concatenate([f(dof[k == c]).ravel() for c in (1, 2)]) for f in (lambda d: np.repeat(d, 24, 1), lambda d: np.tile(d, (1, 24))))), (n, n)).tocsc()
    m = np.zeros(n); np.add.at(m, dof.ravel(), np.repeat(rho*h**3/8, 24))
    from scipy.sparse import diags
    from scipy.sparse.csgraph import connected_components
    assert connected_components(K)[0] == 1, 'these cubes are too coarse to join the parts; use 4 mm or less'
    gx, gy, gz = (used//(ny*nz))*h-72+pad, (used//nz % ny)*h-61+pad, (used % nz)*h
    # A bolt tip moves with the plastic around its nut, as if joined by a rigid bar, plus the bending of the bolt and the give of the ground.
    E, nu, a0 = 193000.0, .35, 3.0; I, A, long = math.pi*4.77**4/64, math.pi*4.77**2/4, reach+5.2
    side, down = long**3/(3*E*I), long/(E*A)
    if ground: side += (2-nu)/(8*ground*a0); down += (1-nu)/(4*ground*a0)
    rows = []
    for a in (90, 210, 330):
        c = np.array([70*math.cos(math.radians(a)), 70*math.sin(math.radians(a)), 10.6])
        near = np.where((np.hypot(gx-c[0], gy-c[1]) < 7) & (gz > 9.9) & (gz < 16.6))[0]; assert len(near) > 5
        r = np.stack([gx, gy, gz], 1)[near]; mid = r.mean(0); d = r-mid
        rigid = np.zeros((3*len(near), 6))                      # movement of these points under three shifts and three turns
        for k in range(3): rigid[k::3, k] = 1
        for k, axis in enumerate(np.eye(3)): rigid[:, 3+k] = np.cross(axis, d).ravel()
        fit = np.linalg.pinv(rigid); tip = np.array([c[0], c[1], c[2]-long])-mid
        for k, give in enumerate((side, side, down)):
            row = fit[k]+sum(np.cross(axis, tip)[k]*fit[3+m] for m, axis in enumerate(np.eye(3)))
            where = (3*near[:, None]+np.arange(3)).ravel(); rows.append((where, row/math.sqrt(give)))
        np.add.at(m, (3*near[:, None]+np.arange(3)).ravel(), 27e-6/len(near))      # bolt, three nuts and knob
    B = coo_matrix((np.concatenate([v for _, v in rows]), (np.concatenate([np.full(len(w), i) for i, (w, _) in enumerate(rows)]), np.concatenate([w for w, _ in rows]))), (len(rows), n)).tocsc()
    w, v = eigsh((K+B.T@B).tocsc(), k=3, M=diags(m).tocsc(), sigma=0)
    return np.sqrt(np.maximum(w, 0))/2/math.pi, m.sum()/3*1e6, n

if __name__ == '__main__':
    h, reach, ground = (sys.argv[1:]+['2.5', '20', 'hard'][len(sys.argv)-1:])[:3]
    f, total, n = run(float(h), float(reach), None if ground == 'hard' else float(ground))
    print(f'{h} mm cubes, feet {reach} mm out, {"hard ground" if ground == "hard" else "ground "+ground+" MPa"}: {", ".join(f"{x:.0f}" for x in f)} Hz; {total:.0f} g; {n} unknowns')
