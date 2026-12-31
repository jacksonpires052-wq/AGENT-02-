# arruma a tela: regua de noite e dia + girar embaixo, filtros no topo e busca por voz. Roda depois do cine.py
import re
s=open('/home/claude/s3d/cid/cidade.js').read(); h=open('/home/claude/s3d/cid/index.html').read()
def tj(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
def th(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:80]); h=h.replace(a,b)
# html
F=''
for k in ('furto','agua','lugar','com'):
    i=h.index('<button data-m="%s"'%k); j=h.index('</button>\n',i)+10; F+=h[i:j].strip(); h=h[:i]+h[j:]
i=h.index('<button id="noite"'); j=h.index('</button>\n',i)+10; h=h[:i]+h[j:]
th('<ul id="lista" hidden></ul>','<div id="flt" role="group" aria-label="Filtros do mapa">'+F+'</div><ul id="lista" hidden></ul>')
i=h.index('<label>Bairro, rua ou lugar'); j=h.index('</label>',i)+8
h=h[:i]+'<div class="bq"><label for="q">Bairro, rua ou lugar</label><input id="q" type="text" placeholder="Bairro, rua, farmácia..." autocomplete="off" enterkeyhint="search"><button id="voz" type="button" aria-label="Buscar falando" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.500a3 3 0 0 0-3 3v5a3 3 0 0 0 6 0v-5a3 3 0 0 0-3-3zM5.500 11a6.500 6.500 0 0 0 13 0M12 17.500V21"/></svg></button></div>'+h[j:]
i=h.index('<div id="gira"'); j=h.index('\n',i); G=h[i:j].replace(' class="pn"','')
reg='<div class="reg"><button id="hb" aria-expanded="false" aria-controls="hr"><b id="hh">16:30</b><span id="hf">Tarde</span></button><div class="rg"><div class="rt" aria-hidden="true"><span>Noite</span><span>Dia</span></div><input id="hs" type="range" min="0" max="23.75" step="0.25" value="22.5" aria-label="Hora do dia, da noite para o dia"><div class="rl" aria-hidden="true"><span>18h</span><span>21h</span><span>0h</span><span>3h</span><span>6h</span><span>9h</span><span>12h</span><span>15h</span><span>18h</span></div></div></div>'
h=h[:i]+'<div id="base" class="pn">'+reg+G+'</div>'+h[j:]
i=h.index('<div class="hl">'); j=h.index('<div class="hb">',i); h=h[:i]+'<div class="hl"><b>Hora do dia</b><button id="hx" aria-label="Fechar">×</button></div>'+h[j:]
th('</style>','''#flt{display:flex;gap:5px;margin-top:10px;overflow-x:auto;scrollbar-width:none;padding:2px}#flt::-webkit-scrollbar{display:none}
#flt button{flex:1 0 auto;display:flex;align-items:center;justify-content:center;gap:3px;min-height:40px;padding:0 6px;border-radius:20px;background:#333c47;font-size:12.5px;letter-spacing:-.01em;font-weight:600;color:#e3e9ef;border:1.5px solid transparent}#flt svg{width:15px;height:15px;flex:none;fill:none;stroke:var(--k);stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}#flt button:hover{background:#3e4854}#flt button[aria-pressed=true]{border-color:var(--k);color:#fff;background:#46515e}
.bq{position:relative}.bq label{display:block}.bq:has(#voz:not([hidden])) #q{padding-right:44px}#voz{position:absolute;right:0;bottom:0;width:42px;height:42px;display:grid;place-items:center;border-radius:9px;color:#f2bf4a}#voz svg{width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}#voz.on{background:#f2bf4a;color:#2a1d00;animation:voz 1s ease-in-out infinite alternate}@keyframes voz{to{box-shadow:0 0 0 5px rgba(242,191,74,.35)}}
#base{left:50%;transform:translateX(-50%);bottom:34px;width:min(460px,calc(100vw - 20px));padding:9px 12px 5px;z-index:3}
.reg{display:flex;align-items:center;gap:12px}#hb{flex:none;width:76px;min-height:46px;text-align:left;padding:3px 8px;border-radius:9px;background:rgba(255,255,255,.09);line-height:1.15}#hb b{display:block;font-size:18px;font-variant-numeric:tabular-nums}#hb span{font-size:11.5px;color:#ffd98a;white-space:nowrap}
.rg{flex:1;min-width:0}.rt{display:flex;justify-content:space-between;font-size:12.5px;font-weight:650;line-height:1.1}.rt span:first-child{color:#aebcff}.rt span:last-child{color:#ffd98a}#base #hs{display:block;margin:9px 0 8px;touch-action:none;background:linear-gradient(90deg,#e2703c 0,#4a3560 4%,#1a2148 9%,#0c1530 16%,#0c1530 43%,#3a3560 47%,#e08a55 51%,#8ec1ee 60%,#bfe0fb 76%,#f3c983 94%,#e8894a 100%)}.rl{display:flex;justify-content:space-between;font-size:11.5px;color:#cdd6df;line-height:1.1;font-variant-numeric:tabular-nums}.rl span{width:26px;text-align:center}.rl span:first-child{text-align:left}.rl span:last-child{text-align:right}
#base #gira{position:static;display:flex;flex-direction:row;justify-content:space-between;padding:0;margin-top:3px}#base #gira button{flex:1;width:auto;height:44px}
#base:has(#gira[hidden]),.pz #base,.semgira #base,body:has(#doca[hidden]) #base{display:none}#hr{background:#161d26;bottom:170px;width:min(420px,calc(100vw - 20px))}
#volta{top:224px}#leg{left:16px;bottom:34px}#hr .hl b{flex:1;font-size:17px}
@media(min-width:761px){#topo{width:374px}.com-card #base{left:calc((100vw - 470px)/2);width:min(460px,calc(100vw - 500px))}}
@media(min-width:761px) and (max-width:1120px){#leg{bottom:170px}}
@media(max-width:760px){#flt{margin-top:8px}#flt button{padding:0 5px;min-height:42px}#volta{top:178px}#doca{top:176px;max-height:calc(100vh - 176px - 194px);max-height:calc(100dvh - 176px - 194px)}#base{bottom:68px}#hr{bottom:200px}#leg{left:10px;right:10px;bottom:196px}body:has(#leg:not([hidden])) #doca{max-height:calc(100dvh - 176px - 388px)}.com-card #base{display:none}.com-card #doca#doca#doca{max-height:calc(60dvh - 176px - 76px)}}
@media(max-height:520px){#base{padding:5px 10px 3px}.rt{display:none}#base #hs{margin:4px 0 6px}#leg{max-height:calc(100vh - 262px);overflow:auto}#base #gira button{height:36px}}
</style>''')
# js
tj("document.querySelectorAll('#doca [data-m]')","document.querySelectorAll('#doca [data-m],#flt [data-m]')",2)
i=s.index("$('noite').onclick="); j=s.index("$('hx').onclick=",i); k=s.index("};",j)+2
s=s[:i]+"{ const ab=v=>{ $('hr').hidden=!v; $('hb').setAttribute('aria-expanded',!!v); if(v) $('tp').hidden=$('pas').hidden=true; }; $('hb').onclick=()=>ab($('hr').hidden); $('hx').onclick=()=>ab(0); }"+s[k:]
assert "$('noite')" not in s
# a regua comeca as 18h e termina as 18h do dia seguinte
tj("r.value=q;","r.value=(q+6)%24;"); tj("poeHora(+e.target.value,1)","poeHora((+e.target.value+18)%24,1)")
tj("gr=$('gira').getBoundingClientRect()","gr=$('base').getBoundingClientRect()")
a="if(e.key==='Escape'){ $('lista').hidden=true; $('q').blur(); } };"
tj(a,a+r"""
  // busca por voz: o proprio navegador transforma a fala em texto
  { const SR=self.SpeechRecognition||self.webkitSpeechRecognition, bv=$('voz'); if(SR){ bv.hidden=false; let rv=null;
    const ouviu=async f=>{ let t=nm(f).replace(/[.,!?;:]/g,' ').replace(/\s+/g,' ').trim().replace(/^(eu )?(quero|mostra|mostre|abre|abra|procura|procure|buscar?|busque|vai|va|ir|leva|me leva)( me)?( ver| ir)?( o| a| os| as| para o| para a| para| pra| pro| no| na| ate)? /,'').replace(/^bairro (do |da |de )?/,''); $('q').value=''; $('lista').hidden=true;
      if(/^(noite|de noite|a noite)$/.test(t)) return poeHora(21); if(/^(dia|de dia|meio dia)$/.test(t)) return poeHora(12.5); if(/amanhecer|nascer do sol/.test(t)) return poeHora(6); if(/por do sol|entardecer/.test(t)) return poeHora(18.25);
      const md=[[/^(casas? )?(furtos?|roubos?|furtadas?|roubadas?)$/,'furto'],[/^alag(ou|amentos?|ado|a)$|^enchentes?$/,'agua'],[/^lugares$/,'lugar'],[/^comercios?$/,'com'],[/^imoveis$/,'imovel'],[/^lancamentos?$/,'lanc']].find(q=>q[0].test(t)); if(md){ if(modo!==md[1]) muda(md[1]); return; }
      const lz=LANC.find(l=>t.includes(nm(l.n))||(l.k==='creta'&&/creta/.test(t))); if(lz) return lanca(lz);
      if(!NM) await nomes(); $('q').value=t; lista(); const b=[...$('lista').querySelectorAll('button')]; if(!b.length) return avisa('Ouvi "'+f+'". Não achei, tente falar só o nome.',4500); const ig=b.find(x=>{ const y=nm(x.textContent.trim()); return y===t; }); if(ig||b.length===1) (ig||b[0]).click(); else { const ba=b.filter(x=>x.dataset.i!==undefined); if(ba.length===1&&nm(ba[0].firstChild.textContent).includes(t)) ba[0].click(); } };
    bv.onclick=()=>{ if(rv){ rv.stop(); return; } try{ rv=new SR(); rv.lang='pt-BR'; rv.interimResults=true; rv.maxAlternatives=1; let fim=''; rv.onresult=e=>{ const r=e.results[e.results.length-1]; $('q').value=r[0].transcript; if(r.isFinal) fim=r[0].transcript; }; rv.onerror=e=>{ const m={'not-allowed':'O microfone está bloqueado. Libere nas permissões do navegador.','service-not-allowed':'Este navegador não deixa buscar por voz. Abra no Chrome.','no-speech':'Não ouvi nada. Toque no microfone e fale de novo.','network':'Sem internet para entender a voz.'}[e.error]; if(m) avisa(m,4500); }; rv.onend=()=>{ rv=null; bv.classList.remove('on'); bv.setAttribute('aria-label','Buscar falando'); if(fim) ouviu(fim); else $('q').value=''; }; $('q').blur(); $('lista').hidden=true; rv.start(); bv.classList.add('on'); bv.setAttribute('aria-label','Parar de ouvir'); avisa('Pode falar. Exemplo: Campolim',2600); }catch(_){ rv=null; bv.classList.remove('on'); avisa('Não consegui abrir o microfone.',4000); } }; self.__ouviu=ouviu; } }""")

# muda a nitidez no comeco do quadro: antes limpava a tela depois de desenhar e piscava preto
tj("ren.setPixelRatio(Math.max(.8,p*.85)); ajusta();","PRN=Math.max(.8,p*.85);"); tj("ren.setPixelRatio(Math.min(m,p*1.1)); ajusta();","PRN=Math.min(m,p*1.1);")
tj("addEventListener('resize',ajusta);","let PRN=0; addEventListener('resize',()=>{ PRN=ren.getPixelRatio(); });")
m=re.search(r"const passo=(\w+|\(\w*\))=>\{",s); assert m; s=s[:m.end()]+" if(PRN){ ren.setPixelRatio(PRN); PRN=0; ajusta(); }"+s[m.end():]
open('/home/claude/s3d/cid/cidade.js','w').write(s); open('/home/claude/s3d/cid/index.html','w').write(h)
