# aba Videos: os bairros que tem video, a nova rodoviaria e o IFSP sobem juntos. Zonas e predios nao. Roda depois de publico3d.py e videos_ig.py.
C='../mapa3d/cidade/cidade.js'; s=open(C).read()
if '/*vsobe*/' not in s:
    def tr(a,b,n=1):
        global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
    # quem sobe: um "lugar" so, feito de varios contornos
    tr("  const solta=()=>{ U.zs.value=0;","""  /*vsobe*/let VZ=null, VB_=null, ZG0=null; const PRO=[[-7419,3746],[-7436,3751],[-7464,3775],[-7598,3924],[-7616,3966],[-7605,4020],[-7425,4263],[-7399,4275],[-7229,4171],[-7217,4145],[-7237,3795],[-7249,3766],[-7273,3748]];
  const marcaZ=()=>{ for(const e of CE){ const g=e.m.geometry.attributes, a=g.aC, p=g.aP.array; for(let q=0;q<e.n;q++) a.array[q*2+1]=zoG(p[q*2]/2,p[q*2+1]/2); a.needsUpdate=true; } for(const [k,m] of AR.m) if(m){ cena.remove(m); m.geometry.dispose(); } AR.m.clear(); };
  const voltaZ=()=>{ if(!ZG0) return; ZG.set(ZG0); ZG0=null; marcaZ(); };
  const poeVid=()=>{ if(modo!=='vid'||sel||pz||TU.on||!$('card').hidden) return; const L=B.filter(b=>GT.tem(b)&&naZ(b)); if(!L.length) return; const k=L.length+'|'+zs; if(VB_!==k){ VB_=k; const ps=L.map(b=>b.p); if(zs<0||zs===4||L.some(b=>Math.hypot(b.x+7400,b.z-4000)<900)) ps.push(PRO); const T=ps.flat(), xs=T.map(p=>p[0]), zz=T.map(p=>p[1]), bb=[Math.min(...xs),Math.max(...xs),Math.min(...zz),Math.max(...zz)]; VZ={i:-6,zona:98,vid:1,zo:-1,n:'Vídeos',p:ps[0],ps,bb,x:(bb[0]+bb[1])/2,z:(bb[2]+bb[3])/2,r:3000,im:0,f:0,f5:0,nb:L.length,lu:[],v:[0,0,[]]}; } ergue(VZ); rot(true); };
  const solta=()=>{ voltaZ(); U.zs.value=0;""")
    tr("b.alt=zn?cl(b.r*.11,420,1000)","if(b.vid){ ZG0=ZG.slice(); const a=mk_(h=>{ em(h); h.fillStyle='#fff'; ps.forEach(P=>enche(h,P)); }); for(let i=0;i<GN*GN;i++) if(a[i*4+3]>127) ZG[i]=99; marcaZ(); } b.alt=b.vid?300:zn?cl(b.r*.11,420,1000)")
    tr("const pf=zn?cl(b.r*.07,260,620)","const pf=b.vid?150:zn?cl(b.r*.07,260,620)")
    tr("const q=document.createElement('canvas'), M=1024;","const q=document.createElement('canvas'), M=b.vid?(cel?2048:4096):1024;")
    tr("    mov.add(new THREE.Mesh(grade(bb[0]-10,bb[2]-10,Math.ceil(w/st),Math.ceil(h/st),st,()=>1),mI));","""    if(b.vid) for(const P of ps){ const X=P.map(v=>v[0]), Z=P.map(v=>v[1]), x0=Math.min(...X)-10, z0=Math.min(...Z)-10, W=Math.max(...X)-x0+10, h_=Math.max(...Z)-z0+10, e=Math.max(20,Math.max(W,h_)/60); mov.add(new THREE.Mesh(grade(x0,z0,Math.ceil(W/e),Math.ceil(h_/e),e,(i,j)=>{ const a=x0+i*e, c=z0+j*e; return dentro(a+e/2,c+e/2,P)||dentro(a,c,P)||dentro(a+e,c,P)||dentro(a,c+e,P)||dentro(a+e,c+e,P)||P.some(v=>v[0]>=a&&v[0]<=a+e&&v[1]>=c&&v[1]<=c+e); }),mI)); }
    else mov.add(new THREE.Mesh(grade(bb[0]-10,bb[2]-10,Math.ceil(w/st),Math.ceil(h/st),st,()=>1),mI));""")
    tr("const bb=b.bb, w=bb[1]-bb[0]+20, h=bb[3]-bb[2]+20, st=Math.max(14,Math.max(w,h)/130)","const bb=b.bb, w=bb[1]-bb[0]+20, h=bb[3]-bb[2]+20, st=b.vid?40:Math.max(14,Math.max(w,h)/130)")
    # telas que olham o que esta selecionado
    tr("legenda(); if(sel&&alvo) card(); rot(true); };","legenda(); if(sel&&alvo&&!sel.vid) card(); if(sel&&sel.vid&&(modo!=='vid'||fica)) alvo=0; poeVid(); rot(true); };")
    tr("if(!alvo&&lift<.012){ solta(); sel=null; U.sel.value=-1; lift=0; rot(true); }","if(!alvo&&lift<.012){ solta(); sel=null; U.sel.value=-1; lift=0; rot(true); poeVid(); }")
    tr("{ const q=sel&&alvo?1:0; of+=","{ const q=sel&&alvo&&!sel.vid?1:0; of+=")
    tr("dC=cam.position.distanceTo(ctl.target); if(sel&&alvo){ if(sel.im)","dC=cam.position.distanceTo(ctl.target); if(sel&&alvo&&!sel.vid){ if(sel.im)")
    tr("GT.rot(L,dC); } if(sel&&alvo) GT.rotS(L);","GT.rot(L,dC); } if(sel&&alvo&&!sel.vid) GT.rotS(L);")
    tr("document.body.classList.remove('com-card'); $('sub').textContent='Toque num bairro para ele subir'; };","document.body.classList.remove('com-card'); $('sub').textContent='Toque num bairro para ele subir'; setTimeout(()=>poeVid(),0); };")
    tr("const b=qual(h.x,h.z); b&&!(sel&&alvo","const b=qual(h.x,h.z); if(sel&&sel.vid){ if(b) abreB(b); return; } b&&!(sel&&alvo")
    # etiquetas: bairro na altura nova, rodoviaria e IF; zona e predio sem etiqueta
    tr("if(modo==='vid') L.push(['vd',n,null,p[0],240,p[1],0,()=>abreV(n)]);","if(modo==='vid'){ const l=LANC.some(l=>nm(l.n)===nm(n)); if(!l&&!(p[2]&&p[3]>=0)) L.push(['vd',n,null,p[0],(sel&&sel.vid&&alvo&&naP(p[0],p[1],sel)?sel.alt:0)+(/rodovi/i.test(n)?60:130),p[1],0,()=>abreV(n)]); }")
    tr("        if(modo==='mur') MU.slice(0,60)","        if(modo==='vid'&&sel&&sel.vid){ const l=PUB[1]; L.push(['o',l.n,null,l.x,sel.alt+60,l.z-40,0,()=>lanca(l)]); }\n        if(modo==='mur') MU.slice(0,60)")
    tr("modo==='vid'?b=>GT.tem(b)?['#e1306c',.62]:null","modo==='vid'?b=>GT.tem(b)?['#e1306c',.16]:null")
    tr("Toque num nome para assistir ao vídeo do Jackson sobre o lugar.","Os bairros que subiram têm vídeo do Jackson. Toque num nome para assistir.")
    tr("XT.vid=L=>{ const N=[...V.values()];","XT.vid=L=>{ const oz=v=>/^zona /i.test(v[0])?2:LANC.some(l=>nm(l.n)===nm(v[0]))?1:0, N=[...V.values()].sort((a,b)=>oz(a)-oz(b));")
    open(C,'w').write(s)
print('ok')
