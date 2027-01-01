# botao Escolas: todas as publicas com Ideb e as 5 particulares com maior media no Enem. Roda por ultimo (depois do imoveis.py)
import json,math,re,bisect
J=json.load(open('dados/escolas.json')); S,P=J['ideb'],J['pos']; KX=111320*math.cos(math.radians(23.4925))*1.0012; xz=lambda lo,la:(round((lo+47.445)*KX),round(-(la+23.4925)*110750))
falta={'35058361':(-47.478811,-23.477394),'35004957':(-47.4250825,-23.435474),'35007210':(-47.5128757,-23.4882682),'35007212':(-47.5167713,-23.4148826)}   # OpenStreetMap; Joao Francisco Rosa no meio da Alameda Augusto Severo
velha={('35903255',2):2023,('35042419',2):2021,('35900357',2):2023,('35914617',2):2023,('35924885',2):2023,('35922742',2):2023,('35900345',2):2023,('35043497',2):2023,('35905306',2):2023,('35016159',2):2023,('35058415',1):2023}
ET=['anos iniciais','anos finais','ensino médio']; sem=('Irineu Leister','Tadeusz Jozefczyk','Renice Seraphim')
def nome(s,r):
    s=re.sub(r'^(Escola Municipal|EMEF)\s+','',s); s=re.sub(r'\s+(Escola Municipal|EM|Em)$','',s); s=re.sub(r'\bProfa\b','Professora',s); s=re.sub(r'\b(De|Da|Do|Dos|E)\b',lambda m:m[0].lower(),s)
    if s.startswith('ETEC'): return s.replace('ETEC','Etec')
    return ('EM ' if r=='Municipal' else 'EE ')+s
E=[]; fora=[]
for k,s in S.items():
    c=P[k][0] if k in P else falta.get(k)
    if not c: fora.append(s['n']); continue
    N=[float(s[e].replace(',','.')) if e in s else 0 for e in ET]; Y=[velha.get((k,i),0) for i in range(3)]
    if any(q in s['n'] for q in sem): Y[0]=1
    x,z=xz(*c); o=dict(n=nome(s['n'],s['rede']),r=s['rede'][0],b=s['b'] or '',x=x,z=z,i=N,a=int((s['al'] or '0').replace('.','')))
    if any(Y): o['y']=Y
    E.append(o)
CNT=[0]*3
for e in range(3):
    v=sorted((o['i'][e] for o in E if o['i'][e] and not (o.get('y') or [0]*3)[e]),reverse=True); CNT[e]=len(v)
    for o in E:
        if o['i'][e] and not (o.get('y') or [0]*3)[e]: o.setdefault('p',[0]*3)[e]=v.index(o['i'][e])+1
# Enem 2025: medias calculadas com os dados do Inep, iguais em duas fontes (aio.com.br e blogdoenem.com.br)
T=[('Colégio Uirapuru',-47.46165,-23.51587,666.2,[619.3,626.7,594.9,722.2,767.7],96),('Colégio Santa Rosália',-47.43915,-23.48473,662.4,[615.0,628.2,607.8,715.1,746.0],70),('Colégio Ser, Campolim',-47.47056,-23.5291,661.5,[607.6,603.3,603.7,700.1,792.8],0),('Colégio Sorocaba',-47.4838081,-23.4532155,644.6,[613.2,605.1,598.9,693.7,711.9],0),('Colégio Santa Escolástica',-47.45318,-23.49801,635.6,[580.0,578.2,570.2,643.8,805.7],0)]
T=[dict(n=n,b=bb,x=xz(lo,la)[0],z=xz(lo,la)[1],m=m,g=g,q=q,t=i+1) for i,((n,lo,la,m,g,q),bb) in enumerate(zip(T,['Jardim Emília','Santa Rosália','Campolim','Jardim Maria Eugênia','Centro']))]
json.dump({'e':E,'t':T,'c':[6.6,5.5,4.6],'k':CNT,'m':556.7},open('../mapa3d/cidade/escolas.json','w'),ensure_ascii=False,separators=(',',':')); print(len(E),'publicas',CNT,'fora',fora); print([o['n'] for o in E][::17])
p='../mapa3d/cidade/cidade.js'; s=open(p).read(); hp='../mapa3d/cidade/index.html'; h=open(hp).read()
if 'XT.esc=' in s: raise SystemExit('codigo ja estava, so os dados mudaram: suba o escolas.json?v=')
def t(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
t("OG.visible=vo; if(vo)","OG.visible=vo; EG.visible=modo==='esc'&&!(sel&&alvo)&&!pz; if(vo)")
t("    // onibus: itinerario oficial",r"""    // escolas: Ideb de todas as publicas e top 5 particulares no Enem (escolas.py)
    const EG=new THREE.Group(); EG.visible=false; cena.add(EG); const EE=['1º ao 5º ano','6º ao 9º ano','Ensino médio'], EA=['Linguagens','Humanas','Natureza','Matemática','Redação']; let ES=null, pe_=null, eF=0, eL=innerWidth>=760;
    const nt=v=>v.toFixed(1).replace('.',','), eC=(v,m)=>v-m>=.25?'#2fcf86':v-m<=-.25?'#ff8a3d':'#f6c445', eT=(v,m)=>v-m>=.25?'Acima da média da cidade':v-m<=-.25?'Abaixo da média da cidade':'Na média da cidade', an=(o,e)=>o.y&&o.y[e]?(o.y[e]>1?o.y[e]:'edição anterior'):'2025', esL=()=>eF===3?ES.t.filter(naZo):ES.e.filter(o=>o.i[eF]&&naZo(o)).sort((a,b)=>b.i[eF]-a.i[eF]);
    const escolas=()=>pe_||(pe_=fetch('escolas.json?v=1').then(r=>{ if(!r.ok) throw 0; return r.json(); }).then(j=>{ ES=j; }).catch(()=>{ pe_=null; avisa('Não consegui baixar as escolas. Confira a internet.'); }));
    const pinE=()=>{ for(const m of EG.children){ m.geometry.dispose(); m.material.dispose(); } EG.clear(); const L=esL(), V=[], K=[], c=new THREE.Color(); for(const o of L){ V.push(o.x,H(o.x,o.z)+26,o.z); c.set(eF===3?'#ffd24d':eC(o.i[eF],ES.c[eF])); K.push(c.r,c.g,c.b); } if(!V.length) return; const G=new THREE.BufferGeometry(); G.setAttribute('position',new THREE.Float32BufferAttribute(V,3)); G.setAttribute('k',new THREE.Float32BufferAttribute(K,3)); const m=new THREE.Points(G,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:{s:{value:ren.getPixelRatio()}},vertexShader:'uniform float s;attribute vec3 k;varying vec3 c;void main(){c=k;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=15.*s;}',fragmentShader:'varying vec3 c;void main(){float d=length(gl_PointCoord-.5)*2.;if(d>1.)discard;gl_FragColor=vec4(mix(c,vec3(.05,.10,.16),step(.70,d)),1.);}'})); m.frustumCulled=false; m.renderOrder=941; EG.add(m); };
    const abreE=o=>{ card_(); const C=$('card'), b=qual(o.x,o.z), m=innerWidth<760?1.5:1, br=(v,r,x)=>`<i class="nb"><u style="width:${Math.min(100,v/x*100)}%;background:${r}"></u></i>`; let h=`<button class="x" aria-label="Fechar">×</button><h2>${E(o.n)}</h2><p>${o.t?'Escola particular':o.r==='M'?'Escola municipal':'Escola estadual'}${o.b?', '+E(o.b):''}${b?', '+ZN[b.zo][0]:''}</p>`;
      if(o.t) h+=`<div class="ouro"><b>${nt(o.m)}</b> no Enem 2025</div><p style="color:#fff">${o.t}ª maior média entre as particulares de Sorocaba. Fica ${Math.round(o.m-ES.m)} pontos acima da média da cidade, que foi ${nt(ES.m)}.</p><div class="ens">${o.g.map((v,i)=>`<div><span>${EA[i]}</span><b>${Math.round(v)}</b>${br(v,'#ffd24d',1000)}</div>`).join('')}</div>${o.q?`<p style="margin-top:8px">${o.q} alunos entraram na conta.</p>`:''}`;
      else h+=`<div class="ens">${o.i.map((v,e)=>v?`<div><span>${EE[e]}</span><b style="color:${eC(v,ES.c[e])}">${nt(v)}</b>${br(v,eC(v,ES.c[e]),10)}<small>${eT(v,ES.c[e])}, que é ${nt(ES.c[e])}.${o.p&&o.p[e]?` ${o.p[e]}ª maior nota entre ${ES.k[e]} escolas.`:` Nota de ${an(o,e)==='edição anterior'?'uma edição anterior a 2025':an(o,e)}.`}</small></div>`:'').join('')}</div>${o.a?`<p style="margin-top:8px">${fmt(o.a)} alunos no Censo Escolar 2025.</p>`:''}`;
      C.innerHTML=h+`<button class="acao" data-g_="p|${o.x}|${o.z}|${E(o.n)}">Ir para cá</button>${b&&b.im?`<button class="acao b" data-b="${b.i}">Ver ${fmt(b.im)} ${b.im===1?'imóvel':'imóveis'} em ${E(b.n)}</button>`:''}<p style="margin-top:12px">${o.t?'Média das quatro provas e da redação, calculada com os dados do Inep. O Inep não faz ranking de escolas. Fonte: <a href="https://www.aio.com.br/ranking-enem-escolas-por-cidade/sorocaba" target="_blank" rel="noopener" style="color:#8fd0ff">AIO</a>':'O Ideb vai de 0 a 10 e junta a prova do Saeb com a aprovação dos alunos. Fonte: <a href="https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados/2005-2025" target="_blank" rel="noopener" style="color:#8fd0ff">Inep, Ideb 2025</a>'}. Uma nota não mostra tudo: vale visitar a escola.</p>`; C.hidden=false; C.scrollTop=0; voa(o.x,o.z,330*m,235*m,8); };
    XT.esc=L=>{ if(!ES){ L.innerHTML='<b>Escolas</b><p>Carregando as notas...</p>'; escolas().then(()=>{ if(modo==='esc') legenda(); }); return; } pinE(); const Q=esL(), m=ES.c[eF], N=Q.filter(o=>eF===3||!(o.y&&o.y[eF])), ac=N.filter(o=>eF<3&&o.i[eF]-m>=.25).length, ab=N.filter(o=>eF<3&&o.i[eF]-m<=-.25).length, lg=(c,n,x)=>`<span><i style="background:${c}"></i>${x} <b>${n}</b></span>`;
      L.innerHTML=`<b>Escolas de Sorocaba</b><div class="mx obf esf" role="group" aria-label="Etapa">${['1º ao 5º','6º ao 9º','Médio','Top 5 particulares'].map((n,k)=>`<button data-ef="${k}" aria-pressed="${eF===k}">${n}</button>`).join('')}</div>${eF===3?`<p>As 5 particulares com maior média no Enem 2025. A média da cidade foi <b style="display:inline;color:#fff;font-size:inherit">${nt(ES.m)}</b>.</p>`:`<p>Escolas públicas, Ideb de 0 a 10. A cidade tirou <b style="display:inline;color:#fff;font-size:inherit">${nt(m)}</b> nesta etapa${zs>=0?'. Mostrando só a '+ZN[zs][0]:''}.</p><div class="esg">${lg('#2fcf86',ac,'Acima')}${lg('#f6c445',N.length-ac-ab,'Na média')}${lg('#ff8a3d',ab,'Abaixo')}</div>`}${innerWidth<760&&eF<3?`<button class="bta b" data-el="1">${eL?'Fechar a lista':'Ver as '+Q.length+' escolas'}</button>`:''}${eL||eF===3?`<ul class="twl obl">${Q.map(o=>`<li><button data-es="${(eF===3?ES.t:ES.e).indexOf(o)}"><span>${eF===3?o.t+'º ':''}${E(o.n)}</span><small style="color:${eF===3?'#ffd24d':eC(o.i[eF],m)};font-weight:700;font-size:14px">${nt(eF===3?o.m:o.i[eF])}${o.y&&o.y[eF]?'*':''}</small></button></li>`).join('')}</ul>${Q.some(o=>o.y&&o.y[eF])?'<p>* Nota de uma edição anterior a 2025.</p>':''}`:''}`;
      L.onclick=e=>{ const t=e.target.closest('button'); if(!t) return; if(t.dataset.el){ eL=!eL; return legenda(); } if(t.dataset.ef){ eF=+t.dataset.ef; legenda(); return rot(true); } if(t.dataset.es) abreE((eF===3?ES.t:ES.e)[+t.dataset.es]); }; rot(true); };
    const etE=(L,dC)=>{ if(!ES) return; esL().forEach((o,i)=>{ const v=eF===3?o.m:o.i[eF]; L.push(['es',eF===3?`${o.t}º ${o.n}: ${nt(v)}`:dC<5200?`${o.n}: ${nt(v)}`:nt(v),eF===3?'#ffd24d':eC(v,ES.c[eF]),o.x,54,o.z,i<8?0:1,()=>abreE(o)]); }); };
    // onibus: itinerario oficial""")
t("if(modo==='obra') etO(L,dC);","if(modo==='obra') etO(L,dC); if(modo==='esc') etE(L,dC);")
t("if(modo==='obra') legenda(); },0);","if(modo==='obra'||modo==='esc') legenda(); },0);")
t("[/^((meu )?trabalho|rotas?|como chegar)$/,'trab']","[/^((meu )?trabalho|rotas?|como chegar)$/,'trab'],[/^(em )?obras?$/,'obra'],[/^escolas?$/,'esc']")
open(p,'w').write(s)
def th(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:80]); h=h.replace(a,b)
th('<button data-m="trab"','<button data-m="esc" style="--k:#7fe3ae"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2.500 9.500 12 5l9.500 4.500L12 14zM6.500 11.500V16c0 1.400 2.500 2.500 5.500 2.500s5.500-1.100 5.500-2.500v-4.500M21.500 9.500V15"/></svg>Escolas</button><button data-m="trab"')
th('</style>','''#flt button{flex-direction:column;gap:2px;flex:1 0 22%!important;min-height:50px!important;font-size:12px;padding:4px 2px!important;border-radius:12px;line-height:1.1}#nomes .es{background:var(--k,#f6c445);color:#10202e;font-weight:750;font-size:12.5px;padding:4px 9px;box-shadow:0 2px 10px rgba(0,0,0,.45)}.esg{display:flex;flex-wrap:wrap;gap:4px 14px;margin:8px 0 2px;font-size:13px;color:#dfe6ee}.esg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px}#leg .esg b{display:inline;font-size:13px}.esf button{padding:0 9px!important;font-size:13px!important;letter-spacing:-.01em}.ens{display:grid;gap:11px;margin-top:12px}.ens>div{display:grid;grid-template-columns:1fr auto;align-items:baseline;gap:3px 8px}.ens span{font-size:14px;color:#fff}.ens b{font-size:20px}.ens .nb{display:block;width:100%!important;margin:0!important;grid-column:1/-1;height:6px;border-radius:3px;background:rgba(255,255,255,.14);overflow:hidden}.ens .nb u{display:block;height:100%;border-radius:3px}.ens small{grid-column:1/-1;color:var(--sub);font-size:12.5px;line-height:1.35}.com-card #flt button{flex:1 0 72px!important}
</style>''')
h=re.sub(r'(cidade\.js\?v=)\d+',r'\g<1>50',h); open(hp,'w').write(h)
