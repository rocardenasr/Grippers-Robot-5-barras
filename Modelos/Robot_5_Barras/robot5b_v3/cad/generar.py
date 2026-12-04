"""Genera STEP y STL de cada pieza, los ensambles STEP y la lista de piezas.
Uso: python generar.py            (todo)
     python generar.py --rapido   (STL gruesos, para revisar)"""
import sys, os, json, time
import numpy as np
import piezas as Pz
import proximales as PX
import step_out
import comprados as C
from step_out import write_part, write_assembly
from malla import part_mesh, write_stl, mesh_volume
from ensamble import robot, efector, Cat, ik_modo1
from parametros import *

RAPIDO = '--rapido' in sys.argv
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

IMPRESAS = [
    ('P1', PX.proximal_derecho, (), 'Eslabones'), ('P2', PX.proximal_izquierdo, (), 'Eslabones'),
    ('P3', PX.tapa_proximal, (), 'Eslabones'),
    ('D1', Pz.distal_derecho, (), 'Eslabones'), ('D4', Pz.tapa_distal_derecha, (), 'Eslabones'),
    ('D2', Pz.distal_izquierdo, (), 'Eslabones'), ('D3', Pz.tapa_distal_izquierda, (), 'Eslabones'),
    ('E1', Pz.collar_manga, (), 'Efector'), ('Z1', Pz.torre_z, (), 'Efector'), ('Z2', Pz.tapa_ariete, (), 'Efector'),
    ('Z4', Pz.engranaje_husillo, (), 'Efector'), ('Z5', Pz.pinon_n20, (), 'Efector'),
    ('Z3', Pz.brida_garra, (), 'Efector'), ('G1', Pz.base_garra, (), 'Garra'), ('G2A', Pz.brazo_dedo, ('A',), 'Garra'),
    ('G2B', Pz.brazo_dedo, ('B',), 'Garra'), ('G3', Pz.dedo_finray, (), 'Garra'), ('U1', Pz.utillaje, (), 'Utillaje'),
]
RES = {'P1': 0.25, 'P2': 0.25, 'D1': 0.25, 'D2': 0.25, 'U1': 0.35, 'Z1': 0.25, 'G1': 0.25, 'Z4': 0.12, 'Z5': 0.08}


def main():
    for d in ('step', 'stl', 'step_ensambles'):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    resumen = []
    prox = PX.generar_step(os.path.join(OUT, 'step'))
    for k, (ruta, n) in prox.items():
        step_out.RAW_STEP[k] = ruta
    for key, fn, args, grupo in IMPRESAS:
        t = time.time()
        p = fn(*args)
        if getattr(p, 'step_externo', None):
            ns = 2
        else:
            ns = write_part(os.path.join(OUT, 'step', p.name + '.step'), p)
        res = 0.6 if RAPIDO else RES.get(key, 0.2)
        v, f = part_mesh(p, res=res)
        write_stl(os.path.join(OUT, 'stl', p.name + '.stl'), v, f, p.name)
        np.savez_compressed(os.path.join(OUT, 'stl', p.name + '.npz'), v=v.astype(np.float32), f=f.astype(np.int32))
        vol = p.volume()
        dens = 1.21 if p.material.startswith('TPU') else 1.05
        resumen.append(dict(clave=key, pieza=p.name, desc=p.desc, grupo=grupo, material=p.material, cantidad=p.qty,
                            solidos=ns, vol_cm3=round(vol, 2), masa_maciza_g=round(vol * dens, 1),
                            vol_malla_cm3=round(mesh_volume(v, f) / 1000, 2),
                            caja=[[round(x, 1) for x in v.min(0)], [round(x, 1) for x in v.max(0)]]))
        print(f'{p.name:28s} {ns:3d} sólidos  {vol:7.2f} cm3  malla {mesh_volume(v, f) / 1000:7.2f}  {time.time() - t:5.1f}s', flush=True)
    json.dump(resumen, open(os.path.join(OUT, 'resumen_piezas.json'), 'w'), indent=1, ensure_ascii=False)
    # ensambles
    cat = Cat()
    inst, k = robot(75.0, 210.0, zpos=0.0, abre=20.0, contexto=False, cat=cat)
    write_assembly(os.path.join(OUT, 'step_ensambles', 'ROBOT_5B_completo.step'), 'ROBOT_5B_completo',
                   [(p, R, t, n) for p, R, t, n in inst])
    # efector solo: distales + efector, con el efector en el origen
    Pz_ = k['P']
    sub = [x for x in inst if x[3] in ('distal izq', 'distal der', 'tapa canal distal izq', 'tapa canal distal der', 'IMU BNO055')] + \
          efector(cat, Pz_, k['phL'], 0.0, 20.0)
    sub = [x for x in sub]
    # sacar duplicados de efector (robot ya los incluía): usar solo los de la segunda lista
    names = set()
    final = []
    for p, R, t, n in sub:
        if n in names:
            continue
        names.add(n); final.append((p, R, t - np.array([Pz_[0], Pz_[1], 0.0]), n))
    write_assembly(os.path.join(OUT, 'step_ensambles', 'EFECTOR_ensamble.step'), 'EFECTOR_ensamble', final)
    print('pose', {kk: (np.round(vv, 2).tolist() if hasattr(vv, '__len__') else round(vv, 2)) for kk, vv in k.items()})


if __name__ == '__main__':
    main()
