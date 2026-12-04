"""Malla (STL) de una pieza a partir de sus capas, por campo de distancia + marching cubes."""
import numpy as np
from matplotlib.path import Path
from scipy.ndimage import map_coordinates
from skimage import measure
from geom2d import loop_points


def _seg_dist(X, Y, pts):
    a = pts; b = np.roll(pts, -1, axis=0)
    d = np.full(X.shape, np.inf)
    ex, ey = b[:, 0] - a[:, 0], b[:, 1] - a[:, 1]
    ll = ex * ex + ey * ey + 1e-12
    for k in range(len(a)):
        wx, wy = X - a[k, 0], Y - a[k, 1]
        t = np.clip((wx * ex[k] + wy * ey[k]) / ll[k], 0, 1)
        dx, dy = wx - t * ex[k], wy - t * ey[k]
        np.minimum(d, dx * dx + dy * dy, out=d)
    return np.sqrt(d)


def loop_sdf(X, Y, loop, tol):
    pts = loop_points(loop, tol)
    inside = Path(pts).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
    d = _seg_dist(X, Y, pts)
    return np.where(inside, -d, d)


def region_sdf(X, Y, islands, tol):
    out = np.full(X.shape, np.inf)
    for outer, inners in islands:
        d = loop_sdf(X, Y, outer, tol)
        for i in inners:
            d = np.maximum(d, -loop_sdf(X, Y, i, tol))
        out = np.minimum(out, d)
    return out


def part_mesh(part, res=0.25, tol=0.02, R=np.eye(3), t=np.zeros(3)):
    """devuelve (v, f) en coordenadas de la pieza (o transformadas por R, t)"""
    # caja de la pieza
    slabs = []
    allp = []
    for b in part.bodies:
        for z0, z1, isl in b.slabs():
            slabs.append((b, z0, z1, isl))
            for o, _ in isl:
                p = loop_points(o, 0.5)
                for zz in (z0, z1):
                    allp.append(b.to_world(np.c_[p, np.full(len(p), zz)]))
    allp = np.vstack(allp)
    lo, hi = allp.min(0) - 3 * res, allp.max(0) + 3 * res
    xs = np.arange(lo[0], hi[0] + res, res); ys = np.arange(lo[1], hi[1] + res, res); zs = np.arange(lo[2], hi[2] + res, res)
    field = np.full((len(xs), len(ys), len(zs)), np.inf, dtype=np.float32)
    GX, GY = np.meshgrid(xs, ys, indexing='ij')
    for b, z0, z1, isl in slabs:
        fr = b.fr
        aligned = np.allclose(fr['z'], [0, 0, 1]) and np.allclose(fr['x'], [1, 0, 0])
        if aligned:
            d2 = region_sdf(GX - fr['o'][0], GY - fr['o'][1], isl, tol)
            w = zs - fr['o'][2]
            dz = np.maximum(z0 - w, w - z1)
            d3 = np.maximum(d2[:, :, None], dz[None, None, :])
            np.minimum(field, d3, out=field)
        else:
            # grilla 2D en el marco local y muestreo por interpolación
            pts = np.vstack([loop_points(o, 0.5) for o, _ in isl])
            u0, v0 = pts.min(0) - 3 * res; u1, v1 = pts.max(0) + 3 * res
            us = np.arange(u0, u1 + res / 2, res / 2); vs = np.arange(v0, v1 + res / 2, res / 2)
            GU, GV = np.meshgrid(us, vs, indexing='ij')
            d2 = region_sdf(GU, GV, isl, tol)
            # puntos de la grilla 3D cercanos al cuerpo
            XX, YY, ZZ = np.meshgrid(xs, ys, zs, indexing='ij')
            Q = np.stack([XX - fr['o'][0], YY - fr['o'][1], ZZ - fr['o'][2]], -1)
            u = Q @ fr['x']; v = Q @ fr['y']; w = Q @ fr['z']
            iu = (u - us[0]) / (res / 2); iv = (v - vs[0]) / (res / 2)
            dd = map_coordinates(d2, [iu.ravel(), iv.ravel()], order=1, mode='nearest').reshape(u.shape)
            outside = (iu < 0) | (iu > len(us) - 1) | (iv < 0) | (iv > len(vs) - 1)
            dd = np.where(outside, 10.0, dd)
            dz = np.maximum(z0 - w, w - z1)
            np.minimum(field, np.maximum(dd, dz).astype(np.float32), out=field)
    for fn in getattr(part, 'extra', []):
        np.minimum(field, fn(xs, ys, zs).astype(np.float32), out=field)
    field[0], field[-1], field[:, 0], field[:, -1], field[:, :, 0], field[:, :, -1] = 1, 1, 1, 1, 1, 1
    v, f, _, _ = measure.marching_cubes(field, 0.0, spacing=(res, res, res))
    v = v + lo
    a, b_, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if np.einsum('ij,ij->i', a, np.cross(b_, c)).sum() < 0:
        f = f[:, ::-1]
    v = v @ np.asarray(R).T + np.asarray(t)
    return v, f


def write_stl(path, v, f, name='pieza'):
    tri = v[f].astype(np.float32)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    data = np.zeros(len(f), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    data['n'] = n; data['v'] = tri
    with open(path, 'wb') as fh:
        fh.write((name.encode()[:80]).ljust(80, b' '))
        fh.write(np.uint32(len(f)).tobytes()); fh.write(data.tobytes())


def mesh_volume(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    return np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6.0
