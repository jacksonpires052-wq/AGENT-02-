# v79: musica discreta. Toca so o som, baixinho, sem janela de video: um icone pequeno liga e desliga. O video do YouTube so abre se a pessoa pedir, na tela do notebook, e fecha sozinho quando ela sai de perto.
# MP3 proprio ou licenciado: por o arquivo em mapa3d/dentro/, incluir no m.sh e escrever "mp3":"arquivo.mp3" na ficha rodo do dentro/index.html (no IF: "musica")
import re
M='../mapa3d/dentro/'
def troca(f,L):
    s=open(M+f).read()
    for a,b in L: assert s.count(a)==1,(f,a[:80],s.count(a)); s=s.replace(a,b)
    open(M+f,'w').write(s)
troca('jogo.js',[
 ("if(PR.original&&self.ORIG){au=false;if(!vlig&&!ORIG.aberto())ORIG.abre(PR.original);}","if(PR.mus){au=false;if(!vlig)viola();SB.setAttribute('aria-pressed',vlig);}"),
 ("new Audio('viola.mp3?v=1');VL.loop=true;VL.volume=.7;","new Audio((PR.mp3||'viola.mp3')+'?v=1');VL.loop=true;VL.volume=.35;"),
 ("let VL=null,vlig=false;","""const SB=document.createElement('button');SB.id='smu';SB.type='button';SB.hidden=true;{const e=document.createElement('style');e.textContent='#smu{position:fixed;right:max(14px,env(safe-area-inset-right));top:calc(max(14px,env(safe-area-inset-top)) + 152px);z-index:6;width:50px;height:50px;padding:0;border:0;border-radius:25px;background:#14304cb8;color:#f3d9c5;cursor:pointer;display:grid;place-items:center}#smu[hidden]{display:none}#smu svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}#smu .x{display:none}#smu[aria-pressed=false] .x{display:block}#smu[aria-pressed=false] .o{display:none}#smu:focus-visible{outline:3px solid #fff;outline-offset:2px}';document.head.append(e);SB.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9z"/><path class="o" d="M16.5 9a4 4 0 0 1 0 6M19 6.5a8 8 0 0 1 0 11"/><path class="x" d="M17 9.5l5 5M22 9.5l-5 5"/></svg>';SB.setAttribute('aria-label','Música');document.body.append(SB);}
let orT=0,voltaM=false;const musicaOn=()=>PR.danca&&PR.danca.som_&&!PR.mus?PR.danca.som_():vlig||!!(self.ORIG&&ORIG.aberto());SB.onclick=()=>{au=false;voltaM=false;if(PR.danca&&PR.danca.som&&!PR.mus)PR.danca.som();else if(self.ORIG&&ORIG.aberto())ORIG.fecha();else viola();SB.setAttribute('aria-pressed',musicaOn());};
let VL=null,vlig=false;"""),
 ("J.hidden=true;document.body.classList.remove('jg');","J.hidden=true;SB.hidden=true;document.body.classList.remove('jg');"),
 ("if(au)comeca();}" if False else "if(au)comeca();","if(au)comeca();SB.hidden=!(es==='rua'&&PR.publico&&(PR.mus||PR.danca&&PR.danca.som));if(!SB.hidden){const m=String(musicaOn());if(SB.getAttribute('aria-pressed')!==m)SB.setAttribute('aria-pressed',m);}if(self.ORIG&&PR.telao){if(ORIG.aberto()&&!PR.telao.ok){if(performance.now()-orT>6000)ORIG.fecha();}else orT=performance.now();if(voltaM&&!ORIG.aberto()){voltaM=false;if(!vlig)viola();}}"),
 ("L.push([D.som_()?'Desligar o som':'Ligar o som',()=>D.som(),'q']);",""),
])
s=open(M+'jogo.js').read(); i=s.index("L.push([VL&&VL.minha?"); e=s.index("if(PR.mus)PR.mus.toca=",i)
s=s[:i]+"if(PR.original&&self.ORIG&&PR.telao&&!ORIG.aberto()&&dv<9)L.push(['Ver o vídeo no notebook',()=>{voltaM=vlig;if(vlig)viola();orT=performance.now();ORIG.abre(PR.original);PR.telao.vira();},'q']);if(self.ORIG&&ORIG.aberto())L.push(['Fechar o vídeo',()=>ORIG.fecha(),'q']);if(self.MUS&&dv<9)L.push(['Usar minha música',()=>MUS.abre(u=>{if(vlig)viola();VL=new Audio(u);VL.minha=1;VL.loop=true;viola();}),'q']);"+s[e:]
a="VL.volume=Math.max(.14,Math.min(.85,1-dv/60))"; assert s.count(a)==1; s=s.replace(a,"VL.volume=Math.max(.10,Math.min(.38,.42-dv/140))"); open(M+'jogo.js','w').write(s)
# o tocador nao aparece mais solto no canto: enquanto a tela nao esta na vista ele fica escondido e fecha
troca('original.js',[("d.style.opacity=vr>0&&!ok?0:1;","d.style.visibility=ok?'':'hidden';")])
troca('danca.js',[("vo.gain.value=Math.max(0,.55*","vo.gain.value=Math.max(0,.24*"),("vo.gain.value=ligado?.5:0","vo.gain.value=ligado?.22:0")])
p=M+'index.html'; s=open(p).read()
for n in ('danca','jogo','original'): s,k=re.subn(rf'(?<![a-z]){n}\.js\?v=(\d+)',lambda m:f'{n}.js?v={int(m[1])+1}',s); assert k==1
open(p,'w').write(s)
