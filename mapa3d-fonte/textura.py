# textura, cor e vidro de todos os predios: janela com sala e cortina atras, reflexo de ceu e cidade, parede com grao e escorrido, cor mais viva. Roda antes do predio_todos.py e do protege.py
import re
M='../mapa3d/'
FX=r'''vec3 refle(vec3 R){vec3 c=ceu(vec3(R.x,max(R.y,.004),R.z));float a=atan(R.z,R.x)*14.,k=floor(a),h=.015+.15*pow(h1(vec2(k,2.)),2.2)+.05*h1(vec2(floor(a*2.7),5.));if(R.y<h){float l=h1(vec2(k,9.));vec3 b=mix(vec3(.30,.33,.38),vec3(.62,.56,.50),l);vec2 w=fract(vec2(a*9.,R.y*150.));b*=1.-.35*step(.35,w.x)*step(.4,w.y);b=mix(b,c,.34);if(noite>0.){vec3 n=vec3(.05,.055,.08)+vec3(1.,.72,.38)*step(.35,w.x)*step(.4,w.y)*step(.72,h1(floor(vec2(a*9.,R.y*150.))))*.55;b=mix(b,n,noite);}c=mix(b,c,smoothstep(h-.006,h,R.y));}return R.y<0.?mix(c,mix(vec3(.34,.35,.30),vec3(.03,.032,.04),noite),smoothstep(0.,-.10,R.y)):c;}
vec3 sala(vec3 v,vec3 N,float y,vec3 L){vec3 T=normalize(vec3(-N.z,0.,N.x)),d=-v;float u=dot(vW,T),du=dot(d,T),dn=max(-dot(d,N),.05),W=3.1,D=4.2;float cu=floor(u/W),cy=floor(y/ANDAR);vec2 id=vec2(cu,cy);float h=h1(id+3.7),h2=h1(id*1.7+9.);float x=u-cu*W,z=y-cy*ANDAR;float tx=(du>0.?W-x:-x)/(abs(du)<.001?.001*sign(du+1e-6):du),ty=(d.y>0.?ANDAR-.28-z:-z)/(abs(d.y)<.001?.001*sign(d.y+1e-6):d.y),tz=D/dn;ty=max(ty,0.);float t=min(tx,min(ty,tz));vec3 p=vec3(x+du*t,z+d.y*t,dn*t);vec3 c;vec3 pa=mix(vec3(.72,.66,.57),vec3(.62,.66,.68),h);if(t==tz){c=pa;c=mix(c,vec3(.30,.22,.16),step(abs(p.x-1.1-h),.55)*step(p.y,.85));c=mix(c,mix(vec3(.18,.28,.38),vec3(.62,.38,.22),h2),step(abs(p.x-1.1-h),.38)*step(abs(p.y-1.55),.26));}else if(t==ty)c=d.y>0.?vec3(.80,.78,.73):mix(vec3(.40,.28,.18),vec3(.55,.50,.44),step(.5,h2));else c=pa*.86;float ac=step(mix(.72,.46,noite),h2);float q=exp(-p.z*.42);vec3 o=c*L*(.16+.34*q);o=mix(o,c*mix(vec3(1.,.74,.44),vec3(1.,.92,.80),h)*(.55+.75*smoothstep(4.2,0.,length(p-vec3(1.55,2.3,2.)))),ac*mix(.28,1.,noite));if(noite>0.)o=mix(o,o*.25,noite*(1.-ac));float cx=x/W,lg=.07+.17*h*h,cor=max(1.-smoothstep(lg-.01,lg,cx),smoothstep(1.-lg,1.-lg+.01,cx));cor=max(cor,step(.95,h1(id+21.)));float pr=.80+.20*sin(u*46.+sin(u*9.)*2.);o=mix(o,mix(vec3(.66,.63,.58),vec3(.50,.46,.42),h2)*pr*(min(L,vec3(1.05))*.34+ac*noite*vec3(.55,.40,.24)+.03),cor*.92);return o;}
'''
for f in ('creta/planta.js','zafira/planta.js'):
    s=open(M+f).read()
    if 'vec3 refle(' in s: 
        a=s.index('vec3 refle('); b=s.index('\nvoid main(){float m=floor(vM+.5)'); s=s[:a]+FX.rstrip('\n')+s[b:]; open(M+f,'w').write(s); print(f,'atualizado'); continue
    def tr(a,b,n=1):
        global s; assert s.count(a)==n,(f,s.count(a),a[:70]); s=s.replace(a,b)
    tr('\nvoid main(){float m=floor(vM+.5)','\n'+FX.rstrip('\n')+'\nvoid main(){float m=floor(vM+.5)')
    # janela
    i=s.index('if(m==16.){'); j=s.index('return;}',i)+8
    s=s[:i]+'''if(m==16.){if(DENTRO){gl_FragColor=vec4(tom(vec3(.62,.66,.68)*L*.9),1.);return;}vec2 pc=floor(vec2(vP.x+vP.z*1.7,vP.y/ANDAR)*vec2(.62,1.));float id=h1(pc);vec3 Nv=normalize(N+vec3(id-.5,(h1(pc+4.)-.5)*.6,.5-id)*.035+(vec3(ns(vP.xy*.9+vP.z),ns(vP.zy*.9+5.),ns(vP.yx*.9+9.))-.5)*.035);vec3 Rv=reflect(-v,Nv);float f2=.27+.68*pow(1.-max(dot(v,Nv),0.),3.2);vec3 e=mix(sala(v,N,vP.y-BASE,clamp(L,vec3(.25),vec3(1.5))),refle(Rv)*vec3(.94,1.,1.04)*1.06,f2*(1.-.45*noite));float sg=max(dot(Rv,normalize(vec3(-.72,.44,.54))),0.);e+=(vec3(1.,.82,.58)*(pow(sg,420.)*6.+pow(sg,26.)*.30))*(1.-noite);gl_FragColor=vec4(tom(e),1.);NEBLINA return;}'''+s[j:]
    # parede: grao, escorrido de chuva, junta
    i=s.index('else if(m==12.){'); j=s.index('}',s.index('ju(vP.y,ANDAR',i))+1
    s=s[:i]+'''else if(m==12.){float pt=1.-smoothstep(40.,190.,distance(olho,vW));c*=.93+.09*fb(q*.55)+pt*(.10*(ns(q*31.)-.5)+.07*(ns(q*83.)-.5));if(a.y<.5){float es=ns(vec2(q.x*2.3,q.y*.10))*ns(vec2(q.x*9.,q.y*.35));c*=1.-.16*smoothstep(.42,.9,es);c*=1.-.26*ju(vP.y-BASE,ANDAR,.012);}br=.03;}
else if(m==0.&&!DENTRO){float pt=1.-smoothstep(30.,120.,distance(olho,vW));c*=.96+.05*fb(q*.9)+pt*.06*(ns(q*47.)-.5);br=.035;}'''+s[j:]
    tr("ANDAR:'2.86'","BASE:'0.',ANDAR:'2.86'")
    # cor mais viva por fora
    tr("if(m==6.)o+=pow(max(R.y,0.),6.)*.25*L;gl_FragColor=vec4(tom(o),1.);","if(m==6.)o+=pow(max(R.y,0.),6.)*.25*L;if(!DENTRO){float lu=dot(o,vec3(.3,.59,.11));o=max(mix(vec3(lu),o,1.16),0.);o*=mix(vec3(1.),vec3(1.05,1.,.95),smoothstep(.25,1.1,lu)*(1.-noite));o*=mix(vec3(1.),vec3(.95,.99,1.07),(1.-smoothstep(.02,.35,lu))*(1.-noite));}gl_FragColor=vec4(tom(o),1.);")
    open(M+f,'w').write(s); print(f,'ok')
# ---- mapa da cidade: mesmo reflexo nos vidros e parede mais rica
p=M+'cidade/cidade.js'; s=open(p).read()
if '/*tx2*/' not in s:
    a="sk=mix(vec3(.13,.14,.14)+.10*cSol,sk,smoothstep(-.22,.03,R.y)); }"; n=s.count(a); print('mapa, shaders',n); assert n>=1
    s=s.replace(a,a[:-2]+" /*tx2*/ float az=atan(R.z,R.x)*14., ak=floor(az), ah=.015+.16*pow(fract(sin(ak*12.99)*4375.8),2.2)+.05*fract(sin(floor(az*2.7)*78.23)*4375.8); vec2 aw=fract(vec2(az*9.,R.y*150.)); vec3 pb=mix(vec3(.33,.36,.41),vec3(.66,.60,.53),fract(sin(ak*37.7)*4375.8))*(1.-.33*step(.35,aw.x)*step(.4,aw.y)); sk=mix(mix(pb,sk,.35),sk,max(smoothstep(ah-.006,ah,R.y),step(R.y,0.))); }")
    a="gl_FragColor.rgb=mix(gl_FragColor.rgb,cc*cc*(3.-2.*cc),.30);"; n=s.count(a); print('cor',n)
    s=s.replace(a,a+" float lu=dot(gl_FragColor.rgb,vec3(.3,.59,.11)); gl_FragColor.rgb=mix(vec3(lu),gl_FragColor.rgb,1.14); gl_FragColor.rgb*=1.-pa*.13*smoothstep(.5,.85,texture2D(gT,vec2((vZ.x+vZ.z)/5.1,vZ.y/61.)).b);")
    open(p,'w').write(s)
