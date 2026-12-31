import re
s=open('/home/claude/s3d/cid_v38a.js').read()
def tr(a,b,n=1,q=None):
    global s
    c=s.count(a); assert c>=1 and (q is None or c==q),(c,a[:90]); s=s.replace(a,b,n)
NT='mix(vec3(1.),vec3(.17,.21,.36),noite)'
tr("const U={dim:{value:0}","const NO={v:0,a:0,c:new THREE.Color(1,1,1)}; const U={noite:{value:0},zN:{value:null},dim:{value:0}")
tr("U.zT.value=new THREE.DataTexture","U.zT.value=U.zN.value=new THREE.DataTexture")
# malhas proprias
tr("FIM=`c=mix(c,vec3(dot","FIM=`c*="+NT+"; c=mix(c,vec3(dot")
s,n=re.subn(r'fragmentShader(:|=)`uniform float (t,dim|dim|t,sel|sel)\b',lambda m:'fragmentShader'+m[1]+'`uniform float noite,'+m[2],s); print('frag',n)
i=s.index('t.a*(1.+min(vD*.0011'); j=s.rfind('fragmentShader',0,i); print('arv',s[j:j+90]); 
if 'noite' not in s[j:i]: s=s[:j]+s[j:].replace('fragmentShader:`','fragmentShader:`uniform float noite;',1)
# construcoes: janelas acesas
tr("c*=mix(.66,1.,smoothstep(0.,6.,vH)); }","""{ float tr_=step(iv,.5), hl=fract(sin(iu*37.1+iv*91.3+vS_.y*617.+nq.x*5.+nq.z*3.)*921.7), jw=step(.25,w)*step(w,.75)*step(.38,f)*step(f,.77)*ok*step(hc,.86)*(vG>.5?1.-tr_*step(hc,.44):1.); lu=jw*pt*step(hl,vS_.z>17.?.46:.40)*(.55+.45*hv); lc=mix(vec3(1.,.74,.38),vec3(.93,.95,1.),step(.78,hv)); lu=mix(.10*ok,lu,pt); }
          c*=mix(.66,1.,smoothstep(0.,6.,vH)); }""")
tr("vec3 c=vC; if(vN.y>.5&&vG>.5)","vec3 c=vC, lc=vec3(1.,.74,.38); float lu=0.; if(vN.y>.5&&vG>.5)")
tr("c=mix(c,e,dim*.72*(1.-vS)); c=mix(c,nv,","c=mix(c,e,dim*.72*(1.-vS)); c*="+NT+"; if(vN.y<.5) c+=noite*vec3(.20,.13,.06)*(1.-smoothstep(0.,9.,vH)); c=mix(c,lc,noite*lu*(1.-.6*dim*(1.-vS))); c=mix(c,nv,")
# ruas: luz dos postes
tr("${FIM} gl_FragColor=vec4(c,a*.93); }`; m.renderOrder=1","${FIM} { float wr=3.1+vC*1.1, q=mod(y,34.), b2=mod(y+17.,34.); float l1=(x_-.8)*wr, l2=(x_+.8)*wr; float lz=exp(-(l1*l1+(q-17.)*(q-17.))/46.)+exp(-(l2*l2+(b2-17.)*(b2-17.))/46.); c+=noite*vec3(1.,.70,.36)*(.07+.42*lz)*(1.-.6*dim); } gl_FragColor=vec4(c,a*.93); }`; m.renderOrder=1")
tr("void main(){ float x=abs(vU.x), w=max(fwidth(vU.x),.012)","void main(){ float x_=vU.x, x=abs(vU.x), w=max(fwidth(vU.x),.012)")
# chao
tr("'zT','zM','zB']","'zT','zM','zB','noite','zN']"); tr("uniform vec4 mB,zM,zB;uniform sampler2D det,mk,zT;","uniform float noite;uniform vec4 mB,zM,zB;uniform sampler2D det,mk,zT,zN;")
tr("; if(!pe) s.fragmentShader=s.fragmentShader.replace('#include <fog_fragment>'","; s.fragmentShader=s.fragmentShader.replace('#include <fog_fragment>','if(noite>.01) gl_FragColor.rgb+=noite*texture2D(zN,vec2((vW.x+15000.)/32000.,1.-(vW.y+18500.)/32000.)).rgb*(1.-.6*dim)*mix(.26,1.,smoothstep(500.,3600.,1./gl_FragCoord.w));\\n#include <fog_fragment>'); if(!pe) s.fragmentShader=s.fragmentShader.replace('#include <fog_fragment>'")
# ceu
tr("s:{value:DS}},vertexShader:`varying vec3 vP; void main(){ vP=normalize(position)","s:{value:DS},noite:U0},vertexShader:`varying vec3 vP; void main(){ vP=normalize(position)")
tr("const ZEN0=","const U0={value:0}, ZEN0="); tr("const U={noite:{value:0}","const U={noite:U0")
tr("fragmentShader:`uniform vec3 h,z,s;varying vec3 vP; void main(){","fragmentShader:`uniform vec3 h,z,s;uniform float noite;varying vec3 vP; void main(){")
tr("gl_FragColor=vec4(mix(h,z,k*.9)+vec3(1.,.9,.7)*g*.22,1.); }`","vec3 c=mix(h,z,k*.9)+vec3(1.,.9,.7)*g*.22*(1.-noite); if(noite>.01){ vec3 q=d*150., i=floor(q), f=fract(q)-.5; float r=fract(sin(dot(i,vec3(12.99,78.23,37.72)))*43758.5); c+=noite*step(.985,r)*smoothstep(.34,.0,length(f))*smoothstep(.02,.25,d.y)*(.5+.5*fract(r*917.)); float m=dot(d,s); c+=noite*(vec3(.95,.94,.86)*smoothstep(.99935,.99955,m)+vec3(.25,.30,.42)*pow(max(m,0.),220.)*.6); } gl_FragColor=vec4(c,1.); }`")
# nuvens
tr("uniforms:{t:U.t,op:","uniforms:{noite:U0,t:U.t,op:"); tr("`uniform float t,op,es;","`uniform float noite,t,op,es;"); tr("es*(.55+.45*f)); gl_FragColor","es*(.55+.45*f)); c*=mix(1.,.17,noite); gl_FragColor")
# luzes, cores e botao
tr("cena.add(new THREE.HemisphereLight(0xe6f1ff,0xb5aa96,.86));","const hemi=new THREE.HemisphereLight(0xe6f1ff,0xb5aa96,.86); cena.add(hemi);")
tr(".lerp(CZ2,CL.c*.7); cena.fog.color.copy(NEV);",".lerp(CZ2,CL.c*.7); noitece(dt); cena.fog.color.copy(NEV);")
tr("  const clima=dt=>{","""  // dia e noite
  const NC=[0x0e1830,0xe08a55,0x040916].map(c=>new THREE.Color(c)), SC=[0xffe6bf,0x9fb8ea,0xe6f1ff,0x7f98d6].map(c=>new THREE.Color(c));
  const luzes=()=>{ if(NO.t) return; const c=document.createElement('canvas'), n=2048; c.width=c.height=n; const g=c.getContext('2d'); g.fillStyle='#000'; g.fillRect(0,0,n,n); g.scale(n/S,n/S); g.translate(-O[0],-O[1]); g.lineCap=g.lineJoin='round'; g.globalCompositeOperation='lighter'; for(const [k,w,cor] of [[0,46,'#2a1a0a'],[1,60,'#33200c'],[2,80,'#3f2810'],[3,120,'#3a240e'],[3,44,'#5a3a18']]){ g.strokeStyle=cor; g.lineWidth=w; g.beginPath(); for(const r of D.r) if(r[0]===k) abre(r,1).forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1])); g.stroke(); } NO.t=new THREE.CanvasTexture(c); NO.t.anisotropy=4; U.zN.value=NO.t; };
  const poeNoite=(v,ja)=>{ NO.a=v?1:0; if(v) luzes(); if(ja||calmo) NO.v=NO.a; const b=$('noite'); b.setAttribute('aria-pressed',!!v); b.querySelector('span').textContent=v?'Dia':'Noite'; b.querySelector('.lua').style.display=v?'none':''; b.querySelector('.sol').style.display=v?'':'none'; };
  const noitece=dt=>{ if(NO.v!==NO.a) NO.v=NO.a>NO.v?Math.min(1,NO.v+dt/2.6):Math.max(0,NO.v-dt/2.6); const n=NO.v*NO.v*(3-2*NO.v); U0.value=n; const p=4*n*(1-n); NEV.lerp(NC[1],p*.75*(1-CL.c)).lerp(NC[0],n*n); NO.c.setRGB(1-.58*n,1-.60*n,1-.56*n); sol.color.copy(SC[0]).lerp(SC[1],n); sol.intensity=.76-.62*n; hemi.color.copy(SC[2]).lerp(SC[3],n); hemi.intensity=.86-.66*n; };
  $('noite').onclick=()=>poeNoite(!NO.a); if(new URLSearchParams(location.search).get('n')) poeNoite(1,1);
  const clima=dt=>{""")
tr(".lerp(CZ2,Math.min(1,CL.n*.85)); };",".lerp(CZ2,Math.min(1,CL.n*.85)).lerp(NC[2],U0.value); };")
tr("m.color.copy(m.userData.c).multiplyScalar(e); });","m.color.copy(m.userData.c).multiplyScalar(e); if(m.isMeshBasicMaterial) m.color.multiply(NO.c); });")
tr("T.g.children.forEach(o=>{ if(o.material.userData.c) o.material.color.copy(o.material.userData.c); });","T.g.children.forEach(o=>{ const m=o.material; if(!m.userData.c){ if(!NO.v) return; m.userData.c=m.color.clone(); } m.color.copy(m.userData.c); if(m.isMeshBasicMaterial) m.color.multiply(NO.c); });")
tr("if(qd%10===0){ vejaVolta();","if(qd%10===0||NO.v!==NO.a){ vejaVolta();")
# Zafira: janelas acesas
tr("m.color.setRGB(1.95,1.95,1.95); return m; };","""m.color.setRGB(1.95,1.95,1.95); m.onBeforeCompile=s=>{ s.uniforms.noite=U0; s.vertexShader='varying vec4 vZ;\\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\\nvZ=vec4(position,modelMatrix[3].x);'); s.fragmentShader='uniform float noite;varying vec4 vZ;\\n'+s.fragmentShader.replace('#include <fog_fragment>','if(noite>.01){ float v=1.-smoothstep(.02,.06,distance(vColor,vec3(.34,.44,.54))); vec3 q=floor(vZ.xyz/vec3(3.1,2.72,3.6)); float r=fract(sin(dot(q,vec3(12.99,78.23,37.72))+floor(vZ.w)*.37)*4375.85); vec3 lz=mix(vec3(1.,.76,.42),vec3(.92,.95,1.),step(.8,fract(r*71.))); gl_FragColor.rgb=mix(gl_FragColor.rgb,lz*(.7+.3*fract(r*13.)),v*noite*step(r,.52)); }\\n#include <fog_fragment>'); }; m.customProgramCacheKey=()=>'zaf'; return m; };""")
tr("self.jc={LANC,","self.jc={poeNoite,NO,LANC,")
tr("side:THREE.DoubleSide}); const en=new THREE.Mesh(s,me);","side:THREE.DoubleSide,emissiveMap:et,emissive:0}); me.userData.n=.24; const en=new THREE.Mesh(s,me);")
tr("m(0xffffff,{map:t})","m(0xffffff,{map:t,emissiveMap:t,emissive:0})"); tr("g.children[0].material.color.setRGB(...br);","g.children[0].material.color.setRGB(...br); g.children[0].material.userData.n=.46;")
s=s.replace("if(m.isMeshBasicMaterial) m.color.multiply(NO.c);","if(m.isMeshBasicMaterial) m.color.multiply(NO.c); else if(m.userData.n) m.emissive.setRGB(1,.84,.60).multiplyScalar(m.userData.n*U0.value);")
i=s.index("LM_=[['cated'"); j=s.index("MODS.push(M)",i)
open('/home/claude/s3d/cid/cidade.js','w').write(s)
h=open('/home/claude/s3d/ind_v37.html').read()
b='<button id="noite" aria-pressed="false" style="--k:#c9d6ff"><svg class="lua" viewBox="0 0 24 24" aria-hidden="true"><path d="M19.500 14.500A8 8 0 0 1 9.500 4.500a8 8 0 1 0 10 10z"/></svg><svg class="sol" style="display:none" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2.500v2M12 19.500v2M2.500 12h2M19.500 12h2M5.300 5.300l1.400 1.400M17.300 17.300l1.400 1.400M5.300 18.700l1.400-1.400M17.300 6.700l1.400-1.400"/></svg><span>Noite</span></button>\n'
a='<button data-m="furto"'; assert h.count(a)==1; open('/home/claude/s3d/cid/index.html','w').write(h.replace(a,b+a))
