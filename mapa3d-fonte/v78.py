# v78: a musica comeca sozinha quando a pessoa entra na rodoviaria ou no IF. O navegador so libera som depois do primeiro toque, entao o primeiro toque (qualquer um) ja liga
import re
M='../mapa3d/dentro/'
def troca(f,L):
    s=open(M+f).read()
    for a,b in L: assert s.count(a)==1,(f,a,s.count(a)); s=s.replace(a,b)
    open(M+f,'w').write(s)
troca('jogo.js',[
 ("let VL=null,vlig=false;","let au=false,tq=false;const comeca=()=>{if(!au||!tq||!on)return;if(PR.original&&self.ORIG){au=false;if(!vlig&&!ORIG.aberto())ORIG.abre(PR.original);}else if(PR.danca&&PR.danca.som){au=false;if(!PR.danca.som_())PR.danca.som();}};for(const e of ['pointerup','keydown','click'])addEventListener(e,()=>{tq=true;comeca();},{capture:true});\nlet VL=null,vlig=false;"),
 ("z.sai();on=true;z.jogo=quadro;","z.sai();on=true;au=true;comeca();z.jogo=quadro;"),
 ("const desliga=()=>{on=false;","const desliga=()=>{on=false;au=false;"),
 ("nt=0;if(oc){acoes([]);return;}","nt=0;if(oc){acoes([]);return;}if(au)comeca();"),
])
troca('danca.js',[("if(ligado&&AC){if(arq)","if(ligado&&AC&&vo){if(arq)"),("if(z.musica){arq=","addEventListener('pointerup',()=>{if(ligado&&AC&&AC.state==='suspended')AC.resume();},{capture:true});\nif(z.musica){arq=")])
p=M+'index.html'; s=open(p).read()
for n in ('danca','jogo'): s,k=re.subn(rf'{n}\.js\?v=(\d+)',lambda m:f'{n}.js?v={int(m[1])+1}',s); assert k==1
open(p,'w').write(s)
