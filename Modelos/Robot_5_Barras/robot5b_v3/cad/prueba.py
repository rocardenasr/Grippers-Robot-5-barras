import sys, time, numpy as np
sys.path.insert(0,'.')
import piezas as Pz
from step_out import write_part
names = sys.argv[1:] or ['proximal_derecho','proximal_izquierdo','tapa_proximal','distal_izquierdo','tapa_distal','distal_derecho','collar_manga',
        'tapa_codo_inferior','tapa_codo_superior','torre_z','tapa_ariete','brida_garra','base_garra','dedo_finray']
for n in names:
    t=time.time()
    p=getattr(Pz,n)()
    ns=0
    for b in p.bodies:
        sl=b.slabs()
        ns+=sum(len(i) for _,_,i in sl)
    print(f'{p.name:28s} cuerpos={len(p.bodies)} solidos={ns:3d} vol={p.volume():7.2f} cm3  {time.time()-t:.1f}s')
