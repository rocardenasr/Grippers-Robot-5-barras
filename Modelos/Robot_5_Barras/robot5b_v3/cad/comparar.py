import sys; sys.path.insert(0,'.')
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
from geom2d import loop_points, circle, A, P
import piezas as Pz
from parametros import *
# contorno actual (Slave2v3, exacto del STEP)
fc=np.array([830.3659,135.0203]); fr=816.6057
act=[A(P(-25,0),P(25,0),(0,0),25,True),A(P(25,0),P(14.9122,178.3797),fc,fr,False),
     A(P(14.9122,178.3797),P(-14.9122,178.3797),(0,180),15,True),A(P(-14.9122,178.3797),P(-25,0),fc*np.array([-1,1]),fr,False)]
fig=plt.figure(figsize=(15,9.2))
gs=fig.add_gridspec(1,2,width_ratios=[1,1.35])
ax=fig.add_subplot(gs[0])
def dib(loop,**k):
    p=loop_points(loop,0.05); ax.fill(p[:,0],p[:,1],**k)
dib(act,fc='none',ec='#888',lw=2,ls='--',label='Actual (Slave2v3, los dos distales iguales)')
dib(Pz.contorno_distal_izq(),fc='#4a78b8',alpha=0.25,ec='#2f5a96',lw=1.8,label='Nuevo distal izquierdo (arriba)')
dib(Pz.contorno_distal_der(),fc='#ee8c28',alpha=0.18,ec='#c96a0e',lw=1.8,label='Nuevo distal derecho (abajo)')
for r,c,t in ((8.05,'#888','rodamiento actual Ø16'),(18.6,'#c96a0e','2 × 6805 Ø37'),(12.48,'#2f5a96','manga Ø25')):
    th=np.linspace(0,2*np.pi,200); ax.plot(r*np.cos(th),180+r*np.sin(th),color=c,lw=1.3)
a=ARIETE/2+0.15; ax.add_patch(Rectangle((-a,180-a),2*a,2*a,fc='#bbb',ec='#555',lw=1))
ax.text(0,180,'ariete',ha='center',va='center',fontsize=8)
ax.set_xlim(-40,40); ax.set_ylim(70,212); ax.set_aspect('equal'); ax.grid(alpha=.25)
ax.set_title('Vista superior del extremo del efector (mm)',fontsize=12,loc='left')
ax.legend(loc='upper center',fontsize=8.5,frameon=False,bbox_to_anchor=(0.5,-0.06),ncol=1)
ax.annotate('Ø30 → Ø46 / Ø52',xy=(24,182),xytext=(27,150),fontsize=9,arrowprops=dict(arrowstyle='->',color='#444'))
ax.annotate('cintura: el eslabón se angosta\ny vuelve a abrir en el extremo',xy=(-17,100),xytext=(-39,78),fontsize=8.5,arrowprops=dict(arrowstyle='->',color='#444'))
# corte lateral
b=fig.add_subplot(gs[1])
def R(x0,x1,z0,z1,c,ec='#333',a=1,h=None):
    b.add_patch(Rectangle((x0,z0),x1-x0,z1-z0,fc=c,ec=ec,lw=0.8,alpha=a,hatch=h))
# actual (izquierda, centrado en x=-60)
o=-62
R(o-45,o-8.05,22,34,'#ddd'); R(o+8.05,o+15,22,34,'#ddd')
R(o-45,o-8.05,35,47,'#ccc'); R(o+8.05,o+15,35,47,'#ccc')
R(o-4,o+4,18,51,'#999')
b.text(o-15,52.5,'Actual (aprox.)',ha='center',fontsize=11,weight='bold')
b.text(o-26,28,'distal der',ha='center',fontsize=8); b.text(o-26,41,'distal izq',ha='center',fontsize=8)
b.text(o,10,'eje Ø8 en\nrodamientos Ø16',ha='center',va='top',fontsize=8)
# nuevo (derecha, centrado en x=+40)
o=40
c1,c2,c3='#f2b26b','#8fb0dc','#bbb'
R(o-60,o-23,22,34,c1); R(o-23,o-18.6,19,34,c1); R(o+18.6,o+23,19,34,c1)      # distal der + ojo
R(o-18.6,o-12.5,19,26,'#777'); R(o+12.5,o+18.6,19,26,'#777'); R(o-18.6,o+18.6,26,27,'none',ec='none')
R(o-18.6,o-12.5,27,34,'#777'); R(o+12.5,o+18.6,27,34,'#777')
R(o-18.6,o-16.6,26,27,c1); R(o+16.6,o+18.6,26,27,c1)
R(o-60,o-26,35,47,c2); R(o-26,o-6.65,35,47,c2); R(o+6.65,o+26,35,47,c2)       # distal izq
R(o-12.48,o-6.65,16,35,c2); R(o+6.65,o+12.48,16,35,c2); R(o-14,o-12.48,34,35,c2); R(o+12.48,o+14,34,35,c2)
R(o-14.2,o-6.65,13,16,'#e08a2e'); R(o+6.65,o+14.2,13,16,'#e08a2e'); R(o-14.2,o-12.6,16,19,'#e08a2e'); R(o+12.6,o+14.2,16,19,'#e08a2e')
R(o-6.35,o+6.35,-1,106,c3,a=.9)                                                  # ariete
R(o-16.5,o-12.6,47,121,'#e9a25a'); R(o+12.6,o+16.5,47,121,'#e9a25a'); R(o-26,o+26,47,51,'#e9a25a',a=.6)
R(o-11.5,o+11.5,98,110,'#e08a2e'); R(o-4,o+4,45.5,145.5,'#8a8a8a',a=.8)
R(o-16.5,o+16.5,121,129,'#e9a25a')
R(o-22,o+22,-6,-1,'#e08a2e')
b.text(o,152,'Nuevo',ha='center',fontsize=11,weight='bold')
lab=[(o+30,28,'distal der: ojo Ø46 con 2 × 6805'),(o+30,41,'distal izq + manga Ø25 hacia abajo'),(o+30,15.5,'collar (precarga)'),
     (o+30,85,'torre del eje Z'),(o+30,104,'tapa del ariete + tuerca T8'),(o+30,125,'608 + polea GT2 encima'),(o+30,-3.5,'brida → garra'),(o+30,65,'ariete 1/2" (sube y baja 50 mm)')]
for x,z,t in lab: b.text(x,z,t,fontsize=8.5,va='center')
b.set_xlim(-115,135); b.set_ylim(-10,158); b.set_aspect('equal'); b.axhline(0,color='#aaa',lw=.6,ls=':')
b.set_xlabel('mm (corte por el eje del efector)'); b.set_ylabel('z [mm] desde la cara de los acoples')
b.set_title('Corte lateral del efector',fontsize=12,loc='left')
fig.tight_layout(); fig.savefig('../render/comparacion_efector.png',dpi=130)
