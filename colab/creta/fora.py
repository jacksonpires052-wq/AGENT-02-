import math,random,json,sys,numpy as np
from shapely.geometry import Polygon,box,LineString,Point
from shapely.ops import unary_union
from motor import *; from plantas import P
BRF=(.83,.82,.80); BEG=(.60,.575,.535); ESF=(.205,.185,.178); TER=(.655,.435,.365); PES=(.835,.665,.53); GRZ=(.70,.665,.62); GRC=(.62,.60,.59); LOU=(.93,.93,.92); INO=(.72,.72,.73); MDR=(.62,.40,.22); AND=2.86; NA=18; t=.08; HC_=.94
L1=819/115; L2=L1+835/108; L3=L2+860/111; RX=L3+5.76; R2=RX+860/111; R3=R2+835/108; XR=R3+685/97
def rc(h,a,b,d,f): (x0,y0),(x1,y1)=h(a,b),h(d,f); return min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1)
def rets(pol):                                           # poligono reto -> retangulos
    if pol.is_empty: return []
    gs=pol.geoms if hasattr(pol,'geoms') else [pol]; c=[q for g in gs for r in [g.exterior]+list(g.interiors) for q in r.coords]; X=sorted({round(q[0],3) for q in c}); Y=sorted({round(q[1],3) for q in c}); o=[]
    for a,b in zip(X,X[1:]):
        if b-a<.002: continue
        i=None
        for u,v in zip(Y,Y[1:]):
            d=v-u>.002 and pol.contains(Point((a+b)/2,(u+v)/2))
            if d and i is None: i=u
            if d: j=v
            if not d and i is not None and v-u>.002: o.append((a,b,i,j)); i=None
        if i is not None: o.append((a,b,i,j))
    return o
def curva(P_,n=8):                                       # suaviza
    P_=np.array(P_,float); o=[]
    for i in range(len(P_)-1):
        a,b,c_,d=P_[max(0,i-1)],P_[i],P_[i+1],P_[min(len(P_)-1,i+2)]
        for k in range(n): u=k/n; o.append(.5*((2*b)+(-a+c_)*u+(2*a-5*b+4*c_-d)*u*u+(-a+3*b-3*c_+d)*u**3))
    o.append(P_[-1]); return [tuple(q) for q in o]
def muro(c,L,h=2.5,pas=2.9):
    l=LineString([PX(*p) for p in L]); n=max(1,round(l.length/pas))
    for i in range(n):
        a,b=l.interpolate(i/n,True),l.interpolate((i+1)/n,True); g=math.atan2(b.y-a.y,b.x-a.x); w=a.distance(b)
        with em(c,a.x,a.y,0,g): c.cx(.12,w-.12,-.06,.06,0,h-.12,GRZ,LISO,'yYZ'); c.cx(-.13,.13,-.13,.13,0,h,LOU); c.cx(.0,w,-.1,.1,h-.12,h-.02,LOU,LISO,'yYZz')
def jan(c,x0,x1,y,z0,z1,s,n=2,vert=False):
    f=lambda u,o,z:(o,u,z) if vert else (u,o,z); N=np.broadcast_to([s,0.,0] if vert else [0.,s,0],(2,2,3))
    c.ret([[f(x0,y+s*.015,z0),f(x1,y+s*.015,z0)],[f(x0,y+s*.015,z1),f(x1,y+s*.015,z1)]],(.5,.5,.5),ESP,N)
    for i in range(n+1): q=x0+(x1-x0)*i/n; a=(q-.03,q+.03,min(y,y+s*.05),max(y,y+s*.05)); c.cx(*(a if not vert else (a[2],a[3],a[0],a[1])),z0,z1,ESF)
    for z in (z0,z1): a=(x0-.03,x1+.03,min(y,y+s*.05),max(y,y+s*.05)); c.cx(*(a if not vert else (a[2],a[3],a[0],a[1])),z-.03,z+.03,ESF)
def texto(c,s,x,y,z,h,cor,g=0):
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    tp=TextPath((0,0),s,size=1,prop=FontProperties(family='DejaVu Sans',weight='light')); P_=tp.to_polygons(); w=max(q[:,0].max() for q in P_); esc_=h/.73
    from shapely.geometry import Polygon as Pg; from shapely import constrained_delaunay_triangles as cd
    ps=[Pg(q) for q in P_ if len(q)>3]; ps.sort(key=lambda q:-q.area); G=[]
    for q in ps:
        for i,o in enumerate(G):
            if o.contains(q.representative_point()): G[i]=o.difference(q); break
        else: G.append(q.buffer(0))
    with em(c,x,y,z,g):
        for q in G:
            for tri in cd(q).geoms: a=[((u-w/2)*esc_,.0,v*esc_) for u,v in list(tri.exterior.coords)[:3]]; c.ret([[a[0],a[1]],[a[2],a[2]]],cor,LISO,np.broadcast_to([0,1.,0],(2,2,3)))
def carro(cor):
    c=Cena(); n=9; 
    def loft(S,cor,mat,fecha=True):
        L=[]
        for x,w,z0,z1,r in S: a=np.linspace(0,1,4); L.append([(x,-w,z0),(x,-w,z1-r),(x,-w+r,z1),(x,0,z1+.02),(x,w-r,z1),(x,w,z1-r),(x,w,z0)])
        c.ret(L,cor,mat)
    loft([(-2.15,.70,.45,.62,.06),(-2.05,.84,.28,.80,.10),(-1.3,.88,.24,.93,.12),(-.2,.88,.24,.94,.10),(.9,.88,.24,.92,.12),(1.7,.85,.26,.80,.14),(2.08,.74,.36,.62,.1),(2.14,.66,.42,.55,.05)],cor,INOX)
    loft([(-1.72,.70,.86,.90,.02),(-1.0,.66,.88,1.38,.14),(-.1,.66,.9,1.44,.14),(.45,.67,.9,1.36,.14),(1.22,.74,.86,.90,.02)],(.06,.07,.09),ESP); loft([(-1.05,.56,1.36,1.42,.05),(-.1,.57,1.4,1.475,.05),(.5,.55,1.33,1.38,.05)],cor,INOX)
    for x in (-1.35,1.32):
        for s in (-1,1):
            with em(c,x,s*.80,.32): c.ret([[(.32*math.cos(a),q,.32*math.sin(a)) for q in (-.1,.1)] for a in np.linspace(0,6.2832,15)],(.05,.05,.05)); c.ret([[(r*math.cos(a),s*.1,r*math.sin(a)) for r in (0,.2)] for a in np.linspace(0,6.2832,11)],INO,INOX,np.broadcast_to([0,s,0.],(11,2,3))); c.ret([[(r*math.cos(a),s*.1,r*math.sin(a)) for r in (.2,.32)] for a in np.linspace(0,6.2832,15)],(.05,.05,.05),LISO,np.broadcast_to([0,s,0.],(15,2,3)))
    for s in (-1,1): c.cx(2.02,2.1,s*.62-.14,s*.62+.14,.55,.66,(1,1,.95)); c.cx(-2.13,-2.06,s*.66-.13,s*.66+.13,.6,.72,(.7,.08,.06))
    return c
def palmeira(alt=8.5,sem=1):
    c=Cena(); rd=random.Random(sem); T=[(math.sin(i/8*1.2)*.5,0,alt*i/8) for i in range(9)]; c.tubo(T,.17,(.50,.44,.37),LISO,8); tx,_,tz=T[-1]; c.torno(tx,0,[(.18,tz-.5),(.24,tz-.1),(.12,tz+.4)],(.42,.50,.24),LISO,8)
    for i in range(20):
        a=i*2.39996; e=1.15-1.5*(i/20)+rd.uniform(-.1,.1); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); L=rd.uniform(3.0,3.7); la=np.array([-math.sin(a),math.cos(a),0]); pts=[np.array([tx,0,tz+.2])+d*L*u-np.array([0,0,1.])*(1.55*u*u*L*.42) for u in np.linspace(0,1,12)]; k=rd.uniform(.8,1.15)*(.75+.35*(e+.4)/1.6)
        for j in range(1,12):
            f=pts[j]-pts[j-1]; f/=np.linalg.norm(f); w=.95*math.sin(math.pi*min(1,(.1+.86*j/11)))**.7
            for s in (-1,1): o=pts[j]; tip=o+la*s*w+f*w*.55-np.array([0,0,.38*w]); b=f*.10; c.ret([[o-b,o+b],[tip-b*.25,tip+b*.25]],(.27*k,.40*k,.15*k),FOLHA)
        c.tubo(pts[::3]+[pts[-1]],.022,(.45,.50,.25),LISO,4)
    return c
def arvore(alt=6.5,sem=1,arb=False):
    c=Cena(); rd=random.Random(sem); 
    if not arb: c.tubo([(0,0,0),(.08,.04,alt*.25),(0,0,alt*.55)],.13,(.36,.28,.21),LISO,7)
    B=[(0,0,.55*alt if not arb else .5*alt,alt*.38)]+[(rd.uniform(-1,1)*alt*.26,rd.uniform(-1,1)*alt*.26,alt*(rd.uniform(.5,.85) if not arb else .5),alt*rd.uniform(.2,.28)) for _ in range(6)]
    for x,y,z,r in B:
        for _ in range(int(60 if not arb else 34)):
            d=np.array([rd.gauss(0,1) for _ in range(3)]); d/=np.linalg.norm(d); o=np.array([x,y,z])+d*r*rd.uniform(.72,1.05)
            if o[2]<.05: continue
            u=np.cross(d,[rd.uniform(-1,1),rd.uniform(-1,1),1.2]); u/=np.linalg.norm(u); w=np.cross(d,u); s=r*rd.uniform(.20,.34); k=rd.uniform(.75,1.2)*(.55+.45*min(1,max(0,(o[2]/alt-.15)*1.3))); nn=d*.8+np.array([0,0,.5]); c.ret([[o-u*s-w*s*.6,o-u*s*.4+w*s],[o+u*s*.5-w*s,o+u*s+w*s*.7]],(.23*k,.35*k,.13*k),FOLHA,np.broadcast_to(nn/np.linalg.norm(nn),(2,2,3)))
    return c
MOD={'palma':lambda:palmeira(),'arv':lambda:arvore(),'arb':lambda:arvore(1.15,3,True),'car0':lambda:carro((.88,.88,.87)),'car1':lambda:carro((.10,.10,.115)),'car2':lambda:carro((.12,.20,.42)),'car3':lambda:carro((.45,.46,.48))}
def pose(V,x,y,g,s=1): co,si=math.cos(g),math.sin(g); W=V*s; return np.stack([W[:,0]*co-W[:,1]*si+x,W[:,0]*si+W[:,1]*co+y,W[:,2]],1)

TERR=[(976,268),(1181,268),(1735,430),(1727,470),(1712,560),(1700,640),(1693,720),(1692,800),(1700,900),(1712,1000),(1715,1040),(1705,1072),(1684,1097),(1655,1112),(1620,1117),(832,1117),(832,615),(976,615)]
S_=(6230.6/Polygon(TERR).area)**.5; CXp,CYp=1266,740; PX=lambda x,y:((x-CXp)*S_,(y-CYp)*S_)
def tr_un():                                            # funcao de cada final: px da planta -> torre (x ao longo, y do corredor para fora)
    U=[]
    f={'12':('D',lambda x,y:((905-x)/115,(y-94)/115)),'11':('C',lambda x,y:(L1+(x-90)/108,HC_+(818-y)/108)),'10':('B',lambda x,y:(L2+(935-x)/111,HC_+(y-204)/111)),'09':('B',lambda x,y:(RX+(x-75)/111,HC_+(y-204)/111)),'08':('C',lambda x,y:(R2+(925-x)/108,HC_+(818-y)/108)),'07':('A',lambda x,y:(R3+(y-99)/97,(898-x)/97))}
    g={'03':('C',lambda x,y:(L2+(925-x)/108,HC_+(818-y)/108)),'04':('C',lambda x,y:(RX+(x-90)/108,HC_+(818-y)/108)),'01':f['12'],'02':f['11'],'05':f['08'],'06':f['07']}
    for k,(tp,h) in f.items(): U.append((k,tp,h,1))
    for k,(tp,h) in g.items(): U.append((k,tp,(lambda x,y,h=h:(h(x,y)[0],-h(x,y)[1])),-1))
    return U
def torre():
    c=Cena(); v=Vox(); U=tr_un(); H=NA*AND; un=[]; fr=[]
    for f,tp,h,sg in U: un.append((f,tp,h,unary_union([box(*[rc(h,*q[1:])[k] for k in (0,2,1,3)]).buffer(t,join_style=2) for q in P[tp]['pf']])))
    cor=box(3.6,-HC_,XR-3.4,HC_); cx0=L3+1.95; nuc=box(cx0,-7.0,cx0+2.55,-HC_); sh=box(L3-.1,-3.1,cx0,-HC_); meio=box(L3-.2,-HC_,RX+.2,1.45); tot=unary_union([u[3] for u in un]); gem=unary_union([tot,cor,nuc,sh,meio]); esc=unary_union([cor,nuc,sh,meio])
    for r in rets(esc): v.soma(*r,0,H,ESF,FACH)
    for f,tp,h,pol in un:
        for r in rets(pol): v.soma(*r,0,H,BRF,FACH)
    def pinta(x0,x1,y0,y1,z0,z1,cor_): v.soma(x0,x1,y0,y1,z0,z1,cor_,FACH)
    por={u[0]:u for u in un}; lado=lambda f:1 if int(f)>6 else -1
    # empenas: faixa bege com barra terracota por andar
    for k in range(NA):
        z=k*AND; bar=PES if k%3==1 else TER
        for x,s in ((0-t,-1),(XR+t,1)):
            a,b=(x-.02,x+.1) if s<0 else (x-.1,x+.02); pinta(a,b,-6.0,6.0,z+.98,z+AND-.42,BEG); pinta(a-.012 if s<0 else a,b if s<0 else b+.012,-6.0,6.0,z+.10,z+.98,bar)
        for m in (0,1):                                 # fachadas longas: 12/11 e 07/08, e o lado oposto
            X=(lambda x:x) if m==0 else None
            for sg in (1,-1):
                yo=6.36 if m==0 else 6.27
                if m==0: x0,x1=(905-547)/115,L1+(600-90)/108
                else: x0,x1=R2+(925-600)/108,R3+(484-99)/97
                yf=HC_+590/108+t
                a,b=sorted((sg*(yf-.10),sg*(yf+.02))); pinta(x0,x1,a,b,z+.42,z+AND-.32,BEG)
                a,b=sorted((sg*(yf-.10),sg*(yf+.035))); pinta(x0,x1,a,b,z-.30 if k else 0,z+.48,bar)
    # escuros: ao lado das sacadas e embaixo das janelas de suite
    for f,tp,h,pol in un:
        sg=lado(f)
        for q in {'A':[(159,577,159,693)],'B':[(150,703,280,703),(447,812,578,812)],'C':[(652,228,772,228)],'D':[(660,826,795,826)]}[tp]:
            a,b,d,e=rc(h,*q); y=d; dd=sorted((y+sg*(t-.1),y+sg*(t+.03)))
            for k in range(NA): pinta(a,b,*dd,k*AND-(.52 if k else 0),k*AND+1.0,ESF)
        q={'A':(290,99,290,160),'C':(90,228,178,228),'D':(86,826,160,826),'B':(850,812,935,812)}[tp]; a,b,d,e=rc(h,*q); dd=sorted((d+sg*(t-.1),d+sg*(t+.045)))
        for k in range(NA): pinta(a,b,*dd,k*AND+.48,k*AND+AND-.32,ESF)
    # cobertura
    Z=H+1.0
    for r in rets(tot): v.soma(*r,H,Z,BRF,FACH)
    for r in rets(esc): v.soma(*r,H,Z,ESF,FACH)
    for r in rets(gem.buffer(.05,join_style=2)): v.soma(*r,Z-.10,Z,ESF,LISO)
    for r in rets(gem.buffer(-.2,join_style=2)): v.tira(*r,H+.02,Z)
    alto=unary_union([box(5.6,-1.9,XR-5.6,1.9),box(L2+2.2,-6.2,L3-.1,2.0),box(RX+.1,-6.2,R2-2.2,2.0),box(L2+3.6,-1,L3-.1,5.2),box(RX+.1,-1,R2-3.6,5.2),nuc]); 
    for r in rets(alto): v.soma(*r,H,H+3.3,ESF,LISO)
    for r in rets(alto.buffer(-.2,join_style=2)): v.tira(*r,H+3.05,H+3.3)
    v.soma(cx0-.3,cx0+2.85,-7.0,-2.6,H,H+4.4,ESF,LISO)
    # aberturas
    for k in range(NA):
        z=k*AND
        for f,tp,h,pol in un:
            p=P[tp]; sg=lado(f)
            for g in p['g']:
                x0,x1,y0,y1=rc(h,*g); sac=[q for q in p['pf'] if q[0]=='por' and any(abs(q[i]-g[j])<3 and abs(q[i]-g[j+2])<3 for i,j in ((1,0),(2,1),(3,0),(4,1)))][0]; a,b,d,e=rc(h,*sac[1:]); v.tira(a+t,b-t,d+t,e-t,z+.02,z+2.62); y=y0
                u0,u1=x0+.05,x1-.05; v.tira(u0,u1,y-.35,y+.35,z+.48,z+2.52)
                n=max(2,round((u1-u0)/1.1))
                for i in range(n): p0,p1=u0+(u1-u0)*i/n+.03,u0+(u1-u0)*(i+1)/n-.03; c.vidro((p0,y,z+.5),(p1,y,z+.5),(p1,y,z+1.06),(p0,y,z+1.06))
                c.cx(u0,u1,y-.03,y+.03,z+1.06,z+1.11,ESF,INOX)
                for i in range(n+1): q=u0+(u1-u0)*i/n; c.cx(q-.015,q+.015,y-.015,y+.015,z+.48,z+1.06,ESF,INOX,'xXyY')
                for q in 'v':
                    for a_ in p['v']: fr.append(('v',h(*a_[:2]),h(*a_[2:]),k,(a,b,d,e)))
            for q in 'jb':
                for a_ in p.get(q,[]): fr.append((q,h(*a_[:2]),h(*a_[2:]),k,None))
        if k: fr.append(('n',(cx0+.75,-7.0+t),(cx0+1.8,-7.0+t),k,None))
    for q,(ax,ay),(bx,by),k,sac in fr:
        z=k*AND; z0,z1={'j':(1.0,2.2),'b':(1.5,2.15),'v':(.03,2.2),'n':(1.2,2.0)}[q]; hz=abs(ay-by)<.01; x0,x1,y0,y1=min(ax,bx),max(ax,bx),min(ay,by),max(ay,by); mx,my=(x0+x1)/2,(y0+y1)/2; s=1
        for sg in (-1,1):
            pt_=Point(mx+(0 if hz else sg*.3),my+(sg*.3 if hz else 0)); livre=(sac[0]<pt_.x<sac[1] and sac[2]<pt_.y<sac[3]) if q=='v' else not gem.contains(pt_)
            if livre: s=sg
        dp=.05
        if hz: v.tira(x0,x1,y0-(dp if s>0 else .5),y0+(.5 if s>0 else dp),z+z0,z+z1) if q!='v' else v.tira(x0,x1,y0-dp if s>0 else y0-.09,y0+.09 if s>0 else y0+dp,z+z0,z+z1)
        else: v.tira(x0-(dp if s>0 else .5),x0+(.5 if s>0 else dp),y0,y1,z+z0,z+z1)
        L=(x1-x0) if hz else (y1-y0); o=(-dp+.004)*s
        def pl(u0,u1,w0,w1,cor,mat,d=0):
            q_=o+d*s; A=[(u0,w0),(u1,w0),(u1,w1),(u0,w1)]; Pp=[(x0+u,y0+q_,z+w) if hz else (x0+q_,y0+u,z+w) for u,w in A]; c.ret([[Pp[0],Pp[1]],[Pp[3],Pp[2]]],cor,mat,np.broadcast_to([0,s,0.] if hz else [s,0.,0.],(2,2,3)))
        pl(0,L,z0,z1,(.5,.55,.6),ESP); w=.045
        for a,b,d,e in ((0,L,z0,z0+w),(0,L,z1-w,z1),(0,w,z0,z1),(L-w,L,z0,z1))+(((L/2-w/2,L/2+w/2,z0,z1),) if q in 'jv' else ()): pl(a,b,d,e,ESF,LISO,.012)
    # entrada do predio no recuo leste
    v.tira(L3+1.1,RX-1.1,1.3,1.5,.02,2.6); v.soma(L3+.6,RX-.6,1.4,3.6,2.8,3.05,ESF,LISO); c.ret([[(L3+1.1,1.33,.02),(RX-1.1,1.33,.02)],[(L3+1.1,1.33,2.6),(RX-1.1,1.33,2.6)]],(.5,.5,.5),ESP,np.broadcast_to([0,1.,0],(2,2,3)))
    for i in range(4): q=L3+1.1+(RX-L3-2.2)*i/3; c.cx(q-.025,q+.025,1.33,1.38,0,2.6,ESF)
    for x in (L3+.7,RX-.8): c.cx(x,x+.12,3.4,3.52,0,2.8,ESF)
    v.faz(c,maxl=14); return c,un
CURV=TERR[2:15]
VAGAS=[('V',1145,475,1636,521),('V',1098,572,1636,618),('V',1098,626,1636,672),('V',893,626,985,672),('V',1002,723,1283,769),('V',1296,723,1532,769),('V',1002,962,1532,1008),('V',1002,1059,1632,1104),('H',988,282,1034,658),('H',1086,293,1131,505),('H',832,678,879,935),('H',940,735,985,995),('H',1546,735,1592,995),('H',1643,678,1688,1054)]
RUAL=[(560,1168),(832,1168),(1500,1168),(1640,1168)]; RUAN=curva([(1640,1168),(1735,1150),(1800,1060),(1782,960),(1768,830),(1775,700),(1800,560),(1850,400),(1930,230),(2020,60)],8)
TX=(620,60,2020,1330)
PISC=curva([(1444,438),(1443,410),(1452,388),(1472,376),(1492,378),(1512,387),(1535,388),(1556,386),(1570,398),(1575,415),(1575,438)],5)
def chao(arq='chao',W=4096):
    from PIL import Image,ImageDraw,ImageFilter
    k=W/(TX[2]-TX[0]); Hh=int((TX[3]-TX[1])*k); im=Image.new('RGB',(W,Hh),(98,122,64)); d=ImageDraw.Draw(im); q=lambda L:[((x-TX[0])*k,(y-TX[1])*k) for x,y in L]
    R=lambda a,b,c_,e,cor:d.rectangle([*q([(a,b)])[0],*q([(c_,e)])[0]],fill=cor)
    def lin(L,w,cor): d.line(q(L),fill=cor,width=max(1,round(w*k)),joint='curve')
    rd=random.Random(2)
    for _ in range(1500): x,y,r=rd.uniform(TX[0],TX[2]),rd.uniform(TX[1],TX[3]),rd.uniform(4,40); g=rd.randint(-12,12); d.ellipse([*q([(x-r,y-r)])[0],*q([(x+r,y+r*.7)])[0]],fill=(98+g,122+g,64+g//2))
    im=im.filter(ImageFilter.GaussianBlur(7)); d=ImageDraw.Draw(im); AS=(98,91,92); CO=(200,193,182); VG=(188,184,178); AM=(228,196,60); GR=(104,130,62); MD=(150,74,42)
    for L in (RUAL,RUAN): lin(L,92,CO); lin(L,70,(88,84,86))
    for L in (RUAL,RUAN):
        l=LineString(L); [lin([l.interpolate(i*34).coords[0],l.interpolate(i*34+15).coords[0]],1.2,(235,235,230)) for i in range(int(l.length/34))]
    d.polygon(q(TERR),fill=GR); R(1034,268,1086,676,AS); R(1086,521,1690,572,AS); R(879,672,1643,723,AS); R(879,723,940,1010,AS); R(1592,723,1643,1059,AS); R(879,1008,1643,1059,AS); R(834,1000,1000,1117,AS)
    d.rounded_rectangle([*q([(940,723)])[0],*q([(1592,1008)])[0]],radius=16*k,fill=CO); R(1086,505,1145,521,CO); R(1131,456,1145,521,CO); R(1145,456,1650,466,CO); R(1220,362,1428,456,CO); R(1650,448,1664,572,CO); R(1664,515,1690,560,CO)
    for tp,a,b,c_,e in VAGAS:
        R(a,b,c_,e,VG)
        for i in range(int((c_-a)/5.2)): lin([(a+i*5.2,b),(a+i*5.2,e)],.25,(172,168,162))
        for i in range(int((e-b)/5.2)): lin([(a,b+i*5.2),(c_,b+i*5.2)],.25,(172,168,162))
        n=max(1,round(((c_-a) if tp=='V' else (e-b))/24))
        for i in range(n+1):
            if tp=='V': x=a+(c_-a)*i/n; lin([(x,b),(x,e)],1.1,AM)
            else: y=b+(e-b)*i/n; lin([(a,y),(c_,y)],1.1,AM)
    for a,b,c_,e in ((1001,783,1141,796),(1168,783,1236,796),(1298,783,1364,796),(1392,783,1497,796),(1001,927,1141,944),(1157,927,1252,944),(1283,880,1378,944),(1392,927,1497,944),(1237,880,1252,944)): R(a,b,c_,e,(74,98,46))
    R(1252,878,1283,962,(150,146,142)); R(1221,293,1236,352,MD); d.polygon(q([(1424,340),(1454,349),(1454,372),(1440,392),(1440,440),(1580,440),(1580,452),(1424,452)]),fill=MD); R(1424,438,1650,452,MD)
    for i in range(70): lin([(1424+i*3.3,438),(1424+i*3.3,452)],.3,(118,56,32))
    d.polygon(q([(1440,440)]+[(x-(4 if x<1510 else -4),y-4) for x,y in PISC[1:-1]]+[(1579,440)]),fill=(214,206,194)); d.ellipse([*q([(1583,401)])[0],*q([(1635,455)])[0]],fill=(214,206,194))
    R(1640,572,1690,632,CO); d.polygon(q([(832,1083),(999,1083),(999,1134),(832,1134)]),fill=AS); R(960,1083,999,1117,(206,200,190)); R(940,1088,972,1102,GR); R(832,1083,850,1134,CO)
    for i in range(9): R(852+i*9.6,1096,857.5+i*9.6,1115,(232,230,222))
    for x,y in ((1014,1000),(1180,1000),(1206,1000),(1243,1000),(1268,1000),(1306,1000),(1520,1000)): R(x-6,y-6,x+6,y+6,(70,120,180)); d.ellipse([*q([(x-3,y-3)])[0],*q([(x+3,y+3)])[0]],outline=(240,240,240),width=max(1,round(.8*k)))
    d.ellipse([*q([(1330,331)])[0],*q([(1360,361)])[0]],fill=(166,134,84))
    im.filter(ImageFilter.GaussianBlur(.5)).save(arq+'.webp',quality=82,method=5); print('chao',im.size)
def tri(c,L,z,cor,mat):
    from shapely import constrained_delaunay_triangles as cd
    for g in cd(Polygon(L)).geoms: a=[(x,y,z) for x,y in list(g.exterior.coords)[:3]]; c.ret([[a[0],a[1]],[a[2],a[2]]],cor,mat,np.broadcast_to([0,0,1.],(2,2,3)))
def lazer():
    c=Cena(); v=Vox(); X=lambda x:PX(x,0)[0]; Y=lambda y:PX(0,y)[1]
    muro(c,[(1000,1117),(1620,1117)]+CURV[::-1][1:]+[(1181,268),(976,268),(976,615),(832,615),(832,1000)])
    # portaria: cobertura grande, forro e parede de ripas, guarita de vidro
    x0,x1,y0,y1=X(832),X(1000),Y(1003),Y(1083); v.soma(x0,x1,y0,y1,4.5,5.6,(.33,.295,.275),LISO); v.tira(x0+.2,x1-.2,y0+.2,y1-.2,5.45,5.6); v.soma(x0+.25,x1-.25,y0+.25,y1-.25,4.42,4.5,MDR,MOVEL)
    for x in (838,X):
        if x is X: continue
        for y in (1008,1074): v.soma(X(x),X(x)+.45,Y(y),Y(y)+.45,0,4.5,GRC,LISO)
    for x,y in ((893,1074),(893,1008),(994,1074),(994,1008)): v.soma(X(x)-.2,X(x)+.2,Y(y),Y(y)+.45,0,4.5,GRC,LISO)
    v.soma(X(944),X(947),Y(1016),Y(1072),0,4.45,MDR,MOVEL); v.soma(X(947),X(986),Y(1016),Y(1070),0,4.45,GRC,LISO)
    for i in range(34): q=Y(1016)+(Y(1072)-Y(1016))*i/33; c.cx(X(944)-.05,X(944),q-.03,q+.03,.05,4.4,(.50,.31,.17),MOVEL,'xyY')
    jan(c,Y(1052),Y(1066),X(944)-.05,1.1,2.2,-1,2,True); jan(c,Y(1034),Y(1039),X(944)-.05,1.1,2.2,-1,1,True); jan(c,X(950),X(984),Y(1070),.3,4.2,1,2)
    for a,b in ((840,890),(896,942)):
        for z in np.arange(.15,2.7,.17): c.cx(X(a),X(b),Y(1060)-.02,Y(1060)+.02,z,z+.09,(.07,.065,.06),LISO,'yYZz')
        for q in (a,b): c.cx(X(q)-.05,X(q)+.05,Y(1060)-.05,Y(1060)+.05,0,2.75,(.07,.065,.06))
    with em(c,X(957),Y(1097),0): c.cx(-1.3,1.3,-.18,.18,0,1.5,(.80,.71,.60)); texto(c,'VILLA CRETA',0,.19,.55,.26,(.05,.20,.38))
    # clube: bloco oeste e bloco do coworking com 2 andares, piscina coberta com 1
    P1=(.735,.70,.66)
    def bloco(a,b,d,e,h,be=.3): v.soma(X(a),X(b),Y(d),Y(e),0,h,P1,LISO); v.soma(X(a)-be,X(b)+be,Y(d)-be,Y(e)+be,h,h+.14,ESF,LISO); v.soma(X(a),X(b),Y(d),Y(e),h+.14,h+1.0,P1,LISO); v.soma(X(a)-.05,X(b)+.05,Y(d)-.05,Y(e)+.05,h+.92,h+1.0,ESF,LISO); v.tira(X(a)+.2,X(b)-.2,Y(d)+.2,Y(e)-.2,h+.3,h+1.0)
    bloco(1322,1403,382,452,3.3,.25); bloco(1218,1322,382,452,6.5); bloco(1144,1218,294,454,6.5); v.soma(X(1216),X(1250),Y(410),Y(452),6.5,8.6,P1,LISO); v.soma(X(1216)-.06,X(1250)+.06,Y(410)-.06,Y(452)+.06,8.5,8.6,ESF,LISO)
    v.soma(X(1144)-.3,X(1218)+.3,Y(294)-.3,Y(454)+.3,3.2,3.34,ESF,LISO); v.tira(X(1150),X(1219),Y(296),Y(322),.05,2.9)
    for q in np.linspace(1326,1390,5): jan(c,X(q),X(q+12),Y(382),.15,3.0,-1,1); jan(c,X(q),X(q+12),Y(452),.9,3.0,1,1)
    jan(c,Y(388),Y(446),X(1403),.15,3.0,1,4,True)
    for q in (302,338,374,410): jan(c,Y(q),Y(q+22),X(1144),1.0,2.4,-1,2,True); jan(c,Y(q),Y(q+22),X(1144),4.2,5.7,-1,2,True)
    for q in (330,352): jan(c,Y(q),Y(q+16),X(1218),4.2,5.7,1,2,True)
    for q in (1228,1262,1294): jan(c,X(q),X(q+20),Y(382),4.3,5.7,-1,2); jan(c,X(q),X(q+20),Y(452),4.3,5.7,1,2); jan(c,X(q),X(q+20),Y(452),.4,2.6,1,2)
    for q in (1152,1184): jan(c,X(q),X(q+22),Y(454),4.2,5.7,1,2); jan(c,X(q),X(q+22),Y(454),.6,2.5,1,2); jan(c,X(q),X(q+22),Y(294),4.2,5.7,-1,2)
    # mini market
    v.soma(X(1664),X(1690),Y(450),Y(515),.12,3.0,(.13,.125,.13),LISO); jan(c,Y(456),Y(508),X(1664),.5,2.3,-1,3,True)
    for i in range(24): q=Y(450)+(Y(515)-Y(450))*i/23; c.cx(X(1690),X(1690)+.04,q-.03,q+.03,.15,2.95,(.17,.165,.17),LISO,'XyY')
    # car wash e caixa d'agua
    v.soma(X(1688),X(1690),Y(572),Y(632),0,2.5,P1,LISO); v.soma(X(1640),X(1690),Y(630),Y(632),0,2.5,P1,LISO); c.cx(X(1688)-.012,X(1688),Y(574),Y(629),1.35,1.6,(.95,.66,.10),LISO,'x')
    cx_,cy_=PX(868,652); c.cil(cx_,cy_,1.75,0,15.5,(.80,.80,.79),LISO,36); c.torno(cx_,cy_,[(1.80,15.3),(1.80,15.5),(.1,16.0)],(.80,.80,.79),LISO,36)
    for i in range(30): c.cx(cx_+1.78,cx_+1.84,cy_-.22,cy_+.22,.6+i*.5,.63+i*.5,INO,INOX)
    for q in (-.22,.22): c.cx(cx_+1.78,cx_+1.84,cy_+q-.02,cy_+q+.02,.3,15.4,INO,INOX,'xXyY')
    v.faz(c)
    # piscinas
    L=[PX(*q) for q in PISC]; tri(c,L,.05,(.2,.6,.7),AGUA); tri(c,[PX(1609+22*math.cos(a),428+24*math.sin(a)) for a in np.linspace(0,2*math.pi,29)[:-1]],.05,(.2,.6,.7),AGUA)
    for (a,b,cr) in ((1512,408,(.16,.70,.82)),(1524,422,(.95,.50,.14))):
        x,y=PX(a,b); an=np.linspace(0,2*np.pi,19); bb=np.linspace(0,2*np.pi,9); c.ret([[(x+(.42+.16*math.cos(u))*math.cos(w),y+(.42+.16*math.cos(u))*math.sin(w),.14+.16*math.sin(u)) for u in bb] for w in an],cr,LISO)
    for i in range(3):
        with em(c,X(1462),Y(402+i*13),.05,-math.pi/2): c.fofo(-.3,.3,0,1.35,.22,.30,(.16,.15,.15),TEC,.03); c.ret([[(-.3,1.35,.29),(-.3,1.9,.75)],[(.3,1.35,.29),(.3,1.9,.75)]],(.16,.15,.15),TEC)
    # gradil da piscina
    for (a,b),(d,e) in (((1424,340),(1424,454)),((1424,454),(1650,454)),((1650,454),(1650,406))):
        (x0,y0),(x1,y1)=PX(a,b),PX(d,e); w=math.hypot(x1-x0,y1-y0)
        with em(c,x0,y0,0,math.atan2(y1-y0,x1-x0)):
            for z in (.12,1.08): c.cx(0,w,-.02,.02,z,z+.04,ESF,LISO,'yYZ')
            for i in range(int(w/.16)): c.cx(i*.16-.01,i*.16+.01,-.01,.01,.1,1.1,ESF,LISO,'xXyY')
    # playground de madeira
    MP=(.72,.50,.30); VE=(.05,.42,.32)
    with em(c,*PX(1258,340),0,.15):
        for a in (-.9,.9):
            for b in (-.9,.9): c.cx(a-.06,a+.06,b-.06,b+.06,0,2.9,MP,MOVEL)
        c.cx(-1,1,-1,1,1.35,1.47,MP,MOVEL); [c.cx(-1+i*.22,-.9+i*.22,s_*.95-.02,s_*.95+.02,1.47,2.25,MP,MOVEL) for i in range(10) for s_ in (-1,1)]
        c.ret([[(-1.1,-1.2,2.75),(-1.1,0,3.7)],[(1.1,-1.2,2.75),(1.1,0,3.7)]],VE,TEC); c.ret([[(-1.1,1.2,2.75),(-1.1,0,3.7)],[(1.1,1.2,2.75),(1.1,0,3.7)]],VE,TEC)
        s_=np.linspace(0,1,9); c.ret([[(1.0+2.9*u,-.35,1.45*(1-u)**1.2+.1+.07*math.sin(u*9)),(1.0+2.9*u,.35,1.45*(1-u)**1.2+.1+.07*math.sin(u*9))] for u in s_],VE,LISO)
        for sg in (-.35,.35): c.ret([[(1.0+2.9*u,sg,1.45*(1-u)**1.2+.1+.07*math.sin(u*9)),(1.0+2.9*u,sg,1.45*(1-u)**1.2+.28+.07*math.sin(u*9))] for u in s_],VE,LISO)
        for x in (-1.2,-3.6):
            if x<-2: [c.tubo([(x,q,0),(x,0,2.6)],.06,MP,MOVEL) for q in (-.9,.9)]
        c.tubo([(-3.6,0,2.6),(-1,0,2.6)],.06,MP,MOVEL)
        for x in (-1.9,-2.9): c.fofo(x-.25,x+.25,-.1,.1,.5,.56,VE,LISO,.02); [c.tubo([(x+q,0,2.6),(x+q,0,.54)],.012,INO,INOX,4) for q in (-.22,.22)]
    x,y=PX(1345,346); c.cil(x,y,1.15,.28,.36,VE,LISO,24); c.cil(x,y,.05,0,.95,INO,INOX,10); [c.tubo([(x,y,.9),(x+1.05*math.cos(a),y+1.05*math.sin(a),.8),(x+1.05*math.cos(a),y+1.05*math.sin(a),.36)],.02,INO,INOX,5) for a in np.linspace(0,6.28,7)[:-1]]
    with em(c,*PX(1395,346),0,math.pi/2): c.fofo(-1.5,1.5,-.1,.1,.45,.55,MP,MOVEL,.03); c.cx(-.12,.12,-.2,.2,0,.45,MP,MOVEL)
    # bancos, rede e pet place
    def banco(x,y,g):
        with em(c,*PX(x,y),0,g): [c.cx(-.8,.8,-.2+i*.11,-.11+i*.11,.42,.46,MDR,MOVEL) for i in range(4)]; [c.cx(-.8,.8,-.26,-.22,.6+i*.12,.69+i*.12,MDR,MOVEL) for i in range(3)]; [c.cx(q-.03,q+.03,-.24,.22,0,.44,ESF) for q in (-.72,.72)]
    banco(1661,650,math.pi/2); banco(1682,650,-math.pi/2); banco(1711,462,0); banco(1698,528,0)
    for a in ((1690,436),(1712,440)): c.cil(*PX(*a),.08,0,2.2,MDR,MOVEL,12)
    a,b=np.array(PX(1690,436)),np.array(PX(1712,440)); n_=np.array([-(b-a)[1],(b-a)[0]])/np.linalg.norm(b-a); c.ret([[(*(a+(b-a)*u+n_*w*math.sin(math.pi*u)**.6),1.35-.95*math.sin(math.pi*u)+.12*abs(w)) for w in (-.45,0,.45)] for u in np.linspace(0.02,.98,13)],(.72,.62,.52),TEC)
    with em(c,*PX(1706,496),0,1.4): c.ret([[(-1.5,-.3,.03),(-1.5,.3,.03)],[(0,-.3,.75),(0,.3,.75)],[(1.5,-.3,.03),(1.5,.3,.03)]],(.80,.50,.24),MOVEL)
    for i in range(4): c.cil(*PX(1700+i*2,474+i*6),.04,0,1.2,(.85,.50,.20),LISO,8)
    # muretas dos jardins do terreo e postes
    for sg in (1,-1):
        for x0,x1 in ((0,L1+6.3),(R2+1.5,R3+3.9)):
            y=7.55*sg; a=(PXT(x0,y),PXT(x1,y)); c.cx(a[0][0],a[1][0],a[0][1]-.07,a[0][1]+.07,0,1.1,GRC,LISO)
    for q,w,g in [(q,698,0) for q in range(960,1600,130)]+[(q,1034,0) for q in range(1010,1640,130)]+[(q,546,0) for q in range(1160,1640,150)]+[(1060,w,0) for w in range(310,620,110)]+[(910,w,0) for w in (760,880,970)]: x,y=PX(q,w-(20 if g==0 else 0)); c.tubo([(x,y,0),(x,y,5.6),(x+.25,y,6),(x+1.2,y,6.1)],.05,GRC,INOX,6); c.fofo(x+.9,x+1.6,y-.12,y+.12,6.05,6.15,LOU,LISO,.03)
    return c
T1=(PX(1001.5,0)[0]+.05,PX(0,862)[1],0.); PXT=lambda x,y:(x+T1[0],y+T1[1])
POSTES=[(q,678) for q in range(960,1600,130)]+[(q,1014) for q in range(1010,1640,130)]+[(q,526) for q in range(1160,1640,150)]+[(1060,w-20) for w in range(310,620,110)]+[(910,w-20) for w in (760,880,970)]
QT=(1.,.72,.42); BR=(1.,.93,.82)
def luzes():                                             # noite: x,y,z,forca,cor,raio
    L=[]; a=lambda x,y,z,w,c=QT,r=.12: L.append((*PX(x,y),z,w*.42,c,r))
    for q in POSTES: a(q[0]+11,q[1],5.9,2600)
    for x in (760,960,1160,1360,1560): a(x,1150,8.,4200,BR,.2)
    for x,y in ((1790,1000),(1755,820),(1790,560),(1880,330)): a(x,y,8.,4200,BR,.2)
    for x in (850,875,915,935,970,990):
        for y in (1020,1062): a(x,y,4.2,420)
    a(966,1088,.35,160); a(966,1074,2.8,200)
    for x in range(1450,1580,24): a(x,444,.7,130)
    for x,y in ((1465,415),(1500,400),(1540,410),(1565,425),(1609,428)): a(x,y,.5,420,(.35,.85,1.),.2)
    for x in range(1340,1400,20): a(x,376,2.6,260); a(x,458,2.6,200)
    for x in range(1230,1320,28): a(x,376,2.9,260); a(x,460,2.9,200)
    for y in range(310,450,34): a(1137,y,2.9,200)
    a(1228,309,2.6,420); a(1228,340,2.6,300); a(1260,330,3.,300); a(1345,352,3.,300); a(1657,482,2.4,420,BR); a(1664,640,2.,200); a(1700,440,1.8,160)
    for x in (1252,1267,1282): a(x,890,2.6,420); a(x,930,.5,200)
    for x in range(1010,1540,40): a(x,946,.3,150); a(x,779,.3,150)
    for x in (1240,1266,1292): a(x,870,51.48+1.5,500)
    return L
def onde():
    rd=random.Random(5); I={'palma':[],'arv':[],'arb':[],'car0':[],'car1':[],'car2':[],'car3':[]}; p=lambda k,x,y,g=0,s=1: I[k].append([*map(lambda q:round(q,2),PX(x,y)),round(g,2),round(s,2)])
    for x,y,s in ((1497,362,.95),(1583,408,.8),(1636,402,.9),(1470,360,.6),(948,1094,.5)): p('palma',x,y,rd.uniform(0,6),s)
    for x,y in ((1016,1110),(1080,1110),(1130,1110),(1200,1110),(1278,1110),(1360,1110),(1454,1110),(1508,1110),(1562,1110),(1622,1108),(1098,622),(1146,622),(1222,622),(1302,622),(1390,622),(1460,622),(1514,622),(1570,622),(1628,622),(1160,938),(1206,938),(1246,938),(1290,938)): p('arv',x,y,rd.uniform(0,6),rd.uniform(.32,.45))
    for x,y,s in ((1655,1082,1.0),(1695,556,.7),(845,975,.7),(1240,284,.6),(1290,312,.55),(985,650,.5),(1110,660,.3)): p('arv',x,y,rd.uniform(0,6),s)
    for L in ([(1004,1112),(1620,1112)]+[(x-8,y-4) for x,y in CURV[::-1][1:9]],[(1190,276),(1420,342)],[(1460,356),(1700,425)],[(982,276),(982,610)],[(1004,1122),(1630,1122)]):
        l=LineString([PX(*q) for q in L])
        for i in range(int(l.length/1.05)): r=l.interpolate(i*1.05); I['arb'].append([round(r.x,2),round(r.y,2),round(rd.uniform(0,6),2),round(rd.uniform(.6,.85),2)])
    T=Polygon(TERR).buffer(22); A=unary_union([LineString(RUAL).buffer(66),LineString(RUAN).buffer(66)]); n=0
    while n<230:
        x,y=rd.uniform(660,1980),rd.uniform(90,1300); q=Point(x,y)
        if T.contains(q) or A.contains(q) or y>1195 or (x>1760 and rd.random()<.8): continue
        p('arv',x,y,rd.uniform(0,6),rd.uniform(.7,1.35)); n+=1
    for tp,a,b,c_,e in VAGAS:
        n=max(1,round(((c_-a) if tp=='V' else (e-b))/24))
        for i in range(n):
            if rd.random()<.27: x,y,g=((a+(c_-a)*(i+.5)/n,(b+e)/2,math.pi/2*rd.choice((-1,1))) if tp=='V' else ((a+c_)/2,b+(e-b)*(i+.5)/n,rd.choice((0,math.pi)))); p('car%d'%rd.choice((0,0,1,1,2,3)),x,y,g)
    for x,y,g,k in ((1172,1030,0,0),(910,940,math.pi/2,0),(1620,855,math.pi/2,3),(1170,546,0,0),(1300,1152,0,1),(1560,1184,math.pi,0)): p('car%d'%k,x,y,g)
    return I

if __name__=='__main__':
    print('m/px',round(S_,5),'torre',round(XR,2),'altura',NA*AND)
    for n,c in (('torre',torre()[0]),('lazer',lazer())): UV,d=empacota(c,2048); V,N,C,U,I,g=malha(c,UV); print(n,len(c.R),'vert',len(V),'quads',len(I),'px/m %.1f'%d,'vidro',len(c.V),V.min(0).round(2),V.max(0).round(2))
    o=onde(); print({k:len(v) for k,v in o.items()}); chao()
