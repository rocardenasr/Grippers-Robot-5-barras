"""Definición de todas las piezas. Marco local de los eslabones: eje de la articulación en el origen,
eslabón a lo largo de +y. Alturas z globales (0 = cara de los acoples)."""
import numpy as np
from geom2d import (P, L, A, circle, polygon, rrect, slot, stepped_strip, circle_through, circle_circle,
                    two_circle_outline, teardrop, circle_rect_union, xform, check_closed, arc_from_angles)
from prisma import Part, Body, frame
from parametros import *

AZUL = (0.30, 0.47, 0.72)
GRIS = (0.62, 0.64, 0.68)
NARANJA = (0.93, 0.55, 0.16)
NEGRO = (0.13, 0.13, 0.15)
METAL = (0.72, 0.73, 0.76)
BRONCE = (0.76, 0.62, 0.30)
VERDE = (0.15, 0.50, 0.30)


# ============================================================ contornos
def contorno_proximal():
    """contorno exacto de Slave1v3 / Slave3v4"""
    fc = np.array([259.1667, 50.1389]); fr = np.linalg.norm(P(25, L1) - fc)
    a, b = circle_circle((0, 0), CUBO_R, fc, fr)
    pr = a if a[1] > 0 and a[1] < 30 else b
    pl = pr * np.array([-1, 1]); fcl = fc * np.array([-1, 1])
    loop = [A(pl, pr, (0, 0), CUBO_R, True),
            A(pr, P(25, L1), fc, fr, False),
            A(P(25, L1), P(-25, L1), (0, L1), 25.0, True),
            A(P(-25, L1), pl, fcl, fr, False)]
    check_closed(loop)
    return loop


def contorno_distal(r1, r2, cintura, ang2):
    """codo R r1 en (0,0), efector R r2 en (0,L2); flancos cóncavos por (r1,0), (cintura) y el
    punto de r2 a ang2 grados"""
    p1 = P(r1, 0); p3 = P(r2 * np.cos(np.radians(ang2)), L2 + r2 * np.sin(np.radians(ang2)))
    c, r = circle_through(p1, cintura, p3)
    cl = c * np.array([-1, 1])
    m = lambda p: p * np.array([-1, 1])
    loop = [A(m(p1), p1, (0, 0), r1, True),
            A(p1, p3, c, r, False),
            A(p3, m(p3), (0, L2), r2, True),
            A(m(p3), m(p1), cl, r, False)]
    check_closed(loop)
    return loop


def kfl_rombo(cy=0.0):
    """bolsillo de la brida KFL08 (copiado de sus piezas), centrado en (0, cy), a lo largo de y"""
    yl = KFL_LOBULO
    q = lambda x, y: P(x, cy + y)
    loop = [A(q(5.4544, 20.5), q(-5.4544, 20.5), q(0, yl), 6.0, True),
            L(q(-5.4544, 20.5), q(-12.2723, 5.625)),
            A(q(-12.2723, 5.625), q(-12.2723, -5.625), q(0, 0), 13.5, True),
            L(q(-12.2723, -5.625), q(-5.4544, -20.5)),
            A(q(-5.4544, -20.5), q(5.4544, -20.5), q(0, -yl), 6.0, True),
            L(q(5.4544, -20.5), q(12.2723, -5.625)),
            A(q(12.2723, -5.625), q(12.2723, 5.625), q(0, 0), 13.5, True),
            L(q(12.2723, 5.625), q(5.4544, 20.5))]
    # ajustar puntos exactamente sobre los arcos
    fixed = []
    for s in loop:
        if s[0] == 'A':
            c, r = s[3], s[4]
            p0 = c + r * (s[1] - c) / np.linalg.norm(s[1] - c); p1 = c + r * (s[2] - c) / np.linalg.norm(s[2] - c)
            fixed.append(A(p0, p1, c, r, s[5]))
        else:
            fixed.append(s)
    for i, s in enumerate(fixed):
        if s[0] == 'L':
            fixed[i] = L(fixed[i - 1][2], fixed[(i + 1) % len(fixed)][1])
    check_closed(fixed)
    return fixed


def kfl_alojamiento(b, cy, z0, z1, web_r):
    """bolsillos desde ambas caras y alma de 3 mm con agujeros (igual que sus piezas)"""
    zm0 = z0 + KFL_PROF; zm1 = zm0 + KFL_WEB
    b.cut(kfl_rombo(cy), z0, zm0, 'kfl inferior')
    b.cut(kfl_rombo(cy), zm1, z1, 'kfl superior')
    b.cut(circle((0, cy), web_r), zm0, zm1, 'kfl centro')
    for s in (-1, 1):
        b.cut(circle((0, cy + s * KFL_LOBULO), KFL_AG_M5), zm0, zm1, 'kfl M5')


def cubo_interfaz(b, ztop, zbot, caja, nombre):
    """4 agujeros M4 pasantes con caja desde arriba, agujero central y agujero del utillaje"""
    r_cb, prof = caja
    for x, y in ((CUBO_PCD_R, 0), (-CUBO_PCD_R, 0), (0, CUBO_PCD_R), (0, -CUBO_PCD_R)):
        b.cut(circle((x, y), AG_M4), zbot, ztop - prof, f'{nombre} M4')
        b.cut(circle((x, y), r_cb), ztop - prof, ztop, f'{nombre} caja M4')
    b.cut(circle((0, 0), CENTRO[0]), ztop - CENTRO[1], ztop, 'centro')
    b.cut(circle((0, UTIL_Y), UTIL[0]), ztop - UTIL[1], ztop, 'utillaje')


# --------------------------------------------- distales (contorno de Slave2v3 con el extremo del efector agrandado)
FLANCO_C = np.array([830.3659, 135.0203])                 # flancos de Slave2v3 (R 816.606)
FLANCO_R = float(np.linalg.norm(np.array([25.0, 0.0]) - FLANCO_C))
R_EMPALME = 8.0                                                    # redondeo entre flanco y extremo nuevo


def contorno_distal_v3(r_ext):
    """codo R25 y flancos R816.6 exactos de Slave2v3; extremo del efector R r_ext con redondeo R8"""
    E = np.array([0.0, L2]); F = FLANCO_C
    c1, c2 = circle_circle(E, r_ext + R_EMPALME, F, FLANCO_R - R_EMPALME)
    cf = c1 if c1[1] < c2[1] else c2                    # centro del redondeo (lado del codo)
    t1 = F + FLANCO_R * (cf - F) / np.linalg.norm(cf - F)   # tangente en el flanco
    t2 = E + r_ext * (cf - E) / np.linalg.norm(cf - E)      # tangente en el extremo
    m = lambda p: p * np.array([-1, 1])
    loop = [A(P(-25, 0), P(25, 0), (0, 0), 25.0, True),
            A(P(25, 0), t1, F, FLANCO_R, False),
            A(t1, t2, cf, R_EMPALME, False),
            A(t2, m(t2), E, r_ext, True),
            A(m(t2), m(t1), m(cf), R_EMPALME, False),
            A(m(t1), P(-25, 0), m(F), FLANCO_R, False)]
    check_closed(loop)
    return loop


def keyhole():
    """agujero cuadrado del ariete + ranura del cable de la garra (hacia el codo)"""
    a = ARIETE / 2 + H_CUAD / 2
    rx, rd = RANURA
    return [(L2 - a - rd, L2 - a, rx), (L2 - a, L2 + a, a)]


# alturas del canal (desde la cara de abajo del distal)
def _z_canal(z0):
    zt = z0 + TAPA_T
    return zt, zt + CANAL_H


Y_REB0 = DS_Y0 - 7.0            # 30: empieza el rebaje de la tapa (6 mm del bolsillo del KFL)
Y_CAN0 = DS_Y0 - 3.5            # 33.5: empieza el canal
YI0, YI1 = IMU_Y - IMU_L / 2, IMU_Y + IMU_L / 2      # 141.25 .. 154.75
M2_DD = [(5.25, 50.0), (-5.25, 85.0), (5.25, 120.0), (0.0, YI1 + 2.25)]
M2_DI = [(5.25, 45.0), (-5.25, 75.0), (5.25, 105.0), (-5.25, 138.0)]   # lejos del efector: el distal derecho pasa 1 mm por debajo
Y_TAPA_I = 164.0                # fin de la tapa del distal izquierdo
Y_SALIDA_Z = L2 - ENG_C - 12.0  # 144: subida del cable del N20 (bajo la aleta de la torre)


def rebaje_der(c=0.0):
    return stepped_strip([(Y_REB0 + c, YI0, TAPA_A_D - c), (YI0, YI1, IMU_W / 2 - c), (YI1, YI1 + 3.5 - c, 4.0 - c)])


def distal_derecho():
    p = Part('D1_distal_derecho', 'Distal derecho: Slave2v3 con 2 rodamientos 6805, canal e IMU BNO055', material='ABS', color=AZUL)
    b = p.body()
    z0, z1 = Z_DIST_D                     # 27..39
    zb = z1 - 2 * R6805['B'] - 1.0        # 24
    b.add(contorno_distal_v3(BOSS_D_R), z0, z1, 'contorno')
    b.add(circle((0, L2), BOSS_D_R), zb, z0, 'ojo efector')
    kfl_alojamiento(b, 0.0, z0, z1, KFL_AG_CENTRO[1])
    rb = R6805['D'] / 2 + H_RODAM
    b.cut(circle((0, L2), rb), zb, zb + R6805['B'], '6805 inferior')
    b.cut(circle((0, L2), 16.6), zb + R6805['B'], zb + R6805['B'] + 1.0, 'resalte')
    b.cut(circle((0, L2), rb), z1 - R6805['B'], z1, '6805 superior')
    # canal por debajo que termina en el bolsillo de la IMU (placa con el chip hacia arriba, pines hacia el codo)
    zt, zc = _z_canal(z0)
    zp = zt + IMU_PCB_T + 0.05            # techo del bolsillo de la placa
    b.cut(rebaje_der(), z0, zt, 'rebaje tapa')
    b.cut(stepped_strip([(Y_CAN0, YI0, CANAL_A), (YI0, YI1, IMU_W / 2)]), zt, zp, 'canal + placa IMU')
    b.cut(stepped_strip([(Y_CAN0, YI0, CANAL_A), (YI0, YI1 - IMU_REB, IMU_W / 2 - IMU_REB)]), zp, zp + IMU_ALIVIO, 'canal + alivio IMU')
    b.cut(stepped_strip([(Y_CAN0, YI0, CANAL_A)]), zp + IMU_ALIVIO, zc, 'canal')
    for x, y in M2_DD:
        b.cut(circle((x, y), M2_R), zt, zt + 4.0, 'M2 tapa')
    return p


def tapa_distal_derecha():
    p = Part('D4_tapa_canal_distal_der', 'Tapa del canal del distal derecho (sostiene la IMU)', material='ABS', color=AZUL)
    b = p.body()
    z0 = Z_DIST_D[0]
    b.add(rebaje_der(0.15), z0, z0 + TAPA_T, 'tapa')
    b.cut(circle((0, DS_Y0), PASO_CABLE_R), z0, z0 + TAPA_T, 'entrada del cable')
    for x, y in M2_DD:
        b.cut(circle((x, y), 1.1), z0, z0 + TAPA_T, 'M2')
    return p


def distal_izquierdo():
    p = Part('D2_distal_izquierdo', 'Distal izquierdo: Slave2v3 con manga del efector, base de la torre Z y canal', material='ABS', color=AZUL)
    b = p.body()
    z0, z1 = Z_DIST_I                       # 40..52
    zr = Z_DIST_D[1]                        # 39: cara superior del distal derecho
    zm = zr - 2 * R6805['B'] - 1.0 - 3.0    # 21: extremo inferior de la manga
    b.add(contorno_distal_v3(BOSS_I_R), z0, z1, 'contorno')
    b.add(circle((0, L2), R6805['aro_int'] / 2), zr, z0, 'anillo de precarga')
    b.add(circle((0, L2), MANGA_R), zm, zr, 'manga')
    kfl_alojamiento(b, 0.0, z0, z1, KFL_AG_CENTRO[1])
    zt, zc = _z_canal(z0)
    kh = keyhole()
    y_can1 = kh[0][0]
    b.cut(stepped_strip([(Y_REB0, Y_TAPA_I, TAPA_A_D), (Y_TAPA_I, y_can1, CANAL_A)] + kh), z0, zt, 'rebaje tapa + agujero cuadrado')
    b.cut(stepped_strip([(Y_CAN0, y_can1, CANAL_A)] + kh), zt, zc, 'canal + agujero cuadrado')
    b.cut(stepped_strip(kh), zm, z0, 'agujero cuadrado (manga)')
    b.cut(stepped_strip(kh), zc, z1, 'agujero cuadrado')
    b.cut(circle((0, Y_SALIDA_Z), PASO_CABLE_R), zc, z1, 'subida del cable del N20')
    for x, y in M2_DI:
        b.cut(circle((x, y), M2_R), zt, zt + 4.0, 'M2 tapa')
    for k in range(4):                      # tornillos M3 de la torre (autorroscantes o insertos)
        a = np.radians(45 + 90 * k)
        b.cut(circle((21.5 * np.cos(a), L2 + 21.5 * np.sin(a)), 1.25), z1 - 8.0, z1, 'M3 torre')
    for x, y in ((9.5, 0), (-9.5, 0), (0, 9.5)):
        b.cut(circle((x, L2 + y), 1.05), zm, zm + 10, 'M2.5 collar')
    return p


def tapa_distal_izquierda():
    p = Part('D3_tapa_canal_distal_izq', 'Tapa del canal del distal izquierdo', material='ABS', color=AZUL)
    b = p.body()
    z0 = Z_DIST_I[0]
    c = 0.15
    b.add(stepped_strip([(Y_REB0 + c, Y_TAPA_I - c, TAPA_A_D - c)]), z0, z0 + TAPA_T, 'tapa')
    b.cut(circle((0, DS_Y0), PASO_CABLE_R), z0, z0 + TAPA_T, 'entrada del cable')
    for x, y in M2_DI:
        b.cut(circle((x, y), 1.1), z0, z0 + TAPA_T, 'M2')
    return p



def collar_manga():
    p = Part('E1_collar_manga', 'Collar que precarga los 6805 por debajo', color=NARANJA)
    zb = Z_DIST_D[1] - 2 * R6805['B'] - 1.0    # 19
    zm = zb - 3.0                               # 16
    b = p.body()
    b.add(circle((0, 0), 14.2), zm - 3.0, zm, 'placa')
    b.add(circle((0, 0), 14.2), zm, zb, 'reborde')
    b.cut(circle((0, 0), MANGA_R + 0.15), zm, zb, 'interior reborde')
    kh = [(y0 - L2, y1 - L2, w) for y0, y1, w in keyhole()]
    b.cut(stepped_strip(kh), zm - 3.0, zm, 'agujero cuadrado + ranura')
    for x, y in ((9.5, 0), (-9.5, 0), (0, 9.5)):
        b.cut(circle((x, y), 1.4), zm - 3.0, zm, 'M2.5')
    return p


# ============================================================ torre Z (marco local en P, +y = del codo hacia el efector)
Z_BASE = Z_DIST_I[1]               # 52: cara superior del distal izquierdo
Z_CAV = Z_BASE + 75.0              # 127: techo de la cavidad del ariete
Z_PLACA = Z_CAV + 8.0              # 135: cara superior de la placa (608 a ras)
ZC_ARRIBA = Z_CAV - 24.0           # 103: cara inferior de la tapa del ariete con el eje arriba
R_COL, R_CAV, R_TAPA = 16.5, 12.6, 12.0
Y_N20 = -ENG_C                     # eje del N20 (hacia el codo)
Z_N20 = Z_PLACA - 2.5              # cara del reductor del N20 (apoya en el techo del bolsillo)
Z_ENC = Z_N20 - N20_L              # 107.5: cara trasera del motor, donde está la placa del encoder
N20_X, N20_Y = 6.4, 5.3            # semiancho del bolsillo del motor (12 x 10 + holgura)


def _aleta(R, x1, y1, x2, y2):
    """círculo R con una aleta hacia -y: ancho ±x1 hasta y1 y ±x2 hasta y2 (y2 < y1 < 0)"""
    h = np.sqrt(R ** 2 - x1 ** 2)
    pts = [(-x1, y1), (-x2, y1), (-x2, y2), (x2, y2), (x2, y1), (x1, y1)]
    if abs(x2 - x1) < 1e-9:
        pts = [(-x1, y2), (x1, y2)]
    lp = [A(P(x1, -h), P(-x1, -h), (0, 0), R, True), L(P(-x1, -h), P(*pts[0]))]
    for a_, b_ in zip(pts[:-1], pts[1:]):
        lp.append(L(P(*a_), P(*b_)))
    lp.append(L(P(*pts[-1]), P(x1, -h)))
    check_closed(lp)
    return lp


def torre_z():
    p = Part('Z1_torre', 'Torre del eje Z: N20 con engranajes 2:1 y husillo T8', material='ABS', color=NARANJA)
    b = p.body()
    y_m0, y_m1 = Y_N20 - N20_Y, Y_N20 + N20_Y                    # bolsillo del motor  -29.3 .. -18.7
    y_e0 = y_m1 - N20_ENC[1] - N20_ENC[2] - 0.6                  # placa del encoder (18) + conector (4): -41.3
    y_ale1, y_ale2 = y_m0 - 2.2, y_e0 - 2.2                      # aleta: -31.5 y -43.5
    z_alto = Z_ENC + 2.5                                         # techo del bolsillo del encoder
    b.add(circle_rect_union((0, 0), BOSS_I_R, -9.5, 9.5, y_ale2 - 2.0, -12.0, 2.0), Z_BASE, Z_BASE + 4.0, 'brida')
    b.add(_aleta(R_COL, 9.5, y_ale1, 8.4, y_ale2), Z_BASE + 4.0, z_alto, 'columna con aleta larga')
    b.add(_aleta(R_COL, 9.5, y_ale1, 9.5, y_ale1), z_alto, Z_PLACA, 'columna')
    b.cut(circle((0, 0), R_CAV), Z_BASE, Z_CAV, 'cavidad del ariete')
    b.cut(circle((0, 0), R608['D'] / 2 + H_RODAM), Z_PLACA - R608['B'], Z_PLACA, '608')
    b.cut(circle((0, 0), 8.0), Z_CAV, Z_PLACA - R608['B'], 'paso')
    b.cut(rrect(0, (y_e0 + y_m1) / 2, 2 * N20_X, y_m1 - y_e0, 0.8), Z_BASE, Z_ENC, 'encoder y bajada de cables')
    b.cut(rrect(0, Y_N20, 2 * N20_X, 2 * N20_Y, 0.8), Z_ENC, Z_N20, 'motor N20')
    b.cut(circle((0, Y_N20), 2.2), Z_N20, Z_PLACA, 'eje N20')
    for x in (-N20_M16, N20_M16):
        b.cut(circle((x, Y_N20), 0.9), Z_N20, Z_PLACA, 'M1.6 N20')
    for k in range(4):
        a = np.radians(45 + 90 * k)
        c = (21.5 * np.cos(a), 21.5 * np.sin(a))
        b.cut(circle(c, 1.7), Z_BASE, Z_BASE + 4.0, 'M3 brida')
    return p


def tapa_ariete():
    p = Part('Z2_tapa_ariete', 'Tapa del ariete: recibe la tuerca T8 (brida 22 mm, 4 x M3 a 16 mm)', material='ABS', color=NARANJA)
    b = p.body()
    a = ARIETE / 2 + 0.125
    b.add(circle((0, 0), R_TAPA), 0.0, 12.0, 'cuerpo')
    b.cut(rrect(0, 0, 2 * a, 2 * a, 0.0), 0.0, 8.0, 'tubo')
    b.cut(circle((0, 0), T8_CUERPO[0] + 0.2), 8.0, 12.0, 'cuerpo de la tuerca')
    for k in range(4):
        ang = np.radians(90 * k)
        b.cut(circle((T8_BRIDA[2] * np.cos(ang), T8_BRIDA[2] * np.sin(ang)), 1.25), 8.0, 12.0, 'M3 tuerca')
    return p


def engranaje_husillo():
    """rueda de 32 dientes sobre el husillo T8. Se fija con un prisionero M3 x 6 y su tuerca cautiva:
    la ranura queda abierta por arriba para meter la tuerca. z=0: cara superior de la placa (sobre el 608)."""
    p = Part('Z4_engranaje_husillo', 'Engranaje m1 z32 del husillo (prisionero M3 x 6 + tuerca M3)', material='ABS', color=NARANJA)
    b = p.body()
    rb, rh = 4.1, 9.5                         # agujero del T8 y cubo
    zh = 0.5 + ENG_B + 5.0                    # 11.5: eje del prisionero
    hx = np.sqrt(rh ** 2 - 1.6 ** 2); bx = np.sqrt(rb ** 2 - 1.6 ** 2)
    c_loop = [A(P(hx, 1.6), P(hx, -1.6), (0, 0), rh, True),
              L(P(hx, -1.6), P(7.8, -1.6)), L(P(7.8, -1.6), P(7.8, -2.9)), L(P(7.8, -2.9), P(5.2, -2.9)),
              L(P(5.2, -2.9), P(5.2, -1.6)), L(P(5.2, -1.6), P(bx, -1.6)),
              A(P(bx, -1.6), P(bx, 1.6), (0, 0), rb, False),
              L(P(bx, 1.6), P(5.2, 1.6)), L(P(5.2, 1.6), P(5.2, 2.9)), L(P(5.2, 2.9), P(7.8, 2.9)),
              L(P(7.8, 2.9), P(7.8, 1.6)), L(P(7.8, 1.6), P(hx, 1.6))]
    check_closed(c_loop)
    b.add(circle((0, 0), 5.5), 0.0, 0.5, 'apoyo en el aro interior del 608')
    b.add(gear_loop(ENG_M, ENG_Z2), 0.5, 0.5 + ENG_B, 'dientes')
    b.add(circle((0, 0), rh), 0.5 + ENG_B, zh - 1.6, 'cubo')
    b.add(c_loop, zh - 1.6, 16.5, 'cubo ranurado (prisionero + tuerca)')
    b.cut(circle((0, 0), rb), 0.0, zh - 1.6, 'T8')
    b.cut(polygon([(5.2, -2.9), (7.8, -2.9), (7.8, 2.9), (5.2, 2.9)]), zh - 3.2, zh - 1.6, 'tuerca M3')
    return p


def pinon_n20():
    p = Part('Z5_pinon_N20', 'Piñón m1 z16 para el eje en D del N20 (a presión)', material='ABS', color=NARANJA)
    b = p.body()
    r = 1.45; d = N20_D_PLANO + 0.05 - r          # cara plana a 0.9 mm del centro
    h = np.sqrt(r ** 2 - d ** 2)
    dl = [A(P(d, h), P(d, -h), (0, 0), r, True), L(P(d, -h), P(d, h))]
    b.add(gear_loop(ENG_M, ENG_Z1, phase=np.pi / ENG_Z1), 0.5, 0.5 + ENG_B, 'dientes')
    b.cut(dl, 0.5, 0.5 + ENG_B, 'eje en D')
    return p



def brida_garra():
    p = Part('Z3_brida_garra', 'Brida que une el ariete con la garra', color=NARANJA)
    b = p.body()
    a = ARIETE / 2 + 0.125
    b.add(rrect(0, 0, 44, 44, 4), 0.0, 5.0, 'placa')
    b.add(circle((0, 0), 11.5), 5.0, 17.0, 'casquillo')
    b.cut(rrect(0, 0, 2 * a, 2 * a, 0.0), 5.0, 17.0, 'tubo')
    for sx in (-16, 16):
        for sy in (-16, 16):
            b.cut(circle((sx, sy), 1.7), 0.0, 2.5, 'M3')
            b.cut(circle((sx, sy), 3.25), 2.5, 5.0, 'tuerca M3')
    return p


# ============================================================ garra (marco: eje del ariete, z=0 cara inferior de la brida)
GX, GZ = 9.0, -15.0
GY0, GY1 = 7.0, 12.0
Y_PARED = 24.0


def gear_loop(m, z, phase=0.0, backlash=0.2, npts=8):
    a = np.radians(20.0)
    rp = m * z / 2; rb = rp * np.cos(a); ra = rp + m; rf = max(rp - 1.25 * m, 0.5)
    inv = lambda t: np.tan(t) - t
    tp = (np.pi * m / 2 - backlash / 2) / rp
    pts = []
    for k in range(z):
        c = phase + 2 * np.pi * k / z
        rs = np.linspace(max(rb, rf), ra, npts)
        half = tp / 2 + inv(a) - inv(np.arccos(np.clip(rb / rs, -1, 1)))
        g0 = c - half[0]; g1 = c + half[0]
        gap = 2 * np.pi / z - 2 * half[0]
        pol = [(rf, g0 - 0.25 * gap)]
        if rb > rf:
            pol.append((rf, g0))
        pol += [(r, c - h) for r, h in zip(rs, half)] + [(r, c + h) for r, h in zip(rs[::-1], half[::-1])]
        if rb > rf:
            pol.append((rf, g1))
        pol.append((rf, g1 + 0.25 * gap))
        pts += pol
    xy = [(r * np.cos(t), r * np.sin(t)) for r, t in pts]
    clean = [xy[0]]
    for q in xy[1:]:
        if np.hypot(q[0] - clean[-1][0], q[1] - clean[-1][1]) > 1e-4:
            clean.append(q)
    if np.hypot(clean[0][0] - clean[-1][0], clean[0][1] - clean[-1][1]) < 1e-4:
        clean.pop()
    return polygon(clean)


def base_garra():
    p = Part('G1_base_garra', 'Base de la garra con el MG90S', color=AZUL)
    sb_x0, sb_len, sb_w = GX - 5.9, 22.8, 12.4
    # placa (prisma en z)
    pl = p.body('placa')
    pl.add(rrect(0, 3, 44, 50, 4), -4.0, 0.0, 'placa')
    for sx in (-16, 16):
        for sy in (-16, 16):
            pl.cut(circle((sx, sy), 1.7), -4.0, 0.0, 'M3')
    # pared, refuerzo y perno: prismas a lo largo de +y (u = x, v = -z)
    fr = frame(o=(0, 0, 0), x=(1, 0, 0), z=(0, 1, 0))
    w = p.body('pared', fr)
    # en este marco: u = x, v = -z ; w = y
    pared = polygon([(-22, 4.0), (sb_x0 + sb_len + 5.5, 4.0), (sb_x0 + sb_len + 5.5, -GZ + 13), (-22, -GZ + 13)])
    w.add(pared, Y_PARED, Y_PARED + 3.0, 'pared')
    w.cut(rrect(sb_x0 + sb_len / 2, -GZ, sb_len, sb_w, 0.0), Y_PARED, Y_PARED + 3.0, 'ventana MG90S')
    for x in (sb_x0 - 2.4, sb_x0 + sb_len + 2.4):
        w.cut(circle((x, -GZ), 0.9), Y_PARED, Y_PARED + 3.0, 'tornillo oreja')
    w.cut(circle((-GX, -GZ), 1.6), Y_PARED, Y_PARED + 3.0, 'perno brazo B')
    w.add(polygon([(-22, 4.0), (0, 4.0), (0, 9.0), (-22, 9.0)]), Y_PARED + 3.0, Y_PARED + 9.0, 'refuerzo')
    w.add(circle((-GX, -GZ), 4.5), GY1 + 0.3, Y_PARED, 'perno')
    w.cut(circle((-GX, -GZ), 1.6), GY1 + 0.3, Y_PARED, 'agujero perno')
    return p


def brazo_dedo(lado):
    p = Part(f'G2_brazo_{lado}', f'Brazo {lado} con engranaje m1 z18', color=NARANJA)
    zg = 18
    fase = np.pi / 2 + (np.pi / zg if lado == 'B' else 0.0)
    b = p.body('engranaje')
    b.add(gear_loop(1.0, zg, phase=fase), 0.0, GY1 - GY0, 'engranaje')
    if lado == 'A':
        b.cut(circle((0, 0), 3.6), 0.0, GY1 - GY0, 'estriado servo')
        for v in (-5.0, 5.0):
            b.cut(circle((v, 0.0), 0.75), 0.0, GY1 - GY0, 'tornillo brazo servo')
    else:
        b.cut(circle((0, 0), 1.6), 0.0, GY1 - GY0, 'perno')
    rf = 9.0 - 1.25
    b2 = p.body('brazo')
    b2.add(polygon([(-4.5, rf - 1.0), (4.5, rf - 1.0), (4.5, 24.0), (9.0, 24.0), (9.0, 30.0), (-9.0, 30.0), (-9.0, 24.0), (-4.5, 24.0)]),
           0.0, GY1 - GY0, 'brazo')
    for dx in (-5.0, 5.0):
        b2.cut(circle((dx, 27.0), 1.25), 0.0, GY1 - GY0, 'M3 dedo')
    return p


def dedo_finray():
    p = Part('G3_dedo_finray', 'Dedo Fin Ray (TPU 95A)', material='TPU 95A', qty=2, color=NEGRO)
    H, B, T_ = 58.0, 20.0, 14.0
    w_ext, w_rib = 1.4, 1.1
    b = p.body()
    b.add(polygon([P(0, 0), P(0, -H), P(-B, 0)]), 0.0, T_, 'triangulo')

    def offset_tri(pts, d):
        pts = [np.array(q, float) for q in pts]
        lines = []
        for i in range(3):
            a, c = pts[i], pts[(i + 1) % 3]
            t = (c - a) / np.linalg.norm(c - a); n = np.array([-t[1], t[0]])
            lines.append((a - d * n, t))      # lazo antihorario: -n hacia adentro? se corrige abajo
        out = []
        for i in range(3):
            (p1, d1), (p2, d2) = lines[i - 1], lines[i]
            tt = np.linalg.solve(np.array([d1, -d2]).T, p2 - p1)
            out.append(p1 + tt[0] * d1)
        return out
    tri = [(0, 0), (-B, 0), (0, -H)]          # orden horario
    inner = offset_tri(tri, w_ext)
    cen = np.mean(np.array(tri, float), 0)
    if np.linalg.norm(np.mean(inner, 0) - cen) > 3 or not all(np.linalg.norm(np.array(q) - cen) < np.linalg.norm(np.array(t_) - cen) for q, t_ in zip(inner, tri)):
        inner = offset_tri(tri, -w_ext)

    def clip(poly, n, c):      # conserva n·x <= c
        out = []
        for i in range(len(poly)):
            a, b_ = np.asarray(poly[i]), np.asarray(poly[(i + 1) % len(poly)])
            da, db = np.dot(n, a) - c, np.dot(n, b_) - c
            if da <= 0:
                out.append(a)
            if da * db < 0:
                out.append(a + (b_ - a) * da / (da - db))
        return out
    base = clip(inner, np.array([0, 1.0]), -7.0)
    ang = np.radians(-12.0)
    d = np.array([np.cos(ang), np.sin(ang)]); n = np.array([-d[1], d[0]])
    cuts = list(np.arange(-12.0, -H + 6, -7.0))
    k = 0
    for i in range(len(cuts) + 1):
        poly = base
        if i > 0:
            poly = clip(poly, n, np.dot(n, (-B / 2, cuts[i - 1])) - w_rib / 2)
        if i < len(cuts):
            poly = clip(poly, -n, -(np.dot(n, (-B / 2, cuts[i])) + w_rib / 2))
        if len(poly) >= 3:
            ar = 0.5 * abs(sum(poly[q][0] * poly[(q + 1) % len(poly)][1] - poly[(q + 1) % len(poly)][0] * poly[q][1] for q in range(len(poly))))
            if ar > 2.0:
                k += 1
                b.cut(polygon(poly), 0.0, T_, f'celda {k}')
    for dx in (-5.0, 5.0):
        b.cut(circle((-GX + dx, -3.5), 1.25), 0.0, T_, 'M3 montaje')
    return p


# ============================================================ utillaje de cero (90° / 90°)
def utillaje():
    """Se apoya sobre los dos proximales en la posición de cero (ambos a 90°). Cuatro pasadores:
    dos en los agujeros centrales de los cubos (ubican los ejes de los motores) y dos en los
    agujeros a 60 mm (fijan el ángulo). Coordenadas globales: motor izquierdo en (0,0)."""
    p = Part('U1_utillaje_cero', 'Utillaje de cero: ambos proximales a 90 grados', material='PLA', color=VERDE)
    b = p.body()
    zi = Z_PROX_I[1]          # 25: cara superior del proximal izquierdo
    zd = Z_PROX_D[1]          # 12: cara superior del proximal derecho
    zt = zi + 6.0
    w = 8.0
    H = polygon([(-w, -8), (w, -8), (w, 22), (D - w, 22), (D - w, -8), (D + w, -8), (D + w, 68), (D - w, 68),
                 (D - w, 38), (w, 38), (w, 68), (-w, 68)])
    b.add(H, zi, zt, 'barra')
    b.add(rrect(D, 30, 2 * w, 76, 0.0), zd, zi, 'pata derecha')
    # pasadores impresos (Ø6.0 en el centro, Ø5.95 en el de 60 mm)
    b.add(circle((0, 0), 3.0), zi - CENTRO[1] + 0.2, zi, 'pasador centro izq')
    b.add(circle((0, UTIL_Y), 2.975), zi - UTIL[1] + 0.2, zi, 'pasador 60 izq')
    b.add(circle((D, 0), 3.0), zd - CENTRO[1] + 0.2, zd, 'pasador centro der')
    b.add(circle((D, UTIL_Y), 2.975), zd - UTIL[1] + 0.2, zd, 'pasador 60 der')
    # ventanas para ver los agujeros M4 y aligerar
    b.cut(rrect(D / 2, 30, 100, 8, 2.0), zi, zt, 'ventana')
    return p
