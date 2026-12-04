"""Busca interferencias entre piezas de un ensamble muestreando puntos dentro de cada sólido."""
import numpy as np
from matplotlib.path import Path
from geom2d import loop_points

_cache = {}


def _slabs(part):
    if part.name not in _cache:
        sl = []
        for b in part.bodies:
            for z0, z1, isl in b.slabs(check=False):
                paths = [(Path(loop_points(o, 0.05)), [Path(loop_points(i, 0.05)) for i in ins]) for o, ins in isl]
                pts = np.vstack([loop_points(o, 0.5) for o, _ in isl])
                sl.append((b, z0, z1, paths, pts.min(0), pts.max(0)))
        _cache[part.name] = sl
    return _cache[part.name]


def muestras(part, n=3000, rng=np.random.default_rng(0)):
    out = []
    for b, z0, z1, paths, lo, hi in _slabs(part):
        k = 0
        tries = 0
        while k < n // 4 and tries < 40:
            tries += 1
            q = rng.uniform(lo, hi, size=(4000, 2))
            ok = np.zeros(len(q), bool)
            for po, pins in paths:
                inn = po.contains_points(q)
                for pi in pins:
                    inn &= ~pi.contains_points(q)
                ok |= inn
            q = q[ok][: n // 4 - k]
            if len(q):
                w = rng.uniform(z0 + 0.05, z1 - 0.05, len(q))
                out.append(b.to_world(np.c_[q, w])); k += len(q)
    return np.vstack(out) if out else np.zeros((0, 3))


def dentro(part, X, margen=0.15):
    """X en coordenadas de la pieza; True si el punto está dentro con un margen (para ignorar contactos)"""
    res = np.zeros(len(X), bool)
    for b, z0, z1, paths, lo, hi in _slabs(part):
        f = b.fr
        Q = X - f['o']
        u, v, w = Q @ f['x'], Q @ f['y'], Q @ f['z']
        m = (w > z0 + margen) & (w < z1 - margen) & (u > lo[0]) & (u < hi[0]) & (v > lo[1]) & (v < hi[1])
        if not m.any():
            continue
        q = np.c_[u[m], v[m]]
        ok = np.zeros(len(q), bool)
        for po, pins in paths:
            inn = po.contains_points(q)
            for pi in pins:
                inn &= ~pi.contains_points(q)
            ok |= inn
        idx = np.where(m)[0][ok]
        res[idx] = True
    return res


def revisar(instancias, ignorar=(), n=3000):
    S = [(p, np.asarray(R), np.asarray(t), nm, muestras(p, n)) for p, R, t, nm in instancias]
    W = [(p, R, t, nm, s @ R.T + t) for p, R, t, nm, s in S]
    choques = []
    for i, (pi, Ri, ti, ni, wi) in enumerate(W):
        for j, (pj, Rj, tj, nj, wj) in enumerate(W):
            if i >= j:
                continue
            if any((a in ni and b in nj) or (a in nj and b in ni) for a, b in ignorar):
                continue
            # cajas
            if np.any(wi.max(0) < wj.min(0) - 1) or np.any(wj.max(0) < wi.min(0) - 1):
                continue
            Xi = (wi - tj) @ Rj          # puntos de i en coords de j
            k1 = dentro(pj, Xi).sum()
            Xj = (wj - ti) @ Ri
            k2 = dentro(pi, Xj).sum()
            if k1 + k2 > 0:
                choques.append((ni, nj, int(k1), int(k2)))
    return choques
