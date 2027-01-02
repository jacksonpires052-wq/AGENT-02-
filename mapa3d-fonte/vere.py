# pagina do Residencial Veredas em /dentro/?p=vere: vizinhanca, cameras e fichas. Usa as funcoes do predio_todos.py so para este predio. Arquivos da luz em mapa3d/lanc/vere
import json,re,os,sys
M='../mapa3d/'; C=M+'cidade/'
cj=json.load(open(C+'cidade.json')); cj['lz']['vere']=json.load(open(M+'lanc/vere/lugar.json'))
s=open('predio_todos.py').read(); i=s.index('# ---- pagina'); s=s[:i]
s=re.sub(r"B_=dict\(.*?\)\)","B_=dict(vere=(0,2.72,16))",s,1,re.S); s=re.sub(r"DIR=dict\(.*?\)\)","DIR=dict(vere=(.62,-.78))",s,1,re.S)
s=re.sub(r"RES=dict\(.*?'\)","RES=dict(vere='São 3 torres de 16 pavimentos com o térreo, 368 apartamentos, todos com varanda ou área privativa.')",s,1,re.S)
s=s.replace("cj=json.load(open(C+'cidade.json'));","cj=CJ_;"); g={'CJ_':cj}; exec(compile(s,'pt','exec'),g); cf=g['cfg']['vere']
x=dict(nome='Residencial Veredas',sub='Vale do Sereno, Zona Oeste',k='vere',tp=dict(ve1=dict(m='44,17',c='2 dorms, suíte',q='2 dormitórios, 1 suíte',f='Varanda e 1 vaga',p=['ve1']),ve2=dict(m='43,56',c='2 dormitórios',q='2 dormitórios',f='Varanda e 1 vaga',p=['ve2'])),
 inc='MRV. Modelo feito a partir do book do corretor: implantação, fachada e plantas. Confirme a entrega e o registro comigo.',**cf)
x['passeio']=[92,8,1,-1.5708]; x['entradas']=[[-30.3,.4,0,1],[34.6,.4,0,1],[33.5,17,0,-1]]
x['frente']=[[158,34,112],[10,17,2]]; x['vistas']=dict(lazer=[[128,26,52],[88,2,-4]],cima=[[24,235,10],[10,0,0]])
p=M+'dentro/index.html'; h=open(p).read(); i=h.index('{const L={')+9; J,f=json.JSONDecoder().raw_decode(h[i:]); J['vere']=x
h=h[:i]+json.dumps(J,ensure_ascii=False,separators=(',',':'))+h[i+f:]; open(p,'w').write(h); print('pagina ok')
# botao do mapa: o Veredas ainda nao tem ficha propria no mapa da cidade, entao abre no ponto exato
p=M+'dentro/dentro.js'; s=open(p).read(); a="?l='+PR.k}"; b="'+(PR.mapa||'?l='+PR.k)}"
if 'PR.mapa' not in s: assert s.count(a)==1; s=s.replace(a,b); open(p,'w').write(s)
m=open('../m.sh').read(); a='pb rodo; pb ifsp; pb rodop; pb ifspp\n'
l='pb vere; mkdir -p public/dentro/viz; for f in lanc/vere/{torre.bin,t1.webp,t1n.webp,t2.webp,t2n.webp,t3.webp,t3n.webp} dentro/ap_ve{1,2}.{bin,webp} dentro/viz/vere.{json,webp}; do curl -fsSL $U/$f -o public/$f; done\n'
if 'pb vere' not in m: assert m.count(a)==1; m=m.replace(a,a+l); open('../m.sh','w').write(m)
