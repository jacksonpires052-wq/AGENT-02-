# turma dancando no patio do IF e violeiro na rodoviaria. Uma vez so, depois do v70.py e antes do protege.py
import json,numpy as np
M='../mapa3d/'
def troca(p,L):
    s=open(M+p).read()
    for a,b in L: assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(M+p,'w').write(s)
# tira do modelo as duas pessoas paradas que ficariam no meio da roda
f=M+'lanc/ifspp/lazer.bin'; b=bytearray(open(f,'rb').read()); k=int.from_bytes(b[:4],'little'); h=json.loads(b[4:4+k]); al=lambda v:v+(4-v%4)%4; o=4+k if (4+k)%4==0 else al(4+k); nv=h['nv']
P=np.frombuffer(bytes(b[o:o+nv*6]),'<i2').reshape(-1,3)*h['s']; oi=o+al(nv*6)+nv*4*3; t='<u4' if h['i32'] else '<u2'; I=np.frombuffer(bytes(b[oi:oi+h['ni']*(4 if h['i32'] else 2)]),t).reshape(-1,3).copy(); assert I.max()<nv
c=P[I].mean(1); m=np.zeros(len(I),bool)
for x,z in ((-6.8,-22.5),(-1.4,-23.4)): m|=(abs(c[:,0]-x)<.55)&(abs(c[:,2]-z)<.55)&(c[:,1]>.02)&(c[:,1]<2)
print('triangulos tirados',m.sum(),'de',len(I)); assert 100<m.sum()<2000; I[m]=0; b[oi:oi+I.nbytes]=I.tobytes(); open(f,'wb').write(b)
troca('dentro/danca.js',[
("const {fora,noite,cel,calmo,cam,centro:[CX,CY,CZ],dados}=z,V3=THREE.Vector3,PI=Math.PI,r=await fetch(dados);if(!r.ok)throw 0;\nconst bf=await r.arrayBuffer(),","const {noite,cel,calmo,cam,centro:[CX,CY,CZ],dados,viola}=z,V3=THREE.Vector3,PI=Math.PI,fora=new THREE.Group();fora.position.set(CX,CY,CZ);fora.rotation.y=z.giro||0;z.fora.add(fora);let bf;if(viola){bf=new ArrayBuffer(8+45+1);new Uint16Array(bf).set([1,15,15,920]);}else{const r=await fetch(dados);if(!r.ok)throw 0;bf=await r.arrayBuffer();}\nconst "),
("if(cel)G.splice(5,2);","if(cel)G.splice(5,2);if(viola){G.length=0;G.push(h1('p2',[.90,.89,.84],'k',ca,JE,[.36,.22,.13],{x:0,z:0,e:1.06,viola:1}));}"),
("const MX={c:10,s:29,","const MX={c:18,s:44,"),
("const e=g.e;pega(t,g.m);","const e=g.e;if(g.viola)toca(t,e);else pega(t,g.m);"),
("q1.set(CX+g.x-","q1.set(g.x-"),(",CY-mi,CZ+g.z)",",-mi,g.z)"),("/2,CY+.012,(","/2,.012,("),
("m.position.set(CX+x,CY+y,CZ+zz);fora.add(m);};\nletra(","m.position.set(x,y,zz);fora.add(m);};\nif(viola)letra('Viola ao vivo',1.25,.3,1.15,.72,.05,'#5b3a20','#f6e3b8');else{letra("),
("letra('Direita',1.5,.36,2.3,2.3,-2.55,'#0d7a43');","letra('Direita',1.5,.36,2.3,2.3,-2.55,'#0d7a43');}"),
(" M.makeScale(1,1,1)."," if(g.viola)instr(e);\n M.makeScale(1,1,1)."),
("const boneco=(g,t,i)=>{","""// ---- violeiro: sentado, mao direita dedilha e a esquerda anda no braco da viola
const VC=new V3(),VN=new V3(),VU=new V3(),VF=new V3(),a1=new V3(),a2=new V3(),a3=new V3();let po_=0;
const ik=(S,T_,l1,l2,px,py,pz,o1,o2)=>{a1.subVectors(T_,S);const d=Math.min(a1.length(),(l1+l2)*.985);a1.normalize();const a=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-a*a));a2.set(px,py,pz);a2.addScaledVector(a1,-a2.dot(a1)).normalize();a3.copy(a1).multiplyScalar(a).addScaledVector(a2,h);o1.copy(a3).normalize();o2.copy(a1).multiplyScalar(d).sub(a3).normalize();};
const toca=(t,e)=>{const on=api.toca?1:.45,w=t*(api.toca?920/600:.8)*2*PI,ba=Math.sin(w/2)*.05*on;rx=0;O[0].set(1,0,0);O[2].set(1,-.06+ba*.3,.06).normalize();O[1].set(ba*.5,1,.05).normalize();O[3].set(ba,1,.10).normalize();O[4].set(.42+ba*2,-.38+.10*Math.sin(w/2+.6)*on,1).normalize();O[9].set(.34,.02,.94).normalize();O[10].set(-.02,-1,.06).normalize();O[11].set(.2,-.12,1).normalize();O[12].set(-.34,.07,.94).normalize();O[13].set(.02,-1,-.04).normalize();O[14].set(-.2,-.12+.20*Math.max(0,Math.sin(w))*on,1).normalize();
 VN.set(.93,.34,.12).normalize();VF.set(-.06,.16,1);VF.addScaledVector(VN,-VF.dot(VN)).normalize();VU.crossVectors(VF,VN);VC.set(-.06,.19,.235);
 const S=q4.set(0,0,0).addScaledVector(O[1],.47),alvo=[.50,.44,.55,.40][Math.floor(t/2.61)%4];po_+=(alvo-po_)*.12;
 q5.copy(S).addScaledVector(O[2],.165);q6.copy(VC).addScaledVector(VN,po_).addScaledVector(VF,.005).addScaledVector(VU,-.045);ik(q5,q6,.265,.262,.5,-1,-.1,O[5],O[6]);
 q5.copy(S).addScaledVector(O[2],-.165);q6.copy(VC).addScaledVector(VN,.045).addScaledVector(VF,.085).addScaledVector(VU,.012+.042*Math.sin(w*2)*on);ik(q5,q6,.265,.262,-1,-.35,-.25,O[7],O[8]);};
const MA=[.52,.27,.11],MC=[.86,.62,.32],ESC_=[.13,.08,.05],PAL=[.88,.74,.46],vp=(n,u,f,e)=>q1.copy(J[0]).addScaledVector(VC,e).addScaledVector(VN,n*e).addScaledVector(VU,u*e).addScaledVector(VF,f*e),pv=(n,u,f,a,b,d,c,e)=>{vp(n,u,f,e);bx('s',q1,VN,VU,VF,a*e,b*e,d*e,c);};
const instr=e=>{pv(-.06,0,0,.205,.175,.052,MA,e);pv(.16,0,0,.145,.132,.050,MA,e);pv(-.06,0,.022,.192,.162,.040,MC,e);pv(.16,0,.022,.133,.120,.038,MC,e);pv(.075,0,.058,.043,.043,.007,ESC_,e);pv(-.115,0,.062,.011,.052,.008,ESC_,e);vp(.27,0,.045,e);J[18].copy(q1);vp(.66,0,.03,e);J[19].copy(q1);mem(J[18],J[19],.021*e,ESC_,VF);pv(.715,0,.022,.072,.034,.012,MA,e);for(const u of [-.012,0,.012]){vp(-.11,u,.070,e);J[18].copy(q1);vp(.67,u*.8,.055,e);J[19].copy(q1);mem(J[18],J[19],.0013*e,[.95,.93,.85],VF);}
 J[18].set(J[0].x,0,J[0].z-.03);J[19].set(J[0].x,J[0].y-.10*e,J[0].z-.03);mem(J[18],J[19],.17,[.40,.25,.14],q3);
 const C=J[17];q5.copy(O[3]);q4.copy(O[4]).addScaledVector(q5,-O[4].dot(q5)*.85).normalize();q5.addScaledVector(q4,-q5.dot(q4)).normalize();q6.crossVectors(q5,q4);const ch=(b,c,x,y,w,k)=>{q1.copy(C).addScaledVector(q5,b*e).addScaledVector(q4,c*e);bx('s',q1,q6,q5,q4,x*e,y*e,w*e,k);};ch(.078,-.005,.205,.013,.215,PAL);ch(.115,-.015,.108,.085,.122,PAL);ch(.095,-.013,.113,.020,.127,[.30,.13,.08]);};
const boneco=(g,t,i)=>{"""),
("const d=Math.hypot(p.x-CX,p.z-CZ),ver=d<46&&p.y<9;" if 0 else "ver=d<46&&p.y<9;","ver=d<60&&Math.abs(p.y-CY)<9;"),
("let td=calmo&&!api.on&&!ligado?4:t;","let td=calmo&&!api.on&&!ligado&&!api.toca?4:t;"),
("api.on=false;","api.c=[CX,CZ];api.toca=false;api.on=false;" ) if 0 else ("return api;};","api.c=[CX,CZ];return api;};"),
])
troca('dentro/dentro.js',[("centro:[-5,.06,-34.3]","centro:[-5,.02,-24.6]"),("self.JOGO&&JOGO(self.zf);","if(RDV&&self.DANCA)DANCA({fora,noite:ZM.U.noite,cel,calmo,cam,centro:[-5.2,gh(-5.2,-47.5)+.02,-47.5],giro:Math.PI,viola:1}).then(d=>{PR.mus=d;}).catch(e=>console.warn('viola',e));\nself.JOGO&&JOGO(self.zf);"),("rot(); ren.render(cena,cam);","if(PR.mus)try{PR.mus(dt,t/1000);}catch(e){console.warn('viola',e);PR.mus=0;} rot(); ren.render(cena,cam);")])
troca('dentro/jogo.js',[("L.push([vlig?'Desligar a música':'Ligar a música',viola,'q']);if(VL)VL.volume=dn?.7:.35;","const dv=PR.mus?Math.hypot(P.x-PR.mus.c[0],P.z-PR.mus.c[1]):9;L.push([vlig?'Parar a viola':'Ouvir a viola',viola,'q']);if(PR.mus)PR.mus.toca=vlig;if(VL)VL.volume=Math.max(.14,Math.min(.85,1-dv/60));")])
p=M+'dentro/index.html'; h=open(p).read()
for a,b_ in (('"ini":[-5,-21,0.5,0]','"ini":[-5,-15.6,0.5,0]'),('danca.js?v=2','danca.js?v=3'),('jogo.js?v=6','jogo.js?v=7'),('dentro.js?v=12','dentro.js?v=13')): assert a in h,a; h=h.replace(a,b_)
open(p,'w').write(h)
