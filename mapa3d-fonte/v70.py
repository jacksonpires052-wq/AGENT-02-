# viola na rodoviaria: botao, volume pela distancia. Uma vez so, antes do protege.py
M='../mapa3d/dentro/'; p=M+'jogo.js'; s=open(p).read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r("// ---- ligar e desligar","""let VL=null,vlig=false; const viola=()=>{vlig=!vlig;if(!VL){VL=new Audio('viola.mp3?v=1');VL.loop=true;VL.volume=.7;}vlig?VL.play().catch(()=>{vlig=false;}):VL.pause();}; document.addEventListener('visibilitychange',()=>{if(document.hidden&&vlig)viola();});
// ---- ligar e desligar""")
r("const desliga=()=>{on=false;","const desliga=()=>{on=false;if(vlig)viola();")
r("if(performance.now()-ini>5000)hud(dn?PR.niveis[n][0]:","L.push([vlig?'Desligar a música':'Ligar a música',viola,'q']);if(VL)VL.volume=dn?.7:.35;if(performance.now()-ini>5000)hud(dn?PR.niveis[n][0]:")
open(p,'w').write(s); p=M+'index.html'; h=open(p).read(); assert 'jogo.js?v=5' in h; open(p,'w').write(h.replace('jogo.js?v=5','jogo.js?v=6'))
