# v82: Veredas anda por fora como jogo (portaria, torre, apartamento e volta). Turma do IF vai para a quina do predio da frente. Notebook do IF pronto para o clipe do YouTube (PR.original na ficha ifsp)
import re,json
M='../mapa3d/dentro/'
def troca(f,L):
    s=open(M+f).read()
    for a,b in L: assert s.count(a)==1,(f,a[:90],s.count(a)); s=s.replace(a,b)
    open(M+f,'w').write(s)
troca('jogo.js',[
 ("if(!pronto&&PR.publico){","if(!pronto&&(PR.publico||PR.passeio)){"),
 ("} else await entraAp(Object.keys(TP)[0]);\n","} else if(PR.passeio){portas().forEach(p=>p.m.visible=true);vaiRua(...PR.passeio);} else await entraAp(Object.keys(TP)[0]);\n"),
 ("const p={i,x:c.x+u[0]*(d+1),z:c.z+u[1]*(d+1),u};PO.push(p);","const en=PR.entradas&&PR.entradas.slice().sort((a,b)=>Math.hypot(a[0]-c.x,a[1]-c.z)-Math.hypot(b[0]-c.x,b[1]-c.z))[0];const p=en?{i,x:en[0],z:en[1],u:[en[2],en[3]]}:{i,x:c.x+u[0]*(d+1),z:c.z+u[1]*(d+1),u};PO.push(p);"),
 ("m.position.set(p.x+u[0]*1.2,gh(p.x,p.z),p.z+u[1]*1.2)","m.position.set(p.x+p.u[0]*1.2,gh(p.x,p.z),p.z+p.u[1]*1.2)"),
 ("()=>entraTorre(b.i)]);","()=>PR.passeio?(P.to=b.i,entraAp(Object.keys(TP)[0])):entraTorre(b.i)]);if(PR.passeio&&!b)L.push(['Ir direto ao apartamento',()=>{P.to=0;entraAp(Object.keys(TP)[0]);},'q']);"),
 ("if(es==='ap'){ // dentro de casa: lado vira, frente anda","if(es==='ap'||PR.passeio&&es==='rua'){ // lado vira, frente anda"),
 ("L.push(['Ir para um cômodo'","if(PR.passeio)L.push(['Sair para o condomínio',async()=>{const p=portas()[P.to||0];oc=true;await escuro(1);vaiRua(p.x+p.u[0]*2.6,p.z+p.u[1]*2.6,1,Math.atan2(p.u[0],-p.u[1]));P.g=null;CA=[];z.sai();mostra('rua');document.body.classList.add('jg');$('volta').hidden=false;await escuro(0);oc=false;},'q']);L.push(['Ir para um cômodo'"),
 ("if(self.MUS&&!D.on)L.push(['Usar minha música'","if(PR.original&&self.ORIG&&PR.telao){if(ORIG.aberto())L.push(['Fechar o vídeo',()=>ORIG.fecha(),'q']);else L.push(['Ver o clipe no notebook',()=>{if(D.som_())D.som();if(D.on)D.junto();orT=performance.now();ORIG.abre(PR.original);PR.telao.vira();},'q']);}if(self.MUS&&!D.on)L.push(['Usar minha música'"),
])
troca('dentro.js',[
 ("centro:[-5,.02,-24.6],dados:'danca.bin?v=1',musica:PR.musica}).then(d=>{PR.danca=PR.vida=d;})","centro:[-29,.02,-22.2],dados:'danca.bin?v=1',musica:PR.musica}).then(d=>{PR.danca=PR.vida=d;if(PR.original&&self.ORIG&&d.tela)PR.telao=ORIG.telas([d.tela],cam,q=>!!self.zf.jogo&&Math.hypot(cam.position.x-q.c.x,cam.position.z-q.c.z)<34);})"),
])
p=M+'index.html'; h=open(p).read(); i=h.index('{const L={')+9; J,f=json.JSONDecoder().raw_decode(h[i:])
J['vere'].update(passeio=[92,8,1,-1.5708],entradas=[[-30.3,.4,0,1],[34.6,.4,0,1],[33.5,17,0,-1]]); J['ifsp']['ini']=[-29,-13.2,.5,0]
h=h[:i]+json.dumps(J,ensure_ascii=False,separators=(',',':'))+h[i+f:]
for n in ('dentro','jogo'): h,k=re.subn(rf'(?<![a-z/]){n}\.js\?v=(\d+)',lambda m:f'{n}.js?v={int(m[1])+1}',h); assert k==1
open(p,'w').write(h)
