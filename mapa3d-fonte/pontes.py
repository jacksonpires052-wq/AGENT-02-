# viadutos e pontes de Sorocaba: tira do chao o trecho certo e gera o perfil de altura (dados OSM)
import json,math,collections,sys
from shapely.geometry import LineString,Point,Polygon
from shapely.strtree import STRtree
from shapely.ops import unary_union
KX=111320*math.cos(math.radians(23.4925))*1.0012;KY=110750
P=lambda g:[(round((p['lon']+47.445)*KX,1),round((-23.4925-p['lat'])*KY,1)) for p in g]
W={'motorway':3,'trunk':3,'primary':3,'secondary':2,'tertiary':2}
A=[e for e in json.load(open('av.e.json')) if e.get('geometry') and 'highway' in e['tags']]; Ru=[e for e in json.load(open('ruas.e.json')) if e.get('geometry')]
vg=[e for e in json.load(open('verde.e.json')) if e.get('geometry')]; rail=[P(e['geometry']) for e in vg if e.get('tags',{}).get('railway')=='rail']; agua=[P(e['geometry']) for e in vg if e.get('tags',{}).get('waterway') in('river','stream','canal')]
C=json.load(open('cidade_v38.json')) if len(sys.argv)<2 else json.load(open(sys.argv[1]))
def ab(r,o=1):
    x,z=r[o],r[o+1];Q=[(x,z)]
    for i in range(o+2,len(r)-1,2): x+=r[i];z+=r[i+1];Q.append((x,z))
    return Q
LG=[Polygon(ab(w[1],0)).buffer(0) for w in C['w'] if not w[0] and len(w[1])>5]
ways=[dict(p=P(e['geometry']),t=e['tags'],k=W.get(e['tags']['highway'].replace('_link',''),2),b=e['tags'].get('bridge') not in(None,'no'),i=i) for i,e in enumerate(A)]
chao=[P(e['geometry']) for e in Ru]
grau=collections.Counter(); nos=collections.defaultdict(list)
for w in ways:
    for j,q in enumerate(w['p']): grau[q]+=1 if j in(0,len(w['p'])-1) else 2; nos[q].append(w['i'])
for p in chao:
    for j,q in enumerate(p): grau[q]+=1 if j in(0,len(p)-1) else 2
base=[LineString(w['p']) for w in ways if not w['b'] and len(w['p'])>1]+[LineString(p) for p in chao if len(p)>1]; nb=len(base); base+=[LineString(p) for p in rail if len(p)>1]; nr=len(base); base+=[LineString(p) for p in agua if len(p)>1]+LG; T=STRtree(base)
d=math.dist; un=lambda a,b:((b[0]-a[0])/(d(a,b) or 1),(b[1]-a[1])/(d(a,b) or 1))
def segue(ponta,dire,ig,lim=95):
    o=[];tot=0;cur=ponta;ig={ig}
    for _ in range(8):
        m=None
        for i in nos[cur]:
            w=ways[i]
            if i in ig or w['b']: continue
            for q in (w['p'],w['p'][::-1]):
                if q[0]==cur and len(q)>1:
                    u=un(q[0],q[1]); c=u[0]*dire[0]+u[1]*dire[1]
                    if c>.86 and(not m or c>m[0]): m=(c,i,q)
        if not m: break
        for a,b in zip(m[2],m[2][1:]):
            l=d(a,b)
            if tot+l>=lim: k=(lim-tot)/l; o.append((a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)); return o
            tot+=l;o.append(b)
            if grau[b]>=3 and tot>18: return o
        ig.add(m[1]); cur=m[2][-1]; dire=un(m[2][-2],m[2][-1])
    return o
# junta pontes emendadas
Bs=[w for w in ways if w['b'] and len(w['p'])>1]; usado=set(); cad=[]
for w in Bs:
    if w['i'] in usado: continue
    usado.add(w['i']); p=list(w['p']); mud=True
    while mud:
        mud=False
        for v in Bs:
            if v['i'] in usado: continue
            for q in (v['p'],v['p'][::-1]):
                if q[0]==p[-1] and sum(a*b for a,b in zip(un(p[-2],p[-1]),un(q[0],q[1])))>.8: p+=q[1:]; usado.add(v['i']); mud=True; break
                if q[-1]==p[0] and sum(a*b for a,b in zip(un(q[-2],q[-1]),un(p[0],p[1])))>.8: p=q[:-1]+p; usado.add(v['i']); mud=True; break
            if mud: break
    cad.append((w,p))
sm=lambda x:(lambda x:x*x*(3-2*x))(max(0,min(1,x)))
VD=[];elev={}
for w,p in cad:
    L=LineString(p); cr=[];via=False
    for j in T.query(L):
        g=base[j]; x=L.intersection(g)
        if x.is_empty: continue
        if j<nr and (x.distance(Point(p[0]))<1.5 or x.distance(Point(p[-1]))<1.5): continue
        for h in (x.geoms if hasattr(x,'geoms') else [x]):
            cs=[L.project(Point(c)) for c in h.coords]; cr.append((min(cs),max(cs))); via|=j<nr
    H=7. if via else 1.7
    if not cr:
        if L.length<12: continue
        cr=[(L.length*.3,L.length*.7)]; H=7. if w['t'].get('bridge')=='viaduct' or int(w['t'].get('layer','1').split(';')[0] or 1)>1 else 1.7
    a=segue(p[0],un(p[1],p[0]),w['i']); b=segue(p[-1],un(p[-2],p[-1]),w['i']); q=a[::-1]+p+b; Q=LineString(q); o=Q.project(Point(p[0])); s0=o+min(c[0] for c in cr)-(11 if via else 3); s1=o+max(c[1] for c in cr)+(11 if via else 3)
    N=max(4,int(Q.length/6)); S=sorted({round(i*Q.length/N,1) for i in range(N+1)}|{round(Q.project(Point(c)),1) for c in q}); f=lambda s:sm(s/max(s0,8)) if s<s0 else sm((Q.length-s)/max(Q.length-s1,8)) if s>s1 else 1.
    pts=[]
    for s in S:
        c=Q.interpolate(s); y=H*f(s); pts.append((c.x,c.y,y))
    for c in q: elev[c]=max(elev.get(c,0),H*f(Q.project(Point(c))))
    VD.append(dict(k=w['k'],h=H,p=pts,n=w['t'].get('name',''),r=(round(s0),round(Q.length-s1)),l=round(Q.length),mio=(o,o+L.length)))
# alcas que saem de um trecho alto
nx=0; feitos={id(0)}; dentro=unary_union([LineString([c[:2] for c in v['p']]).buffer(1.2) for v in VD])
for w in ways:
    if w['b']: continue
    for q in (w['p'],w['p'][::-1]):
        y=elev.get(q[0],0)
        if y<1.2 or len(q)<2 or dentro.contains(Point(LineString(q).interpolate(min(9,LineString(q).length*.6)))): continue
        Q=LineString(q); lim=min(Q.length,90); N=max(2,int(lim/6)); VD.append(dict(k=w['k'],h=y,p=[(c.x,c.y,y*(1-sm(i/N))) for i in range(N+1) for c in [Q.interpolate(lim*i/N)]],n='alca '+w['t'].get('name',''),r=(0,0),l=round(lim),mio=(0,0))); nx+=1; break
print('pontes',len(cad),'erguidas',len(VD),'viadutos',sum(v['h']>5 for v in VD),'alcas',nx)
for v in VD:
    if 'Raposo' in v['n'] or 'Comendador Per' in v['n']: print(v['n'],v['k'],v['h'],'rampas',v['r'],v['l'],[tuple(map(round,c)) for c in v['p'][::max(1,len(v['p'])//4)]])
# tira do chao os trechos paralelos ja erguidos
seg=[];
for v in VD:
    for a,b in zip(v['p'],v['p'][1:]): seg.append((LineString([a[:2],b[:2]]),un(a,b)))
S_=STRtree([s[0] for s in seg]); R=[];cort=0
def alto(x,z,u):
    q=Point(x,z)
    return any(seg[j][0].distance(q)<4.5 and abs(seg[j][1][0]*u[0]+seg[j][1][1]*u[1])>.93 for j in S_.query(q.buffer(5)))
def poe(k,Q):
    if len(Q)<2: return
    Q=[(round(x),round(z)) for x,z in LineString(Q).simplify(.8).coords]; o=[k,*Q[0]]
    for a,b in zip(Q,Q[1:]): o+=[b[0]-a[0],b[1]-a[1]]
    R.append(o)
for r in C['r']:
    Q=ab(r); L=LineString(Q)
    if L.length<1 or not len(S_.query(L.buffer(5))): R.append(r); continue
    n=max(1,round(L.length/4)); cur=[]; ds=sorted({i*L.length/n for i in range(n+1)}|{L.project(Point(c)) for c in Q})
    for i,s in enumerate(ds):
        c=L.interpolate(s); a,b=L.interpolate(max(0,s-2)),L.interpolate(min(L.length,s+2)); al=alto(c.x,c.y,un((a.x,a.y),(b.x,b.y)))
        if al: cur.append((c.x,c.y)) if cur else None; poe(r[0],cur) if len(cur)>1 else None; cur=[]; cort+=1
        else:
            if not cur and i: e=L.interpolate(ds[i-1]); cur=[(e.x,e.y)]
            cur.append((c.x,c.y))
    poe(r[0],cur) if len(cur)>1 else None
print('ruas',len(C['r']),'->',len(R),'pontos cortados',cort); C['r']=R
VP=[]; rw=[6.2,7.5,9.5,11.5]; todas=STRtree([LineString([c[:2] for c in v['p']]) for v in VD]); LV=[LineString([c[:2] for c in v['p']]) for v in VD]
for iv,v in enumerate(VD):
    if v['h']<5: continue
    L=LV[iv]; ss=[L.project(Point(c[:2])) for c in v['p']]; s=12.
    while s<L.length-8:
        y=next((c[2] for c,q in zip(v['p'],ss) if q>=s),0); c=L.interpolate(s); a,b=L.interpolate(s-1),L.interpolate(s+1); u=un((a.x,a.y),(b.x,b.y))
        ok=y>4.2 and all(base[j].distance(c)>(8.5 if j<nr else 3) or (base[j].geom_type=='LineString' and base[j].distance(L)>7) for j in T.query(c.buffer(9))) and all(j==iv or LV[j].distance(c)>rw[VD[j]['k']]/2+1 or abs(u[0]*un(LV[j].coords[0],LV[j].coords[-1])[0]+u[1]*un(LV[j].coords[0],LV[j].coords[-1])[1])>.9 for j in todas.query(c.buffer(8)))
        if ok: VP.append([round(c.x*10),round(c.y*10),round(math.degrees(math.atan2(u[1],u[0]))),v['k'],round(y*10)]); s+=20
        else: s+=4
print('pilares',len(VP)); C['vp']=VP
C['vd']=[[v['k'],[round(c*10) for q in v['p'] for c in q]] for v in VD]; json.dump(C,open('cid/cidade.json','w'),ensure_ascii=False,separators=(',',':'))
