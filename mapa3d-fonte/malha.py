# malha de ruas compacta para calcular rota no navegador. Gera cid/malha.bin (+ cabecalho json em cid/malha.json)
import json,math,collections,struct,numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components,dijkstra
KX=111320*math.cos(math.radians(23.4925))*1.0012; f=lambda p:((p['lon']+47.445)*KX,-(p['lat']+23.4925)*110750)
V={'motorway':95,'motorway_link':50,'trunk':75,'trunk_link':45,'primary':42,'primary_link':35,'secondary':36,'tertiary':30}
ID=json.load(open('ruas_nomes.json')); NN={n:i for i,n in enumerate(json.load(open('cid/nomes.json'))['n'])}
N={};P=[];S=[]  # S: a,b,v,dir,nome,pe
def no(p):
    k=(round(p['lat'],6),round(p['lon'],6))
    if k not in N: N[k]=len(N); P.append(f(p))
    return N[k]
vis=set()
for fn in ('av.e.json','ruas.e.json'):
    for e in json.load(open(fn)):
        if e['id'] in vis: continue
        vis.add(e['id']); t=e.get('tags',{}); h=t.get('highway'); g=[p for p in e.get('geometry') or [] if p]
        o=t.get('oneway'); d=1 if o=='yes' or h in('motorway','motorway_link') and o!='no' or t.get('junction')=='roundabout' else 2 if o=='-1' else 0
        n=NN.get(t.get('name') or ID.get(str(e['id'])),65535); ix=[no(p) for p in g]
        for a,b in zip(ix,ix[1:]):
            if a!=b: S.append((a,b,V.get(h,22)/3.6*.9,d,n,0 if h in('motorway','motorway_link') else 1))
n=len(P); L=[max(.05,math.dist(P[a],P[b])) for a,b,*_ in S]
I=[];J=[]
for a,b,_,d,_,_ in S:
    if d!=2: I.append(a);J.append(b)
    if d!=1: I.append(b);J.append(a)
_,co=connected_components(csr_matrix((np.ones(len(I)),(I,J)),(n,n)),True,'strong'); G=np.bincount(co).argmax(); K=[i for i,s in enumerate(S) if co[s[0]]==G and co[s[1]]==G]; print('trechos',len(S),'ligados',len(K))
ad=collections.defaultdict(list)
for i in K: ad[S[i][0]].append(i); ad[S[i][1]].append(i)
def passa(v):
    if len(ad[v])!=2: return False
    x,y=(S[i] for i in ad[v])
    if x[2:]!=y[2:] and not(x[2]==y[2] and x[4:]==y[4:] and x[3]==y[3]): return False
    if x[3]: return (x[1]==v)!=(y[1]==v)
    return True
fim={v for v in ad if not passa(v)}; us=set(); ED=[]
def anda(v,i):
    c=[v]; l=0; i0=i; fw=S[i][0]==v
    while True:
        us.add(i); s=S[i]; w=s[1] if s[0]==c[-1] else s[0]; l+=L[i]; c.append(w)
        if w in fim or w==v: break
        i=[k for k in ad[w] if k!=i][0]
        if i in us: break
    s=S[i0]; return c,l,s[2],(0 if not s[3] else 1 if (s[3]==1)==fw else 2),s[4],s[5]
for v in list(fim):
    for i in ad[v]:
        if i not in us: ED.append(anda(v,i))
for i in K:
    if i not in us: fim.add(S[i][0]); ED.append(anda(S[i][0],i))
def simp(c,t=2.5):
    q=[P[k] for k in c]; keep={0,len(q)-1}; st=[(0,len(q)-1)]
    while st:
        a,b=st.pop(); m=0;k=-1; A,B_=q[a],q[b]; d=math.dist(A,B_) or 1
        for i in range(a+1,b):
            e=abs((B_[0]-A[0])*(A[1]-q[i][1])-(A[0]-q[i][0])*(B_[1]-A[1]))/d if d>1 else math.dist(A,q[i])
            if e>m: m=e;k=i
        if m>t: keep.add(k); st+=[(a,k),(k,b)]
    return [q[i] for i in sorted(keep)][1:-1]
T=[]
for c,l,v,d,nm,pe in ED:
    s=simp(c)
    T.append((c[0],c[-1],l,l/v,d,nm,pe,s[:255]))
M={}; 
for a,b,*_ in T: M.setdefault(a,len(M)); M.setdefault(b,len(M))
assert len(M)<65535; pn=[None]*len(M)
for k,i in M.items(): pn[i]=P[k]
r=lambda x:max(-32767,min(32767,round(x))); no_=np.array([[r(x),r(z)] for x,z in pn],'<i2'); e1=np.array([[M[a],M[b],min(65535,round(t*10)),min(65535,round(l)),nm] for a,b,l,t,d,nm,pe,s in T],'<u2'); e2=np.array([[len(s),d|(4 if pe else 0)] for *_,d,nm,pe,s in T],'u1'); sh=np.array([[r(x),r(z)] for *_,s in T for x,z in s],'<i2').reshape(-1,2)
open('cid/malha.bin','wb').write(no_.tobytes()+e1.tobytes()+sh.tobytes()+e2.tobytes()); json.dump([len(no_),len(e1),len(sh)],open('cid/malha.json','w')); import gzip,os
print('nos',len(no_),'arestas',len(e1),'curvas',len(sh),os.path.getsize('cid/malha.bin')//1024,'KB, zip',len(gzip.compress(open('cid/malha.bin','rb').read()))//1024); 
# confere com o Google (carro, 31/12 a noite): Wanel 17, Vitoria Regia 29, Eden 21, Sao Bento-Zona Industrial 27
g=lambda la,lo:((lo+47.445)*KX,-(la+23.4925)*110750); W={}
for a,b,l,t,d,*_ in T:
    a,b=M[a],M[b]
    if d!=2: W[a,b]=min(W.get((a,b),1e9),t)
    if d!=1: W[b,a]=min(W.get((b,a),1e9),t)
C=csr_matrix((list(W.values()),([k[0] for k in W],[k[1] for k in W])),(len(M),)*2); nr=lambda p:int(((no_-np.array(p))**2).astype(float).sum(1).argmin())
for n_,a,b,go in (('Wanel-Centro',(-23.48780,-47.50128),(-23.50110,-47.45785),17),('V.Regia-Centro',(-23.42507,-47.44800),(-23.50110,-47.45785),29),('Eden-Centro',(-23.41874,-47.41192),(-23.50110,-47.45785),21),('S.Bento-Z.Ind',(-23.42831,-47.50613),(-23.42659,-47.41192),27)):
    print(n_,round(dijkstra(C,indices=nr(g(*a)))[nr(g(*b))]/60+1.5,1),'google',go)
