import json,base64,math,numpy as np
from shapely.geometry import LineString,Point,Polygon
from shapely import STRtree,points
LG=[3.1,3.75,4.75,5.75]
def le(d):
    c=json.load(open(d+'/cidade/cidade.json')); L=[];W=[]
    e=c.get('rx',1)
    for q,r in enumerate(c['r']):
        x=z=0;P=[]
        for i in range(1,len(r)-1,2): x+=r[i];z+=r[i+1];P.append((x/e,z/e))
        if len(P)>1: L.append(LineString(P));W.append(c['ra'][q][0]/20 if e>1 else LG[r[0]])
    for k,a,*_ in c['vd']: L.append(LineString([(a[i]/10,a[i+1]/10) for i in range(0,len(a),3)]));W.append(LG[k])
    return c,L,np.array(W)
nm=json.load(open('antes/cidade/nomes.json'))['r']; np_=[(q[i],q[i+1]) for q in nm for i in range(1,len(q),3)]
for d in('antes','depois'):
    c,L,W=le(d); t=STRtree(L); D=np.array([L[t.nearest(Point(p))].distance(Point(p)) for p in np_]); print(d,'nomes',len(D),'a mais de 3 m do eixo',int((D>3).sum()),'km pista',round(sum(l.length for l in L)/1000,1))
