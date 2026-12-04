"""Relee un STEP escrito y comprueba: aristas usadas dos veces con sentidos opuestos, lazos cerrados,
y volumen por el teorema de la divergencia (solo caras planas perpendiculares al eje del prisma)."""
import sys, re, numpy as np
sys.path.insert(0, '/home/claude/step')
from leer_step import Model, split_args, refs


def check(path, verbose=False):
    m = Model(path)
    tot_v = 0.0; problemas = []
    nsol = 0
    for name, faces in m.bodies():
        nsol += 1
        uso = {}
        caps = []
        cil = []
        for f in faces:
            t, a = m.e[f]; args = split_args(a)
            same = args[3].strip() == '.T.'
            surf = m.surface(refs(args[2])[0])
            for bnd in refs(args[1]):
                lp = refs(m.e[bnd][1])[0]
                oes = refs(split_args(m.e[lp][1])[1])
                prev_end = None; first = None
                for oe in oes:
                    ta, aa = m.e[oe]; aa = split_args(aa)
                    ec = refs(aa[3])[0]; fw = aa[4].strip() == '.T.'
                    uso.setdefault(ec, []).append(fw)
                    t2, a2 = m.e[ec]; a2s = split_args(a2)
                    v1, v2 = refs(a2s[1])[0], refs(a2s[2])[0]
                    s, e = (v1, v2) if fw else (v2, v1)
                    if prev_end is not None and prev_end != s:
                        problemas.append(f'{name}: lazo no encadenado en cara #{f}')
                    if first is None: first = s
                    prev_end = e
                if prev_end != first:
                    problemas.append(f'{name}: lazo abierto en cara #{f}')
            if surf['tipo'] == 'plano':
                n = surf['n'] * (1 if same else -1)
                caps.append((f, n, surf['p']))
            elif surf['tipo'] == 'cilindro':
                cil.append(surf['n'])
        for ec, us in uso.items():
            if len(us) != 2 or us[0] == us[1]:
                problemas.append(f'{name}: arista #{ec} usada {len(us)} veces {us}')
        # eje del prisma = normal más repetida entre caras planas con 1+ lazos y área grande
        normals = [tuple(np.round(np.abs(n), 6)) for _, n, _ in caps]
        ax = max(set(normals), key=normals.count)
        # buscar el eje real: el de las caras con lazos interiores o, si no hay, el más frecuente con 2 caras
        vol = 0.0
        for f, n, p0 in caps:
            if abs(abs(np.dot(n, ax)) - 1) > 1e-6 and abs(np.dot(n, ax)) > 1e-6:
                pass
        # probar los 3 ejes posibles y quedarse con el que da caras 'tapa' en pares
        best = None
        normales = [n for _, n, _ in caps]
        cands = {tuple(np.round(n, 6)) for n in normales}
        for axis in cands:
            a_ = np.array(axis, float); a_ /= np.linalg.norm(a_)
            sel = [(f, n, p0) for f, n, p0 in caps if abs(abs(np.dot(n, a_)) - 1) < 1e-6]
            resto = [n for n in normales if abs(abs(np.dot(n, a_)) - 1) >= 1e-6]
            if len(sel) == 2 and all(abs(np.dot(n, a_)) < 1e-6 for n in resto) and all(abs(abs(np.dot(c, a_)) - 1) < 1e-6 for c in cil):
                best = (a_, sel); break
        if best is None:
            problemas.append(f'{name}: no se encontraron las dos tapas'); continue
        a_, sel = best
        for f, n, p0 in sel:
            _, _, loops = m.face(f)
            area = 0.0
            for _, pts in loops:
                c = np.zeros(3)
                for i in range(len(pts)):
                    c += np.cross(pts[i], pts[(i + 1) % len(pts)])
                area += 0.5 * np.dot(c, n)
            vol += np.dot(p0, a_) * np.dot(n, a_) * area
        if vol <= 0:
            problemas.append(f'{name}: volumen no positivo {vol:.3f}')
        tot_v += vol
    return nsol, tot_v / 1000.0, problemas


if __name__ == '__main__':
    for pth in sys.argv[1:]:
        n, v, pr = check(pth)
        print(f'{pth.split("/")[-1]:40s} solidos={n:3d} volumen={v:8.3f} cm3  problemas={len(pr)}')
        for x in pr[:8]:
            print('   ', x)
