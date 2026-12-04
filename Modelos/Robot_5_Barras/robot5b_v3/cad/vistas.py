"""Vistas de revisión y para el documento."""
import os, sys, numpy as np, cv2
import piezas as Pz
from ensamble import robot, efector, Cat, Rz, ik_modo1
from malla import part_mesh
from render import render, label, view_matrix
from parametros import *

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
_m = {}


def mesh(p):
    if p.name not in _m:
        f = os.path.join(OUT, 'stl', p.name + '.npz')
        if os.path.exists(f):
            d = np.load(f); _m[p.name] = (d['v'].astype(float), d['f'])
        else:
            _m[p.name] = part_mesh(p, res=0.5 if not p.comprada else 0.35)
    return _m[p.name]


def items(inst, ghost=None, solo=None, clip=None):
    out = []
    for p, R, t, n in inst:
        if solo and not any(s in n for s in solo):
            continue
        v, f = mesh(p)
        w = v @ np.asarray(R).T + t
        col = tuple(int(255 * c) for c in p.color)
        if ghost and not any(g in n for g in ghost):
            col = tuple(int(0.25 * c + 0.75 * 238) for c in col)
        if clip is not None:
            o, nrm = clip
            cen = w[f].mean(1)
            keep = (cen - o) @ nrm <= 0
            f = f[keep]
            if not len(f):
                continue
        out.append((w, f, col))
    return out


def tubo(a, b, r=2.2):
    from geom2d import circle
    from prisma import Part, frame
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a; Ln = np.linalg.norm(d)
    if Ln < 1e-6:
        return None
    z = d / Ln; x = np.cross(z, [0, 0, 1]) if abs(z[2]) < 0.9 else np.cross(z, [1, 0, 0])
    p = Part(f'cable_{len(_m)}', color=(0.85, 0.15, 0.15)); bb = p.body(fr=frame(o=a, x=x, z=z))
    bb.add(circle((0, 0), r), -r * 0.9, Ln + r * 0.9)
    v, f = part_mesh(p, res=0.45)
    return v, f, (215, 40, 40)


def _bucle(a, b, E, L=95.0, n=14):
    """cable libre entre dos agujeros del codo: curva floja hacia adentro del ángulo"""
    u1 = (a - E)[:2]; u2 = (b - E)[:2]
    bis = u1 / np.linalg.norm(u1) + u2 / np.linalg.norm(u2)
    bis = bis / np.linalg.norm(bis) if np.linalg.norm(bis) > 1e-6 else np.array([-u1[1], u1[0]]) / np.linalg.norm(u1)
    m = (a + b) / 2
    t = np.linspace(0, 1, n)[:, None]
    for d in np.linspace(0, 120, 241):
        c = m + np.array([*(d * bis), 0.0])
        pts = (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t ** 2 * b
        if np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)) >= L:
            break
    return list(pts)


def ruta_cable(k, zpos=0.0):
    import proximales as PX
    from piezas import Y_SALIDA_Z, Z_ENC, Y_N20
    R1, R2, RL, RR = Rz(k['th1'] - 90), Rz(k['th2'] - 90), Rz(k['phL'] - 90), Rz(k['phR'] - 90)
    E1 = np.array([*k['E1'], 0.0]); E2 = np.array([*k['E2'], 0.0]); Pp = np.array([*k['P'], 0.0]); B = np.array([D, 0, 0.0])
    out = []
    for lado in ('izq', 'der'):
        if lado == 'izq':
            Rm, o, key, E, Rd, zp0, zd0 = R1, np.zeros(3), 'P2', E1, RL, Z_PROX_I[0], Z_DIST_I[0]
        else:
            Rm, o, key, E, Rd, zp0, zd0 = R2, B, 'P1', E2, RR, Z_PROX_D[0], Z_DIST_D[0]
        Rf, tf = PX.F2I[key]
        pw = lambda y, zf: o + Rm @ (Rf @ np.array([0.0, y, zf]) + tf)       # punto del proximal (coords del archivo)
        dw = lambda y, z: E + Rd @ np.array([0.0, y, z])
        zcp = PX.Z_REB - CANAL_H / 2                                        # mitad del canal (archivo)
        zcd = zd0 + TAPA_T + CANAL_H / 2
        a = pw(PX_Y1, PX.Z_ARRIBA) + np.array([0, 0, 2.0])
        bb = dw(DS_Y0, zd0) - np.array([0, 0, 2.0])
        pts = [pw(PX_Y0, PX.Z_ABAJO) - np.array([0, 0, 45.0]), pw(PX_Y0, PX.Z_ABAJO) - np.array([0, 0, 2.0]), pw(PX_Y0, zcp),
               pw(PX_Y1, zcp), a] + _bucle(a, bb, E)[1:-1] + [bb, dw(DS_Y0, zcd)]
        if lado == 'izq':
            pts += [dw(Y_SALIDA_Z, zcd), dw(Y_SALIDA_Z, Z_ENC - 6.0)]
            rama = [dw(Y_SALIDA_Z, zcd), dw(L2 - 8.0, zcd), dw(L2 - 8.0, 16.0)]
            segs = list(zip(pts[:-1], pts[1:])) + list(zip(rama[:-1], rama[1:]))
        else:
            pts += [dw(IMU_Y - IMU_L / 2, zcd)]
            segs = list(zip(pts[:-1], pts[1:]))
        out += [x for x in (tubo(p, q, 1.8) for p, q in segs) if x is not None]
    return out


def guardar(img, name):
    cv2.imwrite(os.path.join(OUT, 'render', name), img)


def main():
    os.makedirs(os.path.join(OUT, 'render'), exist_ok=True)
    cat = Cat()
    inst, k = robot(75, 210, zpos=0.0, abre=20, contexto=True, cat=cat)
    img, _, _ = render(items(inst), az=-62, el=28, W=2000, H=1500); guardar(img, 'v1_robot.png')
    img, _, _ = render(items(inst), az=-90, el=89.5, W=1600, H=1500); guardar(img, 'v2_planta.png')
    sin_ctx = [x for x in inst if 'servo' not in x[3]]
    for nombre, az, el in (('v3_cables.png', -65, 38), ('v3b_cables_abajo.png', -120, -32)):
        base = items(sin_ctx, ghost=['___'])
        img, sc, ce = render(base, az=az, el=el, W=2000, H=1500)
        cab = ruta_cable(k)
        img2, _, _ = render(cab, az=az, el=el, W=2000, H=1500, scale=sc, center=ce, bg=(255, 0, 255))
        mask = ~((img2[:, :, 0] == 255) & (img2[:, :, 1] == 0) & (img2[:, :, 2] == 255))
        out = img.copy().astype(float)
        out[mask] = 0.25 * out[mask] + 0.75 * img2[mask]
        guardar(out.astype(np.uint8), nombre)
    # codo izquierdo de cerca con el cable
    near = [x for x in inst if any(s_ in x[3] for s_ in ('proximal izq', 'distal izq', 'KFL08_1', 'KFL08_2', 'KFL08_3', 'KFL08_4', 'eje codo izq', 'tapa canal'))]
    near = [x for x in near if np.linalg.norm(np.asarray(x[2])[:2] - k['E1']) < 130 or 'proximal' in x[3] or 'distal' in x[3]]
    E1 = np.array([*k['E1'], 0])
    for nombre, az, el in (('v4_codo_cable.png', -150, 22), ('v4b_codo_cable_abajo.png', -150, -25)):
        base = items(near) + ruta_cable(k)
        img, sc, ce = render(base, az=az, el=el, W=1800, H=1300)
        img, sc, ce = render(base, az=az, el=el, W=1800, H=1300, scale=sc * 2.0, center=(E1 + [0, 0, 30]) @ view_matrix(az, el).T)
        guardar(img, nombre)
    tiles = []
    for zp, nom in ((0.0, 'Eje Z arriba'), (CARRERA_Z, 'Eje Z abajo, garra abierta')):
        ins2, k2 = robot(75, 210, zpos=zp, abre=30 if zp else 5, contexto=False, cat=cat)
        near = [x for x in ins2 if np.linalg.norm(np.asarray(x[2])[:2] - k2['P']) < 60 or x[3] in ('distal izq', 'distal der')]
        img, _, _ = render(items(near), az=-35, el=12, W=1300, H=1700)
        label(img, nom, (30, 60), 1.4); tiles.append(img)
    guardar(np.hstack(tiles), 'v5_efector.png')
    ex = efector(cat, k['P'], k['phL'], 0.0, 15.0, explota=22.0)
    ex += [x for x in inst if x[3] in ('distal izq', 'distal der')]
    img, _, _ = render(items(ex), az=-40, el=10, W=1500, H=2000); guardar(img, 'v6_efector_explosionado.png')
    RL = Rz(k['phL'] - 90); nrm = RL @ np.array([1.0, 0, 0]); o = np.array([*k['P'], 0.0])
    near = [x for x in inst if np.linalg.norm(np.asarray(x[2])[:2] - k['P']) < 60 or x[3] in ('distal izq', 'distal der', 'tapa canal distal izq')]
    img, _, _ = render(items(near, clip=(o, nrm)), az=np.degrees(np.arctan2(nrm[1], nrm[0])), el=8, W=1500, H=2000)
    guardar(img, 'v7_efector_corte.png')
    # torre de cerca: engranajes
    near = [x for x in inst if any(s_ in x[3] for s_ in ('torre', 'engranaje', 'piñón', 'N20', 'husillo', '608'))]
    img, _, _ = render(items(near), az=-120, el=35, W=1500, H=1500); guardar(img, 'v9_torre_engranajes.png')
    ins3, k3 = robot(75, 120 + np.sqrt(L2 ** 2 - (D / 2) ** 2), contexto=True, cat=cat)
    ins3.append((cat('U1', Pz.utillaje), np.eye(3), np.zeros(3), 'utillaje'))
    near = [x for x in ins3 if x[3] in ('proximal izq', 'proximal der', 'utillaje', 'servo izq', 'servo der')]
    img, _, _ = render(items(near), az=-70, el=35, W=1600, H=1200); guardar(img, 'v8_utillaje.png')


if __name__ == '__main__':
    main()
