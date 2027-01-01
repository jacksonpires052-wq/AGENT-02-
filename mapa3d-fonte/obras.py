# botao Em obra: monta mapa3d/cidade/obras.json e poe o filtro no mapa. Roda por ultimo, em cima do cidade.js (como o telhado.py)
import json,re,math
R={r['i']:r for r in json.load(open('dados/obras_osm.json'))}; rd=lambda P:[round(v) for p in P for v in p]
S='https://noticias.sorocaba.sp.gov.br/'; J='https://www.jornalcruzeiro.com.br/sorocaba/noticias/2026/'; MG='https://www.magnumconstrutora.com.br/empreendimento/'; JC='https://jcrincorporadora.com.br/'
def circ(x,z,r=32): return [[x+r*math.cos(a*math.pi/8),z+r*math.sin(a*math.pi/8)] for a in range(16)]
O=[]; usado=set()
def ob(n,g,s,q,f,u,d,ids=(),xz=None,lin=(),ap=0):
    P=[rd(R[i]['P']) for i in ids]; L=[rd(R[i]['P']) for i in lin]; usado.update(ids); usado.update(lin)
    if xz and not P and not L: P=[rd(circ(*xz))]
    if not xz: a=(ids or lin)[0]; xz=(R[a]['x'],R[a]['z'])
    o=dict(n=n,g=g,x=xz[0],z=xz[1],s=s,f=f,u=u,d=d)
    if q: o['q']=q
    if P: o['P']=P
    if L: o['L']=L
    if ap: o['a']=1
    O.append(o)
# da cidade: so com noticia ou pagina oficial
ob('Nova rodoviária','c','Em obra, um pouco mais da metade pronta. O prazo venceu em 31/12/2026, sem nova data.','', 'Portal Porque','https://www.portalporque.com.br/sorocaba-regiao/r-20-mi-mais-cara-entrega-da-nova-rodoviaria-atrasa-pela-terceira-vez','31/12/2026',[1532355557])
ob('Policlínica Municipal','c','Obra na fase de acabamento e área externa.','entre fevereiro e março de 2027','Jornal Cruzeiro do Sul',J+'10/766702-predio-da-nova-policlinica-de-sorocaba-deve-ficar-pronto-ate-marco.html','19/10/2026',[1293306035])
ob('Ligação São Bento e Carandá, com ponte','c','Fase final. Ponte 98% pronta e pavimentação em 90%.','primeiro trimestre de 2027','Prefeitura de Sorocaba',S+'obras-do-complexo-viario-entre-os-bairros-caranda-e-parque-sao-bento-entra-na-fase-final','27/11/2026',xz=(-6900,-7650),ap=1)
O[-1].pop('P'); O[-1]['L']=[[-6480,-7190,-6640,-7360,-6820,-7560,-6980,-7780,-7080,-8020]]
it=[[-5331,3320],[-5633,3471],[-5592,3095],[-5500,2762],[-5456,2657],[-5408,2561],[-5399,2388],[-5453,2208],[-5422,2135],[-5411,1891],[-5447,1541],[-5521,1333],[-5806,1378]]
ob('Marginal Itanguá, segunda fase','c','Em obra. A Justiça liberou a retomada, mas a decisão é provisória.','','Jornal Cruzeiro do Sul',J+'10/766563-trf-3-libera-retomada-dasobras-da-marginal-itangua.html','15/10/2026',xz=(-5411,2300),ap=1); O[-1].pop('P'); O[-1]['L']=[rd(it)]
ob('Marginal Direita do rio Sorocaba','c','Começou a limpeza do terreno, da Alameda Batatais até a Rua Saliba Mota.','','Portal Porque','https://www.portalporque.com.br/sorocaba-regiao/exclusivo-manga-iniciou-obras-da-marginal-direita-sem-ter-dados-basicos-sobre-o-rio-sorocaba','26/12/2026',lin=[1177230592,1177231771,1177234400,1177234401,1177234402,1177234403,1178117925,1178117926],ap=1)
ob('Praça Aquiles Soares','c','Revitalização começou em 10/12/2026.','60 dias de obra','Prefeitura de Sorocaba',S+'prefeitura-da-inicio-a-revitalizacao-da-praca-aquiles-soares-na-zona-oeste/','10/12/2026',xz=(-6609,2936))
ob('Praça Eliana Antunes Gomes','c','Revitalização começou em 11/12/2026, com parquinho e mini parque aquático.','90 dias de obra','Prefeitura de Sorocaba',S+'prefeitura-de-sorocaba-inicia-revitalizacao-de-praca-na-vila-haro','11/12/2026',xz=(1438,1097))
ob('Travessia da Av. Padre Joaquim Gonçalves Pacheco','c','Troca da tubulação sob a ponte, desde 13/10/2026.','120 dias de obra','Prefeitura de Sorocaba',S+'saae-sorocaba-inicia-trabalhos-para-troca-de-travessia-sobre-corrego-no-jardim-sao-paulo','13/10/2026',xz=(-5196,3900),ap=1)
ob('Novo acesso na João Leme dos Santos','c','Obra do novo acesso, entre o km 109,7 e o 109,9. O prazo era 15/11/2026 e a obra seguia aberta na página.','','Artesp','https://ccm.artesp.sp.gov.br/rodovias/intervencoes-viarias/ob985','22/11/2026',xz=(-8004,9500))
ob('Cacau Park','c','Parque em obra, em Itu, na divisa com Sorocaba.','2027','OpenStreetMap','https://www.openstreetmap.org/way/1454326019','02/11/2026',[1454326019])
# predios com pagina da construtora
ob('Evolution Unique','p','Em obra. Apartamentos de 72 a 142 m².','','Magnum Construtora',MG+'evolution-unique','01/01/2027',xz=(-2743,4934))
ob('Ecco Boa Vista','p','Em obra. Apartamentos de 2 dormitórios com suíte.','','Magnum Construtora',MG+'ecco-boa-vista','01/01/2027',[1414221350])
ob('Vila Évora','p','Em obra. Casas em condomínio, de 2 e 3 dormitórios.','','Magnum Construtora',MG+'vila-evora','01/01/2027',xz=(-8437,-639),ap=1)
ob('Pateo Aruba','p','Em obra. Casas e apartamentos de 2 dormitórios.','','Magnum Construtora',MG+'pateo-aruba','01/01/2027',xz=(7480,-4629),ap=1)
ob('Tropical Park','p','92,85% da obra pronta, na página vista em dezembro de 2026.','','JCR Incorporadora',JC+'tropical-park-residencial/','06/12/2026',xz=(-5774,3985))
ob('Green Life Residence','p','25,82% da obra pronta, na página vista em outubro de 2026.','','JCR Incorporadora',JC+'greenlife-residence/','19/10/2026',[1571361603])
ob('Reserva Ville','p','12,48% da obra pronta, na página vista em setembro de 2026.','','JCR Incorporadora',JC+'reserva-ville/','05/09/2026',[1512530279])
# resto: marcado como em obra no OpenStreetMap de novembro de 2025 para ca, dentro de Sorocaba
fora={1467700105,925938602}; TP={'commercial':('m','Obra comercial'),'industrial':('m','Obra industrial'),'religous':('m','Obra de igreja')}; br=lambda d:'/'.join(d.split('-')[::-1]); NM={'Residencial reserva dos Lagos':'Residencial Reserva dos Lagos'}
A=[r for r in R.values() if r['k']!='via' and r['s'] and r['d']>='2025-11' and r['i'] not in usado|fora]
for r in A:
    g,n=TP.get(r['t'].get('construction'),('p','Obra residencial' if r['k']=='area' else 'Prédio em obra')); nome=NM.get(r['n'],r['n'])
    if re.search('Supermercado|Pátio Ibiti|Pátio Boa',nome): g='m'
    if re.search('Escola|Creche',nome): g='c'
    q=next((o for o in O if not nome and o.get('o') and o['n']==n and math.hypot(o['x']-r['x'],o['z']-r['z'])<330),None)
    if q: q['P'].append(rd(r['P'])); q['d']=max(q['d'],br(r['d']),key=lambda t:t.split('/')[::-1]); continue
    o=dict(n=nome or n,g=g,x=r['x'],z=r['z'],o=1,d=br(r['d']),f='OpenStreetMap',u=f"https://www.openstreetmap.org/way/{r['i']}",P=[rd(r['P'])])
    if not nome: o['v']=1
    O.append(o)
V=[rd(r['P']) for r in R.values() if r['k']=='via' and r['s'] and r['d']>='2025-11' and r['i'] not in usado and not(-10100<r['x']<-9100 and -100<r['z']<600)]
ob('Avenida John Boyd Dunlop','c','Trecho marcado como em obra no OpenStreetMap.','','OpenStreetMap','https://www.openstreetmap.org/way/1177276870','05/06/2026',lin=[1177276870,1177282728]); O[-1]['o']=1
json.dump({'o':O,'v':V},open('../mapa3d/cidade/obras.json','w'),ensure_ascii=False,separators=(',',':'))
import collections; print(len(O),collections.Counter(o['g'] for o in O),'sem nome',sum(1 for o in O if o.get('v')),'ruas',len(V))
# codigo
p='../mapa3d/cidade/cidade.js'; s=open(p).read(); hp='../mapa3d/cidade/index.html'; h=open(hp).read()
def t(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
if 'XT.obra=' in s: raise SystemExit('mapa ja tem o filtro, so a base foi refeita')
t("const faixa=(Q,c,l,o)=>{","const faixa=(Q,c,l,o,gr=RG)=>{"); t("m.renderOrder=900+o; RG.add(m); };","m.renderOrder=900+o; gr.add(m); };")
t("RG.visible=v; if(v) uW.value=","RG.visible=v; const vo=modo==='obra'&&!(sel&&alvo)&&!pz; OG.visible=vo; if(vo) oT.value=(Math.sin(performance.now()*.0024)+1)*.5; if(v||vo) uW.value=")
t("    // onibus: itinerario oficial",r"""    // em obra: tudo em vermelho, com contorno de verdade quando existe (obras.py)
    const OG=new THREE.Group(); OG.visible=false; cena.add(OG); const oT={value:0}, OC=[['Tudo',''],['Da cidade','c'],['Prédios e casas','p'],['Comércio e indústria','m']]; let OB=null, po=null, oF='', oL=innerWidth>=760;
    const par=a=>{ const P=[]; for(let i=0;i<a.length;i+=2) P.push([a[i],a[i+1]]); return P; }, daF=o=>!oF||o.g===oF, naZo=o=>zs<0||(qual(o.x,o.z)||{}).zo===zs;
    const obras=()=>po||(po=fetch('obras.json?v=1').then(r=>{ if(!r.ok) throw 0; return r.json(); }).then(j=>{ OB=j; }).catch(()=>{ po=null; avisa('Não consegui baixar as obras. Confira a internet.'); }));
    const ergueO=()=>{ for(const m of OG.children){ m.geometry.dispose(); m.material.dispose(); } OG.clear(); const W=[], K=[], F=[], L=OB.o.filter(o=>daF(o)&&naZo(o)); for(const o of L) for(const a of o.P||[]){ let P=par(a); if(Math.hypot(P[0][0]-P[P.length-1][0],P[0][1]-P[P.length-1][1])<1) P.pop(); if(P.length<3) continue; for(const t of THREE.ShapeUtils.triangulateShape(P.map(p=>new THREE.Vector2(p[0],p[1])),[])) for(const i of t) F.push(P[i][0],H(P[i][0],P[i][1])+3,P[i][1]); const D_=dens(P,30), h=o.g==='c'?46:34; D_.forEach((p,i)=>{ const q=D_[(i+1)%D_.length], y=H(p[0],p[1]), z=H(q[0],q[1]); W.push(p[0],y-2,p[1],q[0],z-2,q[1],p[0],y+h,p[1],p[0],y+h,p[1],q[0],z-2,q[1],q[0],z+h,q[1]); K.push(0,0,1,1,0,1); }); }
      const mk=(V,k,f,r)=>{ if(!V.length) return; const G=new THREE.BufferGeometry(); G.setAttribute('position',new THREE.Float32BufferAttribute(V,3)); G.setAttribute('k',new THREE.Float32BufferAttribute(k,1)); const m=new THREE.Mesh(G,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,side:THREE.DoubleSide,uniforms:{t:oT},vertexShader:'attribute float k;varying float v;void main(){v=k;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:f})); m.frustumCulled=false; m.renderOrder=r; OG.add(m); }; mk(F,new Array(F.length/3).fill(0),'uniform float t;varying float v;void main(){gl_FragColor=vec4(.95,.10,.07,.46+.14*t);}',880); mk(W,K,'varying float v;void main(){gl_FragColor=vec4(1.,.22,.16,.62*(1.-v)+.05);}',881);
      { const V=[]; for(const o of L) V.push(o.x,H(o.x,o.z)+30,o.z); if(V.length){ const G=new THREE.BufferGeometry(); G.setAttribute('position',new THREE.Float32BufferAttribute(V,3)); const m=new THREE.Points(G,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:{t:oT,s:{value:ren.getPixelRatio()}},vertexShader:'uniform float s,t;varying float a;void main(){vec4 m=modelViewMatrix*vec4(position,1.);a=smoothstep(1800.,4200.,-m.z);gl_Position=projectionMatrix*m;gl_PointSize=(15.+4.*t)*s;}',fragmentShader:'varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;if(d>1.||a<.02)discard;gl_FragColor=mix(vec4(1.,.20,.14,a),vec4(1.,.92,.90,a),step(.68,d));}'})); m.frustumCulled=false; m.renderOrder=940; OG.add(m); } }
      const R=L.flatMap(o=>(o.L||[]).map(par)), N=oF&&oF!=='c'||zs>=0?[]:OB.v.map(par); let n=0; N.forEach(q=>faixa(q,'#e3261b',.34,n++,OG)); R.forEach(q=>faixa(q,'#5c0d08',1.3,n++,OG)); R.forEach(q=>faixa(q,'#ff3b2e',.8,n++,OG)); };
    const abreO=o=>{ card_(); const C=$('card'), b=qual(o.x,o.z), m=innerWidth<760?1.5:1, r=o.P?Math.max(...o.P.flatMap(par).map(p=>Math.hypot(p[0]-o.x,p[1]-o.z))):Math.max(...(o.L||[[]]).flatMap(par).map(p=>Math.hypot(p[0]-o.x,p[1]-o.z)),200), d=Math.min(2600,Math.max(170,r*1.9))*m; C.innerHTML=`<button class="x" aria-label="Fechar">×</button><span class="obt">Em obra</span><h2>${E(o.n)}</h2><p>${o.n==='Cacau Park'?'Itu':b?E(b.n)+', '+ZN[b.zo][0]:'Sorocaba'}</p><p style="margin-top:12px;color:#fff">${o.s?E(o.s):'Está marcado como em obra no mapa aberto da cidade.'}</p>${o.q?`<p style="margin-top:8px"><b style="color:#fff">Previsão:</b> ${E(o.q)}</p>`:''}<button class="acao" data-g_="p|${o.x}|${o.z}|${E(o.n)}">Ir para cá</button>${b&&b.im?`<button class="acao b" data-b="${b.i}">Ver ${fmt(b.im)} ${b.im===1?'imóvel':'imóveis'} em ${E(b.n)}</button>`:''}<p style="margin-top:12px">${o.a?'Lugar e traçado aproximados. ':''}${o.o?'Pode já ter terminado: a marcação é de '+o.d+'. ':'Informação de '+o.d+'. '}Fonte: <a href="${o.u}" target="_blank" rel="noopener" style="color:#8fd0ff">${E(o.f)}</a></p>`; C.hidden=false; C.scrollTop=0; voa(o.x,o.z,d,d*.72,8); };
    XT.obra=L=>{ if(!OB){ L.innerHTML='<b>Em obra</b><p>Carregando as obras...</p>'; obras().then(()=>{ if(modo==='obra') legenda(); }); return; } ergueO(); const T=OB.o.filter(naZo), Q=T.filter(daF), nom=Q.filter(o=>!o.v).sort((a,b)=>!!a.o-!!b.o||(a.g==='c'?0:1)-(b.g==='c'?0:1)); L.innerHTML=`<b><i class="obq"></i>Em obra</b><p>${Q.length} ${Q.length===1?'obra':'obras'} em vermelho no mapa. Toque para ver.</p><div class="mx obf" role="group" aria-label="Tipo de obra">${OC.map(([n,k])=>`<button data-of="${k}" aria-pressed="${oF===k}">${n} <small>${k?T.filter(o=>o.g===k).length:T.length}</small></button>`).join('')}</div>${innerWidth<760?`<button class="bta b" data-ol="1">${oL?'Fechar a lista':'Ver a lista'}</button>`:''}${!oL?'':`<ul class="twl obl">${nom.map(o=>`<li><button data-ob="${OB.o.indexOf(o)}"><span>${E(o.n)}</span><small>${o.q?'Previsão: '+E(o.q):o.o?'Visto em '+o.d.slice(3):'Em obra'}</small></button></li>`).join('')}</ul><p>Fontes: Prefeitura, construtoras, imprensa e OpenStreetMap. Pode faltar obra, ou alguma já ter acabado.</p>`}`; L.onclick=e=>{ const t=e.target.closest('button'); if(!t) return; if(t.dataset.ol){ oL=!oL; return legenda(); } if(t.dataset.ob) return abreO(OB.o[+t.dataset.ob]); if(t.dataset.of!==undefined){ oF=t.dataset.of; legenda(); rot(true); } }; rot(true); };
    const etO=(L,dC)=>{ if(OB) for(const o of OB.o) if(daF(o)&&naZo(o)&&(o.g==='c'||dC<(o.v?3200:o.o?15000:26000))) L.push(['ob',o.n,null,o.x,60,o.z,o.v?2:o.g==='c'?0:1,()=>abreO(o)]); };
    // onibus: itinerario oficial""")
t("if(modo==='trab') etiq(L);","if(modo==='trab') etiq(L); if(modo==='obra') etO(L,dC);")
t("const filtra=k=>{ zs=k;","const filtra=k=>{ setTimeout(()=>{ if(modo==='obra') legenda(); },0); zs=k;")
open(p,'w').write(s)
def th(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:80]); h=h.replace(a,b)
th('<button data-m="trab"','<button data-m="obra" style="--k:#ff4b3e"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 20h14M7.500 20 11 5h2l3.500 15M9.800 11h4.400M8.700 15.500h6.600"/></svg>Em obra</button><button data-m="trab"')
th('</style>','''#nomes .ob{background:#d9261b;color:#fff;font-weight:700;font-size:13px;padding:6px 11px;border:1.5px solid #ffb3ab;box-shadow:0 2px 14px rgba(217,38,27,.5)}.obt{display:inline-block;margin-bottom:6px;padding:3px 9px;border-radius:7px;background:#d9261b;color:#fff;font-size:12.5px;font-weight:700}.obq{display:inline-block;width:13px;height:13px;border-radius:4px;background:#ff3b2e;margin-right:7px;vertical-align:-1px}#leg .obf{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}#leg .obf button{flex:0 0 auto;min-height:38px;padding:0 11px;white-space:nowrap}#leg .obf button[aria-pressed=true]{background:#d9261b;color:#fff}#leg .obf small{display:inline;opacity:.8;margin-left:3px}#leg .obl{max-height:min(38vh,330px);overflow:auto;scrollbar-width:thin}@media(max-width:760px){#leg .obl{max-height:22dvh}#leg .obf{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}}
</style>''')
h=re.sub(r'(cidade\.js\?v=)\d+',r'\g<1>48',h); open(hp,'w').write(h)
