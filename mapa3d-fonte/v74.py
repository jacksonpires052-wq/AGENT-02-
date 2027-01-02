# Ouvir a original: tocador oficial do YouTube dentro do passeio (nada copiado). Uma vez so, depois do v73b.py e antes do protege.py
import json
M='../mapa3d/dentro/'
open(M+'original.js','w').write('''// tocador oficial do YouTube, numa janelinha visivel. So carrega quando a pessoa aperta
self.ORIG=(()=>{const st=document.createElement('style');st.textContent=`#ori{position:fixed;left:max(14px,env(safe-area-inset-left));top:calc(max(14px,env(safe-area-inset-top)) + 150px);z-index:7;width:min(300px,calc(100% - 92px));border-radius:16px;overflow:hidden;background:#14304cf5;color:#f5f1ea;box-shadow:0 10px 34px #0007;font:600 13.5px/1.3 system-ui,-apple-system,Roboto,"Segoe UI",sans-serif}#ori>div{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:2px 2px 2px 12px}#ori button{flex:none;width:44px;height:44px;border:0;background:none;color:inherit;font-size:24px;cursor:pointer}#ori button:focus-visible{outline:3px solid #fff;outline-offset:-3px}#ori iframe{display:block;width:100%;height:200px;border:0;background:#000}#ori a{display:block;padding:10px 12px;color:#f3d9c5}`;document.head.append(st);
let d=null;const fecha=()=>{if(d){d.remove();d=null;}};
return {aberto:()=>!!d,fecha,abre:o=>{fecha();d=document.createElement('div');d.id='ori';d.setAttribute('role','region');d.setAttribute('aria-label','Tocador do YouTube');const h=document.createElement('div'),t=document.createElement('span'),x=document.createElement('button'),f=document.createElement('iframe'),a=document.createElement('a');t.textContent=o.t;x.type='button';x.textContent='\\u00d7';x.setAttribute('aria-label','Fechar a música');x.onclick=fecha;h.append(t,x);f.title=o.t+', no YouTube';f.allow='autoplay; encrypted-media; picture-in-picture';f.referrerPolicy='strict-origin-when-cross-origin';f.src='https://www.youtube-nocookie.com/embed/'+encodeURIComponent(o.v)+'?autoplay=1&playsinline=1&rel=0';a.href='https://www.youtube.com/watch?v='+encodeURIComponent(o.v);a.target='_blank';a.rel='noopener';a.textContent='Não tocou? Abrir no YouTube';d.append(h,f,a);document.body.append(d);}};
})();
''')
s=open(M+'jogo.js').read()
for a,b in (("if(PR.mus)PR.mus.toca=vlig;","if(PR.original&&self.ORIG)L.push([ORIG.aberto()?'Parar a original':'Ouvir a original',()=>{if(ORIG.aberto())ORIG.fecha();else{if(vlig)viola();ORIG.abre(PR.original);}},'q']);if(PR.mus)PR.mus.toca=vlig||!!(self.ORIG&&ORIG.aberto());"),
 ("const viola=()=>{vlig=!vlig;","const viola=()=>{vlig=!vlig;if(vlig&&self.ORIG)ORIG.fecha();"),("const desliga=()=>{on=false;","const desliga=()=>{on=false;self.ORIG&&ORIG.fecha();")): assert s.count(a)==1,a; s=s.replace(a,b)
open(M+'jogo.js','w').write(s)
p=M+'index.html'; h=open(p).read(); i=h.index('{const L={')+9; J,f=json.JSONDecoder().raw_decode(h[i:]); J['rodo']['original']=dict(v='qqe9CBj8rl0',t='Tocando em Frente, Almir Sater'); h=h[:i]+json.dumps(J,ensure_ascii=False,separators=(',',':'))+h[i+f:]
for a,b in (('<script src="musica.js?v=1">','<script src="original.js?v=1"></script><script src="musica.js?v=1">'),('jogo.js?v=8','jogo.js?v=9')): assert a in h; h=h.replace(a,b)
open(p,'w').write(h)
