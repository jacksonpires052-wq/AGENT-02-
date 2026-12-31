import math,random,json,sys,numpy as np
from shapely.geometry import Polygon,box,LineString,Point
from shapely.ops import unary_union
from motor import *; from plantas import P
S_=.11554; BRF=(.93,.90,.855); ESF=(.235,.225,.225); GRZ=(.44,.42,.42); GRC=(.62,.60,.59); LOU=(.93,.93,.92); INO=(.72,.72,.73); AND=2.86; NA=15; XR=42.9; t=.08
def tr_un():                                            # funcao de cada final: px da planta -> torre
    U=[]
    for f,tp,esp in (('00','A',0),('01','D',0),('02','D',2),('03','D',1),('04','A',1),('05','B',1),('06','C',1),('07','C',2),('08','C',0),('09','B',0)):
        e=P[tp]['esc']
        if tp=='A': g=lambda x,y,e=e:((x-97)/e,(y-73)/e)
        if tp=='D': g=lambda x,y,e=e:(7.17+(1330-y)/e,6.87+(x-2180)/e)
        if tp=='B': g=lambda x,y,e=e:(.13+(y-172)/e,7.66+(2337-x)/e)
        if tp=='C': g=lambda x,y,e=e:(7.17+(1362-y)/e,8.5+(965-x)/e)
        if esp==1: h=lambda x,y,g=g:(XR-g(x,y)[0],g(x,y)[1])
        elif esp==2: h=lambda x,y,g=g:(g(x,y)[0]+12.03,g(x,y)[1])
        else: h=g
        U.append((f,tp,h))
    return U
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
def torre():
    c=Cena(); v=Vox(); U=tr_un(); H=NA*AND; un=[]; fr=[]; vd=[]
    for f,tp,h in U:
        R=[box(*[rc(h,*q[1:])[k] for k in (0,2,1,3)]).buffer(t,join_style=2) for q in P[tp]['pf']]; un.append((f,tp,h,unary_union(R)))
    nuc=box(16.1,1.2,19.3,6.9); cor=box(7,6.8,XR-7,8.6); tot=unary_union([u[3] for u in un]); 
    for a,b,d,e in rets(cor): v.soma(a,b,d,e,0,H,ESF,FACH)
    for a,b,d,e in rets(nuc): v.soma(a,b,d,e,0,H,ESF,FACH)
    for f,tp,h,pol in un:
        for a,b,d,e in rets(pol): v.soma(a,b,d,e,0,H,BRF,FACH)
    # moldura escura em volta das sacadas, do 1o ao 12o, e faixas nos dois ultimos
    zA,zB=AND*1-.25,AND*13-.35
    for m in (0,1):
        X=(lambda x:XR-x) if m else (lambda x:x)
        for x0,x1,y0,y1 in ((2.55,3.2,-.10,1.45),(9.85,10.2,1.0,1.7),(2.6,3.05,13.7,14.08),(9.85,10.2,13.7,14.19)): v.soma(X(x0),X(x1),y0,y1,zA,zB,ESF,LISO)
        for y0,y1 in ((.85,1.45),(13.7,14.08)): v.soma(X(2.55),X(10.2),y0,y1,zB-.75,zB,ESF,LISO); v.soma(X(2.55),X(10.2),y0+(.3 if y0<2 else 0),y1,zA-.0,zA+.35,ESF,LISO)
        fx=unary_union([u[3] for u in un if u[0] in (('00','01','09','08') if not m else ('03','04','05','06'))]).intersection(box(-1,-1,10.3,20) if not m else box(XR-10.3,-1,XR+1,20)).buffer(.05,join_style=2)
        for k in (13,14):
            for a,b,d,e in rets(fx): v.soma(a,b,d,e,k*AND-.62,k*AND+.10,ESF,LISO)
    for x0,x1 in ((21.85,22.2),(23.65,24.0)): v.soma(x0,x1,1.4,1.75,0,H+1.1,ESF,LISO); v.soma(x0,x1,13.8,14.12,0,H+1.1,ESF,LISO)
    # cobertura
    sup=[];ter=[]
    for f,tp,h,pol in un:
        if f in('00','04','01','03'):
            q=P['E2' if tp=='A' else 'F2']; e=q['esc']; g=(lambda x,y,e=e:((x-67)/e,(y-42)/e)) if tp=='A' else (lambda x,y,e=e:(7.17+(1068-y)/e,6.87+(x-2097)/e)); hh=(lambda x,y,g=g:(XR-g(x,y)[0],g(x,y)[1])) if f in('04','03') else g
            esc_=[(473,552,997,925)] if tp=='A' else [(1863,382,2097,862)]
            sup.append(unary_union([box(*[rc(hh,*r[1:])[k] for k in (0,2,1,3)]).buffer(t,join_style=2) for r in q['pf'] if r[0]!='ter']+[box(*[rc(hh,*r)[k] for k in (0,2,1,3)]).buffer(t,join_style=2) for r in esc_]).intersection(tot.buffer(.02,join_style=2)))
            for k in 'jv':
                for a,b,d,f_ in q[k]: fr.append((k,hh(a,b),hh(d,f_),NA,None))
    sup=unary_union(sup); Z=H+1.1
    for a,b,d,e in rets(tot.union(cor).union(nuc)): v.soma(a,b,d,e,H,Z,BRF,FACH)
    for a,b,d,e in rets(tot.union(cor).union(nuc).buffer(.06,join_style=2)): v.soma(a,b,d,e,Z-.22,Z,ESF,LISO)
    for a,b,d,e in rets(tot.union(cor).union(nuc).buffer(-.2,join_style=2)): v.tira(a,b,d,e,H+.02,Z)
    Z2=H+AND
    for a,b,d,e in rets(sup): v.soma(a,b,d,e,H,Z2+.55,BRF,FACH)
    for a,b,d,e in rets(sup.buffer(.06,join_style=2)): v.soma(a,b,d,e,Z2+.33,Z2+.55,ESF,LISO)
    for a,b,d,e in rets(sup.buffer(-.18,join_style=2)): v.tira(a,b,d,e,Z2+.05,Z2+.55)
    v.soma(15.9,19.3,2.0,9.4,H,H+5.2,BRF,FACH); v.soma(15.8,19.4,1.9,9.5,H+4.9,H+5.2,ESF,LISO); v.tira(16.1,19.1,2.2,9.2,H+5.0,H+5.2); v.soma(26.9,28.0,6.0,9.0,H,H+3.4,BRF,FACH); v.soma(26.8,28.1,5.9,9.1,H+3.2,H+3.4,ESF,LISO)
    # sacadas e janelas, andar por andar
    for k in range(NA):
        z=k*AND
        for f,tp,h,pol in un:
            p=P[tp]; g=p['g'][0]; (ax,ay),(bx,by)=h(*g[:2]),h(*g[2:]); sac=[q for q in p['pf'] if q[0]=='por' and any(abs(q[i]-g[j])<3 and abs(q[i]-g[j+2])<3 for i,j in ((1,0),(2,1)))][0]
            x0,x1,y0,y1=rc(h,*sac[1:]); v.tira(x0+t,x1-t,y0+t,y1-t,z+.02,z+2.66); u0,u1=min(ax,bx)+.03,max(ax,bx)-.03; v.tira(u0,u1,ay-.3,ay+.3,z+.10,z+2.55)
            for i in range(3): a,b=u0+(u1-u0)*i/3+.03,u0+(u1-u0)*(i+1)/3-.03; c.vidro((a,ay,z+.12),(b,ay,z+.12),(b,ay,z+1.08),(a,ay,z+1.08))
            c.cx(u0,u1,ay-.03,ay+.03,z+1.08,z+1.13,ESF,INOX)
            for i in range(4): a=u0+(u1-u0)*i/3; c.cx(a-.015,a+.015,ay-.015,ay+.015,z+.1,z+1.08,ESF,INOX,'xXyY')
            for q in 'jbv':
                for a,b,d,e in p.get(q,[]):
                    if tp=='A' and q=='b' and 0: continue
                    fr.append((q,h(a,b),h(d,e),k,(x0,x1,y0,y1) if q=='v' else None))
    tt=tot.union(cor).union(nuc)
    for q,(ax,ay),(bx,by),k,sac in fr:
        z=k*AND+(.04 if k==NA else 0); z0,z1={'j':(1.0,2.2),'b':(1.55,2.15),'v':(.03,2.2)}[q]; hz=abs(ay-by)<.01; x0,x1,y0,y1=min(ax,bx),max(ax,bx),min(ay,by),max(ay,by)
        ref=sup if k==NA else tt; mx,my=(x0+x1)/2,(y0+y1)/2; s=1
        for sg in (-1,1):
            pt_=Point(mx+(0 if hz else sg*.3),my+(sg*.3 if hz else 0))
            livre=(sac and sac[0]<pt_.x<sac[1] and sac[2]<pt_.y<sac[3]) if q=='v' and k<NA else not ref.contains(pt_)
            if livre: s=sg
        if k==NA and q=='j' and ref.contains(Point(mx+(0 if hz else s*.3),my+(s*.3 if hz else 0))): continue
        dp=.07
        if hz: v.tira(x0,x1,y0-(dp if s>0 else 1.2),y0+(1.2 if s>0 else dp),z+z0,z+z1) if q!='v' else v.tira(x0,x1,y0-dp if s>0 else y0-.09,y0+.09 if s>0 else y0+dp,z+z0,z+z1)
        else: v.tira(x0-(dp if s>0 else 1.2),x0+(1.2 if s>0 else dp),y0,y1,z+z0,z+z1) if q!='v' else v.tira(x0-dp if s>0 else x0-.09,x0+.09 if s>0 else x0+dp,y0,y1,z+z0,z+z1)
        L=(x1-x0) if hz else (y1-y0); o=(-dp+.004)*s
        def pl(u0,u1,w0,w1,cor,mat,d=0):
            q_=o+d*s; A=[(u0,w0),(u1,w0),(u1,w1),(u0,w1)]; Pp=[(x0+u,y0+q_,z+w) if hz else (x0+q_,y0+u,z+w) for u,w in A]; c.ret([[Pp[0],Pp[1]],[Pp[3],Pp[2]]],cor,mat,np.broadcast_to([0,s,0.] if hz else [s,0.,0.],(2,2,3)))
        pl(0,L,z0,z1,(.5,.55,.6),ESP); w=.045
        for a,b,d,e in ((0,L,z0,z0+w),(0,L,z1-w,z1),(0,w,z0,z1),(L-w,L,z0,z1))+(((L/2-w/2,L/2+w/2,z0,z1),) if q!='b' else ()): pl(a,b,d,e,ESF,LISO,.012)
        if q=='j': 
            if hz: c.cx(x0-.04,x1+.04,min(y0,y0+s*(t+.05)),max(y0,y0+s*(t+.05)),z+z0-.05,z+z0,GRC,LISO,'xXyYZ')
            else: c.cx(min(x0,x0+s*(t+.05)),max(x0,x0+s*(t+.05)),y0-.04,y1+.04,z+z0-.05,z+z0,GRC,LISO,'xXyYZ')
    # entrada: marquise e porta de vidro no recuo
    v.tira(15.6,18.6,8.4,9.2,.02,2.6); v.soma(14.95,19.1,8.6,14.6,2.75,3.0,ESF,LISO)
    c.cx(15.1,15.25,14.2,14.35,0,2.75,ESF); c.cx(18.8,18.95,14.2,14.35,0,2.75,ESF); c.ret([[(15.6,8.42,.02),(18.6,8.42,.02)],[(15.6,8.42,2.6),(18.6,8.42,2.6)]],(.5,.5,.5),ESP,np.broadcast_to([0,1.,0],(2,2,3)))
    for x in (15.6,17.08,18.56): c.cx(x,x+.05,8.43,8.47,0,2.6,ESF)
    v.faz(c,maxl=14); return c,un
PX=lambda x,y:((x-560)*S_,(y-560)*S_)
import re
def curva(P_,n=8):                                       # suaviza
    P_=np.array(P_,float); o=[]
    for i in range(len(P_)-1):
        a,b,c_,d=P_[max(0,i-1)],P_[i],P_[i+1],P_[min(len(P_)-1,i+2)]
        for k in range(n): u=k/n; o.append(.5*((2*b)+(-a+c_)*u+(2*a-5*b+4*c_-d)*u*u+(-a+3*b-3*c_+d)*u**3))
    o.append(P_[-1]); return [tuple(q) for q in o]
CURVA=curva([(970,800),(968,850),(955,900),(925,950),(880,990),(820,1030),(750,1062)],6)
TERR=[(428,42),(970,68)]+CURVA+[(560,1098),(310,1135),(303,1100),(160,1092),(66,1066),(80,1015)]
AV=curva([(-900,900),(-500,1010),(0,1172),(160,1222),(310,1240),(520,1212),(720,1170),(900,1122),(1300,1030),(1875,900),(2600,730)],10)
CIC=curva([(-900,850),(-500,955),(0,1112),(160,1160),(310,1175),(570,1150),(720,1110),(900,1062),(1300,972),(1875,845),(2600,675)],10)
VAGAS=[('V',475,67,918,107),('V',316,650,700,690),('V',320,832,735,872),('V',312,923,790,965),('V',180,833,242,870),('V',568,560,700,597),('H',430,122,468,185),('H',390,182,428,303),('H',390,320,428,597),('H',429,320,468,597),('H',305,442,345,585),('H',520,162,560,597),('H',704,162,744,585),('H',795,168,833,915),('H',835,168,873,915),('H',926,110,965,830),('H',212,683,252,828),('H',704,650,744,815)]
TX=(-700,-500,1820,1700)                                 # janela da textura do chao em px do book
def chao(arq='chao',W=4096):
    from PIL import Image,ImageDraw,ImageFilter
    k=W/(TX[2]-TX[0]); Hh=int((TX[3]-TX[1])*k); im=Image.new('RGB',(W,Hh),(96,122,62)); d=ImageDraw.Draw(im); q=lambda L:[((x-TX[0])*k,(y-TX[1])*k) for x,y in L]; R=lambda a,b,c_,e,cor:d.rectangle([*q([(a,b)])[0],*q([(c_,e)])[0]],fill=cor)
    def lin(L,w,cor): d.line(q(L),fill=cor,width=max(1,round(w*k)),joint='curve')
    rd=random.Random(2)
    for _ in range(900): x,y,r=rd.uniform(TX[0],TX[2]),rd.uniform(TX[1],TX[3]),rd.uniform(8,60); g=rd.randint(-12,12); d.ellipse([*q([(x-r,y-r)])[0],*q([(x+r,y+r*.7)])[0]],fill=(96+g,122+g,62+g//2))
    im=im.filter(ImageFilter.GaussianBlur(9)); d=ImageDraw.Draw(im)
    AS=(92,92,96); CO=(176,172,166); VG=(150,150,152); AM=(226,200,72)
    baixo=[(x+22,y+150) for x,y in AV]; lin(AV,96,CO); lin(AV,86,AS); lin(baixo,96,CO); lin(baixo,86,AS)
    lin(CIC,30,CO); lin(CIC,20,(70,98,176))
    for L in (AV,baixo):
        l=LineString(L); n=int(l.length/34)
        for i in range(n): a,b=l.interpolate(i*34),l.interpolate(i*34+15); lin([a.coords[0],b.coords[0]],1.3,(235,235,230))
        for o in (-39,39): lin(list(l.offset_curve(o).coords),1.0,(235,235,230))
    d.polygon(q(TERR),fill=AS)
    for G in ([(428,42),(970,68),(970,108),(925,108),(925,62),(475,62),(470,120),(430,120),(388,182),(388,300),(345,318),(345,440),(303,440),(303,585),(265,585),(210,680),(210,830),(178,832),(160,900),(120,915),(80,1015)],[(66,1066),(160,1092),(160,1042),(120,1000),(80,1015)],[(756,975),(796,975),(796,920),(874,920),(874,985)]+[p for p in CURVA if p[1]>985]+[(750,1062),(756,1062)],[(560,1098),(750,1062),(750,1052),(575,1056)],[(966,108),(970,108),(970,830),(966,830)]): d.polygon(q(G),fill=(92,120,58))
    R(305,640,745,882,(120,120,122)); R(505,155,752,600,(120,120,122)); R(310,692,700,828,(186,182,176)); R(562,166,700,556,(186,182,176)); R(787,160,881,922,(110,136,70)); R(305,915,795,968,(110,136,70))
    for tp,a,b,c_,e in VAGAS:
        R(a,b,c_,e,VG); n=max(1,round(((c_-a) if tp=='V' else (e-b))/21.6))
        for i in range(n+1):
            if tp=='V': x=a+(c_-a)*i/n; lin([(x,b),(x,e)],1.0,AM)
            else: y=b+(e-b)*i/n; lin([(a,y),(c_,y)],1.0,AM)
    R(160,1042,303,1225,AS); R(213,1085,252,1165,(110,136,70)); R(158,975,305,1046,(190,186,180)); R(303,968,580,1062,(200,195,188)); d.polygon(q([(306,1060),(572,1060),(572,1096),(310,1132)]),fill=(178,140,108))
    for i in range(0,80): lin([(306,1060+i),(572,1060+i)],.3,(150,114,86))
    d.polygon(q([(304,1132),(572,1098),(572,1093),(304,1127)]),fill=(92,120,58)); R(580,964,755,1056,(214,190,146)); 
    for a in ((596,976,739,1044),): d.rectangle([*q([a[:2]])[0],*q([a[2:]])[0]],outline=(70,96,170),width=max(1,round(.8*k)))
    lin([(667,976),(667,1044)],.6,(70,96,170)); R(877,920,915,985,(168,166,162))
    for cx_,cy_,r,cor in ((800,1015,17,(226,150,70)),(845,995,13,(84,150,190))): d.ellipse([*q([(cx_-r,cy_-r)])[0],*q([(cx_+r,cy_+r)])[0]],fill=cor)
    for i in range(6): R(225+i*5,1048,228+i*5,1072,(230,230,226)) if 0 else None
    im.filter(ImageFilter.GaussianBlur(.5)).save(arq+'.webp',quality=80,method=5); print('chao',im.size)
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
def lazer():
    c=Cena(); v=Vox(); X=lambda x:PX(x,0)[0]; Y=lambda y:PX(0,y)[1]
    # muros
    muro(c,[(303,1136)]+[(560,1099),(750,1063)]+CURVA[::-1][1:]+[(970,68),(428,42)]); muro(c,[(428,42),(80,1015),(66,1066),(158,1093)])
    # portaria
    x0,x1,y0,y1=X(160),X(303),Y(982),Y(1042); v.soma(x0,x1,y0,y1+.6,4.3,5.5,GRZ,LISO); v.soma(x0+.2,x1-.2,y0+.2,y1+.4,5.38,5.5,LOU,LISO); v.tira(x0+.25,x1-.25,y0+.25,y1+.35,5.42,5.5)
    v.soma(X(222),X(246),y0+1.4,y1-1.0,0,4.3,(.80,.74,.66),LISO); v.soma(X(288),X(303),y0+.6,y1,0,4.3,(.80,.74,.66),LISO); v.soma(X(138),X(160),Y(1030),Y(1064),0,3.4,LOU,LISO); v.soma(X(136),X(162),Y(1028),Y(1066),3.2,3.6,GRZ,LISO)
    for y in (y0+1,y1-.6): v.soma(X(163),X(166),y,y+.35,0,4.3,LOU,LISO)
    jan(c,X(226),X(242),y1-1.0,1.1,2.5,1,2); jan(c,y0+2.2,y1-1.8,X(222),1.1,2.5,-1,2,True); jan(c,y0+2.2,y1-1.8,X(246),1.1,2.5,1,2,True)
    for a,b in ((167,221),(247,287)):                    # portoes
        n=int((X(b)-X(a))/.16)
        for i in range(n+1): q=X(a)+(X(b)-X(a))*i/n; c.cx(q-.02,q+.02,y1-.9,y1-.86,.1,2.6,ESF,LISO,'xXyY')
        for z in (.1,1.3,2.6): c.cx(X(a),X(b),y1-.92,y1-.84,z-.04,z+.04,ESF)
    with em(c,X(330),Y(1150),0): c.cx(-1.5,1.5,-.16,.16,0,1.5,LOU); texto(c,'ZAFIRA',0,.17,.62,.36,ESF)
    # clube: 2 andares
    a,b,d,e=X(322),X(500),Y(980),Y(1055); v.soma(a,b,d,e,0,3.4,LOU,LISO); v.soma(a,X(462),d,e,3.4,6.6,LOU,LISO); v.soma(a-.15,X(462)+.15,d-.15,e+.15,6.5,7.6,GRZ,LISO); v.tira(a+.15,X(462)-.15,d+.15,e-.15,6.9,7.6); v.soma(a+.15,X(462)-.15,d+.15,e-.15,6.88,6.9,(.80,.79,.77),LISO); v.soma(X(462),b+.15,d-.15,e+.15,3.2,4.3,GRZ,LISO); v.tira(X(462)+.1,b-.15,d+.15,e-.15,3.6,4.3); v.soma(X(390),X(420),Y(1008),Y(1045),7.0,9.0,GRZ,LISO); v.tira(X(470),X(502),Y(1018),e+.3,0,4.4)
    for q in (332,372,412): jan(c,X(q),X(q+28),e,.1,2.7,1,3); jan(c,X(q),X(q+24),e,4.3,5.7,1,2)
    for q in (335,362,389,416,440): jan(c,X(q),X(q+11),d,4.6,5.5,-1,1); jan(c,X(q),X(q+11),d,1.6,2.5,-1,1)
    for q in (988,1016): jan(c,Y(q),Y(q+18),a,1.0,2.5,-1,2,True); jan(c,Y(q),Y(q+18),a,4.3,5.7,-1,2,True)
    # mini market e quiosque
    v.soma(X(515),X(572),Y(978),Y(1008),0,3.3,LOU,LISO); v.soma(X(514),X(573),Y(977),Y(1053),3.1,4.0,GRZ,LISO); v.tira(X(516),X(571),Y(979),Y(1051),3.5,4.0); v.soma(X(516),X(571),Y(979),Y(1051),3.48,3.5,(.80,.79,.77),LISO); jan(c,X(520),X(566),Y(1008),.1,2.6,1,4)
    for q in (518,566): v.soma(X(q),X(q+3),Y(1047),Y(1050),0,3.1,LOU,LISO)
    v.soma(X(527),X(545),Y(1010),Y(1016),0,.95,(.40,.36,.33),LISO); v.soma(X(550),X(560),Y(1010),Y(1018),0,3.1,(.45,.24,.18),LISO); v.faz(c)
    # piscinas: borda, agua
    for a,b,d,e in ((313,1080,437,1118),(508,1068,563,1096)):
        x0,x1,y0,y1=X(a),X(d),Y(b),Y(e); w=.35
        for q in ((x0-w,x1+w,y0-w,y0),(x0-w,x1+w,y1,y1+w),(x0-w,x0,y0,y1),(x1,x1+w,y0,y1)): c.cx(*q,0,.10,LOU)
        c.quad((x0,y0,.05),(x1,y0,.05),(x1,y1,.05),(x0,y1,.05),(.2,.6,.7),AGUA)
    for i in range(5):                                   # espreguicadeiras
        with em(c,X(452+i*9.5),Y(1112-i*1.0),.02,math.pi): c.fofo(-.3,.3,0,1.35,.26,.34,LOU,TEC,.03); c.ret([[(-.3,1.35,.33),(-.3,1.9,.75)],[(.3,1.35,.33),(.3,1.9,.75)]],LOU,TEC); [c.cx(q-.02,q+.02,w,w+.04,0,.27,LOU) for q in (-.26,.26) for w in (.1,1.2)]
    for q,w in ((468,1080),(486,1092)): c.tubo([(X(q),Y(w),0),(X(q),Y(w),2.5)],.03,LOU); c.torno(X(q),Y(w),[(1.7,2.15),(.9,2.5),(0,2.68)],LOU,TEC,10)
    # pergolado, redario
    for i in range(9): c.cx(X(585)+i*.42,X(585)+i*.42+.09,Y(1066),Y(1092),2.6,2.78,(.10,.10,.10))
    for q in (585,614):
        for w in (1068,1089): c.cx(X(q)-.07,X(q)+.07,Y(w)-.07,Y(w)+.07,0,2.6,(.10,.10,.10))
    for w in (1069,1088): c.cx(X(583),X(617),Y(w)-.06,Y(w)+.06,2.45,2.6,(.10,.10,.10))
    for q in (590,604): c.fofo(X(q),X(q+9),Y(1074),Y(1078),.38,.46,(.55,.38,.24),MOVEL,.02); c.cx(X(q)+.1,X(q)+.2,Y(1075),Y(1077),0,.38,ESF); c.cx(X(q+9)-.2,X(q+9)-.1,Y(1075),Y(1077),0,.38,ESF)
    # beach tennis: rede e alambrado
    c.tubo([(X(667),Y(978),0),(X(667),Y(978),1.9)],.05,(.2,.3,.6)); c.tubo([(X(667),Y(1042),0),(X(667),Y(1042),1.9)],.05,(.2,.3,.6)); c.cx(X(667)-.01,X(667)+.01,Y(978),Y(1042),1.55,1.72,LOU)
    for L in ([(580,964),(755,964)],[(755,964),(755,1056)],[(755,1056),(580,1056)],[(580,1056),(580,964)]):
        (x0,y0),(x1,y1)=[PX(*q) for q in L]; n=6
        for i in range(n+1): c.tubo([(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,0),(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,4)],.03,ESF,INOX,5)
        for z in (2,4): c.tubo([(x0,y0,z),(x1,y1,z)],.025,ESF,INOX,5)
        c.vidro((x0,y0,.05),(x1,y1,.05),(x1,y1,3.95),(x0,y0,3.95),3)
    # playground
    with em(c,X(800),Y(1015),0,.4):
        for a in (-1,1):
            for b in (-1,1): c.cx(a*.8-.06,a*.8+.06,b*.8-.06,b*.8+.06,0,3,(.85,.30,.22))
        c.cx(-.85,.85,-.85,.85,1.25,1.35,(.95,.75,.25)); c.torno(0,0,[(1.35,3.0),(0,4.1)],(.20,.52,.70),LISO,4); c.ret([[(-.35,.85,1.35),(-.35,2.2,.5),(-.35,3.1,.15)],[(.35,.85,1.35),(.35,2.2,.5),(.35,3.1,.15)]],(.95,.75,.25)); [c.cx(-1.6,-.85,-.4,.4,.0+i*.3,.08+i*.3,(.20,.52,.70)) for i in range(1,4)]
    with em(c,X(845),Y(995),0,-.5):
        for a in (-1.4,1.4): c.tubo([(a,-.7,0),(a,0,2.3)],.05,(.20,.52,.70)); c.tubo([(a,.7,0),(a,0,2.3)],.05,(.20,.52,.70))
        c.tubo([(-1.4,0,2.3),(1.4,0,2.3)],.05,(.20,.52,.70)); [c.fofo(a-.25,a+.25,-.1,.1,.5,.55,(.85,.3,.22),LISO,.02) or [c.tubo([(a+q,0,2.3),(a+q,0,.53)],.012,INO,INOX,4) for q in (-.22,.22)] for a in (-.6,.6)]
    muro_=[(797,920),(873,920),(873,978),(797,978),(797,920)]
    for (a,b),(d,e) in zip(muro_,muro_[1:]):
        (x0,y0),(x1,y1)=PX(a,b),PX(d,e); c.tubo([(x0,y0,1.1),(x1,y1,1.1)],.03,ESF,INOX,5); n=int(math.hypot(x1-x0,y1-y0)/.35)
        for i in range(n+1): c.cx(x0+(x1-x0)*i/n-.012,x0+(x1-x0)*i/n+.012,y0+(y1-y0)*i/n-.012,y0+(y1-y0)*i/n+.012,0,1.1,ESF,LISO,'xXyY')
    # postes
    for q,w in [(q,912) for q in range(330,790,75)]+[(783,z) for z in range(200,900,115)]+[(921,z) for z in range(160,840,115)]+[(477,z) for z in range(160,600,140)]: x,y=PX(q,w); c.tubo([(x,y,0),(x,y,5.6),(x+.25,y,6),(x+1.2,y,6.1)],.05,GRZ,INOX,6); c.fofo(x+.9,x+1.6,y-.12,y+.12,6.05,6.15,LOU,LISO,.03)
    return c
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
def onde():                                              # [x,y,giro,escala] de cada copia
    rd=random.Random(5); I={'palma':[],'arv':[],'arb':[],'car0':[],'car1':[],'car2':[],'car3':[]}; p=lambda k,x,y,g=0,s=1: I[k].append([*map(lambda q:round(q,2),PX(x,y)),round(g,2),round(s,2)])
    for x,y in ((25,1080),(70,1100),(118,1112),(330,1148),(375,1150),(425,1143),(480,1137),(540,1128),(600,1112),(655,1102),(712,1090),(770,1075),(828,1050)): p('palma',x,y,rd.uniform(0,6),rd.uniform(.85,1.1))
    for x,y in ((316,1072),(372,1070),(425,1068),(500,1100),(230,1095),(235,1150),(135,960),(455,1045)): p('palma',x,y,rd.uniform(0,6),rd.uniform(.5,.72))
    l=LineString([PX(*q) for q in [(303,1142),(560,1106),(750,1070)]+CURVA[::-1][1:]]); 
    for i in range(0,int(l.length/1.1)): q=l.interpolate(i*1.1); m=l.offset_curve(-1.0 if 0 else 1.0); r=m.interpolate(min(m.length,i*1.1)); I['arb'].append([round(r.x,2),round(r.y,2),round(rd.uniform(0,6),2),round(rd.uniform(.75,1.05),2)])
    for x,y in ((150,860),(172,800),(205,650),(262,560),(300,430),(345,305),(385,170),(425,110),(765,1045),(870,1000),(905,965),(940,905),(950,870),(735,1050),(700,1058),(485,1040),(760,985),(790,990)): p('arv',x,y,rd.uniform(0,6),rd.uniform(.45,.8))
    T=Polygon(TERR).buffer(18); A=unary_union([LineString(AV).buffer(62),LineString([(x+22,y+150) for x,y in AV]).buffer(62),LineString(CIC).buffer(24),box(150,1040,310,1300)]); n=0
    while n<330:
        x,y=rd.uniform(-650,1780),rd.uniform(-450,1650); q=Point(x,y)
        if T.contains(q) or A.contains(q): continue
        d=T.distance(q); 
        if y>900 and x<1100 and d<120 and rd.random()<.85: continue
        p('arv',x,y,rd.uniform(0,6),rd.uniform(.8,1.45)); n+=1
    for tp,a,b,c_,e in VAGAS:
        n=max(1,round(((c_-a) if tp=='V' else (e-b))/21.6))
        for i in range(n):
            if rd.random()<.27: x,y,g=((a+(c_-a)*(i+.5)/n,(b+e)/2,math.pi/2*rd.choice((-1,1))) if tp=='V' else ((a+c_)/2,b+(e-b)*(i+.5)/n,rd.choice((0,math.pi)))); p('car%d'%rd.choice((0,0,1,1,2,3)),x,y,g)
    for L,s,sg in ((AV,.22,0),(AV,.47,0),(AV,.63,0)): l=LineString(L); a,b=l.interpolate(s,True),l.interpolate(s+.004,True); p('car%d'%rd.randint(0,3),a.x,a.y+18,math.atan2(b.y-a.y,b.x-a.x)+math.pi*sg)
    p('car1',192,1120,-math.pi/2); return I
T1=(*PX(316,697),0.); T2=(*PX(567,549),-math.pi/2)
MOD={'palma':lambda:palmeira(),'arv':lambda:arvore(),'arb':lambda:arvore(1.15,3,True),'car0':lambda:carro((.88,.88,.87)),'car1':lambda:carro((.10,.10,.115)),'car2':lambda:carro((.12,.20,.42)),'car3':lambda:carro((.45,.46,.48))}
def pose(V,x,y,g,s=1): co,si=math.cos(g),math.sin(g); W=V*s; return np.stack([W[:,0]*co-W[:,1]*si+x,W[:,0]*si+W[:,1]*co+y,W[:,2]],1)
if __name__=='__main__':
    for n,c in (('torre',torre()[0]),('lazer',lazer())): UV,d=empacota(c,2048); V,N,C,U,I,g=malha(c,UV); print(n,len(c.R),'vert',len(V),'quads',len(I),'px/m %.1f'%d,'vidro',len(c.V),V.min(0),V.max(0))
    for k,f in MOD.items(): print(k,sum((r[0].shape[0]-1)*(r[0].shape[1]-1) for r in f().R),len(onde()[k]))
