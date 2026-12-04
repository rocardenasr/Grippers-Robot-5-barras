# Robot 5 barras: eslabones con cableado interno, IMU y eje Z (versión 3)

## Qué cambió frente a la versión anterior
- **Proximales (P1, P2):** son sus archivos Slave1v3 y Slave3v4 sin tocar (mismas medidas, mismo cubo, KFL, agujero del utillaje y el redondeo del cubo alto), con **solo** estos cortes por la cara de abajo:
  - rebaje de la tapa (1.6 mm);
  - canal de 7 x 5 mm;
  - 3 agujeros para M2;
  - salida del cable hacia arriba a 34.5 mm del codo.

  Los STEP están en el mismo sistema de coordenadas que sus originales: en Fusion los pueden superponer para comparar.
- **Distales (D1, D2):** contorno de Slave2v3 (codo R25, flancos R816.6, espesor 12, KFL igual). Solo cambia el extremo del efector:
  - D1: R23 con 2 x 6805.
  - D2: R26 con la manga, el agujero cuadrado y la base de la torre.

  Entre el flanco y el extremo nuevo hay un redondeo R8.
- **Separación en los codos:** 15 mm, la que tiene el robot.
- **IMU:** va en el distal derecho, con el centro de la placa a 32 mm del eje del efector y el chip a unos 29 mm. La placa queda atravesada, 21 mm de ancho por 13 mm a lo largo del eslabón, con los pines hacia el codo y el chip hacia arriba. Es para la placa con los pines cortados.
- **Codos:** el eje es macizo, así que el cable sale del proximal por arriba, cruza por el aire y entra al distal por abajo (render v4). Ya no existen las tapas de codo C1 y C2 ni el tubo hueco.
- **Eje Z:** engranajes rectos m1 de 16 y 32 dientes (2:1) en lugar de correa:
  - el N20 va a 24 mm del husillo, hacia el codo;
  - la tuerca T8 va con su brida de 22 mm.

## Piezas a imprimir (ABS salvo que se indique)
| Clave | Pieza | Cant. |
|---|---|---|
| P1 / P2 | Proximal derecho / izquierdo | 1 / 1 |
| P3 | Tapa del canal del proximal | 2 |
| D1 / D4 | Distal derecho / su tapa (sostiene la IMU) | 1 / 1 |
| D2 / D3 | Distal izquierdo / su tapa | 1 / 1 |
| E1 | Collar de la manga | 1 |
| Z1 | Torre del eje Z | 1 |
| Z2 | Tapa del ariete (recibe la tuerca T8) | 1 |
| Z4 / Z5 | Engranaje del husillo z32 / piñón del N20 z16 | 1 / 1 |
| Z3, G1, G2A, G2B | Brida, base y brazos de la garra | 1 c/u |
| G3 | Dedo Fin Ray (TPU 95A) | 2 |
| U1 | Utillaje de cero (PLA) | 1 |

## Tornillería y comprados
- **Tapas de los canales:** 14 tornillos M2 x 6 autorroscantes (3 en cada proximal y 4 en cada distal).
- **Torre al distal izquierdo:** 4 tornillos M3 x 10 autorroscantes (agujero de 2.5 mm).
- **N20:** 2 tornillos M1.6 x 4. El piñón entra a presión en el eje en D. La cara plana se dibujó a 2.3 mm del lado opuesto; si su eje es distinto, me avisan.
- **Engranaje del husillo:** 1 prisionero M3 x 6 y 1 tuerca M3. La tuerca entra por la ranura de arriba del cubo y el prisionero aprieta contra el T8.
- **Tuerca T8:** 4 tornillos M3 x 8 autorroscantes a la tapa del ariete.
- **Husillo:** 1 rodamiento 608-2RS en la placa de la torre y 1 anillo de bloqueo de 8 mm debajo de ella.
- **Efector:** 2 rodamientos 6805-2RS, 3 tornillos M2.5 x 8 para el collar y tubo cuadrado de aluminio 1/2" x 1 mm de 107 mm (el ariete).
- **Cable:** de silicona, 26 a 28 AWG. Lleven una brida o un amarre a la salida de cada agujero del codo.

## Recorrido de los cables
1. Desde la base, el cable entra por el agujero de la tapa del proximal, a 47.5 mm del eje del motor, por fuera del acople.
2. Corre por el canal del proximal hasta la salida, que está a 34.5 mm del codo, y sube.
3. Cruza el codo por el aire: un tramo libre de unos 95 mm por el lado de adentro del ángulo.
4. Entra al distal por el agujero de su tapa, a 37 mm del codo, y sigue por su canal:
   - **Izquierda:** a 36 mm del efector sube a la torre (N20); el cable del MG90S sigue por la ranura junto al ariete.
   - **Derecha:** termina en la IMU.

## Carpetas
- `step/`: una pieza por archivo. P1 y P2 conservan la geometría exacta de sus originales.
- `stl/`: las mismas piezas para imprimir.
- `step_ensambles/`:
  - `ROBOT_5B_completo.step`: el robot en la posición (75, 210).
  - `EFECTOR_ensamble.step`: el efector solo.
- `render/`: imágenes de revisión. v3 y v4 muestran el recorrido de los cables.
- `cad/`: el código que genera todo. Los parámetros están en `parametros.py`.
