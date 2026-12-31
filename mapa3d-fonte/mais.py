import json,math,collections,numpy as np,heapq
from shapely.geometry import Polygon,Point,LineString,MultiPolygon
from shapely.ops import unary_union,polygonize,linemerge
from shapely import STRtree
exec(open('cid.py').read().split("N=[]\n")[0])
c=json.load(open('cid/cidade.json')); K,pt,NM=json.load(open('cid_k.json'))
def flat(co):
    o=[];lx=lz=0
    for x,z in co: a,b=round(x),round(z); o+=[a-lx,b-lz]; lx,lz=a,b
    return o
def abre(a):
    p=[];x=z=0
    for i in range(0,len(a),2): x+=a[i];z+=a[i+1];p.append((x,z))
    return p
BP=[Polygon(abre(b[4])).buffer(0) for b in c['b']]
# Zona Industrial: Eden, Cajuru e o que o zoneamento marca como industrial
Z=json.load(open('zi.json')); U=unary_union([Polygon(p).buffer(0) for v in Z.values() for p in v]); ed=Point(3381,-8169); ca=Point(6100,-9400); n=0
for b,p in zip(c['b'],BP):
    k=nor(b[0]); r=p.intersection(U).area/p.area
    if r>.5 or p.distance(ed)<900 or p.distance(ca)<1100 or 'EDEN' in k.split() or 'CAJURU' in k: b[3]=5; n+=1
print('zona industrial',n,[b[0] for b in c['b'] if b[3]==5])
c['zi']=[flat(p) for v in Z.values() for p in v]
# Cacau Park (Itu)
import glob
t=json.load(open(glob.glob('/tmp/claude-tool-results/*/mcp-Firecrawl-blob-1798688766499*')[0]))['rawHtml']; w=[e for e in json.loads(t[t.find('{'):t.rfind('}')+1])['elements'] if e['id']==1454326019][0]
CP=Polygon(xy(w['geometry'])).buffer(0); print('cacau km2',CP.area/1e6,'dist divisa',CP.distance(P),CP.bounds); c['cp']=flat(CP.exterior.simplify(6).coords)
from shapely.geometry import MultiPoint
_b=[q for q in P.exterior.coords if 6000<q[0]<9600 and q[1]<-10300]; HU=MultiPoint(list(CP.exterior.coords)+_b).convex_hull.union(CP.buffer(450)).difference(P.buffer(-5)); HU=max(getattr(HU,'geoms',[HU]),key=lambda g:g.area).buffer(20).buffer(-20); HU=Polygon(HU.exterior); print('itu km2',HU.area/1e6,HU.bounds); c['cq']=flat(HU.simplify(8).exterior.coords)
_v=Point(-1799,4638).buffer(620).difference(P.buffer(-5)); _v=max(getattr(_v,'geoms',[_v]),key=lambda g:g.area).buffer(20).buffer(-20); c['cv']=flat(Polygon(_v.exterior).simplify(8).exterior.coords)
# agua: rio com largura real, lagos e represas
W2=json.load(open('agua2.json')); ag=[]
for e in W2:
    if e['type']!='relation': continue
    ls=[LineString(xy([q for q in m['geometry'] if q])) for m in e['members'] if m.get('geometry') and m['role']!='inner' and len([q for q in m['geometry'] if q])>1]
    inn=[LineString(xy([q for q in m['geometry'] if q])) for m in e['members'] if m.get('geometry') and m['role']=='inner' and len([q for q in m['geometry'] if q])>3]
    for p in polygonize(unary_union(ls)): 
        for q in inn:
            if q.is_ring: p=p.difference(Polygon(q))
        ag.append((e.get('tags',{}).get('name',''),p,e['id']==4240183))
for e in V:
    if e['type']=='way' and e.get('tags',{}).get('natural')=='water' and e.get('geometry') and len(e['geometry'])>3 and e['geometry'][0]==e['geometry'][-1]: ag.append((e['tags'].get('name',''),Polygon(xy(e['geometry'])).buffer(0),e['tags'].get('water') in('stream','river')))
EIXO=unary_union([LineString(xy(e['geometry'])) for e in V if e['type']=='way' and e.get('tags',{}).get('waterway')=='river' and 'orocaba' in e['tags'].get('name','')]); PIS=unary_union([LineString(abre(r[1:])).buffer([0,5.5,6.5,7.5][r[0]],cap_style=2) for r in c['r'] if r[0]>0]); c['w']=[]; ar=0
for nm,p,rio in ag:
    p=p.intersection(P)
    if rio and p.area>2e5: # tira a boca dos corregos, que passam por baixo das avenidas
        a0=p.area; lon=EIXO.simplify(3); perto_=p.intersection(lon.buffer(34)); op=perto_.buffer(-12).buffer(12.5).intersection(p); p=unary_union([op,lon.buffer(14).intersection(P)]).buffer(6).buffer(-6); p=max(getattr(p,'geoms',[p]),key=lambda g:g.area); print('rio antes/depois m2',round(a0),round(p.area),'comprimento',round(p.length/2))
    if rio: p=p.difference(PIS)
    for g in getattr(p,'geoms',[p]):
        if g.geom_type=='Polygon' and g.area>(180 if rio else 1800): g=g.simplify(1.5 if rio else 3); c['w'].append([1 if rio else 0,flat(g.exterior.coords[:-1])]); ar+=g.area
print('agua',len(c['w']),'km2',ar/1e6,'rio',sum(q[0] for q in c['w']))
c['pp']=[[e['tags']['aeroway'],[[round(x),round(z)] for x,z in xy(e['geometry'])]] for e in W2 if e.get('tags',{}).get('aeroway')=='runway']
# lugares, com o que ha a ate 800 m
cat={'school':0,'kindergarten':0,'college':0,'university':0,'pharmacy':1,'fitness_centre':2,'mall':3,'supermarket':4,'hospital':5,'clinic':5,'doctors':5,'bakery':6,'restaurant':7,'bank':8,'fuel':9}
st=STRtree(BP); L=[[] for _ in BP]; T=[]; vis=[]
for e in json.load(open('poi2.json')):
    t=e['tags']; k=cat.get(t.get('amenity') or t.get('leisure') or t.get('shop')); 
    if k is None: continue
    la,lo=(e['lat'],e['lon']) if 'lat' in e else (e['center']['lat'],e['center']['lon']); x,z=f(lo,la); q=Point(x,z)
    if not P.contains(q): continue
    nn=nor(t['name'])
    if any(v[0]==nn and v[1]==k and math.hypot(v[2]-x,v[3]-z)<130 for v in vis): continue
    vis.append((nn,k,x,z)); j=[i for i in st.query(q) if BP[i].contains(q)]; T.append((k,x,z,q,j[0] if j else -1))
    if j: L[j[0]].append([k,t['name'][:46],round(x),round(z)])
tr_=STRtree([t[3] for t in T]); PE=[]
for i,p in enumerate(BP):
    q=p.buffer(800); m=[0]*10
    for j in tr_.query(q):
        if T[j][4]!=i and q.contains(T[j][3]): m[T[j][0]]+=1
    PE.append(m); c['b'][i][8]=L[i]
c['pe']=PE; print('lugares',sum(map(len,L)),collections.Counter(t[0] for t in T)); i=[b[0] for b in c['b']].index('Parque Campolim'); print('Campolim',collections.Counter(l[0] for l in L[i]),PE[i])
# tempo de carro pelas ruas do mapa aberto, sem transito
V_={'motorway':95,'motorway_link':50,'trunk':75,'trunk_link':45,'primary':42,'primary_link':35,'secondary':36,'tertiary':30}
N={};A=collections.defaultdict(list)
def no(p):
    k=(round(p['lat'],6),round(p['lon'],6))
    if k not in N: N[k]=len(N)
    return N[k]
for fn in ('av.e.json','ruas.e.json'):
    for e in json.load(open(fn)):
        g=e.get('geometry') or []; v=V_.get(e.get('tags',{}).get('highway'),22)/3.6*.9
        for a,b in zip(g,g[1:]):
            if not a or not b: continue
            i,j=no(a),no(b); d=math.dist(f(a['lon'],a['lat']),f(b['lon'],b['lat']))/v; A[i].append((j,d));A[j].append((i,d))
X=np.array([f(k[1],k[0]) for k in N]); from scipy.spatial import cKDTree
# so a parte ligada da malha
cor=np.zeros(len(N),int)-1; best=(0,0)
for s in range(len(N)):
    if cor[s]>=0: continue
    q=[s];cor[s]=s;n=0
    while q:
        u=q.pop();n+=1
        for v,_ in A[u]:
            if cor[v]<0: cor[v]=s;q.append(v)
    best=max(best,(n,s))
ok=np.where(cor==best[1])[0]; kt=cKDTree(X[ok]); print('malha ligada',best[0],'de',len(N))
def dij(s):
    D=np.full(len(N),1e9);D[s]=0;h=[(0,s)]
    while h:
        d,u=heapq.heappop(h)
        if d>D[u]: continue
        for v,w in A[u]:
            if d+w<D[v]: D[v]=d+w;heapq.heappush(h,(d+w,v))
    return D
al={'Centro':(-1373,886),'Zona Industrial':(3381,-7300),'Cacau Park':(CP.centroid.x,CP.exterior.coords[0][1])}
q=min(ok,key=lambda i:CP.distance(Point(*X[i]))); print('acesso cacau a',round(CP.distance(Point(*X[q]))),'m')
R=[dij(ok[kt.query(al['Centro'])[1]]),dij(ok[kt.query(al['Zona Industrial'])[1]]),dij(q)]
c['tm']=[[max(1,round(r[ok[kt.query((b[1],b[2]))[1]]]/60+1.5)) for r in R] for b in c['b']]
for nm in ('Parque Campolim','Éden','Wanel Ville','Centro','Jardim Santa Rosália'):
    for b,t in zip(c['b'],c['tm']):
        if b[0]==nm: print(nm,t)
c['nm']=NM
import re as _re
LGc=[]; _v=set()
def _lg(t,e):
    nm_=e['tags']['name'].strip(' "'); la,lo=(e['lat'],e['lon']) if 'lat' in e else (e['center']['lat'],e['center']['lon']); x,z=f(lo,la)
    if not (P.contains(Point(x,z)) or t==0 and P.distance(Point(x,z))<200) or any(v[0]==t and (v[1]==nor(nm_) or math.hypot(v[2]-x,v[3]-z)<160) for v in _v): return
    _v.add((t,nor(nm_),x,z)); LGc.append([t,nm_[:48],round(x),round(z)])
for e in json.load(open('poi2.json')):
    g=e['tags']; n_=g.get('name','')
    if g.get('shop')=='mall' and 'Towin' not in n_: _lg(0,e)
    elif g.get('leisure')=='park' and _re.match(r'Parque|Jardim Botânico|Zoo',n_): _lg(1,e)
    elif g.get('amenity')=='bus_station' and 'Terminal' in n_: _lg(2,e)
    elif g.get('amenity') in('theatre','library','marketplace') and not _re.search('FACENS|Campus|Mercearia|Barganha',n_): _lg(3,e)
    elif g.get('amenity')=='university' and not _re.search('OTURESP|Fab LAB|Aberta|Seminário|Trabalhador',n_): _lg(4,e)
_ob=json.load(open('onibus.json')); bu=[]
for e in _ob:
    g=e.get('tags',{}); la,lo=(e['lat'],e['lon']) if 'lat' in e else (e['center']['lat'],e['center']['lon']); x,z=f(lo,la)
    if not P.contains(Point(x,z)): continue
    if g.get('highway')=='bus_stop': bu+= [round(x),round(z)]
    elif g.get('tourism')=='zoo' and 'expans' not in g.get('name',''):
        LGc[:]=[l for l in LGc if 'ool' not in l[1]]; LGc.append([1,'Zoológico Quinzinho de Barros',round(x),round(z)])
    elif g.get('aeroway')=='aerodrome': LGc.append([2,'Aeroporto de Sorocaba',round(x),round(z)])
c['bu']=bu; print('pontos de onibus',len(bu)//2)
c['lg']=LGc; print('lugares publicos',collections.Counter(l[0] for l in LGc))
json.dump(c,open('cid/cidade.json','w'),ensure_ascii=False,separators=(',',':')); import os; print(os.path.getsize('cid/cidade.json')//1000,'kB')
