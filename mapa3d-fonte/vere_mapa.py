# v79: Residencial Veredas no mapa da cidade e em Lancamentos. So mexe no Veredas (nao roda o lanc3d.py inteiro). Pode rodar de novo
import json,re,gzip,numpy as np
from shapely.geometry import Polygon,Point
M='../mapa3d/'; C=M+'cidade/'; K='vere'
FI=dict(n='Residencial Veredas',e='Jardim Vale do Sereno, Zona Oeste',alt=50,d=[290,175],t=['2 dormitórios com suíte, 44,17 m²','2 dormitórios, 43,56 e 46,56 m²','3 torres, 368 apartamentos','Piscinas, playground, salão de festas, pet place e basquete'],r='MRV. Posição pela implantação do book, encaixada no satélite. Imagens ilustrativas.',b=[],o=[.62,-.78])
cj=json.load(open(C+'cidade.json')); j=json.load(open(M+'lanc/vere/lugar.json')); cj['lz'][K]=j; a=np.radians(j['g'])
T=Polygon([(j['o'][0]+p[0]*np.cos(a)-p[1]*np.sin(a),j['o'][1]+p[0]*np.sin(a)+p[1]*np.cos(a)) for p in j['t']]).buffer(0); q=[[round(x),round(z)] for x,z in T.buffer(4).simplify(1).exterior.coords][:-1]
if K in cj['mpl']: cj['mp'][cj['mpl'][K]]=q
else: cj['mpl'][K]=len(cj['mp']); cj['mp'].append(q)
json.dump(cj,open(C+'cidade.json','w'),ensure_ascii=False,separators=(',',':'))
b=gzip.decompress(open(C+'pred.bin','rb').read()); N=int(np.frombuffer(b,np.uint32,1)[0]); g=np.frombuffer(b,np.uint8,offset=4); o=[]
for r,tp in enumerate((np.int16,np.int16,np.uint16)): e=g[r*2*N:(r*2+1)*N].astype(int)|(g[(r*2+1)*N:(r*2+2)*N].astype(int)<<8); e=np.where(e&1,-((e+1)>>1),e>>1); o.append((np.cumsum(e)&65535).astype(np.uint16).astype(tp))
L=[g[(6+i)*N:(7+i)*N] for i in range(4)]; assert len(g)==10*N; X,Z,B=o; t=T.buffer(2.5); x0,z0,x1,z1=t.bounds
fora=np.array([i for i in np.where((X/2>x0)&(X/2<x1)&(Z/2>z0)&(Z/2<z1))[0] if t.contains(Point(X[i]/2,Z[i]/2))],int); print('terreno',round(T.area),'construcoes tiradas',len(fora))
if len(fora):
    kk=np.ones(N,bool); kk[fora]=False; s=np.uint32(kk.sum()).tobytes()
    for v in (X[kk],Z[kk],B[kk]): e=np.diff(v.astype(np.int64),prepend=0); e=((e+32768)&65535)-32768; e=np.where(e>=0,2*e,-2*e-1).astype(np.uint16); s+=(e&255).astype(np.uint8).tobytes()+(e>>8).astype(np.uint8).tobytes()
    for c in L: s+=c[kk].tobytes()
    open(C+'pred.bin','wb').write(gzip.compress(s,9))
p=C+'cidade.js'; s=open(p).read(); i=s.index('/*lz*/const FZ=')+15; F,f=json.JSONDecoder().raw_decode(s[i:]); novo=K not in F
F={k:v for kk_,vv in F.items() for k,v in ([(kk_,vv)]+([(K,FI)] if kk_=='davo' else [])) if not(kk_==K)}
s=s[:i]+json.dumps(F,ensure_ascii=False,separators=(',',':'))+s[i+f:]
if novo: assert s.count("'itav camp apoe hort boav dour davo'")==1; s=s.replace("'itav camp apoe hort boav dour davo'","'itav camp apoe hort boav dour davo vere'")
h=open(C+'index.html').read()
if novo:
    for w in (r'cidade\.json',r'pred\.bin'):
        fn=lambda m:m[1]+str(int(m[2])+1); s=re.sub(rf'({w}\?v=)(\d+)',fn,s); h=re.sub(rf'({w}\?v=)(\d+)',fn,h)
    h=re.sub(r'(cidade\.js\?v=)(\d+)',lambda m:m[1]+str(int(m[2])+1),h)
open(p,'w').write(s); open(C+'index.html','w').write(h)
# aba Lancamentos: cartao depois do Lago de Davos
p=M+'lancamentos/index.html'; h=open(p).read(); h=re.sub(r'<article><a class="ft" href="../cidade/\?l=vere".*?</article>\n?','',h,flags=re.S); i=h.index('<article><a class="ft" href="../cidade/?l=davo"'); e=h.index('</article>',i)+10; c=h[i:e]
c=c.replace('?l=davo','?l=vere').replace('?p=davo','?p=vere').replace('davo.webp','vere.webp').replace('o Lago de Davos','o Residencial Veredas').replace('do Lago de Davos','do Residencial Veredas').replace('Lago%20de%20Davos','Residencial%20Veredas').replace('Lago de Davos',FI['n'])
c=re.sub(r'<p class="on">.*?</p>',f'<p class="on">{FI["e"]}</p>',c); c=re.sub(r'<ul class="it">.*?</ul>','<ul class="it">'+''.join(f'<li>{x}</li>' for x in FI['t'])+'</ul>',c); c=re.sub(r'<p class="leg">.*?</p>',f'<p class="leg">{FI["r"]}</p>',c); assert 'avos' not in c and 'davo' not in c; h=h[:e]+'\n'+c+h[e:]; open(p,'w').write(h)
# pagina de dentro: o botao Ver no mapa agora abre a ficha
p=M+'dentro/index.html'; h=open(p).read(); h=h.replace('"mapa":"#aqui=-23.50079,-47.50111",',''); h=h.replace('"mapa": "#aqui=-23.50079,-47.50111", ',''); assert '#aqui=-23.50079' not in h; open(p,'w').write(h)
m=open('../m.sh').read()
if 'alte.webp vere.webp' not in m:
    assert m.count('alte.webp;')==1; m=m.replace('alte.webp;','alte.webp vere.webp;'); m=re.sub(r'if curl -fsSIL \$U/lanc/vere/t3n\.webp >/dev/null 2>&1; then pb vere; (.*?); fi',r'pb vere; curl -fsSL $U/lanc/vere/ent.json -o public/lanc/vere/ent.json; \1',m); assert 'vere/ent.json' in m
open('../m.sh','w').write(m)
