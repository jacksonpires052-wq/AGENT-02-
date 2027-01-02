# v81: andar dentro do apartamento. Controle para o lado vira (antes andava de lado), desliza nas quinas e passa pela porta, toque no chao leva ate la, botao Ir para um comodo. Rodoviaria e IF nao mudam
import re
M='../mapa3d/dentro/'
def troca(f,L):
    s=open(M+f).read()
    for a,b in L: assert s.count(a)==1,(f,a[:80],s.count(a)); s=s.replace(a,b)
    open(M+f,'w').write(s)
troca('dentro.js',[("abre,cam,ctl,ren,vaiR,get modo(","abre,cam,ctl,ren,vaiR,caminho:(a,b,x,y)=>{pz.x=a;pz.z=b;return rota(x,y);},get modo(")])
troca('jogo.js',[
 ("  const corre=TC.has('shift')","""  if(es==='ap'){ // dentro de casa: lado vira, frente anda
    const m=Math.hypot(S[0],S[1]),q=S[0]; if(m>.12||TC.size||P.b!==CB)CA=[]; if(m>.12){P.a+=Math.sign(q)*Math.pow(Math.max(0,Math.abs(q)-.12)/.88,1.3)*2.1*dt*(S[1]>.5?-1:1);x=(TC.has('d')?1:0)-(TC.has('a')?1:0);if(Math.abs(S[1])<.22)y=TC.size?y:0;}
    if(CA.length){const w=CA[0],ux=w[0]-P.x,uz=w[1]-P.z,l=Math.hypot(ux,uz);if(l<.08){CA.shift();if(!CA.length&&CF!==null){P.g=CF;}}else{P.g=Math.atan2(ux,-uz);const e=Math.atan2(Math.sin(P.g-P.a),Math.cos(P.g-P.a));if(Math.abs(e)<.9){const p=Math.min(l,1.5*dt);P.x+=ux/l*p;P.z+=uz/l*p;P.f+=p*2.1;}}}
    if(P.g!==null&&P.g!==undefined){const e=Math.atan2(Math.sin(P.g-P.a),Math.cos(P.g-P.a));if(m>.12||TC.size)P.g=null;else{P.a+=e*(1-Math.exp(-dt*5));if(!CA.length&&Math.abs(e)<.01)P.g=null;}}
    CB=P.b; const k=1-Math.exp(-dt*9);VX+=(x-VX)*k;VY+=(y-VY)*k;if(Math.abs(VX)<.01)VX=0;if(Math.abs(VY)<.01)VY=0;x=VX;y=VY; }
  const corre=TC.has('shift')"""),
 ("let nt=0; const quadro=dt=>{","let nt=0,CA=[],CB=0,CF=null,VX=0,VY=0; const vaiC=(a,b,f=null)=>{CA=z.caminho(P.x,P.z,a,b);CF=f;CB=P.b;if(!CA.length&&f!==null)P.g=f;}; const quadro=dt=>{"),
 ("if(ok(P.x+dx,P.z+dz)){P.x+=dx;P.z+=dz;}else if(ok(P.x+dx,P.z))P.x+=dx;else if(ok(P.x,P.z+dz))P.z+=dz;}",
  "const l=Math.hypot(dx,dz);let foi=0;if(l>1e-5)for(const g of [0,.3,-.3,.6,-.6,.9,-.9,1.2,-1.2]){const u=Math.cos(g)*l,a=Math.cos(g)*dx-Math.sin(g)*dz,b=Math.sin(g)*dx+Math.cos(g)*dz,n=.05/l;if(ok(P.x+a,P.z+b)&&ok(P.x+a*Math.max(1,n),P.z+b*Math.max(1,n))){P.x+=a/l*u;P.z+=b/l*u;foi=1;break;}}if(l>1e-5&&!foi){const fx=dx/l,fz=dz/l;for(let o=.1;o<.5&&!foi;o+=.1)for(const s of [1,-1]){const ax=-fz*s,az=fx*s;if(ok(P.x+ax*o+fx*.3,P.z+az*o+fz*.3)&&ok(P.x+ax*o,P.z+az*o)&&ok(P.x+ax*.06,P.z+az*.06)){P.x+=ax*l*.8;P.z+=az*l*.8;foi=1;break;}}}}"),
 ("cap('pointerup',()=>{ld=null;});","cap('pointerup',e=>{const d=ld;ld=null;if(d&&es==='ap'&&z.ent&&!oc&&Math.hypot(e.clientX-d.x0,e.clientY-d.y0)<9&&performance.now()-d.t<600){const r=new THREE.Raycaster();r.setFromCamera({x:e.clientX/innerWidth*2-1,y:1-e.clientY/innerHeight*2},cam);const o=r.ray.origin,v=r.ray.direction,s=-o.y/v.y;if(v.y<-.02&&s<14)vaiC(o.x+v.x*s,o.z+v.z*s);}});"),
 ("ld={id:e.pointerId,x:e.clientX,y:e.clientY};","ld={id:e.pointerId,x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY,t:performance.now()};"),
 ("if(Object.keys(TP).length>1)L.push(['Trocar de planta'","L.push(['Ir para um cômodo',()=>teclado('Ir para onde?',r.map((q,i)=>[q[0],'p'+i]),n=>{const q=r[n];vaiC(q[2],q[3],Math.atan2(q[4]-q[2],-(q[5]-q[3])));},true),'q']);if(Object.keys(TP).length>1)L.push(['Trocar de planta'"),
])
s=open(M+'jogo.js').read(); a="P.y=P.h=0;mostra('ap');"; assert s.count(a)==1; open(M+'jogo.js','w').write(s.replace(a,"P.y=P.h=0;P.g=null;CA=[];VX=VY=0;mostra('ap');"))
p=M+'index.html'; s=open(p).read()
for n in ('dentro','jogo'): s,k=re.subn(rf'(?<![a-z/]){n}\.js\?v=(\d+)',lambda m:f'{n}.js?v={int(m[1])+1}',s); assert k==1
open(p,'w').write(s)
