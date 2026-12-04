import os, json, numpy as np, cv2
from render import render, label
OUT='..'
res=json.load(open('../resumen_piezas.json'))
tiles=[]
for r in res:
    d=np.load(f"../stl/{r['pieza']}.npz"); v=d['v'].astype(float); f=d['f']
    col=(40,40,45) if 'TPU' in r['material'] else ((235,140,40) if r['grupo']=='Efector' or 'brazo' in r['pieza'] else ((40,130,80) if r['grupo']=='Utillaje' else (75,120,185)))
    img,_,_=render([(v,f,col)],az=-55,el=35,W=700,H=520)
    label(img,r['pieza'],(10,28),0.62)
    tiles.append(img)
while len(tiles)%3: tiles.append(np.full_like(tiles[0],250))
sheet=np.vstack([np.hstack(tiles[i:i+3]) for i in range(0,len(tiles),3)])
cv2.imwrite('../render/v10_piezas.png',cv2.resize(sheet,None,fx=0.75,fy=0.75,interpolation=cv2.INTER_AREA))
print(sheet.shape)
