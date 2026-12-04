# Requerimientos acordados – Grippers (chat de dimensionamiento, 2026-10-15)

## Objetos
- Tamaño: Ø15–50 mm (máximo 50 mm, decisión del usuario).
- Aceleración de traslado de diseño: a = 2 g.
- Requisito de fuerza normal total: ΣF_N ≥ SF·m·(g+a)/μ (SF = 2, μ = 0.5 supuesto).
- Objetos de prueba: esfera Ø40 mm (diseño), cilindro Ø25×50 mm, cubo 30 mm, frágil/irregular 25–45 mm, pelota de ping-pong Ø40 mm, límites Ø15 y Ø50 mm.

## Materiales (impresión 3D, disponibles: TPU, PETG, ABS)
- Dedos: TPU (Tawk 2022). Modelo B: TPU ventral + lomo PETG dorsal (Manti 2015: ventral blando, dorsal rígido).
- Estructura (mordazas, cremallera/piñón, base, palma, carrete): PETG. ABS solo si hay calor.
- Texturizar superficies de contacto (Manti 2015) por baja fricción del TPU impreso (Tawk 2022).
- Pendiente: dureza Shore del TPU del usuario.

## Actuación
- Modelo A (Fin Ray): pinza paralela, piñón y cremallera doble; apertura 60 mm, cierre 15 mm.
- Modelo B (tri-gripper): tendón con un servo (referencia Layershift usa MG90S de 180°; enrollar cable directo en el servo desgasta los hilos → carrete de radio generoso o corredera lineal).

## Masa máxima común por servo (a = 2 g, voltaje bajo; el Modelo B es el limitante)
| Servo | Peso | Dedos A (2) | Dedos B (3) | Masa máx. común |
|---|---|---|---|---|
| MG90S | 13.4 g | 7.8 g | 17.2 g | 13 g |
| MG92B | 13.8 g | 7.8 g | 17.2 g | 22 g |
| GS-9025MG (disponible; nominal 2.3 kg·cm, 170°) | 13 g | 7.8 g | 17.2 g | 16 g (peor caso de ficha 1.3 kg·cm: 9 g) |
| MG996R (180°) | 55 g | 16.1 g | 32.6 g | 55 g |
| DS3218MG (270°) | 60 g | 16.1 g | 32.6 g | 105 g |

Detalle y fórmulas: dimensionamiento_grippers.xlsx.

## Supuestos a validar (no están en las fuentes)
μ = 0.5; eficiencia Fin Ray 0.5; eficiencia de transmisión 0.6; factor de rigidez del TPU 1.5; densidades TPU 1.21 y PETG 1.27 g/cm³; pesos de dedos estimados geométricamente.
