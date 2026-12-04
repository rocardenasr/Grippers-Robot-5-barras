"""Comprueba que el sentido de los lazos de cada cara coincide con la normal de su superficie
(vector área del lazo exterior · normal en el centro de la cara > 0). Sirve para caras planas y cilíndricas."""
import sys, numpy as np
sys.path.insert(0, '/home/claude/step')
from leer_step import Model, split_args, refs

def check(path, desde=0):
    m = Model(path); malas = []; n = 0
    for name, faces in m.bodies():
        for f in faces:
            if f <= desde: continue
            t, a = m.e[f]; args = split_args(a)
            same = args[3].strip() == '.T.'
            st = m.e[refs(args[2])[0]][0]
            if st not in ('PLANE', 'CYLINDRICAL_SURFACE'): continue
            s, _, loops = m.face(f)
            outer = [l for tt, l in loops if tt == 'FACE_OUTER_BOUND'][0]
            av = 0.5 * sum(np.cross(outer[i], outer[(i + 1) % len(outer)]) for i in range(len(outer)))
            if s['tipo'] == 'plano':
                nn = s['n']
            else:
                c = outer.mean(0); ax = s['n']; q = c - s['p']; q -= ax * np.dot(q, ax)
                nn = q / (np.linalg.norm(q) + 1e-12)
            nn = nn if same else -nn
            n += 1
            if np.dot(av, nn) < -1e-6:
                malas.append((f, s['tipo'], round(float(np.dot(av, nn)), 3)))
    return n, malas

if __name__ == '__main__':
    for p in sys.argv[1:]:
        n, malas = check(p)
        print(p.split('/')[-1], 'caras revisadas', n, 'mal orientadas', malas[:10])
