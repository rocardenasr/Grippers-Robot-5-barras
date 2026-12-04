"""Ensamble del robot y del efector en una pose dada (modo 1)."""
import numpy as np
import piezas as Pz
import comprados as C
import proximales as PX
from parametros import *


def Rz(a):
    a = np.radians(a); c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def Ry(a):
    a = np.radians(a); c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


RX180 = np.diag([1.0, -1.0, -1.0])
R_LADO = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])     # columnas: x->x, y->-z... (ver brazos)
R_BRAZO = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.0]])    # local x->x, y->-z, z->y
R_DEDO = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])     # local x->x, y->z, z->-y
R_SERVO = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])    # local x->x, y->z, z->-y


def ik_modo1(px, py):
    Pp = np.array([px, py]); A = np.zeros(2); B = np.array([D, 0.])

    def el(b, s):
        d = np.linalg.norm(Pp - b); a = (L1 ** 2 - L2 ** 2 + d ** 2) / (2 * d); h = np.sqrt(L1 ** 2 - a ** 2)
        u = (Pp - b) / d; n = np.array([-u[1], u[0]]); return b + a * u + s * h * n
    E1, E2 = el(A, 1), el(B, -1)
    ang = lambda v: np.degrees(np.arctan2(v[1], v[0]))
    return dict(P=Pp, E1=E1, E2=E2, th1=ang(E1 - A), th2=ang(E2 - B), phL=ang(Pp - E1), phR=ang(Pp - E2))


class Cat:
    """catálogo de piezas (cada una se construye una sola vez)"""
    def __init__(self):
        self.p = {}

    def __call__(self, key, fn, *a):
        if key not in self.p:
            self.p[key] = fn(*a)
        return self.p[key]


def efector(cat, P3, phL, zpos=0.0, abre=20.0, explota=0.0):
    """instancias del efector. P3 = (x, y) del efector; phL ángulo del distal izquierdo [°].
    explota > 0 separa las piezas en z para la vista explosionada"""
    Rl = Rz(phL - 90)
    t = lambda x, y, z: np.array([P3[0], P3[1], 0]) + Rl @ np.array([x, y, z])
    e = explota
    out = []
    out.append((cat('collar', Pz.collar_manga), Rl, t(0, 0, -2.0 * e), 'collar'))
    zb = Z_DIST_D[1] - 2 * R6805['B'] - 1.0
    for k, z in enumerate((zb, zb + R6805['B'] + 1.0)):
        out.append((cat('6805', C.anillo, 'X_6805_2RS', 'Rodamiento 6805-2RS 25x37x7', 12.5, 18.5, 7.0), Rl, t(0, 0, z - (1.5 - k) * e), f'6805_{k + 1}'))
    out.append((cat('torre', Pz.torre_z), Rl, t(0, 0, 1.5 * e), 'torre'))
    out.append((cat('608', C.anillo, 'X_608_2RS', 'Rodamiento 608-2RS', 4.0, 11.0, 7.0), Rl, t(0, 0, Pz.Z_PLACA - 7 + 2.2 * e), '608'))
    out.append((cat('collar8', C.anillo, 'X_anillo_bloqueo_8', 'Anillo de bloqueo 8 mm', 4.0, 7.0, 6.0), Rl, t(0, 0, Pz.Z_CAV - 7.0 + 1.8 * e), 'anillo bloqueo'))
    zr = Pz.ZC_ARRIBA - zpos
    LA = 107.0
    out.append((cat('ariete', C.tubo_cuadrado, LA), Rl, t(0, 0, zr + 8.0 - LA - 0.5 * e), 'ariete'))
    out.append((cat('tapa_ariete', Pz.tapa_ariete), Rl, t(0, 0, zr + 0.8 * e), 'tapa ariete'))
    out.append((cat('tuercaT8', C.tuerca_t8), Rl, t(0, 0, zr + 12.0 + 1.0 * e), 'tuerca T8'))
    ztop = Pz.Z_PLACA + 16.5
    out.append((cat('husillo', C.anillo, 'X_husillo_T8_100', 'Husillo T8 (avance 8 mm), 100 mm', 0.0, 4.0, 100.0), Rl, t(0, 0, ztop - 100 + 3.0 * e), 'husillo'))
    out.append((cat('Z4', Pz.engranaje_husillo), Rl, t(0, 0, Pz.Z_PLACA + 3.4 * e), 'engranaje husillo'))
    out.append((cat('Z5', Pz.pinon_n20), Rl, t(0, Pz.Y_N20, Pz.Z_PLACA + 3.4 * e), 'piñón N20'))
    out.append((cat('n20', C.n20), Rl, t(0, Pz.Y_N20, Pz.Z_N20 + 1.5 * e), 'N20'))
    # garra: la brida abraza el extremo inferior del ariete
    zg = zr + 8.0 - LA - 5.0 - 2.5 * e
    G = lambda x, y, z: t(x, y, z + zg)
    out.append((cat('brida', Pz.brida_garra), Rl, G(0, 0, 0.3 * e), 'brida garra'))
    out.append((cat('base', Pz.base_garra), Rl, G(0, 0, 0), 'base garra'))
    out.append((cat('mg90s', C.mg90s), Rl @ R_SERVO, G(Pz.GX, 18.0, Pz.GZ), 'MG90S'))
    for lado, sx, sg in (('A', Pz.GX, -1), ('B', -Pz.GX, 1)):
        Rr = Ry(sg * abre)
        piv = np.array([sx, 0, Pz.GZ])
        Rb = Rl @ Rr @ R_BRAZO
        pb = piv + Rr @ (np.array([sx, Pz.GY0, Pz.GZ]) - piv)
        out.append((cat(f'brazo{lado}', Pz.brazo_dedo, lado), Rb, G(*pb), f'brazo {lado}'))
        Rd = R_DEDO if lado == 'B' else Rz(180) @ R_DEDO
        td = np.array([0, 7.0, -38.5]) if lado == 'B' else Rz(180) @ np.array([0, 7.0, -38.5])
        pd = piv + Rr @ (td - piv)
        out.append((cat('dedo', Pz.dedo_finray), Rl @ Rr @ Rd, G(*(pd - np.array([0, 0, 0.6 * e]))), f'dedo {lado}'))
    return out


def robot(px=75.0, py=210.0, zpos=0.0, abre=20.0, contexto=True, cat=None):
    cat = cat or Cat()
    k = ik_modo1(px, py)
    out = []
    R1, R2, RL, RR = Rz(k['th1'] - 90), Rz(k['th2'] - 90), Rz(k['phL'] - 90), Rz(k['phR'] - 90)
    E1 = np.array([*k['E1'], 0.0]); E2 = np.array([*k['E2'], 0.0])
    B = np.array([D, 0, 0.0])
    # proximales: sus archivos (coordenadas propias) llevados a la posición de montaje
    for key, fn, Rm, o, nom in (('P2', PX.proximal_izquierdo, R1, np.zeros(3), 'izq'), ('P1', PX.proximal_derecho, R2, B, 'der')):
        Rf, tf = PX.F2I[key]
        out.append((cat(key, fn), Rm @ Rf, o + Rm @ tf, f'proximal {nom}'))
        out.append((cat('P3', PX.tapa_proximal), Rm @ Rf, o + Rm @ tf, f'tapa canal proximal {nom}'))
    out += [(cat('D2', Pz.distal_izquierdo), RL, E1, 'distal izq'),
            (cat('D3', Pz.tapa_distal_izquierda), RL, E1, 'tapa canal distal izq'),
            (cat('D1', Pz.distal_derecho), RR, E2, 'distal der'),
            (cat('D4', Pz.tapa_distal_derecha), RR, E2, 'tapa canal distal der')]
    kfl = cat('kfl', C.kfl08)
    za, zd = Z_PROX_I[0], Z_DIST_I[0]
    zpd, zdd = Z_PROX_D[0], Z_DIST_D[0]
    for i, (Rk, c, zw) in enumerate([(R1, E1, za + KFL_PROF), (RL, E1, zd + KFL_PROF), (R2, E2, zpd + KFL_PROF), (RR, E2, zdd + KFL_PROF)]):
        out.append((kfl, Rk @ RX180, c + np.array([0, 0, zw]), f'KFL08_{2 * i + 1}'))
        out.append((kfl, Rk, c + np.array([0, 0, zw + KFL_WEB]), f'KFL08_{2 * i + 2}'))
    out.append((cat('eje8i', C.anillo, 'X_eje_codo_8_izq', 'Eje macizo 8 mm, codo izquierdo', 0.0, 4.0, 52.0),
                RL, E1 + np.array([0, 0, za - 6.0]), 'eje codo izq'))
    out.append((cat('eje8d', C.anillo, 'X_eje_codo_8_der', 'Eje macizo 8 mm, codo derecho', 0.0, 4.0, 52.0),
                RR, E2 + np.array([0, 0, zpd - 6.0]), 'eje codo der'))
    out.append((cat('imu', C.imu), RR, E2 + RR @ np.array([0, IMU_Y, Z_DIST_D[0] + TAPA_T]), 'IMU BNO055'))
    out += efector(cat, k['P'], k['phL'], zpos, abre)
    if contexto:
        mot = cat('motor', lambda: _motor())
        out.append((mot, R1, np.zeros(3), 'servo izq'))
        out.append((mot, R2, B, 'servo der'))
    return out, k


def _motor():
    from prisma import Part
    from geom2d import rrect, circle
    p = Part('X_servo_iHSV57', 'Servomotor iHSV57 (referencia) con acople', color=(0.2, 0.2, 0.22), comprada=True)
    b = p.body()
    b.add(rrect(0, 0, 57, 57, 3), -150.0, -18.0, 'motor')
    b.add(circle((0, 0), 19.05), -18.0, -16.5, 'piloto')
    b2 = p.body('acople')
    b2.add(circle((0, 0), 12.5), -14.0, -6.0, 'acople')
    for x, y in ((12, 0), (-12, 0), (0, 12), (0, -12)):
        b2.add(circle((x, y), 2.5), -6.0, 0.0, 'separador')
    return p
