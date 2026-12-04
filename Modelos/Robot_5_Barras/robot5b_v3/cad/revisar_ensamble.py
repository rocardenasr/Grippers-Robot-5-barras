import sys; sys.path.insert(0, '.')
import numpy as np
from ensamble import robot, Cat
from interferencias import revisar
ign = [('KFL08', 'eje'), ('husillo', 'tuerca'), ('husillo', '608'), ('husillo', 'engranaje'), ('husillo', 'anillo bloqueo'),
       ('N20', 'piñón'), ('ariete', 'tuerca'), ('husillo', 'tapa ariete'), ('engranaje', 'piñón')]
cat = Cat()
for pose in [(75, 210, 0, 20), (75, 210, 50, 35), (0, 260, 0, 20), (150, 260, 50, 20), (75, 150, 0, 20), (20, 180, 25, 20), (130, 180, 0, 30), (75, 283.6, 0, 20), (100, 270, 50, 20)]:
    inst, k = robot(*pose[:2], zpos=pose[2], abre=pose[3], contexto=True, cat=cat)
    ch = revisar(inst, ign, n=2500)
    print('pose', pose, 'th1 %.0f th2 %.0f' % (k['th1'], k['th2']), '->', ch if ch else 'sin choques', flush=True)
