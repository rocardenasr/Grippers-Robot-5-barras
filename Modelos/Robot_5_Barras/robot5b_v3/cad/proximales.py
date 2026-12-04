"""Proximales v3: sus STEP originales (Slave1v3 y Slave3v4) con el canal de cables cortado por debajo.

Coordenadas del ARCHIVO (las de sus STEP): eje del motor en (0,0), codo en (0,120), brazo de z=-6 a z=+6.
La cara z=+6 es la de ABAJO cuando el eslabón está montado (en Slave3v4 el cubo alto sale por ese lado).
Montado: x_montado = -x_archivo, z_montado = z_ref - z_archivo (z_ref = 6 derecho, 19 izquierdo).
"""
import os
import numpy as np
from geom2d import circle, slot, P, loop_points
from prisma import Part
from parametros import *
from inyectar import Cavidad, inyectar, volumen_cavidades
from piezas import contorno_proximal, kfl_rombo, AZUL
from malla import loop_sdf

ORIG = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'originales'))
Z_ABAJO, Z_ARRIBA = 6.0, -6.0              # caras del brazo en el archivo
Z_REB = Z_ABAJO - TAPA_T                   # 4.4  fondo del rebaje de la tapa
Z_CAN = Z_REB - CANAL_H                    # -0.6 techo del canal (5.4 mm de material arriba)
M2_PROX = [(5.5, 52.0), (-5.5, 66.5), (5.5, 81.0)]
F2I = {'P1': (np.diag([-1.0, 1.0, -1.0]), np.array([0, 0, 6.0])),       # archivo -> montado
       'P2': (np.diag([-1.0, 1.0, -1.0]), np.array([0, 0, 19.0]))}


def cavidades():
    c = [Cavidad(slot(P(0, PX_Y0), P(0, PX_Y1), TAPA_A), Z_ABAJO, Z_REB, nombre='rebaje tapa'),
         Cavidad(slot(P(0, PX_Y0), P(0, PX_Y1), CANAL_A), Z_REB, Z_CAN, padre=0, nombre='canal'),
         Cavidad(circle(P(0, PX_Y1), PASO_CABLE_R), Z_CAN, Z_ARRIBA, padre=1, pasante=True, nombre='salida al codo')]
    for i, (x, y) in enumerate(M2_PROX):
        c.append(Cavidad(circle(P(x, y), M2_R), Z_REB, Z_REB - M2_PROF, padre=0, nombre=f'M2 {i + 1}'))
    return c


def generar_step(dst_dir):
    out = {}
    for key, src, nombre, desc in (('P1', 'Slave1v3.step', 'P1_proximal_derecho', 'Proximal derecho = Slave1v3 + canal de cables'),
                                   ('P2', 'Slave3v4.step', 'P2_proximal_izquierdo', 'Proximal izquierdo = Slave3v4 + canal de cables')):
        dst = os.path.join(dst_dir, nombre + '.step')
        n = inyectar(os.path.join(ORIG, src), dst, cavidades(), 'Cuerpo1', producto=nombre, descripcion=desc)
        out[key] = (dst, n)
    return out


# ------------------------------------------------------------------ modelos para malla / ensamble
def _base(p, b, izquierdo):
    b.add(contorno_proximal(), Z_ARRIBA, Z_ABAJO, 'brazo')
    if izquierdo:
        b.add(circle((0, 0), CUBO_R), Z_ABAJO, 19.0, 'cubo alto')
        caja_z = 8.2; m4 = (8.2, 19.0)
    else:
        caja_z = 0.0; m4 = (0.0, 6.0)
    r_caja = 5.5 if izquierdo else 4.5
    for x, y in ((12, 0), (-12, 0), (0, 12), (0, -12)):
        b.cut(circle((x, y), r_caja), Z_ARRIBA, caja_z, 'caja M4')
        b.cut(circle((x, y), AG_M4), m4[0], m4[1], 'M4')
    b.cut(circle((0, 0), CENTRO[0]), Z_ARRIBA, Z_ARRIBA + CENTRO[1], 'centro')
    b.cut(circle((0, UTIL_Y), UTIL[0]), Z_ARRIBA, Z_ARRIBA + UTIL[1], 'utillaje')
    b.cut(kfl_rombo(L1), Z_ARRIBA, -1.5, 'kfl')
    b.cut(kfl_rombo(L1), 1.5, Z_ABAJO, 'kfl')
    b.cut(circle((0, L1), KFL_AG_CENTRO[0]), -1.5, 1.5, 'kfl centro')
    for s in (-1, 1):
        b.cut(circle((0, L1 + s * KFL_LOBULO), KFL_AG_M5), -1.5, 1.5, 'M5')
    for cv in cavidades():
        b.cut(cv.lazo, min(cv.z_abre, cv.z_fin), max(cv.z_abre, cv.z_fin), cv.nombre)


def _redondeo_cubo(xs, ys, zs):
    """redondeo R15 entre el cubo alto y el brazo (toro R 34.866 / 15 centrado en z=21), solo bajo el brazo"""
    GX, GY = np.meshgrid(xs, ys, indexing='ij')
    huella = loop_sdf(GX, GY, contorno_proximal(), 0.05)[:, :, None]
    r = np.sqrt(GX ** 2 + GY ** 2)[:, :, None]
    z = zs[None, None, :]
    tubo = np.sqrt((r - 34.866) ** 2 + (z - 21.0) ** 2)
    sh = np.broadcast_shapes(huella.shape, z.shape)
    out = np.broadcast_to(huella, sh).copy()
    for t in (6.0 - z, z - 19.0, r - 34.866, 15.0 - tubo):
        np.maximum(out, np.broadcast_to(t, sh), out=out)
    return out


def proximal_derecho():
    p = Part('P1_proximal_derecho', 'Proximal derecho = Slave1v3 + canal de cables (coordenadas de su archivo)', material='ABS', color=AZUL)
    _base(p, p.body(), False)
    p.step_externo = 'P1'
    return p


def proximal_izquierdo():
    p = Part('P2_proximal_izquierdo', 'Proximal izquierdo = Slave3v4 + canal de cables (coordenadas de su archivo)', material='ABS', color=AZUL)
    _base(p, p.body(), True)
    p.extra = [_redondeo_cubo]
    p.step_externo = 'P2'
    return p


def tapa_proximal():
    """tapa del canal (igual para los dos proximales); coordenadas del archivo, apoyada en el rebaje"""
    p = Part('P3_tapa_canal_proximal', 'Tapa del canal de los proximales (2 unidades)', material='ABS', qty=2, color=AZUL)
    b = p.body()
    b.add(slot(P(0, PX_Y0), P(0, PX_Y1), TAPA_A - 0.15), Z_REB, Z_ABAJO, 'tapa')
    b.cut(circle(P(0, PX_Y0), PASO_CABLE_R), Z_REB, Z_ABAJO, 'entrada del cable')
    for x, y in M2_PROX:
        b.cut(circle(P(x, y), 1.1), Z_REB, Z_ABAJO, 'M2')
    return p


if __name__ == '__main__':
    import sys
    d = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
    print(generar_step(d), 'vol cavidades', round(volumen_cavidades(cavidades()), 3), 'cm3')
