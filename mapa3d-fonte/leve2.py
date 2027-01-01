# cidade leve: celulas menores com esfera justa, casa de longe com 19 pontos (era 42) e, ao rarear, ficam primeiro as maiores. Roda depois do lanc3d.py/entorno200.py
import re
C='../mapa3d/cidade/'; s=open(C+'cidade.js').read()
def t_(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
if 'LONGE' not in s:
    # malha de perto com indice (30 pontos) e malha de longe: telhado e so as 2 paredes viradas para a camera
    a=s.index("const bx=new THREE.BufferGeometry(); {"); b=s.index("const mP=new THREE.ShaderMaterial({",a)
    s=s[:a]+r"""const cxa=longe=>{ const G=new THREE.BufferGeometry(), P=[],Nn=[],F=[],I=[], f_=(L,n,f)=>{ const o=P.length/3; for(const v of L){ P.push(...v); Nn.push(...n); F.push(f); } I.push(o,o+1,o+2); if(L.length>3) I.push(o,o+2,o+3); }, h=.5;
    f_([[-h,0,h],[h,0,h],[h,1,h],[-h,1,h]],[0,0,1],0); f_([[h,0,h],[h,0,-h],[h,1,-h],[h,1,h]],[1,0,0],0); f_([[h,1,h],[h,1,-h],[h,2,0]],[1,0,0],1);
    if(!longe){ f_([[h,0,-h],[-h,0,-h],[-h,1,-h],[h,1,-h]],[0,0,-1],0); f_([[-h,0,-h],[-h,0,h],[-h,1,h],[-h,1,-h]],[-1,0,0],0); f_([[-h,1,-h],[-h,1,h],[-h,2,0]],[-1,0,0],1); }
    f_([[-h,1,h],[h,1,h],[h,2,0],[-h,2,0]],[0,.86,.5],1); f_([[h,1,-h],[-h,1,-h],[-h,2,0],[h,2,0]],[0,.86,-.5],1);
    G.setAttribute('position',new THREE.Float32BufferAttribute(P,3)); G.setAttribute('normal',new THREE.Float32BufferAttribute(Nn,3)); G.setAttribute('aF',new THREE.Float32BufferAttribute(F,1)); G.setIndex(I); return G; }, bx=cxa(0), bl=cxa(1);
  """+s[b:]
    a=s.index("const mP=new THREE.ShaderMaterial({"); b=s.index("});",s.index("fragmentShader:`",a)); 
    bloco=s[a:b+3]; assert bloco.count('`')==4,bloco.count('`')
    s=s[:a]+bloco.replace("const mP=new THREE.ShaderMaterial({","const mPo={",1)[:-3]+"}, mP=new THREE.ShaderMaterial(mPo), mL=new THREE.ShaderMaterial({...mPo,defines:{LONGE:1}});"+s[b+3:]
    t_("vec3 position=vec3(mix(p0.xz,vec2(p0.z,-p0.x),gi),py).xzy,","""
#ifdef LONGE
      if(normal.y<.5){ vec2 n_=mix(n0.xz,vec2(n0.z,-n0.x),gi); n_=vec2(n_.x*c-n_.y*s,n_.x*s+n_.y*c); if(dot(n_,cameraPosition.xz-aP*.5)<0.){ p0.xz=-p0.xz; n0.xz=-n0.xz; } }
#endif
      vec3 position=vec3(mix(p0.xz,vec2(p0.z,-p0.x),gi),py).xzy,""")
    a=s.index("const CE=[]; { let i=0; const ch=k=>"); b=s.index("// bairro que flutua",a)
    s=s[:a]+r"""const CE=[], QCE=cel?1000:750; { const J=new Map(); for(let k=0;k<N;k++){ const c=Math.floor(PZ[k]/(QCE*2))*1000+Math.floor(PX[k]/(QCE*2)); let L=J.get(c); if(!L) J.set(c,L=[]); L.push(k); }
    for(const L of J.values()){ L.sort((a,b)=>PW[b]*PL[b]*(PH[b]+12)-PW[a]*PL[a]*(PH[a]+12)); const n=L.length, sd=new Uint8Array(n*2), p=new Int16Array(n*2), s=new Uint8Array(n*4), b=new Uint16Array(n), hh=new Float32Array(n); let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9,y0=1e9,y1=-1e9;
      for(let q=0;q<n;q++){ const o=L[q], X=PX[o]/2, Z=PZ[o]/2, y=H(X,Z); p[q*2]=PX[o]; p[q*2+1]=PZ[o]; s[q*4]=PW[o]; s[q*4+1]=PL[o]; s[q*4+2]=PA[o]; s[q*4+3]=PH[o]; sd[q*2]=PS[o]; sd[q*2+1]=zoG(X,Z); b[q]=PB[o]; hh[q]=y; x0=Math.min(x0,X); x1=Math.max(x1,X); z0=Math.min(z0,Z); z1=Math.max(z1,Z); y0=Math.min(y0,y); y1=Math.max(y1,y+PH[o]/2); }
      const x=(x0+x1)/2, z=(z0+z1)/2, at={aP:[p,2],aS:[s,4],aB:[b,1],aH:[hh,1],aC:[sd,2]}, r=Math.hypot(x1-x0,z1-z0,y1-y0)/2+95; for(const k in at) at[k]=new THREE.InstancedBufferAttribute(at[k][0],at[k][1]);
      const faz=(g,m)=>{ const G=new THREE.InstancedBufferGeometry(); G.setIndex(g.index); for(const k of ['position','normal','aF']) G.setAttribute(k,g.attributes[k]); for(const k in at) G.setAttribute(k,at[k]); G.boundingSphere=new THREE.Sphere(new V3(x,(y0+y1)/2,z),r); G.instanceCount=n; const o=new THREE.Mesh(G,m); cena.add(o); return o; };
      CE.push({m:faz(bx,mP),l:faz(bl,mL),n,x,z,r,R:r}); } }
  const PERTO=cel?520:1000, nivel=()=>{ if(SO) SO(ctl.target.x,ctl.target.z,cam.position.distanceTo(ctl.target)); const al=sel?sel.alt:0; for(const e of CE){ const d=Math.hypot(cam.position.x-e.x,cam.position.y,cam.position.z-e.z), f=cl((cel?3600:7000)/d,.0,1), pt=d-e.R<PERTO, c=Math.max(1,Math.round(e.n*(f>=1?1:Math.max(cel?.10:.20,f*f)))); e.m.visible=pt; e.l.visible=!pt; e.m.geometry.instanceCount=e.l.geometry.instanceCount=c; if(e.al!==al){ e.al=al; e.m.geometry.boundingSphere.radius=e.l.geometry.boundingSphere.radius=e.R+al*1.1; } } };
  """+s[b:]
# abertura no celular: satelite e relevo em 1/4 dos pedacos (de perto a foto nitida vem sozinha) e mascaras menores
if 'ZS=cel?12:14' not in s:
    t_("ZS=cel?13:14","ZS=cel?12:14"); t_("const Z=12,N=2**Z,rad","const Z=cel?11:12,N=2**Z,rad"); t_("const GN=2048, GM=S/GN","const GN=cel?1024:2048, GM=S/GN")
    t_("k<(cel?de?2:1:de?4:2)","k<(cel?de?6:3:de?4:2)")
open(C+'cidade.js','w').write(s)
h=open(C+'index.html').read(); h=re.sub(r'(cidade\.js\?v=)\d+',r'\g<1>53',h); open(C+'index.html','w').write(h)
