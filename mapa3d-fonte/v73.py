# botao Usar minha musica (so com ?musica=1). Uma vez so, depois do v72.py e antes do protege.py
M='../mapa3d/dentro/'
def troca(p,L):
    s=open(M+p).read()
    for a,b in L: assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(M+p,'w').write(s)
troca('danca.js',[("api.c=[CX,CZ];return api;","api.c=[CX,CZ];api.usa=async u=>{if(ligado)await som();if(arq)arq.pause();arq=new Audio(u);arq.loop=true;await som();};return api;")])
troca('jogo.js',[("L.push([vlig?'Parar a viola':'Ouvir a viola',viola,'q']);","L.push([VL&&VL.minha?vlig?'Parar a música':'Tocar a música':vlig?'Parar a viola':'Ouvir a viola',viola,'q']);if(self.MUS)L.push(['Usar minha música',()=>MUS.abre(u=>{if(vlig)viola();VL=new Audio(u);VL.minha=1;VL.loop=true;viola();}),'q']);"),
 ("()=>D.som(),'q']);}","()=>D.som(),'q']);if(self.MUS&&!D.on)L.push(['Usar minha música',()=>MUS.abre(u=>D.usa(u)),'q']);}")])
p=M+'index.html'; h=open(p).read()
for a,b in (('<script src="danca.js?v=3">','<script src="musica.js?v=1"></script><script src="danca.js?v=4">'),('jogo.js?v=7','jogo.js?v=8')): assert a in h; h=h.replace(a,b)
open(p,'w').write(h)
