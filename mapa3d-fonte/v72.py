# cor de cinema (cor.js) no mapa e no /dentro/. Uma vez so, depois do v71.py e antes do protege.py
M='../mapa3d/'
def troca(p,L):
    s=open(M+p).read()
    for a,b in L: assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(M+p,'w').write(s)
s=open(M+'cidade/cidade.js').read(); import re
i=s.index('ren=new THREE.WebGLRenderer('); j=s.index(';',i); s=s[:j+1]+" self.COR&&COR.liga(ren);"+s[j+1:]; open(M+'cidade/cidade.js','w').write(s)
troca('cidade/cidade.js',[("o.faz=()=>{ if(!o.on){ ren.render(cena,cam); return; } ren.setRenderTarget(a); ren.render(cena,cam);","o.faz=()=>{ const K=self.COR; if(!o.on){ K&&K.pausa(false); ren.render(cena,cam); return; } K&&K.pausa(true); ren.setRenderTarget(a); ren.render(cena,cam);"),("m3.uniforms.g.value=b.texture; ps(m3,null);","m3.uniforms.g.value=b.texture; K&&K.pausa(false); ps(m3,null);"),("  $('sol').onclick=()=>{","  self.COR&&COR.botao($('doca'),()=>{ tq=performance.now(); });\n  $('sol').onclick=()=>{")])
troca('dentro/dentro.js',[("ren.setClearColor(0xe9e3da);","ren.setClearColor(0xe9e3da); if(self.COR){COR.liga(ren);COR.botao();}")])
p=M+'cidade/index.html'; h=open(p).read(); a='<script src="cidade.js?v=69">'; assert a in h; h=h.replace(a,'<script src="../cor.js?v=1"></script><script src="cidade.js?v=72">').replace('/*tela limpa v68*/','/*tela limpa v68*/\n.cor-on :is(#achar,#sol,#base){display:none!important}',1); open(p,'w').write(h)
p=M+'dentro/index.html'; h=open(p).read(); a='<script src="dentro.js?v=13">'; assert a in h; h=h.replace(a,'<script src="../cor.js?v=1"></script><script src="dentro.js?v=14">').replace('</style>','.cor-on #jg,.cor-on #pe{visibility:hidden}</style>',1); open(p,'w').write(h)
