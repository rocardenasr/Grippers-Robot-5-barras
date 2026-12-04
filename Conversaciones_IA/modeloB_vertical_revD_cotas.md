# Modelo B vertical rev. D — FS5106R · 3 dedos · cotas y tambor

*Fecha: 2026-11-21 · Láminas: `B6_revD_vistas3D.png`, `B7_revD_explosionado.png`, `B8_revD_cotas.png` · Reemplaza las cotas de `claude/modeloB_vertical_cotas.md` (rev. B)*

Origen z = 0 en la cara inferior del hub (plano de raíces). Cotas en mm.

## Correcciones respecto a la rev. C
1. **Orientación de la tira.** Para enrollarse en un tambor de eje vertical, la tira debe doblarse por su espesor. Por eso se imprime **de canto**: pared de 1 línea de 0,4 × 4 de alto. Entre el tambor y el dedo **gira 90°** dentro de una ranura helicoidal del hub (24 mm de recorrido), para quedar plana en el dedo.
2. **Inclinación de los dedos.** Con la raíz en R28 (necesaria para esos 24 mm), los dedos a 30° no cierran sobre Ø15. Se pasa a **45°**: el cierre sobre Ø15 ocurre a 146°, por debajo del tope de las muescas (6 × 32° ≈ 191°).

## Servo FEETECH FS5106R (ficha FEETECH / Pololu)
- Cuerpo 40,15 × 20,15 × 37,2; 41,5–43 g; estría de 25 dientes, Ø5,9.
- Par: **nominal (continuo) 2 kg·cm** y bloqueo 6 kg·cm, a 6 V.
- 95 rpm sin carga (6 V); corriente de bloqueo 1,1 A.
- **Sin realimentación de posición.**
- **Medir:** orejas, separación de agujeros y distancia del eje al extremo del cuerpo. Se supusieron como en un servo estándar: 54,5 con orejas, agujeros 49,5 × 10, eje a 10 del extremo y orejas a 8,7 de la cara de salida.

## Piezas

| # | Pieza | Mat. | Cotas |
|---|---|---|---|
| 1 | Brida | PETG | 60 × 59 × 4, z 59,2–63,2; 4×M3 a las columnas + patrón al robot |
| 2 | Servo FS5106R | — | Invertido. Cara de salida en z 22, cuerpo hasta z 59,2. Eje en x = 27,5; cuerpo en x −2,65 … 37,5 |
| 3 | Puente | PETG | Placa 60 × 59 × 2,5 en z 25,7–28,2, con hueco para el cuerpo y 4×M2,5 a las orejas. Columnas 10 × 4 × 45,2 (z 14 → 59,2) en y = ±25,5…29,5, fuera de la corona |
| 4 | Piñón | PETG | z 11, m 1, α 20°, ancho 5, en z 14,5–19,5; atornillado al horn redondo (2×M2) |
| 5 | **Tambor-engranaje + tiras** | PETG | Ver detalle abajo |
| 6 | Hub | PETG | Ø60 × 14. Cavidad Ø34, de z 7,5 a 14. Bocín Ø6,3 × 4,5 al centro. Bolsillo inferior 22 × 22 × 2 para el AS5600. 3 asientos 14 × 10 a 45° con raíz en R28 y 2×M3 (R31/R35). Ranuras de tira 1,0 × 4,6 helicoidales (giran 90°) del tambor al asiento. 4×M3 de columnas en (±2,5 ; ±27,5) |
| 7 | Dedo | TPU | Lengüeta 12 + cuerpo 56, ancho 14 → 12, grosor 11. 6 muescas: profundidad 9, abertura 5, fondo 2,5 (R 1,25), paso 9, la primera a 7. Banda dorsal 2,0 maciza. Ranura de tira 4,6 × 1,4 con centro a 2,2 de la cara ventral (d = 7,8). Chaflán 0,5 por costilla |
| 8 | Tapa de punta | PETG | 14 × 11 × 4; traba la T de la tira |
| 9 | AS5600 + imán | — | Imán diametral Ø6 × 2,5 en el tetón de la pieza 5; sensor 1–2 mm debajo |
| 10 | Tornillería | acero | M3: 4×10, 4×8, 6×16, 1×20 (eje superior) · M2,5: 4 · M2: 2 |

## Pieza 5 — tambor-engranaje con tiras integradas (una sola impresión)
Medidas desde la base de impresión:

| Zona | z local | Diámetro | Función |
|---|---|---|---|
| Tetón inferior | −5 … 0 | Ø6 | Gira en el bocín del hub; lleva el imán (Ø6 × 2,5) |
| Tambor | 0 … 4,5 | **Ø28 (R14)** | Las 3 tiras nacen tangentes en su base, a 120° |
| Pestaña | 4,5 … 6 | Ø32 | Retiene las tiras por arriba |
| Cuello | 6 … 6,5 | Ø20 | Separación |
| Corona | 6,5 … 11,5 | z 44, m 1 → Ø44 primitivo / Ø46 exterior | Engrana con el piñón z 11 (4:1, ejes a 27,5) |
| Agujero superior | 6,5 … 11,5 | ciego Ø2,5 | Tornillo M3 como eje superior desde la placa |

- **Altura total:** 16,5 (con tetón). **Montada:** base en z 8, con 0,5 de holgura al fondo de la cavidad.
- **Tiras:** 0,4 de espesor × 4 de alto × 88 de largo (24 tangente + 60 en el dedo + 4 de T).
  - Pared de una línea, 20 capas de 0,2. La tracción va en el sentido de la extrusión.
  - Extremo en T de 6 × 4 × 1,2.
- **Enrollado:** 90° de tambor al cerrar. Son menos de 120°, así que las tiras no se cruzan en un solo nivel.
- **Deformaciones:**
  - Por enrollado: 1,4 %.
  - Por el giro de 90° en 24 mm: ≈2,6 % en los bordes. Es el punto a probar en fatiga.

## Funcionamiento (6 V)

| Parámetro | Valor |
|---|---|
| Carrera de tira | 7,8 × 146° + 2 ≈ 22 mm |
| Giro tambor / servo | 90° / 360° (≈0,63 s a 95 rpm) |
| Tensión solo para curvar cada dedo | ≈2,9 N (TPU 95A supuesto) |
| Contacto con esfera Ø40 | ≈110° |
| Objeto con par nominal (continuo) | ≈31 g |
| Objeto con 50 % del bloqueo (agarre corto) | ≈55 g |
| Objeto en pico (bloqueo) | ≈127 g; riesgo de aplastar |
| Tensión pico por tira | ≈25 N → ≈16 MPa |
| Huella abierta / altura | Ø141 / ≈106 (63 sobre la raíz + 42 de dedos) |
| Masa estimada | ≈95–110 g |

**Nota sobre la carga útil:** el requisito de 50 g se cumple solo en agarres cortos (≈50 % del par de bloqueo). Con el par nominal continuo se llega a ≈31 g. Supuestos: η = 0,45, μ = 0,5, SF = 2, a = 2 g.

## Por verificar antes de imprimir
- Medidas de las orejas del FS5106R y posición del eje.
- Holgura del engrane m 1 impreso (probar con 0,1–0,2 de holgura entre ejes).
- Probeta de tira de canto: 500 ciclos de enrollado en Ø28 + giro de 90°.
- Probetas de dedo con banda 1,5 / 2,0 / 2,5.

## Fuentes
`manti2015.pdf` (dorsal/ventral, fricción en canales), `frobt-08-799230.pdf` (TPU), `claude/requerimientos_grippers.md`, `claude/modeloB_vertical_revD.md`; [FS5106R – Pololu](https://www.pololu.com/product/3430); [ficha FEETECH FS5106R](https://www.pololu.com/file/0J1433/FS5106R-specs.pdf).
