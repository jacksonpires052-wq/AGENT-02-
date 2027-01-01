# imoveis dentro do mapa: junta o estoque publico do site por bairro. Uso: python3 imoveis.py mundo.json wd.json aluguel.json
# Casa pelo mesmo nome de bairro que o filtro do site usa, entao o que aparece aqui e o que aparece no link filtrado. Sem endereco, condominio nem imobiliaria.
import json,re,sys,unicodedata,collections,datetime
M,A,L=[json.load(open(p)) for p in sys.argv[1:4]]; c=json.load(open('../mapa3d/cidade/cidade.json')); n=lambda s:unicodedata.normalize('NFD',s or '').encode('ascii','ignore').decode().lower().strip()
ix={}
for i,N in enumerate(c['nm']):
    for x in N or []: ix.setdefault(n(x),i)
WD='https://storage.robustcrm.com.br/imobiliariawd/files/imoveis/'
def tp(t):
    x=n(t)
    for r,v in ((r'(casa|sobrado).*condom',1),(r'apart|cobertura|kitnet|flat|studio|loft|duplex',2),(r'terreno|lote',3),(r'chacara|sitio|fazenda|rural',4),(r'sala|salao|loja|ponto|predio|galpao|comercial|barracao|area',5),(r'casa|sobrado|edicula',0)):
        if re.search(r,x): return v
    return 6
def foto(f):
    if not f: return ''
    if f.startswith(WD): return 'w'+re.sub(r'(--small)?(\.\w+)$',r'--small\2',f[len(WD):].replace('/media/','/'))
    if f[0]=='~' or f.startswith('http'): return f
    return 'm'+re.sub(r'(\.\w+)$',r'_p\1',f)
S=collections.defaultdict(list); R=collections.defaultdict(list); sem=0
def poe(x,v,D):
    global sem
    if not re.fullmatch(r'sorocaba(\s*[-/]\s*sp)?',n(x.get('ci'))) or not v: return
    f=foto((x.get('f') or [''])[0]); i=ix.get(n(x.get('br')))
    if not f: return
    if i is None: sem+=D is S; return
    D[i].append((x.get('dt') or '',[str(x['c']),tp(x['t']),round(v),x.get('d') or 0,round(x.get('a') or 0),x.get('g') or 0,f]))
for x in A: poe(x,x['v'] if (x.get('v') or 0)>=30000 else 0,S)
for x in M: poe(x,x.get('v') or 0,S)
for x in L: poe(x,x.get('l') or 0,R)
o=lambda D:{str(i):[q[1] for q in sorted(v,key=lambda q:q[0],reverse=True)] for i,v in D.items()}
J={'d':max(x.get('dt') or '' for x in M+A),'v':o(S),'a':o(R)}; json.dump(J,open('../mapa3d/cidade/imoveis.json','w'),ensure_ascii=False,separators=(',',':'))
b=c['b']; q=[(b[i][0],b[i][5],len(S[i])) for i in range(len(b)) if b[i][5]!=len(S[i])]; print(sum(map(len,S.values())),'venda',sum(map(len,R.values())),'aluguel, sem bairro',sem,'data',J['d'],'| diferem da conta do mapa',len(q),q[:12])
# o numero que o mapa mostra passa a ser o mesmo da lista e do link filtrado (so imovel com foto, como no site)
for i,x in enumerate(b): x[5]=len(S[i])
t_=sum(map(len,S.values())); c['im']=[t_+sem,sem]; json.dump(c,open('../mapa3d/cidade/cidade.json','w'),ensure_ascii=False,separators=(',',':')); print('mapa agora',c['im'])
# codigo
p='../mapa3d/cidade/cidade.js'; s=open(p).read(); hp='../mapa3d/cidade/index.html'; h=open(hp).read()
if 'IMV=' in s: raise SystemExit('codigo ja estava, so os dados mudaram: suba o imoveis.json?v=')
def t(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
t("  const card=()=>{ const b=sel,",r"""  // imoveis de verdade dentro do cartao, com link ja filtrado no site (imoveis.py)
  let IMV=null, pi=null; const iF={f:'v',t:-1,n:12,k:''}, IT=['Casa','Casa em condomínio','Apartamento','Terreno','Rural','Comercial','Imóvel'], IW='https://storage.robustcrm.com.br/imobiliariawd/files/imoveis/', IA='https://axvliw1bcpyx.objectstorage.sa-vinhedo-1.oci.customer-oci.com/n/axvliw1bcpyx/b/ksi/o/', ifo=f=>f[0]==='w'?IW+f.slice(1).replace('/','/media/'):f[0]==='~'?IA+f.slice(1):f[0]==='m'?'https://cdn.vistahost.com.br/mundohou/vista.imobi/fotos/'+f.slice(1):f;
  const estoque=()=>pi||(pi=fetch('imoveis.json?v=1').then(r=>{ if(!r.ok) throw 0; return r.json(); }).then(j=>{ IMV=j; }).catch(()=>{ pi=null; }));
  const linkIm=(b,fin)=>{ const t=iF.t>=0&&iF.t<6?'&tipo='+encodeURIComponent(IT[iF.t]):''; if(b.zona!==undefined) return `${SITE}#/busca?fin=${fin}&zona=${['Central','Norte','Sul','Oeste','Leste','Industrial'][b.zona]}${t}`; const N=D.nm[b.i]||[]; return `${SITE}#/busca?fin=${fin}&cidade=Sorocaba${[...new Map(N.map(n=>[nm(n),n]).reverse()).values()].reverse().map(n=>'&local='+encodeURIComponent(n)).join('')}${t}`; };
  const poeIm=()=>{ const Q=$('imv'), b=sel; if(!Q||!b||!alvo) return; const k=b.zona!==undefined?'z'+b.zona:b.i+''; if(iF.k!==k){ iF.k=k; iF.f='v'; iF.t=-1; iF.n=12; } if(!IMV){ Q.innerHTML='<p style="margin-top:12px">Carregando os imóveis...</p>'; estoque().then(()=>{ if(IMV) poeIm(); else if($('imv')) $('imv').innerHTML=b.im?`<a class="acao" href="${linkIm(b,'venda')}" target="_blank" rel="noopener">Ver os imóveis no site</a>`:''; }); return; }
    const pega=f=>b.zona!==undefined?B.filter(v=>v.zo===b.zona).flatMap(v=>IMV[f][v.i]||[]):IMV[f][b.i]||[], V=pega('v'), A=pega('a'); if(!V.length&&!A.length){ Q.innerHTML=''; return; } if(iF.f==='v'&&!V.length) iF.f='a'; const T=iF.f==='v'?V:A, n=IT.map((_,q)=>T.filter(x=>x[1]===q).length); if(iF.t>=0&&!n[iF.t]) iF.t=-1; const L=iF.t<0?T:T.filter(x=>x[1]===iF.t), al=iF.f==='a', fin=al?'aluguel':'venda', on=b.zona!==undefined?(b.zona?'na ':'no ')+b.n:'em '+b.n;
    const esq=Q.querySelector('.imf')?.scrollLeft||0; Q.innerHTML=`${V.length&&A.length?'':`<div class="imt"><b>Imóveis ${al?'para alugar':'à venda'}</b><small>${fmt(L.length)}</small></div>`}${V.length&&A.length?`<div class="mx imm"><button data-if="v" aria-pressed="${!al}">Comprar ${fmt(V.length)}</button><button data-if="a" aria-pressed="${al}">Alugar ${fmt(A.length)}</button></div>`:''}${n.filter(Boolean).length>1?`<div class="imf"><button data-it="-1" aria-pressed="${iF.t<0}">Todos</button>${n.map((q,i)=>q?`<button data-it="${i}" aria-pressed="${iF.t===i}">${IT[i]} ${q}</button>`:'').join('')}</div>`:''}<div class="iml">${L.slice(0,iF.n).map(x=>`<a href="${SITE}#/imovel/${al?'al-':''}${encodeURIComponent(x[0])}" target="_blank" rel="noopener"><img src="${E(ifo(x[6]))}" alt="" loading="lazy" decoding="async" width="168" height="112" referrerpolicy="strict-origin-when-cross-origin"><b>R$ ${fmt(x[2])}${al?'<small>/mês</small>':''}</b><span>${IT[x[1]]}</span><span>${[x[3]?x[3]+(x[3]>1?' quartos':' quarto'):'',x[4]?fmt(x[4])+' m²':'',x[5]?x[5]+(x[5]>1?' vagas':' vaga'):''].filter(Boolean).join(' · ')||'Ver detalhes'}</span></a>`).join('')}${L.length>iF.n?`<button data-im="1">Ver mais ${Math.min(12,L.length-iF.n)}</button>`:''}</div><a class="acao" href="${linkIm(b,fin)}" target="_blank" rel="noopener">${b.zona!==undefined?'Ver no site, '+on:L.length===1?'Ver este imóvel no site':'Ver os '+fmt(L.length)+' no site'}</a><button class="acao b" data-ic="1">Mandar estes imóveis para alguém</button><p style="margin-top:8px">Estoque do site em ${IMV.d.split('-').reverse().join('/')}. Preço e disponibilidade podem mudar.</p>`; const F=Q.querySelector('.imf'); if(F) F.scrollLeft=esq; Q.querySelectorAll('img').forEach(i=>i.onerror=()=>{ i.style.visibility='hidden'; });
    Q.onclick=async e=>{ const t=e.target.closest('button'); if(!t) return; e.stopPropagation(); if(t.dataset.if){ iF.f=t.dataset.if; iF.t=-1; iF.n=12; return poeIm(); } if(t.dataset.it!==undefined){ iF.t=+t.dataset.it; iF.n=12; return poeIm(); } if(t.dataset.im){ const x=Q.querySelector('.iml').scrollLeft; iF.n+=12; poeIm(); $('imv').querySelector('.iml').scrollLeft=x; return; } if(t.dataset.ic){ const u=linkIm(b,fin), m=`Olha os imóveis ${al?'para alugar':'à venda'} ${on}, em Sorocaba, com fotos e preços:`; try{ if(navigator.share) return await navigator.share({title:b.n,text:m,url:u}); }catch(x){ if(x.name==='AbortError') return; } try{ await navigator.clipboard.writeText(m+' '+u); avisa('Link copiado. Agora é só colar na conversa.'); }catch(_){ avisa('Não consegui copiar. Abra pelo botão Ver no site.'); } } }; };
  new MutationObserver(()=>{ const q=$('imv'); if(q&&!q.firstChild&&!q.onclick) poeIm(); }).observe($('card'),{childList:true});
  const card=()=>{ const b=sel,""")
i=s.index("h+=(b.im?`<a class=\"acao\" href=\"${SITE}#/busca?"); j=s.index("Ver os imóveis daqui</a>`:'')+",i)+len("Ver os imóveis daqui</a>`:'')+"); s=s[:i]+"h+="+s[j:]
t("+GT.video(b.n)+'<div id=\"tem\"></div>'; const nm_=","+GT.video(b.n)+'<div id=\"imv\"></div><div id=\"tem\"></div>'; const nm_=")
t("imóveis anunciados</div>`:'')+'<div id=\"tem\"></div>'","imóveis anunciados</div>`:'')+'<div id=\"imv\"></div><div id=\"tem\"></div>'")
open(p,'w').write(s)
assert h.count('</style>')==1
h=h.replace('</style>','''.imt{display:flex;justify-content:space-between;align-items:baseline;margin-top:14px;font-size:14px}.imt small{color:var(--sub);font-size:13px}.imm{margin:8px 0 0}.imm button{color:#fff}.imm button[aria-pressed=true]{background:var(--ouro);color:#2a1d00}.imf{display:flex;gap:6px;margin-top:8px;overflow-x:auto;scrollbar-width:none}.imf button{flex:none;min-height:36px;padding:0 11px;border-radius:9px;background:rgba(255,255,255,.09);color:#fff;font-size:13px;font-weight:600;white-space:nowrap}.imf button[aria-pressed=true]{background:#fff;color:#12202c}.iml{display:flex;gap:9px;margin:10px -4px 4px 0;overflow-x:auto;scroll-snap-type:x proximity;scrollbar-width:thin;padding-bottom:5px;overscroll-behavior-x:contain}.iml a{flex:0 0 168px;scroll-snap-align:start;border-radius:11px;overflow:hidden;background:rgba(255,255,255,.08);color:#fff;text-decoration:none;padding-bottom:9px}.iml img{display:block;width:168px;height:112px;object-fit:cover;background:#333c47}.iml b{display:block;padding:8px 10px 0;font-size:16px}.iml b small{font-weight:500;font-size:12px}.iml span{display:block;padding:2px 10px 0;font-size:12.5px;color:#c9d2dc;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.iml>button{flex:0 0 96px;border-radius:11px;background:rgba(255,255,255,.1);color:#fff;font-weight:650;font-size:13.5px}
</style>'''); h=re.sub(r'(cidade\.js\?v=)\d+',r'\g<1>49',h); open(hp,'w').write(h)
