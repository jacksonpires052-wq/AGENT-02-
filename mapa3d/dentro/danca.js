// turma dançando no hall do IF: avatares originais, passos em danca.bin (direcao de cada osso por quadro), som original feito aqui. Cena ilustrativa.
self.DANCA=async z=>{
const {fora,noite,cel,calmo,cam,centro:[CX,CY,CZ],dados}=z,V3=THREE.Vector3,PI=Math.PI,r=await fetch(dados);if(!r.ok)throw 0;
const bf=await r.arrayBuffer(),hd=new Uint16Array(bf,0,4),NF=hd[0],FPS=hd[1],NS=hd[2],BPM=hd[3]/10,Dd=new Int8Array(bf,8,NF*NS*3),Dx=new Int8Array(bf,8+NF*NS*3,NF),DUR=NF/FPS;
// ordem: quadril, coluna, ombros, pescoco, rosto, bracoE, antebE, bracoD, antebD, coxaE, canelaE, peE, coxaD, canelaD, peD
const TR=[0,1,2,3,4,7,8,5,6,12,13,14,9,10,11],O=Array.from({length:15},()=>new V3());let rx=0;
const pega=(t,esp)=>{const f=((t%DUR)+DUR)%DUR*FPS,a=Math.floor(f)%NF,b=(a+1)%NF,u=f-Math.floor(f);for(let k=0;k<15;k++){const q=esp?TR[k]:k,i=(a*NS+q)*3,j=(b*NS+q)*3;let x=Dd[i]+(Dd[j]-Dd[i])*u;if(esp&&k!==0&&k!==2)x=-x;O[k].set(x,Dd[i+1]+(Dd[j+1]-Dd[i+1])*u,Dd[i+2]+(Dd[j+2]-Dd[i+2])*u);if(esp&&(k===0||k===2)){O[k].y*=-1;O[k].z*=-1;}O[k].normalize();}rx=(Dx[a]+(Dx[b]-Dx[a])*u)/100*(esp?-1:1);};
// ---- pecas: uma malha por forma, repetida na placa de video
const LT=(P,n=16)=>new THREE.LatheGeometry(P.map(p=>new THREE.Vector2(p[0],p[1])),n),GE={
 c:LT([[.0,0],[1,0],[1.02,.12],[.96,.5],[.80,1],[0,1]],14),                 // membro
 s:new THREE.SphereGeometry(1,16,12),
 t:LT([[.0,-.10],[.60,-.10],[.66,.02],[.60,.22],[.68,.50],[.86,.78],[.84,.92],[.55,1.02],[.28,1.07],[0,1.07]],20),   // tronco
 k:new THREE.SphereGeometry(1,18,12,0,2*PI,0,PI*.56),                     // cabelo curto
 l:LT([[0,.62],[.62,.52],[.98,.10],[1.02,-.5],[1.10,-1.3],[.98,-1.62],[.5,-1.66]],16).rotateY(0),           // cabelo comprido
 b:new THREE.TorusGeometry(1,.16,6,14,PI).rotateZ(PI)};                     // sorriso
{const p=GE.l.attributes.position;for(let i=0;i<p.count;i++)if(p.getZ(i)>.30)p.setZ(i,p.getZ(i)<.5?.3:-.05+Math.max(0,p.getY(i))*.9);GE.l.computeVertexNormals();}
const TOM={p1:[.95,.76,.62],p2:[.80,.56,.40],p3:[.55,.35,.24],p4:[.36,.23,.17]},VM=[.84,.16,.16],VE=[.05,.48,.26],AZ=[.10,.28,.62],AM=[.97,.78,.12],BR=[.95,.94,.91],JE=[.16,.24,.40],PR_=[.10,.10,.12],CQ=[.72,.64,.50],LJ=[.98,.46,.12];
const h1=(s,c,cab,cc,p,pc,o={})=>Object.assign({s,c,cab,cc,p,pc},o),ca=[.09,.06,.05],cb=[.30,.17,.09],cl=[.80,.58,.30],cr=[.55,.20,.10];
// a da frente e a avatar principal. Atras, a turma misturada: vermelho e a esquerda, verde e amarelo e a direita
const G=[h1('p2',LJ,'r',cb,PR_,BR,{x:0,z:2.3,e:1,lider:1}),
 h1('p1',VM,'k',cb,JE,BR,{x:-2.1,z:1.2,e:1.04}),h1('p3',VE,'l',ca,PR_,AM,{x:2.1,z:1.2,e:.97}),h1('p4',AM,'k',ca,AZ,BR,{x:-1.05,z:.35,e:1.05,m:1}),h1('p2',VM,'l',cr,CQ,PR_,{x:1.05,z:.35,e:.96,m:1}),
 h1('p1',VE,'r',cl,JE,BR,{x:-3.1,z:-.2,e:.97}),h1('p4',VM,'b',ca,PR_,VM,{x:3.1,z:-.2,e:1.03}),h1('p3',VM,'k',ca,JE,BR,{x:-2.05,z:-1.3,e:1.06,m:1}),h1('p1',AM,'l',cb,AZ,BR,{x:0,z:-1.2,e:.95}),h1('p2',VE,'k',cb,CQ,PR_,{x:2.05,z:-1.3,e:1.05,m:1}),
 h1('p3',[.46,.24,.68],'k',ca,JE,BR,{x:.85,z:2.3,e:1.02,eu:1,fora:1})];
if(cel)G.splice(5,2);
const MX={c:10,s:29,t:1,k:1,l:1,b:1},IM={},mt=new THREE.ShaderMaterial({uniforms:{noite},vertexShader:'attribute vec3 kc;varying vec3 vN,vC,vW;void main(){vC=kc;mat3 m=mat3(instanceMatrix);vec3 s=vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]));vN=normalize(mat3(modelMatrix)*(m*(normal/s)));vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
 fragmentShader:'precision highp float;uniform float noite;varying vec3 vN,vC,vW;void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vW);if(!gl_FrontFacing)N=-N;float d=max(dot(N,normalize(vec3(.35,.75,.60))),0.),r=pow(1.-max(dot(N,V),0.),3.),e=pow(max(dot(N,normalize(V+normalize(vec3(.35,.75,.60)))),0.),28.);vec3 c=vC*(vec3(.50,.50,.54)+vec3(.60,.55,.48)*d+.10*N.y)+r*vec3(.16,.16,.19)+e*.07;gl_FragColor=vec4(c*mix(1.,.86,noite),1.);}',side:THREE.DoubleSide});
for(const k in GE){const n=MX[k]*G.length,m=new THREE.InstancedMesh(GE[k],mt,n);GE[k].setAttribute('kc',m.cor=new THREE.InstancedBufferAttribute(new Float32Array(n*3),3));m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);m.cor.setUsage(THREE.DynamicDrawUsage);m.frustumCulled=false;m.count=0;fora.add(m);IM[k]=m;}
const som_=new THREE.InstancedMesh(new THREE.CircleGeometry(.42,24).rotateX(-PI/2),new THREE.MeshBasicMaterial({color:0x1a1714,transparent:true,opacity:.26,depthWrite:false}),G.length);som_.frustumCulled=false;fora.add(som_);
const M=new THREE.Matrix4(),X=new V3(),Y=new V3(),Z=new V3(),T=new V3(),po=(k,c,o,x,y,zz)=>{const m=IM[k],i=m.count++;M.makeBasis(x,y,zz).setPosition(o);m.setMatrixAt(i,M);m.cor.setXYZ(i,c[0],c[1],c[2]);};
const mem=(a,b,ra,c,fz)=>{Y.subVectors(b,a);const l=Y.length()||1e-4;T.copy(Y).divideScalar(l);X.crossVectors(T,fz);if(X.lengthSq()<1e-4)X.set(1,0,0);X.normalize();Z.crossVectors(X,T);po('c',c,a,X.multiplyScalar(ra),Y,Z.multiplyScalar(ra));},bo=(p,a,c)=>po('s',c,p,X.set(a,0,0),Y.set(0,a,0),Z.set(0,0,a)),bx=(k,p,ux,uy,uz,a,b,d,c)=>po(k,c,p,X.copy(ux).multiplyScalar(a),Y.copy(uy).multiplyScalar(b),Z.copy(uz).multiplyScalar(d));
const J=Array.from({length:20},()=>new V3()),q1=new V3(),q2=new V3(),q3=new V3(),q4=new V3(),q5=new V3(),q6=new V3(),ad=(d,a,v,l)=>d.copy(v).multiplyScalar(l).add(a);
const boneco=(g,t,i)=>{const e=g.e;pega(t,g.m);const pele=TOM[g.s],esc=g.c.map(v=>v*.82);
 J[0].set(0,0,0);ad(J[1],J[0],O[0],.088*e);ad(J[2],J[0],O[0],-.088*e);ad(J[3],J[0],O[1],.47*e);ad(J[4],J[3],O[2],.165*e);ad(J[5],J[3],O[2],-.165*e);
 ad(J[6],J[4],O[5],.265*e);ad(J[7],J[6],O[6],.235*e);ad(J[8],J[5],O[7],.265*e);ad(J[9],J[8],O[8],.235*e);ad(J[10],J[1],O[9],.415*e);ad(J[11],J[10],O[10],.405*e);ad(J[12],J[11],O[11],.13*e);ad(J[13],J[2],O[12],.415*e);ad(J[14],J[13],O[13],.405*e);ad(J[15],J[14],O[14],.13*e);ad(J[16],J[3],O[3],.085*e);ad(J[17],J[3],O[3],.235*e);
 const mi=Math.min(J[11].y,J[12].y+.03,J[14].y,J[15].y+.03)-.085*e;q1.set(CX+g.x-(g.lider&&api.on?.85:0)+rx*(api.on?.6:1),CY-mi,CZ+g.z);for(let k=0;k<18;k++)J[k].add(q1);
 const L=O[0],S=O[1];q2.copy(O[2]).addScaledVector(S,-O[2].dot(S)).normalize();q3.crossVectors(q2,S).normalize();                       // q2 lado, q3 frente do tronco
 bx('t',J[0],q2,S,q3,.215*e,.47*e,.135*e,g.c);bo(J[0],.118*e,g.p);
 for(const [a,b,c,d,s] of [[1,10,11,12,1],[2,13,14,15,-1]]){mem(J[a],J[b],.088*e,g.p,q3);bo(J[a],.09*e,g.p);bo(J[b],.073*e,g.p);mem(J[c],J[b],.080*e,g.p,q3);q4.subVectors(J[d],J[c]).normalize();q5.set(0,1,0).addScaledVector(q4,-q4.y).normalize();q6.crossVectors(q5,q4);ad(T,J[c],q4,.055*e);T.addScaledVector(q5,-.045*e);q1.copy(T);bx('s',q1,q6,q5,q4,.056*e,.05*e,.125*e,g.pc);}
 for(const [a,b,c] of [[4,6,7],[5,8,9]]){bo(J[a],.068*e,g.c);mem(J[a],J[b],.060*e,g.c,q3);bo(J[b],.049*e,g.c);mem(J[b],J[c],.047*e,g.lider||g.eu||i%3?g.c:pele,q3);ad(q1,J[c],O[a===4?6:8],.045*e);bo(q1,.046*e,pele);}
 mem(J[3],J[16],.05*e,pele,q3);
 q5.copy(O[3]).normalize();q4.copy(O[4]).addScaledVector(q5,-O[4].dot(q5)*.85).normalize();q5.addScaledVector(q4,-q5.dot(q4)).normalize();q6.crossVectors(q5,q4).normalize();const C=J[17];bx('s',C,q6,q5,q4,.098*e,.125*e,.108*e,pele);
 const no=(a,b,c)=>q1.copy(C).addScaledVector(q6,a*e).addScaledVector(q5,b*e).addScaledVector(q4,c*e);
 for(const s of [-1,1]){no(s*.037,.012,.094);bx('s',q1,q6,q5,q4,.017*e,.021*e,.010*e,BR);no(s*.036,.011,.102);bx('s',q1,q6,q5,q4,.0095*e,.013*e,.007*e,ca);no(s*.038,.045,.096);bx('s',q1,q6,q5,q4,.021*e,.0045*e,.007*e,g.cc);no(s*.098,0,0);bx('s',q1,q6,q5,q4,.014*e,.026*e,.018*e,pele);}
 no(0,-.016,.108);bx('s',q1,q6,q5,q4,.012*e,.015*e,.014*e,pele);no(0,-.045,.098);bx('b',q1,q6,q5,q4,.026*e,.017*e,.02*e,[.62,.14,.14]);
 no(0,.022,-.012);bx('k',q1,q6,T.copy(q5).addScaledVector(q4,-.34).normalize(),J[18].crossVectors(q6,T).normalize(),.110*e,.122*e,.118*e,g.cc);
 if(g.cab==='l'){no(0,.0,-.045);bx('l',q1,q6,q5,q4,.105*e,.125*e,.085*e,g.cc);} else if(g.cab==='r'){no(0,.075,-.125);bo(q1,.042*e,g.cc);no(0,.03,-.16);const ba=Math.sin(t*BPM/60*PI)*.35;J[18].copy(q1);ad(J[19],J[18],q5,-.24*e);J[19].addScaledVector(q6,ba*.16*e).addScaledVector(q4,-.05*e);mem(J[18],J[19],.046*e,g.cc,q3);bo(J[19],.037*e,g.cc);} else if(g.cab==='b'){no(0,.145,-.03);bo(q1,.06*e,g.cc);}
 M.makeScale(1,1,1).setPosition((J[11].x+J[14].x)/2,CY+.012,(J[11].z+J[14].z)/2);som_.setMatrixAt(som_.count++,M);};
// ---- letreiros
const letra=(t,w,h,x,y,zz,f,c='#fff')=>{const q=document.createElement('canvas'),k=160;q.width=w*k;q.height=h*k;const g=q.getContext('2d');g.fillStyle=f;g.fillRect(0,0,q.width,q.height);g.fillStyle=c;let s=q.height*.6;g.textAlign='center';g.textBaseline='middle';do{g.font=`700 ${s}px system-ui,Roboto,sans-serif`;s*=.94;}while(g.measureText(t).width>q.width*.9);g.fillText(t,q.width/2,q.height*.53);const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(q)}));m.position.set(CX+x,CY+y,CZ+zz);fora.add(m);};
letra('Pensa diferente, dança junto',5.4,.5,0,2.72,-2.6,'#f2bf4a','#241a00');letra('Esquerda',1.5,.36,-2.3,2.3,-2.55,'#c62a2a');letra('Direita',1.5,.36,2.3,2.3,-2.55,'#0d7a43');
// ---- som: batida original feita na hora. Se existir musica.mp3 licenciada em PR.musica, toca ela
let AC=null,vo=null,ligado=false,prox=0,ps=0,arq=null,t0=0; const B=60/BPM,rui=()=>{const b=AC.createBuffer(1,AC.sampleRate*.3,AC.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;return b;};let RB=null;
const nota=(f,t,d,v,tp,f2)=>{const o=AC.createOscillator(),g=AC.createGain(),q=AC.createBiquadFilter();o.type=tp;o.frequency.setValueAtTime(f,t);if(f2)o.frequency.exponentialRampToValueAtTime(f2,t+d*.5);q.type='lowpass';q.frequency.value=tp==='sine'?4000:1700;g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(v,t+.008);g.gain.exponentialRampToValueAtTime(.0006,t+d);o.connect(q).connect(g).connect(vo);o.start(t);o.stop(t+d+.02);},chi=(t,d,v,f)=>{const s=AC.createBufferSource(),g=AC.createGain(),q=AC.createBiquadFilter();s.buffer=RB;q.type='bandpass';q.frequency.value=f;q.Q.value=.8;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0006,t+d);s.connect(q).connect(g).connect(vo);s.start(t);s.stop(t+d);};
const BX=[55,55,65.41,49],ML=[0,3,7,10,7,3,5,3,0,0,7,5,3,5,7,12],passo_=(n,t)=>{const k=n%16,c=Math.floor(n/16)%4,b=BX[c],s=B/4;if(k%4===0)nota(130,t,.22,.9,'sine',42);if(k===3||k===6||k===11||k===14){chi(t,.16,.55,1800);chi(t+.012,.12,.3,2600);}if(k%2===0)chi(t,.045,k%4===2?.26:.12,8200);if([0,3,6,10,11,14].includes(k))nota(b*(k===11?2:1),t,s*1.7,.42,'sawtooth');if(k%4===2)for(const q of [3,7,10])nota(b*4*Math.pow(2,q/12),t,s*1.5,.07,'square');if(c%2||Math.floor(n/64)%2)if(k%2===0||k===7)nota(b*8*Math.pow(2,ML[(n/2|0)%16]/12),t,s*1.6,.09,'triangle');};
const som=async()=>{ligado=!ligado;AC=AC||new (self.AudioContext||self.webkitAudioContext)();if(AC.state==='suspended')await AC.resume();if(!vo){vo=AC.createGain();const k=AC.createDynamicsCompressor();vo.connect(k).connect(AC.destination);RB=rui();}vo.gain.cancelScheduledValues(0);vo.gain.value=ligado?.5:0;if(arq){ligado?arq.play():arq.pause();}prox=AC.currentTime+.06;ps=0;t0=prox;};
if(z.musica){arq=new Audio(z.musica);arq.loop=true;arq.preload='none';}
// ---- cada quadro
const api=(dt,t)=>{const p=cam.position,d=Math.hypot(p.x-CX,p.z-CZ),ver=d<46&&p.y<9;for(const k in IM)IM[k].visible=ver;som_.visible=ver;
 let td=calmo&&!api.on&&!ligado?4:t;if(ligado&&AC){if(arq)td=arq.currentTime;else{td=AC.currentTime-t0;while(prox<AC.currentTime+.14){passo_(ps++,prox);prox+=B/4;}}vo.gain.value=Math.max(0,.55*(1-Math.max(0,d-7)/26));if(arq)arq.volume=Math.max(0,Math.min(1,1-Math.max(0,d-7)/26));if(document.hidden)som();}
 if(api.on){const a=Math.sin(t*.35)*.42,r=4.3;cam.position.set(CX+Math.sin(a)*r,CY+1.55,CZ+1.7+Math.cos(a)*r);cam.lookAt(CX,CY+1.02,CZ+1.6);}
 if(!ver)return;for(const k in IM)IM[k].count=0;som_.count=0;G.forEach((g,i)=>{if(!g.fora||api.on)boneco(g,td,i);});for(const k in IM){IM[k].instanceMatrix.needsUpdate=true;IM[k].cor.needsUpdate=true;}som_.instanceMatrix.needsUpdate=true;};
api.on=false;api.perto=P=>P.y<2&&Math.abs(P.x-CX)<6&&P.z>CZ-4.2&&P.z<CZ+16;api.som=som;api.som_=()=>ligado;api.junto=async()=>{api.on=!api.on;if(api.on&&!ligado)await som();};api.para=()=>{api.on=false;if(ligado)som();};
return api;};
