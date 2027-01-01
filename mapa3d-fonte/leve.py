# abertura mais rapida: tudo baixa ao mesmo tempo, predios em arquivo enxuto, foto mais leve no celular. Sai o Tempo (previsao). Roda depois do temas.py
import re,json,base64,gzip,os,numpy as np
d_='/home/claude/s3d/cid/'; s=open(d_+'cidade.js').read(); h=open(d_+'index.html').read()
def tj(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# 1) sai o Tempo
h,n=re.subn(r'<button id="tempo">.*?</button>\s*','',h,flags=re.S); assert n==1
i=s.index("  const tempo=async()=>{"); j=s.index("$('tp').onclick=",i); j=s.index("\n",j); s=s[:i]+s[j+1:]
tj("}catch(_){} tempo(); document","}catch(_){} document")
# 2) predios: mesma lista, em ordem de vizinhanca e so com as diferencas
P=d_+'pred.json'; A=d_+'pred.bin'
if not os.path.exists(A) or os.path.getmtime(A)<os.path.getmtime(P):
    q=json.load(open(P)); N=q['n']; b=base64.b64decode(q['d']); f=np.frombuffer; X=f(b,np.int16,N,0); Z=f(b,np.int16,N,N*2); C=[f(b,np.uint8,N,N*k) for k in (4,5,6,7)]; B=f(b,np.uint16,N,N*8)
    ch=np.floor(Z/3000).astype(int)*100+np.floor(X/3000).astype(int); x=(X.astype(np.int64)+32768)>>2; y=(Z.astype(np.int64)+32768)>>2; d=np.zeros_like(x); k=1<<13
    while k:
        rx=((x&k)>0).astype(int); ry=((y&k)>0).astype(int); d+=k*k*((3*rx)^ry); v=ry==0; m=v&(rx==1); x=np.where(m,16383-x,x); y=np.where(m,16383-y,y); x,y=np.where(v,y,x),np.where(v,x,y); k>>=1
    o=np.lexsort((d,ch)); t=np.uint32(N).tobytes()
    for v in (X,Z,B):
        e=np.diff(v[o].astype(np.int64),prepend=0); e=((e+32768)&65535)-32768; e=np.where(e>=0,2*e,-2*e-1).astype(np.uint16); t+=(e&255).astype(np.uint8).tobytes()+(e>>8).astype(np.uint8).tobytes()
    for c in C: t+=c[o].tobytes()
    # confere a volta
    g=f(t,np.uint8,offset=4); w=[]
    for r,v in enumerate((X,Z,B)):
        e=g[r*2*N:(r*2+1)*N].astype(int)|(g[(r*2+1)*N:(r*2+2)*N].astype(int)<<8); e=np.where(e&1,-((e+1)>>1),e>>1); u=np.cumsum(e); assert ((u-v[o].astype(np.int64))&65535==0).all(),r
    open(A,'wb').write(gzip.compress(t,9)); print('pred.bin',os.path.getsize(A))
i=s.index("if(ren) (async()=>{ let D,PR;"); j=s.index("const abre=(a,i)=>",i)
s=s[:i]+r"""const S_=32000, O_=[-15000,-18500], ZS=cel?13:14, RN_=cel?256:512; let tot=0, bx_=0;
const ladrilhos=(S,O,Z)=>{ const n=2**Z,rad=Math.PI/180,KX=111320*Math.cos(-23.4925*rad)*1.0012, X=x=>((x/KX-47.445)+180)/360*n, Y=z=>{ const a=(-23.4925-z/110750)*rad; return (1-Math.log(Math.tan(a)+1/Math.cos(a))/Math.PI)/2*n; }, L=[]; for(let i=Math.floor(X(O[0]));i<=X(O[0]+S);i++) for(let j=Math.floor(Y(O[1]));j<=Y(O[1]+S);j++) L.push([i,j]); return L; };
if(ren) (async()=>{ let D,PR; const anda=()=>{ $('cp').style.width=cl(4+84*bx_/2.9e6,4,88)+'%'; }, baixa=async u=>{ const r=await fetch(u); if(!r.ok) throw 0; const rd=r.body.getReader(), ps=[]; for(;;){ const {done,value}=await rd.read(); if(done) break; ps.push(value); bx_+=value.length; anda(); } return new Blob(ps); };
  const pred=async()=>{ if(!self.DecompressionStream) return JSON.parse(await (await baixa('pred.json?v=1')).text()); const b=await new Response((await baixa('pred.bin?v=1')).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), N=new Uint32Array(b,0,1)[0], u=new Uint8Array(b,4), o=new ArrayBuffer(N*11), f=(T,p,r)=>{ const a=new T(o,p,N), q=r*2*N; let v=0; for(let i=0;i<N;i++){ const e=u[q+i]|u[q+N+i]<<8; v+=e&1?-(e+1>>1):e>>1; a[i]=v; } }; f(Int16Array,0,0); f(Int16Array,N*2,1); f(Uint16Array,N*8,2); new Uint8Array(o,N*4,N*4).set(u.subarray(N*6,N*10)); const s=new Uint8Array(o,N*10,N); for(let i=0;i<N;i++) s[i]=Math.imul(i+1,2654435761)>>>21; return {n:N,o}; };
  const RL=relevo(S_,O_,RN_).catch(()=>null), TX=cel?2048:4096, c=document.createElement('canvas'); c.width=c.height=TX; const g=c.getContext('2d',{willReadFrequently:true}); g.scale(TX/S_,TX/S_); g.translate(-O_[0],-O_[1]); g.fillStyle='#93a274'; g.fillRect(O_[0],O_[1],S_,S_); const FT=satelite(g,S_,O_).catch(()=>false);
  try{ [D,PR]=await Promise.all([baixa('cidade.json?v=1').then(b=>b.text()).then(JSON.parse),pred()]); }catch(e){ console.error(e); return falha('A cidade não baixou. Confira a internet e abra de novo.'); }
  $('ct').textContent='Montando os bairros'; await new Promise(r=>setTimeout(r,30)); try{ await monta(D,PR,RL,FT,c,g,TX); }catch(e){ console.error(e); falha('Não consegui montar a cidade neste aparelho.'); } })();
"""+s[j:]
tj("const Z=14,n=2**Z,rad=Math.PI/180,LA0","const Z=ZS,n=2**Z,rad=Math.PI/180,LA0")
tj("async function monta(D,PR){","async function monta(D,PR,RL,FT,c,g,TX){")
tj("$('ct').textContent='Medindo as subidas e descidas'; let HG=await relevo(S,O,RN)","let HG=await RL")
tj("const TX=cel?2048:4096, c=document.createElement('canvas'); c.width=c.height=TX; const g=c.getContext('2d',{willReadFrequently:true}); g.scale(TX/S,TX/S); g.translate(-O[0],-O[1]); const cam_=","const cam_=")
tj("g.fillStyle='#93a274'; g.fillRect(O[0],O[1],S,S); const foto=await satelite(g,S,O);","const foto=await FT;")
tj("const buf=Uint8Array.from(atob(PR.d),q=>q.charCodeAt(0)).buffer,","const buf=PR.o||Uint8Array.from(atob(PR.d),q=>q.charCodeAt(0)).buffer,")
# o navegador ja abre as conexoes e pede os dados enquanto le a pagina
h=h.replace('</head>','<link rel="preconnect" href="https://ibasemaps-api.arcgis.com" crossorigin><link rel="preconnect" href="https://s3.amazonaws.com" crossorigin><link rel="preload" as="fetch" crossorigin href="cidade.json?v=1"><link rel="preload" as="fetch" crossorigin href="pred.bin?v=1"></head>',1); assert 'pred.bin?v=1' in h
# etiquetas desviam do painel de rotas
tj("const poeRot=()=>{ const oc=[], W=innerWidth","const poeRot=()=>{ const rts=$('rt').hidden?[]:[$('rin'),$('rout'),$('rt')].map(e=>e.getBoundingClientRect()).filter(r=>r.width); const oc=[], W=innerWidth")
tj("bl=[tp,cd,lg,dc,gr.width?gr:null,vb.width?vb:null].filter(Boolean)","bl=[tp,cd,lg,dc,gr.width?gr:null,vb.width?vb:null,...rts].filter(Boolean)")
open(d_+'cidade.js','w').write(s); open(d_+'index.html','w').write(h)
