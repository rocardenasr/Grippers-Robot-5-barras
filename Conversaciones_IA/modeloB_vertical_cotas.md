# Modelo B · servo vertical · 3 dedos — cotas de piezas

*Fecha: 2026-11-18 · Láminas: `B1_vistas3D.png`, `B2_explosionado.png`, `B3_cotas.png` · Base: `claude/modeloB_servo_vertical.md` (rev. B)*

Origen z = 0 en el plano de raíces de los dedos (cara inferior del hub). El eje Z coincide con el eje del servo y del carrete. Cotas en mm.

## Servo (2) — de la ficha Parallax v1.2 (dibujo "Module Dimensions")
- Largo 54,5 con orejas; cuerpo 40 × 20; alto 37,2.
- Agujeros de fijación 49,5 × 10.
- Eje de salida a ≈10,5 mm de un extremo del cuerpo (medido sobre el dibujo). Por eso el cuerpo queda desplazado 9,5 mm del eje Z.
- Orejas a ≈8,7 mm de la cara de salida (37,2 − 28,5).
- Montaje invertido: cara de salida en z = 22, cuerpo hasta z = 59,2, orejas en z 28,2–30,7.

## Piezas

| # | Pieza | Material | Cotas principales |
|---|---|---|---|
| 1 | Brida | PETG | 60 × 36 × 4, en z 59,2–63,2; 4×M3 a las columnas + 4×M3 al robot (patrón por definir) |
| 3 | Puente | PETG | Placa 59 × 32 × 2,5 en z 25,7–28,2, con hueco 40,4 × 20,4 (borde a 10,7 del eje); 4×M2,5 a 49,5 × 10. Dos columnas 14 × 4 × 41,2 (z 18 → 59,2) en y = ±14, x = 2–16 |
| 4 | Carrete | PETG | Núcleo Ø8 (r 4). Pestañas Ø16 × 1,4 en 0 / 4 / 8. Disco superior Ø20 × 2. Alto 14. Gargantas de 2,6 con centros en 2,7 / 6,7 / 10,7. Agujero radial Ø1 por garganta. 2×M2 al horn redondo. Holgura de 0,5 con el fondo del hub |
| 5 | Hub | PETG | Ø48 × 18. Cavidad Ø22 × 14 (fondo de 4). Tres asientos 14 × 10 inclinados 30°, con raíz en R 20 y 2×M3 en R 23 y R 27. Canales Ø2,2 tangentes al carrete, a z 7,2 / 11,2 / 15,2 (D1/D2/D3). 4×M3 para el puente en (5 / 13 ; ±14) |
| 6 | Dedo | TPU | Lengüeta 12 + cuerpo 56. Ancho 14 → 12, grosor 11. Seis ranuras ventrales en cuña (3,6 → 1,0, profundidad 6), primera a 7 de la raíz, paso 9. Canal de tendón Ø1,2 a 3,5 de la cara ventral. Ranura de lomo 0,7 × 10,4 a 0,5 de la cara dorsal (d = 7) |
| 7 | Lomo | PETG | 0,5 × 10 × 66 |
| 8 | Tapa de punta | PETG | 14 × 11 × 4; agujero Ø1,2 para el tendón y avellanado Ø4 para el nudo; ranura de lomo de 3 de profundidad |
| 9 | Tendón | PE trenzado | Ø0,4 × ≈150 mm (×3) |
| 10 | Tubo | PTFE | 2/1 mm × ≈25 mm (×3), curva R ≥ 8 |

## Geometría de funcionamiento
- Dedos a 120°, inclinados 30°: puntas abiertas en Ø144, a 30 mm bajo la raíz.
- Cierre sobre Ø15: curva de 140°. Contacto con esfera Ø40: curva de ≈131°.
- Tope mecánico: 6 cuñas × ≈33° ≈ 200°, por encima de 140° (margen).
- Carrera del tendón: 17 + 2 de holgura = 19 → ≈270° de carrete (≈0,4 s a 120 rpm).
- Capacidad (2,5 kg·cm, ficha v1.2): ≈21 g sosteniendo / ≈42 g en pico.
- Altura: 63,2 sobre la raíz + 30 de dedos abiertos ≈ 93.

## Por verificar antes de imprimir
- Paso de tornillos del horn redondo del servo (medir).
- Que la línea PE de 0,4 pase por el canal Ø1,2 del TPU (si la impresora lo cierra, subir a Ø1,5).
- Dureza Shore del TPU (pendiente en requerimientos).
- Patrón de la brida al robot.

## Fuentes
`900-00360-Feedback-360-HS-Servo-v1.2.pdf` (medidas, par, corriente), `manti2015.pdf` (dorsal rígido/ventral blando, tubos de baja fricción), `frobt-08-799230.pdf` (TPU), `claude/requerimientos_grippers.md`, `claude/modeloB_servo_vertical.md`.
