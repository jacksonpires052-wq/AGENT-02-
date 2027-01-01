# viadutos e pontes de Sorocaba: tira do chao o trecho certo e gera o perfil de altura (dados OSM)
import json,math,collections,sys
from shapely.geometry import LineString,Point,Polygon
from shapely.strtree import STRtree
from shapely.ops import unary_union
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pistas; from pistas import P,larg
CW,grau=pistas.le() # todas as ruas do OpenStreetMap, ja com a curva feita
vg=[e for e in json.load(open('verde.e.json')) if e.get('geometry')]; rail=[P(e['geometry']) for e in vg if e.get('tags',{}).get('railway')=='rail']; agua=[P(e['geometry']) for e in vg if e.get('tags',{}).get('waterway') in('river','stream','canal')]
C=json.load(open('cid/cidade.json'))
def ab(r,o=1):
    x,z=r[o],r[o+1];Q=[(x,z)]
    for i in range(o+2,len(r)-1,2): x+=r[i];z+=r[i+1];Q.append((x,z))
    return Q
LG=[Polygon(ab(w[1],0)).buffer(0) for w in C['w'] if not w[0] and len(w[1])>5]
ways=[dict(p=w['p'],t=w['t'],k=w['c']//1000,c=w['c'],b=w['b'],i=i) for i,w in enumerate(w for w in CW if w['t'])]
chao=[w['p'] for w in CW if not w['t']]
nos=collections.defaultdict(list)
for w in ways:
    for q in w['p']: nos[q].append(w['i'])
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
    VD.append(dict(k=w['k'],c=w['c'],h=H,p=pts,n=w['t'].get('name',''),r=(round(s0),round(Q.length-s1)),l=round(Q.length),mio=(o,o+L.length)))
# alcas que saem de um trecho alto
nx=0; feitos={id(0)}; dentro=unary_union([LineString([c[:2] for c in v['p']]).buffer(1.2) for v in VD])
for w in ways:
    if w['b']: continue
    for q in (w['p'],w['p'][::-1]):
        y=elev.get(q[0],0)
        if y<1.2 or len(q)<2 or dentro.contains(Point(LineString(q).interpolate(min(9,LineString(q).length*.6)))): continue
        Q=LineString(q); lim=min(Q.length,90); N=max(2,int(lim/6)); y1=elev.get(q[-1],0) if lim==Q.length else 0; y1=y1 if y1>.3 else 0 # se a alca termina em outra rampa, chega na altura dela
        VD.append(dict(k=w['k'],c=w['c'],h=max(y,y1),p=[(c.x,c.y,y+(y1-y)*sm(i/N)) for i in range(N+1) for c in [Q.interpolate(lim*i/N)]],n='alca '+w['t'].get('name',''),r=(0,0),l=round(lim),mio=(0,0))); nx+=1; break
# dois viadutos seguidos na mesma pista: um descia ao chao no ponto em que o outro ja estava no alto. Vira um so, com a maior altura
def noeixo(L,p,c): # altura do perfil p em cima do ponto c, ou None se c esta fora do eixo
    q=Point(c[:2])
    if L.distance(q)>.6: return None
    s=L.project(q); ac=0
    for a,b in zip(p,p[1:]):
        l=d(a[:2],b[:2])
        if ac+l>=s-1e-6: return a[2]+(b[2]-a[2])*max(0,min(1,(s-ac)/(l or 1)))
        ac+=l
    return p[-1][2]
jun=0; mud=True
while mud:
    mud=False
    for i,v in enumerate(VD):
        for j,w in enumerate(VD):
            if i==j or v['n'].startswith('alca') or w['n'].startswith('alca'): continue
            for p in (v['p'],v['p'][::-1]):
                for q in (w['p'],w['p'][::-1]):
                    if p[-1][2]>.3 or q[0][2]>.3: continue
                    a=LineString([c[:2] for c in p]); b=LineString([c[:2] for c in q])
                    if a.distance(Point(q[0][:2]))>.6 or b.distance(Point(p[-1][:2]))>.6 or a.distance(Point(q[-1][:2]))<5 or b.distance(Point(p[0][:2]))<5: continue
                    k=b.project(Point(p[-1][:2])); m,o=b.interpolate(k-1 if k>1 else 0),b.interpolate(k+1); u,t=un(p[-2],p[-1]),un((m.x,m.y),(o.x,o.y)) # sentido no mesmo ponto (vale em alca de volta inteira)
                    if u[0]*t[0]+u[1]*t[1]<.8: continue
                    s0=a.project(Point(q[0][:2])); A_=[(c[0],c[1],max(c[2],noeixo(b,q,c) or 0)) for c in p]; fim=b.project(Point(p[-1][:2]))
                    B_=[(c[0],c[1],max(c[2],noeixo(a,p,c) or 0)) for c in q if b.project(Point(c[:2]))>fim+1]
                    v.update(p=A_+B_,h=max(v['h'],w['h']),l=round(a.length+b.length-(a.length-s0)),mio=(0,0)); VD.pop(j); jun+=1; mud=True; break
                if mud: break
            if mud: break
        if mud: break
print('viadutos seguidos unidos',jun)
print('pontes',len(cad),'erguidas',len(VD),'viadutos',sum(v['h']>5 for v in VD),'alcas',nx)
for v in VD:
    if 'Raposo' in v['n'] or 'Comendador Per' in v['n']: print(v['n'],v['k'],v['h'],'rampas',v['r'],v['l'],[tuple(map(round,c)) for c in v['p'][::max(1,len(v['p'])//4)]])
# estrada que sai do municipio e volta logo (Raposo no km de Votorantim) e ponta de viaduto do lado de fora: o chao acompanha
LIM=Polygon(ab(C['lim'],0)).buffer(0); G3=[w for w in CW if w['c']>=3000 and not w['b']]; fora=[]
for c,Q in pistas.base([dict(p=w['p'],c=3000+w['c']%1000,t=w['t'],b=0) for w in CW if w['c']>=3000],grau,LIM.buffer(3000)):
    o=LineString(Q).difference(LIM)
    for g in getattr(o,'geoms',[o]):
        if 2<g.length<1700 and LIM.distance(Point(g.coords[0]))<1 and LIM.distance(Point(g.coords[-1]))<1: fora.append(g.buffer(42,cap_style=1))
for v in VD:
    o=LineString([c[:2] for c in v['p']]).difference(LIM)
    if o.length>2: fora.append(o.buffer(42))
# as alcas e marginais que correm do lado entram no mesmo corredor
cor=unary_union(fora).buffer(25).buffer(-25); CX=cor.difference(LIM.buffer(-8)); CX=[Polygon(g.exterior) for g in getattr(CX,'geoms',[CX]) if g.area>900]; TUDO=unary_union([LIM]+CX)
print('corredores fora do limite',len(CX),[round(g.area/1e4,1) for g in CX])
C['r']=pistas.base(CW,grau,TUDO)
# tira do chao os trechos paralelos ja erguidos. Passou da ponta da rampa, a pista do chao continua: antes o corte avancava ate 4,5 m e abria a fresta
seg=[]
for v in VD:
    v['p']=[c for i,c in enumerate(v['p']) if i in(0,len(v['p'])-1) or d(c[:2],v['p'][0][:2])>.3 and d(c[:2],v['p'][-1][:2])>.3]; n=len(v['p'])-1
    for i,(a,b) in enumerate(zip(v['p'],v['p'][1:])):
        if d(a[:2],b[:2])>.05: seg.append((LineString([a[:2],b[:2]]),un(a,b),i==0 and a[2]<.3,i==n-1 and b[2]<.3))
S_=STRtree([s[0] for s in seg]); R=[];cort=0
def alto(x,z,u):
    q=Point(x,z)
    for j in S_.query(q.buffer(2)):
        g,t,p0,p1=seg[j]
        if g.distance(q)>=1.6 or abs(t[0]*u[0]+t[1]*u[1])<=.93: continue
        a=g.coords[0]; k=(x-a[0])*t[0]+(z-a[1])*t[1]
        if p0 and k<0 or p1 and k>g.length: continue
        return True
    return False
def poe(k,Q):
    if len(Q)>1: R.append([k,[(round(x,1),round(z,1)) for x,z in LineString(Q).simplify(.3).coords],1])
for r in C['r']:
    Q=r[1]; L=LineString(Q)
    if not len(S_.query(L.buffer(8))): R.append([r[0],Q,1]); continue
    n=max(1,round(L.length/1.5)); cur=[]; ds=sorted({i*L.length/n for i in range(n+1)}|{L.project(Point(c)) for c in Q})
    for i,s in enumerate(ds):
        c=L.interpolate(s); a,b=L.interpolate(max(0,s-2)),L.interpolate(min(L.length,s+2)); al=alto(c.x,c.y,un((a.x,a.y),(b.x,b.y)))
        if al: cur.append((c.x,c.y)) if cur else None; poe(r[0],cur) if len(cur)>1 else None; cur=[]; cort+=1
        else:
            if not cur and i: e=L.interpolate(ds[i-1]); cur=[(e.x,e.y)]
            cur.append((c.x,c.y))
    poe(r[0],cur) if len(cur)>1 else None
# emenda: a ponta da pista do chao vai para o ponto exato da ponta da rampa (o cidade.js usa a mesma largura e o mesmo angulo ali)
emen=0; sem=[]
for iv,v in enumerate(VD):
    ks=[]
    for P in (v['p'],v['p'][::-1]):
        if P[0][2]>.3: continue
        e=(round(P[0][0],1),round(P[0][1],1)); j=next((i for i in range(1,len(P)) if d(P[i][:2],e)>5),len(P)-1); u=un(P[j][:2],e); ach=[]
        for i,r in enumerate(R):
            for o in (0,-1):
                q=r[1][o]
                if abs(q[0]-e[0])>12 or abs(q[1]-e[1])>12: continue
                Q=r[1] if o==0 else r[1][::-1]; L=LineString(Q); m=L.interpolate(min(10,L.length)); t=un(q,(m.x,m.y)); w=(q[0]-e[0],q[1]-e[1]); al=w[0]*u[0]+w[1]*u[1]; la=abs(w[1]*u[0]-w[0]*u[1])
                if t[0]*u[0]+t[1]*u[1]>.8 and -7<al<9 and la<4.6: ach.append((math.hypot(*w),la,i,o,Q,L))
        ach.sort(key=lambda a:a[0])
        if not ach: sem.append((iv,e,v['n'])); continue
        for n,(dd,la,i,o,Q,L) in enumerate(ach):
            if n and dd>2.6: break
            s0=max(0,L.project(Point(e))); cv=s0+(0 if la<.4 else 10+7*la); N_=[c for c in Q[1:] if L.project(Point(c))>cv+2]
            if la>=.4 and L.length>cv+6: c=L.interpolate(cv); N_=[(round(c.x,1),round(c.y,1))]+N_
            if not N_: N_=[Q[-1]]
            if d(N_[0],e)<.5: continue
            Q=[e]+N_; R[i][1]=Q if o==0 else Q[::-1]; R[i][2]=1; emen+=1
            if not n: ks.append(R[i][0])
# ponta que ficou solta porque o pedacinho de rua do OpenStreetMap (menos de 30 m) tinha sumido da base simplificada: poe o pedaco de volta
novo=0; resta=[]; TR=STRtree([LineString(r[1]) for r in R]); LR=[LineString(r[1]) for r in R]
for iv,e,nm in sem:
    E=Point(e)
    if not TUDO.contains(E): resta.append(('fora do limite',e,nm)); continue
    if any(LR[j].distance(E)<1.5 for j in TR.query(E.buffer(2))) or any(j!=iv and min(d(v['p'][o][:2],e) for o in(0,-1))<1 for j,v in enumerate(VD)): continue
    ac=0
    for w in ways:
        if w['b']: continue
        for q in (w['p'],w['p'][::-1]):
            if d(q[0],e)>.15 or len(q)<2: continue
            L=LineString(q)
            if L.length>30 or alto(*L.interpolate(L.length/2).coords[0],un(q[0],q[-1])): continue
            R.append([w['c'],[e]+[(round(x,1),round(z,1)) for x,z in q[1:]],1]); ac=1; novo+=1
    if not ac: resta.append(('sem pista',e,nm))
print('pedacos devolvidos',novo); sem=resta
print('emendas coladas',emen,'pontas sem pista do chao',len(sem)); [print('  ',*q) for q in sem]
R=[r for r in R if len(r[1])>1 and LineString(r[1]).length>.5]
# ponta com ponta: duas ruas que se encontram e seguem dividem o mesmo angulo e a mesma largura, sem bico
PT=collections.defaultdict(list); rp={(round(v['p'][o][0],1),round(v['p'][o][1],1)) for v in VD for o in(0,-1) if v['p'][o][2]<.3}
for i,r in enumerate(R):
    for o in(0,1): Q=r[1] if o==0 else r[1][::-1]; PT[Q[0]].append((i,o,un(Q[0],Q[1])))
JT={}
for n,L in PT.items():
    if n in rp: continue
    cand=sorted(((-(a[2][0]*b[2][0]+a[2][1]*b[2][1]),a,b) for x,a in enumerate(L) for b in L[:x] if a[0]!=b[0]),key=lambda t:-t[0])
    for c,a,b in cand:
        if c<.5 or a[:2] in JT or b[:2] in JT: continue
        u=un((a[2][0],a[2][1]),(b[2][0],b[2][1])); w=(larg(R[a[0]][0])+larg(R[b[0]][0]))/2; an=math.degrees(math.atan2(u[1],u[0]))
        JT[a[:2]]=(round(an+180)%360,round(w*10)); JT[b[:2]]=(round(an)%360,round(w*10))
def cod(r,i): # [classe, x, z, passos] em decimetros; o cidade.js divide por 10 ao abrir
    Q=[(round(x*10),round(z*10)) for x,z in r[1]]; o=[r[0]//1000,*Q[0]]
    for a,b in zip(Q,Q[1:]): o+=[b[0]-a[0],b[1]-a[1]]
    return o
print('ruas',len(R),'pontos cortados',cort,'juntas',len(JT)//2); C['r']=[cod(r,i) for i,r in enumerate(R)]
C['ra']=[[round(larg(r[0])*10),r[0]%1000]+(list(JT.get((i,0),(-1,0)))+list(JT.get((i,1),(-1,0))) if (i,0) in JT or (i,1) in JT else []) for i,r in enumerate(R)]
C['rx']=10 # unidade de r
VP=[]; todas=STRtree([LineString([c[:2] for c in v['p']]) for v in VD]); LV=[LineString([c[:2] for c in v['p']]) for v in VD]
for iv,v in enumerate(VD):
    if v['h']<5: continue
    L=LV[iv]; ss=[L.project(Point(c[:2])) for c in v['p']]; s=12.
    while s<L.length-8:
        y=next((c[2] for c,q in zip(v['p'],ss) if q>=s),0); c=L.interpolate(s); a,b=L.interpolate(s-1),L.interpolate(s+1); u=un((a.x,a.y),(b.x,b.y))
        ok=y>4.2 and all(base[j].distance(c)>(8.5 if j<nr else 3) or (base[j].geom_type=='LineString' and base[j].distance(L)>7) for j in T.query(c.buffer(9))) and all(j==iv or LV[j].distance(c)>larg(VD[j]['c'])/2+1 or abs(u[0]*un(LV[j].coords[0],LV[j].coords[-1])[0]+u[1]*un(LV[j].coords[0],LV[j].coords[-1])[1])>.9 for j in todas.query(c.buffer(8)))
        if ok: VP.append([round(c.x*10),round(c.y*10),round(math.degrees(math.atan2(u[1],u[0]))),v['k'],round(y*10),round(larg(v['c'])*10)]); s+=20
        else: s+=4
print('pilares',len(VP)); C['vp']=VP
C['vd']=[[v['k'],[round(c*10) for q in v['p'] for c in q],round(larg(v['c'])*10),v['c']%1000] for v in VD]; C['cx']=[[round(t) for q in g.simplify(2).exterior.coords for t in q] for g in CX]; 
json.dump(C,open('cid/cidade.json','w'),ensure_ascii=False,separators=(',',':'))
