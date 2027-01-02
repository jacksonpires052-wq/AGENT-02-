# v84: IF sem as placas de esquerda e direita; clipe oficial "Bate Coxa" (canal do Pedro Sampaio, tocador do YouTube) na tela do notebook, que agora olha para quem chega. Comeca no primeiro toque
import re,json
M='../mapa3d/dentro/'
def troca(f,L):
    s=open(M+f).read()
    for a,b in L: assert s.count(a)==1,(f,a[:90],s.count(a)); s=s.replace(a,b)
    open(M+f,'w').write(s)
s=open(M+'danca.js').read(); i=s.index("else{letra('Pensa diferente"); j=s.index("'#0d7a43');}",i)+len("'#0d7a43');}"); s=s[:i]+s[j:]; open(M+'danca.js','w').write(s)
troca('danca.js',[("[-1.75,4.5,PI-.38,-3.05,3.95,1.5]","[-1.75,4.5,-.06,-2.85,4.1,.22]"),("api.junto=async()=>{api.on=!api.on;","api.junto=async()=>{api.on=!api.on;if(api.on&&self.ORIG)ORIG.fecha();")])
troca('jogo.js',[
 ("else if(PR.danca&&PR.danca.som){au=false;if(!PR.danca.som_())PR.danca.som();}","else if(PR.original&&self.ORIG&&PR.danca){if(!PR.telao)return;au=false;if(!ORIG.aberto()){orT=performance.now();ORIG.abre(PR.original);}}else if(PR.danca&&PR.danca.som){au=false;if(!PR.danca.som_())PR.danca.som();}"),
 ("const musicaOn=()=>PR.danca&&PR.danca.som_&&!PR.mus?PR.danca.som_():","const clipe=()=>{if(PR.danca.som_())PR.danca.som();if(PR.danca.on)PR.danca.junto();orT=performance.now();ORIG.abre(PR.original);PR.telao.vira();};const musicaOn=()=>PR.danca&&PR.danca.som_&&!PR.mus?PR.danca.som_()||!!(self.ORIG&&ORIG.aberto()):"),
 ("if(PR.danca&&PR.danca.som&&!PR.mus)PR.danca.som();else if(self.ORIG&&ORIG.aberto())ORIG.fecha();","if(self.ORIG&&ORIG.aberto())ORIG.fecha();else if(PR.danca&&PR.danca.som&&!PR.mus){if(PR.danca.som_()||!PR.original||!PR.telao)PR.danca.som();else clipe();}"),
 ("()=>{if(D.som_())D.som();if(D.on)D.junto();orT=performance.now();ORIG.abre(PR.original);PR.telao.vira();},'q']);}","clipe,'q']);}"),
 ("const D=PR.danca;if(D&&D.perto(P)){","const D=PR.danca;if(D)D.toca=!!(self.ORIG&&ORIG.aberto());if(D&&D.perto(P)){"),
])
p=M+'index.html'; h=open(p).read(); i=h.index('{const L={')+9; J,f=json.JSONDecoder().raw_decode(h[i:])
J['ifsp'].update(original=dict(v='JwY-gRQ57ys',t='Bate Coxa, Pedro Sampaio'),ini=[-30.7,-15.5,.5,0]); h=h[:i]+json.dumps(J,ensure_ascii=False,separators=(',',':'))+h[i+f:]
for n in ('danca','jogo'): h,k=re.subn(rf'(?<![a-z/]){n}\.js\?v=(\d+)',lambda m:f'{n}.js?v={int(m[1])+1}',h); assert k==1
open(p,'w').write(h)
