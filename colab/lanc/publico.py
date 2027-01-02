# obras da cidade em 3D: nova rodoviaria (projeto divulgado pela Prefeitura em 26/12/2022 e foto da obra de 29/07/2026) e campus do IFSP (foto de abril de 2026).
# posicao tirada do satelite. Estudo ilustrativo: nao e o projeto executivo.
import math,random,numpy as np
import lanc as L
from lanc import *
BR_=(.84,.81,.75); CC_=(.62,.60,.57); BG=(.74,.66,.53); ESC=(.16,.17,.18); FO=(.44,.33,.24); TR=(.66,.61,.54); MT=(.50,.52,.54)
AB=[0]                                                             # 1 = versao para andar por dentro
def vidraca(c,ax,ay,bx,by,z0,z1,mod=1.5,cor=(.30,.30,.30),porta=()):        # pele de vidro com montantes brancos
    w=math.hypot(bx-ax,by-ay); ux,uy=(bx-ax)/w,(by-ay)/w; nx,ny=uy,-ux; N=np.broadcast_to([nx,ny,0.],(2,2,3)); P=lambda u,z,d=0:(ax+ux*u+nx*d,ay+uy*u+ny*d,z); m=max(1,round(w/9))
    if AB[0]:                                                     # vidro de verdade, com vao de porta
        C_=sorted({0.,w,*[v for p in porta for v in p]}); dp=lambda u:any(a<=u<=b for a,b in porta)
        for a,b in zip(C_,C_[1:]):
            d=dp((a+b)/2); zb=z0+2.7 if d else z0; c.vidro(P(a,zb),P(b,zb),P(b,z1),P(a,z1)); c.ret([[P(a,zb-.06,.02),P(b,zb-.06,.02)],[P(a,zb+.06,.02),P(b,zb+.06,.02)]],cor,LISO,N)
            if not d: c.ret([[P(a,z0+1.05,.03),P(b,z0+1.05,.03)],[P(a,z0+1.15,.03),P(b,z0+1.15,.03)]],cor,LISO,N)
        for i in range(round(w/3)+1):
            u=min(max(w*i/round(w/3),.06),w-.06); zb=z0+2.7 if dp(u) else z0; c.ret([[P(u-.05,zb,.05),P(u+.05,zb,.05)],[P(u-.05,z1,.05),P(u+.05,z1,.05)]],cor,LISO,N)
        for p in porta:
            for u in p: c.ret([[P(u-.07,z0,.06),P(u+.07,z0,.06)],[P(u-.07,z0+2.7,.06),P(u+.07,z0+2.7,.06)]],(.20,.21,.22),LISO,N)
        return
    for i in range(m): a,b=w*i/m,w*(i+1)/m; c.ret([[P(a,z0),P(b,z0)],[P(a,z1),P(b,z1)]],VID,ESP,N)
    n=max(1,round(w/mod))
    for i in range(n+1): u=min(max(w*i/n,.06),w-.06); c.ret([[P(u-.05,z0,.07),P(u+.05,z0,.07)],[P(u-.05,z1,.07),P(u+.05,z1,.07)]],cor,LISO,N)
    for z in (z0+1.1,): c.ret([[P(0,z-.05,.08),P(w,z-.05,.08)],[P(0,z+.05,.08),P(w,z+.05,.08)]],cor,LISO,N)
def laje(c,x0,x1,y0,y1,z,e=.9,cor=BR_,forro=FO,topo=TR):          # viga clara na beirada, forro de madeira embaixo, piso em cima
    c.cx(x0,x1,y0,y1,z-e,z,cor,LISO,'xXyY'); c.cx(x0,x1,y0,y1,z-e,z,topo,PORC,'Z'); c.cx(x0,x1,y0,y1,z-e,z,forro,MAD if forro is FO else LISO,'z')
def cacho(c,x,y,z,nx,ny,rd,n=5):                                   # planta que cai da laje
    for _ in range(n):
        g=rd.uniform(.75,1.25); d=(nx*.55+rd.uniform(-.5,.5),ny*.55+rd.uniform(-.5,.5),rd.uniform(.0,.5)); c.folha((x+rd.uniform(-.9,.9)*abs(ny),y+rd.uniform(-.9,.9)*abs(nx),z),d,rd.uniform(.9,2.1),rd.uniform(.22,.42),rd.uniform(.5,1.25),(.34*g,.44*g,.16*g),4)
def gente(c,x,y,z,rd):
    k=rd.choice(((.20,.28,.44),(.66,.24,.20),(.86,.84,.80),(.22,.38,.30),(.80,.60,.28),(.30,.30,.34))); p=rd.choice(((.14,.16,.22),(.34,.30,.26),(.22,.26,.36))); h=rd.uniform(.93,1.05)
    for a in (-.09,.09): c.torno(x+a,y+a*.6,[(.07,z),(.085,z+.78*h),(.05,z+.84*h)],p,LISO,6)
    c.torno(x,y,[(.15,z+.8*h),(.20,z+1.1*h),(.19,z+1.36*h),(.07,z+1.47*h)],k,LISO,8,.62); c.torno(x,y,[(.05,z+1.45*h),(.10,z+1.56*h),(.105,z+1.66*h),(.02,z+1.75*h)],rd.choice(((.55,.38,.28),(.70,.52,.40),(.36,.24,.18))),LISO,8)
def onibus(c,x,y,z,g,cor):                                      # rodoviario: carroceria arredondada, vidro corrido, saia, farol, ar e rodas
    with em(c,x,y,z,g):
        fx=tuple(min(1,v*.55+.02) for v in cor) if min(cor)>.6 else (.90,.89,.86); az=(.16,.32,.56) if min(cor)>.6 else fx
        c.fofo(-1.28,1.28,-6.3,6.3,.42,3.45,cor,LISO,.28); c.fofo(-.85,.85,-3.2,1.2,3.4,3.72,(.80,.80,.79),LISO,.10)
        for s in (-1,1):
            N=np.broadcast_to([s,0.,0.],(2,2,3)); f=lambda a,b,z0,z1,k,mat=LISO,d=1.292: c.ret([[(s*d,a,z0),(s*d,b,z0)],[(s*d,a,z1),(s*d,b,z1)]],k,mat,N)
            f(-5.7,5.95,1.62,2.86,VID,ESP,1.30); [f(u-.035,u+.035,1.62,2.86,(.10,.10,.11),LISO,1.312) for u in np.linspace(-5.7,5.95,8)]
            f(-5.9,5.9,1.16,1.44,az); f(-5.9,5.9,1.46,1.54,(.86,.56,.18)); f(-5.9,5.9,.46,.62,(.20,.20,.21)); [f(u,u+1.35,.68,1.08,tuple(v*.93 for v in cor)) for u in (-2.6,-1.1,.4)]
            N=np.broadcast_to([0.,s,0.],(2,2,3)); c.ret([[(-1.08,s*6.312,1.5 if s>0 else 2.0),(1.08,s*6.312,1.5 if s>0 else 2.0)],[(-1.08,s*6.312,3.12),(1.08,s*6.312,3.12)]],VID,ESP,N)
            for q in (-.95,.95): c.ret([[(q-.2,s*6.316,.82),(q+.2,s*6.316,.82)],[(q-.2,s*6.316,1.06),(q+.2,s*6.316,1.06)]],(.98,.95,.84) if s>0 else (.78,.10,.08),LISO,N)
            for w in (-4.1,-2.9,3.9):
                A=np.linspace(0,2*math.pi,15); [c.ret([[(s*1.05,w,.5)]*15,[(s*(1.318+e),w+rr*math.cos(a),.5+rr*math.sin(a)) for a in A]] if 0 else [[(s*(1.318+e),w+ri*math.cos(a),.5+ri*math.sin(a)) for a in A],[(s*(1.318+e),w+rr*math.cos(a),.5+rr*math.sin(a)) for a in A]],k,LISO,np.broadcast_to([s,0.,0.],(2,15,3))) for ri,rr,e,k in ((.01,.50,0,(.07,.07,.075)),(.01,.27,.012,(.66,.67,.68)))]
def dentro_rodo(l,c,F_,S1,S2):
    # por dentro: NAO ha projeto de interior divulgado. Saguao, bilheterias, lojas, praca de alimentacao e embarque em desenho ilustrativo.
    PI_=(.84,.82,.78); MD=(.66,.48,.31); CZ=(.34,.36,.38); AZ1=(.16,.36,.60); LAR=(.90,.48,.16); VD_=(.30,.54,.38); cores=(AZ1,LAR,VD_,(.72,.24,.22),(.90,.74,.28),(.42,.34,.58)); rd=random.Random(7)
    def banco(x,y,z,n=4,v=0):
        for s in (-1,1):
            for i in range(n):
                u=(i-(n-1)/2)*.62
                if v: a=(x+s*.05,x+s*.55,y+u-.27,y+u+.27); e=(x-.05,x+.05,y+u-.27,y+u+.27)
                else: a=(x+u-.27,x+u+.27,y+s*.05,y+s*.55); e=(x+u-.27,x+u+.27,y-.05,y+.05)
                c.cx(*(min(a[:2]),max(a[:2]),min(a[2:]),max(a[2:])),z+.40,z+.47,AZ1,LISO,'xXyYZ'); c.cx(*e,z+.5,z+.95,AZ1,LISO,'xXyYZ')
        u=n*.31; c.cx(*((x-.04,x+.04,y-u,y+u) if v else (x-u,x+u,y-.04,y+.04)),z+.32,z+.38,CZ,INOX); [c.cx(*((x-.25,x+.25,y+s*u*.8-.03,y+s*u*.8+.03) if v else (x+s*u*.8-.03,x+s*u*.8+.03,y-.25,y+.25)),z,z+.34,CZ,INOX,'xXyY') for s in (-1,1)]
    def planta_(x,y,z): c.torno(x,y,[(.34,z),(.44,z+.55),(.38,z+.55)],(.88,.86,.82),LISO,10); [c.folha((x,y,z+.5),(math.cos(a),math.sin(a),1.1),1.1+rd.random()*.5,.2,.35,(.22,.42,.18),3) for a in np.linspace(0,5.4,7)]
    def loja(x0,x1,y0,y1,z,cor,lado):                               # box com balcao, prateleira e faixa de cor (sem nome nem marca)
        s={'x':-1,'X':1}[lado]; fx=x1 if s>0 else x0; bx=x0 if s>0 else x1
        c.cx(min(bx,bx+s*.15),max(bx,bx+s*.15),y0,y1,z,z+3.2,BR_,LISO); [c.cx(x0,x1,y-.06,y+.06,z,z+3.2,BR_,LISO) for y in (y0,y1)]; c.cx(x0,x1,y0,y1,z+3.2,z+3.3,BR_,LISO); c.cx(min(fx,fx+s*.12),max(fx,fx+s*.12),y0,y1,z+2.55,z+3.25,cor,LISO)
        c.cx(*sorted((fx-s*.9,fx-s*.3)),y0+.3,y1-1.3,z,z+1.05,MD,MAD); c.cx(*sorted((fx-s*.95,fx-s*.25)),y0+.25,y1-1.25,z+1.05,z+1.1,(.92,.9,.86),PORC)
        for h in (.9,1.5,2.1):
            c.cx(*sorted((bx+s*.15,bx+s*.5)),y0+.2,y1-.2,z+h,z+h+.04,MD,LISO); y=y0+.35
            while y<y1-.5: w=rd.uniform(.14,.34); c.cx(*sorted((bx+s*.2,bx+s*.42)),y,y+w,z+h+.04,z+h+rd.uniform(.2,.42),cores[rd.randrange(6)] if rd.random()<.6 else (.9,.88,.84),LISO,'xXyYZ'); y+=w+.05
        l.luz.append(((x0+x1)/2,(y0+y1)/2,z+2.9,220,(1.,.88,.70),.3))
    def piso_(x0,x1,y0,y1,z): c.cx(x0,x1,y0,y1,z-.2,z,PI_,PORC,'xXyYzZ')
    for z in (F_,): piso_(-51,-17,-37,37,z); piso_(17,51,-37,37,z); piso_(-17,17,15,37,z)
    piso_(-51.9,51.9,10,38,S2); c.cx(-52,52,9.8,10,S2,S1,(.86,.85,.82),LISO,'yY'); c.cx(-52,52,10,38,S1-.5,S1-.3,(.90,.90,.88),LISO,'z')
    for z in (F_+.05,F_+6.05):                                        # colunas e luz de teto em linha
        for s in (-1,1):
            for x in (26,42):
                for y in (-28,-14,0,14,30): c.cil(s*x,y,.34,z-.05,z+5.1,(.93,.92,.89),LISO,12); c.cil(s*x,y,.37,z-.05,z+.25,CZ,INOX,12)
            for x in (22,34,46): c.cx(s*x-.09,s*x+.09,-35,36,z+4.86,z+4.92,(1.,.98,.93),LISO,'xXyYz'); l.luz+=[(s*x,y,z+4.6,520,(1.,.93,.80),.6) for y in (-28,-12,4,20,32)]
        l.luz+=[(x,26,z+4.6,520,(1.,.93,.80),.6) for x in (-10,0,10)]
    for x in range(-48,49,12): c.cx(x-4,x+4,23.9,24.1,S1-.56,S1-.5,(1.,.98,.93),LISO,'xXyYz'); l.luz+=[(x,17,S1-.9,520,(1.,.94,.82),.6),(x,31,S1-.9,520,(1.,.94,.82),.6)]
    # elevadores: um em cada ala, do embarque ao terraco
    for s in (-1,1):
        x=s*34; c.cx(x-1.5,x+1.5,18.6,21.6,S2,F_+15.9,(.88,.87,.84),LISO,'xXyYZ')
        for z in (S2,F_,F_+6.02,F_+12.92): c.cx(x-.62,x-.01,18.52,18.6,z,z+2.25,(.66,.67,.68),INOX,'xXyZ'); c.cx(x+.01,x+.62,18.52,18.6,z,z+2.25,(.66,.67,.68),INOX,'xXyZ'); c.cx(x-.78,x+.78,18.5,18.58,z+2.25,z+2.55,CZ,LISO); c.cx(x+.85,x+.99,18.5,18.58,z+1.,z+1.3,(.15,.16,.17),LISO)
    # terreo: bilheterias no fundo, lojas dos lados, bancos, totem
    for i in range(8):
        x=-14.4+i*3.6+1.8-1.8+.9; c.cx(x-1.6,x+1.6,30.2,30.9,F_,F_+1.05,MD,MAD); c.cx(x-1.65,x+1.65,30.1,31.,F_+1.05,F_+1.1,(.93,.92,.88),PORC); c.cx(x-.05+1.7,x+.05+1.7,30.2,33,F_,F_+2.4,BR_,LISO); c.cx(x-.35,x+.35,30.7,30.76,F_+1.15,F_+1.6,(.12,.14,.16),ESP)
    c.cx(-17,17,29.9,30.2,F_+2.6,F_+3.5,AZ1,LISO); c.cx(-17,17,33,33.15,F_,F_+4.9,(.90,.89,.85),LISO)
    for s in (-1,1):
        for i,y in enumerate((-33,-25,-17,-9,-1,7)): loja(*sorted((s*50.6,s*46.4)),y,y+7,F_,cores[(i+(s>0)*3)%6],'x' if s>0 else 'X'); 
        for y in (-24,-8,6): banco(s*30,y,F_,5,1); banco(s*38,y+4,F_,5,1); planta_(s*34,y+2,F_)
        c.cx(s*24-.45,s*24+.45,-20.1,-19.9,F_,F_+2.3,(.14,.17,.20),LISO); c.cx(s*24-.38,s*24+.38,-20.13,-20.1,F_+.7,F_+2.2,(.30,.56,.78),LISO,'y'); planta_(s*20,-34,F_); planta_(s*48,-35.6,F_)
    # primeiro andar: praca de alimentacao
    z=F_+6.02
    for s in (-1,1):
        for i,y in enumerate((-33,-25,-17,-9,-1,7)): loja(*sorted((s*50.6,s*46.4)),y,y+7,z,cores[(i*5+1+(s>0))%6],'x' if s>0 else 'X')
        for x in (22.5,30,37.5):
            for y in (-32,-25,-18,-11,-4,3,10):
                X=s*x+rd.uniform(-.4,.4); c.cil(X,y,.05,z,z+.72,CZ,INOX,5,topo=False); c.cil(X,y,.48,z+.72,z+.76,(.93,.91,.86),LISO,12)
                for a in (0,1.57,3.14,4.71): u,v=X+.82*math.cos(a),y+.82*math.sin(a); k=cores[(int(y)+int(x))%5]; c.cx(u-.21,u+.21,v-.21,v+.21,z+.43,z+.48,k,LISO,'xXyYZ'); c.cx(u-.17,u+.17,v-.17,v+.17,z,z+.43,CZ,INOX,'xXyY') if 0 else c.cx(u-.03,u+.03,v-.03,v+.03,z,z+.43,CZ,INOX,'xXyY'); b=(u+.19*math.cos(a),v+.19*math.sin(a)); c.cx(b[0]-.2*abs(math.sin(a))-.02,b[0]+.2*abs(math.sin(a))+.02,b[1]-.2*abs(math.cos(a))-.02,b[1]+.2*abs(math.cos(a))+.02,z+.5,z+.86,k,LISO,'xXyYZ')
        planta_(s*20,-35.4,z); planta_(s*20,13,z); planta_(s*43,15,z)
    for x in (-12,-6,0,6,12): banco(x,26,z,4); 
    # embarque: bancos, catracas e numero por cima das portas
    for x in range(-46,47,8):
        if abs(abs(x)-34)>3: banco(x,20,S2,5); 
        banco(x,26.5,S2,5)
    for i in range(6):
        x=51-(5.4+i*17.)
        for d in (-1.1,0,1.1): c.cx(x+d-.12,x+d+.12,34.6,35.8,S2,S2+1.,(.70,.71,.72),INOX)
        c.cx(x-2.2,x+2.2,37.5,37.6,S2+2.85,S2+3.5,AZ1,LISO); planta_(x-4.4,36.6,S2); planta_(x+4.4,36.6,S2)
def rodo(ab=0):
    AB[0]=ab
    l=Lote(1.,(0,0),-28.95,((0,0),(-7437,4045)),[(0,0),(1,0),(1,1)]); l.n='rodo'; l.torre=None; l.T=[]; l.dif=False
    a=math.radians(-28.95); inv=lambda x,z:((x+7437)*math.cos(a)+(z-4045)*math.sin(a),-(x+7437)*math.sin(a)+(z-4045)*math.cos(a)); l.terr=[inv(*p) for p in ((-7468,3833),(-7577,3945),(-7586,3965),(-7581,4002),(-7401,4245),(-7247,4147),(-7431,3906))]
    c=Cena(); F_=4.6; S1=F_-5.; S2=F_-9.3; rd=random.Random(4)
    # --- centro comercial em U: duas alas e o fundo
    alas=((-52,-17,-38,38),(17,52,-38,38)); fundo=(-17,17,14,38)
    for x0,x1,y0,y1 in alas:
        for k in (0,1):
            z0,z1=F_+k*6+(.15 if k else .1),F_+(k+1)*6-.9; e=1.2
            for p in ((x0+e,y0+e,x1-e,y0+e),(x1-e,y0+e,x1-e,y1-e),(x1-e,y1-e,x0+e,y1-e),(x0+e,y1-e,x0+e,y0+e)):
                lado=abs(p[0]-p[2])<.1 and abs(p[0])<20; fr=p[1]==p[3] and p[1]<0; L_=abs(p[2]-p[0])+abs(p[3]-p[1]); emenda=lado and (p[3]>p[1])
                # portas: frente, lado do patio e a ligacao com o bloco do fundo
                q=[] if not ab else ([(L_/2-2.2,L_/2+2.2)] if fr and not k else []) if fr else ([(12.,16.4)] if not k else [])+[(52.6,73.)] if lado and emenda else ([(L_-16.4,L_-12.)] if not k else [])+[(L_-73.,L_-52.6)] if lado else []
                vidraca(c,*p,z0,z1,porta=q)
        for x in (x0+.5,x1-.5):
            for y in np.linspace(y0+.5,y1-.5,7): c.cx(x-.28,x+.28,y-.28,y+.28,F_-.2,F_+12,BR_,LISO,'xXyY')
    for k in (0,1): vidraca(c,17,15.2,-17,15.2,F_+k*6+.1,F_+(k+1)*6-.9) if 0 else vidraca(c,-17,15.2,17,15.2,F_+k*6+.1,F_+(k+1)*6-.9,porta=[(14.5,19.5)] if ab and not k else ()); vidraca(c,17,36.8,-17,36.8,F_+k*6+.1,F_+(k+1)*6-.9)
    for x0,x1,y0,y1 in (*alas,fundo): laje(c,x0-(1.5 if x0<0 else 0),x1+(1.5 if x1>0 else 0),y0-(1.5 if y0<0 else 0),y1+1.5,F_+6)
    c.cx(-64,64,-43,-39.4,F_+4.9,F_+6.15,(.90,.88,.83),LISO,'xXyYZ'); c.cx(-64,64,-43,-39.4,F_+4.9,F_+6.15,FO,MAD,'z')                              # a grande linha branca da frente
    for x in (-60,-53,53,60): c.cx(x-.3,x+.3,-41.5,-40.9,F_-3,F_+5,BR_,LISO,'xXyY')
    for x0,x1,y0,y1 in alas: laje(c,x0-(5 if x0<0 else 0),x1+(0 if x1<0 else 5),y0-5,y1+3,F_+12.9,1.1)
    laje(c,-17,17,13,41,F_+12.9,1.1)
    for x0,x1,y0,y1 in ((-52,-18,-38,-34),(18,52,-38,-34),(-56,-53,-36,38),(53,56,-36,38),(-20,-18,-34,12),(18,20,-34,12)):  # jardim no terraco
        for i in range(int((x1-x0)/3.1)+1):
            for j in range(int((y1-y0)/3.1)+1):
                g=rd.uniform(.75,1.2); x,y=min(x0+i*3.1,x1-1.5),min(y0+j*3.1,y1-1.5); (c.torno(x+.9,y+.9,[(1.,F_+12.7),(1.05,F_+13.2),(.05,F_+13.5+.5*g)],(.30*g,.40*g,.15*g),FOLHA,8) if ab else c.fofo(x,x+rd.uniform(1.3,2.8),y,y+rd.uniform(1.3,2.6),F_+12.8,F_+12.9+rd.uniform(.5,1.3),(.30*g,.40*g,.15*g),FOLHA,.2))
    for s in (-1,1):                                                # volumes claros no terraco
        x0,x1=sorted((s*49,s*28)); c.cx(x0,x1,-14,16,F_+12.9,F_+19.5,BG,LISO,'xXyYZ'); c.cx(x0-.15,x1+.15,-14.15,16.15,F_+19.3,F_+19.6,(.62,.56,.47),LISO,'xXyYZ'); [c.cx(x0-.03,x1+.03,-14.03,16.03,F_+12.9+q*1.1-.02,F_+12.9+q*1.1+.02,(.60,.53,.42),LISO,'xXyY') for q in range(1,6)]; [(c.cx(u,u+2.2,-9.,-6.,F_+19.6,F_+20.5,MT,LISO,'xXyYZ'),c.cx(u+.2,u+2.,-8.8,-6.2,F_+20.5,F_+20.56,(.30,.31,.32),LISO,'xXyYZ')) for u in (x0+3,x0+7,x0+11)]; [c.cx(u,u+1.9,3+v*3.2,5.8+v*3.2,F_+19.72,F_+19.8,(.12,.16,.26),LISO,'xXyYZ') for u in np.arange(x0+2,x1-3,2.2) for v in range(3)]
        N=np.broadcast_to([0,-1.,0],(2,2,3)); c.ret([[(x0+2,-14.04,F_+13.2),(x1-2,-14.04,F_+13.2)],[(x0+2,-14.04,F_+15.8),(x1-2,-14.04,F_+15.8)]],VID,ESP,N)
    for i in range(23):                                              # cobertura de laminas brancas sobre a praca
        x=-24+i*48/22; z=F_+18.6-i*.11; c.cx(x-.22,x+.22,-22,20,z-1.0,z,BR_,LISO,'xXyYzZ')
    for y in (-22,20): c.cx(-25,25,y-.35,y+.35,F_+16.,F_+16.9,BR_,LISO,'xXyYzZ')
    for x in (-22.5,22.5):
        for y in (-20,18): c.cx(x-.3,x+.3,y-.3,y+.3,F_+12.8,F_+16.2,BR_,LISO,'xXyY')
    c.cx(-17,17,-38,15,F_-.25,F_,(.70,.67,.62),PORC,'xXyYZ')
    for i in range(0 if ab else 7): c.cx(-19,19,-44-i*.9,-37.9,F_-9,F_-.02-i*.17,(.66,.64,.60),PORC,'xXyYZ')   # escadaria larga da frente
    c.cx(-56,56,-43,-37.9,F_-9,F_-.06,(.66,.64,.60),PORC,'xXyYZ')             # praca interna
    for x0,x1,y0,y1 in ((-7,7,-26,-14),(-7,7,-8,6)): c.fofo(x0,x1,y0,y1,F_,F_+.7,(.30,.36,.16),FOLHA,.25)
    for x in (-13,13):
        for y in (-30,-16,-2,10): c.cil(x,y,.06,F_,F_+4,ESC,INOX,6); l.luz.append((x,y,F_+4.2,700,(1.,.80,.52),.15))
    for k in range(0,103,2):                                        # verde caindo das lajes da frente, dos lados e da praca
        x=-51+k
        if abs(x)>17: cacho(c,x,-43.0 if abs(x)>50 else -42.9,F_+12.95,0,-1,rd,6)
        if k%3==0 and abs(x)<62: cacho(c,x*1.15,-43.,F_+6.2,0,-1,rd,2)
    for y in range(-38,40,2): [cacho(c,sx*57.,y,F_+12.95,sx,0,rd,4) for sx in (-1,1)]; (y<12) and [cacho(c,sx*17.,y,F_+12.95,-sx,0,rd,5) for sx in (-1,1)]
    for _ in range(26): gente(c,rd.choice((rd.uniform(-16,-9),rd.uniform(9,16))) if rd.random()<.6 else rd.uniform(-48,48),rd.uniform(-30,10) if _<15 else rd.uniform(-42.5,-39.5),F_-.0 if _<15 else F_-.05,rd)
    for _ in range(18): gente(c,rd.uniform(-50,50),rd.uniform(40.5,45),S2+.18,rd)
    # --- dois pavimentos embaixo: concreto pre-moldado com janelas em fita; no fundo, o embarque
    for k,(z0,z1) in enumerate(((S1,F_-.3),(S2-16,S1))):
        c.cx(-52,52,-38,38,z0,z1,CC_,LISO,'xXy' if ab and k else 'xXyY')
        for s in (-1,1):
            N=np.broadcast_to([s,0.,0.],(2,2,3))
            for i in range(7):
                y=-36+i*10.4; z=(S1 if k==0 else S2); c.ret([[(s*52.04,y+.6,z+2.2),(s*52.04,y+9.4,z+2.2)],[(s*52.04,y+.6,z+3.7),(s*52.04,y+9.4,z+3.7)]],VID,ESP,N); c.cx(s*52-.25,s*52+.25,y-.25,y+.25,z0,z1,(.58,.57,.55),LISO,'xXyY')
        if k==0: vidraca(c,51,38.1,-51,38.1,S1+.9,F_-1.1,2.)
    vidraca(c,51,38.1,-51,38.1,S2+.1,S1-.9,2.5,porta=[(3.2+i*17.,7.6+i*17.) for i in range(6)] if ab else ())
    for x in np.linspace(-51,51,13): c.cx(x-.3,x+.3,37.7,38.5,S2-16,F_-.2,(.58,.57,.55),LISO,'xXyY')
    c.cx(-54,54,38,46,S2-16,S2+.18,(.72,.70,.66),PORC,'xXyYZ'); laje(c,-56,56,37.5,57,S2+6.2,.7,(.86,.84,.79),FO,(.60,.61,.61)); [c.cx(u-.05,u+.05,37.6,56.9,S2+6.2,S2+6.3,(.50,.51,.52),LISO,'xXZ') for u in np.arange(-55,56,2.5)]; [c.cx(u-1.6,u+1.6,42,53,S2+6.2,S2+6.42,(.58,.64,.66),LISO,'xXyYZ') for u in range(-48,49,12)]; [c.cx(u-.35,u+.35,56.9,57.06,S2+5.62,S2+6.1,(.12,.26,.48),LISO,'xXYzZ') for u in np.arange(-48,49,6)]   # calcada e cobertura das 18 plataformas
    for x in np.linspace(-52,52,10): c.cx(x-.25,x+.25,44,44.5,S2-16,S2+5.5,BR_,LISO,'xXyY'); l.luz.append((float(x),48.,S2+5.2,900,(1.,.88,.68),.2))
    cores=((.86,.86,.85),(.20,.38,.62),(.86,.86,.85),(.70,.18,.14),(.90,.72,.18),(.24,.48,.34))
    for i in range(18):
        x=-51+i*6.; c.cx(x-.08,x+.08,46.2,58,S2+.03,S2+.05,(.95,.90,.66),LISO,'Z')
        if rd.random()<.72 and i<17: onibus(c,x+3.,53.2,S2+.05,0,rd.choice(cores))
    for i in range(-1,2):
        for z in (F_+2.5,F_+8.5): l.luz+=[(s*(34+i*9),-35.,z,1100,(1.,.84,.60),.3) for s in (-1,1)]
    c.cx(-58,58,45.9,78,S2-16,S2+.02,(.74,.72,.69),LISO,'xXyYZ')          # patio dos onibus
    # --- chao
    l.pol([(-130,-225),(140,-225),(140,215),(-130,215)],GR); l.pol([(-62,-60),(62,-60),(62,-38),(-62,-38)],CO); l.via([(-74,-66),(74,-66)],9,AS,True); l.via([(-66,-95),(-66,100)],8,AS,True); l.via([(62,-62),(62,104)],8,AS,True); l.via([(-66,100),(62,104)],8,AS,True); l.ret(-58,78,56,98,AS); l.ret(-62,-60,-22,-46,GR); l.ret(22,-60,62,-46,GR); [l.ret(x,-64.5,x+.9,-60.5,(232,230,222)) for x in np.arange(-7,7,1.7)]
    for y in (82,93): l.vagas(-56,y-2.5,54,y+2.5,2.5,.6)
    l.ret(-58,-110,40,-72,AS); [l.vagas(-54,y-2.5,36,y+2.5,2.5,.62) for y in (-106,-95,-90,-79)]
    l.arv([(0,-20),(-4,0),(5,2)],(.8,1.05)); [i.append(F_) for i in l.I['arl']]; l.fila([(-60,-69),(60,-69)],9); l.fila([(-71,-60),(-71,95)],9); l.fila([(67,-55),(67,98)],9); l.arv([(x,-46) for x in (-50,-40,-28,28,40,50)],(.5,.7),'palma')
    for x in (-50,-25,0,25,50): l.lampada(x,-56,5,900)
    for x in (-40,0,40): l.lampada(x,88,6,900)
    if ab: dentro_rodo(l,c,F_,S1,S2); l.interno=1
    AB[0]=0; l.laz=c; l.w=202; return l
def ifsp():
    l=Lote(1.,(0,0),0.,((0,0),(-7371,3838)),[(-72,-42),(-48,-62),(95,-60),(104,-40),(104,64),(-28,66),(-46,40),(-66,-10)]); l.n='ifsp'; l.torre=None; l.T=[]; l.dif=False
    c=Cena(); V1=(.07,.27,.15); V2=(.37,.60,.40); W_=(.88,.89,.88)
    def bloco(x0,x1,y0,y1,pav,h0=3.7,patio=True):
        H=pav*h0+.5; c.cx(x0,x1,y0,y1,-9,.05,(.60,.59,.57),LISO,'xXyY')
        E=((x0,y1,x1,y1),(x1,y1,x1,y0),(x1,y0,x0,y0),(x0,y0,x0,y1))
        for ax,ay,bx,by in E:
            w=math.hypot(bx-ax,by-ay); ux,uy=(bx-ax)/w,(by-ay)/w; nx,ny=-uy,ux; N=np.broadcast_to([nx,ny,0.],(2,2,3)); P=lambda u,z,d=0:(ax+ux*u+nx*d,ay+uy*u+ny*d,z); m=max(2,round(w/7)); 
            def f(a,b,z0,z1,k,mat=FACH,d=0.): c.ret([[P(a,z0,d),P(b,z0,d)],[P(a,z1,d),P(b,z1,d)]],k,mat,N)
            jan=lambda a,b,z: (f(a-.08,b+.08,z-.08,z+1.28,(.95,.95,.94),LISO,.03),[f(a+q*(b-a)/3+.03,a+(q+1)*(b-a)/3-.03,z,z+1.2,VID,ESP,.05) for q in range(3)],f(a-.15,b+.15,z-.2,z-.08,(.70,.71,.70),LISO,.10))
            if pav==1:                                              # blocos de oficina e laboratorio: faixas corridas
                for z0,z1,k_ in ((0,1.05,V1),(1.05,2.3,W_),(2.3,3.3,V2),(3.3,H,V1)): f(0,w,z0,z1,k_)
                for i in range(m):
                    a=w*(i+.5)/m
                    if i%4==2: f(a-1.1,a+1.1,.03,2.5,(.72,.74,.74),LISO,.04); f(a-1.,a-.03,.06,2.42,(.20,.30,.24),LISO,.06); f(a+.03,a+1.,.06,2.42,(.20,.30,.24),LISO,.06)
                    else: jan(a-1.35,a+1.35,1.12)
                for q in np.arange(1.2,w,1.2): f(q-.012,q+.012,2.3,H,(.05,.20,.11),LISO,.012)
            else:                                                   # bloco A: placas alternadas e janelas em fita
                for k in range(pav):
                    z=k*h0; zt=z+h0+(.5 if k==pav-1 else 0)
                    for i in range(m):
                        a,b=w*i/m,w*(i+1)/m; q=(i+k)%3; f(a,b,z,z+1.05,(V1,W_,V2)[q]); f(a,b,z+1.05,z+2.45,W_); f(a,b,z+2.45,zt,(W_,V2,V1)[q]); f(b-.02,b+.02,z,zt,(.74,.76,.75),LISO,.015)
                        if k==0 and i%5==2: f((a+b)/2-1.7,(a+b)/2+1.7,z+.03,z+2.6,(.80,.81,.80),LISO,.04); [f((a+b)/2-1.6+o*1.08,(a+b)/2-.58+o*1.08,z+.08,z+2.5,VID,ESP,.06) for o in range(3)]
                        else: jan(a+.9,b-.9,z+1.12)
            f(0,w,H-.12,H,(.80,.81,.80),LISO,.08)
        n=max(3,round((x1-x0)/6))
        c.cx(x0+.25,x1-.25,y0+.25,y1-.25,H-.55,H-.45,(.86,.87,.86),LISO,'Z')
        for i in range(n):                                          # telhas brancas em faixas
            a,b=x0+.6+(x1-x0-1.2)*i/n,x0+.6+(x1-x0-1.2)*(i+1)/n; c.cx(a+.1,b-.1,y0+.7,(y0+y1)/2-.5,H-.45,H-.25,(.90,.91,.90),LISO,'xXyYZ'); c.cx(a+.1,b-.1,(y0+y1)/2+.5,y1-.7,H-.45,H-.25,(.90,.91,.90),LISO,'xXyYZ')
        c.cx(x0+1,x1-1,(y0+y1)/2-.4,(y0+y1)/2+.4,H-.45,H+.35,(.78,.80,.79),LISO,'xXyYZ')
    if AB[0]!=2:                                                    # por dentro, quem desenha e o ifsp_dentro.py
        bloco(-23,13,-52,-28,2)
        with em(c,0,0,3.2): bloco(-28,28,-3,25,1)
    with em(c,0,0,1.2): bloco(-26,24,31,55,1)
    # muro branco, talude, escadaria com corrimao e torre de agua
    c.torno(38,-46,[(2.1,-.5),(2.1,15.4),(1.95,15.8),(.1,16.1)],(.62,.65,.68),INOX,24); [c.torno(38,-46,[(2.13,z-.05),(2.15,z),(2.13,z+.05)],(.48,.51,.54),INOX,24) for z in np.arange(1.6,15,1.6)]
    rg=random.Random(3); [gente(c,rg.uniform(-30,30),rg.choice((rg.uniform(-26,-22),rg.uniform(27,30))),0,rg) for _ in range(22)]
    # passarela do andar de cima ate a avenida
    c.cx(-52,-23,-41.2,-38.8,3.5,3.75,(.60,.60,.60),LISO,'xXyYzZ')
    for y in (-41.1,-38.9):
        c.cx(-52,-23,y-.03,y+.03,4.75,4.83,ESC,INOX,'yYZ'); [c.cx(x-.03,x+.03,y-.03,y+.03,3.75,4.8,ESC,INOX,'xXyY') for x in np.linspace(-51.5,-23.5,12)]
    for x in (-50,-41,-32): c.cx(x-.25,x+.25,-40.3,-39.7,-9,3.5,(.62,.61,.60),LISO,'xXyY')
    # portal da entrada, na avenida
    with em(c,-60,-33,0,math.radians(-45)):
        c.cx(-13,13,-2.2,2.2,4.4,6.,W_,LISO,'xXyYzZ'); c.cx(-13,-5,-2.25,2.25,4.9,6.02,V1,LISO,'xXyYZ')
        for x0,x1,k in ((-13,-12.4,W_),(-5.6,-1.2,V1),(12.3,13,V2)): c.cx(x0,x1,-2,2,-4,4.4,k,LISO,'xXyY')
        c.cx(-5.65,-1.15,-2.05,2.05,1.4,3.,W_,LISO,'xXyY'); N=np.broadcast_to([0,-1.,0],(2,2,3)); c.ret([[(-4.6,-2.09,1.6),(-2.2,-2.09,1.6)],[(-4.6,-2.09,2.7),(-2.2,-2.09,2.7)]],VID,ESP,N); c.cx(-1.2,12.3,-.05,.05,0,2.,ESC,INOX,'yYZ')
    l.ret(-80,-70,110,70,GR); l.ret(-33,-25,33,-6,CO); l.ret(-33,-6,33,58,CO); l.ret(-26,-55,16,-25,CO); l.via([(-58,-30),(-40,-15.5),(40,-15.5),(60,-10)],7,AS,True); l.ret(44,-4,98,58,AS)
    for y in (3,15,20,32,37,49): l.vagas(47,y-2.5,95,y+2.5,2.5,.5)
    l.fila([(-34,-4),(-34,56)],8,(.5,.7)); l.fila([(38,-4),(38,56)],8,(.5,.7)); l.fila([(22,-54),(95,-54)],9)
    for p in ((-30,-15.5),(0,-15.5),(30,-15.5),(70,9),(70,43),(-58,-30)): l.lampada(*p,5,800)
    for x in (-20,0,20): l.luz+=[(x,28.,2.6,420,(1.,.88,.66),.2),(x,-25.,2.8,420,(1.,.88,.66),.2)]
    l.laz=c; l.w=130; return l
L.P['rodo']=rodo; L.P['rodop']=lambda:rodo(1); L.P['ifsp']=ifsp
def cor_(t,s_=.52,v=.86):                                              # arco-iris suave
    import colorsys; return colorsys.hsv_to_rgb(t%1.,s_,v)
def auti():
    # Cidade dos Autistas, Jardim Botanico. NAO existe projeto divulgado: so o programa (parque sensorial, acolhimento, minicidade do transito, salas de atendimento, sala de leitura, ~1,3 mil m2).
    # desenho livre a partir desse programa; lugar aproximado: gramado a esquerda da entrada, onde a imprensa viu a placa "em implantacao".
    l=Lote(1.,(0,0),5.,((0,0),(581,-3070)),[(-46,-21),(97,-22),(78,20),(-87,22)]); l.n='auti'; l.torre=None; l.T=[]; l.dif=False
    c=Cena(); rd=random.Random(9); BC=(.93,.91,.87); MD=(.70,.50,.31); MC=(.80,.62,.42); rgb=lambda k:tuple(int(v*255) for v in k); pi=math.pi
    disco=lambda x,y,r,n=40:[(x+r*math.cos(2*pi*i/n),y+r*math.sin(2*pi*i/n)) for i in range(n)]
    def anel(x,y,r0,r1,z,k,mat=LISO,n=48,a0=0.,a1=2*pi):             # coroa horizontal
        up=np.broadcast_to([0,0,1.],(2,2,3))
        for i in range(n):
            a,b=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; p=lambda r,t:(x+r*math.cos(t),y+r*math.sin(t),z); c.ret([[p(r0,a),p(r0,b)],[p(r1,a),p(r1,b)]],k(i/n) if callable(k) else k,mat,up)
    def pav(x,y,r,t0,h=3.9):                                          # pavilhao redondo: vidro, brises de madeira, aba com fita de cor, teto verde e claraboia
        n=max(20,round(r*3.6)); l.op.append(('p',[l.q(*p) for p in disco(x,y,r+4.2)],(206,198,184)))
        for i in range(n):
            a,b=2*pi*i/n,2*pi*(i+1)/n; m=(a+b)/2; N=np.broadcast_to([math.cos(m),math.sin(m),0.],(2,2,3)); p=lambda t,z,q=r:(x+q*math.cos(t),y+q*math.sin(t),z); painel=i%5==0
            c.ret([[p(a,.14),p(b,.14)],[p(a,h),p(b,h)]],cor_(t0+i/n*.25,.42,.90) if painel else VID,LISO if painel else ESP,N)
            u=(math.cos(a),math.sin(a)); w=(-u[1],u[0]); q=lambda d,s_,z:(x+u[0]*(r+d)+w[0]*s_,y+u[1]*(r+d)+w[1]*s_,z)       # brise
            for s_ in (-1,1): c.ret([[q(0,s_*.05,.14),q(.55,s_*.05,.14)],[q(0,s_*.05,h),q(.55,s_*.05,h)]],MD,LISO,np.broadcast_to([w[0]*s_,w[1]*s_,0.],(2,2,3)))
            c.ret([[q(.55,-.05,.14),q(.55,.05,.14)],[q(.55,-.05,h),q(.55,.05,h)]],MC,LISO,np.broadcast_to([u[0],u[1],0.],(2,2,3)))
        R=r+2.1; anel(x,y,r-.2,R,h,(.78,.60,.41)); 
        for i in range(64):                                           # forro para baixo e fita colorida da aba
            a,b=2*pi*i/64,2*pi*(i+1)/64; m=(a+b)/2; p=lambda q,t,z:(x+q*math.cos(t),y+q*math.sin(t),z)
            c.ret([[p(r,a,h-.02),p(r,b,h-.02)],[p(R,a,h-.02),p(R,b,h-.02)]],MC,LISO,np.broadcast_to([0,0,-1.],(2,2,3))); c.ret([[p(R,a,h-.02),p(R,b,h-.02)],[p(R,a,h+.5),p(R,b,h+.5)]],cor_(t0+i/64,.55,.92),LISO,np.broadcast_to([math.cos(m),math.sin(m),0.],(2,2,3)))
        anel(x,y,R-.5,R,h+.5,BC); anel(x,y,2.2,R-.5,h+.42,(.40,.52,.24),GRAMA if 'GRAMA' in globals() else FOLHA); c.torno(x,y,[(2.3,h+.3),(2.3,h+1.),(1.9,h+1.35),(.05,h+1.7)],VID,ESP,28)
        for i in range(int(r*3)): a,q_=rd.uniform(0,2*pi),rd.uniform(3.2,R-1.4); k=rd.uniform(.5,1.3); X,Y=x+q_*math.cos(a),y+q_*math.sin(a); c.torno(X,Y,[(k*.5,h+.3),(k*.5,h+.45+k*.2),(.04,h+.55+k*.4)],cor_(rd.random(),.45,.85) if i%3==0 else (.34,.47,.19),FOLHA,8)
        for i in range(10): a=2*pi*i/10; l.luz.append((x+(r+1.2)*math.cos(a),y+(r+1.2)*math.sin(a),h-.4,150,(1.,.84,.58),.15))
    l.ret(-92,-30,102,30,(116,146,72))
    P_=((-29,-8,8.2,.55),(-55,10,8.6,.05),(-32,11.5,6.6,.30),(-12,3,5.6,.80))
    for (ax,ay,*_),(bx,by,*_) in ((P_[0],P_[2]),(P_[2],P_[1]),(P_[0],P_[3]),(P_[2],P_[3])): l.via([(ax,ay),((ax+bx)/2+1,(ay+by)/2+1.5),(bx,by)],3.4,(206,198,184))
    for p in P_: pav(*p)
    # portal de laminas coloridas na chegada
    for i in range(26): x=-20+i*.95; y=-18.6+1.5*math.sin(i*.42); hh=3.2+1.5*math.sin(i*.30+.6); c.cx(x-.07,x+.07,y-.45,y+.45,-2,hh,cor_(i/26,.55,.93),LISO,'xXyYZ')
    l.ret(-12,-22,-4,20,(206,198,184)); [l.pol(disco(-8,-14+i*5.5,1.5,24),rgb(cor_(i/6,.38,.95))) for i in range(6)]
    # minicidade do transito
    l.ret(-2.5,-18,40.5,18,(132,164,84)); W=2.9; X0,X1,Y0,Y1=.5,37.5,-14.5,14.5
    for P in ([(X0+3,Y0),(X1-3,Y0),(X1,Y0+3),(X1,Y1-3),(X1-3,Y1),(X0+3,Y1),(X0,Y1-3),(X0,Y0+3),(X0+3,Y0),(X0+6,Y0)],[(X0,0),(14,0)],[(24,0),(X1,0)],[(19,Y0),(19,-5)],[(19,5),(19,Y1)]): l.via(P,W,AS,True)
    l.pol(disco(19,0,5.9),(196,192,184)); l.pol(disco(19,0,5.6),AS); l.pol(disco(19,0,2.7),(196,192,184)); l.pol(disco(19,0,2.4),(120,160,76))
    for i in range(16): a=2*pi*i/16; c.fofo(19+1.6*math.cos(a)-.4,19+1.6*math.cos(a)+.4,1.6*math.sin(a)-.4,1.6*math.sin(a)+.4,0,.55,cor_(i/16,.55,.9),FOLHA,.2)
    c.torno(19,0,[(.9,0),(.7,.5),(.15,.9),(.12,2.1),(.45,2.5),(.05,2.9)],(.90,.88,.84),LISO,16)
    for cx_,cy,v in ((11.2,0,1),(26.8,0,1),(19,-7.6,0),(19,7.6,0),(8,Y0,1),(30,Y0,1),(8,Y1,1),(30,Y1,1)):
        for i in range(5): o=-1.15+i*.52; l.ret(*((cx_-.45,cy+o,cx_+.45,cy+o+.28) if v else (cx_+o,cy-.45,cx_+o+.28,cy+.45)),(244,242,236))
    def casa(x,y,t,a=1.55,b=1.35,h=2.1,T=(.80,.45,.32)):
        k=cor_(t,.38,.93); c.cx(x-a,x+a,y-b,y+b,-1,h,k,LISO,'xXyY'); c.cx(x-a-.05,x+a+.05,y-b-.05,y+b+.05,-1,.25,BC,LISO,'xXyYZ')
        for s_ in (-1,1):
            N=np.broadcast_to([0,s_*.66,.75],(2,2,3)); c.ret([[(x-a-.25,y+s_*(b+.3),h-.2),(x+a+.25,y+s_*(b+.3),h-.2)],[(x-a-.25,y,h+1.2),(x+a+.25,y,h+1.2)]],T,LISO,N)
            N=np.broadcast_to([float(s_),0,0],(2,2,3)); c.ret([[(x+s_*a,y-b,h),(x+s_*a,y+b,h)],[(x+s_*a,y-.02,h+1.15),(x+s_*a,y+.02,h+1.15)]],k,LISO,N); c.ret([[(x+s_*(a+.03),y-.45,.9),(x+s_*(a+.03),y+.45,.9)],[(x+s_*(a+.03),y-.45,1.7),(x+s_*(a+.03),y+.45,1.7)]],VID,ESP,N)
            N=np.broadcast_to([0,float(s_),0],(2,2,3)); d=y+s_*(b+.03); q=lambda u0,u1,z0,z1,k_,m_,e=0.:c.ret([[(x+u0,d+s_*e,z0),(x+u1,d+s_*e,z0)],[(x+u0,d+s_*e,z1),(x+u1,d+s_*e,z1)]],k_,m_,N)
            q(-.42,.42,0,1.6,BC,LISO); q(-.35,.35,0,1.53,cor_(t+.5,.5,.75),LISO,.02); q(.68,1.32,.85,1.65,BC,LISO); q(.75,1.25,.92,1.58,VID,ESP,.02); q(-1.32,-.68,.85,1.65,BC,LISO); q(-1.25,-.75,.92,1.58,VID,ESP,.02)
        c.cx(x+.7,x+1.05,y+.3,y+.65,h+.3,h+1.35,BC,LISO,'xXyYZ')
    for i,(x,y) in enumerate(((5,-9.4),(10,-5.2),(13.4,-10),(5,4.6),(9.6,9.4),(14,10),(24.6,-10),(28,-5),(33,-9.4),(24.4,10),(28.6,5.2),(33,9.2))): casa(x,y,i/12*.95)
    for x,y in ((11.9,-2.2),(26.1,2.2),(16.8,-7.),(21.2,7.)):
        c.cil(x,y,.06,0,2.3,(.25,.26,.27),INOX,8); c.fofo(x-.17,x+.17,y-.15,y+.15,1.75,2.75,(.16,.16,.17),LISO,.05)
        for z,k in ((2.58,(.95,.15,.1)),(2.25,(1.,.78,.1)),(1.92,(.1,.85,.35))):
            for s_ in (-1,1): N=np.broadcast_to([0,float(s_),0],(2,2,3)); c.ret([[(x-.1,y+s_*.17,z-.1),(x+.1,y+s_*.17,z-.1)],[(x-.1,y+s_*.17,z+.1),(x+.1,y+s_*.17,z+.1)]],k,LISO,N)
    for i,(x,y,a) in enumerate(((6,Y0+.6,0),(28,Y0-.6,0),(X1-.6,6,1),(X0+.6,-6,1),(32,.65,0),(8,-.65,0))):             # carrinhos de pedal
        u,v=(1.,.55) if not a else (.55,1.); c.fofo(x-u,x+u,y-v,y+v,.16,.62,cor_(i/6+.1,.7,.92),LISO,.12); c.fofo(x-u*.45,x+u*.35,y-v*.7,y+v*.7,.6,.98,(.20,.24,.28),ESP,.1); [c.cx(x+sx*u*.62-.15,x+sx*u*.62+.15,y+sy*v*.9-.15,y+sy*v*.9+.15,0,.3,(.1,.1,.1),LISO,'xXyYZ') for sx in (-1,1) for sy in (-1,1)]
    # parque sensorial: trilha do infinito em arco-iris
    l.ret(42,-21,92,20,(124,158,78)); CX,A_=66,20.5; L8=lambda t:(CX+A_*math.cos(t)/(1+math.sin(t)**2),A_*1.25*math.sin(t)*math.cos(t)/(1+math.sin(t)**2)-.5); n=150
    for w,esc in ((2.35,None),(2.0,1)):
        for i in range(n):
            t0,t1=2*pi*i/n,2*pi*(i+1)/n; (x0,y0),(x1,y1)=L8(t0),L8(t1); e=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/e,(x1-x0)/e; (xa,ya),(xb,yb)=L8(t0-.02),L8(t1+.02)
            l.pol([(xa+nx*w,ya+ny*w),(xb+nx*w,yb+ny*w),(xb-nx*w,yb-ny*w),(xa-nx*w,ya-ny*w)],(236,230,218) if esc is None else rgb(cor_(i/n,.50,.93)))
    for i in range(9):                                                # tunel de arcos coloridos numa das curvas
        t=-.62+i*.155; (x0,y0),(x1,y1)=L8(t-.01),L8(t+.01); e=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/e,(x1-x0)/e; x,y=L8(t); c.tubo([(x+nx*2.7*math.cos(a),y+ny*2.7*math.cos(a),-.3+3.5*math.sin(a)) for a in np.linspace(0,pi,15)],.11,cor_(i/9,.62,.95),LISO,8); l.luz.append((x,y,2.9,60,cor_(i/9,.4,1.),.1))
    fx=CX-12.2; c.cil(fx,-.5,3.5,-1,.34,(.86,.83,.77),PORC,40); c.cil(fx,-.5,3.2,.34,.36,AG,AGUA,40); l.luz+=[(fx+2*math.cos(a),-.5+2*math.sin(a),.7,110,(.45,.85,1.),.1) for a in np.linspace(0,5.2,5)]
    for i in range(10): a=2*pi*i/10; x,y=fx+2.3*math.cos(a),-.5+2.3*math.sin(a); c.tubo([(x-(x-fx)*q,y-(y+.5)*q,.36+1.9*4*q*(1-q)*.9) for q in np.linspace(0,.85,9)],.035,(.88,.95,.98),LISO,5)
    gx=CX+12.2; l.pol(disco(gx,-.5,3.9),(226,198,150))                # domo de escalar
    V=lambda a,b_:(gx+3.1*math.cos(a)*math.cos(b_),-.5+3.1*math.sin(a)*math.cos(b_),2.9*math.sin(b_)); k=0
    for j,b_ in enumerate((0,.42,.84,1.2)):
        for i in range(10):
            a=2*pi*(i+(j%2)*.5)/10; a2=a+2*pi/10; c.tubo([V(a,b_),V(a2,b_)],.045,cor_(k/40,.6,.95),INOX,6); k+=1
            if j<3: bn=(.42,.84,1.2)[j]; [c.tubo([V(a,b_),V(a+s_*pi/10,bn)],.045,cor_(k/40,.6,.95),INOX,6) for s_ in (-1,1)]
    # canteiros de flores em ondas, por cor
    for j,(y0,am,ph) in enumerate(((-17.6,.9,0.),(16.6,.9,1.6))):
        for i in range(62):
            x=44+i*.74; 
            if x>(92-j*9): break
            for q_ in range(3): y=y0+am*math.sin(x*.28+ph)+(q_-1)*.85; g=rd.uniform(.5,.78); c.torno(x,y,[(g*.5,-.3),(g*.55,g*.35),(.04,g*.75)],cor_(i/62+q_*.03,.58,.92) if (i+q_)%4 else (.36,.50,.20),FOLHA,7)
    # instrumentos, balancos, bancos redondos
    for i in range(9): x=49+i*.62; c.cil(x,11.2,.07,.9,2.9-i*.16,cor_(i/9,.55,.92),INOX,10)
    c.tubo([(48.4,11.2,0),(48.4,11.2,3.1),(54.6,11.2,3.1),(54.6,11.2,0)],.09,MD,LISO,8)
    for i in range(3):
        x=79.5+i*2.1; c.tubo([(x-.9,-13,0),(x-.9,-13,2.7),(x+.9,-13,2.7),(x+.9,-13,0)],.07,cor_(.1+i*.3,.55,.9),LISO,8); [c.tubo([(x+s_,-13,2.7),(x+s_,-13.3,.6)],.02,(.3,.3,.3),INOX,4) for s_ in (-.45,.45)]; c.torno(x,-13.3,[(.62,.62),(.5,.38),(.05,.34)],cor_(.1+i*.3,.55,.95),LISO,16)
    l.pol([(77,-16),(86.5,-16),(86.5,-10.4),(77,-10.4)],(226,198,150)); play(c,50,-11.4,(cor_(.55,.5,.9),cor_(.13,.5,.95),cor_(.33,.45,.85))); l.pol(disco(49.6,-11.4,4.2),(228,190,140))
    for x,y in ((60,-11.5),(66,10.5),(72.5,-11),(44.5,2)): c.cil(x,y,1.3,-1,.45,MC,LISO,28); c.cil(x,y,.75,.45,.5,(.5,.4,.3),LISO,20); c.fofo(x-.6,x+.6,y-.6,y+.6,.45,1.15,(.38,.52,.22),FOLHA,.25)
    # varal de luzinhas
    M_=[(45,-7),(56,9.5),(66,-9),(76,9),(86,-5)]
    for x,y in M_: c.cil(x,y,.07,-1,5.2,MD,LISO,8)
    for (ax,ay),(bx,by) in zip(M_,M_[1:]):
        Q=[(ax+(bx-ax)*q,ay+(by-ay)*q,5.1-3.6*q*(1-q)) for q in np.linspace(0,1,15)]; c.tubo(Q,.018,(.2,.2,.2),LISO,4)
        for i,(x,y,z) in enumerate(Q[1:-1]): c.torno(x,y,[(.03,z-.27),(.1,z-.16),(.03,z-.04)],(1.,.93,.74),LISO,6); (i%3==1) and l.luz.append((x,y,z-.4,70,(1.,.82,.52),.1))
    l.fila([(-42,-19.2),(-22,-19.6)],6,(.6,.85)); l.fila([(-80,20),(-8,19)],7,(.55,.9)); l.fila([(-2,-20),(92,-20.6)],8,(.6,.9)); l.fila([(0,18.9),(76,18.9)],9,(.55,.8)); l.arv([(-44,0),(-20,-1),(-43,18),(-66,18),(43,-14),(43,13),(60,14),(72,13.5),(88,-16)],(.7,1.))
    for p in ((-4,-9),(-4,9),(19,-17.4),(19,17.4),(0,0),(38,0),(-42,-12),(-45,3)): l.lampada(*p,3.4,260)
    l.laz=c; l.w=100; return l
L.P['auti']=auti
import ifsp_dentro
