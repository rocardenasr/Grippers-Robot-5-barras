"""Render por software (algoritmo del pintor con OpenCV) para revisar piezas y ensamble."""
import numpy as np, cv2


def view_matrix(az, el):
    a, e = np.radians(az), np.radians(el)
    # cámara mirando hacia el origen desde (az, el)
    d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])   # hacia la cámara
    up = np.array([0, 0, 1.0])
    r = np.cross(up, d); r /= np.linalg.norm(r)
    u = np.cross(d, r)
    return np.vstack([r, u, d])


def render(items, az=-60, el=28, W=1600, H=1200, margin=0.06, bg=(250, 250, 248), out=None, scale=None, center=None):
    """items: lista de (v, f, color_rgb). Devuelve la imagen BGR."""
    R = view_matrix(az, el)
    allv = np.vstack([it[0] for it in items])
    p = allv @ R.T
    mn, mx = p.min(0), p.max(0)
    if scale is None:
        scale = min(W * (1 - 2 * margin) / (mx[0] - mn[0]), H * (1 - 2 * margin) / (mx[1] - mn[1]))
    if center is None:
        center = (mn + mx) / 2
    light = np.array([0.35, 0.55, 0.75]); light /= np.linalg.norm(light)
    light2 = np.array([-0.6, -0.2, 0.3]); light2 /= np.linalg.norm(light2)
    polys, depth, cols = [], [], []
    for v, f, col in items:
        pv = v @ R.T
        tri = pv[f]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        nn = np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        n = n / nn
        vis = n[:, 2] > -0.05                       # caras hacia la cámara
        tri, n = tri[vis], n[vis]
        sh = 0.32 + 0.55 * np.clip(n @ light, 0, 1) + 0.18 * np.clip(n @ light2, 0, 1)
        c = np.clip(np.outer(sh, np.array(col, dtype=float)), 0, 255)
        xy = np.empty((len(tri), 3, 2))
        xy[..., 0] = (tri[..., 0] - center[0]) * scale + W / 2
        xy[..., 1] = H / 2 - (tri[..., 1] - center[1]) * scale
        polys.append(xy); depth.append(tri[..., 2].mean(1)); cols.append(c)
    polys = np.concatenate(polys); depth = np.concatenate(depth); cols = np.concatenate(cols)
    order = np.argsort(depth)
    img = np.full((H, W, 3), bg[::-1], np.uint8)
    pts = np.round(polys * 4).astype(np.int32)
    for i in order:
        c = cols[i]
        cv2.fillConvexPoly(img, pts[i], (int(c[2]), int(c[1]), int(c[0])), lineType=cv2.LINE_AA, shift=2)
    if out:
        cv2.imwrite(out, img)
    return img, scale, center


def label(img, text, xy, size=0.9, color=(40, 40, 40), thick=2):
    cv2.putText(img, text, xy, cv2.FONT_HERSHEY_SIMPLEX, size, color, thick, cv2.LINE_AA)
