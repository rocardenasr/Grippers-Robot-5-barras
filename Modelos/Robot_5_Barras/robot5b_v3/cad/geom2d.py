"""Geometría 2D exacta (líneas y arcos) para perfiles de piezas prismáticas.
Un lazo es una lista de segmentos encadenados; ('L', p0, p1) o ('A', p0, p1, c, r, ccw)."""
import numpy as np

EPS = 1e-9


def P(x, y):
    return np.array([float(x), float(y)])


def L(p0, p1):
    return ('L', np.asarray(p0, float), np.asarray(p1, float))


def A(p0, p1, c, r, ccw):
    return ('A', np.asarray(p0, float), np.asarray(p1, float), np.asarray(c, float), float(r), bool(ccw))


def arc_from_angles(c, r, a0, a1, ccw=True):
    c = np.asarray(c, float)
    return A(c + r * np.array([np.cos(a0), np.sin(a0)]), c + r * np.array([np.cos(a1), np.sin(a1)]), c, r, ccw)


def arc_sweep(s):
    """ángulo barrido (positivo) del arco en su sentido"""
    _, p0, p1, c, r, ccw = s
    a0 = np.arctan2(*(p0 - c)[::-1]); a1 = np.arctan2(*(p1 - c)[::-1])
    d = (a1 - a0) % (2 * np.pi) if ccw else (a0 - a1) % (2 * np.pi)
    if d < 1e-9:
        d = 2 * np.pi
    return d


def seg_points(s, tol=0.05):
    """puntos del segmento sin el último"""
    if s[0] == 'L':
        return [s[1]]
    _, p0, p1, c, r, ccw = s
    sw = arc_sweep(s)
    a0 = np.arctan2(*(p0 - c)[::-1])
    n = max(3, int(np.ceil(sw / (2 * np.arccos(max(1 - tol / r, -1)) + 1e-12))))
    n = min(n, 720)
    ang = a0 + (np.arange(n) / n) * sw * (1 if ccw else -1)
    return [c + r * np.array([np.cos(a), np.sin(a)]) for a in ang]


def loop_points(loop, tol=0.05):
    pts = []
    for s in loop:
        pts += seg_points(s, tol)
    return np.array(pts)


def signed_area(loop):
    p = loop_points(loop, 0.01)
    x, y = p[:, 0], p[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def reverse(loop):
    out = []
    for s in loop[::-1]:
        if s[0] == 'L':
            out.append(L(s[2], s[1]))
        else:
            out.append(A(s[2], s[1], s[3], s[4], not s[5]))
    return out


def orient(loop, ccw=True):
    a = signed_area(loop)
    return loop if (a > 0) == ccw else reverse(loop)


def check_closed(loop, tol=1e-6):
    for i, s in enumerate(loop):
        n = loop[(i + 1) % len(loop)]
        if np.linalg.norm(s[2] - n[1]) > tol:
            raise ValueError(f'lazo abierto en el segmento {i}: {s[2]} -> {n[1]}')
        if s[0] == 'A':
            for q in (s[1], s[2]):
                if abs(np.linalg.norm(q - s[3]) - s[4]) > 1e-5:
                    raise ValueError(f'punto fuera del arco en el segmento {i}: {abs(np.linalg.norm(q - s[3]) - s[4])}')
    return True


def xform(loop, ang=0.0, t=(0, 0), mirror_x=False):
    c, s_ = np.cos(ang), np.sin(ang)
    R = np.array([[c, -s_], [s_, c]])
    t = np.asarray(t, float)

    def f(p):
        p = np.array(p, float)
        if mirror_x:
            p = p * np.array([-1, 1])
        return R @ p + t
    out = []
    for s in loop:
        if s[0] == 'L':
            out.append(L(f(s[1]), f(s[2])))
        else:
            out.append(A(f(s[1]), f(s[2]), f(s[3]), s[4], s[5] != mirror_x))
    if mirror_x:
        out = reverse(out)
        out = [x for x in out]
    return out


# ---------------- constructores ----------------
def circle(c, r):
    c = np.asarray(c, float)
    return [arc_from_angles(c, r, 0, np.pi), arc_from_angles(c, r, np.pi, 2 * np.pi)]


def polygon(pts):
    pts = [np.asarray(p, float) for p in pts]
    return [L(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]


def rrect(cx, cy, w, h, r=0.0, ang=0.0):
    """rectángulo centrado con esquinas redondeadas, en sentido antihorario"""
    if r <= 1e-9:
        pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        return xform(polygon(pts), ang, (cx, cy))
    hw, hh = w / 2, h / 2
    lp = []
    corners = [(hw - r, -hh + r, -np.pi / 2, 0), (hw - r, hh - r, 0, np.pi / 2),
               (-hw + r, hh - r, np.pi / 2, np.pi), (-hw + r, -hh + r, np.pi, 1.5 * np.pi)]
    arcs = [arc_from_angles((x, y), r, a0, a1) for x, y, a0, a1 in corners]
    for i, a in enumerate(arcs):
        lp.append(a)
        nxt = arcs[(i + 1) % 4]
        if np.linalg.norm(a[2] - nxt[1]) > 1e-9:
            lp.append(L(a[2], nxt[1]))
    return xform(lp, ang, (cx, cy))


def slot(p0, p1, r):
    """estadio entre dos centros"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0; ln = np.linalg.norm(d); u = d / ln; n = np.array([-u[1], u[0]])
    a = np.arctan2(u[1], u[0])
    return [L(p0 - r * n, p1 - r * n), arc_from_angles(p1, r, a - np.pi / 2, a + np.pi / 2),
            L(p1 + r * n, p0 + r * n), arc_from_angles(p0, r, a + np.pi / 2, a + 1.5 * np.pi)]


def stepped_strip(steps, x0=0.0, ang=0.0, t=(0, 0)):
    """perfil simétrico respecto a x=x0 formado por tramos (y0, y1, semiancho) consecutivos.
    Útil para canales, rebajes de tapa y bolsillos alineados con el eje del eslabón."""
    steps = sorted(steps)
    for a, b in zip(steps[:-1], steps[1:]):
        if abs(a[1] - b[0]) > 1e-9:
            raise ValueError(f'tramos no contiguos: {a} {b}')
    right = []
    for y0, y1, hw in steps:
        right += [(x0 + hw, y0), (x0 + hw, y1)]
    left = [(2 * x0 - x, y) for x, y in right[::-1]]
    pts = right + left
    # quitar puntos colineales repetidos
    clean = []
    for p in pts:
        if not clean or np.linalg.norm(np.subtract(p, clean[-1])) > 1e-9:
            clean.append(p)
    if np.linalg.norm(np.subtract(clean[0], clean[-1])) < 1e-9:
        clean.pop()
    out = []
    for p in clean:
        out.append(p)
        if len(out) >= 3:
            a, b, c = map(np.array, out[-3:])
            if abs((b - a)[0] * (c - b)[1] - (b - a)[1] * (c - b)[0]) < 1e-9:
                out.pop(-2)
    return xform(polygon(out), ang, t)


# ---------------- intersecciones ----------------
def circle_through(p1, p2, p3):
    ax, ay = p1; bx, by = p2; cx, cy = p3
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    c = np.array([ux, uy]); return c, np.linalg.norm(np.array(p1) - c)


def circle_circle(c1, r1, c2, r2):
    c1, c2 = np.asarray(c1, float), np.asarray(c2, float)
    d = np.linalg.norm(c2 - c1)
    a = (r1 ** 2 - r2 ** 2 + d ** 2) / (2 * d)
    h = np.sqrt(max(r1 ** 2 - a ** 2, 0))
    u = (c2 - c1) / d; n = np.array([-u[1], u[0]])
    m = c1 + a * u
    return m + h * n, m - h * n


def line_circle(p, d, c, r):
    """intersecciones de la recta p + t d con el círculo"""
    p, d, c = map(lambda v: np.asarray(v, float), (p, d, c))
    d = d / np.linalg.norm(d)
    f = p - c
    b = np.dot(f, d); cc = np.dot(f, f) - r * r
    disc = b * b - cc
    if disc < 0:
        return []
    s = np.sqrt(disc)
    return [p + (-b - s) * d, p + (-b + s) * d]


def arc_between(c, r, p0, p1, ccw):
    return A(p0, p1, c, r, ccw)


def two_circle_outline(c1, r1, c2, r2, flank_l, flank_r):
    """contorno 'hueso' con dos extremos circulares y flancos en arco.
    flank_* = (centro, radio) del arco del flanco (cóncavo o convexo). Devuelve lazo antihorario.
    Los flancos cortan cada extremo en el punto más cercano al otro extremo."""
    def cut(cc, rr, fc, fr, toward):
        a, b = circle_circle(cc, rr, fc, fr)
        return a if np.dot(a - cc, toward) > np.dot(b - cc, toward) else b
    c1, c2 = np.asarray(c1, float), np.asarray(c2, float)
    u = (c2 - c1) / np.linalg.norm(c2 - c1)
    fl_c, fl_r = flank_l; fr_c, fr_r = flank_r
    # puntos (lado derecho = -n, izquierdo = +n respecto a u)
    r1a = cut(c1, r1, fr_c, fr_r, u); r2a = cut(c2, r2, fr_c, fr_r, -u)
    l1a = cut(c1, r1, fl_c, fl_r, u); l2a = cut(c2, r2, fl_c, fl_r, -u)
    n = np.array([-u[1], u[0]])
    def side_ok(p, s):
        return np.dot(p - c1, n) * s > 0
    if not side_ok(r1a, -1):
        raise ValueError('flanco derecho mal definido')

    def flank_arc(p0, p1, fc, fr):
        # arco corto entre p0 y p1
        a0 = np.arctan2(*(p0 - fc)[::-1]); a1 = np.arctan2(*(p1 - fc)[::-1])
        ccw = ((a1 - a0) % (2 * np.pi)) < np.pi
        return A(p0, p1, fc, fr, ccw)
    loop = [A(l1a, r1a, c1, r1, True),            # extremo 1 por atrás (antihorario)
            flank_arc(r1a, r2a, fr_c, fr_r),
            A(r2a, l2a, c2, r2, True),            # extremo 2 por delante
            flank_arc(l2a, l1a, fl_c, fl_r)]
    check_closed(loop)
    return loop


def teardrop(c_big, r_big, c_small, r_small):
    """contorno de lágrima: dos círculos unidos por tangentes exteriores"""
    c1, c2 = np.asarray(c_big, float), np.asarray(c_small, float)
    d = np.linalg.norm(c2 - c1); u = (c2 - c1) / d; n = np.array([-u[1], u[0]])
    cosb = (r_big - r_small) / d; sinb = np.sqrt(1 - cosb ** 2)
    dir_l = cosb * u + sinb * n; dir_r = cosb * u - sinb * n
    t1l, t2l = c1 + r_big * dir_l, c2 + r_small * dir_l
    t1r, t2r = c1 + r_big * dir_r, c2 + r_small * dir_r
    loop = [A(t1l, t1r, c1, r_big, True), L(t1r, t2r), A(t2r, t2l, c2, r_small, True), L(t2l, t1l)]
    check_closed(loop)
    return loop


def circle_rect_union(cc, R, x0, x1, y0, y1, rc=0.0):
    """unión de un círculo (centro cc, radio R) con un rectángulo [x0,x1]x[y0,y1] alineado
    que lo corta por sus lados verticales; el rectángulo sobresale por abajo (y0 < cc_y - R) o arriba."""
    cc = np.asarray(cc, float)
    below = y0 < cc[1] - R + 1e-9
    xs = [x0, x1]
    hits = []
    for x in xs:
        dy = np.sqrt(R ** 2 - (x - cc[0]) ** 2)
        hits.append(cc[1] - dy if below else cc[1] + dy)
    if below:
        pR, pL = P(x1, hits[1]), P(x0, hits[0])
        loop = [A(pR, pL, cc, R, True)]
        # bajar por la izquierda, fondo, subir por la derecha
        if rc > 0:
            loop += [L(pL, P(x0, y0 + rc)), arc_from_angles((x0 + rc, y0 + rc), rc, np.pi, 1.5 * np.pi),
                     L(P(x0 + rc, y0), P(x1 - rc, y0)), arc_from_angles((x1 - rc, y0 + rc), rc, 1.5 * np.pi, 2 * np.pi),
                     L(P(x1, y0 + rc), pR)]
        else:
            loop += [L(pL, P(x0, y0)), L(P(x0, y0), P(x1, y0)), L(P(x1, y0), pR)]
    else:
        pL, pR = P(x0, hits[0]), P(x1, hits[1])
        loop = [A(pL, pR, cc, R, True)]
        if rc > 0:
            loop += [L(pR, P(x1, y1 - rc)), arc_from_angles((x1 - rc, y1 - rc), rc, 0, np.pi / 2),
                     L(P(x1 - rc, y1), P(x0 + rc, y1)), arc_from_angles((x0 + rc, y1 - rc), rc, np.pi / 2, np.pi),
                     L(P(x0, y1 - rc), pL)]
        else:
            loop += [L(pR, P(x1, y1)), L(P(x1, y1), P(x0, y1)), L(P(x0, y1), pL)]
    check_closed(loop)
    return orient(loop, True)


# ---------------- pruebas geométricas (sobre polilíneas) ----------------
def point_in_loop(p, loop):
    from matplotlib.path import Path
    return Path(loop_points(loop, 0.02)).contains_point(p)


def loops_intersect(a, b, tol=1e-7):
    """True si los contornos (polilíneas cerradas) se tocan o cruzan"""
    pa = loop_points(a, 0.02); pb = loop_points(b, 0.02)
    A0, A1 = pa, np.roll(pa, -1, 0); B0, B1 = pb, np.roll(pb, -1, 0)
    # descarte rápido por cajas
    amin, amax = pa.min(0), pa.max(0); bmin, bmax = pb.min(0), pb.max(0)
    if np.any(amax < bmin - tol) or np.any(bmax < amin - tol):
        return False
    def cross(o, p, q):
        return (p[..., 0] - o[..., 0]) * (q[..., 1] - o[..., 1]) - (p[..., 1] - o[..., 1]) * (q[..., 0] - o[..., 0])
    for i in range(0, len(A0), 400):
        a0 = A0[i:i + 400, None, :]; a1 = A1[i:i + 400, None, :]
        b0 = B0[None, :, :]; b1 = B1[None, :, :]
        d1 = cross(b0, b1, a0); d2 = cross(b0, b1, a1); d3 = cross(a0, a1, b0); d4 = cross(a0, a1, b1)
        proper = (d1 * d2 < -tol) & (d3 * d4 < -tol)
        if proper.any():
            return True
        # contacto: un extremo sobre el otro segmento
        def on_seg(o, p, q, d):
            return (np.abs(d) <= tol) & (np.minimum(o[..., 0], p[..., 0]) - tol <= q[..., 0]) & (q[..., 0] <= np.maximum(o[..., 0], p[..., 0]) + tol) & \
                   (np.minimum(o[..., 1], p[..., 1]) - tol <= q[..., 1]) & (q[..., 1] <= np.maximum(o[..., 1], p[..., 1]) + tol)
        bb0 = np.broadcast_to(b0, d1.shape + (2,)); bb1 = np.broadcast_to(b1, d1.shape + (2,))
        aa0 = np.broadcast_to(a0, d1.shape + (2,)); aa1 = np.broadcast_to(a1, d1.shape + (2,))
        if (on_seg(bb0, bb1, aa0, d1) | on_seg(bb0, bb1, aa1, d2) | on_seg(aa0, aa1, bb0, d3) | on_seg(aa0, aa1, bb1, d4)).any():
            return True
    return False


def loop_inside(inner, outer):
    from matplotlib.path import Path
    po = Path(loop_points(outer, 0.02))
    return bool(np.all(po.contains_points(loop_points(inner, 0.05))))
