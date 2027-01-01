# saem Lugares e Comercio: todo bairro, zona ou lugar aberto mostra os pontos coloridos por tema, com legenda e total. Roda depois do gente.py
import re
s=open('/home/claude/s3d/cid/cidade.js').read(); h=open('/home/claude/s3d/cid/index.html').read()
def tj(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
for k in ('lugar','com'):
    h,n=re.subn(r'<button[^>]*data-m="%s".*?</button>\s*'%k,'',h,flags=re.S); assert n==1,(k,n)
assert h.count('</style>')==1
h=h.replace('</style>','''.tmt{display:flex;justify-content:space-between;align-items:baseline;gap:10px;margin:14px 0 0;font-size:14px;font-weight:650}.tmt small{color:var(--sub);font-size:12.5px;font-weight:500}
.tmg{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px}.tmg button{display:flex;align-items:center;gap:6px;min-height:34px;padding:0 10px 0 8px;border-radius:9px;background:rgba(255,255,255,.08);font-size:13px;color:#e9eef4}.tmg i{width:12px;height:12px;flex:none;border-radius:50%;background:var(--k);box-shadow:0 0 0 1.5px rgba(255,255,255,.55)}.tmg b{font-size:14px;font-variant-numeric:tabular-nums;color:#fff}.tmg button[aria-pressed=true]{background:rgba(255,255,255,.22);box-shadow:inset 0 0 0 1.5px var(--k)}.tmg.so button[aria-pressed=false]{opacity:.5}
@media(min-width:761px){#leg.xt{width:min(370px,calc(50vw - 262px))}}body:has(#doca[hidden]) #nomes{display:none}#flt button{flex:1 0 28%;white-space:nowrap}
@media(max-width:760px){.com-card #flt{flex-wrap:nowrap;margin-top:0}.com-card #flt button{flex:1 0 auto}.com-card #topo h1,.com-card .fil,body:has(#leg.xt:not([hidden])) #topo h1,body:has(#leg.xt:not([hidden])) .fil{display:none}body:has(#leg.xt:not([hidden])) #flt{margin-top:0}.com-card #volta#volta{top:88px}body:has(#leg.xt:not([hidden])) #volta{top:136px}#leg.xt#leg{max-height:min(52dvh,calc(100dvh - 300px))}.com-card #doca#doca#doca{display:none}#card{max-height:46dvh}.tmt{margin-top:10px}.tmg button{min-height:36px}}
</style>''')
tj("PQn=[]; const nomes=","PQn=[]; "+r"""const TE=[['Escolas e faculdades','#3b82ff'],['Farmácias','#1fd07a'],['Academias','#a855f7'],['Shoppings e lojas','#ff4fa3'],['Mercados','#ff8a1f'],['Saúde','#f23b3b'],['Padarias','#b5793f'],['Restaurantes','#ffe03a'],['Bancos','#17d4e0'],['Postos','#9aa7b5'],['Igrejas','#ffffff'],['Pet shops','#c6f03a'],['Construção','#ffb79a'],['Segurança','#2546c8'],['Parques e praças','#0f8a3c'],['Terminais e aeroporto','#8f2f63'],['Cultura','#d9b8ff']]; let PG=null, TSO=null, SOk='';
  // junta tudo num lugar so, sem repetir, e diz em que bairro e zona cada ponto cai
  const juntaL=j=>{ const V=[3,14,15,16,0], T=D.lg.map(l=>[V[l[0]],l[1],l[2],l[3]]), w=T.map(t=>nm(t[1]).slice(0,14)); j.t=T.concat(j.c.filter(c=>{ const n=nm(c[1]).slice(0,14); return !T.some((t,i)=>Math.hypot(t[2]-c[2],t[3]-c[3])<220&&w[i]===n); })); B.forEach(b=>{ b.lu=[]; }); ZB.forEach(z=>{ z.lu=[]; }); for(const p of j.t){ const b=qual(p[2],p[3]), z=b?ZB[b.zo]:ZB.find(z=>z.ps.some(q=>dentro(p[2],p[3],q))); if(b) b.lu.push(p); if(z) z.lu.push(p); } };
  const pts=()=>!NM?[]:sel&&alvo?sel.lu:PG?PG.l||(PG.l=NM.t.filter(p=>Math.hypot(p[2]-PG[0],p[3]-PG[1])<800)):[];
  const poeTema=()=>{ const q=$('tem'); if(!q) return; const id=sel&&alvo?sel.i+'_'+(sel.zona??''):PG?PG+'':''; if(SOk!==id){ SOk=id; TSO=null; } if(!NM){ q.innerHTML='<p style="margin-top:12px">Carregando os lugares...</p>'; nomes().then(()=>{ if(NM) poeTema(); else if($('tem')) $('tem').innerHTML='<p style="margin-top:12px">Não consegui carregar os lugares. Confira a internet.</p>'; }); return; }
    const L=pts(), n=TE.map(()=>0); L.forEach(p=>n[p[0]]++); const O=n.map((v,k)=>[v,k]).filter(v=>v[0]).sort((a,b)=>b[0]-a[0]); if(TSO!==null&&!n[TSO]) TSO=null; const M=TSO===null?[]:L.filter(p=>p[0]===TSO).sort((a,b)=>a[1].localeCompare(b[1],'pt-BR'));
    q.innerHTML=!O.length?`<p style="margin-top:12px">Nenhum lugar cadastrado ${PG?'aqui perto':'aqui dentro'} no mapa aberto.</p>`:`<div class="tmt"><span>${PG&&!(sel&&alvo)?'A até 800 metros':'O que cada cor mostra'}</span><small>${fmt(L.length)} ${L.length===1?'lugar':'lugares'}</small></div><div class="tmg${TSO===null?'':' so'}">${O.map(([v,k])=>`<button data-t="${k}" style="--k:${TE[k][1]}" aria-pressed="${TSO===k}"><i></i>${TE[k][0]} <b>${v}</b></button>`).join('')}</div>`+(TSO===null?'<p style="margin-top:7px">Toque num tema para ver só ele e os nomes.</p>':`<ul class="itens" style="padding-left:0;margin-top:6px">${M.slice(0,40).map(p=>`<li><button data-tx="${p[2]}" data-tz="${p[3]}">${E(p[1])}</button></li>`).join('')}${M.length>40?`<li>e mais ${M.length-40}</li>`:''}</ul>`); PLC.md=''; achega(); };
  new MutationObserver(()=>{ const q=$('tem'); if(q&&!q.firstChild) poeTema(); }).observe($('card'),{childList:true}); $('card').addEventListener('click',e=>{ const t=e.target.closest('[data-t],[data-tx]'); if(!t) return; e.stopImmediatePropagation(); if(t.dataset.t!==undefined){ const k=+t.dataset.t; TSO=TSO===k?null:k; poeTema(); } else voa(+t.dataset.tx,+t.dataset.tz,330,210,sel&&alvo?sel.alt+20:4); },true);
  const nomes=""")
tj("NM=j; rot(true);","juntaL(j); NM=j; PLC.md=''; rot(true);")
# pinos: um so sistema para bairro, zona e lugar
i=s.index("    for(const [k,,x,z] of b.lu){ const h=26"); j=s.index("mov.add(s,t); }",i)+len("mov.add(s,t); }"); s=s[:i]+"   "+s[j:]
tj("const PN={n:cel?160:320,k:0}","const PN={n:900,k:0}")
tj("modo+solo+cc_.size+U.lift.value.toFixed(0)","modo+solo+TSO+(sel&&alvo?sel.i+'_'+sel.zona:'')+PG+U.lift.value.toFixed(0)",2)
i=s.index("PQn=[]; const lim_="); j=s.index("const M=new THREE.Matrix4(), K=new THREE.Color(), ps=",i)
s=s[:i]+"PQn=pz?[]:pts().filter(p=>TSO===null||p[0]===TSO).map((p,k)=>[Math.hypot(p[2]-c.x,p[3]-c.z),p,k]).sort((a,b)=>a[0]-b[0]).slice(0,PN.n); "+s[j:]
tj("K.set(UMA); PN.s.setColorAt","K.set(TE[p[0]][1]); PN.s.setColorAt")
tj("if(d<3200||modo==='com') nomes()","if(d<3200) nomes()")
tj("ps=cl(d/260,.75,14)","ps=cl(d/(sel&&alvo&&sel.zona!==undefined?420:300),.75,16)")
# nomes na tela
tj("for(const l of sel.lu) if(liga.has(l[0])) L.push(['p',l[1],CT[l[0]][1],l[2],sel.alt+66,l[3],2,null]);","if(sel.zona===undefined||TSO!==null||dC<2600) PQn.slice(0,innerWidth<760?30:50).forEach(([,p])=>L.push(['p',p[1],TE[p[0]][1],p[2],sel.alt+21*(PN.e||1),p[3],2,null]));")
tj("if(PQn.length&&dC<(modo==='com'?4600:900)) PQn.slice(0,cel?26:44).forEach(([,p,k])=>L.push(['p',p[1],UMA,p[2],19*(PN.e||1),p[3],2,()=>loja(k)]));","PQn.slice(0,innerWidth<760?26:44).forEach(([,p])=>L.push(['p',p[1],TE[p[0]][1],p[2],21*(PN.e||1),p[3],2,()=>{ const l=[0,p[1],p[2],p[3]]; l.k=TE[p[0]][0]; lugar(l); }]));")
tj("if(modo==='lugar') D.lg.forEach(l=>(zs<0||l[4]===zs)&&L.push(['p',l[1],UMA,l[2],70,l[3],l[0]?2:1,()=>lugar(l)])); ","")
# cartoes
i=s.index("    h+='<h3>O que tem no bairro</h3>'"); j=s.index("const st=C.scrollTop;",i)
s=s[:i]+"    h+='<p style=\"margin-top:12px\">Lugares do OpenStreetMap, pode faltar algum. Tempo de carro calculado pelas ruas, sem trânsito.</p>'; "+s[j:]
tj("+GT.video(b.n); const nm_=","+GT.video(b.n)+'<div id=\"tem\"></div>'; const nm_=")
tj("<b>${fmt(b.im)}</b> imóveis anunciados</div>`:'')+(modo==='furto'","<b>${fmt(b.im)}</b> imóveis anunciados</div>`:'')+'<div id=\"tem\"></div>'+(modo==='furto'")
tj("""+'<p style="margin-top:10px">Lugar do OpenStreetMap.""","""+`<button class="acao b" data-g_="p|${l[2]}|${l[3]}|${E(l[1])}">Ir para cá</button>`+'<div id="tem"></div><p style="margin-top:10px">Lugar do OpenStreetMap.""")
tj("const lugar=l=>{ fecha(); cmp=null;","const lugar=l=>{ fecha(); cmp=null; PG=[l[2],l[3]];")
tj("const card_=()=>{ $('card').hidden=true;","const card_=()=>{ PG=null; PLC.md=''; $('card').hidden=true; $('card').textContent='';")
tj("const card=()=>{ const b=sel, C=$('card');","const card=()=>{ const b=sel, C=$('card'); PG=null;")
# busca sem os modos antigos
tj("if(modo!=='lugar') muda('lugar'); lista(); return;","lista(); return;"); tj("if(modo!=='lugar') muda('lugar'); return lugar(","if(modo) muda(modo); return lugar(")
tj("if(modo&&modo!=='com') muda(modo)","if(modo) muda(modo)",2)
tj("[/^lugares$/,'lugar'],[/^comercios?$/,'com'],","")
c={0:3,1:14,2:15,3:16,4:0}; 
tj("const LT=[['Shoppings','#ff62a6'],['Parques','#4cc26a'],['Terminais e aeroporto','#ffb347'],['Cultura e mercados','#c08bff'],['Faculdades','#6aa8ff']]","const LT=[['Shoppings','#ff4fa3'],['Parques','#0f8a3c'],['Terminais e aeroporto','#8f2f63'],['Cultura','#d9b8ff'],['Faculdades','#3b82ff']]")
tj('const passo=ms=>{ ','const passo=ms=>{ GT.tic(); '); tj('for(const n of nos) if(n.v){ const r=n.e.getBoundingClientRect(); if(e.clientX>r.left-4','if(!GT.pk()) for(const n of nos) if(n.v){ const r=n.e.getBoundingClientRect(); if(e.clientX>r.left-4'); tj('r.at(b,h); return true; } } return false; }; if(sel&','r.at(b,h); return true; } } return false; }; if(GT.pk()){ if(acha(0)) GT.noMapa(h.x,h.z); return; } if(sel&')
# tour: so nos empreendimentos prontos (entra sozinho o que for posto em LANC)
i=s.index("  const rota=()=>{ const K="); j=s.index("return K; };",i)+len("return K; };")
s=s[:i]+r"""  const rota=()=>{ const m=innerWidth<760?1.35:1, K=[['Tour pelos empreendimentos prontos',-1373,886,4600,3300]]; for(const l of LANC){ const o=l.o||[-.93,.36], g=Math.atan2(o[0],o[1]); K.push([l.n+' · '+l.e,l.x,l.z,430*m,250*m,g-.45],[l.n+' · '+l.t[0],l.x,l.z,215*m,105*m,g-.15],[l.n+' · '+l.t[1],l.x,l.z,165*m,70*m,g+.15],[l.n+' · '+(l.t[3]||l.t[2]),l.x,l.z,190*m,150*m,g+.45]); } K[0].push(K[1][5]-.5); { const q=K[K.length-1].slice(); q[5]+=.2; K.push(q); } return K; };"""+s[j:]
tj("if(f>=K.length-1) return fimTour();","if(f>=K.length-1){ fimTour(); if(modo!=='lanc') muda('lanc'); return; }"); tj('const tour=()=>{ if(pz) para(); fecha();','const tour=()=>{ if(pz) para(); fecha(); card_();'); tj('ctl.target.set(x,y,z); cam.position.set(x+Math.sin(TU.ang)*d','ctl.target.set(x,y+(d<700?26:0),z); cam.position.set(x+Math.sin(TU.ang)*d'); tj('TU.ang+=dt*.11;','{ const w=b[5]-a[5], h=Math.abs(w)<1?f-i:e; TU.ang=a[5]+Math.atan2(Math.sin(w),Math.cos(w))*h; }'); tj("a.download='tour-sorocaba.'","a.download='tour-empreendimentos.'")
tj("cam.setViewOffset(W,H,0,H*.17*of,W,H)","cam.setViewOffset(W,H,0,H*.21*of,W,H)"); tj("if(modo) muda(modo); return lugar(","if(modo) muda(modo); $('q').value=''; return lugar(")
open('/home/claude/s3d/cid/cidade.js','w').write(s); open('/home/claude/s3d/cid/index.html','w').write(h)
