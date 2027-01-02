# v76: (1) o tocador oficial do YouTube aparece dentro das 4 telas que ja existem na rodoviaria (as dos anuncios); fora delas, janelinha. (2) plateia em volta do violeiro, na praca.
M='../mapa3d/dentro/'
def tr(t,a,b): assert t.count(a)==1,(t.count(a),a[:80]); return t.replace(a,b)
# ---- telas
p=M+'vida.js'; t=open(p).read()
t=tr(t,"TL=[],tela=(w,h,x,y,zz,ry,de,vez=0)=>{","TL=[],TEL=[],tela=(w,h,x,y,zz,ry,de,vez=0)=>{if(de)TEL.push({w,h,x,y,z:zz,ry});")
t=tr(t,"f.solido=solido;","f.solido=solido; f.telas=TEL;"); open(p,'w').write(t)
p=M+'original.js'; t=open(p).read()
t=tr(t,"document.head.append(st);","st.textContent+=`#ori.tela{left:0;top:0;width:664px;height:360px;border-radius:0;z-index:1;box-shadow:none;transform-origin:0 0;background:#000}#ori.tela>div,#ori.tela>a{display:none}#ori.tela iframe{height:360px}`;document.head.append(st);")
t=tr(t,"return {aberto:","""// telas que ja existem no predio: o tocador e encaixado nos 4 cantos da que estiver a vista, so com CSS
const telas=(L,cam,on)=>{const R=L.map(q=>{const m=new THREE.Matrix4().makeRotationY(q.ry).setPosition(q.x,q.y,q.z);return {q,i:m.clone().invert(),e:m.clone().multiply(new THREE.Matrix4().set(q.w/664,0,0,-q.w/2,0,-q.h/360,0,q.h/2,0,0,1,.02,0,0,0,1))};}),P=new THREE.Matrix4(),S=new THREE.Matrix4(),v=new THREE.Vector4(),o=new THREE.Vector3();let vr=0,al=null;
 const perto=m=>{let b=null,d=m;for(const r of R){o.copy(cam.position).applyMatrix4(r.i);const l=o.length();if(o.z>.8&&o.z>Math.abs(o.x)*.45&&Math.abs(o.y)<4&&l<d){d=l;b=r;}}return b;};
 const f=()=>{f.ok=false;if(!d){vr=0;return;}const W=innerWidth,H=innerHeight;if(vr>0&&al){const q=self.zf.P,dx=al.q.x-q.x,dz=al.q.z-q.z,z=Math.atan2(dx,-dz)-q.a,l=Math.atan2(Math.sin(z),Math.cos(z)),b=Math.atan2(al.q.y-cam.position.y,Math.hypot(dx,dz));q.a+=l*.12;q.b+=(b*.8-q.b)*.12;vr=Math.abs(l)<.02&&Math.abs(b*.8-q.b)<.02?0:vr-1;}
  const r=on()?perto(16):null;let ok=!!r,a=1e9,b=-1e9,e=1e9,i=-1e9;
  if(ok){cam.updateMatrixWorld();P.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse).multiply(r.e);for(const[X,Y]of[[0,0],[664,0],[664,360],[0,360]]){v.set(X,Y,0,1).applyMatrix4(P);if(v.w<.15){ok=false;break;}const sx=(v.x/v.w*.5+.5)*W,sy=(.5-v.y/v.w*.5)*H;a=Math.min(a,sx);b=Math.max(b,sx);e=Math.min(e,sy);i=Math.max(i,sy);}}
  // precisa estar quase toda a vista e num tamanho que da para assistir
  if(ok){const vis=Math.max(0,Math.min(W,b)-Math.max(0,a))*Math.max(0,Math.min(H,i)-Math.max(0,e))/((b-a)*(i-e));ok=vis>.6&&b-a>150;}
  if(ok){S.set(W/2,0,0,W/2,0,-H/2,0,H/2,0,0,0,0,0,0,0,1).multiply(P);S.elements[10]=1;d.classList.add('tela');d.style.transform='matrix3d('+S.elements.map(q=>q.toFixed(7)).join(',')+')';}else if(d.classList.contains('tela')){d.classList.remove('tela');d.style.transform='';}d.style.opacity=vr>0&&!ok?0:1;f.ok=ok;};
 // tem tela por perto: a camera vira para ela
 f.vira=()=>{al=on()?perto(16):null;if(al)vr=70;return !!al;};f.ok=false;return f;};
return {telas,aberto:""")
open(p,'w').write(t)
p=M+'dentro.js'; t=open(p).read()
t=tr(t,"PR.mus=0;} rot();","PR.mus=0;} if(PR.telao)PR.telao(); rot();")
t=tr(t,"self.JOGO&&JOGO(self.zf);","if(RDV&&PR.original&&self.ORIG&&PR.vida&&PR.vida.telas)PR.telao=ORIG.telas(PR.vida.telas,cam,()=>!!self.zf.jogo&&Math.abs(cam.position.x)<53&&cam.position.z>-38);\nself.JOGO&&JOGO(self.zf);"); open(p,'w').write(t)
p=M+'jogo.js'; t=open(p).read()
t=tr(t,"ORIG.abre(PR.original);}},'q']);","ORIG.abre(PR.original);PR.telao&&PR.telao.vira();}},'q']);if(self.ORIG&&ORIG.aberto()&&PR.telao&&!PR.telao.ok)L.push(['Ver na tela grande',async()=>{if(PR.telao.vira())return;oc=true;await escuro(1);vaiRua(P.x<0?-34:34,11.6,4.7,PI);P.b=.2;await escuro(0);oc=false;}]);"); open(p,'w').write(t)
# ---- plateia do violeiro
p=M+'danca.js'; t=open(p).read()
t=tr(t,"e:1.06,viola:1}));}","""e:1.06,viola:1}));
 // plateia em meia roda, com um vao para quem chega ver o violeiro. a = angulo em graus, r = distancia, q = o que a pessoa faz
 const A=[['p1',VM,'l',cb,JE,BR,-112,2.3,'palma',.97],['p3',BR,'k',ca,PR_,BR,-88,2.5,'bala',1.05],['p2',AM,'r',cb,AZ,BR,-66,2.9,'filma',.96],['p4',AZ,'k',ca,CQ,PR_,2,3.1,'palma',1.06],['p1',[.30,.55,.50],'b',cl,JE,VM,22,2.8,'braco',.97],['p2',[.62,.60,.58],'k',[.62,.60,.58],PR_,PR_,44,3.1,'cruza',1.03],['p3',LJ,'l',ca,JE,BR,64,2.7,'bala',.95],['p1',VE,'k',cr,AZ,BR,82,2.1,'palma',.70],['p4',[.55,.36,.62],'r',ca,PR_,BR,104,2.5,'filma',.98]];
 A.forEach((q,i)=>{if(cel&&(i===1||i===5||i===8))return;const a=q[6]*PI/180;G.push(h1(q[0],q[1],q[2],q[3],q[4],q[5],{x:Math.sin(a)*q[7],z:Math.cos(a)*q[7],e:q[9],r:a+PI,q:q[8],f:i*1.7}));});}""")
t=tr(t,"const boneco=(g,t,i)=>{const e=g.e;if(g.viola)toca(t,e);else pega(t,g.m);","""// quem assiste: em pe, virado para o violeiro, no compasso da musica
const ED=new V3(0,1,0),assiste=(g,t)=>{const on=api.toca?1:.4,w=t*2*PI*.62+g.f*.15,s=Math.sin(w),y=Math.sin(w*.5+g.f),p=g.q==='palma',k=p?Math.max(0,Math.sin(w*2))*on:0,a=(n,x,Y,z)=>O[n].set(x,Y,z).normalize();rx=s*.05*on;
 a(0,1,s*.05*on,0);a(1,s*.05*on,1,.02);a(2,1,-s*.03*on,0);a(3,-s*.04*on,1,.05);a(4,y*.16,-.10+.05*Math.sin(w*2)*on,1);a(9,.07+s*.03*on,-1,.05+.04*on*Math.max(0,s));a(10,-.02,-1,-.06-.05*on*Math.max(0,s));a(11,.22,-.12,1);a(12,-.07+s*.03*on,-1,.05+.04*on*Math.max(0,-s));a(13,.02,-1,-.06-.05*on*Math.max(0,-s));a(14,-.22,-.12,1);
 if(p){a(5,.30,-.82,.46);a(6,-.86+k*.42,.34,.52);a(7,-.30,-.82,.46);a(8,.86-k*.42,.34,.52);}
 else if(g.q==='filma'){a(5,.28,-.42,.86);a(6,-.42,.72,.55);a(7,-.16,-1,.06);a(8,-.02,-.96,.26);}
 else if(g.q==='braco'){a(5,.42+s*.14,.86,.16);a(6,-.02+s*.30,1,.08);a(7,-.42+s*.14,.86,.16);a(8,.02+s*.30,1,.08);}
 else if(g.q==='cruza'){a(5,.24,-.90,.34);a(6,-.90,.18,.38);a(7,-.24,-.90,.34);a(8,.90,.06,.42);}
 else{a(5,.20+.05*s,-1,.10);a(6,.04,-.95,.34+.12*s*on);a(7,-.20+.05*s,-1,.10);a(8,-.04,-.95,.34-.12*s*on);}
 for(let n=0;n<15;n++)O[n].applyAxisAngle(ED,g.r);};
const boneco=(g,t,i)=>{const e=g.e;if(g.viola)toca(t,e);else if(g.q)assiste(g,t);else pega(t,g.m);""")
t=tr(t," if(g.viola)instr(e);\n"," if(g.viola)instr(e);\n if(g.q==='filma'){ad(q1,J[7],O[6],.10*e);q5.set(0,1,0);bx('s',q1,q2,q5,q3,.045*e,.085*e,.010*e,[.06,.07,.09]);}\n"); open(p,'w').write(t)
p=M+'index.html'; h=open(p).read()
for a,b in (('original.js?v=1','original.js?v=2'),('dentro.js?v=16','dentro.js?v=17'),('jogo.js?v=9','jogo.js?v=10'),('vida.js?v=3','vida.js?v=4'),('danca.js?v=4','danca.js?v=5')): h=tr(h,a,b)
open(p,'w').write(h)
