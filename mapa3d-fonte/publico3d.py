# nova rodoviaria e IFSP em 3D (colab/lanc/publico.py) e capricho no viaduto do Itangua. Roda depois do dentro.py e antes do protege.py. Idempotente.
import json,re,os,gzip,numpy as np
from shapely.geometry import Polygon,Point
M='../mapa3d/'; C=M+'cidade/'; KS=('rodo','ifsp'); V='57'
cj=json.load(open(C+'cidade.json')); LZ=cj['lz']
for k in KS: LZ[k]=json.load(open(M+'lanc/'+k+'/lugar.json'))
def mundo(j,p): a=np.radians(j['g']); return (j['o'][0]+p[0]*np.cos(a)-p[1]*np.sin(a),j['o'][1]+p[0]*np.sin(a)+p[1]*np.cos(a))
T={k:Polygon([mundo(LZ[k],p) for p in LZ[k]['t']]).buffer(0) for k in KS}; marca=cj['mpl']
for k,t in T.items():
    q=[[round(a),round(b)] for a,b in t.buffer(4).simplify(1).exterior.coords][:-1]
    if k in marca: cj['mp'][marca[k]]=q
    else: marca[k]=len(cj['mp']); cj['mp'].append(q)
for n,k in (('Nova Rodoviária de Sorocaba','rodo'),):
    if not any(l[1]==n for l in cj['lg']): cj['lg'].append([cj['lg'][6][0],n,round(LZ[k]['o'][0]),round(LZ[k]['o'][1])])
json.dump(cj,open(C+'cidade.json','w'),ensure_ascii=False,separators=(',',':'))
b=gzip.decompress(open(C+'pred.bin','rb').read()); N=int(np.frombuffer(b,np.uint32,1)[0]); g=np.frombuffer(b,np.uint8,offset=4); o=[]
for r,tp in enumerate((np.int16,np.int16,np.uint16)): e=g[r*2*N:(r*2+1)*N].astype(int)|(g[(r*2+1)*N:(r*2+2)*N].astype(int)<<8); e=np.where(e&1,-((e+1)>>1),e>>1); o.append((np.cumsum(e)&65535).astype(np.uint16).astype(tp))
X,Z,B=o; K=[g[(6+i)*N:(7+i)*N] for i in range(4)]; kk=np.ones(N,bool)
for t in T.values():
    x0,y0,x1,y1=t.buffer(3).bounds; q=t.buffer(2.5)
    for i in np.where((X/2>x0)&(X/2<x1)&(Z/2>y0)&(Z/2<y1))[0]: kk[i]=not q.contains(Point(X[i]/2,Z[i]/2))
if (~kk).any():
    X,Z,B=X[kk],Z[kk],B[kk]; K=[c[kk] for c in K]; t=np.uint32(len(X)).tobytes()
    for v in (X,Z,B): e=np.diff(v.astype(np.int64),prepend=0); e=((e+32768)&65535)-32768; e=np.where(e>=0,2*e,-2*e-1).astype(np.uint16); t+=(e&255).astype(np.uint8).tobytes()+(e>>8).astype(np.uint8).tobytes()
    for c in K: t+=c.tobytes()
    open(C+'pred.bin','wb').write(gzip.compress(t,9))
print('construcoes tiradas',int((~kk).sum()),'de',N)
ob=json.load(open(C+'obras.json'))
for x in ob['o']:
    if x['n']=='Nova rodoviária' and 'ilustrativo' not in x['s']: x['s']+=' O prédio no mapa é um desenho ilustrativo, feito a partir do projeto que a Prefeitura divulgou.'
ob['o']=[x for x in ob['o'] if x['n']!='Cidade dos Autistas']   # fora ate sair o projeto oficial (pedido do Jackson, 01/01/2027)
json.dump(ob,open(C+'obras.json','w'),ensure_ascii=False,separators=(',',':'))
s=open(C+'cidade.js').read()
# agua mal lida no satelite (telhado azul) nao vira lagoa
for k in LZ:
    f=M+f'lanc/{k}/ent.json'
    if not os.path.exists(f): continue
    j=json.load(open(f)); n=0
    for m in j['m']:
        if m[2]>m[0]+.15: P=m[4]; Q=[v for i in range(0,len(P),6) if max(abs(P[i]-P[i+2]),abs(P[i]-P[i+4]),abs(P[i+1]-P[i+3]),abs(P[i+1]-P[i+5]))<=90 for v in P[i:i+6]]; n+=len(P)-len(Q); m[4]=Q
    if n: json.dump(j,open(f,'w'),separators=(',',':')); print(k,'agua falsa tirada',n//6)
# no tour, o proximo predio ja vai baixando
a="dx=Math.hypot(ctl.target.x-Zq.d.o[0],ctl.target.z-Zq.d.o[1]); if(Zq.on||"
if a in s: s=s.replace(a,"nx=TU.on&&TU.K[Math.floor(TU.t/7)+2], pf=nx&&Math.hypot(nx[1]-Zq.d.o[0],nx[2]-Zq.d.o[1])<60, dx=pf?0:Math.hypot(ctl.target.x-Zq.d.o[0],ctl.target.z-Zq.d.o[1]); if(Zq.on||!pf&&")
if '/*itg*/' not in s:
    a="const V=D.vp||[]; if(V.length){ const o=new THREE.InstancedMesh("; assert s.count(a)==1
    # viaduto Eng. Eraldo Couto Campelo: calcada, guarda-corpo azul e poste, pela foto da inauguracao
    n="""/*itg*/{ const v=VDS.find(v=>Math.hypot(v.p[0][0]+5311.7,v.p[0][1]-1204)<3); if(v){ const P=[],C=[], f=(a,b,c,d,k)=>{ for(const q of [a,b,c,a,c,d]){ P.push(...q); C.push(...k); } }, cx=(x,y,z,l,h,w,c,s,k)=>{ const q=(i,j,t)=>[x+c*i*l-s*j*w,y+t*h,z+s*i*l+c*j*w], A=[q(-1,-1,0),q(1,-1,0),q(1,1,0),q(-1,1,0)], B=[q(-1,-1,1),q(1,-1,1),q(1,1,1),q(-1,1,1)]; f(...B,k); for(let i=0;i<4;i++){ const e=(i+1)%4, t=i%2?.8:.92; f(A[i],A[e],B[e],B[i],k.map(u=>u*t)); } }, AZ=[.10,.30,.66], W=4.75; let ps=0,bs=0;
        for(let i=1;i<v.p.length;i++){ const [x0,z0,y0]=v.p[i-1],[x1,z1,y1]=v.p[i]; if(Math.min(y0,y1)<1.2) continue; const L=Math.hypot(x1-x0,z1-z0), c=(x1-x0)/L,s=(z1-z0)/L, h0=H(x0,z0)+.9+y0,h1=H(x1,z1)+.9+y1, at=(t,d,u)=>[x0+(x1-x0)*t-s*d,h0+(h1-h0)*t+u,z0+(z1-z0)*t+c*d];
          f(at(0,W-1.7,.2),at(1,W-1.7,.2),at(1,W,.2),at(0,W,.2),[.74,.73,.70]); f(at(0,W-1.7,0),at(1,W-1.7,0),at(1,W-1.7,.2),at(0,W-1.7,.2),[.88,.87,.83]);
          for(const u of [1.12,1.42,1.72]) for(const r of [-.04,.04]) f(at(0,W+.25+r,u),at(1,W+.25+r,u),at(1,W+.25+r,u+.09),at(0,W+.25+r,u+.09),AZ); f(at(0,W+.19,1.81),at(1,W+.19,1.81),at(1,W+.31,1.81),at(0,W+.31,1.81),AZ);
          for(;bs<L;bs+=1.5){ const q=at(bs/L,W+.25,.85); cx(q[0],q[1],q[2],.05,.96,.05,c,s,AZ); } bs-=L;
          for(;ps<L;ps+=32){ const q=at(ps/L,-W-.25,.8), e=at(ps/L,-W+1.1,9.6); cx(q[0],q[1],q[2],.09,8.9,.09,c,s,[.62,.64,.66]); cx((q[0]+e[0])/2,e[1],(q[2]+e[2])/2,.06,.12,.75,c,s,[.62,.64,.66]); cx(e[0],e[1]-.05,e[2],.16,.14,.42,c,s,[1.1,1.05,.92]); } ps-=L; }
        const g=new THREE.BufferGeometry(); g.setAttribute('position',F(P,3)); g.setAttribute('color',F(C,3)); g.computeVertexNormals(); cena.add(new THREE.Mesh(g,mc)); } }
      """
    s=s.replace(a,n+a)
s=s.replace('pred.bin?v=2','pred.bin?v=3').replace('obras.json?v=1','obras.json?v=2').replace('cidade.json?v=4','cidade.json?v=5')
a='<button class="acao" data-g_="p|${o.x}|${o.z}|${E(o.n)}">Ir para cá</button>${b&&b.im?'
if 'dentro/?p=rodo' not in s: i=s.index(a,s.index('<span class="obt">Em obra</span>')); s=s[:i]+"${o.n==='Nova rodoviária'?'<a class=\"acao\" href=\"../dentro/?p=rodo\">Andar na rodoviária em 3D</a>':''}"+s[i:]
# videos por lugar: agora cabem varios no mesmo bairro
if 'VL=new Map' not in s:
    def tr(a,b):
        global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
    tr("let V=new Map(), MU=[];","let V=new Map(), VL=new Map(), MU=[];")
    tr("for(const [n,u] of L) if(n&&okU(u)) V.set(nm(n),[n,u]); };","for(const [n,u,t] of L) if(n&&okU(u)){ const k=nm(n), a=VL.get(k)||[]; V.set(k,[n,u]); if(!a.some(q=>q[0]===u)) a.push([u,t||'']); VL.set(k,a); } };")
    i=s.index("const video=n=>{ const v=vd(n);"); j=s.index("};",i)+2
    s=s[:i]+'const video=n=>{ const a=VL.get(nm(n))||[], b=([u,t])=>`<a class="vdb" style="width:100%;display:flex;align-items:center;text-decoration:none;margin-top:6px;box-sizing:border-box;padding:10px 14px;height:auto;min-height:44px;text-align:left;line-height:1.25" href="${E(u)}" target="_blank" rel="noopener">▶&nbsp; ${E(t||\'Ver o vídeo no \'+app(u))}</a>`; return a.length<3?a.map(b).join(\'\'):b(a[0])+`<details style="margin-top:6px"><summary style="cursor:pointer;padding:10px 4px;color:#fff">Mais ${a.length-1} vídeos daqui</summary>${a.slice(1).map(b).join(\'\')}</details>`; };'+s[j:]
    i=s.index("<ul class=\"twl\">${N.map(v=>`<li><button data-v_"); j=s.index("</ul>`",i)
    s=s[:i]+"<ul class=\"twl\">${N.flatMap(v=>(VL.get(nm(v[0]))||[[v[1],'']]).map(([u,t])=>`<li><a href=\"${E(u)}\" target=\"_blank\" rel=\"noopener\" style=\"display:flex;justify-content:space-between;gap:10px;padding:11px 4px;color:inherit;text-decoration:none\"><span>▶ ${E(v[0])}</span><small>${E(t||app(u))}</small></a></li>`)).join('')}"+s[j:]
    tr("videos.json?v=1","videos.json?v=2")
    tr("const l=LANC.find(l=>nm(l.n)===q); if(l) return [l.x,l.z,0,-1];","const l=LANC.concat(PUB).find(l=>nm(l.n)===q)||PUB.find(l=>0); if(l) return [l.x,l.z,0,-1];")
    tr("pz.b=cl(pz.b+(e.clientY-y)*k,-1.1,1.3)","pz.b=cl(pz.b-(e.clientY-y)*k,-1.1,1.3)")
# tour: todos os lancamentos e as obras da cidade, do mais perto para o mais perto
if 'LANC.concat(PUB' not in s:
    i=s.index("  const rota=()=>{"); j=s.index("\n",i)
    s=s[:i]+"""  const PUB=[['Nova rodoviária','rodo',-7437,4045,[-.5,-.87],'Em obra, no km 106 da Raposo. Desenho a partir do projeto da Prefeitura','18 plataformas e 20 mil m² de construção',210,120],['Instituto Federal, o IFSP','ifsp',-7371,3838,[-.93,.36],'Campus novo, aberto em abril de 2026','Do lado da nova rodoviária',190,110],['Viaduto do Itanguá','vd',-5557,1106,[-.4,.9],'Eng. Eraldo Couto Campelo','Av. Américo Figueiredo por cima da marginal',210,80]].map(p=>({n:p[0],k:p[1],x:p[2],z:p[3],o:p[4],a:p[5],b:p[6],d:[p[7],p[8]],pub:1}));
  const rota=()=>{ const m=innerWidth<760?1.35:1, K=[['Tour: lançamentos e obras de Sorocaba',-1373,886,4600,3300]], F=LANC.concat(PUB); let p=[-1373,886]; while(F.length){ let b=0,q=1e9; F.forEach((l,i)=>{ const e=Math.hypot(l.x-p[0],l.z-p[1]); if(e<q){ q=e; b=i; } }); const l=F.splice(b,1)[0], o=l.o||[-.93,.36], g=Math.atan2(o[0],o[1]), G=l.k==='alte'?2.1:l.k==='davo'||l.k==='dour'?1.35:1; p=[l.x,l.z]; if(l.pub) K.push([l.n+' · '+l.a,l.x,l.z,l.d[0]*1.5*m,l.d[1]*1.5*m,g-.5],[l.n+' · '+l.b,l.x,l.z,l.d[0]*.8*m,l.d[1]*.7*m,g+.35]); else K.push([l.n+' · '+l.e,l.x,l.z,400*m*G,230*m*G,g-.45],[l.n+' · '+l.t[0]+'. '+l.t[1],l.x,l.z,190*m*G,90*m*G,g+.3]); } K[0].push(K[1][5]-.5); { const q=K[K.length-1].slice(); q[5]+=.2; K.push(q); } return K; };"""+s[j:]
    a="$('tour').onclick=tour;"; assert s.count(a)==1; s=s.replace(a,a+" { const b=document.createElement('button'); b.id='prox'; b.textContent='Próximo';  $('grava').after(b); b.onclick=()=>{ const i=Math.floor(TU.t/7), n=TU.K[i+1]&&TU.K[i+1][0].split(' · ')[0]; let j=i+2; while(TU.K[j]&&TU.K[j][0].split(' · ')[0]===n) j++; TU.t=Math.max(TU.t,(j-1)*7+.01); }; }")
open(C+'cidade.js','w').write(s)
h=open(C+'index.html').read()
if '/*tour2*/' not in h: h=h.replace('</style>','/*tour2*/@media(max-width:760px){#sair{flex-wrap:wrap;width:auto;gap:8px;padding:11px 12px}#sair #dica{flex:1 0 100%}#sair button{flex:1;padding:0 8px}}</style>',1)
h=h.replace('pred.bin?v=2','pred.bin?v=3').replace('cidade.json?v=4','cidade.json?v=5'); open(C+'index.html','w').write(re.sub(r'(cidade\.js\?v=)\d+',r'\g<1>'+V,h))
# ligacao de cada projeto com a pista de verdade: ponta da rua interna -> ponto da rua do mapa (rua local, 0)
from shapely.geometry import LineString
from shapely.ops import nearest_points
cj=json.load(open(C+'cidade.json')); base=cj['r'] if 'lig' not in cj else cj['r'][:cj['lig']]; cj['lig']=len(base); RR=[]
for r_ in base:
    p=[];x=z=0.
    for i in range(1,len(r_)-1,2): x+=r_[i]; z+=r_[i+1]; p.append((x,z))
    if len(p)>1: RR.append(LineString(p))
rod=lambda a,b_:mundo(LZ['rodo'],(a,b_))
LG_=[[rod(-74,-66)],[rod(-66,-95)],[rod(62,-62),rod(62,-118)],[(-7429,3808)],[(-5663,-4878)],[(-5671,-4928)],[(1623,-840)],[(-5666,364)]]
LG_.append([mundo(LZ['itav'],(57,2))])
for k in ('boav',):                                             # da beira do lote, entrando um pouco, ate a pista
    T_=Polygon([mundo(LZ[k],q) for q in LZ[k]['t']]).buffer(0); g=min(RR,key=lambda g:g.distance(T_)); a_,b_=nearest_points(T_,g); d_=max(a_.distance(b_),.1); c_=T_.centroid; n_=((a_.x-b_.x)/d_,(a_.y-b_.y)/d_); LG_.append([(a_.x+n_[0]*7,a_.y+n_[1]*7)])
nv=[]
for P in LG_:
    e=P[-1]; g=min(RR,key=lambda g:g.distance(Point(e))); q=nearest_points(Point(e),g)[1]; P=P+[(q.x,q.y)]; f=[0]; X0=Z0=0
    for x,z in P: a_,b_=round(x-X0,1),round(z-Z0,1); f+=[a_,b_]; X0+=a_; Z0+=b_
    nv.append(f); print('liga',[tuple(map(round,p)) for p in P])
cj['r']=base+nv; json.dump(cj,open(C+'cidade.json','w'),ensure_ascii=False,separators=(',',':'))
s=open(C+'cidade.js').read(); h=open(C+'index.html').read()
for a in ('cidade.json?v=5',): s=s.replace(a,'cidade.json?v=6'); h=h.replace(a,'cidade.json?v=6')
s=s.replace('obras.json?v=2','obras.json?v=3'); open(C+'cidade.js','w').write(s); open(C+'index.html','w').write(h)
