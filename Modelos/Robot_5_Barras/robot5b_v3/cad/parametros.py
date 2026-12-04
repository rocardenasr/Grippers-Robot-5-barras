"""Parámetros del robot (mm). Cambien aquí y vuelvan a correr generar.py.
Alturas z: 0 = cara de los acoples de los motores (cara inferior del cubo de los proximales)."""

# --- cinemática (medida en sus STEP Slave1v3 / Slave2v3 / Slave3v4) ---
L1 = 120.0          # proximal: eje del motor -> eje del codo
L2 = 180.0          # distal: eje del codo -> eje del efector
D = 150.0           # separación entre ejes de los motores (kinematics_5bar.h)

# --- espesores y capas ---
T = 12.0            # espesor de todos los eslabones
ESCALON = 13.0      # el proximal izquierdo sube su brazo 13 mm (cubo alto, como Slave3v4)
GAP_CODO = 15.0     # separación entre caras de eslabón en el codo (medida en el robot)

Z_PROX_D = (0.0, T)                                   # proximal derecho
Z_PROX_I = (ESCALON, ESCALON + T)                     # brazo del proximal izquierdo (cubo 0..25)
Z_DIST_D = (T + GAP_CODO, 2 * T + GAP_CODO)           # distal derecho   27..39
Z_DIST_I = (ESCALON + T + GAP_CODO, ESCALON + 2 * T + GAP_CODO)   # distal izquierdo 40..52

# --- interfaz del cubo (igual a sus piezas) ---
CUBO_R = 20.0
CUBO_PCD_R = 12.0           # 4 tornillos M4 a 0/90/180/270 grados
AG_M4 = 2.05
CB_D = (4.5, 6.0)           # proximal derecho: caja Ø9, 6 mm de profundidad desde arriba
CB_I = (5.5, 14.2)          # proximal izquierdo: caja Ø11, 14.2 mm desde arriba
CENTRO = (3.065, 2.51)      # agujero central Ø6.13 x 2.51 (desde arriba)
UTIL_Y, UTIL = 60.0, (3.05, 3.0)   # agujero del utillaje Ø6.1 x 3 a 60 mm del eje

# --- alojamiento KFL08 (igual a sus piezas) ---
KFL_PROF = 4.5              # profundidad del bolsillo de la brida desde cada cara
KFL_WEB = 3.0
KFL_AG_CENTRO = (11.65, 11.7)   # (proximal, distal)
KFL_AG_M5 = 2.7
KFL_LOBULO = 18.0               # centros de los tornillos M5 a ±18 mm sobre el eje del eslabón

# --- canal de cables (por debajo, con tapa a ras) ---
CANAL_A = 3.5               # semiancho del canal (7 mm)
CANAL_H = 5.0               # alto del canal por encima de la tapa
TAPA_T = 1.6                # espesor de la tapa (= profundidad del rebaje)
TAPA_A = 7.5                # semiancho del rebaje de la tapa en los proximales (15 mm)
TAPA_A_D = 7.0              # semiancho del rebaje en los distales (14 mm)
PASO_CABLE_R = 3.0          # agujeros de paso del cable (Ø6)
M2_R, M2_PROF = 0.8, 5.0    # agujeros para M2 autorroscante en el material
# proximales (coordenadas de sus STEP: eje del motor en (0,0), codo en (0,120))
PX_Y0, PX_Y1 = 47.5, 85.5   # centros de los extremos del canal: entra a 47.5 mm del eje, sale a 34.5 del codo
# distales (codo en (0,0), efector en (0,180))
DS_Y0 = 37.0                # entrada del cable al canal del distal (37 mm del codo)

# --- IMU BNO055 (distal derecho, cerca del efector) ---
IMU_W, IMU_L = 21.5, 13.5   # 21 x 13 + 0.25 por lado; 21 atravesado, 13 a lo largo del eslabón
IMU_Y = 148.0               # centro de la placa: 32 mm del eje del efector
IMU_PCB_T = 1.6
IMU_ALIVIO = 2.0            # hueco para los componentes sobre la placa (chip hacia arriba)
IMU_REB = 1.5               # reborde donde apoya la placa (lados y extremo del efector)

# --- efector ---
R6805 = dict(d=25.0, D=37.0, B=7.0, aro_int=28.0)
R608 = dict(d=8.0, D=22.0, B=7.0)
H_RODAM = 0.10              # holgura radial de los alojamientos impresos (ajuste a presión)
BOSS_D_R = 23.0             # radio del extremo del distal derecho
BOSS_I_R = 26.0             # radio del extremo del distal izquierdo (asiento de la torre)
MANGA_R = 12.48             # manga del distal izquierdo dentro de los 6805
ARIETE = 12.7               # tubo cuadrado de aluminio 1/2" x 1 mm
H_CUAD = 0.30               # holgura total del agujero cuadrado
RANURA = (1.8, 3.0)         # semiancho y profundidad de la ranura del cable de la garra
CARRERA_Z = 50.0
# --- eje Z: engranajes rectos m1, 20 grados, 16 -> 32 dientes (2:1) ---
ENG_M, ENG_Z1, ENG_Z2 = 1.0, 16, 32
ENG_C = ENG_M * (ENG_Z1 + ENG_Z2) / 2      # 24 mm entre ejes (N20 a 24 mm del husillo, hacia el codo)
ENG_B = 6.0                                 # ancho de los dientes
N20_L = 25.0                # motor + reductor (sin eje)
N20_EJE = (1.4, 9.0)        # radio y largo del eje en D (2.8 mm)
N20_D_PLANO = 2.3           # distancia de la cara plana del eje al lado opuesto (MEDIR; típico 2.3-2.5)
N20_ENC = (12.0, 18.0, 4.0) # placa del encoder: ancho, largo, conector blanco que sobresale
N20_M16 = 4.5               # tornillos M1.6 a ±4.5 mm (9 mm entre ellos)
T8_BRIDA = (11.0, 3.8, 8.0, 1.5)   # tuerca: radio de la brida, espesor, radio de los agujeros, radio agujero
T8_CUERPO = (5.0, 11.0)            # radio y largo del cuerpo
