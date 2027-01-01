import json,math,sys,collections
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
D=json.load(open(sys.argv[1]))
def ab(r,o=1):
    x=z=0;Q=[]
    for i in range(o,len(r)-1,2): x+=r[i];z+=r[i+1];Q.append((x,z))
    return Q
R=[(r[0],ab(r)) for r in D['r']]; V=[(k,[(a[i]/10,a[i+1]/10,a[i+2]/10) for i in range(0,len(a),3)]) for k,a in D['vd']]
LR=[LineString(p) for k,p in R]; T=STRtree(LR); LV=[LineString([q[:2] for q in p]) for k,p in V]
c=collections.Counter(); out=[]
for iv,(k,p) in enumerate(V):
    for P in (p,p[::-1]):
        e=P[0]; E=Point(e[:2]); 
        # direcao para fora
        j=next((i for i in range(1,len(P)) if math.dist(P[i][:2],e[:2])>4),len(P)-1); u=(e[0]-P[j][0],e[1]-P[j][1]); l=math.hypot(*u) or 1; u=(u[0]/l,u[1]/l)
        best=None
        for i in T.query(E.buffer(12)):
            kk,q=R[i]
            for Q in (q,q[::-1]):
                v=(Q[1][0]-Q[0][0],Q[1][1]-Q[0][1]); m=math.hypot(*v) or 1; co=(v[0]*u[0]+v[1]*u[1])/m; d=math.dist(Q[0],e[:2])
                if d<12 and co>.8:
                    w=(Q[0][0]-e[0],Q[0][1]-e[1]); al=w[0]*u[0]+w[1]*u[1]; la=-w[0]*u[1]+w[1]*u[0]
                    if not best or d<best[0]: best=(d,al,la,co,kk,int(i))
        perto=min((LR[i].distance(E) for i in T.query(E.buffer(12))),default=99)
        out.append((iv,k,e,best,perto))
        c['alta' if e[2]>.3 else 'sem par, rua a %s'%('<1' if perto<1 else '<5' if perto<5 else '>5') if not best else 'fresta>0.5' if best[1]>.5 else 'ok/sobrepoe']+=1
        if best and e[2]<=.3: c['lateral>0.6']+=abs(best[2])>.6; c['classe dif']+=best[4]!=k; c['angulo>8']+=best[3]<.99
print(len(V),dict(c))
if len(sys.argv)>2:
    for o in out: print(o)
