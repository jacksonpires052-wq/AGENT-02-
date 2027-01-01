import json,base64,math,numpy as np
from shapely.geometry import LineString,Point,Polygon
from shapely import STRtree,points
LG=[3.1,3.75,4.75,5.75]
def le(d):
    c=json.load(open(d+'/cidade/cidade.json')); L=[];W=[]
    for r in c['r']:
        x=z=0;P=[]
        for i in range(1,len(r)-1,2): x+=r[i];z+=r[i+1];P.append((x,z))
        if len(P)>1: L.append(LineString(P));W.append(LG[r[0]])
    for k,a in c['vd']: L.append(LineString([(a[i]/10,a[i+1]/10) for i in range(0,len(a),3)]));W.append(LG[k])
    return c,L,np.array(W)
PR=json.load(open('antes/cidade/pred.json'));N=PR['n'];b=base64.b64decode(PR['d'])
X=np.frombuffer(b,np.int16,N,0);Z=np.frombuffer(b,np.int16,N,N*2);Wd=np.frombuffer(b,np.uint8,N,N*4);Ld=np.frombuffer(b,np.uint8,N,N*5)
m=np.minimum(Wd,Ld)*.5/2; pts=points(X/2,Z/2); nm=json.load(open('antes/cidade/nomes.json'))['r']; np_=[(q[i],q[i+1]) for q in nm for i in range(1,len(q),3)]
ch={}
for d in('antes','depois'):
    c,L,W=le(d); t=STRtree(L); i,j=t.query(pts,predicate='dwithin',distance=14); dd=np.array([L[q].distance(pts[a]) for a,q in zip(i,j)]); ch[d]=set(i[dd<W[j]+m[i]*.8].tolist())
    D=np.array([L[t.nearest(Point(p))].distance(Point(p)) for p in np_]); print(d,'casa na pista',len(ch[d]),'nomes',len(D),'nome a mais de 3 m do eixo',int((D>3).sum()),'max',round(D.max(),1),'km pista',round(sum(l.length for l in L)/1000,1)); ch[d+'n']=D
n=ch['depois']-ch['antes']; print('casas novas na pista',len(n),[(X[i]/2,Z[i]/2) for i in list(n)[:10]]); print('nomes que pioraram >1m',int((ch['depoisn']>ch['antesn']+1).sum()), [np_[i] for i in np.where(ch['depoisn']>ch['antesn']+1)[0]][:10])
a,b=json.load(open('antes/cidade/cidade.json')),json.load(open('depois/cidade/cidade.json')); print('so mudou',[k for k in b if a.get(k)!=b[k]])
