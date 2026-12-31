# lugares de Sorocaba modelados pela planta do satelite e olhando fotos. x leste, z sul, y altura (metros)
import bpy,math,numpy as np,sys,os,json,base64
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
A_=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
NOMES=A_[0].split(','); RES=int(A_[1]); SP=int(A_[2])
V=[];F=[];K=[]
def f(p,c): i=len(V); V.extend([tuple(map(float,q)) for q in p]); F.append(tuple(range(i,i+len(p)))); K.append(c)
CRE=(.87,.83,.76);CRE2=(.78,.73,.65);BRA=(.90,.90,.89);CIN=(.60,.61,.62);ESC=(.10,.11,.12);CHU=(.33,.34,.35);TIJ=(.66,.36,.22);TIJ2=(.52,.27,.17);TIJ3=(.76,.47,.31);TEL=(.62,.33,.22);AZV=(.24,.36,.46);AZV2=(.42,.55,.64);VEV=(.20,.42,.38);VEV2=(.42,.66,.60);AZU=(.10,.27,.52);LAJ=(.74,.73,.70);PIS=(.62,.60,.56);VER=(.27,.38,.18);AMA=(.87,.66,.22)
def area(P): return sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))/2
def ori(P): return P if area(P)>0 else P[::-1]        # sentido em que a normal de fora = (dz,-dx)
def laje(P,y,c,cima=True):
    for t in tessellate_polygon([[Vector((a,b,0)) for a,b in P]]):
        q=[(P[i][0],y,P[i][1]) for i in t]; a=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))[1]
        f(q if (a>0)==cima else q[::-1],c)
class E: # uma parede: s ao longo, y altura, d para fora
    def __init__(s,a,b): s.a=np.array(a,float); v=np.array(b,float)-s.a; s.L=np.hypot(*v); s.u=v/s.L; s.n=np.array([s.u[1],-s.u[0]])
    def p(s,t,y,d=0): q=s.a+s.u*t+s.n*d; return (q[0],y,q[1])
    def q(s,t0,t1,y0,y1,d,c): f([s.p(t1,y0,d),s.p(t0,y0,d),s.p(t0,y1,d),s.p(t1,y1,d)],c)
    def cx(s,t0,t1,y0,y1,d0,d1,c,topo=None):
        J=lambda k:((math.sin(len(V)*12.9898+k*78.233)*43758.5)%1)*.02-.01
        t0-=J(1);t1+=J(2);y0-=J(3);y1+=J(4);d1+=J(5)
        s.q(t0,t1,y0,y1,d1,c); t=topo or c
        f([s.p(t0,y0,d1),s.p(t0,y0,d0),s.p(t0,y1,d0),s.p(t0,y1,d1)],c); f([s.p(t1,y0,d0),s.p(t1,y0,d1),s.p(t1,y1,d1),s.p(t1,y1,d0)],c)
        f([s.p(t1,y1,d1),s.p(t0,y1,d1),s.p(t0,y1,d0),s.p(t1,y1,d0)],t); f([s.p(t0,y0,d1),s.p(t1,y0,d1),s.p(t1,y0,d0),s.p(t0,y0,d0)],c)
    def arco(s,t,y0,y1,w,d,c,n=10):
        r=w/2; f([s.p(t+r,y0,d),s.p(t-r,y0,d)]+[s.p(t-r*math.cos(a),y1-r+r*math.sin(a),d) for a in np.linspace(0,math.pi,n)],c)
def arestas(P): P=ori(P); return [E(P[i],P[(i+1)%len(P)]) for i in range(len(P)) if math.dist(P[i],P[(i+1)%len(P)])>.4]
def vidro(e,t0,t1,y0,y1,d,c1,c2,mx=1.6,my=1.5,cai=(.62,.66,.66)):
    n=max(1,round((t1-t0)/mx)); m=max(1,round((y1-y0)/my)); e.cx(t0,t1,y0,y1,0,d,CHU)
    for i in range(n):
        for j in range(m):
            k=(math.sin(i*12.98+j*78.2+t0)*43758)%1; c=tuple(a+(b-a)*k*k for a,b in zip(c1,c2)); a,b=t0+(t1-t0)*i/n,t0+(t1-t0)*(i+1)/n; g,h=y0+(y1-y0)*j/m,y0+(y1-y0)*(j+1)/m; e.q(a+.05,b-.05,g+.05,h-.05,d+.03,c)
    for i in range(0,n+1,2): t=t0+(t1-t0)*i/n; e.cx(t-.06,t+.06,y0,y1,d,d+.16,cai)
    for j in range(0,m+1): y=y0+(y1-y0)*j/m; e.cx(t0,t1,y-.05,y+.05,d,d+.12,cai)
def topo(P,h,c=LAJ,pl=.9,cp=None,eq=1,seed=1):
    laje(ori(P),h,c)
    for e in arestas(P): e.cx(0,e.L,h-.02,h+pl,-.3,.06,cp or c)
    if not eq: return
    from random import Random; R=Random(seed); xs=[p[0] for p in P];zs=[p[1] for p in P]
    def dentro(x,z):
        d=False
        for i in range(len(P)):
            a,b=P[i],P[i-1]
            if (a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]: d=not d
        return d
    es=max(arestas(P),key=lambda e:e.L); n=0
    for _ in range(400):
        x,z=R.uniform(min(xs),max(xs)),R.uniform(min(zs),max(zs)); w,l,y=R.choice([(2.4,3.6,1.7),(1.6,1.6,1.2),(5,2.2,2.2),(9,3,.9)])
        if all(dentro(x+a,z+b) for a in(-w-2,w+2) for b in(-w-2,w+2)):
            caixa(x,z,w,l,h,h+y,es.u,(AZV2 if w==9 else CIN)); n+=1
            if n>=eq: break
def caixa(x,z,w,l,y0,y1,u=(1,0),c=CIN,t=None):
    u=np.array(u);v=np.array([-u[1],u[0]]); P=[tuple(np.array([x,z])+u*a*w/2+v*b*l/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
    for e in arestas(P): e.q(0,e.L,y0,y1,0,c)
    laje(ori(P),y1,t or c)
def tubo(x,z,r0,r1,y0,y1,c,n=16,t=None):
    A=[2*math.pi*i/n for i in range(n+1)]; P=lambda r,a,y:(x+r*math.sin(a),y,z+r*math.cos(a))
    for a,b in zip(A,A[1:]): f([P(r0,a,y0),P(r0,b,y0),P(r1,b,y1),P(r1,a,y1)],c)
    f([P(r1,a,y1) for a in A[:-1]],t or c)
def painel(e,h,c=CRE,c2=CRE2,base=CHU,passo=3.2,sul=1):
    e.q(0,e.L,0,h,0,c); e.cx(0,e.L,0,.9,0,.07,base)
    n=max(1,round(e.L/passo))
    for i in range(1,n): e.q(e.L*i/n-.035,e.L*i/n+.035,.9,h,.02,c2)
    for y in np.arange(4,h-.5,3.4): e.q(0,e.L,y-.03,y+.03,.02,c2)
    if e.L>14 and sul:
        for i in range(1,n-1,5): a,b=e.L*i/n,e.L*(i+2)/n; [e.q(a+.2,b-.2,y,y+.16,.03,tuple(a*.55+b*.45 for a,b in zip(c,c2))) for y in np.arange(4.4,h-1.2,.5)]
def doca(e,h,n=3):
    for i in range(n):
        t=e.L*(i+.5)/n
        if e.L/n>6: e.cx(t-1.9,t+1.9,0,3.6,0,.06,CIN); [e.q(t-1.8,t+1.8,y,y+.05,.08,CHU) for y in np.arange(.4,3.5,.4)]
def marquise(e,t0,t1,y,d,c=BRA,esp=.55,col=CIN,passo=7):
    e.cx(t0,t1,y,y+esp,-.2,d,c); n=max(1,round((t1-t0)/passo))
    for i in range(n+1): q=e.p(t0+.6+(t1-t0-1.2)*i/n,0,d-.7); tubo(q[0],q[2],.2,.2,0,y,col,10)
def palmeira(x,z,h=9): 
    tubo(x,z,.24,.15,0,h,(.5,.45,.38),8)
    for i in range(11):
        a=i*2.4; r=0;y=h;el=.8-(i/11)*.9
        for s in range(4):
            r2=r+math.cos(el)*.85;y2=y+math.sin(el)*.85; w=.42*(1-s*.2); k=(-math.sin(a)*w,math.cos(a)*w)
            P=lambda rr,yy,s_:(x+math.cos(a)*rr+k[0]*s_,yy-(.12 if s_ else 0),z+math.sin(a)*rr+k[1]*s_)
            f([P(r,y,-1),P(r2,y2,-1),P(r2,y2,1),P(r,y,1)][::-1],VER); f([P(r,y,-1),P(r2,y2,-1),P(r2,y2,1),P(r,y,1)],VER); r,y=r2,y2; el-=.42
def tijolo(e,h,vao=4.2,y0=0):
    e.q(0,e.L,y0,y0+h,0,TIJ); e.cx(0,e.L,y0,y0+.7,0,.1,TIJ2); n=max(1,round(e.L/vao))
    for i in range(n+1): t=min(max(e.L*i/n,.3),e.L-.3); e.cx(t-.3,t+.3,y0,y0+h+.1,0,.22,TIJ3)
    for i in range(n):
        t=e.L*(i+.5)/n; w=min(1.7,e.L/n-1.5)
        if w<.7: continue
        a,b=y0+1.5,y0+min(h-1.3,5.2); e.arco(t,a-.1,b+.3,w+.55,.05,TIJ3); e.arco(t,a,b,w,.09,ESC); e.q(t-.04,t+.04,a,b-.1,.12,CIN)
        for y in np.arange(a+.8,b-.5,.8): e.q(t-w/2,t+w/2,y-.03,y+.03,.12,CIN)
        e.cx(t-w/2-.3,t+w/2+.3,a-.25,a-.05,0,.2,TIJ3)
    e.cx(0,e.L,y0+h-.7,y0+h-.45,0,.2,TIJ3); e.cx(0,e.L,y0+h-.2,y0+h+.1,0,.32,TIJ2)
    for t in np.arange(.4,e.L-.2,.75): e.cx(t-.13,t+.13,y0+h-.45,y0+h-.2,0,.24,TIJ2)
def ciane():
    u=np.array([.906,-.423]);v=np.array([.423,.906]); O=np.array([-99.,-60.]); Q=lambda a,b:tuple(O+u*a+v*b)
    # fabrica de tijolo: 8 naves com telhado de telha
    LX,NV,W=80,8,8.4; H=7.4; P=[Q(0,0),Q(LX,0),Q(LX,NV*W),Q(0,NV*W)]
    for e in arestas(P): tijolo(e,H)
    for i in range(NV):
        a,b=i*W,(i+1)*W; m=(a+b)/2; y1=H+3.1
        for (p,q) in ((a,m),(b,m)):
            pa,pb,pc,pd=Q(-.2,p),Q(LX+.2,p),Q(LX+.2,q),Q(-.2,q); g=[(pa[0],H,pa[1]),(pb[0],H,pb[1]),(pc[0],y1,pc[1]),(pd[0],y1,pd[1])]
            k=np.cross(np.subtract(g[1],g[0]),np.subtract(g[2],g[0]))[1]; f(g if k>0 else g[::-1],TEL)
        for t,s in ((0,1),(LX,-1)): # empena com pinaculo
            e=E(Q(t,b),Q(t,a)) if s==1 else E(Q(t,a),Q(t,b))
            if (e.n@u)*(-s)<0: e=E(e.p(e.L,0)[::2],e.p(0,0)[::2])
            f([e.p(e.L,H,.05),e.p(0,H,.05),e.p(e.L/2,y1+.35,.05)],TIJ); f([e.p(0,H,-.3),e.p(e.L,H,-.3),e.p(e.L/2,y1+.35,-.3)],TIJ)
            c=e.p(e.L/2,0,0); z=e.L/2
            q=[(z+1.1*math.sin(x),H+1.5+1.1*math.cos(x)) for x in np.linspace(0,2*math.pi,17)[:-1]]; f([e.p(t_,y,.09) for t_,y in q],TIJ3); q=[(z+.8*math.sin(x),H+1.5+.8*math.cos(x)) for x in np.linspace(0,2*math.pi,17)[:-1]]; f([e.p(t_,y,.12) for t_,y in q],ESC)
            for k_ in range(9): # degraus na borda da empena
                for l in (0,1): t_=(z*k_/9) if l==0 else e.L-z*(k_+1)/9; e.cx(t_,t_+z/9,H+(y1-H)*k_/9-.1,H+(y1-H)*(k_+1)/9+.45,-.32,.16,TIJ3)
            caixa(c[0],c[2],.8,.8,y1,y1+1.5,u,TIJ3); caixa(c[0],c[2],1.1,1.1,y1+1.5,y1+1.75,u,TIJ2)
    e=E(Q(LX,0),Q(0,0)); e=e if e.n@v<0 else E(Q(0,0),Q(LX,0)) # lado do estacionamento: fila de empenas
    for i in range(9):
        a=e.L*i/9; w=e.L/9; f([e.p(a+w-.1,H,.24),e.p(a+.1,H,.24),e.p(a+w/2,H+3.2,.24)],TIJ); f([e.p(a+.1,H,-.2),e.p(a+w-.1,H,-.2),e.p(a+w/2,H+3.2,-.2)],TIJ)
        for k_ in range(8):
            for l in (0,1): t_=a+(w/2*k_/8 if l==0 else w-w/2*(k_+1)/8); e.cx(t_,t_+w/16,H+3.1*k_/8-.1,H+3.1*(k_+1)/8+.35,-.22,.36,TIJ3)
        e.arco(a+w/2,H+.5,H+2,1.1,.3,ESC); q=e.p(a+w/2,0,.05); caixa(q[0],q[2],.8,.8,H+3,H+4.5,u,TIJ3)
    # torre com ameias
    x,z=Q(86,3); s=8.4; T=[tuple(np.array([x,z])+u*a*s/2+v*b*s/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; HT=17
    for e in arestas(T):
        tijolo(e,8.2,4.2); e.q(0,e.L,8.3,HT,0,TIJ)
        for i in range(2): t=e.L*(i+.5)/2; e.arco(t,9.2,13.6,2.3,.05,TIJ3); e.arco(t,9.4,13.2,1.6,.09,ESC); e.cx(t-1.2,t+1.2,8.9,9.2,0,.2,TIJ3)
        e.cx(0,e.L,8.1,8.5,0,.3,TIJ2); e.cx(-.3,e.L+.3,14.6,15,0,.35,TIJ3)
        for t in np.arange(.35,e.L,.9): e.cx(t-.2,t+.2,13.9,14.6,0,.3,TIJ2)
        e.cx(-.35,e.L+.35,15,HT,-.4,.35,TIJ)
        for t in np.arange(.4,e.L,1.75): e.cx(t-.5,t+.5,HT,HT+1.2,-.4,.35,TIJ3)
        for t in (0,e.L): e.cx(t-.45,t+.45,0,HT+.4,-.1,.3,TIJ3)
    laje(ori(T),HT-.6,CHU)
    x,z=Q(58,NV*W+3); tubo(x,z,2.2,2.2,0,3,TIJ2,20); tubo(x,z,1.75,1.05,3,33,TIJ,24); tubo(x,z,1.35,1.35,32.2,33.4,TIJ2,24); tubo(x,z,1.2,1.2,30.6,31,TIJ3,24) # chamine
    # parte nova, branca
    P=[(-24,-1),(-35,-26),(-110,8),(-98,34)]; h=13
    for e in arestas(P): painel(e,h,BRA,(.76,.77,.77)); 
    e=max(arestas(P),key=lambda e:e.n[1]*e.L); vidro(e,e.L*.62,e.L*.86,0,10.5,.4,AZV,AZV2); marquise(e,e.L*.58,e.L*.9,4.3,4.5); topo(P,h,LAJ,1,BRA,7,3)
    # totem branco e entrada do estacionamento
    x,z=Q(30,-15); caixa(x,z,8,6,0,24,u,BRA)
    for y in np.arange(2.4,24,2.4):
        for e in arestas([tuple(np.array([x,z])+u*a*4+v*b*3) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]): e.q(0,e.L,y-.05,y+.05,.03,(.70,.74,.76))
    caixa(*Q(42,-9),30,7,4.1,4.9,u,BRA); caixa(*Q(42,-9),26,5,0,4.1,u,AZV2)
    for i in range(6): palmeira(*Q(4+i*5.2,-8),7.5+(i%3))
    return [P,[Q(0,0),Q(LX,0),Q(LX,NV*W),Q(0,NV*W)]]
def iguatemi():
    P0=[(-113,-120),(-94,-88),(-81,-86),(-65,7),(66,-17),(57,-58),(59,-66),(56,-77),(21,-70),(16,-106),(38,-109),(30,-153),(39,-158),(34,-175),(25,-179),(18,-176),(-34,-169),(-62,-165),(-65,-135),(-104,-130)]
    P1=[(-156,-24),(-86,-36),(-96,-99),(-129,-106),(-154,-108),(-262,-98),(-250,44),(-160,30),(-156,6)]
    P2=[(-54,93),(-88,97),(-95,51),(-139,57),(-134,105),(-123,105),(-130,128),(-123,176),(-77,168),(-80,123),(59,96),(54,64)]
    P3=[(162,-33),(143,-137),(118,-133),(127,-26)]
    for P,h,c in ((P0,14,CRE),(P1,11,BRA),(P2,12,CRE),(P3,8,CRE2)):
        for e in arestas(P): painel(e,h,c); (e.L>50 and doca(e,h,2))
        topo(P,h,LAJ,1.1,c,14,int(h))
    def entrada(e,t,w,h):  # caixa de vidro azul e marquise
        e.cx(t-w/2-9,t+w/2+9,0,h-3,0,2.2,CRE2); vidro(e,t-w/2,t+w/2,0,h,5,AZV,AZV2,1.7,1.7); marquise(e,t-w/2-7,t+w/2+7,4.6,15,CRE,.9); e.cx(t-w/2-7,t+w/2+7,0,.12,0,15,PIS)
        for s in(-1,1):
            for k in range(3): q=e.p(t+s*(w/2+11+k*4),0,9); palmeira(q[0],q[2],6+k)
    a=sorted(arestas(P0),key=lambda e:-e.L)
    e=[x for x in a if x.n[1]>.5][0]; entrada(e,e.L*.55,18,17)
    e=[x for x in a if x.n[1]<-.5][0]; entrada(e,e.L*.5,18,17)
    e=[x for x in sorted(arestas(P2),key=lambda e:-e.L) if x.n[1]>.3][0]; entrada(e,e.L*.5,20,16)
    u=np.array([.985,-.17])
    for x,z,w,l in((-20,-90,46,16),(-10,-45,40,12),(-10,-140,34,14),(-20,87,70,9)): # claraboias
        h=12 if z>0 else 14; caixa(x,z,w,l,h,h+1.6,u,CIN,AZV2)
        for i in range(int(w/3)): q=np.array([x,z])+u*(i*3-w/2+1.5); caixa(q[0],q[1],.18,l,h+1.6,h+1.8,u,BRA)
    return [P0,P1,P2,P3]
def cidade():
    B=[([(-38,59),(-76,19),(-123,40),(-80,85),(-66,71),(-59,78)],15),([(18,42),(0,22),(-59,78),(-39,99)],22),([(-14,5),(-33,1),(-76,19),(-43,54),(-3,16)],14),([(75,-6),(105,-40),(97,-49),(28,9),(40,22)],14.5),([(86,-39),(56,-72),(15,-20),(29,-7)],13),([(-81,-57),(-100,-40),(-56,5),(-38,-14)],22),([(1,-43),(-14,-59),(-40,-36),(-23,-19)],13),([(-12,-66),(14,-50),(25,-74),(-6,-107),(-37,-92)],10),([(39,20),(19,-1),(-2,14),(20,38)],14.5),([(-26,-61),(-45,-76),(-62,-60),(-45,-43)],13.5)]
    for i,(P,h) in enumerate(B):
        for e in arestas(P):
            painel(e,h,BRA,(.74,.75,.75))
            if i in(3,4,5) and e.L>18: # edificio garagem: faixas abertas
                for y in np.arange(3.2,h-1.2,3.2): e.q(1,e.L-1,y,y+1.5,.05,ESC); [e.cx(t-.2,t+.2,y,y+1.5,0,.12,BRA) for t in np.arange(6,e.L-2,6)]
        topo(P,h,LAJ,1.1,BRA,6,i+2)
    e=[x for x in arestas(B[1][0]) if x.L>60 and x.n[1]>0][0]; a,b=e.L*.2,e.L*.74; n=14; vx=[]
    for i in range(n+1): t=a+(b-a)*i/n; vx.append(e.p(t,0,1.2+5.5*math.sin(math.pi*i/n))[::2])
    for i in range(n): # pano de vidro verde curvo
        g=E(vx[i],vx[i+1]); g=g if g.n@e.n>0 else E(vx[i+1],vx[i]); vidro(g,0,g.L,0,19.5,.05,VEV,VEV2,1.5,1.6)
    laje(ori([e.p(a,0,-1)[::2]]+vx+[e.p(b,0,-1)[::2]]),19.5,LAJ); e.cx(a-3,b+7,21.5,23.6,-1,7.6,CRE2); e.cx(a-3,a-1.6,0,23.6,0,7.6,CRE2) # aba e moldura
    e.cx(a+6,b-6,4.4,5.4,5,12.5,BRA); [tubo(*e.p(t,0,11.6)[::2],.22,.22,0,4.4,CIN,10) for t in np.linspace(a+8,b-8,5)]; e.cx(a,b,0,.12,0,14,PIS)
    for i in range(8): palmeira(*e.p(-2+i*e.L/7,0,17)[::2],8+(i%3))
    return [p for p,_ in B]
def sshop():
    P0=[(-31,54),(-28,62),(94,11),(63,-63),(-56,-11),(-37,35),(-42,59)]; P1=[(14,-40),(-5,-72),(-83,-34),(-71,-5)]; P2=[(-69,-6),(-97,6),(-70,70),(-42,58)]
    for P,h in((P0,10.5),(P1,12.5),(P2,13.5)):
        for e in arestas(P): painel(e,h,CIN,(.5,.51,.52),CHU,2.6)
        topo(P,h,LAJ,1,BRA,12,int(h*2))
    e=[x for x in arestas(P0) if x.L>100 and x.n[1]>0][0]
    e.cx(-.5,e.L+.5,6.2,10.9,0,2.6,BRA); e.cx(-.5,e.L+.5,5.9,6.2,0,2.7,CHU); vidro(e,3,e.L-3,.2,5.6,.3,AZV,AZV2,2.2,1.8)
    for t in np.arange(4,e.L,8.5): tubo(*e.p(t,0,2.1)[::2],.25,.25,0,6,BRA,10)
    e.cx(0,e.L,0,.12,0,6,PIS); e.cx(e.L*.44,e.L*.56,0,12.8,2.4,4.4,CHU); vidro(E(e.p(e.L*.45,0,4.4)[::2],e.p(e.L*.55,0,4.4)[::2]),0,e.L*.1,.2,12.2,.1,AZV,AZV2)
    return [P0,P1,P2]
def rodo():
    # plataforma em leque com testeira branca e ponta redonda
    arc=[(-32+9*(1-math.cos(a)),-32-0+0-9*0+(-6)*math.sin(a)) for a in np.linspace(0,math.pi/2,8)]
    P=[(-19,44),(-24,30),(-28,12),(-31,-8),(-33,-26)]+[(-33+7*(1-math.cos(a)),-26-8*math.sin(a)) for a in np.linspace(.2,math.pi/2,7)]+[(10,-41),(21,-38),(24,1),(32,0),(35,40)]
    C=np.mean(P,0); I=[tuple(C+(np.array(p)-C)*.66) for p in P]; H=8.2
    for e in arestas(I): # corpo recuado: azul embaixo, vitrines e guiches
        e.q(0,e.L,0,5.4,0,AMA); e.cx(0,e.L,0,1.1,0,.08,AZU); n=max(1,round(e.L/3.4))
        for i in range(n): t=e.L*(i+.5)/n; e.q(t-1.35,t+1.35,1.3,3.3,.06,ESC if i%3 else AZV2); e.cx(t-1.4,t+1.4,3.4,4.4,0,.12,AZU if i%2 else BRA)
    laje(ori(P),5.4,(.70,.71,.72),False)
    for e in arestas(P):
        e.cx(-.15,e.L+.15,5.4,H,-.5,.12,BRA); e.cx(0,e.L,5.4,5.6,-.5,.2,AZU)
        n=max(1,round(e.L/8))
        for i in range(n): q=e.p(e.L*(i+.5)/n,0,-1.6); tubo(q[0],q[2],.38,.38,0,5.4,AZU,14); tubo(q[0],q[2],.4,.4,0,.9,AMA,14)
    laje(ori(P),H-.5,LAJ)
    W_=[(-19,43),(-24,30),(-28,12),(-31,-8),(-31,-27)]; E_=[(34,39),(31,21),(25,2),(21,-19),(11,-38)] # telhas em leque
    for k in range(1,16):
        t=k/16; R=[tuple(np.array(a)*(1-t)+np.array(b)*t) for a,b in zip(W_,E_)]
        for a,b in zip(R,R[1:]): e=E(b,a); e.cx(.15,e.L-.15,H-.5,H-.12,-.75,.75,BRA if k%2 else (.80,.84,.86))
    laje(ori([tuple(C+(np.array(p)-C)*1.13) for p in P]),.1,PIS)
    for i in range(7): # baias com faixas
        e=E((-20-i*1.6,40-i*11),(-20-i*1.6+.01,40-i*11-.3)); caixa(-27-i*1.6,38-i*10.5,9,.35,.1,.16,(1,.12),AMA)
    return [P]
OCR=(.93,.74,.42);OCR2=(.88,.67,.36);MAR=(.96,.93,.86);MAR2=(.86,.82,.74);GRA=(.60,.42,.36);GRA2=(.50,.34,.29);AZE=(.10,.16,.26);TELC=(.72,.62,.50)
def bx(x0,x1,y0,y1,z0,z1,c,t=None):
    for a,b in(((x1,z1),(x0,z1)),((x0,z1),(x0,z0)),((x0,z0),(x1,z0)),((x1,z0),(x1,z1))): e=E(a,b); e.q(0,e.L,y0,y1,0,c)
    f([(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],t or c); f([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],c)
def torno(x,z,pf,c,n=16): # perfil torneado
    for (r0,y0),(r1,y1) in zip(pf,pf[1:]): 
        A=[2*math.pi*i/n for i in range(n+1)]; P=lambda r,a,y:(x+r*math.sin(a),y,z+r*math.cos(a))
        for a,b in zip(A,A[1:]):
            if r1<.02: f([P(r0,a,y0),P(r0,b,y0),(x,y1,z)],c)
            elif r0<.02: f([(x,y0,z),P(r1,b,y1),P(r1,a,y1)],c)
            else: f([P(r0,a,y0),P(r0,b,y0),P(r1,b,y1),P(r1,a,y1)],c)
def coluna(e,t,y0,y1,w=1.15,d=.55): # pilastra canelada com base e capitel
    e.cx(t-w*.68,t+w*.68,y0,y0+.28,0,d+.26,MAR); e.cx(t-w*.6,t+w*.6,y0+.28,y0+.6,0,d+.14,MAR); h=y1-1.25; m=(.95,.89,.74)
    n=10; A=[math.pi*i/n for i in range(n+1)]
    for a,b in zip(A,A[1:]): f([e.p(t-w/2*math.cos(a)*-1,y0+.6,d*math.sin(a)+.05),e.p(t+w/2*math.cos(b),y0+.6,d*math.sin(b)+.05),e.p(t+w*.45*math.cos(b),h,d*.9*math.sin(b)+.05),e.p(t+w*.45*math.cos(a),h,d*.9*math.sin(a)+.05)],m)
    for i in range(1,n,2): a=A[i]; e.cx(t+w/2*math.cos(a)-.03,t+w/2*math.cos(a)+.03,y0+.9,h-.1,d*math.sin(a),d*math.sin(a)+.07,MAR2)
    for k,(a,b,g) in enumerate(((0,.14,.56),(.14,.5,.55),(.5,.86,.62),(.86,1.05,.72))): e.cx(t-w*g,t+w*g,h+a,h+b,0,d*(.95+g*.5),MAR)
    for q in(-.4,-.13,.13,.4): e.cx(t+q*w-.07,t+q*w+.07,h+.18,h+.55,0,d*1.38,MAR2); e.cx(t+q*w*1.15-.09,t+q*w*1.15+.09,h+.55,h+.82,0,d*1.5,MAR2)
    e.cx(t-w*.78,t+w*.78,h+1.05,y1,0,d*1.5,MAR)
def santo(p,y,h=2.1):
    x,z=p; torno(x,z,[(.34*h/2,y),(.36*h/2,y+.1*h),(.27*h/2,y+.45*h),(.33*h/2,y+.7*h),(.13*h/2,y+.82*h),(.16*h/2,y+.86*h),(.17*h/2,y+.93*h),(.0,y+h)],BRA,10)
def moldura(e,t,y0,y1,w,d=.12,c=MAR,esp=.24): e.arco(t,y0-.05,y1+esp,w+2*esp,d,c)
def nicho(e,t,y0,y1,w=1.5):
    e.arco(t,y0,y1+.35,w+.75,.14,MAR); e.arco(t,y0+.1,y1,w,.17,(.80,.66,.44)); e.cx(t-w*.78,t+w*.78,y0-.35,y0,0,.62,MAR); e.cx(t-w*.62,t+w*.62,y0-.85,y0-.35,0,.42,MAR); e.cx(t-w*.8,t+w*.8,y0-1.05,y0-.85,0,.5,MAR)
    for q in(-.4,-.2,0,.2,.4): e.cx(t+q*w-.07,t+q*w+.07,y0-.8,y0-.4,.42,.5,MAR2)
    e.cx(t-.22,t+.22,y1+.2,y1+.65,0,.32,MAR); q=e.p(t,0,.42); santo((q[0],q[2]),y0+.02,(y1-y0)*.86); e.cx(t-.6,t+.6,y0-2.5,y0-1.95,0,.1,MAR); e.cx(t-.5,t+.5,y0-2.4,y0-2.05,.1,.13,OCR2)
def cornija(e,y,h=1.9,sai=.9,ext=.0):
    a,b=-ext,e.L+ext; e.cx(a,b,y,y+h*.22,0,sai*.28,MAR); e.cx(a,b,y+h*.22,y+h*.5,0,sai*.2,MAR2); e.cx(a,b,y+h*.5,y+h*.6,0,sai*.45,MAR); e.cx(a,b,y+h*.76,y+h*.9,-.1,sai*.9,MAR); e.cx(a,b,y+h*.9,y+h,-.1,sai,MAR)
    n=max(2,round((b-a)/.55))
    for i in range(n): t=a+(b-a)*(i+.5)/n; e.cx(t-.14,t+.14,y+h*.6,y+h*.76,0,sai*.8,MAR)
def quatro(x,z,s): return arestas([(x-s/2,z-s/2),(x+s/2,z-s/2),(x+s/2,z+s/2),(x-s/2,z+s/2)])
def lanterna(x,z,y,r,k=1.): # cupula redonda com colunas e pinaculo
    torno(x,z,[(r*1.18,y),(r*1.18,y+.35*k),(r,y+.35*k),(r,y+.7*k)],MAR,20); torno(x,z,[(r*.62,y+.7*k),(r*.62,y+2.9*k)],OCR,16)
    for i in range(8): a=i*math.pi/4+.39; X,Z=x+r*.86*math.sin(a),z+r*.86*math.cos(a); torno(X,Z,[(.17*k,y+.7*k),(.14*k,y+2.7*k),(.22*k,y+2.75*k),(.22*k,y+2.95*k)],MAR,8)
    for i in range(8):
        a=i*math.pi/4; u=np.array([math.sin(a),math.cos(a)]); v=np.array([u[1],-u[0]]); q=np.array([x,z])+u*(r*.62+.04); w=.26*r
        f([(q[0]+v[0]*-w,y+.95*k,q[1]+v[1]*-w),(q[0]+v[0]*w,y+.95*k,q[1]+v[1]*w),(q[0]+v[0]*w,y+2.2*k,q[1]+v[1]*w),(q[0],y+2.6*k,q[1]),(q[0]-v[0]*w,y+2.2*k,q[1]-v[1]*w)],AZE)
    torno(x,z,[(r*1.12,y+2.95*k),(r*1.22,y+3.15*k),(r*1.22,y+3.35*k),(r*1.0,y+3.4*k),(r*.98,y+3.7*k),(r*.86,y+4.3*k),(r*.62,y+4.85*k),(r*.34,y+5.2*k),(r*.3,y+5.3*k),(r*.3,y+5.9*k),(r*.4,y+6.0*k),(r*.34,y+6.15*k),(r*.12,y+6.6*k),(.07,y+7.6*k),(0,y+7.8*k)],MAR,20)
    for i in range(8): a=i*math.pi/4; torno(x+r*1.05*math.sin(a),z+r*1.05*math.cos(a),[(.13*k,y+3.35*k),(.16*k,y+3.6*k),(.03,y+4.1*k)],MAR,6)
def relogio(e,y,r):
    t=e.L/2; D=lambda R,d,c,n=32:f([e.p(t+R*math.sin(a),y+R*math.cos(a),d) for a in np.linspace(0,2*math.pi,n+1)[:-1]],c)
    D(r*1.2,.12,MAR); D(r*1.06,.2,MAR2); D(r,.24,(.12,.20,.34)); D(r*.62,.26,(.16,.26,.42))
    def barra(a,r0,r1,w,c,d):
        u=np.array([math.sin(a),math.cos(a)]);v=np.array([u[1],-u[0]]); f([e.p(t+p[0],y+p[1],d) for p in(u*r0-v*w,u*r1-v*w,u*r1+v*w,u*r0+v*w)],c)
    for i in range(12): barra(i*math.pi/6,r*.68,r*.94,.09 if i%3 else .15,BRA,.28)
    barra(math.radians(305),-.2,r*.52,.10,BRA,.31); barra(math.radians(60),-.25,r*.8,.07,BRA,.33); D(.16,.35,BRA,10)
def texto3(s,x,y,z,t,c):
    q=bpy.data.curves.new('t','FONT'); q.body=s; q.size=t; q.extrude=.05; q.align_x='CENTER'; q.resolution_u=2; o=bpy.data.objects.new('t',q); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for p in m.polygons: f([(x+m.vertices[i].co.x,y+m.vertices[i].co.y,z+m.vertices[i].co.z) for i in p.vertices],c)
    bpy.data.objects.remove(o)
def catedral():
    W=20.6; L=58; Z1=L/2; ZF=Z1-6.2; hb=3.0; hc=12.9; W2=18.4 # frente em +z
    # escadaria e base de granito
    for i in range(5): bx(-W/2-1.6+i*.0,W/2+1.6,0,.17*(5-i),Z1,Z1+3.4-(4-(4-i))*.42,GRA2 if i%2 else GRA)
    bx(-W/2-.35,W/2+.35,0,hb,ZF-.3,Z1+.12,GRA); bx(-W2/2-.3,W2/2+.3,0,2.6,-L/2,ZF,GRA)
    F4=[E((W/2,Z1),(-W/2,Z1)),E((-W/2,Z1),(-W/2,ZF)),E((W/2,ZF),(W/2,Z1)),E((-W/2,ZF),(W/2,ZF))]
    for e in F4: e.q(0,e.L,hb,hc+2.1,0,OCR); e.cx(-.35,e.L+.35,hb,hb+.3,0,.42,MAR); e.cx(0,e.L,2.6,hb,0,.5,GRA2)
    fr=F4[0]; T=lambda x:W/2-x
    for x in(-9.6,-5.9,-2.75,2.75,5.75,7.25,9.6):
        k=.02*(x>7 and x<9); g=.72 if x in(5.75,7.25) else .85; fr.cx(T(x)-g,T(x)+g,.0,hb-.02,0,.85+k,GRA); fr.cx(T(x)-g-.02,T(x)+g+.02,hb-.35,hb-.01,0,.95+k,GRA2); coluna(fr,T(x),hb+.0,hc,1.0 if x in(5.75,7.25) else 1.2,.6)
    for x in(-7.75,-4.32,4.32,8.3): nicho(fr,T(x),6.4,10.0,1.35 if abs(x)>5 else 1.25)
    for e in F4[1:3]: 
        for t in(.75,e.L-.75): coluna(e,t,hb,hc,1.2,.5); e.cx(t-.85,t+.85,0,hb,0,.7,GRA)
        moldura(e,e.L/2,6,10,1.3); e.arco(e.L/2,6,10,1.3,.16,AZE); e.cx(e.L/2-1.1,e.L/2+1.1,5.5,5.9,0,.5,MAR); e.cx(e.L/2-.6,e.L/2+.6,3.9,4.5,0,.1,MAR)
    # porta com frontaozinho, brasao
    fr.cx(T(0)-1.95,T(0)+1.95,0,7.0,0,.72,MAR); fr.q(T(0)-1.35,T(0)+1.35,.85,6.3,.76,ESC); fr.cx(T(0)-2.3,T(0)+2.3,6.8,7.3,0,1.15,MAR)
    for s in(-1,1): fr.cx(T(s*1.62)-.16,T(s*1.62)+.16,.85,6.5,.72,.9,MAR2)
    f([fr.p(T(2.4),7.3,1.1),fr.p(T(-2.4),7.3,1.1),fr.p(T(0),8.6,1.1)][::-1],MAR2); f([fr.p(T(1.7),7.45,1.14),fr.p(T(-1.7),7.45,1.14),fr.p(T(0),8.35,1.14)][::-1],GRA)
    for s in(-1,1): f([fr.p(T(s*2.45),7.3,0),fr.p(T(s*2.45),7.3,1.15),fr.p(T(0),8.7,1.15),fr.p(T(0),8.7,0)],MAR)
    q=[(0,-1.25),(.8,-.8),(1.45,.1),(1.7,.85),(.9,.8),(.45,1.2),(0,1.05)]; q=q+[(-a,b) for a,b in q[-2:0:-1]]; f([fr.p(T(a),10.2+b,.14) for a,b in q],BRA); f([fr.p(T(a*.68),10.2+b*.68,.2) for a,b in q],MAR2); p=fr.p(T(0),0,.3); santo((p[0],p[2]),9.6,1.2)
    # entablamento e frontao com D.O.M.
    for q_,e in enumerate(F4[:3]): cornija(e,hc-.03*(q_>0),2.3,1.05,.9-.12*(q_>0))
    fr.cx(1.2,fr.L-1.2,hc+.46,hc+1.2,.2,.3,(.93,.88,.76)); texto3('CATEDRAL METROPOLITANA DE SOROCABA',0,hc+.6,Z1+.33,.66,(.20,.14,.11))
    y=hc+2.3; f([(-6.9,y,Z1+1.05),(6.9,y,Z1+1.05),(0,y+3.0,Z1+1.05)],MAR); f([(-5.3,y+.28,Z1+1.09),(5.3,y+.28,Z1+1.09),(0,y+2.55,Z1+1.09)],OCR2)
    for s in(-1,1):
        n=11
        for i in range(n): a,b=i/n,(i+1)/n; g=[(s*6.9*(1-a),y+3.0*a),(s*6.9*(1-b),y+3.0*b)]; f([(g[0][0],g[0][1]+.42,Z1+1.35),(g[1][0],g[1][1]+.42,Z1+1.35),(g[1][0],g[1][1]+.42,Z1-1),(g[0][0],g[0][1]+.42,Z1-1)],MAR); f([(g[0][0],g[0][1]-.05,Z1+1.35),(g[1][0],g[1][1]-.05,Z1+1.35),(g[1][0],g[1][1]+.42,Z1+1.35),(g[0][0],g[0][1]+.42,Z1+1.35)],MAR); m=(g[0][0]+g[1][0])/2; k=(g[0][1]+g[1][1])/2; bx(m-.14,m+.14,k-.42,k-.05,Z1+1.05,Z1+1.27,MAR2)
    texto3('D.O.M.',0,y+.5,Z1+1.13,1.15,(.22,.15,.12))
    # aticos, santos e cruz
    bx(-W/2+.45,W/2-.52,y-.05,y+2.7,ZF+.4,Z1-.5,OCR); at=[E((W/2-.52,Z1-.5),(-W/2+.45,Z1-.5)),E((-W/2+.45,Z1-.5),(-W/2+.45,ZF+.4))]
    for e in at:
        cornija(e,y+2.5,.8,.4,.2); n=round(e.L/2.5)
        for i in range(n): t=e.L*(i+.5)/n; e.cx(t-.75,t+.75,y+.7,y+2.1,0,.1,MAR); e.cx(t-.5,t+.5,y+.95,y+1.85,.1,.14,OCR2)
    for x in(-3.3,3.3): bx(x-.45,x+.45,y+3.3,y+4,Z1-1.6,Z1-.7,MAR); santo((x,Z1-1.15),y+4,2.3)
    bx(-.55,.55,y+3.3,y+4.2,Z1-1.7,Z1-.6,MAR); bx(-.1,.1,y+4.2,y+7,Z1-1.25,Z1-1.05,CHU); bx(-.85,.85,y+5.8,y+6,Z1-1.25,Z1-1.05,CHU)
    # torrinha da esquerda
    bx(-9.9,-5.5,y+2.7,y+4.2,ZF+1.2,ZF+5.6,OCR)
    for e in quatro(-7.7,ZF+3.4,4.4): cornija(e,y+3.9,.8,.4,.3); e.cx(e.L/2-.8,e.L/2+.8,y+2.9,y+3.8,0,.1,MAR); [e.cx(t-.3,t+.3,y+2.7,y+3.9,0,.15,MAR) for t in(.3,e.L-.3)]
    lanterna(-7.7,ZF+3.4,y+4.7,1.75,1.0)
    for a in(-9.6,-5.8):
        for b in(1.5,5.3): torno(a,ZF+b,[(.26,y+4.7),(.32,y+5.1),(.05,y+5.9)],MAR,8)
    # torre do relogio
    X,Z,S=6.95,ZF+2.85,6.0
    def andar(y0,y1,s,k):
        for e in quatro(X,Z,s):
            e.q(0,e.L,y0-.3,y1,0,OCR); e.cx(-.19,.75,y0-.2,y1,.01,.28,MAR); e.cx(e.L-.75,e.L+.19,y0-.2,y1,.01,.28,MAR); cornija(e,y1-.1,1.2,.75,.65); e.cx(-.28,e.L+.28,y0-.15,y0+.45,.01,.4,MAR); m=e.L/2
            if k==0: e.arco(m,y0+1.1,y1-.5,2.9,.1,MAR); e.arco(m,y0+1.2,y1-.8,2.3,.13,OCR2); moldura(e,m,y0+1.5,y0+4.0,.95,.2); e.arco(m,y0+1.5,y0+4.0,.95,.24,ESC); e.cx(m-.9,m+.9,y0+1.15,y0+1.45,0,.45,MAR)
            if k==1:
                e.arco(m,y0+2.4,y1-.3,3.6,.08,MAR); e.arco(m,y0+2.6,y1-.6,3.0,.11,OCR2)
                for d in(-1.1,0,1.1): moldura(e,m+d,y0+1.0,y0+3.3,.68,.16,MAR,.15); e.arco(m+d,y0+1.0,y0+3.3,.68,.2,ESC)
                e.cx(m-1.8,m+1.8,y0+.65,y0+.95,0,.4,MAR)
            if k==2: relogio(e,(y0+y1)/2+.1,1.75)
    andar(y,y+6.2,S,0); andar(y+7.3,y+12.2,5.5,1); andar(y+13.3,y+18.2,5.1,2); laje(ori([(X-3,Z-3),(X+3,Z-3),(X+3,Z+3),(X-3,Z+3)]),y+19.3,MAR)
    for a in(-1,1):
        for b in(-1,1): torno(X+a*2.6,Z+b*2.6,[(.35,y+19.3),(.42,y+19.9),(.22,y+20.2),(.05,y+21.2)],MAR,8)
    lanterna(X,Z,y+19.3,2.05,1.15)
    # nave: parede com janelas em arco, pilastras, telhado e cupula
    H2=13.6
    for s in(-1,1):
        a,b=(s*W2/2,ZF),(s*W2/2,-L/2); e=E(a,b) if s==1 else E(b,a); e=e if e.n[0]*s>0 else E(e.p(e.L,0)[::2],e.p(0,0)[::2]); e.q(0,e.L,2.6,H2,0,OCR); e.cx(0,e.L,2.4,2.8,0,.35,MAR); e.cx(0,e.L,7.6,8.0,0,.3,MAR); cornija(e,H2-.3,1.3,.7,.2); n=9
        for i in range(n+1): t=min(max(e.L*i/n,.5),e.L-.5); e.cx(t-.42,t+.42,2.8,H2-.3,0,.32,MAR); e.cx(t-.5,t+.5,0,2.55,0,.46,GRA2)
        for i in range(n):
            t=e.L*(i+.5)/n
            for d in(-1.15,1.15): moldura(e,t+d,8.8,12.2,1.05,.1,MAR,.2); e.arco(t+d,8.8,12.2,1.05,.14,AZE); e.cx(t+d-.04,t+d+.04,8.8,12,.14,.2,MAR2)
            if i in(2,6): moldura(e,t,2.8,6.6,1.7,.14); e.arco(t,2.8,6.6,1.7,.18,ESC)
            else: e.cx(t-1.5,t+1.5,3.6,6.8,0,.07,MAR); e.cx(t-1.3,t+1.3,3.8,6.6,.07,.1,OCR2)
    fu=E((-W2/2,-L/2),(W2/2,-L/2)); fu=fu if fu.n[1]<0 else E((W2/2,-L/2),(-W2/2,-L/2)); fu.q(0,fu.L,2.6,H2,0,OCR); cornija(fu,H2-.3,1.3,.7,.2); [fu.cx(t-.42,t+.42,2.8,H2-.3,0,.32,MAR) for t in np.linspace(.5,fu.L-.5,5)]
    yr=H2+1; n=46
    for s in(-1,1):
        for i in range(n): z0,z1=-L/2+(ZF+.4+L/2)*i/n,-L/2+(ZF+.4+L/2)*(i+1)/n; g=[(s*W2/2,yr,z1),(s*W2/2,yr,z0+.08),(0,yr+3.1,z0+.08),(0,yr+3.1,z1)]; f(g if s==1 else g[::-1],TELC if i%2 else (.68,.58,.46))
    f([(-W2/2,yr,-L/2),(W2/2,yr,-L/2),(0,yr+3.1,-L/2)][::-1],OCR); bx(-.3,.3,yr+2.9,yr+3.35,-L/2,ZF,MAR2)
    cz=-14.; torno(0,cz,[(5.9,yr),(5.9,yr+4.2)],OCR,8)
    for i in range(8):
        a=(i+.5)*math.pi/4; u=np.array([math.sin(a),math.cos(a)]); v=np.array([u[1],-u[0]]); r=5.9*math.cos(math.pi/8); c=np.array([0,cz])+u*r; e=E(tuple(c+v*2.2),tuple(c-v*2.2)); e=e if e.n@u>0 else E(tuple(c-v*2.2),tuple(c+v*2.2)); moldura(e,e.L/2,yr+1.7,yr+3.6,1.0,.08); e.arco(e.L/2,yr+1.7,yr+3.6,1.0,.12,AZE); e.cx(-.1,.35,yr,yr+4.2,0,.15,MAR); e.cx(e.L-.35,e.L+.1,yr,yr+4.2,0,.15,MAR)
    torno(0,cz,[(6.3,yr+4.2),(6.5,yr+4.5),(6.5,yr+4.8),(5.9,yr+4.9),(5.5,yr+6.2),(4.5,yr+7.6),(3.1,yr+8.6),(1.5,yr+9.1)],TELC,8); torno(0,cz,[(1.5,yr+9.0),(1.5,yr+9.3),(1.1,yr+9.4),(1.1,yr+10.7),(1.4,yr+10.8),(1.2,yr+11.1),(.3,yr+11.9),(0,yr+12)],MAR,12); bx(-.08,.08,yr+11.8,yr+13.6,cz-.08,cz+.08,CHU); bx(-.5,.5,yr+12.8,yr+12.96,cz-.08,cz+.08,CHU)
    # grade amarela do lado
    for i in range(40): z=ZF-1-i*.9; bx(W2/2+3.2,W2/2+3.32,0,1.9,z-.05,z+.05,AMA)
    bx(W2/2+3.2,W2/2+3.3,1.4,1.5,ZF-37,ZF-1,AMA); bx(W2/2+3.2,W2/2+3.3,.4,.5,ZF-37,ZF-1,AMA)
    return []
for nome in NOMES:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; V.clear();F.clear();K.clear(); pl=globals()[nome]()
    me=bpy.data.meshes.new('m'); me.from_pydata([(x,-z,y) for x,y,z in V],[],F); me.update(); ca=me.color_attributes.new('cor','FLOAT_COLOR','CORNER')
    for p,c in zip(me.polygons,K):
        for li in p.loop_indices: ca.data[li].color=(*[v**2. for v in c],1)
    o=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=900,location=(0,0,-.02)); ch=bpy.context.object; ch.data.materials.append(bpy.data.materials.new('ch'))
    M=bpy.data.materials.new('mat'); M.use_nodes=True; o.data.materials.append(M); T=M.node_tree; N=T.nodes; L=T.links
    at=N.new('ShaderNodeVertexColor'); at.layer_name='cor'; g=N.new('ShaderNodeNewGeometry')
    def ruido(e,d,m=None):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=e; n.inputs['Detail'].default_value=d; s=g.outputs['Position']
        if m: mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=m; L.new(s,mp.inputs[0]); s=mp.outputs[0]
        L.new(s,n.inputs['Vector']); return n.outputs[0]
    def fx(s,*v):
        r=N.new('ShaderNodeMapRange')
        for i,x in zip((1,2,3,4),v): r.inputs[i].default_value=x
        L.new(s,r.inputs[0]); return r.outputs[0]
    def mul(a,b): m=N.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type='MULTIPLY'; m.inputs[0].default_value=1; L.new(a,m.inputs[6]); L.new(b,m.inputs[7]); return m.outputs[2]
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=6; ao.samples=max(8,SP)
    c=mul(mul(mul(at.outputs[0],fx(ruido(.35,8),.3,.7,.86,1.08)),fx(ruido(1.3,6,(1.6,1.6,.12)),.35,.7,.86,1.05)),fx(ao.outputs['AO'],0,1,.36,1.06)); em=N.new('ShaderNodeEmission'); L.new(c,em.inputs[0]); L.new(em.outputs[0],N['Material Output'].inputs[0])
    sc.render.engine='CYCLES'; sc.cycles.samples=SP; sc.cycles.use_denoising=False; bpy.ops.preferences.addon_enable(module='cycles'); pr=bpy.context.preferences.addons['cycles'].preferences
    for tp in('OPTIX','CUDA'):
        try:
            pr.compute_device_type=tp; pr.get_devices(); d=[x for x in pr.devices if x.type==tp]
            if d:
                for x in pr.devices: x.use=x.type==tp
                sc.cycles.device='GPU'; print('PLACA',tp,d[0].name); break
        except Exception: pass
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active=o; me.uv_layers.new(name='bk')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0005); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0006,area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
    im=bpy.data.images.new('bk',RES,RES); t=N.new('ShaderNodeTexImage'); t.image=im; N.active=t; bpy.ops.object.bake(type='EMIT',margin=2)
    im.filepath_raw=os.path.join(os.getcwd(),nome+'.png'); im.file_format='PNG'; im.save()
    me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles)*3; li=np.empty(n,np.int32); me.loop_triangles.foreach_get('loops',li); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers['bk'].data.foreach_get('uv',uv)
    P=co.reshape(-1,3)[vi[li]]; P=np.c_[P[:,0],P[:,2],-P[:,1]]; U=uv.reshape(-1,2)[li]
    ES=100. ; b=np.array([n,0,0,0],np.uint32).tobytes()+np.round(P*ES).astype(np.int16).tobytes()+np.round(np.clip(U,0,1)*65535).astype(np.uint16).tobytes()
    json.dump({'e':100,'pl':[[list(map(float,p)) for p in q] for q in pl],'d':base64.b64encode(b).decode()},open(nome+'.json','w')); print('PRONTO',nome,'tri',n//3,P.min(0),P.max(0),flush=True)
