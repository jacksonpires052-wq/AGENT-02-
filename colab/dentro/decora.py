# decoracao dos apartamentos (ilustrativa): painel ripado, quadros abstratos, cortina, pendente, prateleira, tapete. Medidas em metros, fundo do movel em y=0.
import math,random,numpy as np
from motor import *
PD=2.70; HC=1.25; BR=(.93,.92,.89); MD=(.66,.47,.31); MDE=(.40,.28,.19); PT=(.07,.07,.075); OU=(.80,.64,.36); CR=(.90,.86,.78); QU=(1.,.93,.78)
def partes(c,z0,z1,f):                                            # o que passa de 1,25 m some na vista de cima
    for cam,a,b in ((0,z0,min(z1,HC)),(1,max(z0,HC),z1)):
        if b>a+.004: c.cam=cam; f(a,b)
    c.cam=0
def caixa(c,x0,x1,y0,y1,z0,z1,cor,mat=LISO,fc='xXyYzZ'): partes(c,z0,z1,lambda a,b:c.cx(x0,x1,y0,y1,a,b,cor,mat,fc))
def ripado(c,x0,x1,z0,z1,y=.0,cor=MD,p=.075):
    caixa(c,x0,x1,y,y+.012,z0,z1,tuple(v*.45 for v in cor),MOVEL,'Y'); n=max(2,round((x1-x0)/p)); w=(x1-x0)/n
    for i in range(n): caixa(c,x0+i*w+.012,x0+(i+1)*w-.012,y+.012,y+.034,z0,z1,tuple(v*(.94+.12*((i*7)%5)/5) for v in cor),MOVEL,'xXY')
def quadro(c,x,z,w,h,cor,sem,y=.012,mold=MDE):
    rd=random.Random(sem); c.cam=1 if z>HC else 0; c.cx(x-w/2,x+w/2,y,y+.03,z,z+h,mold,MOVEL,'xXzZY'); c.cx(x-w/2+.025,x+w/2-.025,y+.03,y+.032,z+.025,z+h-.025,(.95,.93,.88),LISO,'Y'); N=lambda s:np.broadcast_to([0,1.,0],(*s,3)); W,H=w-.11,h-.11; x0,z0=x-W/2,z+.055; pal=[cor,tuple(min(1,v*1.35) for v in cor),OU,(.20,.27,.33),(.80,.47,.34),(.86,.80,.69)]; t=sem%3; Y_=y+.034
    def ret(a,b,d,e,k,o=0): c.ret([[(x0+a*W,Y_+o,z0+b*H),(x0+d*W,Y_+o,z0+b*H)],[(x0+a*W,Y_+o,z0+e*H),(x0+d*W,Y_+o,z0+e*H)]],k,LISO,N((2,2)))
    def bola(u,v,r,k,o,r0=0,meia=0):
        R=r*min(W,H); f=lambda px,pz:(x0+u*W+px*R,Y_+o,z0+v*H+pz*R)
        if r0: g=[[f(q*math.cos(t_),q*math.sin(t_)) for q in (r0/r,1)] for t_ in np.linspace(0,math.pi,19)]
        elif meia: g=[[f(p_,q*math.sqrt(max(0,1-p_*p_))) for q in (0,1)] for p_ in np.sin(np.linspace(-1.5707,1.5707,19))]
        else: g=[[f(p_*math.sqrt(1-q*q/2),q*math.sqrt(1-p_*p_/2)) for q in np.linspace(-1,1,9)] for p_ in np.linspace(-1,1,9)]
        c.ret(g,k,LISO,N((len(g),len(g[0]))))
    ret(0,0,1,1,pal[5])
    if t==0: bola(.62,.66,.24,pal[4],.001); [ret(0,.44-.13*(i+1) if i<2 else 0,1,.44-.13*i,pal[(i+sem)%4],.002) for i in range(3)]
    elif t==1: bola(.5,0,.5,pal[0],.001,.36); bola(.5,0,.36,pal[2],.001,.21); bola(.5,0,.21,pal[3],.001,0,1); bola(.5,.80,.12,pal[4],.001)
    else: ret(.08,.08,.48,.62,pal[0],.001); ret(.38,.34,.92,.92,pal[3],.002); ret(.56,.12,.84,.46,pal[2],.003); bola(.30,.76,.13,pal[4],.003)
    c.cam=0
def pendente(c,x,y,z,cor=OU,r=.11,t=0):
    c.cam=1; c.cil(x,y,.04,PD-.03,PD,PT,LISO,12); c.tubo([(x,y,PD-.03),(x,y,z+r*1.5)],.005,PT,LISO,5)
    if t: c.torno(x,y,[(r*1.5,z),(r*1.15,z+r*.9),(.02,z+r*1.5)],cor,INOX,20); c.disco(x,y,r*1.3,z+.006,QU,LISO,18)
    else: c.torno(x,y,[(.02,z),(r*.75,z+r*.28),(r,z+r),(r*.75,z+r*1.7),(.02,z+r*2)],QU,LISO,16); c.cil(x,y,.022,z+r*1.95,z+r*2.25,cor,INOX,10)
    c.cam=0
def livros(c,x0,x1,y,z,rd,d=.17,hmax=.25):
    x=x0; pal=((.20,.30,.38),(.78,.45,.32),(.86,.80,.68),(.36,.44,.34),(.72,.58,.34),(.55,.28,.26),(.90,.88,.84))
    while x<x1-.03: w=rd.uniform(.02,.045); h=rd.uniform(hmax*.68,hmax); c.cx(x,min(x+w,x1),y,y+d*rd.uniform(.8,1.),z,z+h,pal[rd.randrange(7)],LISO,'xXYZ'); x+=w+.002
def jarro(c,x,y,z,h=.2,cor=CR,ramo=1,rd=None):
    c.torno(x,y,[(h*.22,z),(h*.34,z+h*.35),(h*.16,z+h*.8),(h*.2,z+h)],cor,LISO,14)
    if ramo:
        for i in range(7): a=i*2.4; c.folha((x,y,z+h*.95),(math.cos(a)*.35,math.sin(a)*.35,1.),h*1.5,h*.22,.25,(.48,.50,.34) if i%3 else (.80,.62,.42),4)
def prateleira(c,x0,x1,z,d,rd,cor=MD):
    c.cam=1 if z>HC else 0; c.cx(x0,x1,0,d,z,z+.03,cor,MOVEL); m=(x0+x1)/2; livros(c,x0+.04,x0+(x1-x0)*.42,.015,z+.03,rd,d-.03); jarro(c,x0+(x1-x0)*.58,d/2,z+.03,.14,(.80,.50,.38)); livros(c,x0+(x1-x0)*.70,x1-.04,.015,z+.03,rd,d-.03,.2); c.cam=0
def poe(c,k,W,D,cor,sem,cuba=.68):
    rd=random.Random(sem); pal=(.5,.5)
    if k in('cama','camas'):
        M=min(W,1.42 if k=='cama' else .9); m=W/2; ripado(c,.02,W-.02,0,1.42 if k=='camas' else 1.55,0,MD); caixa(c,.02,W-.02,0,.045,1.42 if k=='camas' else 1.55,(1.42 if k=='camas' else 1.55)+.03,MDE,MOVEL); c.cam=1; c.cx(.05,W-.05,.046,.05,1.46 if k=='camas' else 1.59,1.475 if k=='camas' else 1.605,QU,LISO,'Y'); c.cam=0
        # cabeceira em gomos
        n=max(3,round(M/.3)); [c.fofo(m-M/2+M*i/n+.004,m-M/2+M*(i+1)/n-.004,.035,.105,.30,1.12,cor,TEC,.03,b=.012) for i in range(n)]
        z=1.72 if k=='cama' else 1.62
        if k=='cama': quadro(c,m-.36,z,.56,.72,cor,sem*3); quadro(c,m+.36,z,.56,.72,cor,sem*3+1)
        else: quadro(c,m,z,.5,.62,cor,sem*3+2)
        for s in (-1,1):
            x=m+s*(M/2+.26)
            if .1<x<W-.1: pendente(c,x,.24,1.18,OU,.085)
        # manta jogada e almofada redonda
        a=np.linspace(-M/2-.07,M/2+.07,19); c.ret([[(m+x,D*.70+.05*math.sin(x*5)+dy,.632-max(0,abs(x)-M/2+.01)*1.1+.006*math.sin(x*17+dy*20)) for dy in np.linspace(0,.42,7)] for x in a],(.80,.52,.38),TEC); c.torno(m+.05,.66,[(.03,.60),(.15,.63),(.17,.69),(.10,.75),(.02,.76)],OU,TEC,16)
    elif k=='tv':
        ripado(c,.0,W,.02,2.45,-.01,MD); c.cam=1; c.cx(.02,W-.02,.03,.034,2.40,2.415,QU,LISO,'Y'); c.cam=0
        if W>1.5: jarro(c,W*.10,D*.45,.52 if D>.25 else .5,.22,(.88,.84,.77))
    elif k in('sofa','sofae'):
        w=.52 if W>1.7 else .42; n=3 if W>1.75 else 2
        for i in range(n): quadro(c,W/2+(i-(n-1)/2)*(w+.07),1.42,w,.70,cor,sem*5+i)
        for i,(q,k_) in enumerate(((.16,OU),(.84,(.80,.50,.37)),(.68,BR))): 
            with em(c,W*q,.34,.47,.12*(i-1)): c.fofo(-.21,.21,-.06,.06,0,.40,k_,TEC,.05,b=.03)
    elif k=='polt': quadro(c,W/2,1.45,.5,.66,cor,sem)
    elif k=='criado': livros(c,.06,.16,D*.5,.462,rd,.14,.12)
    elif k=='escr':
        prateleira(c,.08,W-.08,1.52,.2,rd)
        if W>1.1: prateleira(c,W*.35,W-.08,1.92,.2,rd)
        jarro(c,W-.14,.16,.76,.14,(.36,.44,.40))
    elif k=='bancada':
        caixa(c,0,W,.0,.012,.92,1.5,(.86,.84,.79),AZUL,'Y'); c.cam=1; c.cx(.02,W-.02,.30,.315,1.488,1.497,QU,LISO,'zY'); c.cam=0
        if W>1.: 
            x=W*.06 if cuba>.5 else W-.62; c.cx(x-.05,x+.2,.10,.13,.91,1.22,MD,MOVEL); c.torno(x+.36,.2,[(.05,.91),(.13,.97),(.14,.985)],CR,LISO,16); [c.fofo(x+.36+.05*math.cos(a)-.035,x+.36+.05*math.cos(a)+.035,.2+.05*math.sin(a)-.035,.2+.05*math.sin(a)+.035,.945,1.015,k_,LISO,.034) for a,k_ in ((0,(.90,.55,.16)),(2.1,(.86,.30,.18)),(4.2,(.58,.68,.22)))]
    elif k=='pia': jarro(c,W*.12,D*.3,.87,.13,(.80,.50,.38)); c.cil(W*.88,D*.28,.03,.87,1.02,(.55,.42,.30),LISO,12)
    elif k=='gela': jarro(c,W*.5,D*.4,1.78,.2,CR)
def mesa(c,x0,x1,y0,y1,la):
    m,n=(x0+x1)/2,(y0+y1)/2; L=(y1-y0) if la=='WE' else (x1-x0); q=(-.26,.26) if L>1.05 else (0,)
    for u in q: pendente(c,m+(0 if la=='WE' else u*L/1.1),n+(u*L/1.1 if la=='WE' else 0),1.62,OU,.13,1)
def tapete(c,x0,x1,y0,y1,cor,sem):
    W,H=x1-x0,y1-y0; f=lambda a,b,d,e,z,k:c.cx(x0+a,x1-d,y0+b,y1-e,0,z,k,TAPR,'Z'); f(0,0,0,0,.013,(.84,.80,.72)); f(.07,.07,.07,.07,.0135,tuple(v*.9 for v in cor)); f(.12,.12,.12,.12,.014,(.86,.82,.74)); m=(x0+x1)/2; n=max(3,round(H/.34))
    for i in range(n):
        y=y0+.2+(H-.4)*(i+.5)/n; r=min(.12,(H-.4)/n*.42)
        for s in np.linspace(-.5,.5,max(2,round(W/.42))): X=m+s*(W-.62); c.ret([[(X-r,y,.0146),(X,y-r,.0146)],[(X,y+r,.0146),(X+r,y,.0146)]],cor if (i%2) else (.72,.55,.38),TAPR,np.broadcast_to([0,0,1.],(2,2,3)))
def cortina(c,L,lado,porta,cor=(.93,.90,.84),tem=(1,1)):                     # u ao longo do vao; lado = para onde fica o quarto
    z0=.03; w=min(.42,L*.24); y=lado*.13
    for cam,a,b in ((0,z0,HC),(1,HC,2.50)):
        c.cam=cam
        for q_,(u0,u1) in enumerate(((-.12,-.12+w),(L+.12-w,L+.12))):
            if not tem[q_]: continue
            u=np.linspace(u0,u1,25); P=[[(x,y+lado*.032*math.sin((x-u0)/w*2*math.pi*4.5),z) for z in (a,b)] for x in u]; c.ret(P,cor,TEC)
    c.cam=1; c.tubo([(-.2,y,2.52),(L+.2,y,2.52)],.012,MDE,LISO,8); c.cam=0
def spots(c,x0,x1,y0,y1):
    W,H=x1-x0,y1-y0; c.cam=1; U=np.broadcast_to([0,0,-1.],(2,13,3))
    for i in range(max(1,round(W/1.5))):
        for j in range(max(1,round(H/1.5))):
            x,y=x0+W*(i+.5)/max(1,round(W/1.5)),y0+H*(j+.5)/max(1,round(H/1.5)); a=np.linspace(0,2*math.pi,13); c.ret([[(x+r*math.cos(q),y+r*math.sin(q),PD-.006) for q in a] for r in (.004,.055)],QU,LISO,U)
    c.cam=0
