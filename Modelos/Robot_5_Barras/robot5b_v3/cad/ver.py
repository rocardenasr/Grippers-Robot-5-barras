import sys, numpy as np, cv2
sys.path.insert(0,'.')
import piezas as Pz
from malla import part_mesh
from render import render, label
names=sys.argv[2:]; out=sys.argv[1]
tiles=[]
for n in names:
    args=()
    if ':' in n: n,a=n.split(':'); args=(a,)
    p=getattr(Pz,n)(*args)
    v,f=part_mesh(p,res=0.5)
    for az,el in ((-60,35),(120,-30)):
        img,_,_=render([(v,f,tuple(int(255*c) for c in p.color))],az=az,el=el,W=900,H=650)
        label(img,f'{p.name} ({az},{el})',(10,28),0.7); tiles.append(img)
while len(tiles)%2: tiles.append(np.full_like(tiles[0],250))
sheet=np.vstack([np.hstack(tiles[i:i+2]) for i in range(0,len(tiles),2)])
cv2.imwrite(out,sheet)
