# tira construcao que cai em cima de rua (idempotente)
import json,base64,numpy as np,math
from shapely.geometry import LineString,Point
from shapely import STRtree,points
c=json.load(open('cid/cidade.json')); PR=json.load(open('cid/pred.json')); N=PR['n']; b=base64.b64decode(PR['d'])
X=np.frombuffer(b,np.int16,N,0); Z=np.frombuffer(b,np.int16,N,N*2); Wd=np.frombuffer(b,np.uint8,N,N*4); Ld=np.frombuffer(b,np.uint8,N,N*5); A=np.frombuffer(b,np.uint8,N,N*6); H=np.frombuffer(b,np.uint8,N,N*7); B=np.frombuffer(b,np.uint16,N,N*8)
LG=[3.1,3.75,4.75,5.75]; L=[];W=[]
for r in c['r']:
    P=[(r[1],r[2])]
    for i in range(3,len(r),2): P.append((P[-1][0]+r[i],P[-1][1]+r[i+1]))
    if len(P)>1: L.append(LineString(P)); W.append(LG[r[0]])
W=np.array(W); t=STRtree(L); pts=points(X/2,Z/2); m=np.minimum(Wd,Ld)*.5
i,j=t.query(pts,predicate='dwithin',distance=14)   # pares ponto-rua proximos
d=np.array([L[b_].distance(pts[a]) for a,b_ in zip(i,j)]); tira=np.zeros(N,bool); ruim=d<W[j]+np.minimum(m[i]*.47,5.5); tira[i[ruim]]=True
k=~tira; print('construcoes',N,'tiradas',int(tira.sum()))
buf=X[k].tobytes()+Z[k].tobytes()+Wd[k].tobytes()+Ld[k].tobytes()+A[k].tobytes()+H[k].tobytes()+B[k].tobytes()
json.dump({'n':int(k.sum()),'d':base64.b64encode(buf).decode()},open('cid/pred.json','w'))
