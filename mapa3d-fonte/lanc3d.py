# poe os lancamentos do colab/lanc no mapa: ficha, predio 3D no lugar certo, tira as casas antigas do terreno. uso: python3 lanc3d.py (idempotente nos dados)
import json,re,os,base64,gzip,numpy as np,glob
from shapely.geometry import Polygon,Point
M='../mapa3d/'; C=M+'cidade/'
ILU='Imagens ilustrativas.'
FI=dict(
 itav=dict(n='Mirage Itavuvu',e='Av. Itavuvu, 3049, Jardim Santa Cecília',alt=88,d=[300,165],t=['1 e 2 dormitórios, 36,65 e 43,07 m²','2 torres com lazer na cobertura','Piscina, quadra, pub, coworking e academia','BRT na porta e 5 lojas no térreo'],r='Construlike. Incorporação registrada sob o nº 5 da matrícula 150.000, em 28/08/2026. '+ILU),
 camp=dict(n='Mirage Clube de Campo',e='Av. Eng. Carlos Reinaldo Mendes, 1481',alt=86,d=[330,170],t=['2 dormitórios com suíte, de 37,77 a 46,51 m²','3 torres, 607 apartamentos, todos com varanda e vaga','Casa de campo com piscina para reservar','Coberturas com jacuzzi, sauna e cinema'],r='Construlike. Confira o registro da incorporação comigo. '+ILU),
 apoe=dict(n='Apoena Mangal',e='Rua Barão de Cotegipe, 10, Vila Independência',alt=86,d=[255,150],t=['2 ou 3 dormitórios com 2 suítes, 93, 97 e 99 m²','Torre única, 76 apartamentos, 4 por andar','2 vagas e varanda gourmet','Piscina climatizada, pilates e espaço com piscina privativa'],r='Bonelli. Confira o registro da incorporação comigo. '+ILU),
 hort=dict(n='Morada do Horto',e='Rua Abrahão Pinsky, 121, Zona Norte',alt=66,d=[235,140],t=['2 dormitórios, 43 e 47 m², opção de suíte','Térreo com quintal, 43 e 52 m²','2 torres de 17 andares','Piscina com toboágua, campo de futebol e mini mercado'],r='Bonelli. Em construção. Posição e implantação pelo book. '+ILU),
 boav=dict(n='Morada Boa Vista',e='Alameda Reino Unido, 280, Alto da Boa Vista',alt=76,d=[290,165],t=['2 dormitórios, 46 e 50 m², opção de suíte','Térreo com quintal, 46 e 55 m²','2 torres, 1 vaga','Piscina com toboágua, campo de futebol e academia'],r='Bonelli. O book não traz a implantação: a posição das torres e do lazer no terreno é aproximada. '+ILU),
 dour=dict(n='Campos Dourados',e='Vale do Sereno, Zona Oeste',alt=24,d=[250,150],t=['2 dormitórios, 40,42 m²','Com varanda, 44,71 m²','336 apartamentos em 21 blocos','Piscina, salão de festas, horta e pet place'],r='MRV. Posição pela implantação do book, conferida no satélite. '+ILU),
 davo=dict(n='Lago de Davos',e='Rua Dr. Américo Figueiredo, 4745, Zona Oeste',alt=24,d=[420,270],t=['2 dormitórios, 40,42 m²','Com varanda, 44,71 m²','432 apartamentos em 27 blocos','Térreo com área privativa, churrasqueira e mata preservada'],r='MRV. Posição pela implantação do folder, encaixada no satélite. '+ILU),
 alte=dict(n='Ecivitas Alteza',e='Av. Prof. Milton Almeida dos Santos, perto do Wanel Ville',alt=40,d=[1150,760],t=['Terrenos residenciais e comerciais a partir de 200 m²','917 mil m² de bairro, 188 mil m² de área verde','Parque na beira do Lago do Ipatinga','Avenida comercial, ciclovia e pista de caminhada'],b=[['https://emais.com/terrenos/ecivitas-alteza','Ver o material da loteadora']],r='Emais Urbanismo. Casas e comércios do desenho são ilustrativos. Projeto sujeito a alterações.'))
DIR=dict(itav=(.98,.2),camp=(.45,.9),apoe=(-.35,.94),hort=(.78,.62),boav=(.93,.37),dour=(-.3,-.95),davo=(.6,-.8),alte=(.1,1.))
cj=json.load(open(C+'cidade.json')); LZ=cj.setdefault('lz',{}); novo=[]
for k in FI:
    f=M+'lanc/'+k+'/lugar.json'
    if os.path.exists(f):
        j=json.load(open(f)); 
        if k not in LZ: novo.append(k)
        LZ[k]=j
def mundo(j,p): a=np.radians(j['g']); return (j['o'][0]+p[0]*np.cos(a)-p[1]*np.sin(a),j['o'][1]+p[0]*np.sin(a)+p[1]*np.cos(a))
T={k:Polygon([mundo(j,p) for p in j['t']]).buffer(0) for k,j in LZ.items()}; cj['mp']=[q for q in cj['mp'] if not(isinstance(q,dict))]; marca=cj.setdefault('mpl',{})
for k,t in T.items():
    if k in marca: cj['mp'][marca[k]]=[[round(a),round(b)] for a,b in t.buffer(4).simplify(1).exterior.coords][:-1]
    else: marca[k]=len(cj['mp']); cj['mp'].append([[round(a),round(b)] for a,b in t.buffer(4).simplify(1).exterior.coords][:-1])
json.dump(cj,open(C+'cidade.json','w'),ensure_ascii=False,separators=(',',':'))
# construcoes que estavam no terreno
def le():
    b=gzip.decompress(open(C+'pred.bin','rb').read()); N=int(np.frombuffer(b,np.uint32,1)[0]); g=np.frombuffer(b,np.uint8,offset=4); o=[]
    for r,tp in enumerate((np.int16,np.int16,np.uint16)): e=g[r*2*N:(r*2+1)*N].astype(int)|(g[(r*2+1)*N:(r*2+2)*N].astype(int)<<8); e=np.where(e&1,-((e+1)>>1),e>>1); o.append((np.cumsum(e)&65535).astype(np.uint16).astype(tp))
    return o,[g[(6+i)*N:(7+i)*N] for i in range(4)],N
(X,Z,B),K,N=le(); kk=np.ones(N,bool)
for t in T.values():
    x0,y0,x1,y1=t.buffer(3).bounds; q=t.buffer(2.5)
    for i in np.where((X/2>x0)&(X/2<x1)&(Z/2>y0)&(Z/2<y1))[0]:
        if q.contains(Point(X[i]/2,Z[i]/2)): kk[i]=False
if (~kk).any():
    X,Z,B=X[kk],Z[kk],B[kk]; K=[c[kk] for c in K]; t=np.uint32(len(X)).tobytes()
    for v in (X,Z,B): e=np.diff(v.astype(np.int64),prepend=0); e=((e+32768)&65535)-32768; e=np.where(e>=0,2*e,-2*e-1).astype(np.uint16); t+=(e&255).astype(np.uint8).tobytes()+(e>>8).astype(np.uint8).tobytes()
    for c in K: t+=c.tobytes()
    open(C+'pred.bin','wb').write(gzip.compress(t,9)); q=json.load(open(C+'pred.json')) if os.path.exists(C+'pred.json') else None
print('terrenos',{k:round(t.area) for k,t in T.items()},'construcoes tiradas',int((~kk).sum()),'de',N)
p=C+'cidade.js'; s=open(p).read()
def t_(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
fj='/*lz*/const FZ='+json.dumps({k:dict(v,b=v.get('b',[]),o=DIR[k]) for k,v in FI.items()},ensure_ascii=False,separators=(',',':'))+'; for(const k in FZ) if(D.lz&&D.lz[k]) LANC.push({k,x:D.lz[k].o[0],z:D.lz[k].o[1],...FZ[k]});/*fz*/'
if '/*lz*/' in s: s=re.sub(r'/\*lz\*/.*?/\*fz\*/',lambda m:fj,s,flags=re.S)
else:
    import lanc_cine; s=lanc_cine.antes(s)
    a=s.index('mt=(t,tn)=>{ const m=new THREE.MeshBasicMaterial({map:t,vertexColors:true'); b=s.index("m.customProgramCacheKey=()=>'zaf'; return m; };",a); mt=s[a:b]+"m.customProgramCacheKey=()=>'zaf'; return m; }"
    t_("  const lanca=l=>{ GT.conta('l',l.n);",'  '+fj+"\n  const lanca=l=>{ GT.conta('l',l.n);")
    t_("  const PD=[{u:'../zafira/'",r"""  // lancamentos do colab/lanc: predios sobre o relevo, sem pagina de plantas (lanc3d.py)
  const MB_=(U_,V_)=>async(n,W)=>{ const b=await fetch((W||U_)+n+V_).then(r=>{ if(!r.ok) throw n; return r.arrayBuffer(); }), k=new DataView(b).getUint32(0,true), h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,k))); let o=4+k; const al=v=>v+((4-v%4)%4), P=new Int16Array(b,o,h.nv*3); o+=al(h.nv*6)+h.nv*4; const c=new Uint8Array(b,o,h.nv*4); o+=h.nv*4; const u=new Uint16Array(b,o,h.nv*2); o+=h.nv*4; const I=h.i32?new Uint32Array(b,o,h.ni):new Uint16Array(b,o,h.ni), f=new Float32Array(P.length), q=new Float32Array(h.nv*3); for(let i=0;i<f.length;i++) f[i]=P[i]*h.s; for(let i=0;i<h.nv;i++) for(let j=0;j<3;j++) q[i*3+j]=c[i*4+3]===16?[.34,.44,.54][j]:c[i*4+j]/255; const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(f,3)); g.setAttribute('color',new THREE.BufferAttribute(q,3)); g.setAttribute('uv',new THREE.BufferAttribute(u,2,true)); g.setIndex(new THREE.BufferAttribute(I,1)); g.userData=h; return g; }, EX_=[['zafira',D.zf],['creta',D.cr]].map(([k,d])=>({u:'../lanc/'+k+'/',d,on:1,bin:MB_('','?v=1')}));
  const LZ_=Object.entries(D.lz||{}).map(([k,d])=>({u:'../lanc/'+k+'/',v:'?v=1',d})), lz3=()=>LZ_.forEach(Zq=>{ const dx=Math.hypot(ctl.target.x-Zq.d.o[0],ctl.target.z-Zq.d.o[1]); if(Zq.on||cam.position.distanceTo(ctl.target)>(innerWidth<760?3200:4800)||dx>(innerWidth<760?1700:2400)) return; Zq.on=1; (async()=>{ try{
    const U_=Zq.u, V_=Zq.v, bin=MB_(U_,V_), L_=new THREE.TextureLoader(), tx=(Zq.bin=bin,n=>n)&&((n,ch)=>new Promise((ok,no)=>L_.load(U_+n+'.webp'+V_,t=>{ t.flipY=!!ch; t.generateMipmaps=!!ch; t.minFilter=ch?THREE.LinearMipmapLinearFilter:THREE.LinearFilter; t.anisotropy=ch?8:1; ok(t); },0,no)));
    const MT_; const j=await fetch(U_+'cena.json'+V_).then(r=>r.json()), A_=(n,f)=>Promise.all([...Array(n).keys()].map(f)), [to,la,T,N,ll,nl,ch,nc]=await Promise.all([j.nt?bin('torre.bin'):null,bin('lazer.bin'),A_(j.nt,i=>tx('t'+(i+1))),A_(j.nt,i=>tx('t'+(i+1)+'n')),tx('lazer'),tx('lazern'),tx('chao',1),tx('chaon',1)]), G=new THREE.Group(), [x,z]=Zq.d.o, gi=-Zq.d.g*Math.PI/180, co=Math.cos(gi), si=Math.sin(gi), Hl=(a,b)=>H(x+a*co+b*si,z-a*si+b*co), h=j.pl?(Hl(0,0)+Math.max(...Zq.d.t.map(p=>Hl(p[0],p[1]))))/2:Hl(0,0), yb=(a,b,r=6)=>j.pl?0:(Hl(a-r,b)+Hl(a+r,b)+Hl(a,b-r)+Hl(a,b+r))/4-h;
    const ms=T.map((t,i)=>mt(t,N[i])); j.t.forEach(p=>{ const m=new THREE.Mesh(to,ms[p[3]]); m.position.set(p[0],yb(p[0],p[1],8),p[1]); m.rotation.y=-p[2]; G.add(m); });
    { const g=la.userData.g, I=la.index, P=la.attributes.position; g.forEach(([k,a],i)=>{ const b=i+1<g.length?g[i+1][1]:I.count, y=yb(...j.lg[k],3)+(j.pl?0:.32); let lo=1e9, hi=-1; for(let q=a;q<b;q++){ const v=I.getX(q); if(v<lo) lo=v; if(v>hi) hi=v; } for(let v=lo;v<=hi;v++) P.setY(v,P.getY(v)+y); }); la.computeBoundingSphere(); G.add(new THREE.Mesh(la,mt(ll,nl))); }
    { const [a0,b0,a1,b1]=j.tx, s=Math.max(2.5,Math.max(a1-a0,b1-b0)/90), nx=Math.ceil((a1-a0)/s)+1, nz=Math.ceil((b1-b0)/s)+1, P=[], W=[], I=[]; for(let q=0,k=0;q<nz;q++) for(let i=0;i<nx;i++,k++){ const u=i/(nx-1), v=q/(nz-1), a=lerp(a0,a1,u), b=lerp(b0,b1,v); P.push(a,j.pl?Math.min(Hl(a,b)-h+.3,2.4):Hl(a,b)-h+.3,b); W.push(u,1-v); if(i&&q) I.push(k-nx-1,k-1,k-nx,k-nx,k-1,k); } const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(P,3)); g.setAttribute('uv',new THREE.Float32BufferAttribute(W,2)); g.setIndex(I); const m=new THREE.MeshBasicMaterial({map:ch,transparent:true,alphaTest:.05,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-6}); m.onBeforeCompile=s=>{ s.uniforms.noite=U0; s.uniforms.tN={value:nc}; s.fragmentShader='uniform float noite;uniform sampler2D tN;\n'+s.fragmentShader.replace('#include <fog_fragment>','if(noite>.01) gl_FragColor.rgb=mix(gl_FragColor.rgb,texture2D(tN,vUv).rgb,noite*.94);\n#include <fog_fragment>'); }; m.customProgramCacheKey=()=>'lzp'; const e=new THREE.Mesh(g,m); e.renderOrder=0; G.add(e); }
    await Promise.all(Object.entries(j.i).map(async([q,L])=>{ const g=await bin('m_'+q+'.bin',q==='arl'||q[0]==='k'?'../lanc/':'../creta/'); g.computeVertexNormals(); const m=new THREE.InstancedMesh(g,new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),L.length), A=new THREE.Matrix4(), R=new THREE.Quaternion(), up=new V3(0,1,0), c=new THREE.Color(); L.forEach((p,i)=>{ m.setMatrixAt(i,A.compose(new V3(p[0],(p[4]&&j.pl?p[4]:Hl(p[0],p[1])-h)-.02,p[1]),R.setFromAxisAngle(up,-p[2]),new V3(p[3],p[3],p[3]))); if(q==='arl') m.setColorAt(i,c.setHSL(.24+.05*Math.sin(i*7.1),.10,.86+.14*Math.sin(i*3.7))); }); m.frustumCulled=false; G.add(m); }));
    const M={g:G,b:qual(x,z)||null,h}; G.position.set(x,h,z); G.rotation.y=gi; cena.add(G); MODS.push(M); }catch(e){ Zq.on=0; Zq.er=(Zq.er||0)+1; if(Zq.er>3) Zq.on=1; console.warn(Zq.u,e); } })(); });
  // capricho nos 200 m em volta (entorno200.py): calcada, guia, faixa, poste, arvore de rua, carro, gramados e piscinas vistos no satelite
  const ent3=()=>LZ_.concat(EX_).forEach(Zq=>{ const dt=cam.position.distanceTo(ctl.target)+Math.max(0,Math.hypot(ctl.target.x-Zq.d.o[0],ctl.target.z-Zq.d.o[1])-500); if(Zq.E){ Zq.E.visible=dt<1700; return; } if(Zq.e||dt>1300||Zq.on!==1) return; Zq.e=1; (async()=>{ try{ const j=await fetch(Zq.u+'ent.json?v=1').then(r=>{ if(!r.ok) throw r.status; return r.json(); }), G=new THREE.Group(), [x,z]=Zq.d.o, h=H(x,z), P=[], C=[], pz_=innerWidth<760?.6:1;
      j.m.forEach(([r,g,b,t,q])=>{ for(let i=0;i<q.length;i+=2){ const a=q[i]/10, c=q[i+1]/10, s=1+.06*Math.sin(a*1.7+c*2.3); P.push(a,H(x+a,z+c)-h+(t===3?.34:t===2?.30:.24),c); C.push(r*s,g*s,b*s); } });
      const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(P,3)); g.setAttribute('color',new THREE.Float32BufferAttribute(C,3)); { const n=new Float32Array(P.length); for(let i=1;i<n.length;i+=3) n[i]=1; g.setAttribute('normal',new THREE.BufferAttribute(n,3)); } const m=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4}); const e=new THREE.Mesh(g,m); e.renderOrder=2; G.add(e);
      await Promise.all(Object.entries(j.i).map(async([q,L])=>{ if(pz_<1) L=L.filter((_,i)=>i%5<3); const n=q==='poste'?'kp':q, g=await (Zq.bin)('m_'+n+'.bin',n==='arl'||n==='kp'?'../lanc/':'../creta/'); g.computeVertexNormals(); const m=new THREE.InstancedMesh(g,new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),L.length), A=new THREE.Matrix4(), R=new THREE.Quaternion(), up=new V3(0,1,0), c=new THREE.Color(); L.forEach((p,i)=>{ m.setMatrixAt(i,A.compose(new V3(p[0],H(x+p[0],z+p[1])-h+.1,p[1]),R.setFromAxisAngle(up,-p[2]),new V3(p[3],p[3],p[3]))); if(q==='arl') m.setColorAt(i,i%9===4?c.setRGB(1.9,.75,1.5):c.setHSL(.24+.05*Math.sin(i*7.1),.10,.86+.14*Math.sin(i*3.7))); }); m.frustumCulled=false; G.add(m); }));
      G.position.set(x,h,z); Zq.E=G; cena.add(G); MODS.push({g:G,b:qual(x,z)||null,h}); }catch(e){ console.warn('entorno',Zq.u,e); } })(); });
  const PD=[{u:'../zafira/'""")
    t_("const MT_;","const "+mt+";")
    t_("const zaf=()=>{ const dd=","const zaf=()=>{ lz3(); ent3(); const dd=")
    s=lanc_cine.depois(s)
open(p,'w').write(s)
h=open(C+'index.html').read(); h=re.sub(r'(cidade\.js\?v=)\d+',r'\g<1>52',h)
if 'cine-v1' not in h: h=h.replace('</style>','/*cine-v1*/body:has(#sair:not([hidden]))::after{content:"";position:fixed;inset:0;pointer-events:none;z-index:1;background:radial-gradient(ellipse at 50% 46%,transparent 54%,rgba(0,0,0,.46) 100%)}\n</style>',1)
for f_ in __import__('glob').glob(C+'../lanc/*/cena.json'): q_=json.load(open(f_)); q_['sol']=62 if '/itav/' in f_ else 32; json.dump(q_,open(f_,'w'),separators=(',',':')); h=re.sub(r'(cidade\.json\?v=)\d+',r'\g<1>4',h); h=re.sub(r'(pred\.bin\?v=)\d+',r'\g<1>2',h); open(C+'index.html','w').write(h)
s=open(p).read(); s=re.sub(r'(cidade\.json\?v=)\d+',r'\g<1>4',s); s=re.sub(r'(pred\.bin\?v=)\d+',r'\g<1>2',s); open(p,'w').write(s)
