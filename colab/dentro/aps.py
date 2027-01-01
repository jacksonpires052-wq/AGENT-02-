# so os apartamentos decorados, de qualquer predio. uso (dentro da pasta do predio): aps.py -- RES AMOSTRAS SAIDA
import sys,os,warnings,time; sys.path[:0]=[os.getcwd()+'/lib',os.getcwd()]; warnings.filterwarnings('ignore')
from motor import *; import assa as A, aptos, nav
from PIL import Image
AR=sys.argv[sys.argv.index('--')+1:]; R,AM,S=int(AR[0]),int(AR[1]),AR[2]; os.makedirs(S,exist_ok=True); t=time.time()
for k in aptos.P:
    c,i=aptos.monta(k); r=A.assa('ap_'+k,c,R,AM); grava(S+'/ap_'+k+'.bin',c,*r,extra=dict(luz=2.6,nav=nav.nav(k,i))); Image.open('ap_'+k+'.png').save(S+'/ap_'+k+'.webp',quality=86,method=6); print('PRONTO',k,round(time.time()-t),'s',flush=True)
print('PRONTO TUDO')
