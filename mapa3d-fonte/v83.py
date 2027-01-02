# v83: tocar no chao leva ate la em todo lugar (IF, rodoviaria, condominio), nao so no apartamento. Junto com o direcional, o segundo dedo olha em volta. Anel laranja no ponto tocado
import re
M='../mapa3d/dentro/'
s=open(M+'jogo.js').read()
def t(a,b):
    global s
    assert s.count(a)==1,(a[:90],s.count(a)); s=s.replace(a,b)
t("  if(es==='ap'||PR.passeio&&es==='rua'){","""  if(AN.visible){AN.material.opacity-=dt*.7;AN.scale.setScalar(1+.35*(1-AN.material.opacity));if(AN.material.opacity<=0)AN.visible=false;}
  if(CA.length&&es==='rua'){ // indo ate o ponto tocado, desviando do que houver no caminho
    const w=CA[0],ux=w[0]-P.x,uz=w[1]-P.z,l=Math.hypot(ux,uz);if(Math.hypot(S[0],S[1])>.12||TC.size||l<.3||oc||PR.danca&&PR.danca.on)CA=[];else{const e=Math.atan2(Math.sin(Math.atan2(ux,-uz)-P.a),Math.cos(Math.atan2(ux,-uz)-P.a));if(!(ld&&ld.m))P.a+=e*(1-Math.exp(-dt*5));if(Math.abs(e)<1.1||ld&&ld.m){const p=Math.min(l,3.1*dt),a=P.x,b=P.z;passoRua(ux/l*p,uz/l*p);const q=Math.hypot(P.x-a,P.z-b);P.f+=q*2.1;TP_=q<p*.3?TP_+dt:0;if(TP_>.7){CA=[];TP_=0;}}}}
  if(es==='ap'||PR.passeio&&es==='rua'){""")
t("if(m>.12||TC.size||P.b!==CB)CA=[];","if(es==='ap'&&(m>.12||TC.size||P.b!==CB))CA=[];")
t("    if(CA.length){const w=CA[0]","    if(CA.length&&es==='ap'){const w=CA[0]")
t("let nt=0,CA=[],","const AN=new THREE.Mesh(new THREE.RingGeometry(.2,.3,32).rotateX(-PI/2),new THREE.MeshBasicMaterial({color:0xffb45a,transparent:true,opacity:0,depthWrite:false,side:THREE.DoubleSide}));AN.visible=false;AN.renderOrder=8;z.cena.add(AN);const marca=(x,y,w)=>{AN.position.set(x,y+.04,w);AN.material.opacity=1;AN.visible=true;};let TP_=0;\nlet nt=0,CA=[],")
t("if(d&&es==='ap'&&z.ent&&!oc&&","if(d&&(es==='ap'&&z.ent||es==='rua')&&!oc&&")
t("const o=r.ray.origin,v=r.ray.direction,s=-o.y/v.y;if(v.y<-.02&&s<14)vaiC(o.x+v.x*s,o.z+v.z*s);}","const o=r.ray.origin,v=r.ray.direction,s=(P.y-o.y)/v.y;if(v.y<-.02&&s>0&&s<(es==='ap'?14:45)){const X=o.x+v.x*s,Z=o.z+v.z*s;if(es==='ap')vaiC(X,Z);else{CA=[[X,Z]];TP_=0;}marca(X,P.y,Z);}}")
t("ld.x=e.clientX;ld.y=e.clientY;});","ld.x=e.clientX;ld.y=e.clientY;if(Math.hypot(ld.x-ld.x0,ld.y-ld.y0)>9)ld.m=1;});")
t("vaiRua=(x,zz,y,a)=>{mostra('rua');","vaiRua=(x,zz,y,a)=>{CA=[];mostra('rua');")
t("hud('Use o direcional para andar','Arraste a tela para olhar')","hud('Use o direcional ou toque no chão','Arraste a tela para olhar')")
open(M+'jogo.js','w').write(s)
h=open(M+'index.html').read(); h,k=re.subn(r'(?<![a-z/])jogo\.js\?v=(\d+)',lambda m:f'jogo.js?v={int(m[1])+1}',h); assert k==1; open(M+'index.html','w').write(h)
