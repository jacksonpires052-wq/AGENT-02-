# v60: vidro escuro por fora na rodoviaria, chao mais claro, sem construcao na frente do Mirage, qualidade que se ajusta sozinha.
import json,math,re
M='../mapa3d/'
def ed(f,P):
    s=open(M+f).read()
    for a,b in P: assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(M+f,'w').write(s)
# 1) vidro: por fora reflete o ceu e escurece, por dentro continua limpo
ed('creta/planta.js',[("uniforms:{noite:U.noite,olho:{value:new THREE.Vector3()}}","uniforms:{noite:U.noite,den:{value:1},olho:{value:new THREE.Vector3()}}"),
 ("uniform vec3 olho;varying vec3 vW,vN;${RU}void main(){vec3 v=normalize(olho-vW),n=normalize(vN);float f=pow(1.-abs(dot(v,n)),3.);","uniform vec3 olho;uniform float den;varying vec3 vW,vN;${RU}void main(){vec3 v=normalize(olho-vW),n=normalize(vN);float f=pow(1.-abs(dot(v,n)),3.);"),
 (".13+.5*f+.03*s);}`});",".13+.5*f+.03*s);if(den<.99){vec3 q=reflect(-v,n);float nu=smoothstep(.45,.75,fb(q.xz/max(abs(q.y)+.25,.25)*1.6));vec3 k=mix(vec3(.30,.27,.22),mix(mix(vec3(.93,.84,.70),vec3(.42,.56,.74),smoothstep(0.,.55,q.y)),vec3(1.,.97,.92),nu*.5),smoothstep(-.06,.10,q.y));vec3 g=mix(vec3(.060,.062,.066),k,.24+.62*f);g=mix(g,vec3(.95,.66,.34)*.55,noite*.75);gl_FragColor=mix(vec4(g,mix(.86,.45,noite)),gl_FragColor,den);}}`});")])
# 2) chao em volta mais claro e mais verde; quadro com ajuste de qualidade
AJ="if(t-AQ.t>700){const f=(t-AQ.t)/Math.max(1,AQ.n);AQ.t=t;AQ.n=0;if(!document.hidden){if(f>27&&AQ.p>AQ.m){AQ.p=Math.max(AQ.m,AQ.p*(f>45?.72:.86));AQ.r=1;}else if(f<17.6&&AQ.p<AQ.M&&!AQ.d){AQ.p=Math.min(AQ.M,AQ.p*1.08);AQ.r=1;}if(f>27)AQ.d=1;if(f>40&&AQ.p<=AQ.m)fora.traverse(o=>{if(o.userData.leve)o.visible=false;});}} AQ.n++; if(AQ.r&&!voo){AQ.r=0;ren.setPixelRatio(AQ.p);off();} "
for f in ('dentro/dentro.js','creta/predio.js','zafira/predio.js'):
    s=open(M+f).read(); a="ren.setPixelRatio(Math.min(devicePixelRatio,cel?1.75:2));"; assert s.count(a)==1
    s=s.replace(a,"const AQ={M:Math.min(devicePixelRatio,cel?1.5:2),m:cel?.75:.8,p:Math.min(devicePixelRatio,cel?1.2:1.75),t:0,n:0,r:0}; ren.setPixelRatio(AQ.p);")
    a="const quadro=t=>{ "; assert s.count(a)==1; s=s.replace(a,a+AJ)
    a="if(!mato)fora.add(ARVORE.soltas(T,o));"; assert s.count(a)==1; s=s.replace(a,"if(!mato){const fs=ARVORE.soltas(T,o);fs.userData.leve=1;fora.add(fs);}")
    s=s.replace("n:mato?(pq?16:30):L.length>200?(pq?46:84):(pq?84:170)","n:mato?(pq?9:30):L.length>200?(pq?22:84):(pq?44:170)").replace("max:pq?600:1800","max:pq?260:1800")
    if f[0]=='d':
        a="vec3(.56,.54,.45)*(.9+.2*fb(vW.xz*.03)),smoothstep(.44,.5,max(e.x,e.y)));"; assert s.count(a)==1
        s=s.replace(a,"vec3(.53,.60,.36)*(.9+.2*fb(vW.xz*.03)),smoothstep(.44,.5,max(e.x,e.y)));{float l=dot(c,vec3(.33)),sa=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b));c=mix(c*1.22+.045,vec3(.55,.62,.37)*(.72+l*.55)*(.9+.2*fb(vW.xz*.11)),smoothstep(.07,.14,sa)*.55*step(c.b,c.r));}")
        a="mats.push(vi);"; assert s.count(a)==1; s=s.replace(a,a+" const den_=()=>{ if(!PR.publico)return; const p=cam.position,d=Math.abs(p.x)<51&&p.z>-37&&p.z<38.2&&p.y<17.4&&!(Math.abs(p.x)<17.2&&p.z<15.1&&p.y>4.4)?1:0; vi.uniforms.den.value+=(d-vi.uniforms.den.value)*.18; };")
        a="PR.ceu&&PR.ceu.position.copy(cam.position);"; assert s.count(a)==1; s=s.replace(a,a+" den_();")
    if f[0]=='d': s=s.replace('step(f.x,.20)*step(f.y,.19)','step(f.x,.20)*step(f.y,.19)*step(vK.r,.96)').replace('k=W[(i*7)%6];','k=w*l>3000?[.97,.96,.94]:W[(i*7)%6];')
    open(M+f,'w').write(s)
# 3) Mirage: nada na frente da fachada
j=json.load(open(M+'dentro/viz/itav.json')); b=j['b']; o=[]; l=json.load(open(M+'lanc/itav/lugar.json')); g=math.radians(l['g']); fora_=[]
for i in range(0,len(b),6):
    x,z,w,h=b[i]/10,b[i+1]/10,b[i+2]/10,b[i+3]/10; r=math.hypot(x,z)
    galpao=abs(x-3.7)<1 and abs(z-66.8)<1; casa=(abs(x-78.4)<1 or abs(x-74.6)<1) and -18<z<-16; frente=70<x<215 and 14<z<160 and abs(math.atan2(z,x)-math.atan2(127.4,171.3))<.42
    if galpao: b[i+5]=60                                            # loja vizinha (aparece no satelite): baixa, telhado branco, sem janela
    if casa: fora_.append([round(l['o'][0]+x*math.cos(g)-z*math.sin(g),1),round(l['o'][1]+x*math.sin(g)+z*math.cos(g),1)])
    if casa or frente: continue
    o+=b[i:i+6]
print('itav',len(b)//6,'->',len(o)//6,fora_); j['b']=o; json.dump(j,open(M+'dentro/viz/itav.json','w'),separators=(',',':'))
json.dump(fora_,open('/tmp/fora_itav.json','w'))
# 4) mapa: galpao ao lado do Mirage sai, passeio sem engasgo
F=json.dumps(fora_,separators=(',',':'))
s=open(M+'cidade/cidade.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("PS=new Uint8Array(buf,N*10,N); for(let i=0;i<N;i++){","PS=new Uint8Array(buf,N*10,N); for(const [x,z] of %s) for(let i=0;i<N;i++) if(Math.abs(PX[i]/2-x)<2&&Math.abs(PZ[i]/2-z)<2) PW[i]=PL[i]=PH[i]=0; for(let i=0;i<N;i++){"%F)
r("if(solto&&foto&&qd%12===0&&!voo){","if(solto&&foto&&qd%12===0&&!voo&&(!TU.on||(TU.t/7)%1>.68)){")
r("ren.setPixelRatio(Math.min(devicePixelRatio,cel?1.6:2));","ren.setPixelRatio(Math.min(devicePixelRatio,cel?1.3:1.75));")
r("if(qd>60&&qd%45===0){ const f=(ms-t45)/45;","if(qd>60&&qd%30===0){ const f=(ms-t45)/30;")
r("f>48&&p<=.81&&CN.on","f>40&&p<=(cel?.71:.81)&&CN.on"); r("else if(f>38&&p>.8){ self.desceu=1; PRN=Math.max(.8,p*.85); }","else if(f>29&&p>(cel?.7:.8)){ self.desceu=1; PRN=Math.max(cel?.7:.8,p*(f>48?.74:.86)); }")
# um modelo por vez, para nao travar a tela enquanto chega
i=s.index("Zq.on=1; (async()=>{ try{\n"); s=s[:i]+"if(self.CRG) return; self.CRG=1; "+s[i:]
r("MODS.push(M); }catch(e){ Zq.on=0; Zq.er=(Zq.er||0)+1; if(Zq.er>3) Zq.on=1; console.warn(Zq.u,e); } })();","MODS.push(M); }catch(e){ Zq.on=0; Zq.er=(Zq.er||0)+1; if(Zq.er>3) Zq.on=1; console.warn(Zq.u,e); } self.CRG=0; })();")
r("if(Zq.e||dt>1300||Zq.on!==1) return; Zq.e=1;","if(Zq.e||dt>1300||Zq.on!==1||self.CRG||TU.on&&(TU.t/7)%1<.6) return; Zq.e=1;")
open(M+'cidade/cidade.js','w').write(s); print('mapa ok')
