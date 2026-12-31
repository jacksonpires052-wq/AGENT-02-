# noite do Zafira, na placa. roda dentro da pasta do zafira. uso: python3 noite_z.py -- RES AM [quais]
import sys,os,warnings; os.environ['MPLBACKEND']='Agg'; sys.path[:0]=[os.getcwd()+'/lib',os.getcwd()]; import numpy as np; warnings.filterwarnings('ignore')
from motor import *; import assa as A, fora
AR=sys.argv[sys.argv.index('--')+1:]; rf,af=int(AR[0]),int(AR[1]); Q=AR[2:]; quer=lambda n:not Q or n in Q
QT=(1.,.72,.42); BR=(1.,.93,.82); L=[]
def a(x,y,z,w,c=QT,r=.12): L.append((*fora.PX(x,y),z,w*.42,c,r))
for q,w in [(q,912) for q in range(330,790,75)]+[(783,z) for z in range(200,900,115)]+[(921,z) for z in range(160,840,115)]+[(477,z) for z in range(160,600,140)]: a(q+10,w,5.9,2400)
for x in (172,197,222,247,272,297):
    for y in (1052,1078): a(x,y,3.6,420)
for x in range(180,300,30): a(x,1110,3.4,300)
for x in range(330,560,38): a(x,1062,.4,170); a(x,972,2.6,260)
for x in range(600,750,36): a(x,960,3.,500,BR)
for x,y in ((400,1010),(450,1015),(500,1020),(350,1010)): a(x,y,.5,420,(.35,.85,1.),.2)
for x in range(320,700,38): a(x,690,.3,150); a(x,836,.3,150)
for y in range(170,560,40): a(556,y,.3,150); a(706,y,.3,150)
for p,q in fora.AV[::5]:
    if -350<p<1200: a(p,q-44,8.,2600,BR,.2)
CE=dict(sol=None,ceu=.045,cor_ceu=(.45,.6,1.),escala=1.5,fora=(),luzes=L)
simples=lambda c: malha(c,[np.zeros(r[0].shape[:2]+(2,)) for r in c.R])
def junta(L):
    V=[];J=[];C=[];n=0
    for v,j,c in L: V.append(v); J.append(j+n); C.append(c); n+=len(v)
    return np.concatenate(V),np.concatenate(J),np.concatenate(C)
tc,un=fora.torre(); lc=fora.lazer(); TM=simples(tc); LM=simples(lc); inv=lambda I:I[:,[0,3,2,1]]; mod={k:simples(f()) for k,f in fora.MOD.items()}; inst=[]
for k,M in fora.onde().items():
    for p in M:
        if k=='arv' and np.hypot(p[0],p[1])>120: continue
        m=mod[k]; inst.append((fora.pose(m[0],*p),inv(m[4]),m[2]))
b=lambda T:(fora.pose(TM[0],*T),inv(TM[4]),TM[2]); lz=(LM[0],inv(LM[4]),LM[2]); W=75.
pl=(np.array([[-W*4,-W*4,-.02],[W*4,-W*4,-.02],[W*4,W*4,-.02],[-W*4,W*4,-.02]]),np.array([[0,3,2,1]]),np.array([[.48,.5,.42,0]]*4))
for n,T,o in (('t1',fora.T1,fora.T2),('t2',fora.T2,fora.T1)):
    if quer(n): A.assa(n,tc,rf,af,extra=junta([b(o),lz,pl]+inst),pose=T,saida=n+'n',**CE)
if quer('lazer'): A.assa('lazer',lc,rf,af,extra=junta([b(fora.T1),b(fora.T2),pl]+inst),saida='lazern',**CE)
if quer('chao'): c=Cena(); c.quad((-W,-W,0),(W,-W,0),(W,W,0),(-W,W,0),(.48,.5,.42)); A.assa('chao_luz',c,rf,af,extra=junta([b(fora.T1),b(fora.T2),lz]+inst),saida='chao_luzn',**CE)
from PIL import Image
for f in ('t1n','t2n','lazern','chao_luzn'):
    if os.path.exists(f+'.png'): Image.open(f+'.png').save('z_'+f+'.webp',quality=84,method=6)
print('PRONTO')
