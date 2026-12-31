// materiais: cada ponto traz cor + numero do material; o desenho (tabua, piso, granito) nasce no shader e a luz vem assada do Blender
self.ZM=(()=>{
const RU=`float h1(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.345);return fract(p.x*p.y);} float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);} float fb(vec2 p){return ns(p)*.5+ns(p*2.1+7.)*.27+ns(p*4.3+3.)*.15+ns(p*8.9)*.08;}
float ju(float v,float p,float e){float w=fwidth(v),d=abs(fract(v/p+.5)-.5)*p;return clamp((e+w-d)/(w+1e-5),0.,1.)*min(1.,e*2.5/(w+1e-5));}
vec3 ceu(vec3 d){float y=d.y;vec3 c=mix(vec3(.96,.66,.46),vec3(.50,.62,.86),smoothstep(-.01,.17,y));c=mix(c,vec3(.15,.33,.68),smoothstep(.12,.7,y));vec2 q=d.xz/(abs(y)+.18);float n=smoothstep(.40,.74,fb(q*vec2(1.1,1.9)+3.));c=mix(c,mix(vec3(1.,.70,.56),vec3(1.,.93,.90),smoothstep(.0,.4,y)),n*.62*smoothstep(.01,.14,y));return y<0.?mix(c,vec3(.40,.42,.36),smoothstep(0.,-.12,y)):c;}
vec3 tom(vec3 x){x*=.92;return pow(clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.),vec3(1./2.2));}`;
const U={t:{value:0},corte:{value:0}};
const vs=`attribute vec4 cor;attribute vec2 luv;varying vec3 vP,vN,vC,vW,vG;varying vec2 vL;varying float vM;void main(){vP=position;vN=normal;vC=cor.rgb;vM=cor.a*255.;vL=luv;vec4 w=vec4(position,1.);vG=normal;\n#ifdef USE_INSTANCING\nw=instanceMatrix*w;vG=mat3(instanceMatrix)*normal;\n#endif\nw=modelMatrix*w;vW=w.xyz;vG=mat3(modelMatrix)*vG;gl_Position=projectionMatrix*viewMatrix*w;}`;
const fs=String.raw`precision highp float;uniform sampler2D luz;uniform float t,esc,noite;uniform vec3 olho;§EX§varying vec3 vP,vN,vC,vW,vG;varying vec2 vL;varying float vM;${RU}
void main(){float m=floor(vM+.5);vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;vec3 a=abs(n);vec2 q=a.y>.7?vP.xz:a.x>a.z?vec2(vP.z,vP.y):vec2(vP.x,vP.y);vec3 c=pow(vC,vec3(2.2));vec3 L=texture2D(luz,vL).rgb;L=L*L*esc;L+=MINL*exp(-L*7.);float br=0.,rg=1.;
if(m==1.){float f=floor(q.y/.19),o=h1(vec2(f,3.))*1.4;float k=floor((q.x+o)/1.3);float g=fb(vec2(q.x*2.2+k*9.,q.y*26.+f*5.))*.6+fb(vec2(q.x*9.,q.y*70.+f))*.4;c*=(.80+.34*g)*(.86+.26*h1(vec2(f,k)));c*=1.-.55*max(ju(q.y,.19,.0012),ju(q.x+o,1.3,.0012));br=.10;}
else if(m==2.){c*=.90+.2*fb(q*2.6)+.05*ns(q*60.);c*=1.-.28*max(ju(q.x+.3,.6,.0016),ju(q.y+.3,.6,.0016));br=.14;}
else if(m==3.){c*=1.-.32*max(ju(q.x,.3,.0022),ju(q.y,.3,.0022));br=.16;}
else if(m==4.){vec2 g=a.y>.7?vec2(vP.x,vP.z):q.yx;c*=.72+.52*(fb(vec2(g.x*1.8+floor(vC.r*50.),g.y*22.))*.65+fb(vec2(g.x*7.,g.y*75.))*.35);br=.05;}
else if(m==5.){c*=.88+.18*ns(q*vec2(210.,190.))+.06*fb(q*9.);}
else if(m==6.){br=.42;c*=.75;}
else if(m==7.){float s=h1(floor(q*170.)),s2=ns(q*44.);c*=.86+.26*s2;c=mix(c,vec3(.09,.07,.06),step(.93,s)*.75);c=mix(c,vec3(.85,.8,.74),step(s,.06)*.6);br=.12;}
else if(m==8.){c*=.75+.5*ns(q*24.);L*=1.12;}
else if(m==9.){c*=.62+.62*fb(vec2(q.x*26.+q.y*22.,(q.x-q.y)*3.));}
else if(m==10.){c*=.82+.3*ns(q*9.)+.12*h1(floor(q*30.));}
else if(m==11.){c*=.62+.7*fb(q*1.7)+.25*ns(q*14.);}
else if(m==12.){c*=.965+.05*fb(q*.8);if(a.y<.5)c*=1.-.24*ju(vP.y,ANDAR,.012);}
else if(m==14.){gl_FragColor=vec4(tom(vec3(.80,.79,.765)*(.93+.07*ns(q*.8))),1.);return;}
else if(m==15.){gl_FragColor=vec4(pow(c*1.1,vec3(1./2.2)),1.);return;}
vec3 v=normalize(olho-vW),N=normalize(vG)*(m==8.&&!gl_FrontFacing?-1.:1.),R=reflect(-v,N);float fr=pow(1.-max(dot(v,N),0.),4.);
if(m==13.){vec2 w=vP.xz;float o=ns(w*3.+t*.5)+ns(w*5.-t*.7);N=normalize(vec3((ns(w*4.+t*.6)-.5)*.16,1.,(ns(w*4.2-t*.5+9.)-.5)*.16));R=reflect(-v,N);fr=pow(1.-max(dot(v,N),0.),3.);c=mix(vec3(.03,.36,.46),vec3(.10,.58,.66),o*.5);c+=pow(1.-abs(o-1.),14.)*.22;gl_FragColor=vec4(tom(mix(c*(L*.6+.3),ceu(R),.12+.6*fr)),1.);return;}
if(m==16.){vec3 e=DENTRO?vec3(.62,.66,.68)*L*.9:ceu(R)*(.42+.5*fr);float id=h1(floor(vec2(vP.x+vP.z*1.7,vP.y/ANDAR)*vec2(.62,1.)));if(!DENTRO){e=mix(e*.8+.02,e,.6);if(id>.80)e+=vec3(1.,.70,.36)*(.30+.35*noite)*(.6+.5*ns(q*3.));}gl_FragColor=vec4(tom(e),1.);return;}
if(m==17.){c=CHAO;br=0.;}
vec3 o=c*L+br*(.12+.88*fr)*(DENTRO?vec3(.95,.93,.9)*(L*.5+.25)*(.6+.6*smoothstep(-.2,.9,R.y)):ceu(R)*(.4+.6*L));if(m==6.)o+=pow(max(R.y,0.),6.)*.25*L;gl_FragColor=vec4(tom(o),1.);NEBLINA}`;
const mat=(tex,h,dentro,ex)=>{ex=ex||{};return new THREE.ShaderMaterial({uniforms:Object.assign({luz:{value:tex},esc:{value:h.luz||2.6},t:U.t,noite:{value:0},olho:{value:new THREE.Vector3()},_:{value:0}},ex.u||{}),defines:{DENTRO:dentro?'true':'false',ANDAR:'2.86',MINL:dentro?'.34':'0.',CHAO:ex.chao||'c',NEBLINA:ex.neb||''},extensions:{derivatives:true},side:THREE.DoubleSide,vertexShader:vs,fragmentShader:fs.replace("§EX§",ex.d||'')});};
const le=(b,i=0)=>{const n=new DataView(b).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)));let o=4+n;const al=v=>v+((4-v%4)%4);h.p=new Int16Array(b,o,h.nv*3);o+=al(h.nv*6);h.n=new Int8Array(b,o,h.nv*4);o+=h.nv*4;h.c=new Uint8Array(b,o,h.nv*4);o+=h.nv*4;h.u=new Uint16Array(b,o,h.nv*2);o+=h.nv*4;h.i=h.i32?new Uint32Array(b,o,h.ni):new Uint16Array(b,o,h.ni);o+=al(h.ni*(h.i32?4:2));h.v=new Float32Array(b,o,h.vd*4);return h;};
const geo=(h,a,b)=>{const g=new THREE.BufferGeometry();if(!h.A){const P=new Float32Array(h.nv*3);for(let i=0;i<P.length;i++)P[i]=h.p[i]*h.s;const il=new THREE.InterleavedBuffer(h.n,4);h.A={position:new THREE.BufferAttribute(P,3),normal:new THREE.InterleavedBufferAttribute(il,3,0,true),cor:new THREE.BufferAttribute(h.c,4,true),luv:new THREE.BufferAttribute(h.u,2,true)};h.I=new THREE.BufferAttribute(h.i,1);}for(const k in h.A)g.setAttribute(k,h.A[k]);g.setIndex(h.I);g.setDrawRange(a,b-a);g.computeBoundingSphere();return g;};
const VI=()=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,uniforms:{olho:{value:new THREE.Vector3()}},vertexShader:`attribute vec3 no;varying vec3 vW,vN;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=mat3(modelMatrix)*no;gl_Position=projectionMatrix*viewMatrix*w;}`,fragmentShader:`precision highp float;uniform vec3 olho;varying vec3 vW,vN;${RU}void main(){vec3 v=normalize(olho-vW),n=normalize(vN);float f=pow(1.-abs(dot(v,n)),3.);vec3 r=reflect(-v,n);float s=smoothstep(.62,.64,fract((vW.x+vW.z)*.7+vW.y*.7))*smoothstep(.80,.78,fract((vW.x+vW.z)*.7+vW.y*.7));gl_FragColor=vec4(mix(vec3(.72,.86,.90),vec3(1.),f*.6+s*.4),.13+.5*f+.03*s);}`});
const vidro=(h,m,quais)=>{const P=[],N=[],I=[];for(let i=0;i<h.vd;i+=4){if(!quais.includes(h.v[i*4+3]))continue;const b=P.length/3,q=[0,1,2,3].map(k=>new THREE.Vector3(h.v[(i+k)*4],h.v[(i+k)*4+1],h.v[(i+k)*4+2])),n=q[1].clone().sub(q[0]).cross(q[3].clone().sub(q[0])).normalize();q.forEach(v=>{P.push(v.x,v.y,v.z);N.push(n.x,n.y,n.z);});I.push(b,b+1,b+2,b,b+2,b+3);}if(!I.length)return new THREE.Group();const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('no',new THREE.Float32BufferAttribute(N,3));g.setIndex(I);return new THREE.Mesh(g,m);};
return {U,RU,mat,le,geo,vidro,VI};})();
