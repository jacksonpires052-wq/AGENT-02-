# v77: notebook na mesinha e caixa de som. No patio do IF fica na frente da turma; na praca da rodoviaria fica ao lado do violeiro e o video oficial abre na tela dele. Tudo desenhado aqui, sem marca.
M='../mapa3d/dentro/'
def tr(t,a,b): assert t.count(a)==1,(t.count(a),a[:80]); return t.replace(a,b)
p=M+'danca.js'; t=open(p).read()
t=tr(t,"// ---- som: batida original","""// ---- notebook na mesinha, virado para a turma, e caixa de som do lado
let palco=null,tela_=null;{const g=new THREE.Group(),V=[],C=[],LZ=new V3(.35,.75,.60).normalize(),nn=new V3(),pp=new V3(),nq=new THREE.Matrix3();
 const pe=(geo,c,x,y,zz,ry=0,rx_=0,ox=0,oy=0,oz=0,or=0)=>{const q=geo.index?geo.toNonIndexed():geo,m=new THREE.Matrix4().makeRotationY(or).setPosition(ox,oy,oz).multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx_,ry,0,'YXZ')).setPosition(x,y,zz));nq.getNormalMatrix(m);const P=q.attributes.position,N=q.attributes.normal;for(let i=0;i<P.count;i++){pp.fromBufferAttribute(P,i).applyMatrix4(m);nn.fromBufferAttribute(N,i).applyMatrix3(nq).normalize();const k=.56+.58*Math.max(0,nn.dot(LZ))+.08*nn.y;V.push(pp.x,pp.y,pp.z);C.push(c[0]*k,c[1]*k,c[2]*k);}},B3=(a,b,c)=>new THREE.BoxGeometry(a,b,c),CI=(r,h,n=20,r2=r)=>new THREE.CylinderGeometry(r2,r,h,n);
 const MAD=[.66,.44,.26],PT=[.13,.14,.16],ALU=[.74,.76,.79],[NX,NZ,NR,CX_,CZ_,CR]=viola?[-1.42,.10,-.10,-2.42,-.16,.10]:[-1.75,4.5,PI-.38,-3.05,3.95,1.5];
 // mesa
 pe(B3(1.15,.05,.66),MAD,0,.74,0,0,0,NX,0,NZ,NR);for(const a of[-1,1])for(const b of[-1,1])pe(B3(.05,.72,.05),PT,a*.5,.36,b*.26,0,0,NX,0,NZ,NR);
 // notebook: base, teclas e tampa aberta
 const TI=-.22,NY=.775,TW=.88,TH=.495,TY=NY+.265,TZ=-.262;pe(B3(.94,.024,.54),ALU,0,NY,.03,0,0,NX,0,NZ,NR);pe(B3(.84,.004,.24),PT,0,NY+.014,-.04,0,0,NX,0,NZ,NR);pe(B3(.26,.004,.14),[.62,.64,.67],0,NY+.014,.19,0,0,NX,0,NZ,NR);pe(B3(.94,.56,.018),PT,0,TY,TZ,0,TI,NX,0,NZ,NR);pe(B3(.94,.56,.008),ALU,0,TY-.003,TZ-.012,0,TI,NX,0,NZ,NR);
 // caixa de som, dois alto falantes, corneta e alca
 pe(B3(.62,1.22,.52),PT,0,.63,0,0,0,CX_,0,CZ_,CR);pe(B3(.66,.05,.56),[.22,.23,.26],0,1.26,0,0,0,CX_,0,CZ_,CR);pe(B3(.66,.05,.56),[.22,.23,.26],0,.03,0,0,0,CX_,0,CZ_,CR);pe(B3(.34,.04,.05),ALU,0,1.33,0,0,0,CX_,0,CZ_,CR);pe(CI(.07,.04),[.30,.31,.34],0,1.10,.27,0,PI/2,CX_,0,CZ_,CR);
 const G2=new THREE.BufferGeometry();G2.setAttribute('position',new THREE.Float32BufferAttribute(V,3));G2.setAttribute('color',new THREE.Float32BufferAttribute(C,3));const mp=new THREE.MeshBasicMaterial({vertexColors:true});g.add(new THREE.Mesh(G2,mp));
 // cones que pulam com o grave e o aro de luz
 const cs=new THREE.Group();cs.position.set(CX_,0,CZ_);cs.rotation.y=CR;const CO=[],AR_=[];for(const[y,r]of[[.36,.225],[.80,.185]]){const a=new THREE.Mesh(new THREE.TorusGeometry(r+.012,.014,8,36),new THREE.MeshBasicMaterial());a.position.set(0,y,.272);cs.add(a);AR_.push(a);const k=new THREE.Group();k.position.set(0,y,.268);const d=(q,c,z_)=>{const m=new THREE.Mesh(new THREE.CircleGeometry(q,30),new THREE.MeshBasicMaterial({color:c}));m.position.z=z_;k.add(m);};d(r,0x1d2024,0);d(r*.80,0x34393f,.004);d(r*.34,0x6b727a,.008);cs.add(k);CO.push(k);}g.add(cs);
 // tela do notebook: barras de som
 const te=new THREE.Mesh(new THREE.PlaneGeometry(TW,TH),new THREE.ShaderMaterial({uniforms:{t:{value:0},f:{value:.3}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'precision mediump float;varying vec2 u;uniform float t,f;void main(){vec3 c=mix(vec3(.05,.07,.16),vec3(.16,.06,.22),u.y);float n=floor(u.x*18.),x=fract(u.x*18.),h=(.10+.62*f*(.5+.5*sin(t*6.+n*1.7)*sin(t*3.7+n*.9)))*(1.-.5*abs(u.x-.5));if(x>.18&&x<.82&&abs(u.y-.52)<h*.5)c=mix(vec3(.98,.46,.12),vec3(.98,.80,.16),u.x);if(u.y>.10&&u.y<.125&&u.x>.08&&u.x<.92)c=mix(vec3(.35),vec3(1.),step(u.x,.08+.84*fract(t*.02)));gl_FragColor=vec4(c,1.);}'}));
 const tg=new THREE.Group();tg.position.set(NX,0,NZ);tg.rotation.y=NR;te.position.set(0,TY+.003,TZ+.011);te.rotation.x=TI;tg.add(te);g.add(tg);
 for(const[x,zz,r]of[[NX,NZ,.72],[CX_,CZ_,.52]]){const s=new THREE.Mesh(new THREE.CircleGeometry(r,24).rotateX(-PI/2),new THREE.MeshBasicMaterial({color:0x1a1714,transparent:true,opacity:.22,depthWrite:false}));s.position.set(x,.03,zz);s.renderOrder=3;g.add(s);}
 fora.add(g);fora.updateMatrixWorld(true);{const s=new V3(NX-.02,0,NZ+2.05);fora.localToWorld(s);tela_={m:te.matrixWorld.clone(),w:TW,h:TH,max:5.2,lugar:[s.x,s.z]};}palco=(tt,on)=>{const b=Math.pow(1-(tt*BPM/60)%1,2.2)*(on?1:.28);CO.forEach((k,i)=>k.scale.setScalar(1+b*(i?.05:.085)));AR_.forEach((a,i)=>a.material.color.setHSL((.04+.10*Math.sin(tt*.6+i*1.3)+1)%1,.95,.34+.34*b));te.material.uniforms.t.value=tt;te.material.uniforms.f.value=on?1:.45;mp.color.setScalar(1-.42*noite.value);};}
// ---- som: batida original""")
t=tr(t,"som_.count=0;G.forEach(","som_.count=0;if(palco)palco(td,ligado||api.toca);G.forEach("); open(p,'w').write(t)
t=open(p).read()
t=tr(t,"api.on=false;api.perto","api.tela=tela_;api.on=false;api.perto")
# plateia: abre espaco para o notebook e para quem vai assistir
for a,b in (("-112,2.3,'palma'","-122,3.0,'palma'"),("-88,2.5,'bala'","126,2.6,'bala'"),("-66,2.9,'filma'","-80,3.9,'filma'"),("2,3.1,'palma'","8,3.2,'palma'")): t=tr(t,a,b)
open(p,'w').write(t)
p=M+'original.js'; t=open(p).read()
t=tr(t,"const R=L.map(q=>{const m=new THREE.Matrix4().makeRotationY(q.ry).setPosition(q.x,q.y,q.z);return","const R=[],mais=q=>{const m=q.m||new THREE.Matrix4().makeRotationY(q.ry).setPosition(q.x,q.y,q.z);q.c=new THREE.Vector3().setFromMatrixPosition(m);R.push(")
t=tr(t,"0,0,1,.02,0,0,0,1))};}),P=","0,0,1,q.m?.004:.02,0,0,0,1))});},P=")
t=tr(t,"const perto=m=>{let b=null,d=m;for(const r of R){","L.forEach(mais);const perto=m=>{let b=null,d=m;for(const r of R){if(!on(r.q))continue;")
t=tr(t,"Math.abs(o.y)<4&&l<d)","Math.abs(o.y)<4&&l<d&&l<(r.q.max||99))")
t=tr(t,"const q=self.zf.P,dx=al.q.x-q.x,dz=al.q.z-q.z,","const q=self.zf.P,lu=al.q.lugar;if(lu){q.x+=(lu[0]-q.x)*kk*.6;q.z+=(lu[1]-q.z)*kk*.6;}const fl=lu?Math.hypot(lu[0]-q.x,lu[1]-q.z):0,dx=al.q.c.x-q.x,dz=al.q.c.z-q.z,")
t=tr(t,"b=Math.atan2(al.q.y-cam.position.y,Math.hypot(dx,dz));","b=Math.atan2(al.q.c.y-cam.position.y,Math.hypot(dx,dz))*(lu?1.15:1);")
t=tr(t,"if(vr>0&&al){","const ag=performance.now(),kk=1-Math.exp(-Math.min(.2,(ag-f.u||16)/1000)*6);f.u=ag;if(vr>0&&al){")
t=tr(t,"q.a+=l*.12;q.b+=(b*.8-q.b)*.12;","q.a+=l*kk;q.b+=(b*.8-q.b)*kk;")
t=tr(t,"<.02?0:vr-1;}","<.02?0:ag-f.i>4000?0:1;}")
t=tr(t,"vr=Math.abs(l)<.02&&","vr=fl<.05&&Math.abs(l)<.02&&")
t=tr(t,"const r=on()?perto(16):null;","const r=perto(16);")
t=tr(t,"f.vira=()=>{al=on()?perto(16):null;if(al)vr=70;return !!al;};","f.mais=mais;f.fora=()=>R.find(r=>r.q.lugar&&on(r.q));f.vira=()=>{al=f.fora()||perto(16);if(al){vr=1;f.i=performance.now();}return !!al;};")
open(p,'w').write(t)
p=M+'dentro.js'; t=open(p).read()
t=tr(t,"cam,()=>!!self.zf.jogo&&Math.abs(cam.position.x)<53&&cam.position.z>-38);","cam,q=>{if(!self.zf.jogo)return false;const c=cam.position,d=Math.abs(c.x)<53&&c.z>-38;return q.lugar?!d&&Math.hypot(c.x-q.c.x,c.z-q.c.z)<34:d;});")
t=tr(t,"viola:1}).then(d=>{PR.mus=d;})","viola:1}).then(d=>{PR.mus=d;if(PR.telao&&d.tela)PR.telao.mais(d.tela);})"); open(p,'w').write(t)
p=M+'jogo.js'; t=open(p).read()
t=tr(t,"L.push(['Ver na tela grande',","L.push([PR.telao.fora()?'Ver no notebook':'Ver na tela grande',"); open(p,'w').write(t)
p=M+'index.html'; h=open(p).read()
for a,b in (('danca.js?v=5','danca.js?v=6'),('original.js?v=2','original.js?v=3'),('dentro.js?v=17','dentro.js?v=18'),('jogo.js?v=10','jogo.js?v=11')): h=tr(h,a,b)
open(p,'w').write(h)
