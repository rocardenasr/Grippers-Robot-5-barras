"""Corta cavidades prismáticas (canales, rebajes, agujeros) en un STEP existente SIN rehacer la pieza.

La pieza original (por ejemplo Slave3v4 con su redondeo toroidal) se conserva tal cual: solo se agregan
las caras nuevas de las cavidades y se abren lazos interiores en las caras planas originales donde
empiezan o terminan las cavidades. Las cavidades son prismas a lo largo de z del archivo, anidadas:

    Cavidad(lazo, z_abre, z_fin, padre=None|índice, pasante=False)

- padre=None: la cavidad se abre en la cara original plana que está en z_abre.
- padre=i: se abre en el fondo de la cavidad i (debe quedar estrictamente dentro de ella).
- pasante=True: no tiene fondo; termina en la cara original plana que está en z_fin.
Los lazos (geom2d) deben ir en sentido antihorario visto desde +z.
"""
import re
import numpy as np
from geom2d import orient, loop_points, point_in_loop, loops_intersect
from step_out import StepFile, _f

Z = np.array([0.0, 0.0, 1.0])


class Cavidad:
    def __init__(self, lazo, z_abre, z_fin, padre=None, pasante=False, nombre=''):
        self.lazo = orient(lazo, True)
        self.z_abre, self.z_fin = float(z_abre), float(z_fin)
        self.padre, self.pasante, self.nombre = padre, pasante, nombre


def _p3(p, z):
    return np.array([p[0], p[1], z], float)


class _Constructor:
    def __init__(self, S):
        self.S = S

    def vert(self, p):
        return self.S.e(f"VERTEX_POINT('',#{self.S.pt(p)})")

    def ring(self, lazo, z):
        """aristas del lazo a la altura z (cada segmento de p0 a p1)"""
        S = self.S
        vs = [self.vert(_p3(s[1], z)) for s in lazo]
        es = []
        for i, s in enumerate(lazo):
            va, vb = vs[i], vs[(i + 1) % len(lazo)]
            pa, pb = _p3(s[1], z), _p3(s[2], z)
            if s[0] == 'L':
                d = pb - pa
                vec = S.e(f"VECTOR('',#{S.dr(d)},{_f(np.linalg.norm(d))})")
                cur = S.e(f"LINE('',#{S.pt(pa)},#{vec})")
                es.append(S.e(f"EDGE_CURVE('',#{va},#{vb},#{cur},.T.)"))
            else:
                c, r, ccw = _p3(s[3], z), s[4], s[5]
                ref = pa - c; ref /= np.linalg.norm(ref)
                cur = S.e(f"CIRCLE('',#{S.ax(c, Z, ref)},{_f(r)})")
                es.append(S.e(f"EDGE_CURVE('',#{va},#{vb},#{cur},{'.T.' if ccw else '.F.'})"))
        return vs, es

    def vertical(self, va, vb, p, za, zb):
        S = self.S
        d = np.array([0, 0, zb - za])
        vec = S.e(f"VECTOR('',#{S.dr(d)},{_f(abs(zb - za))})")
        cur = S.e(f"LINE('',#{S.pt(_p3(p, za))},#{vec})")
        return S.e(f"EDGE_CURVE('',#{va},#{vb},#{cur},.T.)")

    def oe(self, e, fw):
        return self.S.e(f"ORIENTED_EDGE('',*,*,#{e},{'.T.' if fw else '.F.'})")

    def loop(self, pares):
        return self.S.e("EDGE_LOOP('',(" + ','.join(f'#{self.oe(e, fw)}' for e, fw in pares) + "))")

    @staticmethod
    def sentido(es, ccw_z):
        """lazo de aristas de un anillo: antihorario respecto a +z (tal cual) u horario (invertido)"""
        return [(e, True) for e in es] if ccw_z else [(e, False) for e in reversed(es)]


def construir(S, cavs):
    """Escribe las entidades de las cavidades en S. Devuelve (caras_nuevas, lazos_en_caras_originales)
    donde lazos_en_caras_originales = [(z_de_la_cara, id_FACE_BOUND), ...]"""
    C = _Constructor(S)
    anillos = []
    for cv in cavs:
        va, ea = C.ring(cv.lazo, cv.z_abre)
        vb, eb = C.ring(cv.lazo, cv.z_fin)
        ev = [C.vertical(va[i], vb[i], s[1], cv.z_abre, cv.z_fin) for i, s in enumerate(cv.lazo)]
        anillos.append((ea, eb, ev))
    caras, abiertos = [], []
    for k, cv in enumerate(cavs):
        ea, eb, ev = anillos[k]
        n = len(cv.lazo)
        baja = cv.z_fin < cv.z_abre            # la cavidad avanza hacia -z
        sgn = 1.0 if baja else -1.0            # normal de las caras 'tapa' (fondo y cara de entrada): +z si baja
        # --- paredes (normal hacia dentro de la cavidad = afuera del material)
        for i, s in enumerate(cv.lazo):
            j = (i + 1) % n
            if baja:
                pares = [(ea[i], True), (ev[j], True), (eb[i], False), (ev[i], False)]
            else:
                pares = [(ev[i], True), (eb[i], True), (ev[j], False), (ea[i], False)]
            b = S.e(f"FACE_OUTER_BOUND('',#{C.loop(pares)},.T.)")
            if s[0] == 'L':
                pa, pb = _p3(s[1], cv.z_abre), _p3(s[2], cv.z_abre)
                t = (pb - pa) / np.linalg.norm(pb - pa)
                nrm = np.array([-t[1], t[0], 0.0])           # izquierda del lazo antihorario = cavidad
                surf = S.e(f"PLANE('',#{S.ax(pa, nrm, t)})")
                caras.append(S.e(f"ADVANCED_FACE('',(#{b}),#{surf},.T.)"))
            else:
                c, r, ccw = _p3(s[3], cv.z_abre), s[4], s[5]
                ref = _p3(s[1], cv.z_abre) - c; ref /= np.linalg.norm(ref)
                surf = S.e(f"CYLINDRICAL_SURFACE('',#{S.ax(c, Z, ref)},{_f(r)})")
                caras.append(S.e(f"ADVANCED_FACE('',(#{b}),#{surf},{'.F.' if ccw else '.T.'})"))
        # --- fondo
        hijos = [i for i, h in enumerate(cavs) if h.padre == k]
        if not cv.pasante:
            bounds = [S.e(f"FACE_OUTER_BOUND('',#{C.loop(C.sentido(eb, baja))},.T.)")]
            for h in hijos:
                bounds.append(S.e(f"FACE_BOUND('',#{C.loop(C.sentido(anillos[h][0], not baja))},.T.)"))
            surf = S.e(f"PLANE('',#{S.ax(_p3((0, 0), cv.z_fin), sgn * Z, np.array([1.0, 0, 0]))})")
            caras.append(S.e("ADVANCED_FACE('',(" + ','.join(f'#{b}' for b in bounds) + f"),#{surf},.T.)"))
        else:
            assert not hijos
            # termina en la cara original de z_fin, cuya normal exterior es -sgn*z: lazo horario respecto a ella
            abiertos.append((cv.z_fin, S.e(f"FACE_BOUND('',#{C.loop(C.sentido(eb, baja))},.T.)")))
        # --- entrada en la cara original (normal exterior sgn*z): lazo horario respecto a ella
        if cv.padre is None:
            abiertos.append((cv.z_abre, S.e(f"FACE_BOUND('',#{C.loop(C.sentido(ea, not baja))},.T.)")))
    return caras, abiertos


def validar(cavs):
    for k, cv in enumerate(cavs):
        if cv.padre is not None:
            pa = cavs[cv.padre]
            assert abs(pa.z_fin - cv.z_abre) < 1e-9, f'{cv.nombre}: no arranca en el fondo de {pa.nombre}'
            assert not loops_intersect(pa.lazo, cv.lazo), f'{cv.nombre} toca el borde de {pa.nombre}'
            assert point_in_loop(loop_points(cv.lazo, 0.1)[0], pa.lazo), f'{cv.nombre} fuera de {pa.nombre}'
        for j, ot in enumerate(cavs):
            if j <= k or ot.padre == k or cv.padre == j:
                continue
            if ot.padre == cv.padre and loops_intersect(cv.lazo, ot.lazo):
                raise ValueError(f'{cv.nombre} y {ot.nombre} se cruzan')


def inyectar(src, dst, cavs, solido, producto=None, descripcion=None):
    """Lee el STEP src, corta las cavidades en el MANIFOLD_SOLID_BREP llamado `solido` y escribe dst."""
    import sys; sys.path.insert(0, '/home/claude/step')
    from leer_step import Model
    validar(cavs)
    txt = open(src, encoding='latin-1').read()
    m = Model(src)
    shell = None; faces = []
    for name, fs in m.bodies():
        if name == solido:
            faces = fs
            t, a = m.e[[k for k, (tt, aa) in m.e.items() if tt == 'MANIFOLD_SOLID_BREP' and f"'{solido}'" in aa][0]]
            shell = int(re.findall(r'#(\d+)', a)[0])
    assert shell, solido
    # caras planas horizontales del sólido por altura
    planas = {}
    for f in faces:
        s, same, loops = m.face(f)
        if s['tipo'] == 'plano' and abs(abs(s['n'][2]) - 1) < 1e-9:
            planas.setdefault(round(float(s['p'][2]), 6), []).append(f)
    nmax = max(int(x) for x in re.findall(r'^#(\d+)\s*=', txt, re.M))
    S = StepFile()
    caras, abiertos = construir(S, cavs)
    off = nmax
    ren = lambda s: re.sub(r'#(\d+)', lambda mm: f'#{int(mm.group(1)) + off}', s)
    nuevas = [ren(l) for l in S.lines]
    caras = [c + off for c in caras]
    # asignar cada lazo abierto a la cara original que lo contiene
    por_cara = {}
    for z, bid in abiertos:
        cands = planas.get(round(z, 6), [])
        if len(cands) != 1:
            raise ValueError(f'cara en z={z}: {len(cands)} candidatas {cands}')
        por_cara.setdefault(cands[0], []).append(bid + off)
    for f, bids in por_cara.items():
        if not bids:
            continue
        pat = re.compile(rf"(#{f}\s*=\s*ADVANCED_FACE\s*\(\s*'[^']*'\s*,\s*\()([^)]*)(\))", re.S)
        mm = pat.search(txt); assert mm, f
        txt = txt[:mm.start(2)] + mm.group(2) + ',' + ','.join(f'#{b}' for b in bids) + txt[mm.end(2):]
    pat = re.compile(rf"(#{shell}\s*=\s*CLOSED_SHELL\s*\(\s*'[^']*'\s*,\s*\()([^)]*)(\))", re.S)
    mm = pat.search(txt); assert mm
    txt = txt[:mm.start(2)] + mm.group(2) + ',' + ','.join(f'#{c}' for c in caras) + txt[mm.end(2):]
    # agregar entidades nuevas antes del ENDSEC de DATA
    i = txt.rfind('ENDSEC;')
    txt = txt[:i] + '\n'.join(nuevas) + '\n' + txt[i:]
    if producto:
        txt = re.sub(r"PRODUCT\('[^']*','[^']*'", f"PRODUCT('{producto}','{descripcion or producto}'", txt, count=1)
        txt = re.sub(r"FILE_NAME\(\s*(/\*[^*]*\*/)?\s*'[^']*'", f"FILE_NAME('{producto}.step'", txt, count=1)
    open(dst, 'w', encoding='latin-1').write(txt)
    return len(caras)


def volumen_cavidades(cavs):
    from prisma import _area
    v = 0.0
    for k, cv in enumerate(cavs):
        v += _area(cv.lazo) * abs(cv.z_fin - cv.z_abre)
    return v / 1000.0
