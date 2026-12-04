"""Piezas como uniones de prismas (capas) con lazos exactos.
Cada cuerpo tiene un marco local; dentro del cuerpo, las operaciones son 'add' y 'cut' entre z0 y z1."""
import numpy as np
from geom2d import orient, check_closed, loops_intersect, loop_inside, point_in_loop, loop_points

Z = np.array([0, 0, 1.0])


def frame(o=(0, 0, 0), x=(1, 0, 0), z=(0, 0, 1)):
    o, x, z = (np.asarray(v, float) for v in (o, x, z))
    z = z / np.linalg.norm(z); x = x - z * np.dot(x, z); x /= np.linalg.norm(x)
    return dict(o=o, x=x, y=np.cross(z, x), z=z)


class Body:
    def __init__(self, name, fr=None):
        self.name = name
        self.fr = fr or frame()
        self.feats = []

    def add(self, loop, z0, z1, tag=''):
        check_closed(loop); self.feats.append(('add', orient(loop, True), float(z0), float(z1), tag)); return self

    def cut(self, loop, z0, z1, tag=''):
        check_closed(loop); self.feats.append(('cut', orient(loop, False), float(z0), float(z1), tag)); return self

    def slabs(self, check=True):
        zs = sorted({f[2] for f in self.feats} | {f[3] for f in self.feats})
        raw = []
        for a, b in zip(zs[:-1], zs[1:]):
            if b - a < 1e-9:
                continue
            act = tuple(i for i, f in enumerate(self.feats) if f[2] <= a + 1e-9 and f[3] >= b - 1e-9)
            if not any(self.feats[i][0] == 'add' for i in act):
                raw.append((a, b, ()))
                continue
            raw.append((a, b, act))
        # unir intervalos consecutivos con el mismo conjunto activo
        merged = []
        for a, b, act in raw:
            if merged and merged[-1][2] == act and abs(merged[-1][1] - a) < 1e-9:
                merged[-1] = (merged[-1][0], b, act)
            else:
                merged.append((a, b, act))
        out = []
        for a, b, act in merged:
            if not act:
                continue
            adds = [self.feats[i] for i in act if self.feats[i][0] == 'add']
            cuts = [self.feats[i] for i in act if self.feats[i][0] == 'cut']
            loops = [f[1] for f in adds + cuts]
            if check:
                for i in range(len(loops)):
                    for j in range(i + 1, len(loops)):
                        if loops_intersect(loops[i], loops[j]):
                            ti = (adds + cuts)[i][4]; tj = (adds + cuts)[j][4]
                            raise ValueError(f'{self.name}: lazos que se cruzan en z {a:.2f}..{b:.2f}: "{ti}" y "{tj}"')
            # asignar cada corte al 'add' más pequeño que lo contiene
            islands = [[f[1], [], f[4]] for f in adds]
            for c in cuts:
                p = loop_points(c[1], 0.05)[0]
                cont = [k for k, isl in enumerate(islands) if point_in_loop(p, isl[0])]
                if not cont:
                    raise ValueError(f'{self.name}: corte "{c[4]}" fuera del material en z {a:.2f}..{b:.2f}')
                # el más pequeño
                k = min(cont, key=lambda k: abs(np.sum(loop_points(islands[k][0], 0.5)[:, 0])) * 0 + _area(islands[k][0]))
                islands[k][1].append(c[1])
            out.append((a, b, [(o, ins) for o, ins, _ in islands]))
        return out

    def to_world(self, uvw):
        uvw = np.atleast_2d(uvw)
        f = self.fr
        return f['o'] + uvw[:, :1] * f['x'] + uvw[:, 1:2] * f['y'] + uvw[:, 2:3] * f['z']


def _area(loop):
    p = loop_points(loop, 0.2)
    return abs(0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))


def region_area(islands):
    return sum(_area(o) - sum(_area(i) for i in ins) for o, ins in islands)


class Part:
    def __init__(self, name, desc='', material='ABS', qty=1, color=(0.25, 0.45, 0.75), comprada=False):
        self.name, self.desc, self.material, self.qty, self.color, self.comprada = name, desc, material, qty, color, comprada
        self.bodies = []

    def body(self, name=None, fr=None):
        b = Body(name or f'{self.name}_{len(self.bodies) + 1}', fr)
        self.bodies.append(b); return b

    def volume(self):
        v = 0.0
        for b in self.bodies:
            for z0, z1, isl in b.slabs(check=False):
                v += region_area(isl) * (z1 - z0)
        return v / 1000.0   # cm3
