"""Modelos simplificados de componentes comprados (solo para el ensamble)."""
import numpy as np
from geom2d import circle, rrect, slot, polygon, P
from prisma import Part, frame
from piezas import kfl_rombo, METAL, BRONCE, NEGRO, GRIS
from parametros import *


def anillo(name, desc, ri, ro, h, color=METAL):
    p = Part(name, desc, color=color, comprada=True); b = p.body()
    b.add(circle((0, 0), ro), 0, h, 'ext')
    if ri > 0:
        b.cut(circle((0, 0), ri), 0, h, 'int')
    return p


def kfl08():
    """origen en la cara trasera de la brida; el alojamiento apunta a +z"""
    p = Part('X_KFL08', 'Rodamiento de brida KFL08', color=GRIS, comprada=True)
    b = p.body()
    from geom2d import xform
    rombo = kfl_rombo(0.0)
    b.add(rombo, 0.0, 4.0, 'brida')
    b.cut(circle((0, 0), 7.2), 0.0, 4.0, 'centro')
    for s in (-1, 1):
        b.cut(circle((0, s * KFL_LOBULO), 2.6), 0.0, 4.0, 'M5')
    b.add(circle((0, 0), 11.0), 4.0, 9.0, 'alojamiento')
    b.cut(circle((0, 0), 7.2), 4.0, 9.0, 'centro')
    r = p.body('aro')
    r.add(circle((0, 0), 7.0), -1.5, 9.5, 'aro interior')
    r.cut(circle((0, 0), 4.0), -1.5, 9.5, 'eje')
    return p


def n20():
    """origen en la cara del reductor; eje hacia +z. Placa del encoder detrás del motor, sobresale hacia -y."""
    p = Part('X_N20_encoder', 'Motorreductor N20 con encoder CH-N20-3 (eje hacia +z)', color=(0.80, 0.75, 0.45), comprada=True)
    b = p.body()
    b.add(rrect(0, 0, 12, 10, 0.5), -N20_L, -9.0, 'motor')
    b.add(rrect(0, 0, 12, 10, 0.2), -9.0, 0.0, 'reductor')
    b.add(circle((0, 0), 1.4), 0.0, N20_EJE[1], 'eje')
    w, l, c = N20_ENC
    b2 = p.body('encoder')
    b2.add(rrect(0, 5.0 - l / 2, w, l, 0.5), -N20_L - 1.6, -N20_L, 'placa encoder')
    b2.add(rrect(0, 5.0 - l - c / 2 + 1.0, 8.0, c + 2.0, 0.3), -N20_L - 6.0, -N20_L - 1.6, 'conector')
    return p


def mg90s():
    p = Part('X_MG90S', 'Micro servo MG90S (eje hacia +z local)', color=(0.15, 0.25, 0.55), comprada=True)
    b = p.body()
    b.add(rrect(11.4 - 5.9, 0, 22.8, 12.4, 0.5), -22.5, -6.0, 'cuerpo')
    b.add(rrect(11.4 - 5.9, 0, 32.2, 12.4, 0.5), -6.0, -3.5, 'orejas')
    b.add(rrect(11.4 - 5.9, 0, 22.8, 12.4, 0.5), -3.5, 0.0, 'cuerpo sup')
    b.add(circle((0, 0), 2.4), 0.0, 4.0, 'eje')
    return p


def tuerca_t8():
    """origen en la cara inferior de la brida; el cuerpo baja hacia -z"""
    p = Part('X_tuerca_T8', 'Tuerca T8 de brida (brida 22 x 3.8, 4 x 3 mm a 16 mm, cuerpo 10 x 11)', color=BRONCE, comprada=True)
    b = p.body()
    rb, tb, rp, ra = T8_BRIDA
    b.add(circle((0, 0), rb), 0.0, tb, 'brida')
    b.add(circle((0, 0), T8_CUERPO[0]), -T8_CUERPO[1], 0.0, 'cuerpo')
    b.cut(circle((0, 0), 4.0), -T8_CUERPO[1], tb, 'rosca')
    for k in range(4):
        a = np.radians(90 * k)
        b.cut(circle((rp * np.cos(a), rp * np.sin(a)), ra), 0.0, tb, 'M3')
    return p


def tubo_cuadrado(Lt):
    p = Part('X_ariete_tubo_cuadrado', f'Tubo cuadrado de aluminio 1/2 x 1 mm, {Lt:g} mm', color=METAL, comprada=True)
    b = p.body()
    b.add(rrect(0, 0, ARIETE, ARIETE, 0.0), 0.0, Lt, 'ext')
    b.cut(rrect(0, 0, ARIETE - 2, ARIETE - 2, 0.0), 0.0, Lt, 'int')
    return p


def imu():
    """BNO055: 21 mm atravesado (x), 13 mm a lo largo del eslabón (y); chip hacia +z; pines hacia -y (codo)"""
    p = Part('X_BNO055', 'Módulo BNO055 21 x 13 mm (pines cortados)', color=(0.45, 0.20, 0.55), comprada=True)
    b = p.body()
    b.add(rrect(0, 0, 21.0, 13.0, 0.8), 0.0, IMU_PCB_T, 'placa')
    b.add(rrect(0, 0.5, 3.8, 3.8, 0.2), IMU_PCB_T, IMU_PCB_T + 1.0, 'chip')
    return p
