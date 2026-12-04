import sys; sys.path.insert(0,'.')
import piezas as Pz
from step_out import write_part
from verificar_step import check
import os
os.makedirs('../step',exist_ok=True)
names = sys.argv[1:]
for n in names:
    args=()
    if ':' in n: n,a=n.split(':'); args=(a,)
    p=getattr(Pz,n)(*args)
    path=f'../step/{p.name}.step'
    write_part(path,p)
    ns,v,pr=check(path)
    print(f'{p.name:28s} solidos={ns:3d}  vol STEP={v:8.3f}  vol modelo={p.volume():8.3f}  problemas={len(pr)}  {os.path.getsize(path)//1024} kB')
    for x in pr[:5]: print('   ',x)
