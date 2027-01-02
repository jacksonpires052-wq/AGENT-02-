# v75: predios separados (Creta, Zafira e /dentro/) com ceu de fim de tarde, nuvem que anda e faz sombra, ar com profundidade e textura de perto. O mapa da cidade nao muda.
M='../mapa3d/'
def tr(t,a,b,n=1): assert t.count(a)==n,(t.count(a),a[:90]); return t.replace(a,b)
AR=r'''uniform float tn;
const vec3 SOLD=vec3(-.7187,.4392,.5390);
vec3 ar(vec3 d){float s=max(dot(normalize(vec3(d.x,0.,d.z)+1e-5),normalize(vec3(SOLD.x,0.,SOLD.z))),0.);vec3 c=mix(vec3(.76,.81,.89),vec3(1.,.83,.63),.22+.78*s*s);return mix(c,vec3(.085,.085,.125),noite);}
float nuv(vec2 q){vec2 w=q+vec2(tn*.006,tn*.0025);float a=${CL?'fb(w*1.5+ns(w*3.)*.35)':'fb(w*1.5+fb(w*2.6)*.5)'};return smoothstep(.46,.70,a);}
float sombN(vec2 p){vec2 w=p*.0052+vec2(tn*.018,tn*.0075);return smoothstep(.50,.78,${CL?'ns(w*1.3)':'ns(w)*.65+ns(w*2.3+4.)*.35'});}
vec3 ceuB(vec3 d){float y=max(d.y,0.),s=max(dot(d,SOLD),0.);vec3 h=ar(d);
vec3 c=mix(mix(vec3(.56,.72,.90),vec3(.24,.44,.74),smoothstep(.05,.75,y)),h,exp(-y*5.5));
c+=vec3(1.,.72,.42)*(pow(s,7.)*.20+pow(s,60.)*.30)*(1.-.3*y);
vec2 q=d.xz/(y+.16);float f=smoothstep(.015,.16,y);
if(f>0.){float n=nuv(q),n2=nuv(q+normalize(SOLD.xz)*.16);float lz=clamp(.62+(n-n2)*1.5,0.,1.);vec3 k=mix(vec3(.60,.64,.74),vec3(1.,.95,.87),lz);k+=vec3(.30,.19,.08)*pow(s,5.)*(1.-n*.6);c=mix(c,k,n*f*.88);}
c+=vec3(1.,.93,.78)*smoothstep(.9990,.9996,s)*.9;
if(noite>0.){vec3 k=pow(tom(ceu(vec3(d.x,max(d.y,.001),d.z))),vec3(1.));k=mix(k,ar(d),exp(-y*7.)*.7);float n=nuv(q)*f;k=mix(k,vec3(.10,.10,.15),n*.55);c=mix(c,k,noite);}
return c;}'''
for P in ('creta','zafira'):
    f=M+P+'/planta.js'; t=open(f).read()
    t=tr(t,"return pow(clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.),vec3(1./2.2));}`;","return pow(clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.),vec3(1./2.2));}\n"+AR.replace('\\','\\\\')+"`;\n// ar com profundidade: azula longe da luz, doura perto do sol; a sombra das nuvens anda por cima\nconst NB='gl_FragColor.rgb*=1.-.30*(1.-noite)*sombN(vW.xz+vW.y*vec2(1.6,-1.2));vec3 dv=vW-olho;float dl=length(dv),ne=1.-exp(-dl*dl/722500.);gl_FragColor.rgb=mix(gl_FragColor.rgb,ar(dv/dl),ne);';")
    t=tr(t,'const RU=`','const CL=innerWidth<760;   // celular: conta mais curta\nconst RU=`')
    t=tr(t,"t:U.t,noite:U.noite,luzN","t:U.t,tn:U.t,noite:U.noite,luzN")
    t=tr(t,"uniforms:{noite:U.noite,den:","uniforms:{noite:U.noite,tn:U.t,den:")
    t=tr(t,"return {U,RU,mat","return {U,RU,NB,mat")
    # parede: relevo fino iluminado pelo sol, encardido onde a luz nao chega
    t=tr(t,"c*=1.-.26*ju(vP.y-BASE,ANDAR,.012);}br=.03;}","c*=1.-.26*ju(vP.y-BASE,ANDAR,.012);}{${CL?'':'float pr=1.-smoothstep(14.,90.,distance(olho,vW));vec2 e=vec2(.35,.5);float r=(ns(q*26.)-ns(q*26.+e))*.55+(ns(q*71.)-ns(q*71.+e))*.45;c*=1.+pr*.34*r;'}float lu=dot(L,vec3(.33));c*=mix(vec3(1.),vec3(.90,.86,.80),(1.-smoothstep(.05,.55,lu))*(.45+.55*ns(q*.9))*(1.-noite));}br=.03;}")
    open(f,'w').write(t)
    f=M+P+'/index.html'; h=open(f).read(); h=tr(h,'planta.js?v=5','planta.js?v=6'); h=tr(h,'<script src="predio.js?v=8">','<script src="../cor.js?v=1"></script><script src="predio.js?v=9">'); open(f,'w').write(h)
import re
for f in ('creta/predio.js','zafira/predio.js','dentro/dentro.js'):
    t=open(M+f).read()
    t=tr(t,"const NB='float ne=1.-exp(-pow(distance(olho,vW)/620.,2.));gl_FragColor.rgb=mix(gl_FragColor.rgb,mix(vec3(.86,.80,.78),vec3(.075,.07,.095),noite),ne);';","const NB=ZM.NB;")
    t=tr(t,"uniforms:{noite:ZM.U.noite},vertexShader:'varying vec3 d;","uniforms:{noite:ZM.U.noite,tn:ZM.U.t},vertexShader:'varying vec3 d;")
    t=tr(t,"gl_FragColor=vec4(tom(ceu(vec3(n.x,max(n.y,.001),n.z))*1.05),1.);}","gl_FragColor=vec4(ceuB(n),1.);}")
    t=tr(t,'fora.add(ceu);','ceu.renderOrder=9; fora.add(ceu);')   # por ultimo: nao pinta ceu atras do predio
    if f[0]=='d':
        t=tr(t,"Object.assign({noite:ZM.U.noite,olho:","Object.assign({noite:ZM.U.noite,tn:ZM.U.t,olho:")
        # gramado em volta: verde de verdade, com mancha e fio perto da camera
        t=tr(t,"vec3(.53,.60,.36)*(.9+.2*fb(vW.xz*.03))","vec3(.40,.50,.27)*(.84+.32*fb(vW.xz*.03))")
        t=tr(t,"vec3(.55,.62,.37)*(.72+l*.55)*(.9+.2*fb(vW.xz*.11)),smoothstep(.07,.14,sa)*.55*step(c.b,c.r));}","mix(vec3(.36,.47,.23),vec3(.56,.56,.33),smoothstep(.42,.72,fb(vW.xz*.035)))*(.72+l*.55)*(.82+.24*fb(vW.xz*.16)+.22*(1.-smoothstep(30.,170.,distance(olho,vW)))*ns(vW.xz*3.7)),smoothstep(.06,.13,sa)*.82*step(c.b,c.r));}")
    else: t=tr(t,'vec3(.105,.18,.055)*(.75+.5*fb(vW.xz*.05))','mix(vec3(.085,.135,.045),vec3(.15,.155,.065),smoothstep(.42,.72,fb(vW.xz*.03)))*(.75+.5*fb(vW.xz*.09))'); t=tr(t,"ren.setClearColor(0xe9e3da);","ren.setClearColor(0xe9e3da); if(self.COR){COR.liga(ren);COR.botao();}")
    open(M+f,'w').write(t)
f=M+'dentro/index.html'; h=open(f).read(); h=tr(h,'creta/planta.js?v=5','creta/planta.js?v=6'); h=tr(h,'dentro.js?v=15','dentro.js?v=16'); open(f,'w').write(h)
print('ok')
