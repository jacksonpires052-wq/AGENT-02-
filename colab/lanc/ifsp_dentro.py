# IFSP por dentro. NAO ha planta do interior divulgada: salas, biblioteca, laboratorios e oficinas sao desenho ilustrativo.
import math,random,numpy as np
import lanc as L, publico as U
from lanc import *
V1=(.07,.27,.15); V2=(.37,.60,.40); W_=(.88,.89,.88); IN=(.93,.92,.88); CZ=(.34,.36,.38); MD=(.72,.55,.38); PI_=(.66,.64,.60); AZ=(.18,.38,.60); LAR=(.88,.50,.20); CO_=(V2,AZ,LAR,(.72,.26,.22),(.90,.76,.30),(.44,.38,.60))
BD=((0,1.05,V1),(1.05,2.45,W_),(2.45,99,V2))
def parede(c,eixo,p,a,b,z0,z1,vaos=(),fora=0,e=.1,ki=IN):      # parede no plano x=p ou y=p, de a ate b; vaos (u0,u1,peitoril,topo,'v' ou 'p'); fora = lado de fora (-1/1) ou 0
    bx=lambda u0,u1,q0,q1,h0,h1,k,f:c.cx(*((q0,q1,u0,u1) if eixo=='x' else (u0,u1,q0,q1)),h0,h1,k,LISO,f); lados='xX' if eixo=='x' else 'yY'; fim='yYzZ' if eixo=='x' else 'xXzZ'
    def peda(u0,u1,h0,h1):
        if u1-u0<.01 or h1-h0<.01: return
        if not fora: bx(u0,u1,p-e,p+e,h0,h1,ki,lados+fim); return
        bx(u0,u1,p-e,p+e,h0,h1,ki,(lados[0] if fora>0 else lados[1])+fim)
        for d0,d1,k in BD:
            g0,g1=max(h0,z0+d0),min(h1,z0+d1)
            if g1-g0>.01: bx(u0,u1,p-e,p+e,g0,g1,k,lados[1] if fora>0 else lados[0])
    u=a
    for (u0,u1,s,t,tp) in sorted(vaos):
        peda(u,u0,z0,z1); peda(u0,u1,z0,z0+s); peda(u0,u1,z0+t,z1); u=u1
        P=lambda q,h:(p,q,h) if eixo=='x' else (q,p,h)
        if tp=='v':
            c.vidro(P(u0,z0+s),P(u1,z0+s),P(u1,z0+t),P(u0,z0+t)); n=max(1,round((u1-u0)/1.1))
            for i in range(n+1): q=u0+(u1-u0)*i/n; bx(max(u0,q-.03),min(u1,q+.03),p-.05,p+.05,z0+s,z0+t,(.94,.94,.93),lados+fim)
            bx(u0,u1,p-.05,p+.05,z0+t-.06,z0+t,(.94,.94,.93),lados+'z'); bx(u0-.05,u1+.05,p-e-.04,p+e+.04,z0+s-.05,z0+s,(.72,.73,.72),lados+'zZ')
        else:
            for q in (u0,u1): bx(q-.05,q+.05,p-e-.02,p+e+.02,z0,z0+t,(.30,.47,.36) if not fora else CZ,lados+fim)
            bx(u0,u1,p-e-.02,p+e+.02,z0+t-.06,z0+t,(.30,.47,.36) if not fora else CZ,lados+'z')
    peda(u,b,z0,z1)
def jans(a,b,w=2.7,g=.9,s=1.12,t=2.35):
    n=max(1,int((b-a+g)/(w+g))); f=(b-a-n*w)/(n+1); return [(a+f+i*(w+f),a+f+i*(w+f)+w,s,t,'v') for i in range(n)]
def luzes(c,l,x0,x1,y0,y1,z,p=300,d=4.):                        # luminaria de teto em calha
    nx,ny=max(1,round((x1-x0)/d)),max(1,round((y1-y0)/d))
    for i in range(nx):
        for j in range(ny): x,y=x0+(x1-x0)*(i+.5)/nx,y0+(y1-y0)*(j+.5)/ny; c.cx(x-.65,x+.65,y-.14,y+.14,z-.07,z-.01,(1.,.99,.95),LISO,'xXyYz'); l.luz.append((x,y,z-.35,p*.5,(1.,.95,.86),.5))
def cad(c,x,y,z,a,k):                                          # cadeira virada para a
    with U.em(c,x,y,z,a):
        c.cx(-.2,.2,-.2,.2,.43,.47,k,LISO,'xXyYZ'); c.cx(-.2,.2,-.22,-.18,.55,.9,k,LISO,'xXyYZ'); [c.cx(u-.012,u+.012,-.2,.2,0,.43,CZ,INOX,'xX') for u in (-.18,.18)]; c.cx(-.012,.012,-.21,-.19,.47,.56,CZ,INOX,'yY')
def mesa(c,x0,x1,y0,y1,z,h=.74,k=(.90,.86,.78)):
    c.cx(x0,x1,y0,y1,z+h-.04,z+h,k,LISO); [c.cx(u-.025,u+.025,v-.025,v+.025,z,z+h-.04,CZ,INOX,'xXyY') for u in (x0+.06,x1-.06) for v in (y0+.06,y1-.06)] if x1-x0>.8 else [c.cx(u-.02,u+.02,y0+.03,y1-.03,z,z+h-.04,CZ,INOX,'xX') for u in (x0+.06,x1-.06)]
def pc(c,x,y,z,s=1):                                           # monitor e teclado; s = lado da cadeira em y
    c.cx(x-.27,x+.27,y-.015,y+.015,z+.14,z+.48,(.08,.09,.10),LISO); c.cx(x-.25,x+.25,*sorted((y+s*.016,y+s*.02)),z+.17,z+.46,(.34,.58,.80),LISO,'y' if s<0 else 'Y'); c.cx(x-.04,x+.04,y-.05,y+.05,z,z+.15,(.1,.1,.11),LISO,'xXyYZ'); c.cx(x-.2,x+.2,*sorted((y+s*.16,y+s*.3)),z,z+.02,(.15,.15,.16),LISO,'xXyYZ')
def lousa(c,x0,x1,y,s,z):                                      # lousa branca e tela na parede y, olhando para s
    c.cx(x0,x1,*sorted((y,y+s*.04)),z+.9,z+2.15,(.97,.97,.96),LISO); c.cx(x0-.04,x1+.04,*sorted((y,y+s*.06)),z+.84,z+.9,(.6,.62,.63),INOX); c.cx(x0-.04,x1+.04,*sorted((y,y+s*.03)),z+2.15,z+2.2,(.6,.62,.63),INOX)
def sala(c,x0,x1,y0,y1,z,s,rd):                                # aula: lousa na parede y, lado s
    ly=y0+.1 if s>0 else y1-.1; lousa(c,x0+2.4,x1-2.4,ly,s,z); mesa(c,x0+1.1,x0+2.6,*sorted((ly+s*1.2,ly+s*1.9)),z); cad(c,x0+1.85,ly+s*.85,z,0 if s>0 else math.pi,CO_[1]); k=CO_[rd.randrange(3)]
    n=int((x1-x0-2)/1.55); m=int((abs(y1-y0)-4.2)/1.35)
    for i in range(n):
        for j in range(m): x=x0+1.6+i*(x1-x0-3.2)/max(1,n-1); y=ly+s*(3.3+j*1.35); mesa(c,x-.33,x+.33,y-.23,y+.23,z); cad(c,x,y+s*.5,z,math.pi if s>0 else 0,k)
def planta(c,x,y,z,rd): c.torno(x,y,[(.26,z),(.34,z+.5),(.30,z+.5)],(.88,.86,.82),LISO,10); [c.folha((x,y,z+.45),(math.cos(a),math.sin(a),1.1),1.+rd.random()*.4,.2,.35,(.22,.42,.18),3) for a in np.linspace(0,5.4,7)]
def telhado(c,x0,x1,y0,y1,H):
    c.cx(x0-.1,x1+.1,y0-.1,y1+.1,H-.12,H,(.80,.81,.80),LISO,'xXyY'); c.cx(x0,x1,y0,y1,H-.55,H-.45,(.86,.87,.86),LISO,'Z'); n=max(3,round((x1-x0)/6))
    for i in range(n): a,b=x0+.6+(x1-x0-1.2)*i/n,x0+.6+(x1-x0-1.2)*(i+1)/n; c.cx(a+.1,b-.1,y0+.7,(y0+y1)/2-.5,H-.45,H-.25,(.90,.91,.90),LISO,'xXyYZ'); c.cx(a+.1,b-.1,(y0+y1)/2+.5,y1-.7,H-.45,H-.25,(.90,.91,.90),LISO,'xXyYZ')
def bloco_a(l,c):
    rd=random.Random(5); x0,x1,y0,y1=-23,13,-52,-28; h=3.7; ya,yb=-42,-38; F=.06; PO=lambda u:(u-.65,u+.65,0,2.3,'p')
    c.cx(x0,x1,y0,y1,-9,F,PI_,PORC,'xXyYZ')
    # laje do andar de cima com o vao da escada (x -9..-6.4, y -49.2..-42.4)
    z2=h+F; ex0,ex1,ey0,ey1=-9.,-6.4,-49.2,-42.3
    for a,b,d,e in ((x0,ex0,y0,y1),(ex1,x1,y0,y1),(ex0,ex1,y0,ey0),(ex0,ex1,ey1,y1)): c.cx(a,b,d,e,z2-.25,z2,PI_,PORC,'Z'); c.cx(a,b,d,e,z2-.25,z2,(.94,.94,.92),LISO,'z')
    c.cx(ex0,ex1,ey0,ey1,z2-.25,z2,IN,LISO,'') ; c.cx(ex0-.01,ex0,ey0,ey1,z2-.25,z2,IN,LISO,'X'); c.cx(ex1,ex1+.01,ey0,ey1,z2-.25,z2,IN,LISO,'x'); c.cx(ex0,ex1,ey1,ey1+.01,z2-.25,z2,IN,LISO,'y')
    N=22
    for i in range(N): q=ey1-(i+1)*(ey1-ey0)/N; zz=F+(i+1)*h/N; c.cx(ex0+.1,ex1-.1,q,q+(ey1-ey0)/N+.02,zz-.17,zz,(.74,.73,.70),PORC,'xXyYzZ'); c.cx(ex0+.1,ex1-.1,q+(ey1-ey0)/N-.03,q+(ey1-ey0)/N+.021,zz-.01,zz+.004,V2,LISO,'YZ')
    for x in (ex0+.08,ex1-.08):
        for a,b in zip(range(0,N,3),[*range(3,N,3),N]):
            ya_,yb_=ey1-a*(ey1-ey0)/N,ey1-b*(ey1-ey0)/N; c.cil(x,ya_,.02,F+a*h/N,F+a*h/N+1.,CZ,INOX,6)
        c.tubo([(x,ey1,F+1.),(x,ey0,z2+1.)],.03,CZ,INOX,8)
    def guarda(ax,ay,bx,by):
        c.tubo([(ax,ay,z2+1.05),(bx,by,z2+1.05)],.03,CZ,INOX,8); n=max(1,round(math.hypot(bx-ax,by-ay)/.16))
        for i in range(n+1): x,y=ax+(bx-ax)*i/n,ay+(by-ay)*i/n; c.cx(x-.012,x+.012,y-.012,y+.012,z2,z2+1.05,CZ,INOX,'xXyY')
    guarda(ex1,ey0,ex1,ey1); guarda(ex0,ey1,ex1,ey1); guarda(ex0,ey0,ex0,ey1)
    for k in (0,1):
        z=F+k*h; t=z+h-.25 if k==0 else z+h+.15; ht=t-z
        fr=lambda a,b:jans(a,b); S=[*fr(-22.5,-11.5),*fr(1.5,12.5)]; S+= [(-7.6,-2.4,0,2.6,'p'),(-10.4,-8.,.1,2.6,'v'),(-2.,.4,.1,2.6,'v')] if k==0 else [*fr(-10.5,.5)]
        parede(c,'y',y1,x0,x1,z,t,S,1); parede(c,'y',y0,x0,x1,z,t,[*fr(-22.5,-11.5),*fr(-10.5,.5),*fr(1.5,12.5)],-1)
        for x,s in ((x0,-1),(x1,1)): parede(c,'x',x,y0,y1,z,t,[*fr(-51.5,-42.5),(-41.,-39.,0 if (k==1 and s<0) else .9,2.4,'p' if (k==1 and s<0) else 'v'),*fr(-37.5,-28.5)],s)
        # corredor e divisoes
        parede(c,'y',ya,x0,-11,z,t,[PO(-13.),PO(-21.)]); parede(c,'y',ya,1,x1,z,t,[PO(3.)]); parede(c,'y',yb,x0,-11,z,t,[PO(-13.),(-20.5,-15.,1.,2.4,'v')]); parede(c,'y',yb,1,x1,z,t,[PO(3.),(5.,11.,1.,2.4,'v')])
        for x in (-11,1): parede(c,'x',x,y0,ya,z,t); parede(c,'x',x,yb,y1,z,t)
        c.cx(x0,x1,y0,y1,t-.02,t,(.95,.95,.93),LISO,'z') if k else None
        luzes(c,l,x0,x1,ya,yb,t,260,5.); [luzes(c,l,a,b,d,e,t,320) for a,b,d,e in ((-23,-11,-52,-42),(1,13,-52,-42),(-23,-11,-38,-28),(1,13,-38,-28),(-11,1,-38,-28))]; luzes(c,l,-6.4,1,-52,-42,t,300)
        for x in (-22,12): planta(c,x,-38.7,z,rd)
        for x in (-19,-9,9): 
            for i in range(4): c.cx(x+i*.56-.26,x+i*.56+.26,ya+.1 if x!=-9 else yb-.0,ya+.5 if x!=-9 else yb+.0,z,z+1.8,CO_[0] if i%2 else (.80,.84,.80),LISO,'xXyYZ') if x!=-9 else None
    z=F
    # terreo: biblioteca
    for i in range(5):
        x=-21.9+i*1.9; c.cx(x-.02,x+.02,-31.8,-28.6,z,z+2.,MD,MAD)
        for h_ in (.1,.5,.9,1.3,1.7,2.):
            c.cx(x-.26,x+.26,-31.8,-28.6,z+h_-.02,z+h_,MD,MAD)
            if h_<2:
                for s in (-1,1):
                    y=-31.7
                    while y<-28.9: w=rd.uniform(.12,.3); c.cx(*sorted((x+s*.06,x+s*.24)),y,y+w,z+h_,z+h_+rd.uniform(.2,.32),CO_[rd.randrange(6)] if rd.random()<.75 else (.9,.88,.82),LISO,'xXyYZ'); y+=w+.03
        for y in (-31.8,-28.6): c.cx(x-.26,x+.26,y-.02,y+.02,z,z+2.02,MD,MAD)
    for x in (-20.5,-17.,-13.5):
        mesa(c,x-.9,x+.9,-34.9,-33.9,z); [cad(c,x+u,y,z,a,CO_[1]) for u in (-.45,.45) for y,a in ((-35.3,0),(-33.5,math.pi))]
    # laboratorio de informatica
    for j in range(3):
        y=-50.2+j*2.6; mesa(c,-21.8,-12.2,y-.38,y+.38,z)
        for i in range(7): x=-21.1+i*1.37; pc(c,x,y-.1,z+.74,1); cad(c,x,y+.75,z,math.pi,CO_[2])
    c.cx(-22.8,-22.75,-49.,-46.,z+.9,z+2.1,(.97,.97,.96),LISO)
    sala(c,1,13,-38,-28,z,-1,rd)
    # convivencia: mesas redondas e balcao
    c.cx(5,12.6,-51.2,-50.6,z,z+1.05,V1,LISO); c.cx(4.9,12.7,-51.3,-50.5,z+1.05,z+1.1,(.92,.9,.86),PORC)
    for x in (4.,7.,10.):
        for y in (-48.2,-45.): c.cil(x,y,.05,z,z+.72,CZ,INOX,6,topo=False); c.cil(x,y,.5,z+.72,z+.76,(.93,.91,.86),LISO,16); [cad(c,x+.8*math.cos(a),y+.8*math.sin(a),z,a+math.pi/2,CO_[(int(x)+i)%3]) for i,a in enumerate((.4,2.,3.5,5.1))]
    # hall: recepcao, bancos, mural
    c.cx(-.6,0,-35.5,-31.5,z,z+1.05,V2,LISO); c.cx(-.7,.1,-35.6,-31.4,z+1.05,z+1.1,(.92,.9,.86),PORC); pc(c,-.3,-33.5,z+1.1,1); 
    for y in (-35.5,-32.5): c.cx(-10.7,-10.2,y-1.,y+1.,z+.42,z+.48,MD,MAD); [c.cx(-10.65,-10.25,y+u-.03,y+u+.03,z,z+.42,CZ,INOX,'xXyY') for u in (-.8,.8)]
    c.cx(-10.9,-10.86,-36.8,-30.,z+1.1,z+2.4,(.78,.62,.44),LISO); 
    for i in range(9): y=-36.4+i*.7; c.cx(-10.86,-10.85,y,y+.45,z+1.3+(i%2)*.1,z+1.95+(i%3)*.1,((.97,.97,.95),CO_[i%6])[i%2],LISO,'X')
    planta(c,-10.4,-29.,z,rd); planta(c,.4,-29.,z,rd); planta(c,.3,-43.,z,rd)
    z=z2
    for a,b,d,e,s in ((-23,-11,-52,-42,1),(1,13,-52,-42,1),(-23,-11,-38,-28,-1),(1,13,-38,-28,-1)): sala(c,a,b,d,e,z,s,rd)
    for x in (-8.5,-5,-1.5): mesa(c,x-.9,x+.9,-32.6,-31.6,z); [cad(c,x+u,y,z,a,CO_[2]) for u in (-.45,.45) for y,a in ((-33.,0),(-31.2,math.pi))]
    telhado(c,x0,x1,y0,y1,2*h+.85)
def bloco_b(l,c,zb):
    rd=random.Random(9); x0,x1,y0,y1=-28,28,-3,25; z=zb; t=z+3.55; PO=lambda u,w=.65:(u-w,u+w,0,2.3,'p')
    c.cx(x0,x1,y0,y1,-9,z,(.60,.59,.57),LISO,'xXyY'); c.cx(x0,x1,y0,y1,z-.1,z,(.58,.58,.56),PORC,'Z')
    parede(c,'y',y0,x0,x1,z,t,[*jans(-27.5,-3.5),(-1.5,1.5,0,2.5,'p'),*jans(3.5,27.5)],-1); parede(c,'y',y1,x0,x1,z,t,jans(-27.5,27.5),1)
    for x,s in ((x0,-1),(x1,1)): parede(c,'x',x,y0,y1,z,t,[*jans(-2.5,8.5),(10.2,11.8,.9,2.4,'v'),*jans(13.5,24.5)],s)
    parede(c,'y',9,x0,-3,z,t,[PO(-6.,1.),(-24,-10,1.,2.4,'v')]); parede(c,'y',9,3,x1,z,t,[PO(6.,1.),(10,24,1.,2.4,'v')]); parede(c,'y',13,x0,x1,z,t,[PO(-22.),PO(-4.),PO(5.),PO(22.),(-19,-10,1.,2.4,'v'),(9,18,1.,2.4,'v')])
    for x in (-3,3): parede(c,'x',x,y0,9,z,t)
    parede(c,'x',0,13,y1,z,t); c.cx(x0,x1,y0,y1,t-.02,t,(.95,.95,.93),LISO,'z')
    luzes(c,l,x0,x1,9,13,t,280,6.); luzes(c,l,-3,3,-3,9,t,280,5.)
    for a,b,d,e in ((-28,-3,-3,9),(3,28,-3,9),(-28,0,13,25),(0,28,13,25)): luzes(c,l,a,b,d,e,t,380,5.)
    # escada do patio
    for i in range(20): q=-3-(20-i)*.32; zz=(i+1)*z/20; c.cx(-3,3,q,q+.34,0 if i<2 else zz-.5,zz,(.70,.69,.66),PORC,'xXyYzZ'); c.cx(-3,3,q-.005,q+.04,zz-.02,zz+.004,(.86,.74,.30),LISO,'yZ')
    for x in (-2.95,2.95): c.tubo([(x,-9.4,1.),(x,-3.1,z+1.)],.035,CZ,INOX,8); [c.cil(x,-9.4+i*1.26,.022,i*z/5,i*z/5+1.,CZ,INOX,6) for i in range(6)]
    # oficina: bancadas, tornos e armarios
    faixa=(.92,.78,.24)
    for i in range(4):
        for j in range(2):
            x=-24.5+i*5.2; y=-.2+j*5.; c.cx(x-1.7,x+1.7,y-.95,y-.89,z,z+.006,faixa,LISO,'Z'); c.cx(x-1.7,x+1.7,y+.89,y+.95,z,z+.006,faixa,LISO,'Z')
            c.fofo(x-1.2,x+1.2,y-.35,y+.35,z,z+.75,(.32,.48,.42),LISO,.05); c.fofo(x-1.2,x-.55,y-.3,y+.3,z+.75,z+1.35,(.30,.46,.40),LISO,.06); c.cx(x-.55,x+1.15,y-.16,y+.16,z+.78,z+.88,(.66,.67,.68),INOX); c.fofo(x+.75,x+1.1,y-.2,y+.2,z+.86,z+1.2,(.32,.48,.42),LISO,.04); c.cx(x-.1,x+.25,y-.28,y+.2,z+.88,z+1.,(.5,.52,.54),INOX); c.cx(x-.5,x+.9,y-.37,y-.35,z+1.,z+1.5,(.62,.74,.78),ESP)
    # eletrica: bancadas com painel
    for i in range(4):
        for j in range(2):
            x=7.+i*5.2; y=.4+j*4.6; mesa(c,x-1.5,x+1.5,y-.45,y+.45,z,.86,(.40,.52,.46)); c.cx(x-1.4,x+1.4,y-.03,y+.03,z+.95,z+1.7,(.84,.85,.84),LISO)
            for q in range(5):
                u=x-1.1+q*.55; [c.cx(u-.16,u+.16,*sorted((y+s*.03,y+s*.07)),z+1.05,z+1.25,CO_[(q+j)%6],LISO) for s in (-1,1)]; [c.cx(u-.12,u+.12,*sorted((y+s*.03,y+s*.05)),z+1.38,z+1.56,(.10,.12,.14),LISO) for s in (-1,1)]
            for u in (-.8,.8):
                for s in (-1,1): c.cil(x+u,y+s*.85,.17,z+.58,z+.63,CO_[2],LISO,12); c.cil(x+u,y+s*.85,.03,z,z+.58,CZ,INOX,6,topo=False)
    # laboratorio de ciencias
    for i in range(4):
        x=-24.5+i*6.3; c.cx(x-.6,x+.6,15.4,22.6,z,z+.86,(.86,.88,.88),LISO); c.cx(x-.68,x+.68,15.3,22.7,z+.86,z+.91,(.20,.22,.24),PORC); c.cx(x-.06,x+.06,16.4,21.6,z+1.25,z+1.29,(.8,.82,.82),INOX); [c.cil(x,y,.02,z+.9,z+1.3,CZ,INOX,6) for y in (16.4,19,21.6)]
        for q in range(8): y=16.5+q*.7; c.cil(x+(-.3 if q%2 else .3),y,.06,z+.91,z+1.08+.05*(q%3),((.55,.80,.86),(.86,.62,.40),(.62,.84,.58))[q%3],LISO,10,r1=.035)
        for y in (16.2,17.8,19.4,21.): [c.cil(x+s*1.05,y,.17,z+.58,z+.63,CO_[1],LISO,12) for s in (-1,1)]; [c.cil(x+s*1.05,y,.03,z,z+.58,CZ,INOX,6,topo=False) for s in (-1,1)]
    lousa(c,-20,-12,24.9,-1,z)
    # criacao e prototipos: mesas grandes, computadores
    for i in range(4):
        x=4.+i*6.2; mesa(c,x-1.3,x+1.3,16.,18.,z); mesa(c,x-1.3,x+1.3,21.,22.,z); [pc(c,x+u,21.6,z+.74,-1) for u in (-.6,.6)]; [cad(c,x+u,20.5,z,0,CO_[1]) for u in (-.6,.6)]; [cad(c,x+u,y,z,a,CO_[2]) for u in (-.7,.7) for y,a in ((15.5,0),(18.5,math.pi))]
        c.fofo(x-.3,x+.3,16.8,17.4,z+.74,z+1.25,(.16,.18,.20),LISO,.03); c.cx(x-.22,x+.22,16.79,16.8,z+.82,z+1.17,CO_[i],LISO,'y')
    for x in (-27,27): planta(c,x,11,z,rd)
    for i in range(10): c.cx(-9+i*.6,-8.45+i*.6,12.45,12.9,z,z+1.8,CO_[0] if i%2 else (.80,.84,.80),LISO,'xXyYZ') if -9+i*.6<-5.2 else None
    telhado(c,x0,x1,y0,y1,z+4.2)
def patio(l,c):                                                 # piso de placas, roda de danca, bancos e canteiros na frente da porta
    rd=random.Random(21); arc=lambda r,n=40:[(-5+r*math.cos(a),-24.2+r*math.sin(a)*.74) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
    l.op.append(('g',(-26,-27.9,16,-19.3),1.2,(176,170,160))); l.op.append(('g',(-33,-9.5,33,-6),1.2,(176,170,160)))
    for r,k in ((5.0,(58,96,70)),(4.7,(226,214,186)),(3.9,(206,126,74)),(3.6,(236,224,198)),(2.1,(74,118,86)),(1.8,(236,224,198))): l.pol(arc(r),k)
    for i in range(16):
        a,b=2*math.pi*i/16,2*math.pi*(i+.5)/16; l.pol([(-5+r*math.cos(t),-24.2+r*math.sin(t)*.74) for r,t in ((2.2,a),(3.5,a),(3.5,b),(2.2,b))],(206,126,74) if i%2 else (58,96,70))
    def banco(x,y,v=0):
        w=1.1; f=(lambda a,b,d,e,z0,z1,k,m:c.cx(*((x+d,x+e,y+a,y+b) if v else (x+a,x+b,y+d,y+e)),z0,z1,k,m)); f(-w,w,-.24,-.13,.43,.48,MD,MAD); f(-w,w,-.09,.02,.43,.48,MD,MAD); f(-w,w,.06,.17,.43,.48,MD,MAD); f(-w,w,.20,.24,.56,.68,MD,MAD); f(-w,w,.22,.26,.74,.86,MD,MAD)
        for u in (-.85,.85): f(u-.03,u+.03,-.22,.24,0,.43,CZ,INOX); f(u-.03,u+.03,.23,.27,.43,.88,CZ,INOX)
    def canteiro(x0,x1,y0,y1):
        for a,b,d,e in ((x0,x1,y0,y0+.12),(x0,x1,y1-.12,y1),(x0,x0+.12,y0,y1),(x1-.12,x1,y0,y1)): c.cx(a,b,d,e,0,.5,(.74,.72,.68),PORC)
        c.cx(x0+.1,x1-.1,y0+.1,y1-.1,.3,.42,(.20,.14,.09),LISO,'Z'); n=int((x1-x0)/.55)
        for i in range(n):
            x=x0+.35+(x1-x0-.7)*i/max(1,n-1); y=(y0+y1)/2+rd.uniform(-.12,.12); g=rd.uniform(.8,1.2)
            for t in np.linspace(0,5.4,7): c.folha((x,y,.4),(math.cos(t),math.sin(t),1.3),rd.uniform(.5,.85),.13,.45,(.20*g,.40*g,.15*g),3)
            if i%2: c.torno(x,y,[(.05,.95),(.09,1.02),(.03,1.1)],rd.choice(((.90,.32,.22),(.96,.78,.25),(.92,.90,.86))),LISO,8)
    for x in (-20.5,-13.8,3.2,9.6): canteiro(x-1.7,x+1.7,-27.3,-26.3)
    for x in (-17.2,6.4): banco(x,-26.6)
    for x in (-24,15): canteiro(x-.5,x+.5,-25.5,-20.5)
    for x in (-14.5,4.5,9.5,-19.5): c.cil(x,-20.2,.16,0,.9,(.34,.36,.38),INOX,14); c.cil(x,-20.2,.18,.9,.95,(.88,.74,.30),LISO,14)
    for x in (-12,2):                                               # postes do patio
        c.cil(x,-20.2,.06,0,4.2,CZ,INOX,10); c.cx(x-.5,x+.5,-20.3,-20.1,4.15,4.27,CZ,INOX); c.cx(x-.45,x+.45,-20.28,-20.12,4.13,4.15,(1.,.96,.86),LISO,'z'); l.luz.append((x,-20.6,3.9,900,(1.,.84,.60),.25))
    for x in (-9.5,-5,-.5): l.luz.append((x,-27.3,3.0,260,(1.,.86,.64),.3))
def ifspp():
    U.AB[0]=2; G=U.gente; U.gente=lambda c,x,y,z,rd:G(Cena() if abs(x+5)<7.5 and abs(y+24.5)<4 else c,x,y,z,rd); l=U.ifsp(); U.gente=G; U.AB[0]=0; l.n='ifspp'; l.interno=1; c=l.laz; bloco_a(l,c); bloco_b(l,c,3.2); patio(l,c); return l
L.P['ifspp']=ifspp
