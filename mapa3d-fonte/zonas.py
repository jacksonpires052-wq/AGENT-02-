# contorno de cada zona: bairros da zona + vazios pelo bairro mais perto
import json,numpy as np
from shapely.geometry import Polygon,MultiPoint,Point
from shapely.ops import unary_union
from shapely import voronoi_polygons,STRtree
c=json.load(open('cid/cidade.json'))
def ab(a):
    P=[];x=z=0
    for i in range(0,len(a),2): x+=a[i];z+=a[i+1];P.append((x,z))
    return P
L=json.load(open('lim.json')) if not c.get('lim') else ab(c['lim']); lim=Polygon(L).buffer(0); print('lim km2',lim.area/1e6)
B=[(b[3],Polygon(ab(b[4])).buffer(0)) for b in c['b']]
S=[];Zs=[]
for z,p in B:
    for g in (p.geoms if hasattr(p,'geoms') else [p]):
        e=g.exterior; n=max(4,int(e.length/90))
        for i in range(n): q=e.interpolate(i/n,normalized=True); S.append((round(q.x),round(q.y))); Zs.append(z)
d={}
for s,z in zip(S,Zs): d.setdefault(s,z)
pts=list(d); V=list(voronoi_polygons(MultiPoint(pts),extend_to=lim.envelope.buffer(3000)).geoms); t=STRtree([Point(p) for p in pts]); R=[[] for _ in range(6)]
for v in V: i=t.query(v,predicate='contains'); R[d[pts[i[0]]]].append(v)
U=[unary_union([p for z,p in B if z==k]) for k in range(6)]; out=[]
for k in range(6):
    g=unary_union(R[k]).difference(unary_union([U[j] for j in range(6) if j!=k])).union(U[k]).intersection(lim).buffer(25).buffer(-50).buffer(25)
    P=sorted(g.geoms,key=lambda q:-q.area) if hasattr(g,'geoms') else [g]
    print(k,round(g.area/1e6,1),'partes',[round(p.area/1e6,2) for p in P[:5]],'furos',len(P[0].interiors)); W=[]
    for w in P:
        if w.area<2.5e5: continue
        q=Polygon(w.exterior).simplify(14); o=[];x=z=0
        for a,b in list(q.exterior.coords)[:-1]: a,b=round(a),round(b); o+= [a-x,b-z]; x,z=a,b
        W.append(o)
    out.append(W)
c['zp']=out; json.dump(c,open('cid/cidade.json','w'),ensure_ascii=False,separators=(',',':')); print([[len(o)//2 for o in w] for w in out])
