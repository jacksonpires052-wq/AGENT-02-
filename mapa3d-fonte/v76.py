# v76: telao na praca da rodoviaria. O tocador oficial do YouTube aparece dentro do telao 3D (so CSS, nada copiado); longe ou de costas volta para a janelinha.
M='../mapa3d/dentro/'
def tr(t,a,b): assert t.count(a)==1,(t.count(a),a[:80]); return t.replace(a,b)
p=M+'original.js'; t=open(p).read()
t=tr(t,"document.head.append(st);","st.textContent+=`#ori.tela{left:0;top:0;width:640px;height:360px;border-radius:0;z-index:1;box-shadow:none;transform-origin:0 0;background:#000}#ori.tela>div,#ori.tela>a{display:none}#ori.tela iframe{height:360px}`;document.head.append(st);")
t=tr(t,"let d=null;const fecha","let d=null,T=null;const fecha")
t=tr(t,"return {aberto:","""// telao: moldura, pes e tela apagada em 3D; quando toca, o tocador e encaixado nos 4 cantos da tela
const telao=({fora,cam,noite,pos,giro,w,on})=>{const h=w*9/16,g=new THREE.Group(),L=[],mt=c=>{const m=new THREE.MeshBasicMaterial({color:c});L.push([m,new THREE.Color(c)]);return m;},cx=(a,b,c,x,y,z,m)=>{const q=new THREE.Mesh(new THREE.BoxGeometry(a,b,c),m);q.position.set(x,y,z);g.add(q);};
 const pr=mt(0x1b232c),pe=mt(0x39434d),y0=1.15;cx(w+.34,h+.34,.22,0,y0+h/2,-.13,pr);for(const s of[-1,1]){cx(.16,y0+h,.16,s*(w/2-.5),(y0+h)/2,-.34,pe);cx(.9,.1,1.3,s*(w/2-.5),.05,-.3,pe);cx(.34,h*.72,.34,s*(w/2+.36),y0+h*.5,-.16,pr);}
 const c=document.createElement('canvas');c.width=1024;c.height=576;const x=c.getContext('2d'),k=x.createLinearGradient(0,0,1024,576);k.addColorStop(0,'#14304c');k.addColorStop(1,'#0b1622');x.fillStyle=k;x.fillRect(0,0,1024,576);x.textAlign='center';x.fillStyle='#f2bf4a';x.beginPath();x.arc(512,218,84,0,7);x.fill();x.fillStyle='#14304c';x.beginPath();x.moveTo(486,172);x.lineTo(486,264);x.lineTo(562,218);x.fill();x.fillStyle='#fff';x.font='700 62px system-ui,Roboto,sans-serif';x.fillText('Música na praça',512,394);x.font='500 40px system-ui,Roboto,sans-serif';x.fillStyle='#f3d9c5';x.fillText('Aperte "Ouvir a original"',512,462);
 const tx=new THREE.CanvasTexture(c),s=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:tx}));s.position.set(0,y0+h/2,0);g.add(s);g.position.set(...pos);g.rotation.y=giro;fora.add(g);g.updateMatrixWorld(true);
 const P=new THREE.Matrix4(),E=new THREE.Matrix4().set(w/640,0,0,-w/2,0,-h/360,0,h/2,0,0,1,0,0,0,0,1),S=new THREE.Matrix4(),v=new THREE.Vector4(),o=new THREE.Vector3();let u=-1,vr=0;
 const f=()=>{const n=noite.value;if(n!==u){u=n;for(const[m,b]of L)m.color.copy(b).multiplyScalar(1-.55*n);}if(!d){vr=0;return;}if(vr>0){const q=self.zf.P,z=Math.atan2(g.position.x-q.x,-(g.position.z-q.z))-q.a,l=Math.atan2(Math.sin(z),Math.cos(z));q.a+=l*.12;q.b+=(.05-q.b)*.12;vr=Math.abs(l)<.02?0:vr-1;}cam.updateMatrixWorld();const W=innerWidth,H=innerHeight;o.copy(cam.position);s.worldToLocal(o);let ok=on()&&o.z>.6&&o.length()<26,a=1e9,b=-1e9,e=1e9,i=-1e9;
  if(ok){P.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse).multiply(s.matrixWorld).multiply(E);for(const[X,Y]of[[0,0],[640,0],[640,360],[0,360]]){v.set(X,Y,0,1).applyMatrix4(P);if(v.w<.15){ok=false;break;}const sx=(v.x/v.w*.5+.5)*W,sy=(.5-v.y/v.w*.5)*H;a=Math.min(a,sx);b=Math.max(b,sx);e=Math.min(e,sy);i=Math.max(i,sy);}}
  // precisa estar quase toda a vista e num tamanho que da para assistir
  if(ok){const vis=Math.max(0,Math.min(W,b)-Math.max(0,a))*Math.max(0,Math.min(H,i)-Math.max(0,e))/((b-a)*(i-e));ok=vis>.55&&b-a>150;}
  if(ok){S.set(W/2,0,0,W/2,0,-H/2,0,H/2,0,0,0,0,0,0,0,1).multiply(P);S.elements[10]=1;d.classList.add('tela');d.style.transform='matrix3d('+S.elements.map(q=>q.toFixed(7)).join(',')+')';}else if(d.classList.contains('tela')){d.classList.remove('tela');d.style.transform='';}d.style.opacity=vr>0&&!ok?0:1;};
 // ao apertar o botao perto da praca, a camera vira para o telao
 f.vira=()=>{if(on()&&Math.hypot(cam.position.x-pos[0],cam.position.z-pos[2])<26)vr=70;};
 f.solido=poe=>{const r=giro,c1=Math.cos(r),s1=Math.sin(r),q=[[-w/2-.5,-.5],[w/2+.5,-.5],[w/2+.5,.2],[-w/2-.5,.2]].map(([a,b])=>[pos[0]+a*c1+b*s1,pos[2]-a*s1+b*c1]),y=pos[1];for(let n=0;n<4;n++){const A=q[n],B=q[(n+1)%4];poe([A[0],y-.5,A[1]],[B[0],y-.5,B[1]],[B[0],y+4,B[1]]);poe([A[0],y-.5,A[1]],[B[0],y+4,B[1]],[A[0],y+4,A[1]]);}};return f;};
return {telao,aberto:""")
open(p,'w').write(t)
p=M+'dentro.js'; t=open(p).read()
t=tr(t,"PR.mus=0;} rot();","PR.mus=0;} if(PR.telao)PR.telao(); rot();")
t=tr(t,"self.JOGO&&JOGO(self.zf);","if(RDV&&PR.original&&self.ORIG){const x=4.9,z=-46.6;PR.telao=ORIG.telao({fora,cam,noite:ZM.U.noite,pos:[x,gh(x,z)+.02,z],giro:Math.PI+.3,w:5.6,on:()=>!!self.zf.jogo&&cam.position.z<-39});const c0=self.zf.casas;self.zf.casas=p=>{c0(p);PR.telao.solido(p);};}\nself.JOGO&&JOGO(self.zf);")
open(p,'w').write(t)
p=M+'jogo.js'; t=open(p).read(); t=tr(t,'ORIG.abre(PR.original);','ORIG.abre(PR.original);PR.telao&&PR.telao.vira();'); open(p,'w').write(t)
p=M+'index.html'; h=open(p).read(); h=tr(h,'jogo.js?v=9','jogo.js?v=10'); h=tr(h,'original.js?v=1','original.js?v=2'); h=tr(h,'dentro.js?v=16','dentro.js?v=17'); open(p,'w').write(h)
