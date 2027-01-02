# sons do jogo, todos gerados no codigo (sem arquivo, sem licenca). Pedido do Jackson, 02/01/2027
p='../mapa3d/dentro/jogo.js'; s=open(p).read(); assert 'const SN=' not in s
def t(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
# efeitos antigos passam pelo mesmo volume geral
t("AC=AC||new (self.AudioContext||self.webkitAudioContext)();","if(!SN.ok())return;AC=SN.ac;"); t("o.connect(g).connect(AC.destination)","o.connect(g).connect(SN.m)")
S=r'''// ---- sons: passo, rua, gente, onibus, porta e elevador
const SN=(()=>{ let m,rv,ru,br,on_=true,L={},tP=1,tG=2,tS=14,pf=0,al=0,tm=0,lg=false,fo=.03,ur=0; try{on_=localStorage.getItem('sons')!=='0';}catch(_){} const o={ac:null,m:null};
  const R=(a,b)=>a+Math.random()*(b-a),sobeV=(g,v,k=.35)=>g.gain.setTargetAtTime(v,o.ac.currentTime,k);
  const faz=()=>{const C=self.AudioContext||self.webkitAudioContext;if(!C)return false;const a=o.ac=new C();m=o.m=a.createGain();m.gain.value=0;const c=a.createDynamicsCompressor();c.threshold.value=-14;c.ratio.value=5;m.connect(c).connect(a.destination);o.fim=c;
    const n=a.sampleRate*2;ru=a.createBuffer(1,n,a.sampleRate);br=a.createBuffer(1,n,a.sampleRate);{const x=ru.getChannelData(0),y=br.getChannelData(0);let q=0;for(let i=0;i<n;i++){x[i]=Math.random()*2-1;q=(q+.02*x[i])/1.02;y[i]=q*3.2;}for(let i=0;i<2000;i++){const k=i/2000;y[i]=y[i]*k+y[n-2000+i]*(1-k);}}
    const ir=a.createBuffer(2,a.sampleRate*1.1|0,a.sampleRate);for(let k=0;k<2;k++){const d=ir.getChannelData(k);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/d.length,3.2);}const cv_=a.createConvolver();cv_.buffer=ir;rv=a.createGain();rv.gain.value=0;rv.connect(cv_).connect(m);
    const fixo=(b,tp,f,q)=>{const s=a.createBufferSource();s.buffer=b;s.loop=true;const F=a.createBiquadFilter();F.type=tp;F.frequency.value=f;F.Q.value=q;const g=a.createGain();g.gain.value=0;s.connect(F).connect(g).connect(m);s.start(0,Math.random());return {g,F,s};};
    L.vento=fixo(ru,'lowpass',600,.3);L.sala=fixo(br,'lowpass',170,.3);L.gente=[[310,2.2],[520,2.6],[860,3]].map(q=>fixo(ru,'bandpass',q[0],q[1]));L.bus=fixo(br,'lowpass',480,1.2);{const s=a.createOscillator();s.type='sawtooth';s.frequency.value=58;const g=a.createGain();g.gain.value=.22;s.connect(g).connect(L.bus.F);s.start();L.bo=s;}
    L.ele=fixo(br,'bandpass',130,2);{const s=a.createOscillator();s.type='triangle';s.frequency.value=62;const g=a.createGain();g.gain.value=.25;s.connect(g).connect(L.ele.g);s.start();L.eo=s;} return true;};
  const ok=o.ok=()=>{if(!o.ac&&!faz())return false;if(o.ac.state==='suspended')o.ac.resume().catch(()=>{});return true;};
  const sai=(n,v)=>{n.connect(m);if(v){const g=o.ac.createGain();g.gain.value=v;n.connect(g);g.connect(rv);}};
  // sopro de ruido filtrado: base do passo, da porta e do ar do onibus
  const sopro=(f0,f1,q,d,v,w=0,at=.003,tp='bandpass')=>{const a=o.ac,t=a.currentTime+w+fo,s=a.createBufferSource(),F=a.createBiquadFilter(),g=a.createGain();s.buffer=ru;F.type=tp;F.Q.value=q;F.frequency.setValueAtTime(f0,t);F.frequency.exponentialRampToValueAtTime(f1,t+d);g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v,t+at);g.gain.exponentialRampToValueAtTime(.0001,t+d);s.connect(F).connect(g);sai(g,1);s.start(t,Math.random()*1.5,d+.05);};
  const nota=(f0,f1,d,v,w=0,tp='sine',x=0)=>{const a=o.ac,t=a.currentTime+w+fo,s=a.createOscillator(),g=a.createGain();s.type=tp;s.frequency.setValueAtTime(f0,t);s.frequency.exponentialRampToValueAtTime(f1,t+d);g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v,t+Math.min(.012,d*.3));g.gain.exponentialRampToValueAtTime(.0001,t+d);let n=g;if(x&&a.createStereoPanner){n=a.createStereoPanner();n.pan.value=x;g.connect(n);}s.connect(g);sai(n,1);s.start(t);s.stop(t+d+.03);};
  const vale=()=>on_&&lg&&o.ac&&o.ac.state==='running';
  o.passo=c=>{if(!vale())return;const r=es==='rua',k=R(.88,1.12),v=(r?.60:es==='hall'?.42:.34)*(1+.5*c);nota(150*k,70,.08,v*.35);sopro((r?1150:es==='hall'?2100:780)*k,(r?420:es==='hall'?900:330)*k,.9,r?.085:.065,v);if(r)sopro(2600*k,1500,1.2,.05,v*.28,.035);};
  o.porta=()=>{if(!vale())return;sopro(2400,1500,3,.04,.22);nota(190,120,.07,.12);sopro(520,300,1.4,.34,.05,.08,.1);nota(95,48,.16,.34,.42);sopro(900,260,.8,.12,.20,.42);};
  o.clique=()=>{if(!vale())return;nota(620,880,.05,.05);};
  const desliza=()=>{if(!vale())return;sopro(320,900,1.1,.75,.075,0,.15);nota(80,60,.12,.10,.72);};
  const ave=()=>{const x=R(-.8,.8),v=R(.03,.065),b=R(2300,4200);if(Math.random()<.35){for(let i=0;i<3;i++)nota(b*.8,b*1.25,.10,v,i*.17,'sine',x);}else if(Math.random()<.5){for(let i=0,n=R(5,9)|0;i<n;i++)nota(b*R(.95,1.1),b*R(.8,1.3),.055,v,i*.085,'sine',x);}else{nota(b,b*.62,.26,v,0,'sine',x);nota(b*.72,b*.95,.20,v,.34,'sine',x);}};
  const grilo=()=>{const x=R(-.7,.7),f=R(4100,4700),v=R(.014,.026);for(let k=0;k<3;k++)for(let i=0;i<3;i++)nota(f,f*.99,.03,v,k*.32+i*.045,'sine',x);};
  const aviso_=()=>{[[784,0],[659,.34],[523,.68]].forEach(([f,w])=>{nota(f,f*.998,.9,.05,w);nota(f*2,f*1.99,.5,.012,w);});};
  o.liga=v=>{lg=v;if(v)ok();if(o.ac)m.gain.setTargetAtTime(v&&on_?1:0,o.ac.currentTime,.12);if(!v&&o.ac)setTimeout(()=>{if(!lg)o.ac.suspend();},500);pinta();};
  // botao, no lugar onde ficava a cor
  const b=document.createElement('button');b.id='sso';b.type='button';b.hidden=true;b.setAttribute('aria-label','Sons do ambiente');b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9z"/><path class="o" d="M16.5 9a4 4 0 0 1 0 6M19 6.5a8 8 0 0 1 0 11"/><path class="x" d="M17 9.5l5 5M22 9.5l-5 5"/></svg>';{const e=document.createElement('style');e.textContent='#sso{position:fixed;right:max(14px,env(safe-area-inset-right));top:calc(max(14px,env(safe-area-inset-top)) + 92px);z-index:6;width:50px;height:50px;padding:0;border:0;border-radius:25px;background:#14304cb8;color:#f3d9c5;cursor:pointer;display:grid;place-items:center}#sso[hidden]{display:none}#sso svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}#sso .x{display:none}#sso[aria-pressed=false] .x{display:block}#sso[aria-pressed=false] .o{display:none}#sso:focus-visible{outline:3px solid #fff;outline-offset:2px}';document.head.append(e);}document.body.append(b);
  const pinta=()=>{b.hidden=!lg;b.setAttribute('aria-pressed',on_);};b.onclick=()=>{on_=!on_;try{localStorage.setItem('sons',on_?'1':'0');}catch(_){}ok();m.gain.setTargetAtTime(on_?1:0,o.ac.currentTime,.05);pinta();if(on_)setTimeout(o.clique,120);};
  for(const e of ['pointerup','keydown','click'])addEventListener(e,()=>{if(lg&&on_)ok();},{capture:true,passive:true});document.addEventListener('visibilitychange',()=>{if(!o.ac)return;if(document.hidden)o.ac.suspend();else if(lg)o.ac.resume().catch(()=>{});});
  // cada quadro
  o.quadro=dt=>{ {const a=performance.now();if(ur)fo+=(Math.min(.35,.015+(a-ur)*.0011)-fo)*.2;ur=a;} const q=Math.floor(BN.ph/PI);if(q!==pf){pf=q;if(BN.sp>.45&&!(PR.danca&&PR.danca.on))o.passo(Math.max(0,Math.min(1,(BN.sp-3.2)/1.6)));} if(HA&&es==='hall'&&HA.al!==al){al=HA.al;desliza();}
    if(!vale())return; if((tm+=dt)<.12)return;const d=tm;tm=0; const r=es==='rua',rod=!!(PR.publico&&!PR.partes),den=r&&rod&&Math.abs(P.x)<53&&P.z>-38&&P.z<38,n=z.NT.v>.5,mu=musicaOn()?.45:1,fora_=r&&!den;
    sobeV(L.vento.g,(fora_?.15:den?.05:es==='ap'?.03:0)*mu);L.vento.F.frequency.setTargetAtTime(fora_?620+260*Math.sin(performance.now()*.00037):280,o.ac.currentTime,.8);sobeV(L.sala.g,r?0:.07);sobeV(rv,den?.22:es==='hall'?.30:es==='ap'?.05:.02);
    const ge=den?.46:rod&&r?.17:PR.partes&&r?.15:0;L.gente.forEach((l,i)=>sobeV(l.g,ge*mu*[1,.8,.4][i]*(.55+.75*Math.random()),.18));
    let bu=0;if(rod&&r&&PR.vida&&PR.vida.B)for(const u of PR.vida.B)if(u.m.visible){const w=Math.hypot(u.m.position.x-P.x,u.m.position.z-P.z,(u.m.position.y-P.y)*2);bu=Math.max(bu,1/(1+w*w/90));}sobeV(L.bus.g,bu*.42*mu);
    sobeV(L.ele.g,ti&&es==='hall'?.16:0,.2);L.eo.frequency.setTargetAtTime(ti?78:50,o.ac.currentTime,.5);
    if((tP-=d)<0){tP=n?R(.9,2.4):R(1.6,5.5);if(fora_||es==='ap'&&Math.random()<.25)(n?grilo:ave)();}
    if(den&&(tS-=d)<0){tS=R(38,70);aviso_();} };
  return o; })();
'''
t("let AC=null; const som=",S+"let AC=null; const som=")
t("terceira(dt);","terceira(dt);SN.quadro(dt);",1) if s.count("terceira(dt);")==1 else None
t("document.body.classList.add('jg');J.hidden=false;","document.body.classList.add('jg');SN.liga(true);J.hidden=false;")
t("BN.G.visible=false;if(HA)","BN.G.visible=false;SN.liga(false);if(HA)")
t("const entraAp=async k=>{oc=true;","const entraAp=async k=>{oc=true;SN.porta();"); t("const saiAp=async()=>{oc=true;","const saiAp=async()=>{oc=true;SN.porta();"); t("const entraTorre=async i=>{oc=true;","const entraTorre=async i=>{oc=true;SN.porta();")
t("if(b&&!oc)ACS[+b.dataset.i][1]();","if(b&&!oc){SN.clique();ACS[+b.dataset.i][1]();}"); t("if(!b)return;k.hidden=true;f(","if(!b)return;SN.clique();k.hidden=true;f(")
# o botao da musica vira nota musical, para nao confundir com o dos sons
a='<path d="M4 9v6h4l5 4V5L8 9z"/><path class="o" d="M16.5 9a4 4 0 0 1 0 6M19 6.5a8 8 0 0 1 0 11"/><path class="x" d="M17 9.5l5 5M22 9.5l-5 5"/></svg>\';SB.'
t(a,'<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/><path class="x" d="M3 3l18 18"/></svg>\';SB.')
t("BN,enter","BN,enter",0); t("{liga,desliga,P,BN,","{liga,desliga,P,BN,SN,")
open(p,'w').write(s)
h='../mapa3d/dentro/index.html'; x=open(h).read(); assert 'jogo.js?v=18"' in x; open(h,'w').write(x.replace('jogo.js?v=18"','jogo.js?v=19"'))
