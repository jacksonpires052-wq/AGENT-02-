# telhado dos predios e lojas (o que nao e casa): cobertura baixa de duas aguas, mureta e laje no lugar da foto borrada
import sys
p=sys.argv[1]; s=open(p).read()
def troca(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
# forma: as faces de telhado que ficavam achatadas viram um telhado baixo de duas aguas (sem vertice novo, sem fresta)
troca("rh=casa*min(aS.x,aS.y)*.5*.34*step(1.5,position.y);","alto=step(17.,aS.w*.5), nc=(1.-casa)*step(.5,aF), rh=min(aS.x,aS.y)*.5*mix(nc*mix(.07,.05,alto),.34,casa)*step(1.5,position.y);")
troca("float bx_=be*step(p0.y,1.5)*.15; if(casa<.5&&aF>.5&&normal.y>.5) normal=vec3(0.,1.,0.);","float bx_=be*step(p0.y,1.5)*.15; if(nc>.5&&normal.y>.5) normal=normalize(vec3(normal.x*.17,1.,normal.z*.17));")
troca("vU=(abs(normal.x)>.5?q.y:q.x);","vU=(abs(normal.x)>.5?q.y:q.x); if(casa<.5&&normal.y>.5) vM=vec2(q.y,aS.y*.5);")
# cor: de perto telha ondulada, metalica ou de barro; de longe volta a foto
a=s.index("else if(vN.y>.5&&fR>.5){"); b=s.index(" float pt=1.-smoothstep(1400.",a); velho=s[a:b]
novo="""else if(vN.y>.5){ float pj=1.-smoothstep(1300.,2600.,vD), sd=vS_.y; vec3 q=c; if(fR>.5){ q=texture2D(txf,vec2((vQ.x+15000.)/32000.,1.-(vQ.z+18500.)/32000.),2.*pj).rgb*1.22; if(pj<.99){ vec2 d=(vQ.xz-dO)/dS; float e=min(min(d.x,1.-d.x),min(d.y,1.-d.y)), k=dK*smoothstep(0.,.06,e); vec3 q2=mix(q,texture2D(det,vec2(d.x,1.-d.y)).rgb,k); q=mix(q2,q,pj); } }
        if(pj>.01){ vec2 hp=vec2(vS_.x,vM.y)*.5, lp=vec2(vU,vM.x), ap=abs(lp); float gx=step(hp.x,hp.y-.01), ao=gx>.5?lp.y:lp.x, de=gx>.5?ap.x:ap.y, tp=fract(sd*19.7), nr=1.-smoothstep(160.,520.,vD), lz=dot(q,vec3(.33)); vec3 m;
          float b=min(hp.x-ap.x,hp.y-ap.y), rc=vS_.z>17.?min(min(hp.x,hp.y)*.34,3.2):.75; if(b>rc){ float barro=step(tp,.24)*step(vS_.z,17.), met=step(.72,tp); m=barro>.5?mix(vec3(.55,.34,.25),vec3(.45,.29,.22),fract(sd*7.3)):met>.5?mix(vec3(.80,.81,.80),vec3(.66,.72,.75),fract(sd*5.1)):mix(vec3(.60,.59,.56),vec3(.46,.45,.43),fract(sd*3.7));
            vec2 ch=vec2(floor(ao/1.1),floor(de/2.4)); float hh=fract(sin(dot(ch,vec2(12.99,78.23))+sd*91.)*4375.5); m*=1.+mix(.3,1.,nr)*(hh-.5)*mix(.17,.07,met); m=mix(m,vec3(.86,.89,.88),step(.965,hh)*(1.-barro)*.7);
            m*=1.+nr*(.13*sin(ao*mix(6.28/.36,6.28/.62,met))-.12*step(.94,fract(de/2.4))); m=mix(m,m*1.18,(1.-smoothstep(.18,.34,de))*(1.-met*.5)); m*=.72+.28*smoothstep(rc,rc+.5,b); }
          else { m=mix(vec3(.60,.59,.56),vec3(.50,.50,.49),tp); m*=1.-.34*(1.-smoothstep(.0,.9,b-.28)); m=mix(m,vec3(.84,.83,.79),1.-smoothstep(.24,.34,b)); }
          float gd=smoothstep(28.,70.,min(hp.x,hp.y)*2.); m=mix(m,q*m/max(dot(m,vec3(.33)),.2),.16+.34*gd); c=mix(mix(c,q,.72),m,pj); } else c=mix(c,q,.72); }"""
s=s[:a]+novo+s[b:]
open(p,'w').write(s)
