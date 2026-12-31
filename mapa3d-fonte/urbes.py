# cruza os itinerarios oficiais da Urbes (rua por rua) com os pontos de onibus do OpenStreetMap -> cid/linhas.json
import json,glob,os,re,math,unicodedata,difflib,collections
from datetime import datetime
FS=sorted(glob.glob('/tmp/claude-tool-results/*/toolu_*.json'),key=os.path.getmtime); P={}
if not os.path.exists('urbes.txt'):
    for f in FS:
        t=json.load(open(f))[0]['text']; m=re.search(r'PEDACO(\d)~(.*?)~CORTE',t,re.S)
        if m: P[int(m[1])]=m[2]
    open('urbes.txt','w').write(''.join(P[k] for k in sorted(P)))
T=open('urbes.txt').read(); assert T.startswith('NOMES~') and T.endswith('~FIM'),(T[:20],T[-20:])
NO,LI=T[6:-4].split('~LINHAS~'); NO=NO.split('|'); LI=[l.split('|') for l in LI.split('~')]; print('nomes',len(NO),'atendimentos',len(LI),'linhas',len({l[0] for l in LI}))
KX=111320*math.cos(math.radians(23.4925))*1.0012; XY=lambda g:((g['lon']+47.445)*KX,(-23.4925-g['lat'])*110750)
def nz(s):
    s=unicodedata.normalize('NFD',s.upper()); s=''.join(c for c in s if not unicodedata.combining(c)); s=re.sub(r'\(.*?\)|\(.*$|"','',s); s=re.sub(r' - .*$','',s)
    s=re.sub(r'^\s*(R\.|RUA|R |AV\.|AV |AVENIDA|AL\.|ALAMEDA|ALAMADA|PCA\.?|PRACA|ESTR?\.|ESTRADA|ROD\.|RODOVIA|TRAVESSA|VIADUTO|CORREDOR|MARGINAL( DA)?( ROD\.| RODOVIA)?|ACESSO (A|AO)?|R,)\s*','',s)
    s=re.sub(r'\b(DOUTOR|DR|DRA|PROFESSORA?|PROF|PROFA|GENERAL|GAL|CORONEL|CEL|COMENDADOR|COM|CAPITAO|CAP|MAJOR|MAJ|SARGENTO|SGT|MONSENHOR|MONS|ENGENHEIRO|ENG|DEPUTADO|DEP|SENADOR|SEN|PADRE|DOM|DONA|SANTA|STA|SAO|MARECHAL|MAL|VEREADOR|VER|DE|DA|DO|DAS|DOS|E)\b\.?',' ',s); s=re.sub(r'[^A-Z0-9 ]',' ',s); return re.sub(r'(.)\1+',r'\1',re.sub(r'\s+',' ',s).strip()).replace('Y','I').replace('W','V').replace('TH','T').replace('PH','F')
if not os.path.exists('ruas_nomes.json'):
    R_=json.loads(json.load(open(glob.glob('/tmp/claude-tool-results/*/mcp-Firecrawl-blob-1798730460029*.json')[0]))['rawHtml'])['elements']; json.dump({str(e['id']):e['tags']['name'] for e in R_},open('ruas_nomes.json','w'),ensure_ascii=False)
ID=json.load(open('ruas_nomes.json')); E_=[]
for f in ('ruas.e.json','av.e.json'):
    for e in json.load(open(f)): e.setdefault('tags',{}); n=ID.get(str(e['id'])); n and e['tags'].setdefault('name',n); e['tags']['highway']=1; E_.append(e)
RU=collections.defaultdict(list); vis=set()
for e in E_:
    n=(e.get('tags') or {}).get('name'); g=e.get('geometry')
    if not n or not g or e['id'] in vis or 'highway' not in e['tags']: continue
    vis.add(e['id']); RU[n].append([XY(p) for p in g])
CH=collections.defaultdict(set)
for n in RU: CH[nz(n)].add(n)
print('ruas com nome',len(RU))
KS=[k for k in CH if k]; ca={}
LL=lambda la,lo:((lo+47.445)*KX,(-23.4925-la)*110750)
TER={'Terminal Santo Antônio':(-1487,371),'Terminal São Paulo':(-774,1333),'Terminal Vitória Régia':(-2879,-6204),'Terminal São Bento':(-6135,-4444),'Miniterminal Éden':LL(-23.4248,-47.4139),'Miniterminal Cajuru':LL(-23.40318,-47.38047),'Miniterminal Aparecidinha':LL(-23.44255,-47.37571),'Miniterminal Tatiana':LL(-23.53966,-47.48780)}
def term(s):
    u=unicodedata.normalize('NFD',s.upper()); u=''.join(c for c in u if not unicodedata.combining(c))
    for p,n in ((r'^T\.? ?S\.? ?A\b|TERM[A-Z.]* (STO\.?|SANTO) ANT','Terminal Santo Antônio'),(r'^T\.? ?S\.? ?P\b|TERM[A-Z.]* SAO PAULO','Terminal São Paulo'),(r'TERM[A-Z.]* VIT|^T\.? ?V\.? ?R\b','Terminal Vitória Régia'),(r'TERM[A-Z.]* (SAO|S\.) BENTO|^T\.? ?S\.? ?B\b','Terminal São Bento'),(r'(MINI ?TERM[A-Z.]*|\bAT|TRANSFERENCIA) .*EDEN','Miniterminal Éden'),(r'(MINI ?TERM[A-Z.]*|TRANSFERENCIA) .*CAJURU','Miniterminal Cajuru'),(r'(MINI ?TERM[A-Z.]*|\bAT|TRANSFERENCIA) .*APARECIDINHA','Miniterminal Aparecidinha'),(r'MINI ?TERM[A-Z.]* .*TATIANA','Miniterminal Tatiana')):
        if re.search(p,u): return (n,)
def acha(s):
    t=term(s)
    if t: return t
    s=re.sub(r'\s\d[\d.,]*\s*(\(|$)',r' \1',s) if re.search(r'[A-Z]{4}',s.upper()) else s; k=nz(s)
    if not k or re.search(r'TERMINAL|PLATAF|GARAGEM|SEM NOME',s.upper()): return ()
    if k in ca: return ca[k]
    r=CH.get(k)
    if not r and len(k)>5:
        t=k.split(); c=[q for q in KS if q.split()[-1:]==t[-1:] and q[0]==k[0]] ; m=difflib.get_close_matches(k,c,1,.74) or difflib.get_close_matches(k,KS,1,.88); r=CH[m[0]] if m else None
        if not r:
            ini=[q for q in KS if len(q.split())>=len(t) and len(t)>1 and all(a==b or len(a)==1 and b.startswith(a) for a,b in zip(t,q.split()))]; r=CH[ini[0]] if len(ini)==1 else None
    ca[k]=tuple(r) if r else (); return ca[k]
ok=[n for n in NO if acha(n)]; print('ruas da Urbes achadas no mapa',len(ok),'de',len(NO)); #print('faltou:',[n for n in NO if not acha(n) and not re.search('TERMINAL|PLATAF|T.S.',n)][::9][:40])
c=json.load(open('cid/cidade.json')); bu=c['bu']; PT=[(bu[i],bu[i+1]) for i in range(0,len(bu),2)]
def dseg(p,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1]; l=dx*dx+dz*dz; t=0 if not l else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/l)); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dz)
# rua de cada ponto: ate 2 nomes a menos de 26 m
G=collections.defaultdict(list)
for n,L in RU.items():
    for P_ in L:
        for a,b in zip(P_,P_[1:]):
            for i in range(int(min(a[0],b[0])-30)//200,int(max(a[0],b[0])+30)//200+1):
                for j in range(int(min(a[1],b[1])-30)//200,int(max(a[1],b[1])+30)//200+1): G[i,j].append((n,a,b))
SP=collections.defaultdict(list); RN=[]
for i,p in enumerate(PT):
    D={}
    for n,a,b in G.get((int(p[0])//200,int(p[1])//200),()):
        d=dseg(p,a,b)
        if d<45 and d<D.get(n,99): D[n]=d
    o=sorted(D.items(),key=lambda x:x[1]); RN.append(o[0][0] if o else '')
    for n,d in o[:2]:
        if n==o[0][0] or d<o[0][1]+7: SP[n].append(i)
for n,q in TER.items():
    for i,p in enumerate(PT):
        if math.hypot(p[0]-q[0],p[1]-q[1])<(170 if n.startswith('T') else 90): SP[n].append(i); RN[i]=n
print('pontos sem rua',RN.count(''),{n:len(SP[n]) for n in TER})
V={n:[q for P_ in L for q in P_] for n,L in RU.items()}; V.update({n:[q] for n,q in TER.items()})
def junta(A,B):
    m=(1e18,None)
    for a in A:
        for b in B:
            e=(a[0]-b[0])**2+(a[1]-b[1])**2
            if e<m[0]: m=(e,((a[0]+b[0])/2,(a[1]+b[1])/2))
    return math.sqrt(m[0]),m[1]
JC={}
def jun(x,y):
    k=(x,y)
    if k not in JC: JC[k]=junta([q for n in x for q in V[n]],[q for n in y for q in V[n]])
    return JC[k]
hyp=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1]); OUT=collections.OrderedDict(); tot=0
for cod,nome,at,vg,ida,vol in LI:
    for q in (ida,vol):
        S=[acha(NO[int(x,36)]) for x in q.split()]; S=[s for i,s in enumerate(S) if s and (i==0 or s!=S[i-1])]
        if len(S)<2: continue
        R=[]
        for i,s in enumerate(S):
            en=jun(S[i-1],s) if i else None; sa=jun(s,S[i+1]) if i<len(S)-1 else None
            en=en[1] if en and en[0]<700 else None; sa=sa[1] if sa and sa[0]<700 else None
            if not en and not sa: continue
            c_=[]
            for p in {p for n in s for p in SP.get(n,())}:
                if en and sa: 
                    if hyp(PT[p],en)+hyp(PT[p],sa)>1.12*hyp(en,sa)+160: continue
                    c_.append((hyp(PT[p],en)-hyp(PT[p],sa),p))
                elif hyp(PT[p],en or sa)<(300 if s[0] in TER else 700): c_.append((hyp(PT[p],en) if en else -hyp(PT[p],sa),p))
            R+=[p for _,p in sorted(c_)]
        R=[p for i,p in enumerate(R) if i==0 or p!=R[i-1]]
        if len(R)>2:
            o=OUT.setdefault(cod,[nome,[]])
            if R not in o[1]: o[1].append(R); tot+=len(R)
print('linhas com pontos',len(OUT),'sentidos',sum(len(o[1]) for o in OUT.values()),'paradas',tot,'pontos com linha',len({p for o in OUT.values() for R in o[1] for p in R}),'de',len(PT)); print('sem',sorted({l[0] for l in LI}-set(OUT)))
json.dump({'l':[[k,o[0],o[1]] for k,o in OUT.items()],'r':[n for n in RN]},open('cid/linhas.json','w'),ensure_ascii=False,separators=(',',':')); print(os.path.getsize('cid/linhas.json')//1024,'KB')
x=min(range(len(PT)),key=lambda i:hyp(PT[i],((-47.50790+47.445)*KX,(-23.4925+23.42860)*110750))); print('ponto Vinicius',RN[x],[k for k,o in OUT.items() if any(x in R for R in o[1])])
