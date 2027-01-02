# 8 lancamentos de Sorocaba: volume, fachada, lazer e piso, a partir dos books. Medidas tiradas das implantacoes.
# planta em pixels da imagem do book -> metros (x direita, y para baixo). g = giro do eixo x no mapa, em graus.
import math,random,numpy as np
from shapely.geometry import Polygon,box,LineString,Point
from shapely.ops import unary_union
from motor import *
import fora as F
VID=(.34,.44,.54); AG=(.16,.52,.62)
GR,AS,CO,PI,VG=(104,130,62),(128,125,122),(200,193,182),(188,184,178),(186,182,174); DK=(170,120,80); AZ=(66,170,196)
class Lote:
    def __init__(s,esc,c,g,anc,terr,lim=14): s.e=esc; s.c=c; s.g=g; a=math.radians(g); s.r=(math.cos(a),math.sin(a)); p=s.q(*anc[0]); s.o=[anc[1][0]-p[0]*s.r[0]+p[1]*s.r[1],anc[1][1]-p[0]*s.r[1]-p[1]*s.r[0]]; s.terr=[s.q(*p) for p in terr]; s.T=[]; s.op=[]; s.I={k:[] for k in ('palma','arl','arb','car0','car1','car2','car3')}; s.luz=[]; s.rd=random.Random(7); s.lz=[]; s.lim=lim
    def q(s,x,y): return ((x-s.c[0])*s.e,(y-s.c[1])*s.e)
    def mundo(s,x,y): return (s.o[0]+x*s.r[0]-y*s.r[1],s.o[1]+x*s.r[1]+y*s.r[0])
    def pol(s,P,cor): s.op.append(('p',[s.q(*p) for p in P],cor))
    def ret(s,x0,y0,x1,y1,cor): s.pol([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],cor)
    def via(s,P,w,cor=AS,faixa=False):
        L=[s.q(*p) for p in P]; s.op.append(('l',L,w,cor))
        if faixa: s.op.append(('f',L))
    def vagas(s,x0,y0,x1,y1,w=2.5,ocup=.55):                     # fila de vagas; o lado comprido leva as divisas
        (a,b),(c,d)=s.q(x0,y0),s.q(x1,y1); s.op.append(('v',(a,b,c,d),w)); hz=abs(c-a)>abs(d-b); n=max(1,round(abs((c-a) if hz else (d-b))/w))
        for i in range(n):
            if s.rd.random()<ocup: t=(i+.5)/n; x,y=(a+(c-a)*t,(b+d)/2) if hz else ((a+c)/2,b+(d-b)*t); s.I['car%d'%s.rd.choice((0,0,1,1,2,3))].append([round(x,2),round(y,2),round((math.pi/2 if hz else 0)+s.rd.choice((0,math.pi)),2),1])
    def quadra(s,x0,y0,x1,y1,cor,l2=(235,235,230)): s.ret(x0,y0,x1,y1,cor); (a,b),(c,d)=s.q(x0,y0),s.q(x1,y1); s.op.append(('q',(a,b,c,d),l2))
    def arv(s,P,e=(.5,.8),k='arl'):
        for x,y in P: X,Y=s.q(x,y); s.I[k].append([round(X,2),round(Y,2),round(s.rd.uniform(0,6),2),round(s.rd.uniform(*e),2)])
    def fila(s,P,d=8,e=(.5,.75),k='arl'):
        l=LineString([s.q(*p) for p in P])
        for i in range(max(1,int(l.length/d))): p=l.interpolate((i+.5)*d); s.I[k].append([round(p.x,2),round(p.y,2),round(s.rd.uniform(0,6),2),round(s.rd.uniform(*e),2)])
    def mata(s,P,d=7,e=(.9,1.5)):
        A=Polygon([s.q(*p) for p in P]).buffer(0); x0,y0,x1,y1=A.bounds; n=int(A.area/d/d*1.5); G=[]
        for _ in range(n*6):
            p=(s.rd.uniform(x0,x1),s.rd.uniform(y0,y1))
            if len(G)<n and A.contains(Point(p)) and all((p[0]-u)**2+(p[1]-w)**2>(d*.62)**2 for u,w in G): G.append(p)
        s.op.append(('p',list(A.exterior.coords) if A.geom_type=='Polygon' else [],(78,100,46))); s.I['arl']+=[[round(x,2),round(y,2),round(s.rd.uniform(0,6),2),round(s.rd.uniform(*e),2)] for x,y in G]
    def lampada(s,x,y,z=4.5,w=900,c=(1.,.80,.52)): X,Y=s.q(x,y); s.luz.append((X,Y,z,w,c,.15))
# ---- torre: recebe o contorno e a receita da fachada
def torre(c,R,n,h,cor,uni=6.4,sac=lambda nx,ny,L:True,base=0,topo=(.62,.61,.59),pain=None,jcor=(.90,.90,.88),sacor=None,verde=0,coroa=3.2,platibanda=1.1,barra=None,semjan=lambda nx,ny,L:False,fundo=4.,deck=None,smin=4.4):
    pol=unary_union([box(*r).buffer(.001,join_style=2) for r in R]); pol=max(pol.geoms,key=lambda g:g.area) if hasattr(pol,'geoms') else pol; pol=pol.simplify(.02); H=base+n*h; rd=random.Random(3); E=list(pol.exterior.coords)
    if not pol.exterior.is_ccw: E=E[::-1]
    jan=0
    for (ax,ay),(bx,by) in zip(E,E[1:]):
        L=math.hypot(bx-ax,by-ay)
        if L<.05: continue
        ux,uy=(bx-ax)/L,(by-ay)/L; nx,ny=uy,-ux; N=np.broadcast_to([nx,ny,0.],(2,2,3))
        def face(a,b,z0,z1,k,mat=FACH,d=0.,nn=N): P=lambda u,z:(ax+ux*u+nx*d,ay+uy*u+ny*d,z); c.ret([[P(a,z0),P(b,z0)],[P(a,z1),P(b,z1)]],k,mat,nn)
        def caixa(a,b,z0,z1,d0,d1,k,mat=LISO,lados=True):
            face(a,b,z0,z1,k,mat,d1); P=lambda u,d,z:(ax+ux*u+nx*d,ay+uy*u+ny*d,z); up=np.broadcast_to([0,0,1.],(2,2,3))
            c.ret([[P(a,d0,z1),P(b,d0,z1)],[P(a,d1,z1),P(b,d1,z1)]],k,mat,up); c.ret([[P(a,d0,z0),P(b,d0,z0)],[P(a,d1,z0),P(b,d1,z0)]],k,mat,-up)
            if lados:
                for q,s in ((a,-1),(b,1)): c.ret([[P(q,d0,z0),P(q,d1,z0)],[P(q,d0,z1),P(q,d1,z1)]],k,mat,np.broadcast_to([ux*s,uy*s,0.],(2,2,3)))
        ks=[cor(k,nx,ny,L) for k in range(n)]; i=0                # pano da parede por faixa de cor
        while i<n:
            j=i
            while j+1<n and ks[j+1]==ks[i] and j-i<5: j+=1
            face(0,L,base+i*h-(fundo if i==0 else 0),base+(j+1)*h,ks[i]); i=j+1
        face(0,L,H,H+platibanda,topo); caixa(-.08,L+.08,H+platibanda-.16,H+platibanda,0,.10,tuple(v*.8 for v in topo),LISO,False)
        if L<2.2 or semjan(nx,ny,L): continue
        m=max(1,round(L/uni)); w=L/m; S=sac(nx,ny,L) and w>smin
        for u in range(m):
            f=(lambda t:(u+t)*w) if u%2==0 else (lambda t:(u+1-t)*w)
            def jl(t,lg,z0,z1,k):
                a=f(t)-lg/2; a=min(max(a,.25),L-lg-.25); z=base+k*h; face(a-.07,a+lg+.07,z+z0-.07,z+z1+.07,jcor,LISO,.02); face(a,a+lg,z+z0,z+z1,VID,ESP,.035)
                if lg>1: face(a+lg/2-.03,a+lg/2+.03,z+z0,z+z1,jcor,LISO,.05)
            if pain and w>3.2:
                a,b=sorted((f(.5),f(.97))) if S else sorted((f(.12),f(.88)))
                i=0
                while i<n:
                    p=pain(i,nx,ny); j=i
                    while j+1<n and pain(j+1,nx,ny)==p and j-i<5: j+=1
                    if p: face(a,b,base+i*h,base+(j+1)*h,p,FACH,.012)
                    i=j+1
            for k in range(n):
                z=base+k*h
                if barra:
                    bc=barra(k,nx,ny)
                    if bc: a,b=(u*w+.12,(u+1)*w-.12); caixa(a,b,z+.25,z+.95,0,.07,bc,FACH,False)
                if S and k>=0:
                    a,b=sorted((f(.06),f(.46))); sc=sacor(k) if sacor else ks[k]; face(a+.1,b-.1,z+.05,z+2.25,(.10,.12,.14),ESP,.03); caixa(a,b,z-.14,z+.03,0,1.25,(.78,.77,.75)); caixa(a,b,z+.03,z+.55,1.16,1.25,sc,FACH,False); face(a,b,z+.55,z+1.05,(.16,.16,.17),INOX,1.2); 
                    for q in (a,b): P=lambda d,zz:(ax+ux*q+nx*d,ay+uy*q+ny*d,zz); c.ret([[P(0,z+.03),P(1.25,z+.03)],[P(0,z+1.0),P(1.25,z+1.0)]],sc,FACH,np.broadcast_to([ux,uy,0.],(2,2,3)))
                    if verde and rd.random()<verde: g=rd.uniform(.8,1.2); caixa(a+.2,a+.2+(b-a)*.4,z+.95,z+1.35,1.0,1.42,(.24*g,.38*g,.14*g),FOLHA)
                    jl(.64,1.25,.95,2.15,k); jl(.88,.65,1.45,2.1,k); jan+=3
                elif w>=3: jl(.28,1.3,.95,2.15,k); jl(.58,.65,1.45,2.1,k); jl(.82,1.15,.95,2.15,k); jan+=3
                else: jl(.5,.7,1.35,2.1,k); jan+=1
    for r in F.rets(pol): c.quad((r[0],r[2],H+.03),(r[1],r[2],H+.03),(r[1],r[3],H+.03),(r[0],r[3],H+.03),deck or (.55,.54,.52),PORC)
    x0,y0,x1,y1=max((box(*r) for r in R),key=lambda g:g.area).bounds; cx,cy=(x0+x1)/2,(y0+y1)/2; a,b=min((x1-x0)*.26,7.5),min((y1-y0)*.26,4.2)
    if coroa: c.cx(cx-a,cx+a,cy-b,cy+b,H,H+coroa-.1,topo,LISO,'xXyY'); c.cx(cx-a-.15,cx+a+.15,cy-b-.15,cy+b+.15,H+coroa-.18,H+coroa,tuple(v*.8 for v in topo),LISO,'xXyYZ')
    if verde or deck:                                            # cobertura com jardim
        for r in F.rets(pol.buffer(-.35,join_style=2)):
            for (p,q,s,t) in ((r[0],r[1],r[2],r[2]+.7),(r[0],r[1],r[3]-.7,r[3])):
                for i in range(int((q-p)/2.2)): g=rd.uniform(.8,1.2); c.fofo(p+i*2.2,p+i*2.2+1.9,s,t,H,H+rd.uniform(1.1,1.7),(.23*g,.36*g,.13*g),FOLHA,.2)
    return jan
def casinha(c,x0,x1,y0,y1,h,cor,tam=.35,vid=(),teto=(.72,.71,.69),fundo=3.):
    c.cx(x0,x1,y0,y1,-fundo,h,cor,LISO,'xXyY'); c.cx(x0-tam,x1+tam,y0-tam,y1+tam,h,h+.28,teto,LISO,'xXyYzZ')
    for s in vid:
        a,b=(x0,x1) if s in 'yY' else (y0,y1); n=max(1,round((b-a)/2.6))
        for i in range(n):
            p,q=a+(b-a)*(i+.1)/n,a+(b-a)*(i+.9)/n; d={'y':y0-.03,'Y':y1+.03,'x':x0-.03,'X':x1+.03}[s]; N=np.broadcast_to({'y':[0,-1.,0],'Y':[0,1.,0],'x':[-1.,0,0],'X':[1.,0,0]}[s],(2,2,3)); P=(lambda u,z:(u,d,z)) if s in 'yY' else (lambda u,z:(d,u,z)); c.ret([[P(p,.2),P(q,.2)],[P(p,h-.5),P(q,h-.5)]],VID,ESP,N)
def piscina(l,c,x0,y0,x1,y1,deck=True,z=.4):
    (a,b),(d,e)=l.q(x0,y0),l.q(x1,y1); m=1.6; l.agua=getattr(l,'agua',[])+[(a,b,d,e)]
    if deck: c.cx(a-m,d+m,b-m,b,z-3,z+.12,(.66,.50,.36),MAD,'xXyYZ'); c.cx(a-m,d+m,e,e+m,z-3,z+.12,(.66,.50,.36),MAD,'xXyYZ'); c.cx(a-m,a,b,e,z-3,z+.12,(.66,.50,.36),MAD,'xXyYZ'); c.cx(d,d+m,b,e,z-3,z+.12,(.66,.50,.36),MAD,'xXyYZ')
    c.quad((a,b,z+.02),(d,b,z+.02),(d,e,z+.02),(a,e,z+.02),AG,AGUA)
    for i in range(max(2,int((d-a)/2.4))): x=a+(i+.5)*2.4; c.cx(x-.3,x+.3,e+.3,e+1.5,z+.12,z+.45,(.93,.92,.88),LISO,'xXyYZ')
    l.luz+= [((a*(1-t)+d*t),(b+e)/2,z+.6,260,(.35,.85,1.),.2) for t in (.25,.75)]
def muro(l,c,P,h=2.2,cor=(.74,.70,.64)):
    L=[l.q(*p) for p in P]
    for (ax,ay),(bx,by) in zip(L,L[1:]):
        w=math.hypot(bx-ax,by-ay); n=max(1,round(w/12)); 
        for i in range(n):
            p,q=(ax+(bx-ax)*i/n,ay+(by-ay)*i/n),(ax+(bx-ax)*(i+1)/n,ay+(by-ay)*(i+1)/n); l.lz.append(('muro',p,q,h,cor))
def play(c,x,y,cores=((.85,.30,.12),(.95,.74,.15),(.12,.50,.42))):
    for i in (0,2.2):
        for a in (-.7,.7):
            for b in (-.7,.7): c.cx(x+i+a-.06,x+i+a+.06,y+b-.06,y+b+.06,0,2.5,cores[1],LISO,'xXyY')
        c.cx(x+i-.8,x+i+.8,y-.8,y+.8,1.1,1.2,cores[2]); c.torno(x+i,y,[(1.15,2.4),(.05,3.3)],cores[0],LISO,8)
    c.ret([[(x-.8,y-.35,1.2),(x-.8,y+.35,1.2)],[(x-3.2,y-.35,.15),(x-3.2,y+.35,.15)]],cores[2],LISO)
def guarda(c,x0,y0,x1,y1,z=0,h=1.0): c.cx(min(x0,x1)-.03,max(x0,x1)+.03,min(y0,y1)-.03,max(y0,y1)+.03,z,z+h,(.20,.20,.21),INOX,'xXyYZ')
# ---- fachada do Mirage Itavuvu, pela perspectiva do book: canto liso, sacada embutida, moldura branca em grupos de andar, tijolo so embaixo
def mirage(c,R,n,h,base):
    pol=unary_union([box(*r).buffer(.001,join_style=2) for r in R]).simplify(.02); H=base+n*h; E=list(pol.exterior.coords)
    if not pol.exterior.is_ccw: E=E[::-1]
    BR,CZ,TI,DK,DT=(.87,.87,.885),(.56,.555,.57),(.345,.222,.172),(.205,.20,.205),(.225,.165,.145)
    GR_=[(0,3,TI),(5,6,CZ),(8,10,BR),(12,14,BR),(16,18,BR),(20,23,BR)]; esc={4,7,11,15,19}
    zona=lambda k:next((q[2] for q in GR_ if q[0]<=k<=q[1]),DK); fundo_=lambda k:DT if k<4 else DK; faixa=lambda k:(.84,.83,.83) if k<4 else (.50,.495,.51) if k<8 else (.70,.70,.72)
    for (ax,ay),(bx,by) in zip(E,E[1:]):
        L=math.hypot(bx-ax,by-ay)
        if L<.05: continue
        ux,uy=(bx-ax)/L,(by-ay)/L; nx,ny=uy,-ux; N=np.broadcast_to([nx,ny,0.],(2,2,3)); up=np.broadcast_to([0,0,1.],(2,2,3)); P=lambda u,d,z:(ax+ux*u+nx*d,ay+uy*u+ny*d,z)
        def face(a,b,z0,z1,k,mat=FACH,d=0.): c.ret([[P(a,d,z0),P(b,d,z0)],[P(a,d,z1),P(b,d,z1)]],k,mat,N)
        def lado(u,s,d0,d1,z0,z1,k,mat=FACH): c.ret([[P(u,d0,z0),P(u,d1,z0)],[P(u,d0,z1),P(u,d1,z1)]],k,mat,np.broadcast_to([ux*s,uy*s,0.],(2,2,3)))
        def tampa(a,b,d0,d1,z,s,k,mat=LISO): c.ret([[P(a,d0,z),P(b,d0,z)],[P(a,d1,z),P(b,d1,z)]],k,mat,up*s)
        def rel(a,b,z0,z1,d,k,lados=True):                     # relevo saindo da parede
            face(a,b,z0,z1,k,FACH,d); tampa(a,b,0,d,z1,1,k); tampa(a,b,0,d,z0,-1,k)
            if lados: lado(a,-1,0,d,z0,z1,k); lado(b,1,0,d,z0,z1,k)
        def jl(u,lg,z0,z1,d=.0): a=u-lg/2; face(a-.06,a+lg+.06,z0-.06,z1+.06,(.93,.93,.93),LISO,d+.02); face(a,a+lg,z0,z1,VID,ESP,d+.035); lg>1 and face(u-.025,u+.025,z0,z1,(.93,.93,.93),LISO,d+.05)
        if L<15:                                                # empena de janelas com pilar branco
            i=0
            while i<n:
                j=i
                while j+1<n and zona(j+1)==zona(i) and fundo_(j+1)==fundo_(i) and j-i<4: j+=1
                face(0,L,base+i*h-(4. if i==0 else 0),base+(j+1)*h,TI if i<4 else DK); i=j+1
            cols=max(4,round(L/2.1)); w=L/cols
            for a_,b_,k_ in GR_:
                z0,z1=base+a_*h,base+(b_+1)*h; cr=tuple(v*.84 for v in TI) if k_==TI else k_
                if k_!=TI: rel(0,L,z1-.34,z1,.13,cr); rel(0,L,z0,z0+.30,.13,cr)
                for q in range(cols+1):
                    lg=.34 if q in(0,cols) else .52+.22*(q%2); u=min(max(q*w,lg/2),L-lg/2); (rel(u-lg/2,u+lg/2,z0+.30,z1-.34,.11,cr) if k_!=TI else (q%2 and face(u-lg/2,u+lg/2,z0,z1,cr,FACH,.012)))
            for k in range(n):
                z=base+k*h
                for q in range(cols): jl((q+.5)*w,1.15 if q%3!=1 else .62,z+(.98 if q%3!=1 else 1.4),z+2.12)
        else:
            CP=4.4; FR=.55; rabo=5.2 if L>27 else 0; ini=FR+rabo; fim=L-CP; mod=[('S',3.1),('J',1.85),('S',2.5),('J',1.85),('J',1.85)]; V=[]; t=0; i=0
            while t<fim-ini-1.2: V.append(mod[i%5]); t+=V[-1][1]; i+=1
            k_=(fim-ini)/t; u=fim; B=[]                        # comeca no canto liso
            for m_,lg in V: B.append((m_,u-lg*k_,u)); u-=lg*k_
            # canto liso, por grupo de andares
            for a_,b_,cr in GR_+[(e,e,DK) for e in sorted(esc)]:
                z0,z1=base+a_*h,base+(b_+1)*h; z0-=4. if a_==0 else 0; face(fim,L,z0,z1,cr,FACH,.0)
                if cr==BR or cr==CZ: rel(fim,L,z1-.16,z1,.07,cr,False); rel(0,FR,z0,z1,.12,cr)
                else: face(0,FR,z0,z1,cr)
                for z in np.arange(z0+h,z1-.5,h): face(fim,L,z-.018,z+.018,tuple(v*.72 for v in cr),FACH,.006)
                if rabo:                                         # fim da fachada: reentrancia escura e moldura com janelas
                    face(FR,ini,z0,z1,DT if a_<4 else DK)
                    if cr!=DK: rel(FR,ini-1.7,z1-.3,z1,.12,tuple(v*.84 for v in cr) if cr==TI else cr); [rel(x,x+.42,z0+(4. if a_==0 else 0),z1-.3,.12,tuple(v*.84 for v in cr) if cr==TI else cr) for x in (FR+1.35,ini-2.1)]
            for k in range(n):
                z=base+k*h; cr=faixa(k); rel(ini,fim,z-.32,z+.50,.10,cr,False); face(ini,fim,z+.50,z+.56,(.93,.93,.94),LISO,.105)
                if rabo: jl(FR+.75,1.0,z+.98,z+2.12); jl(FR+2.35,.6,z+1.4,z+2.12); jl(ini-.85,1.1,z+.98,z+2.12)
                for m_,a,b in B:
                    zt=z+h-.32
                    if m_=='J': face(a,b,z+.5,zt,fundo_(k)); jl((a+b)/2,1.2,z+.95,z+2.15)
                    else:
                        D=-1.35; q=(.80,.72,.60); face(a,b,z,zt,(.74,.70,.64),LISO,D); dv=a+(b-a)*.62; face(a+.12,dv,z+.03,z+2.2,VID,ESP,D+.03); face((a+.12+dv)/2-.03,(a+.12+dv)/2+.03,z+.03,z+2.2,(.93,.93,.93),LISO,D+.05)
                        lado(a,1,D,0,z,zt,fundo_(k)); lado(b,-1,D,0,z,zt,fundo_(k)); tampa(a,b,D,0,z+.02,1,(.66,.63,.60),PORC); tampa(a,b,D,0,zt,-1,q); tampa(a,b,-.06,.1,z+.56,1,cr); lado_=face(a,b,z+.0,z+.5,cr,LISO,-.08)
                        c.ret([[P(a,.02,z+.98),P(b,.02,z+.98)],[P(a,.02,z+1.03),P(b,.02,z+1.03)]],(.22,.22,.23),INOX,N)
                        for g in range(1,7): x=a+(b-a)*g/7; face(x-.012,x+.012,z+.56,z+.98,(.22,.22,.23),INOX,.02)
        face(0,L,H,H+1.5,BR); rel(-.08,L+.08,H+1.28,H+1.5,.12,(.93,.93,.94),False)
    for r in F.rets(pol): c.quad((r[0],r[2],H+.03),(r[1],r[2],H+.03),(r[1],r[3],H+.03),(r[0],r[3],H+.03),(.50,.42,.36),PORC)
    c.cx(-7,3,-9,-3,H,H+3.1,(.30,.29,.30),LISO,'xXyY'); c.cx(-7.15,3.15,-9.15,-2.85,H+3.0,H+3.2,(.24,.23,.24),LISO,'xXyYZ'); rd=random.Random(5)
    for r in F.rets(pol.buffer(-.35,join_style=2)):
        for (p,q,s_,t) in ((r[0],r[1],r[2],r[2]+.7),(r[0],r[1],r[3]-.7,r[3])):
            for i in range(int((q-p)/2.2)): g=rd.uniform(.8,1.2); c.fofo(p+i*2.2,p+i*2.2+1.9,s_,t,H,H+rd.uniform(1.1,1.6),(.23*g,.36*g,.13*g),FOLHA,.2)
P={}
# ---------------- Mirage Itavuvu: duas torres em L, giradas 180 graus uma da outra
def itav():
    l=Lote(.16,(505,480),-26,((843,672),(-3622,-3761)),[(165,672),(843,672),(872,600),(872,290),(978,262),(998,208),(128,395)]); l.n='itav'
    ter=(.46,.24,.16); dk=(.235,.225,.235); br=(.84,.83,.84); mid=(.58,.57,.60)
    cor=lambda k,nx,ny,L: dk if k in (1,6,7,13,20) else ter if k<6 else mid if k<13 and (k//3)%2 else br
    R=[(-19,-13,19,1),(6,1,19,17)]                             # L com o braco virado para a avenida
    tc=Cena(); mirage(tc,R,24,2.86,3.2); l.torre=tc
    a=l.q(751,476); l.T=[[a[0],a[1],0],[*l.q(450,533),math.pi]]; l.dif=True
    c=Cena(); q=l.q; emb=(.62,.57,.52)
    # embasamento: garagem de dois niveis sob o jardim
    def bl(x0,y0,x1,y1,h,cor_=emb,t=(.60,.58,.55)): (a,b),(d,e)=q(x0,y0),q(x1,y1); c.cx(a,d,b,e,-9,h,cor_,LISO,'xXyY'); c.cx(a,d,b,e,h-.01,h,t,PORC,'Z')
    bl(262,300,868,670,3.1); bl(140,392,262,670,3.1,(.55,.40,.30),(.62,.48,.35))
    for x0,y0,x1,y1 in ((425,485,625,515),(590,578,785,600),(425,415,452,470)): a,b=q(x0,y0); d,e=q(x1,y1); c.fofo(a,d,b,e,3.1,3.9,(.24,.36,.15),FOLHA,.2)
    for x0,y0,x1,y1 in ((497,455,622,482),(588,524,765,552)): a,b=q(x0,y0); d,e=q(x1,y1); casinha(c,a,d,b,e,6.4,(.56,.50,.45),.4,'yY',fundo=-3.1)
    a,b=q(160,480); d,e=q(203,560)
    c.quad((a,b,3.16),(d,b,3.16),(d,e,3.16),(a,e,3.16),AG,AGUA); a,b=q(172,585); d,e=q(203,606); c.quad((a,b,3.16),(d,b,3.16),(d,e,3.16),(a,e,3.16),AG,AGUA)
    a,b=q(143,398); d,e=q(232,452); c.cx(a,d,b,e,3.1,3.14,(.10,.52,.54),PORC,'Z'); c.cx(a+4,d-4,b+1,e-1,3.14,3.16,(.86,.42,.16),PORC,'Z')
    for z in (.9,1.8,2.7): c.cx(a-.05,d+.05,b-.06,b,3.1+z-.03,3.1+z+.03,(.7,.7,.7),INOX,'yYZ')
    a,b=q(188,612); d,e=q(243,655); casinha(c,a,d,b,e,6.2,(.70,.64,.58),.5,'xy',fundo=-3.1); play(c,*q(236,478))
    # lojas e portaria na avenida
    a,b=q(872,300); d,e=q(905,640); c.cx(a,d+.6,b,e,3.7,4.25,(.82,.79,.75),LISO,'xXyYzZ'); casinha(c,a,d-2,b+4,e-4,3.7,(.27,.19,.155),.05,'X',(.27,.19,.155)); c.cx(a,a+3,b,e,4.25,6.1,(.27,.19,.155),LISO,'xXyYZ'); c.cx(a-.1,a+3.2,b-.1,e+.1,6.1,6.4,(.84,.82,.79),LISO,'xXyYzZ')
    l.ret(128,200,1000,672,GR); l.pol([(880,290),(1000,262),(950,672),(845,672)],CO); l.vagas(905,330,935,470); l.via([(1140,180),(1000,690)],17,AS,True); l.fila([(1005,250),(925,640)],9); l.fila([(150,388),(600,292),(860,235)],7)
    l.arv([(150,385),(185,390),(215,395),(140,455),(150,565),(215,520),(510,495),(555,495),(595,495),(660,505),(718,505)],(.55,.8),'palma'); [i.append(3.1) for i in l.I['palma']]
    for x in (300,400,500,600,700,800): l.lampada(x,500,6.5,700)
    for y in (330,430,530,620): l.lampada(890,y,3.2,500)
    l.laz=c; l.w=86; l.sol=62; return l
# ---------------- Mirage Clube de Campo: tres laminas iguais em volta do patio
def camp():
    l=Lote(.2847,(1840,600),-26.6,((1667,855),(1513,-734)),[(1670,38),(1715,120),(1735,160),(1800,345),(1940,475),(2060,535),(2260,695),(2350,765),(2085,775),(1960,800),(1840,840),(1740,862),(1667,855),(1668,610),(1660,200),(1655,120)]); l.n='camp'
    br=(.64,.62,.64); mr=(.30,.195,.145); dk=(.215,.20,.205); lv=(.82,.81,.83)
    cor=lambda k,nx,ny,L: mr if k<8 else (lv if abs(nx)>.5 else br)
    tc=Cena(); W=19.5; torre(tc,[(-W,-6.4,W,6.4),(-3.5,-7.4,3.5,7.4)],23,2.82,cor,6.5,sac=lambda nx,ny,L:abs(ny)>.5,base=3.3,topo=(.24,.22,.225),pain=lambda k,nx,ny:dk if abs(ny)>.5 else None,deck=(.58,.44,.33),verde=.01,platibanda=1.4); l.torre=tc; l.dif=True
    l.T=[[*l.q(1770,640),0],[*l.q(1950,700),math.radians(41)],[*l.q(1772,806),0]]
    c=Cena(); q=l.q
    l.pol([(1670,38),(1715,120),(1735,160),(1800,345),(1940,475),(2060,535),(2260,695),(2350,765),(2085,775),(1960,800),(1840,840),(1740,862),(1667,855),(1668,610),(1660,200),(1655,120)],GR)
    l.mata([(1700,330),(1790,350),(1930,480),(2055,545),(2250,700),(2320,758),(2080,765),(2010,735),(1880,630),(1690,625),(1672,500),(1672,350)],7.5)
    l.op.append(('l',[q(1690,480),q(1760,510),q(1850,520),q(1950,565),q(2060,630),q(2180,695)],3.2,(92,150,150))); l.op.append(('l',[q(1800,420),q(1775,470),q(1800,515)],2.2,(92,150,150)))
    l.pol([(1672,628),(1870,645),(2010,740),(1950,790),(1840,830),(1672,832)],PI)
    for y in (668,700,735,768): l.vagas(1690,y,1860 if y<760 else 1830,y+17,2.5,.6)
    l.ret(1662,200,1672,610,CO); a,b=q(1664,120); l.quadra(1672,128,1705,182,(222,198,150)); l.ret(1672,195,1745,238,DK); l.ret(1680,250,1755,312,DK)
    piscina(l,c,1722,202,1738,234); piscina(l,c,1690,292,1738,306); piscina(l,c,1690,264,1704,284)
    a,b=q(1674,198); d,e=q(1704,234); casinha(c,a,d,b,e,3.2,(.72,.66,.58),.6,'X'); a,b=q(1674,318); d,e=q(1728,352); casinha(c,a,d,b,e,3.4,(.66,.58,.50),.6,'yX'); play(c,*q(1676,268))
    # lojas em curva e marquise de chegada
    for (x0,y0),(x1,y1),n in (((1842,808),(1925,785),3),((1940,775),(2010,722),2)):
        a,b=q(x0,y0); d,e=q(x1,y1); L=math.hypot(d-a,e-b)
        with em(c,(a+d)/2,(b+e)/2,0,math.atan2(e-b,d-a)): casinha(c,-L/2,L/2,-5,5,4.6,(.40,.36,.34),.5,'Y',(.30,.28,.28)); c.cx(-L/2-.4,L/2+.4,4.9,5.6,3.3,4.9,(.16,.15,.15),LISO)
    a,b=q(1712,826); d,e=q(1832,832); c.cx(a,d,b,e+2,3.6,4.1,(.36,.24,.17),MAD)
    l.op.append(('l',[q(1560,870),q(1667,880),q(1760,882),q(1850,862),q(1960,822),q(2085,795),q(2370,785)],13,AS)); l.op.append(('f',[q(1667,880),q(1760,882),q(1850,862),q(1960,822),q(2085,795),q(2370,785)])); l.fila([(1680,864),(1760,868),(1845,848),(1960,808),(2080,783)],8); l.arv([(1684,262),(1745,258),(1748,300),(1728,245),(1715,310)],(.6,.9),'palma'); l.fila([(1668,360),(1668,600)],9)
    for x in (1700,1760,1820,1880): l.lampada(x,735,5,900)
    for x,y in ((1860,842),(1910,826),(1965,802),(1740,855),(1690,850)): l.lampada(x,y,4,600)
    for x,y in ((1690,215),(1745,275),(1700,340)): l.lampada(x,y,3.2,400)
    l.laz=c; l.w=166; return l
# ---------------- Apoena Mangal: torre unica sobre base verde
def apoe():
    l=Lote(1.,(0,0),5.9,((0,19.3),(-2366,1543.5)),[(-23,-19.3),(23,-19.3),(23,19.3),(-23,19.3)]); l.n='apoe'
    br=(.87,.84,.80); dk=(.27,.24,.225); mr=(.52,.45,.38)
    tc=Cena(); R=[(-15,-9,-5.5,2),(-13.5,2,-3.5,10.5),(-5.5,-4,5.5,2),(-2.5,2,6.5,10),(5.5,-8.5,15,2.5),(-9.5,10.5,-6,12),(1.2,10,4.6,11.5)]
    torre(tc,R,19,3.05,lambda k,nx,ny,L: dk if L<3 else br,8.6,smin=3.2,sac=lambda nx,ny,L:(ny>.5 and 3.2<L<3.7) or (nx>.5 and L>6),base=12.2,topo=(.40,.34,.30),sacor=lambda k:mr,verde=.55,platibanda=1.6,jcor=(.30,.29,.28),coroa=4,fundo=12.2); l.torre=tc; l.T=[[0,-2.5,math.radians(25)]]; l.dif=True
    c=Cena(); c.cx(-22.5,22.5,-19,18.2,-9,12,(.62,.59,.55),LISO,'xXyY'); c.cx(-22.5,22.5,-19,18.2,11.99,12,(.66,.60,.52),PORC,'Z'); rd=random.Random(4)
    for i in range(46):                                          # cortina verde da fachada
        x=-21.6+i*.95; 
        if -5<x<5 : z0=5.2
        else: z0=rd.uniform(3.4,5)
        g=rd.uniform(.75,1.2); c.fofo(x,x+1.1,18.1,18.75,z0,rd.uniform(9.4,11.6),(.25*g,.38*g,.14*g),FOLHA,.25)
    for x in np.arange(-22,22.5,2.2): c.cx(x-.05,x+.05,18.5,18.62,3,12,(.30,.27,.25),INOX,'xXyY')
    c.cx(-22.5,22.5,18.1,18.3,11.9,13,(.55,.50,.45),LISO); c.cx(-5,5,18.2,20.6,3.4,3.8,(.80,.77,.72),LISO); casinha(c,-4.4,4.4,17.4,19,3.4,(.86,.83,.78),.1,'Y')
    for (x0,y0,x1,y1) in ((8,8,19,14),(-20,-15,-14,-9)): c.cx(x0-1.3,x1+1.3,y0-1.3,y1+1.3,12,12.1,(.62,.47,.34),MAD,'xXyYZ'); c.quad((x0,y0,12.14),(x1,y0,12.14),(x1,y1,12.14),(x0,y1,12.14),AG,AGUA); l.luz.append(((x0+x1)/2,(y0+y1)/2,12.8,260,(.35,.85,1.),.2))
    casinha(c,-21,-12,6,14,15.3,(.70,.63,.55),.5,'XY',fundo=-12)
    l.op.append(('p',[(-40,18),(40,18),(40,20.6),(-40,20.6)],CO)); l.op.append(('l',[(-40,25),(40,25)],8.5,AS)); l.op.append(('p',[(-23,-19.3),(23,-19.3),(23,19.3),(-23,19.3)],(150,142,130))); l.fila([(-20,20),(20,20)],8,(.45,.65))
    for x,y in ((7,15),(20,15),(20,7),(-21,-7),(-13,-16),(17,-14)): l.I['palma'].append([x,y,x%6,.55,12.0])
    for x in (-16,-6,6,16): l.luz.append((x,20.2,1.2,500,(1.,.80,.52),.15))
    for x,y in ((-18,16),(0,15),(19,0),(-20,0)): l.luz.append((x,y,15.5,500,(1.,.80,.52),.15))
    l.laz=c; l.w=45; return l
# ---------------- Bonelli: Morada do Horto e Morada Boa Vista (6 apartamentos por andar)
RB=[(-13.4,-8.6,-4.2,8.6),(4.2,-8.6,13.4,8.6),(-4.2,-7.4,4.2,-1.2),(-4.2,1.2,4.2,7.4),(-4.4,-1.3,4.4,1.3)]
def hort():
    l=Lote(.135,(329,547),-99,((329,918),(-5665,-4903)),[(107,176),(551,176),(551,918),(107,918)]); l.n='hort'
    bg=(.72,.655,.56); br=(.88,.86,.82); ver=(.40,.20,.15); dk=(.27,.19,.16)
    tc=Cena(); torre(tc,RB,18,2.8,lambda k,nx,ny,L: bg if abs(nx)>.5 and L>5 else br,5.6,sac=lambda nx,ny,L:abs(nx)>.5 and L>9,topo=(.84,.82,.77),barra=lambda k,nx,ny:(ver if k%3 else dk) if abs(ny)>.5 and k else None,sacor=lambda k:ver if k%3 else dk,platibanda=1.5); l.torre=tc; l.T=[[*l.q(331,364),0],[*l.q(331,738),0]]; l.dif=True
    c=Cena(); q=l.q; l.ret(107,176,551,918,GR); l.via([(145,240),(145,905)],6.4); l.via([(520,240),(520,905)],6.4); l.via([(130,228),(535,228)],6.4); l.via([(130,850),(535,850)],6.4); l.ret(230,432,430,672,CO)
    for x0,y0,x1,y1 in ((110,222,142,840),(186,270,218,800),(518,250,550,890),(440,270,472,800)): l.vagas(x0,y0,x1,y1)
    for x0,y0,x1,y1 in ((150,178,518,210),(232,254,428,286),(232,812,428,846),(290,884,540,914)): l.vagas(x0,y0,x1,y1)
    l.quadra(372,446,426,542,(70,130,50)); l.ret(330,446,370,534,(190,110,60)); play(c,*q(348,480))
    piscina(l,c,334,612,402,662); piscina(l,c,360,560,408,584); a,b=q(308,630); c.tubo([(a,b,0),(a,b,3.2),(a+1.5,b-1,3.1),(a+3,b,2),(a+4,b+1.5,.6)],.45,(.90,.45,.18),LISO,8)
    for x0,y0,x1,y1 in ((234,462,280,560),(234,582,280,660)): a,b=q(x0,y0); d,e=q(x1,y1); casinha(c,a,d,b,e,3.2,(.66,.40,.30),.5,'X')
    a,b=q(150,862); d,e=q(222,905); c.cx(a,d,b,e,4.1,4.5,(.40,.34,.30),LISO); casinha(c,a+6,d,b+1,e-1,4.1,(.82,.77,.68),.1,'xY')
    muro(l,c,[(107,918),(107,176),(551,176),(551,918),(230,918)]); l.op.append(('p',[q(60,920),q(600,920),q(600,938),q(60,938)],CO)); l.op.append(('l',[q(60,972),q(600,972)],8.5,AS)); l.fila([(240,928),(540,928)],7); l.fila([(324,440),(324,660)],6,(.4,.6)); l.arv([(124,184),(540,184),(540,880),(290,548),(300,570)],(.6,.9)); l.arv([(420,560),(420,660),(318,600)],(.5,.7),'palma')
    for y in (260,400,540,680,820): l.lampada(166,y,5,800); l.lampada(495,y,5,800)
    for x,y in ((186,900),(300,500),(300,620),(380,545)): l.lampada(x,y,3.4,500)
    l.laz=c; l.w=62; return l
def boav():
    l=Lote(1.,(0,0),-27.2,((0,83),(-1,-1)),[(-24.9,-83.2),(24.9,-83.2),(24.9,83.2),(-24.9,83.2)]); l.o=[3221.5,-2235.5]; l.n='boav'
    bg=(.69,.62,.52); br=(.87,.86,.83)
    tc=Cena(); torre(tc,RB,22,2.8,lambda k,nx,ny,L: br if k==9 else bg if abs(nx)>.5 else br,5.6,sac=lambda nx,ny,L:abs(nx)>.5 and L>9,topo=(.66,.59,.49),barra=lambda k,nx,ny:bg if abs(ny)>.5 and k and k!=9 else None,sacor=lambda k:bg,platibanda=1.5); l.torre=tc; l.T=[[0,-38,0],[0,38,0]]; l.dif=True
    c=Cena(); l.op.append(('p',[(-24.9,-83.2),(24.9,-83.2),(24.9,83.2),(-24.9,83.2)],GR)); q=l.q
    for x in (-18,18): l.via([(x,-76),(x,76)],6)
    for y in (-76,76): l.via([(-20,y),(20,y)],6)
    l.ret(-14,-24,14,24,CO)
    for x in (-24.6,15.2-.9): pass
    for x0,x1 in ((-24.6,-20.9),(20.9,24.6)): l.vagas(x0,-72,x1,72)
    for y0,y1 in ((-72,-54),(-26+3,-26+3)): 
        if y0!=y1: l.vagas(-14,y0,14,y0+4.8); l.vagas(-14,y0+10,14,y0+14.8)
    l.vagas(-14,56,14,60.8); l.vagas(-14,66,14,70.8)
    l.quadra(-13,-23,0,-8,(70,130,50)); play(c,8,-16); piscina(l,c,-11,6,5,14); piscina(l,c,-9,-4,0,1); c.tubo([(-13,9,0),(-13,9,3.2),(-12,7,3.1),(-10.5,7.5,2),(-9.5,9,.6)],.45,(.20,.30,.72),LISO,8); casinha(c,8,13.5,0,20,3.2,(.72,.63,.52),.5,'x'); casinha(c,-13,0,19,23.5,3.2,(.72,.63,.52),.5,'y')
    casinha(c,-6,2,76,81,3.6,(.72,.63,.52),.5,'XY'); c.cx(-6,13,75.5,81.5,3.6,4.1,(.45,.38,.32),LISO)
    muro(l,c,[(-24.9,83.2),(-24.9,-83.2),(24.9,-83.2),(24.9,83.2)]); l.op.append(('l',[(-60,90),(60,90)],8.5,AS)); l.fila([(-22,84.5),(22,84.5)],7); l.fila([(-14.5,-70),(-14.5,70)],9,(.4,.6)); l.fila([(14.5,-70),(14.5,70)],9,(.4,.6)); l.arv([(6,5),(6,15),(-13,2)],(.5,.7),'palma')
    for y in (-60,-20,20,60): l.lampada(-16,y,5,900); l.lampada(16,y,5,900)
    l.lampada(3,80,3.4,600); l.laz=c; l.w=92; return l
# ---------------- MRV: bloco de terreo + 3, quatro apartamentos por andar
RM=[(-7.1,-9.6,7.1,-1.6),(-7.1,1.6,7.1,9.6),(-2.6,-1.7,2.6,1.7)]
def mrv(tipo):
    c=Cena()
    if tipo=='dour': a,b,d=(.66,.665,.69),(.285,.29,.325),(.82,.82,.83); cor=lambda k,nx,ny,L: (b if L<6 else a if abs(ny)>.5 else d); pain=lambda k,nx,ny:b if k==3 or abs(nx)>.5 else None
    else: a,b,d=(.87,.86,.83),(.55,.36,.27),(.80,.78,.74); cor=lambda k,nx,ny,L: (b if L<6 else a); pain=lambda k,nx,ny:((.36,.45,.28),(.60,.38,.26),(.36,.45,.28),(.72,.62,.44))[k] if abs(ny)>.5 else None
    torre(c,RM,4,2.72,cor,4.9,sac=lambda nx,ny,L:abs(nx)>.5 and L>7,topo=(.74,.74,.74) if tipo=='dour' else (.86,.85,.82),pain=pain,platibanda=.9,coroa=1.6); return c
def pares(l,L):                                              # (x esquerda, y, quantos blocos lado a lado, passo)
    for x,y,n,p in L:
        for i in range(n): l.T.append([*[round(v,2) for v in l.q(x+i*p,y)],0])
def dour():
    l=Lote(.483,(895,345),0,((798,555),(0,0)),[(803,128),(820,116),(838,122),(880,165),(935,200),(985,222),(1004,245),(1006,285),(998,420),(994,535),(930,552),(850,568),(808,566),(800,545)]); l.n='dour'
    # encaixe pelos cantos do terreno no satelite: canto da frente (NE), ponta (SO)
    A=(-6020+(1412-910)*.9333,230+(112-4)*.9333); B=(-6020+(1318-910)*.9333,230+(318-4)*.9333); pa,pb=l.q(798,555),l.q(798,118); dx,dy=B[0]-A[0],B[1]-A[1]; l.e*=math.hypot(dx,dy)/math.hypot(pb[0]-pa[0],pb[1]-pa[1]); l.g=math.degrees(math.atan2(dy,dx))+90; a=math.radians(l.g); l.r=(math.cos(a),math.sin(a)); pa=l.q(798,555); l.o=[A[0]-pa[0]*l.r[0]+pa[1]*l.r[1],A[1]-pa[0]*l.r[1]-pa[1]*l.r[0]]; l.terr=[l.q(*p) for p in [(803,128),(820,116),(838,122),(880,165),(935,200),(985,222),(1004,245),(1006,285),(998,420),(994,535),(930,552),(850,568),(808,566),(800,545)]]
    l.torre=mrv('dour'); q=l.q; c=Cena(); l.op.append(('p',l.terr,GR)); pares(l,[(848,y,2,29) for y in (228,272,316,356,433,481,525)]+[(943,y,2,29) for y in (263,308,350)]); l.T.append([*[round(v,2) for v in q(842,182)],math.radians(38)])
    l.via([(905,200),(905,548)],6); l.via([(822,200),(822,552)],5); l.via([(822,394),(985,394)],6); l.via([(822,552),(905,552)],5)
    for y0,y1 in ((210,380),(408,540)): l.vagas(893,y0,902,y1,2.4,.5); l.vagas(909,y0,918,y1,2.4,.5); l.vagas(808,y0,817,y1,2.4,.5)
    l.ret(925,410,990,540,CO); piscina(l,c,938,510,982,524); piscina(l,c,930,488,940,498); a,b=q(930,462); d,e=q(962,478); casinha(c,a,d,b,e,3.3,(.70,.68,.68),.5,'yY'); a,b=q(945,436); d,e=q(965,450); casinha(c,a,d,b,e,3.1,(.62,.56,.50),.5,'x'); play(c,*q(975,455)); a,b=q(968,384); d,e=q(984,392); casinha(c,a,d,b,e,3.6,(.85,.84,.84),.3,'xy'); c.cx(a-3,d+4,e,e+9,4.6,5.5,(.22,.22,.25),LISO)
    l.fila([(806,135),(806,560)],11,(.45,.7)); l.fila([(840,130),(880,172),(935,208),(1000,250),(1000,530),(860,562)],11,(.45,.75)); l.fila([(870,212),(870,540)],12,(.4,.55))
    for y in (210,270,330,394,450,520): l.lampada(905,y,5.5,1000); l.lampada(822,y,5.5,800)
    for x,y in ((960,505),(960,470),(976,400)): l.lampada(x,y,3.5,600)
    l.laz=c; l.w=115; l.dif=False; return l
def davo():
    K=.4147; l=Lote(K,(700,670),220,((690,1268),(-8368,842)),[(478,62),(575,62),(680,310),(930,860),(712,912),(800,1268),(617,1268),(617,1163),(494,1163)]); l.n='davo'; l.torre=mrv('davo'); q=l.q; c=Cena(); l.op.append(('p',l.terr,GR))
    Y=[494,592,690,789,887,985,1084]; pares(l,[(518,y,2,36) for y in Y]+[(605,y,1,0) for y in Y[:3]]+[(602,y,2,36) for y in Y[3:]]+[(724,1098,1,0),(724,1168,1,0)])
    l.mata([(480,64),(572,66),(600,130),(482,135)],7); l.mata([(690,545),(770,520),(800,590),(870,735),(850,770),(700,750),(672,640)],7); l.mata([(600,140),(676,320),(740,450),(690,460),(600,360),(490,340),(484,140)],11,(.5,.9)); l.mata([(790,790),(880,770),(915,850),(800,880)],11,(.5,.8))
    l.via([(646,470),(646,735),(680,760),(684,1262)],7)
    for y in Y: l.via([(500,y+49),(650 if y<700 else 684,y+49)],5.5); l.vagas(504,y+30,625 if y<700 else 655,y+41,2.5,.45); l.vagas(504,y+57,625 if y<700 else 655,y+67,2.5,.45)
    l.vagas(658,480,668,690,2.5,.4); l.vagas(694,770,704,1060,2.5,.4); l.pol([(617,1235),(790,1235),(800,1268),(617,1268)],AS)
    for x0,y0,x1,y1 in ((716,864,736,876),(728,1030,742,1042)): a,b=q(x0,y0); d,e=q(x1,y1); casinha(c,a,d,b,e,3.0,(.62,.46,.34),.5,'xY')
    play(c,*q(756,868)); a,b=q(672,1232); d,e=q(694,1244); casinha(c,a,d,b,e,3.5,(.66,.40,.28),.9,'yY'); muro(l,c,[(494,1163),(478,140)]); muro(l,c,[(712,912),(800,1268)]); muro(l,c,[(494,1163),(617,1163),(617,1240)])
    l.fila([(630,480),(630,690)],11,(.45,.7)); l.fila([(662,770),(662,1190)],12,(.45,.7)); l.fila([(498,480),(498,1150)],14,(.4,.6)); l.arv([(500,360),(540,380),(620,420),(740,1120),(760,1190),(745,1040),(650,1200)],(.5,.8))
    for y in range(490,1260,70): l.lampada(646 if y<740 else 684,y,6,1100)
    for y in Y: l.lampada(560,y+49,6,1000)
    l.laz=c; l.w=262; l.dif=False; return l
P.update(itav=itav,camp=camp,apoe=apoe,hort=hort,boav=boav,dour=dour,davo=davo)
def leve(alt=6.5,sem=1):                                     # arvore barata, para mata e avenida
    c=Cena(); rd=random.Random(sem); c.tubo([(0,0,0),(0,0,alt*.5)],.13,(.36,.28,.21),LISO,4)
    for x,y,z,r in ((0,0,.66,.27),(.17,.06,.55,.19),(-.13,.13,.56,.20),(-.03,-.17,.54,.19)):
        n=6; a=np.linspace(0,2*np.pi,n+1); L=[]
        for t in (-1.35,-.5,.35,1.45): L.append([((x+r*math.cos(t)*math.cos(b+t)*(1+.16*math.sin(3*b+sem)))*alt,(y+r*math.cos(t)*math.sin(b+t)*(1+.16*math.sin(3*b+sem)))*alt,(z+r*.92*math.sin(t))*alt) for b in a])
        g=.82+.36*(z-.5)*2.4; c.ret(L,(.235*g,.36*g,.135*g),FOLHA)
    return c
MOD=dict(palma=F.MOD['palma'],arl=leve,arb=F.MOD['arb'],**{'car%d'%i:F.MOD['car%d'%i] for i in range(4)})
