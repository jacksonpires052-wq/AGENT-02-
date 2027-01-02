# turma dancando no hall do IF. Roda depois do v68if.py e antes do protege.py. Uma vez so.
M='../mapa3d/dentro/'
def troca(p,L):
    s=open(M+p).read()
    for a,b in L: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    open(M+p,'w').write(s)
troca('dentro.js',[("self.JOGO&&JOGO(self.zf);","if(PR.k==='ifsp'&&self.DANCA)DANCA({fora,noite:ZM.U.noite,cel,calmo,cam,centro:[-5,.06,-34.3],dados:'danca.bin?v=1',musica:PR.musica}).then(d=>{PR.danca=PR.vida=d;}).catch(e=>console.warn('danca',e));\nself.JOGO&&JOGO(self.zf);")])
troca('jogo.js',[("if(oc){dx=dz=0;}","if(oc||PR.danca&&PR.danca.on){dx=dz=0;}"),("hud(q?q[0]:'Pátio do campus','Interior ilustrativo');}acoes(L);return;}","hud(q?q[0]:'Pátio do campus',PR.danca&&PR.danca.perto(P)?'Cena ilustrativa':'Interior ilustrativo');}const D=PR.danca;if(D&&D.perto(P)){L.push([D.on?'Voltar a andar':'Dançar junto',()=>D.junto()]);L.push([D.som_()?'Desligar o som':'Ligar o som',()=>D.som(),'q']);}acoes(L);return;}"),("const desliga=()=>{on=false;","const desliga=()=>{on=false;if(PR.danca&&PR.danca.para)PR.danca.para();")])
p=M+'index.html'; h=open(p).read(); a='<script src="jogo.js?v=5">'; assert a in h; h=h.replace(a,'<script src="danca.js?v=1"></script>'+a); open(p,'w').write(h)
