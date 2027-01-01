# assa as plantas dos lancamentos. uso: python3 tudo.py -- RES AMOSTRAS SAIDA [quais...]
import sys,os,json,warnings,glob,time; sys.path[:0]=[os.getcwd()+'/lib',os.getcwd()]; warnings.filterwarnings('ignore')
from motor import *; import assa as A, aptos, nav
from PIL import Image
AR=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; R,AM,S=int(AR[0]),int(AR[1]),AR[2]; Q=AR[3:]; os.makedirs(S,exist_ok=True); t=time.time()
for k in aptos.P:
    if Q and k not in Q: continue
    c,i=aptos.monta(k); r=A.assa('ap_'+k,c,R*3//2 if k[:2]=='ap' else R,AM); grava(S+'/ap_'+k+'.bin',c,*r,extra=dict(luz=2.6,nav=nav.nav(k,i)))
    Image.open('ap_'+k+'.png').save(S+'/ap_'+k+'.webp',quality=84,method=6); print('PRONTO',k,round(time.time()-t),'s',flush=True)
print('PRONTO TUDO')
