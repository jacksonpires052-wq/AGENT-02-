# pagina dos lancamentos igual a do Creta: predio inteiro, vizinhanca, andar, lazer, dia e noite, e as plantas por dentro.
# gera dentro/viz/<k>.json e .webp (casas, ruas, calcadas em volta) e dentro/dentro.js a partir do creta/predio.js. Roda antes do protege.py
import json,re,os,gzip,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from shapely.geometry import Polygon,Point
M='../mapa3d/'; C=M+'cidade/'; cj=json.load(open(C+'cidade.json')); R=330; PX=1536; os.makedirs(M+'dentro/viz',exist_ok=True)
B_=dict(itav=(3.2,2.86,24),camp=(3.3,2.82,23),apoe=(12.2,3.05,19),hort=(0,2.8,18),boav=(0,2.8,22),dour=(0,2.72,4),davo=(0,2.72,4),rodo=(0,1,20))
DIR=dict(itav=(.98,.2),camp=(.45,.9),apoe=(-.35,.94),hort=(.78,.62),boav=(.93,.37),dour=(-.3,-.95),davo=(.6,-.8),rodo=(-.48,-.87))
RES=dict(itav='São 2 torres, com lazer na cobertura e lojas no térreo.',camp='São 3 torres, 607 apartamentos, todos com varanda e vaga.',apoe='É uma torre só, 76 apartamentos, 4 por andar.',hort='São 2 torres de 17 andares, com piscina e campo de futebol.',boav='São 2 torres, com piscina, campo de futebol e academia.',dour='São 336 apartamentos em 21 blocos.',davo='São 432 apartamentos em 27 blocos.',rodo='Ande pela praça, entre no saguão e desça de elevador até as 18 plataformas.')
b=gzip.decompress(open(C+'pred.bin','rb').read()); N=int(np.frombuffer(b,np.uint32,1)[0]); g=np.frombuffer(b,np.uint8,offset=4); o=[]
for r,tp in enumerate((np.int16,np.int16,np.uint16)): e=g[r*2*N:(r*2+1)*N].astype(int)|(g[(r*2+1)*N:(r*2+2)*N].astype(int)<<8); e=np.where(e&1,-((e+1)>>1),e>>1); o.append((np.cumsum(e)&65535).astype(np.uint16).astype(tp))
X,Z=o[0]/2,o[1]/2; W,LL,AA,HH=[g[(6+i)*N:(7+i)*N].astype(float) for i in range(4)]
def ruas():
    for r in cj['r']:
        p=[];x=z=0.
        for i in range(1,len(r)-1,2): x+=r[i]; z+=r[i+1]; p.append((x,z))
        yield r[0],p
RU=list(ruas()); cfg={}
for k,(base,h,n) in B_.items():
    j=cj['lz'][k]; a=math.radians(j['g']); ca,sa=math.cos(a),math.sin(a); ox,oz=j['o']; inv=lambda x,z:((x-ox)*ca+(z-oz)*sa,-(x-ox)*sa+(z-oz)*ca)
    T=Polygon(j['t']).buffer(0); cx,cy=T.centroid.coords[0]; q=lambda P:[((x-cx+R)*PX/2/R,(y-cy+R)*PX/2/R) for x,y in P]
    im=Image.new('RGB',(PX,PX),(150,140,118)); d=ImageDraw.Draw(im); rd=np.random.default_rng(5)
    for _ in range(900): x,y=rd.uniform(0,PX,2); r=rd.uniform(6,46); v=rd.integers(-9,9); d.ellipse((x-r,y-r,x+r,y+r),fill=(146+v,140+v,112+v))
    im=im.filter(ImageFilter.GaussianBlur(5)); d=ImageDraw.Draw(im); fe=M+f'lanc/{k}/ent.json'; ent=json.load(open(fe)) if os.path.exists(fe) else dict(m=[],i={}); PA='rodop' if k=='rodo' else k; L_=(9,11,13,19)
    for cor,ex in (((190,186,176),3.2),((92,90,92),0)):
        for c,P in RU:
            Q=[inv(*p) for p in P]
            if not any(abs(x-cx)<R+250 and abs(y-cy)<R+250 for x,y in Q): continue
            w=(L_[c]+ex)*PX/2/R; d.line(q(Q),fill=cor,width=max(1,round(w)),joint='curve')
        if not ex: continue
    for r,g_,b_,t,P in sorted(ent['m'],key=lambda v:v[3]):
        for i in range(0,len(P),6):
            if b_>r+.15 and max(abs(P[i]-P[i+2]),abs(P[i]-P[i+4]),abs(P[i+1]-P[i+3]),abs(P[i+1]-P[i+5]))>90: continue
            d.polygon(q([inv(ox+P[i+s]/10,oz+P[i+s+1]/10) for s in (0,2,4)]),fill=tuple(int(255*v*.92) for v in (r,g_,b_)))
    im.save(M+f'dentro/viz/{k}.webp',quality=78,method=6)
    bl=[]; m=(np.abs(X-ox)<R+200)&(np.abs(Z-oz)<R+200); TT=T.buffer(2)
    for i in np.where(m)[0]:
        x,y=inv(X[i],Z[i])
        if math.hypot(x-cx,y-cy)>R-6 or TT.contains(Point(x,y)): continue
        ang=math.radians(AA[i]*90/255-45)-a; bl+=[round(x*10),round(y*10),round(W[i]*5),round(LL[i]*5),round(ang*100),round(HH[i]*5)]
    ii={}
    for n_,L in ent['i'].items():
        o_=[]
        for p in L:
            x,y=inv(ox+p[0],oz+p[1]); o_.append([round(x,1),round(y,1),round(p[2]-a if n_!='arl' else p[2],2),p[3]])
        ii[n_]=o_
    json.dump(dict(c=[round(cx,1),round(cy,1)],R=R,b=bl,i=ii),open(M+f'dentro/viz/{k}.json','w'),separators=(',',':'))
    dx,dy=DIR[k]; u=(dx*ca+dy*sa,-dx*sa+dy*ca); ce=json.load(open(M+f'lanc/{PA}/cena.json')); alt=base+n*h; x0,y0,x1,y1=T.bounds; rr=math.hypot(x1-x0,y1-y0)/2
    d0=max(rr*1.9,alt*2.9,70) if n>4 else rr*.95+40; al=alt*.42; lg=np.array(ce['lg'] or [[cx,cy]]).mean(0)
    if k=='rodo':
        cfg[k]=dict(nome='Nova Rodoviária',sub='Av. Dr. José Bella Netto, Sorocaba',tp={},k='rodo',dir='../lanc/rodop/',publico=1,torres=[],base=0,h=5,pav=4,resumo=RES[k],inc='Desenho ilustrativo. A fachada segue o projeto que a Prefeitura divulgou. O interior não foi divulgado e é uma sugestão.',niveis=[['Embarque',-4.7,'E'],['Térreo',4.6,'T'],['1º andar',10.62,'1'],['Terraço',17.52,'2']],frente=[[-70,52,-135],[0,8,0]],vistas=dict(lazer=[[60,34,118],[4,-2,40]],cima=[[-20,190,-60],[0,0,5]])); print(k,'ok'); continue
    bb=open(M+f'lanc/{k}/torre.bin','rb').read(); nh=int.from_bytes(bb[:4],'little'); hd=json.loads(bb[4:4+nh]); of=4+nh; of+=(4-of%4)%4; pp=np.frombuffer(bb,np.int16,hd['nv']*3,of).reshape(-1,3)*hd['s']; mn,mx=pp.min(0),pp.max(0)
    def tapa(A):
        v=0
        for s_ in np.linspace(0,1,40):
            x,y,zz=lg[0]+math.cos(A)*50*s_,lg[1]+math.sin(A)*50*s_,34*s_
            for t in ce['t']:
                X_,Y_=x-t[0],y-t[1]; c_,z_=math.cos(t[2]),math.sin(t[2]); a_,e_=X_*c_+Y_*z_,-X_*z_+Y_*c_; v+=mn[0]-5<a_<mx[0]+5 and mn[2]-5<e_<mx[2]+5
        return v
    A0=math.atan2(u[1],u[0]); A=min((A0+i*math.pi/12*q_ for i in range(13) for q_ in (1,-1)),key=lambda A:tapa(A)*10+abs(A-A0)); v=(math.cos(A),math.sin(A))
    cfg[k]=dict(torres=['t%d'%(i+1) for i in range(ce['nt'])],base=base,h=h,pav=n,resumo=RES[k],frente=[[round(cx+u[0]*d0,1),round(max(alt*.62,26),1),round(cy+u[1]*d0,1)],[round(cx,1),round(al,1),round(cy,1)]],
      vistas=dict(lazer=[[round(lg[0]+v[0]*50,1),round((base if base>9 else 0)+34,1),round(lg[1]+v[1]*50,1)],[round(lg[0],1),base if base>9 else 1,round(lg[1],1)]],cima=[[round(cx+u[0]*20,1),round(max(rr*2.1,alt*2.1),1),round(cy+u[1]*20,1)],[round(cx,1),0,round(cy,1)]]))
    print(k,len(bl)//6,'casas',os.path.getsize(M+f'dentro/viz/{k}.webp')//1024,'KB',os.path.getsize(M+f'dentro/viz/{k}.json')//1024,'KB')
# ---- pagina
p=M+'dentro/index.html'; h=open(p).read(); i=h.index('{const L={')+9; J,f=json.JSONDecoder().raw_decode(h[i:])
for k in cfg: J.setdefault(k,{}).update(cfg[k]); k in('dour','davo') and J[k].update(escada=1)
h=h[:i]+json.dumps(J,ensure_ascii=False,separators=(',',':'))+h[i+f:]; h=h if 'jogo.js' in h else h.replace('<script src="dentro.js','<script src="jogo.js?v=2"></script><script src="dentro.js'); h=re.sub(r'dentro\.js\?v=\d+','dentro.js?v=5',h).replace('" por dentro, em 3D"','" em 3D"').replace('Abrindo o apartamento','Montando o prédio').replace('Planta em 3D. Arraste para girar.','Prédio em 3D. Arraste para girar.'); open(p,'w').write(h)
s=open(M+'creta/predio.js').read()
def tr(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
tr("V='?v=2'","V='?v=5',LC=self.PREDIO.dir||'../lanc/'+self.PREDIO.k+'/',gl=(a,b,u)=>a+(b-a)*Math.max(0,Math.min(1,u)),gh=self.PREDIO.publico?(x,z)=>Math.abs(x)<57.6&&z>-38.4&&z<78?-9:z<-58?gl(4.5,9,(-58-z)/60):z<-38?4.5:z<80?gl(4.5,-5,(z+38)/118):gl(-5,-9.4,(z-80)/60):()=>0")
i=s.index("  const [ce,to,la,ll,cl,ch,...tt]"); j=s.index("  const NB='float ne"); s=s[:i]+"""  const td=u=>new Promise((o,e)=>tl.load(u+V,t=>{t.anisotropy=ren.capabilities.getMaxAnisotropy();o(t);},0,e)), jz=u=>fetch(u+V).then(r=>{if(!r.ok)throw u;return r.json();});
  const [ce,to,la,ll,ch,vz,vt,...tt]=await Promise.all([jt(jz(LC+'cena.json')),jt(PR.publico?Promise.resolve(null):bin(LC+'torre.bin')),jt(bin(LC+'lazer.bin')),jt(tex(LC+'lazer.webp')),jt(td(LC+'chao.webp')),jz('viz/'+PR.k+'.json'),td('viz/'+PR.k+'.webp'),...N1.map(n=>jt(tex(LC+n+'.webp')))]); CE=ce;
"""+s[j:]
i=s.index("  // chao\n"); j=s.index("  real=to;"); s=s[:i]+"""  // chao: ruas em volta e o terreno por cima
  const sh=(vs,fs,u)=>{const m=new THREE.ShaderMaterial({uniforms:Object.assign({noite:ZM.U.noite,olho:{value:new V3()}},u),vertexShader:vs,fragmentShader:'precision highp float;uniform vec3 olho;varying vec3 vW;'+ZM.RU+fs}); mats.push(m); return m;};
  const vc=vz.c,R=vz.R,mv=sh('varying vec3 vW;varying vec2 u;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}'.replace('varying vec2 u;',''),`uniform sampler2D m;void main(){vec2 q=(vW.xz-vec2(${vc[0].toFixed(1)},${vc[1].toFixed(1)}))/${(R*2).toFixed(1)}+.5;vec2 e=abs(q-.5);vec3 c=mix(texture2D(m,vec2(q.x,1.-q.y)).rgb,vec3(.56,.54,.45)*(.9+.2*fb(vW.xz*.03)),smoothstep(.44,.5,max(e.x,e.y)));c*=mix(vec3(1.06,1.,.92),vec3(.10,.11,.16),noite);gl_FragColor=vec4(c,1.);${NB}}`,{m:{value:vt}}),molda=g=>{const a=g.attributes.position;for(let i=0;i<a.count;i++)a.setY(i,gh(a.getX(i),a.getZ(i)));return g;},pg=new THREE.Mesh(new THREE.PlaneGeometry(2400,2400).rotateX(-Math.PI/2),mv); pg.position.y=PR.publico?-10:-.22; fora.add(pg); if(PR.publico){const g=new THREE.Mesh(molda(new THREE.PlaneGeometry(R*2,R*2,264,264).rotateX(-Math.PI/2).translate(vc[0],0,vc[1])),mv);g.position.y=-.22;fora.add(g);}
  const T=ce.tx,cm=sh('varying vec3 vW;varying vec2 u;void main(){u=uv;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',`uniform sampler2D m,mN;varying vec2 u;void main(){vec4 c=texture2D(m,u);if(noite>0.)c.rgb=mix(c.rgb,texture2D(mN,u).rgb*1.12,noite);gl_FragColor=c;${NB}}`,{m:{value:ch},mN:{value:ch}}); cm.transparent=true; NT.c=cm; { const g=new THREE.PlaneGeometry(T[2]-T[0],T[3]-T[1],PR.publico?226:1,PR.publico?396:1).rotateX(-Math.PI/2).translate((T[0]+T[2])/2,0,(T[1]+T[3])/2),q=new THREE.Mesh(PR.publico?molda(g):g,cm); q.position.y=-.02; q.renderOrder=1; fora.add(q); }
  // casas da vizinhanca: caixa com janela desenhada e telhado de quatro aguas
  { const b=vz.b,n=b.length/6,vs='attribute vec3 kc;varying vec3 vW,vN,vK,vQ;void main(){vK=kc;vec4 w=instanceMatrix*vec4(position,1.);vec3 s=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));vQ=position*s;vN=normalize(mat3(instanceMatrix)*(normal/(s*s)));w=modelMatrix*w;vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
      luzV='float d=max(dot(N,normalize(vec3(-.72,.52,.46))),0.);vec3 l=mix(vec3(.56,.60,.68)+vec3(.62,.52,.38)*d,vec3(.12,.13,.19),noite);',
      mp=sh(vs,`varying vec3 vN,vK,vQ;void main(){vec3 N=normalize(vN),c=vK;${luzV}c*=l*(.74+.26*smoothstep(0.,2.6,vQ.y));if(abs(N.y)<.5){float x=abs(vQ.x)>abs(vQ.z)?vQ.z:vQ.x;vec2 g=vec2(x/2.7,vQ.y/2.9),f=abs(fract(g)-.5);float j=step(f.x,.20)*step(f.y,.19)*(1.-smoothstep(150.,420.,distance(olho,vW)));float e=h1(floor(g)+floor(vW.xz*.02));c=mix(c,mix(vec3(.20,.25,.31),e>.62?vec3(1.,.78,.46):vec3(.05,.06,.09),noite),j*.85);}gl_FragColor=vec4(c,1.);${NB}}`,{}),
      mr=sh(vs,`varying vec3 vN,vK,vQ;void main(){vec3 N=normalize(vN),c=vK;${luzV}c*=l*(.88+.2*ns(vQ.xz*2.5));gl_FragColor=vec4(c,1.);${NB}}`,{}),gp=new THREE.BoxGeometry(1,1,1).translate(0,.5,0),gt=new THREE.ConeGeometry(.7071,1,4,1).rotateY(Math.PI/4).translate(0,.5,0).toNonIndexed(); gt.computeVertexNormals();
    const A=new THREE.InstancedMesh(gp,mp,n),B=new THREE.InstancedMesh(gt,mr,n),ka=new Float32Array(n*3),kb=new Float32Array(n*3),Q=new THREE.Quaternion(),Y=new V3(0,1,0),m=new THREE.Matrix4(),W=[[.93,.90,.84],[.88,.82,.72],[.95,.93,.90],[.84,.78,.70],[.80,.82,.82],[.92,.84,.74]]; let q=0;
    for(let i=0;i<n;i++){ const x=b[i*6]/10,z=b[i*6+1]/10,w=b[i*6+2]/10,l=b[i*6+3]/10,h=Math.max(2.8,b[i*6+5]/10),k=W[(i*7)%6]; Q.setFromAxisAngle(Y,-b[i*6+4]/100); A.setMatrixAt(i,m.compose(new V3(x,gh(x,z)-.3,z),Q,new V3(w,h+.3,l))); ka.set(k,i*3); if(h<11&&w*l<320){ const t=.9+.2*((i*13%10)/10); kb.set([.74*t,.42*t,.28*t],q*3); B.setMatrixAt(q++,m.compose(new V3(x,gh(x,z)+h,z),Q,new V3(w+.7,Math.min(w,l)*.24,l+.7))); } }
    B.count=q; gp.setAttribute('kc',new THREE.InstancedBufferAttribute(ka,3)); gt.setAttribute('kc',new THREE.InstancedBufferAttribute(kb,3)); A.frustumCulled=B.frustumCulled=false; fora.add(A,B); }
  for(const n in vz.i) ce.i[n]=(ce.i[n]||[]).concat(cel?vz.i[n].filter((_,i)=>i%3<2):vz.i[n]);
"""+s[j:]
tr("NT.T[i]=M(tt[i],to,false,{neb:NB})","(NT.T[t[3]]=NT.T[t[3]]||M(tt[t[3]],to,false,{neb:NB}))")
tr("const h=await bin('m_'+q+'.bin')","const kk=q==='poste'?'kp':q,h=await bin((kk==='arl'||kk==='kp'?'../lanc/':'../creta/')+'m_'+kk+'.bin')")
tr("new V3(p[0],0,p[1])","new V3(p[0],p[4]||gh(p[0],p[1]),p[1])")
# andar escolhido: acende o andar inteiro, sem chutar o final do apartamento
i=s.index("const marca=(t,k,u)=>"); j=s.index("// ---- interior"); s=s[:i]+"let bt=null; const marca=(t,k)=>{ if(!bt){const g=new THREE.Box3(),v=new V3();for(let i=0;i<real.nv;i++){v.set(real.p[i*3],real.p[i*3+1],real.p[i*3+2]).multiplyScalar(real.s);g.expandByPoint(v);}bt=g;} if(cx.parent)cx.parent.remove(cx); torres[t].add(cx); cx.scale.set(bt.max.x-bt.min.x+.5,PR.h-.1,bt.max.z-bt.min.z+.5); cx.position.set((bt.max.x+bt.min.x)/2,PR.base+k*PR.h+PR.h/2,(bt.max.z+bt.min.z)/2); cx.visible=true; };\n"+s[j:]
tr("opacity:.55","opacity:.38")
i=s.index("const k=Math.floor(m.p.y/2.86)"); j=s.index("addEventListener('keydown'"); s=s[:i]+"const k=Math.floor((m.p.y-PR.base)/PR.h);if(k<0||k>=PR.pav)return; ap={t:m.i,k}; marca(m.i,k); painel(); });\n"+s[j:]
i=s.index("const zap=()=>"); j=s.index("let sala=0;"); s=s[:i]+r"""const zap=()=>`<a class="ch f" target="_blank" rel="noopener" href="https://wa.me/${WPP}?text=${encodeURIComponent('Oi, Jackson! Estou vendo o '+PR.nome+' em 3D'+(tipo?', a planta de '+TP[tipo].m+' m²':'')+(ap&&nA()?', '+nA():'')+', e quero saber mais.')}">Falar com o Jackson</a>`,AV='<p id="av">'+(PR.publico?'':'Imagens ilustrativas, móveis não inclusos. Vale o memorial descritivo e o contrato. ')+PR.inc+'</p>';
const nA=()=>!ap?'':(ap.k||PR.base>9?ap.k+(PR.base>9?1:0)+'º andar':'térreo')+(torres.length>1?(torres.length>4?', bloco ':', torre ')+(ap.t+1):'');
const tipos=()=>'<div class="lin" role="group" aria-label="Plantas">'+Object.entries(TP).map(([k,t])=>`<button class="tp" data-t="${k}" aria-pressed="${tipo===k}"><b>${t.m} m²</b><small>${t.c}</small></button>`).join('')+'</div>';
const painel=()=>{ const P=$('pe'),t=TP[tipo]; let h='';
  if(modo==='fora') h=ap?`<h2>${nA().replace(/^t/,'T')}</h2><p>Escolha a planta e entre nela. As plantas e a posição de cada uma no andar eu confirmo com você.</p>`+tipos()+`<div class="lin"><button class="ch" data-s="-1">Andar de baixo</button><button class="ch" data-s="1">Andar de cima</button><button class="ch" data-x="1">Ver o prédio todo</button>${zap()}</div>`+AV:`<h2>${PR.publico?PR.nome:'Escolha uma planta e entre nela'}</h2><p>${PR.publico?'':'Ou toque num andar do prédio. '}${PR.resumo}</p>`+(PR.publico?'':tipos())+`<div class="lin"><button class="ch f" data-j="1">Andar como num jogo</button>${zap().replace('ch f','ch')}<button class="ch" data-n="1" aria-pressed="${!!NT.a}">${NT.a?'Ver de dia':'Ver de noite'}</button><button class="ch" data-c="lazer">${PR.publico?'Plataformas':'Lazer'}</button><button class="ch" data-c="cima">Do alto</button><a class="ch" href="../cidade/${PR.publico?'':'?l='+PR.k}">Ver no mapa</a></div>`+AV;
  else { const g=ent,r=g?g.h.nav.r:[];
    if(modo==='planta') h=`<h2>${t.m} m²</h2><p>${t.q}. ${t.f}.</p>`+tipos()+`<div class="lin"><button class="ch f" data-a="1">Andar por dentro</button><button class="ch" data-o="1">Ver o prédio</button>${zap().replace('ch f','ch')}</div>`+AV;
    else h=`<p style="margin:0">${t.m} m². Escolha o cômodo ou toque no chão para andar.</p><div class="lin">${r.map((q,i)=>`<button class="ch" data-r="${i}" aria-pressed="${sala===i}">${q[0]}</button>`).join('')}</div><div class="lin"><button class="ch" data-v="1">Ver a planta de cima</button>${zap()}</div>`; }
  P.innerHTML=h; $('volta').hidden=modo==='fora'&&!ap; $('sub').textContent=modo==='fora'?PR.sub:t.m+' m²'+(modo==='andar'?', por dentro':''); const s=P.querySelector('[aria-pressed=true]'); s&&s.scrollIntoView({block:'nearest',inline:'center'}); off(); };
"""+s[j:]
tr("[...N1,'lazer','chao_luz'].map(n=>tex(n+'n.webp'))","[...[...N1,'lazer'].map(n=>tex(LC+n+'n.webp')),new Promise((o,e)=>tl.load(LC+'chaon.webp'+V,o,0,e))]")
tr("NT.c.uniforms.luzN.value","NT.c.uniforms.mN.value"); tr("if(d.n){anoitece();}","if(d.n){anoitece();} else if(d.o){sai();vistaF();} else if(d.s){ap.k=Math.max(0,Math.min(PR.pav-1,ap.k+ +d.s));marca(ap.t,ap.k);painel();}")
tr("cam.position.set(-150,46,190);","{const f=PR.frente;cam.position.set(f[1][0]+(f[0][0]-f[1][0])*1.7-40,f[0][1]*1.5,f[1][2]+(f[0][2]-f[1][2])*1.7+40);}")
tr("sai(); {const f=PR.frente","const casas_=poe=>{const b=self.VZ_.b;for(let i=0;i<b.length;i+=6){const x=b[i]/10,z=b[i+1]/10,w=b[i+2]/20,l=b[i+3]/20,a=b[i+4]/100,c=Math.cos(a),s=Math.sin(a),y=gh(x,z),q=[[-w,-l],[w,-l],[w,l],[-w,l]].map(([u,v])=>[x+u*c-v*s,z+u*s+v*c]);for(let k=0;k<4;k++){const A=q[k],B=q[(k+1)%4];poe([A[0],y-1,A[1]],[B[0],y-1,B[1]],[B[0],y+4,B[1]]);poe([A[0],y-1,A[1]],[B[0],y+4,B[1]],[A[0],y+4,A[1]]);}}};\nsai(); {const f=PR.frente")
tr("if(modo==='andar'&&ent)poeAndar(dt);","if(self.zf&&zf.jogo)zf.jogo(dt); else if(modo==='andar'&&ent)poeAndar(dt);")
tr("if(new URLSearchParams(location.search).get('n'))anoitece(); self.zf={","if(new URLSearchParams(location.search).get('n'))anoitece(); self.zf={PR,TP,cena,fora,dentro,torres,real,la:self.LA_,gh,casas:casas_,calmo,aviso,vistaF,wpp:k=>`https://wa.me/${WPP}?text=${encodeURIComponent('Oi, Jackson! Andei pelo '+PR.nome+' em 3D'+(k?' e entrei no de '+TP[k].m+' m²':'')+'. Quero saber mais.')}`,")
tr("CE=ce;","CE=ce; self.VZ_=vz; self.LA_=la;")
tr("ZM.U.noite.value=modo==='fora'?(NT.v<.004?0:NT.v):0;","ZM.U.noite.value=modo==='fora'||PR.publico?(NT.v<.004?0:NT.v):0;")
tr("if(d.n){anoitece();}","if(d.n){anoitece();} else if(d.j){zf.liga();}")
s=s.rstrip(); assert s.endswith('})();'); s=s[:-5]+"self.JOGO&&JOGO(self.zf);\n})();\n"
tr("(NT.T[t[3]]=NT.T[t[3]]||M(tt[t[3]],to,false,{neb:NB}))","(NT.T[t[3]]=NT.T[t[3]]||(m=>{m.defines.ANDAR=PR.h.toFixed(3);m.defines.BASE=PR.base.toFixed(3);return m;})(M(tt[t[3]],to,false,{neb:NB})))")
tr("NT.l=M(ll,la,false,{neb:NB})","NT.l=(m=>{if(PR.publico)m.defines.MINL='.24';return m;})(M(ll,la,false,{neb:NB}))")
tr("ctl.maxDistance=330","ctl.maxDistance=520")
tr("modo='andar';modoI();vaiR(0,true);","modo='andar';modoI();vaiR(Math.max(0,ent.h.nav.r.findIndex(r=>/^Sala|^Living|^Estar/.test(r[0]))),true);")
tr("const ceu=new THREE.Mesh","const ceu=PR.ceu=new THREE.Mesh"); tr("ceu(vec3(n.x,max(n.y,.001),n.z))*1.05","ceu(vec3(n.x,max(n.y,.001),n.z))*1.05"); tr("rot(); ren.render(cena,cam);","PR.ceu&&PR.ceu.position.copy(cam.position); rot(); ren.render(cena,cam);")
open(M+'dentro/dentro.js','w').write(s)
