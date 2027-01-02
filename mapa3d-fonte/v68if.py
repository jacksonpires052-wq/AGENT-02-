# IFSP por dentro: entra em /dentro/?p=ifsp com o mesmo jeito de andar da rodoviaria. Roda depois do v68.py e antes do protege.py. Uma vez so.
import json,re
M='../mapa3d/'
def troca(p,L):
    s=open(M+p).read()
    for a,b,n in L: assert s.count(a)==n,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(M+p,'w').write(s)
d=open(M+'dentro/dentro.js').read()
troca('dentro/dentro.js',[("gh=self.PREDIO.publico?(x,z)","gh=self.PREDIO.k==='rodo'?(x,z)",1),
 ("if(!PR.publico)return; const p=cam.position,d=","if(!PR.publico)return; const p=cam.position,d=PR.k==='ifsp'?((p.x>-23&&p.x<13&&p.z>-52&&p.z<-28&&p.y<8)||(Math.abs(p.x)<28&&p.z>-3&&p.z<25&&p.y>3&&p.y<7)?1:0):",1),
 ("pg.position.y=PR.publico?-10:-.22","pg.position.y=RDV?-10:-.22",1),("fora.add(pg); if(PR.publico)","fora.add(pg); if(RDV)",1),
 ("PR.publico?226:1,PR.publico?396:1","RDV?226:1,RDV?396:1",1),("PR.publico?molda(g):g","RDV?molda(g):g",1),
 ("const PR=self.PREDIO,","const RDV=self.PREDIO.k==='rodo',PR=self.PREDIO,",1),("${PR.publico?'Plataformas':'Lazer'}","${RDV?'Plataformas':PR.publico?'Laboratórios':'Lazer'}",1),("if(PR.publico&&self.VIDA)","if(RDV&&self.VIDA)",1)])
j=open(M+'dentro/jogo.js').read()
sin=[['Instituto Federal, IFSP',9,.8,-5,3.35,-27.84,0],['Biblioteca',1.9,.3,-13,2.55,-38.14,3.14159],['Sala de aula',1.9,.3,3,2.55,-38.14,3.14159],['Informática',1.9,.3,-13,2.55,-41.86,0],['Convivência',1.9,.3,3,2.55,-41.86,0],['Escada',1.4,.3,-7.7,2.7,-42.2,0],
 *[[t,1.6,.3,x,6.25,z,r] for t,x,z,r in (('Sala 1',-13,-38.14,3.14159),('Sala 2',3,-38.14,3.14159),('Sala 3',-13,-41.86,0),('Sala 4',3,-41.86,0))],
 ['Laboratórios e oficinas',5,.6,0,6.1,-3.16,3.14159],['Oficina',2,.34,-6,5.75,9.14,0],['Elétrica',2,.34,6,5.75,9.14,0],['Ciências',2,.34,-22,5.75,12.86,3.14159],['Ciências',2,.34,-4,5.75,12.86,3.14159],['Criação',2,.34,5,5.75,12.86,3.14159],['Criação',2,.34,22,5.75,12.86,3.14159]]
troca('dentro/jogo.js',[("const EL=[-34,34];","const EL=PR.el||[-34,34];",1),("if(pR||!PR.publico)return;pR=true;","if(pR||!PR.publico)return;pR=true;if(PR.sinais){for(const s of PR.sinais){const m=placa(s[0],s[1],s[2],{f:'#12452a'});m.position.set(s[3],s[4],s[5]);m.rotation.y=s[6];fora.add(m);}return;}",1),
 ("if(PR.publico){vaiRua(0,-56,5.2,PI);}","if(PR.publico){PR.ini?vaiRua(...PR.ini):vaiRua(0,-56,5.2,PI);}",1),
 ("const dn=Math.abs(P.x)<53&&P.z>-38&&P.z<38;","if(PR.partes){if(performance.now()-ini>5000){const q=PR.partes.find(q=>P.x>q[1]&&P.x<q[2]&&P.z>q[3]&&P.z<q[4]&&P.y>q[5]&&P.y<q[6]);hud(q?q[0]:'Pátio do campus','Interior ilustrativo');}acoes(L);return;}const dn=Math.abs(P.x)<53&&P.z>-38&&P.z<38;",1)])
partes=[['Biblioteca',-23,-11,-38,-28,-1,3],['Hall de entrada',-11,1,-38,-28,-1,3],['Sala de aula',1,13,-38,-28,-1,3],['Corredor',-23,13,-42,-38,-1,3],['Laboratório de informática',-23,-11,-52,-42,-1,3],['Escada',-11,1,-52,-42,-1,3],['Convivência',1,13,-52,-42,-1,3],['Salas de aula, andar de cima',-23,13,-52,-28,3,8],['Oficina',-28,-3,-3,9,2.5,8],['Laboratório de elétrica',3,28,-3,9,2.5,8],['Entrada dos laboratórios',-3,3,-3,9,2.5,8],['Laboratório de ciências',-28,0,13,25,2.5,8],['Criação e protótipos',0,28,13,25,2.5,8],['Corredor dos laboratórios',-28,28,9,13,2.5,8]]
cfg=dict(nome='Instituto Federal, IFSP',sub='Campus Sorocaba, ao lado da nova rodoviária',tp={},k='ifsp',dir='../lanc/ifspp/',publico=1,torres=[],base=0,h=3.7,pav=2,resumo='Ande pelo hall, biblioteca, salas de aula, laboratórios e oficina.',inc='Desenho ilustrativo. A fachada segue as fotos do campus. O interior não foi divulgado e é uma sugestão.',niveis=[['Térreo',.06,'T'],['Andar de cima',3.76,'1']],el=[],ini=[-5,-21,.5,0],sinais=sin,partes=partes,frente=[[-48,34,-108],[2,2,-12]],vistas=dict(lazer=[[34,26,-44],[0,4,8]],cima=[[0,118,-4],[0,0,-3]]))
p=M+'dentro/index.html'; h=open(p).read(); i=h.index('{const L={')+9; J,f=json.JSONDecoder().raw_decode(h[i:]); J['ifsp']=cfg; h=h[:i]+json.dumps(J,ensure_ascii=False,separators=(',',':'))+h[i+f:]
h=h.replace('jogo.js?v=4','jogo.js?v=5').replace('dentro.js?v=11','dentro.js?v=12'); open(p,'w').write(h)
# predio de fora e casas em volta
t=open('predio_todos.py').read().split('# ---- pagina')[0]; t=t.replace("rodo=(0,1,20))","ifsp=(0,1,4))").replace("B_=dict(itav=(3.2,2.86,24),camp=(3.3,2.82,23),apoe=(12.2,3.05,19),hort=(0,2.8,18),boav=(0,2.8,22),dour=(0,2.72,4),davo=(0,2.72,4),","B_=dict(").replace("rodo=(-.48,-.87))","ifsp=(-.5,-.8))").replace("if k=='rodo':","if 1: continue\n    if 0:").replace("PA='rodop' if k=='rodo' else k","PA=k").replace("j=cj['lz'][k]","j=json.load(open(M+'lanc/ifspp/lugar.json'))")
exec(compile(t,'pt','exec'))
# no mapa: atalho em Lancamentos e no cartao da escola
troca('cidade/cidade.js',[("lanc:`<b>Lançamentos</b><p>","lanc:`<b>Entre e ande por dentro</b><div class=\"and\"><a class=\"acao\" href=\"../dentro/?p=rodo\">Nova rodoviária</a><a class=\"acao\" href=\"../dentro/?p=ifsp\">Instituto Federal</a></div><b>Lançamentos</b><p>",1),
 ("${b?', '+ZN[b.zo][0]:''}</p>`;\n      if(o.t)","${b?', '+ZN[b.zo][0]:''}</p>`+(/^Instituto Federal/.test(o.n)?'<a class=\"acao\" href=\"../dentro/?p=ifsp\">Andar por dentro em 3D</a>':'');\n      if(o.t)",1)])
p=M+'cidade/index.html'; h=open(p).read(); h=h.replace('/*tela limpa v68*/','/*tela limpa v68*/\n#leg .and{display:flex;gap:8px;margin:8px 0 14px}#leg .and .acao{flex:1;margin:0;text-align:center}',1); open(p,'w').write(h)
