import json,math,re,unicodedata,collections,base64,numpy as np,pandas as pd
from shapely.geometry import LineString,Polygon,Point,MultiPoint,box
from shapely.ops import polygonize,unary_union,voronoi_diagram,linemerge
from shapely import STRtree
from scipy.spatial import cKDTree
LA0,LO0=-23.4925,-47.445; KX=111320*math.cos(math.radians(LA0))*1.0012; KY=110750.
f=lambda lo,la:((lo-LO0)*KX,-(la-LA0)*KY); xy=lambda g:[f(p['lon'],p['lat']) for p in g]
V=json.load(open('verde.e.json')); Rl=[e for e in V if e['type']=='relation' and e['id']==298424][0]
P=max(polygonize(unary_union([LineString(xy(m['geometry'])) for m in Rl['members'] if m.get('geometry') and m['role']=='outer'])),key=lambda p:p.area)
def nor(s):
    s=re.sub(r'\(.*?\)','',str(s)); s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().upper().strip(); s=re.sub(r"[^A-Z0-9 ]"," ",s)
    s=re.sub(r'\b(SOROCABA|SP)\b(?=\s*$)','',s) if not s.startswith('CENTRAL PARQUE') and s.strip()!='NOVA SOROCABA' and 'VILA NOVA SOROCABA' not in s else s
    for a,b in (('JD','JARDIM'),('JDM','JARDIM'),('VL','VILA'),('PQ','PARQUE'),('PRQ','PARQUE'),('CJ','CONJUNTO'),('CONJ','CONJUNTO'),('HAB','HABITACIONAL'),('RES','RESIDENCIAL'),('COND','CONDOMINIO'),('STA','SANTA'),('STO','SANTO'),('PROF','PROFESSOR'),('DR','DOUTOR')): s=re.sub(rf'\b{a}\b',b,s)
    return re.sub(r'\s+',' ',s).strip()
num=lambda s:re.sub(r'\s+(I|II|III|IV|V|VI|VII|1|2|3|4|5|6)$','',s)
cur=lambda s:re.sub(r'\s+',' ',re.sub(r'\b(JARDIM|VILA|PARQUE|CONJUNTO|HABITACIONAL|RESIDENCIAL|LOTEAMENTO|BAIRRO|CONDOMINIO|DOS|DAS|DO|DA|DE|SOROCABA|PROPOSTO)\b','',num(s))).strip()
N=[]
for e in json.load(open('pontos.e.json')):
    t=e.get('tags',{})
    if t.get('place') in('suburb','neighbourhood','quarter') and t.get('name'):
        la,lo=(e['lat'],e['lon']) if 'lat' in e else (e['center']['lat'],e['center']['lon']); x,z=f(lo,la)
        if P.contains(Point(x,z)): N.append([t['name'],x,z,t['place']])
G=collections.OrderedDict(); gr=[]
for n in N: # partes I, II, III do mesmo bairro viram um so
    k=nor(n[0]); q=num(k); c=cur(k)
    for g in gr:
        d=min(math.hypot(m[1]-n[1],m[2]-n[2]) for m in g['m'])
        if (g['q']==q and d<1800) or (g['c']==c and len(c)>4 and d<700): g['m'].append(n); break
    else: gr.append({'q':q,'c':c,'m':[n]})
tira=lambda s:re.sub(r'\s+(I|II|III|IV|V|VI|VII|\d)$','',re.sub(r'\s*\(.*?\)','',s)).strip()
for g in gr:
    k=g['q'] if g['q'] not in G else g['q']+' '+str(len(G)); m=g['m']; G[k]=[tira(min((x[0] for x in m),key=len)),sum(x[1] for x in m)/len(m),sum(x[2] for x in m)/len(m),'',m]
# centro do Centro na praca
cx,cz=f(-47.4584,-23.5005)
B=list(G.values()); K=list(G); print('bairros',len(B))
spt=np.array([[m[1],m[2]] for b in B for m in b[4]]); own=np.array([i for i,b in enumerate(B) for m in b[4]]); tr0=cKDTree(spt)
class Tr:
    def query(s,x): d,i=tr0.query(x); return d,own[i]
tr=Tr(); pt=np.array([[b[1],b[2]] for b in B])
vor=voronoi_diagram(MultiPoint([Point(*p) for p in spt]),envelope=P.buffer(3000)); st=STRtree(list(vor.geoms)); pe=[[] for _ in B]
for i,p in enumerate(spt):
    for j in st.query(Point(*p)):
        c=vor.geoms[j]
        if c.contains(Point(*p)): pe[own[i]].append(c.intersection(Point(*p).buffer(850,12))); break
cel=[unary_union(x).buffer(200).buffer(-200) for x in pe]
def flat(c,q=1):
    o=[];lx=lz=0
    for x,z in c: a,b=round(x/q),round(z/q); o+=[a-lx,b-lz]; lx,lz=a,b
    return o
pol=[]
for i,c in enumerate(cel):
    c=c.intersection(P)
    if c.geom_type!='Polygon': c=max(c.geoms,key=lambda g:g.area)
    pol.append(c)
    if not c.contains(Point(*pt[i])): q=c.representative_point(); pt[i]=(q.x,q.y)
# zona pela posicao em relacao ao Centro
def zona(x,z):
    d=math.hypot(x-cx,z-cz); a=math.degrees(math.atan2(-(z-cz),x-cx))
    if d<1500: return 0
    return 1 if 40<a<=150 else 3 if a>150 or a<=-140 else 2 if -140<a<=-40 else 4
Z=[zona(*p) for p in pt]; print('zonas',collections.Counter(Z))
# predios
a=np.load('pred.npy'); d,ix=tr.query(a[:,:2]); id_=np.where(d<850,ix,65535).astype(np.uint16); print('predios',len(a),'com bairro',(id_<65535).mean())
o=np.lexsort((-(a[:,2]*a[:,3]),np.floor(a[:,1]/1500)*100+np.floor(a[:,0]/1500))); a=a[o]; id_=id_[o]
ang=np.round(-a[:,4]/90*255).astype(np.uint8)
buf=np.round(a[:,0]*2).astype('<i2').tobytes()+np.round(a[:,1]*2).astype('<i2').tobytes()+np.clip(np.round(a[:,2]*2),2,255).astype(np.uint8).tobytes()+np.clip(np.round(a[:,3]*2),2,255).astype(np.uint8).tobytes()+ang.tobytes()+np.clip(np.round(a[:,5]*2),5,255).astype(np.uint8).tobytes()+id_.astype('<u2').tobytes()
json.dump({'n':len(a),'d':base64.b64encode(buf).decode()},open('cid/pred.json','w'))
# nomes de outras fontes -> bairro
C=collections.defaultdict(list)
for i,k in enumerate(K): C[cur(k)].append(i)
rom={' I':' 1',' II':' 2',' III':' 3',' IV':' 4',' V':' 5'}
import difflib
AP={'BRIGADEIRO TOBIAS':None,'JARDIM CASA BRANCA':'JARDIM CASABRANCA','JARDIM GUTIERRES':'JARDIM JOAO GUTIERRES','JARDIM VILA SAO DOMINGOS':'VILLA SAO DOMINGOS','CAJURU':'CAJURU DO SUL','SAO BENTO':'PARQUE SAO BENTO','CONDOMINIO IBITI DO PACO':'PARQUE IBITI DO PACO'}
EX={}
_st=STRtree(pol)
for e in json.load(open('resid.json')):
    la,lo=(e['lat'],e['lon']) if 'lat' in e else (e['center']['lat'],e['center']['lon']); p_=Point(*f(lo,la))
    j=[k for k in _st.query(p_) if pol[k].contains(p_)]
    if j: EX.setdefault(nor(e['tags']['name']),j[0])
print('nomes extras',len(EX))
def acha(s):
    k=nor(s); r=acha0(s)
    if r is not None: return r
    if AP.get(k): r=acha0(AP[k]); 
    if r is None: r=EX.get(k)
    if r is None:
        m=difflib.get_close_matches(k,list(EX),1,.92) if len(k)>6 else None
        if m: r=EX[m[0]]
    return r
def acha0(s,cache={}):
    s=nor(s)
    if s in cache: return cache[s]
    r=None
    if s in G: r=K.index(s)
    elif len(C.get(cur(s),[]))==1 and len(cur(s))>3: r=C[cur(s)][0]
    else:
        b=num(s)
        if b in G: r=K.index(b)
        else:
            m=difflib.get_close_matches(s,K,1,.9)
            if m: r=K.index(m[0])
    cache[s]=r; return r
D=[dict(i=0,f=0,f5=0,p=[]) for _ in B]
# imoveis: so quantidade
W=[('WD'+str(x['c']),x['br']) for x in json.load(open('../sj/deploy/wd.json')) if x.get('ci')=='Sorocaba']+[('M'+str(x['c']),x['br']) for x in json.load(open('../dados/mundo.json')) if x.get('ci')=='Sorocaba']
fora=collections.Counter(); tot=0
for c,b in dict(W).items():
    j=acha(b); tot+=1
    if j is None: fora[b]+=1
    else: D[j]['i']+=1; D[j].setdefault('nm',collections.Counter())[b]+=1
print('imoveis',tot,'sem bairro no mapa',sum(fora.values()),fora.most_common(12))
# furto e roubo em casa (SSP)
def ssp(y):
    d=pd.read_csv(f'/home/claude/ssp/sor_{y}.csv',dtype=str,on_bad_lines='skip'); d.columns=[unicodedata.normalize('NFKD',c).encode('ascii','ignore').decode().upper() for c in d.columns]
    m=[c for c in d.columns if c.startswith('NOME_MUNICIPIO_CIRC')][0]; d=d[(d[m].str.upper().str.strip()=='SOROCABA')&d.NATUREZA_APURADA.isin(['FURTO - OUTROS','ROUBO - OUTROS'])&d.DESCR_TIPOLOCAL.isin(['Residência','Condomínio Residencial'])&(pd.to_numeric(d.MES_ESTATISTICA,errors='coerce')<=9)]
    return d.drop_duplicates('NUM_BO').BAIRRO.fillna('?')
FT={}
for y,k in ((2026,'f'),(2025,'f5')):
    s=ssp(y); q=collections.Counter()
    for b in s:
        j=acha(b)
        if j is None: q[b]+=1
        else: D[j][k]+=1
    FT[y]=[len(s),sum(q.values())]; print('SSP',y,len(s),'sem bairro',sum(q.values()),q.most_common(14))
# lugares
cat={'school':0,'kindergarten':0,'college':0,'university':0,'pharmacy':1,'fitness_centre':2,'mall':3,'supermarket':4,'hospital':5}; vis=set(); n=0
for e in json.load(open('poi.e.json')):
    t=e['tags']; k=cat.get(t.get('amenity') or t.get('leisure') or t.get('shop'))
    if k is None or not t.get('name'): continue
    la,lo=(e['lat'],e['lon']) if 'lat' in e else (e['center']['lat'],e['center']['lon']); x,z=f(lo,la)
    if not P.contains(Point(x,z)): continue
    dd,j=tr.query([x,z]); u=(nor(t['name']),k,round(x/150),round(z/150))
    if dd>850 or u in vis: continue
    vis.add(u); D[j]['p'].append([k,t['name'][:46],round(x),round(z)]); n+=1
print('lugares',n)
# vias, rio, trilho
W_={'motorway':3,'trunk':3,'primary':3,'secondary':2,'tertiary':1}
def lin(E,cl,s=4):
    o=[]
    for e in E:
        if not e.get('geometry') or len(e['geometry'])<2: continue
        l=LineString(xy(e['geometry'])).intersection(P)
        for g in getattr(l,'geoms',[l]):
            if g.geom_type=='LineString' and g.length>25: o.append([cl(e)]+flat(g.simplify(s).coords))
    return o
av=json.load(open('av.e.json')); R=lin(av,lambda e:W_.get(e['tags'].get('highway','').replace('_link',''),1))
g=lambda k,v:[e for e in V if e['type']=='way' and e.get('tags',{}).get(k) in v]
R+=[r for r in lin(json.load(open('ruas.e.json')),lambda e:0,7) if len(r)>3] # ruas miudas
ri=lin(g('waterway',['river']),lambda e:28); T=[]
m=linemerge([LineString(xy(e['geometry'])) for e in g('railway',['rail']) if e.get('geometry') and len(e['geometry'])>1])
ts=sorted([s for s in getattr(m,'geoms',[m]) if s.length>60],key=lambda s:-s.length)
for s in ts:
    q=s.intersection(P)
    for h in getattr(q,'geoms',[q]):
        if h.geom_type=='LineString' and h.length>60: T.append([4]+flat(h.simplify(3).coords))
T.sort(key=lambda r:-sum(math.hypot(r[k],r[k+1]) for k in range(3,len(r),2))); print('trilho maior km',[round(sum(math.hypot(r[k],r[k+1]) for k in range(3,len(r),2))/1000,1) for r in T[:6]])
ver=[]
for e in g('leisure',['park','nature_reserve'])+g('landuse',['forest','recreation_ground']):
    q=xy(e.get('geometry') or [])
    if len(q)>3 and q[0]==q[-1]:
        h=Polygon(q).buffer(0).intersection(P)
        for u in getattr(h,'geoms',[h]):
            if u.geom_type=='Polygon' and u.area>6000: ver.append(flat(u.exterior.simplify(6).coords))
VP=[]
for e in g('leisure',['park','nature_reserve'])+g('landuse',['forest','recreation_ground']):
    q=xy(e.get('geometry') or [])
    if len(q)>3 and q[0]==q[-1]: VP.append((e['tags'].get('name'),Polygon(q).buffer(0)))
vt=STRtree([v for _,v in VP]); VB=[]
for c_ in pol:
    j=vt.query(c_,'intersects'); u=unary_union([VP[k][1].intersection(c_) for k in j]) if len(j) else None
    nm=sorted({VP[k][0]:VP[k][1].area for k in j if VP[k][0] and not re.search(r'nstitu|Dominial|Ch[áa]cara|Sistema|Universit|Lote|[ÁA]rea',VP[k][0]) and c_.contains(VP[k][1].centroid)}.items(),key=lambda t:-t[1])
    pq=[[n[:44],*[round(t) for t in next(v for m,v in VP if m==n).centroid.coords[0]]] for n,_ in nm[:8]]
    VB.append([round(100*u.area/c_.area,1) if u else 0,len(nm),pq])
json.dump({'vb':VB,'lim':flat(P.exterior.simplify(12).coords),'b':[[b[0],round(p[0]),round(p[1]),z,flat(c.exterior.simplify(5).coords),d['i'],d['f'],d['f5'],d['p']] for b,p,z,c,d in zip(B,pt,Z,pol,D)],'r':R,'a':ri,'t':T,'v':ver,'ft':FT,'im':[tot,sum(fora.values())]},open('cid/cidade.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump([K,pt.tolist(),[[n for n,_ in d.get('nm',collections.Counter()).most_common(10)] for d in D]],open('cid_k.json','w'),ensure_ascii=False)
import os; print({x:os.path.getsize('cid/'+x)//1000 for x in os.listdir('cid')})
for i in sorted(range(len(B)),key=lambda i:-D[i]['f'])[:10]: print(B[i][0],D[i]['f'],D[i]['f5'],D[i]['i'],len(D[i]['p']))
