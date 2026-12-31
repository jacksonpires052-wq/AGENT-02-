# assa o Villa Creta. uso: python3 tudo.py -- RES_AP AM_AP RES_FORA AM_FORA [quais...]
import sys,os,json,warnings; os.environ['MPLBACKEND']='Agg'; sys.path[:0]=[os.getcwd()+'/lib',os.getcwd()]; import numpy as np; warnings.filterwarnings('ignore')
from motor import *; import assa as A, aptos, nav, fora
AR=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; ra,aa,rf,af=map(int,AR[:4]); Q=AR[4:]; quer=lambda n:not Q or n in Q
for k in aptos.P:
    if not quer(k): continue
    c,i=aptos.monta(k); r=A.assa('ap_'+k,c,ra,aa); grava('ap_'+k+'.bin',c,*r,extra=dict(luz=2.6,nav=nav.nav(k,i)))
SOL=(32,32,4.2,2.5); CE=dict(sol=SOL,ceu=.85,cor_ceu=(.80,.86,1.0),escala=4.5,fora=()); NO=dict(sol=None,ceu=.045,cor_ceu=(.45,.6,1.),escala=1.5,fora=())
def simples(c): UV=[np.zeros(r[0].shape[:2]+(2,)) for r in c.R]; return malha(c,UV)
def junta(L):
    V=[];J=[];C=[];n=0
    for v,j,c in L: V.append(v); J.append(j+n); C.append(c); n+=len(v)
    return np.concatenate(V),np.concatenate(J),np.concatenate(C)
tc,un=fora.torre(); lc=fora.lazer(); TM=simples(tc); LM=simples(lc); inv=lambda I:I[:,[0,3,2,1]]
mod={k:simples(f()) for k,f in fora.MOD.items()}; PO=fora.onde(); inst=[]
for k,L in PO.items():
    for p in L: m=mod[k]; inst.append((fora.pose(m[0],*p),inv(m[4]),m[2]))
TO=(fora.pose(TM[0],*fora.T1),inv(TM[4]),TM[2]); lz=(LM[0],inv(LM[4]),LM[2]); W=62.
pl=(np.array([[-W*4,-W*4,-.02],[W*4,-W*4,-.02],[W*4,W*4,-.02],[-W*4,W*4,-.02]]),np.array([[0,3,2,1]]),np.array([[.48,.5,.42,0]]*4))
for sf,K in (('',CE),('n',dict(NO,luzes=fora.luzes()))):
    if quer('torre'+sf):
        r=A.assa('t1',tc,rf*2,af,extra=junta([lz,pl]+inst),pose=fora.T1,saida='t1'+sf,**K)
        if not sf: grava('torre.bin',tc,*r,extra=dict(luz=4.5))
    if quer('lazer'+sf):
        r=A.assa('lazer',lc,rf,af,extra=junta([TO,pl]+inst),saida='lazer'+sf,**K)
        if not sf: grava('lazer.bin',lc,*r,extra=dict(luz=4.5))
    if quer('chao'+sf): c=Cena(); c.quad((-W,-W,0),(W,-W,0),(W,W,0),(-W,W,0),(.48,.5,.42)); A.assa('chao_luz',c,rf,af,extra=junta([TO,lz]+inst),saida='chao_luz'+sf,**K)
for k,f in fora.MOD.items(): c=f(); grava('m_'+k+'.bin',c,*mod[k])
json.dump(dict(t=[fora.T1],i=PO,un=[[f,tp,[round(v,2) for v in p.bounds]] for f,tp,h,p in un],tx=[*fora.PX(*fora.TX[:2]),*fora.PX(*fora.TX[2:])],w=W,ln=1.5),open('cena.json','w'),separators=(',',':'))
fora.chao()
from PIL import Image; import glob
for f in glob.glob('*.png'):
    if f[:2] in ('t1','la','ch','ap') : Image.open(f).save(f[:-3]+'webp',quality=84,method=6)
print('PRONTO')
