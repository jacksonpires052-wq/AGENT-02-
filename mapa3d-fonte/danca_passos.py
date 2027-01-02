# direcao dos ossos por quadro (pose.json vem do MediaPipe Pose) -> mapa3d/dentro/danca.bin. uso: danca_passos.py pose.json FPS INI FIM BPM
import json,sys,numpy as np
from scipy.ndimage import gaussian_filter1d as gs
P=json.load(open(sys.argv[1])); F=int(sys.argv[2]); a,b=int(float(sys.argv[3])*F),int(float(sys.argv[4])*F); bpm=float(sys.argv[5]); ok=[i for i,p in enumerate(P) if p]
W=np.array([[q[:3] for q in P[min(ok,key=lambda j:abs(j-i))][0]] for i in range(len(P))]); I=np.array([P[min(ok,key=lambda j:abs(j-i))][1] for i in range(len(P))]); print('sem pose',len(P)-len(ok))
W=W*[1,-1,-.8]; W=gs(W,.9,axis=0)[a:b]; x=gs((I[:,23,0]+I[:,24,0])/2,3)[a:b]; p=lambda i:W[:,i]; m=lambda i,j:(p(i)+p(j))/2
h,s=m(23,24),m(11,12); o=m(7,8); S=[p(23)-h,s-h,p(11)-s,(o-s)*[1,1,.45]+[0,.05,0],p(0)-o+[0,.03,0],p(13)-p(11),p(15)-p(13),p(14)-p(12),p(16)-p(14),p(25)-p(23),p(27)-p(25),p(31)-p(27),p(26)-p(24),p(28)-p(26),p(32)-p(28)]
S=np.stack(S,1); S/=np.linalg.norm(S,axis=2,keepdims=True); n=F//2                # volta ao comeco sem pulo
for i in range(n): u=(i+1)/(n+1); u=u*u*(3-2*u); S[-n+i]=S[-n+i]*(1-u)+S[0]*u; x[-n+i]=x[-n+i]*(1-u)+x[0]*u
S/=np.linalg.norm(S,axis=2,keepdims=True); x=np.clip((x-np.median(x))*1.3,-.45,.45); D=np.round(S*127).astype('i1'); N=len(D)
open('../mapa3d/dentro/danca.bin','wb').write(np.array([N,F,15,round(bpm*10)],'<u2').tobytes()+D.tobytes()+np.round(x*100).astype('i1').tobytes()); print(N,N/F,'s')
