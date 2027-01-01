# base das pistas direto do OpenStreetMap: largura pelo numero de faixas, curva de verdade e ruas emendadas na mesma linha.
# codigo de cada pista: classe*1000 + faixas*10 + mao unica. Usado pelo pontes.py
import json,math,collections
from shapely.geometry import LineString,Point,Polygon
KX=111320*math.cos(math.radians(23.4925))*1.0012;KY=110750; d=math.dist
CL={'motorway':3,'trunk':3,'primary':3,'secondary':2,'tertiary':1}
cls=lambda c:c//1000
def faixas(t):
    h=t.get('highway',''); link=h.endswith('_link'); k=CL.get(h.replace('_link',''),0)
    un=t.get('oneway') in('yes','-1','1') or t.get('junction')=='roundabout' or h in('motorway','motorway_link') and t.get('oneway')!='no'
    try: n=int(float(t.get('lanes','').split(';')[0]))
    except ValueError: n=0
    if not 1<=n<=6: n=(1 if link else 2) if un else 2      # sem numero no mapa: o comum da classe
    if not un and n<2: n=2
    return k*1000+n*10+un
def larg(c):
    k,n,un=c//1000,c%1000//10,c%10
    if k==0: return 6.2
    return round(n*(3.5 if k==3 else 3.3)+(1.6 if k==3 else 1.)+(1. if n==1 else 0),1)   # faixas + folga da borda
def un_(a,b): l=d(a,b) or 1; return (b[0]-a[0])/l,(b[1]-a[1])/l
P=lambda g:[(round((p['lon']+47.445)*KX,1),round((-23.4925-p['lat'])*KY,1)) for p in g]
def limpa(p):
    o=[p[0]]
    for q in p[1:]:
        if q!=o[-1]: o.append(q)
    return o
def le(pasta=''):
    W=[];vis=set()
    for f in('av.e.json','ruas.e.json'):
        for e in json.load(open(pasta+f)):
            g=[p for p in e.get('geometry') or [] if p]
            if len(g)<2 or e['id'] in vis or f[0]=='a' and 'highway' not in e.get('tags',{}): continue
            vis.add(e['id']); t=e.get('tags',{}); p=limpa(P(g))
            if len(p)<2: continue
            W.append(dict(p=p,t=t,c=faixas(t) if t else 20,b=t.get('bridge') not in(None,'no')))
    gr=collections.Counter(); viz=collections.defaultdict(list)
    for w in W:
        p=w['p']
        for j,q in enumerate(p): gr[q]+=(j>0)+(j<len(p)-1)
        viz[p[0]].append(p[1]); viz[p[-1]].append(p[-2])
    def segue(n,a): # vizinho que continua reto depois do no n, vindo de a
        u=un_(a,n); m=None
        for q in viz[n]:
            if q==a: continue
            t=un_(n,q); c=u[0]*t[0]+u[1]*t[1]
            if c>.6 and(not m or c>m[0]): m=(c,q)
        return m and m[1]
    for w in W:
        p=w['p']; t=w['t']; h=t.get('highway',''); n=len(p); fech=p[0]==p[-1]
        if t.get('junction')=='roundabout' or h.endswith('_link') or (fech and n>4 and w['c']>=1000):
            o=[p[0]] # curva que passa por todos os pontos do mapa
            for i in range(n-1):
                a,b=p[i],p[i+1]; z=p[i-1] if i else(p[-2] if fech else segue(a,b)) or (2*a[0]-b[0],2*a[1]-b[1]); y=p[i+2] if i<n-2 else(p[1] if fech else segue(b,a)) or (2*b[0]-a[0],2*b[1]-a[1])
                l=d(a,b); u,v=un_(a,b),un_(z,a); g=math.degrees(math.acos(max(-1,min(1,u[0]*v[0]+u[1]*v[1])))); v=un_(b,y); g=max(g,math.degrees(math.acos(max(-1,min(1,u[0]*v[0]+u[1]*v[1])))))
                m=1 if l<5 or g<7 or g>75 else min(4,int(math.ceil(g/11)))
                la,lb=d(z,a) or 1,d(b,y) or 1; ta=((b[0]-a[0])/l*la/(l+la)+(a[0]-z[0])/la*l/(l+la),(b[1]-a[1])/l*la/(l+la)+(a[1]-z[1])/la*l/(l+la)); tb=((b[0]-a[0])/l*lb/(l+lb)+(y[0]-b[0])/lb*l/(l+lb),(b[1]-a[1])/l*lb/(l+lb)+(y[1]-b[1])/lb*l/(l+lb))
                for j in range(1,m):
                    s=j/m; h0,h1,h2,h3=2*s**3-3*s*s+1,s**3-2*s*s+s,-2*s**3+3*s*s,s**3-s*s; o.append(tuple(round(h0*a[e]+h1*l*ta[e]+h2*b[e]+h3*l*tb[e],1) for e in(0,1)))
                o.append(b)
            w['p']=limpa(o)
        else: # canto vivo vira arco (so onde nao ha cruzamento)
            o=[p[0]]
            for i in range(1,n-1):
                a,b,c=p[i-1],p[i],p[i+1]; u,v=un_(a,b),un_(b,c); g=math.degrees(math.acos(max(-1,min(1,u[0]*v[0]+u[1]*v[1]))))
                if gr[b]>2 or g<(16 if w['c']>=1000 else 50) or g>120: o.append(b); continue
                r=min(d(a,b)*.45,d(b,c)*.45,(9 if w['c']>=1000 else 5))
                if r<1.5: o.append(b); continue
                q,s=(b[0]-u[0]*r,b[1]-u[1]*r),(b[0]+v[0]*r,b[1]+v[1]*r); m=(3 if g>45 else 2) if w['c']>=1000 else 2
                for j in range(m+1): e=j/m; o.append(tuple(round((1-e)**2*q[x]+2*e*(1-e)*b[x]+e*e*s[x],1) for x in(0,1)))
            o.append(p[-1]); w['p']=limpa(o)
    return W,gr
def base(W,gr,LIM):
    """linhas do chao: junta as ruas que seguem reto no cruzamento, corta no limite e tira ponto que nao faz falta"""
    E=collections.defaultdict(list)
    for i,w in enumerate(W):
        if len(w['p'])<2: continue
        E[w['p'][0]].append((i,0)); E[w['p'][-1]].append((i,1))
    par={}
    for n,L in E.items():
        C=[]
        for x in range(len(L)):
            for y in range(x):
                (i,a),(j,b)=L[x],L[y]
                if i==j or W[i]['c']!=W[j]['c']: continue
                p,q=W[i]['p'],W[j]['p']; u=un_(n,p[1] if a==0 else p[-2]); v=un_(n,q[1] if b==0 else q[-2]); c=-(u[0]*v[0]+u[1]*v[1])
                if c>.8: C.append((c,L[x],L[y]))
        for c,a,b in sorted(C,reverse=True):
            if a not in par and b not in par: par[a]=b; par[b]=a
    us=set(); O=[]
    for i in range(len(W)):
        if i in us or len(W[i]['p'])<2: continue
        e=(i,0); vis={i}
        while e in par and par[e][0] not in vis: j,b=par[e]; vis.add(j); e=(j,1-b)
        Q=[]; 
        while True:
            i_,a=e; us.add(i_); p=W[i_]['p']; p=p if a==0 else p[::-1]; Q+=p[1:] if Q else p; e=par.get((i_,1-a))
            if not e or e[0] in us: break
        c=W[i]['c']; tol=.35 if c>=1000 else 1.3; S=[]; a=0 # simplifica entre cruzamentos, sem perder o ponto do cruzamento
        for j in range(1,len(Q)):
            if gr[Q[j]]>2 or j==len(Q)-1: S+=list(LineString(Q[a:j+1]).simplify(tol).coords)[0 if not S else 1:]; a=j
        L=LineString(S)
        for g in ([L] if LIM.contains(L) else getattr(L.intersection(LIM),'geoms',[L.intersection(LIM)])):
            if g.geom_type=='LineString' and g.length>.5: O.append((c,[(round(x,1),round(z,1)) for x,z in g.coords]))
    return O
