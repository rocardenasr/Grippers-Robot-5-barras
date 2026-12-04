"""Placas de prueba de ajuste (imprimir en el mismo material que las piezas finales)."""
import sys, os, numpy as np
sys.path.insert(0, '.')
from geom2d import circle, rrect
from prisma import Part
from step_out import write_part
from malla import part_mesh, write_stl
OUT = '../prueba_ajuste'; os.makedirs(OUT, exist_ok=True)

# placa 1: asientos del 6805 (Ø37) con 4 holguras radiales + agujeros cuadrados del ariete con 3 holguras
p = Part('T1_prueba_6805_y_ariete', 'Prueba de ajuste: 6805 (holgura radial 0 / 0.1 / 0.2 / 0.3) y ariete 1/2 (0.2 / 0.3 / 0.4 total)')
hs = [0.0, 0.1, 0.2, 0.3]
xs = [-69 + i * 46 for i in range(4)]
bar = p.body('barra')
bar.add(rrect(0, -12, 190, 8, 3), 0, 2.0, 'barra')
for i, h in enumerate(hs):
    x = xs[i]
    b = p.body(f'anillo{i}')
    b.add(circle((x, 8), 18.5 + h + 3.0), 0, 8.5, 'anillo')
    b.cut(circle((x, 8), 18.5 + h), 1.5, 8.5, f'6805 +{h}')
    b.cut(circle((x, 8), 15.0), 0, 1.5, 'empujador')
    for k in range(i + 1):
        ang = np.radians(75 + 15 * k); rr = 18.5 + h + 1.5
        b.cut(circle((x + rr * np.cos(ang), 8 + rr * np.sin(ang)), 0.7), 7.5, 8.5, 'marca')
for i, h in enumerate([0.2, 0.3, 0.4]):
    x = -46 + i * 46
    a = 12.7 + h
    b = p.body(f'marco{i}')
    b.add(rrect(x, -22, a + 6, a + 6, 2.0), 0, 8.5, 'marco')
    b.cut(rrect(x, -22, a, a, 0.0), 0, 8.5, f'ariete +{h}')
# pieza 2: tres mangas para probar dentro del 6805 (como la manga del distal izquierdo)
q = Part('T2_prueba_manga_6805', 'Prueba de ajuste: manga Ø24.96 / Ø24.90 / Ø24.80 dentro del 6805')
bq = q.body('barra')
bq.add(rrect(0, 0, 100, 8, 3), 0, 2)
for i, d in enumerate([24.96, 24.90, 24.80]):
    x = -33 + i * 33
    c = q.body(f'manga{i}')
    c.add(circle((x, 0), d / 2), 0, 10)
    c.cut(circle((x, 0), 10.5), 0, 10, 'hueco')
    for k in range(i + 1):
        bq.cut(circle((x + 15.5, -2 + 2 * k), 0.6), 0, 2, 'marca')

for part in (p, q):
    write_part(f'{OUT}/{part.name}.step', part)
    v, f = part_mesh(part, res=0.2)
    write_stl(f'{OUT}/{part.name}.stl', v, f, part.name)
    print(part.name, round(part.volume(), 1), 'cm3')
