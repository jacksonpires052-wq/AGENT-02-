# Ecivitas Alteza: bairro planejado, tracado pela implantacao da loteadora encaixada no satelite (pixels da imagem de 1706x960)
import math,numpy as np,random
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from motor import *
import lanc as L
PAR=[((628,700),(363,418)),((742,858),(446,540)),((1110,890),(733,563)),((1150,760),(768,476)),((432,450),(223,233)),((405,650),(203,370)),((270,915),(98,578))]   # implantacao -> satelite (900 px = 2200 m)
def encaixe():
    A=np.array([p[0] for p in PAR],float); B=np.array([(-9200+p[1][0]*2200/900,-2050+p[1][1]*2200/900) for p in PAR]); a=A[:,0]+1j*A[:,1]; b=B[:,0]+1j*B[:,1]; m=((a-a.mean()).conj()*(b-b.mean())).sum()/(abs(a-a.mean())**2).sum(); t=b.mean()-m*a.mean(); return m,t,abs(m*a+t-b)
BORDA=[(440,5),(515,45),(630,58),(645,90),(672,130),(672,200),(655,300),(610,430),(580,583),(1012,628),(940,700),(985,710),(985,750),(1085,800),(1078,934),(750,934),(275,928),(262,905),(410,900),(430,820),(410,720),(362,650),(395,560),(400,440),(380,260),(382,110)]
LAGO=[[(455,25),(480,40),(465,75),(440,115),(425,115),(425,90),(440,50)],[(405,285),(430,282),(435,330),(425,395),(412,390),(405,330)],[(420,450),(445,448),(452,520),(440,600),(415,650),(398,645),(408,570),(420,510)]]
RES=[[(510,60),(630,60),(640,90),(625,140),(600,345),(560,430),(545,490),(482,490),(465,400),(455,330),(450,240),(465,150),(490,70)],[(575,612),(1005,632),(940,697),(870,705),(815,745),(815,800),(825,868),(748,868),(742,800),(700,710),(630,690),(605,770),(600,905),(572,905)]]
COM=[[(486,497),(544,497),(538,650),(486,650)],[(486,656),(536,656),(530,800),(508,800),(482,770)],[(550,612),(574,614),(570,905),(548,905)],[(600,880),(745,880),(745,914),(600,908)],[(622,140),(638,140),(630,235),(605,330),(570,420),(550,490),(536,490),(556,420),(590,345),(612,235)],[(654,140),(672,140),(672,200),(655,300),(610,430),(580,583),(558,585),(568,490),(590,425),(627,330),(648,235)]]
MATA=[[(628,702),(660,702),(705,735),(733,800),(740,852),(608,848),(608,800),(626,780)],[(825,750),(905,715),(980,716),(980,745),(930,770),(940,800),(1060,800),(1082,806),(1074,920),(860,920),(852,885),(828,868),(820,800)]]
AVE=[(645,138),(637,232),(613,332),(576,420),(556,490),(545,602),(540,700),(540,905)]
AV2=[(546,602),(705,620),(870,634),(1003,640)]; AV3=[(268,916),(475,912),(740,925),(1080,931)]
RUA=[[(500,52),(470,100),(464,150),(450,240),(454,330),(466,400),(481,485),(478,620),(478,770),(508,806),(538,806)],[(464,150),(640,142)],[(451,254),(632,246)],[(456,366),(606,353)],[(481,493),(556,489)],[(478,650),(542,650)],[(500,118),(525,85),(634,75),(616,106),(500,118)],[(480,192),(602,181),(607,213),(516,221),(512,189)],[(470,296),(586,287),(582,323),(491,331),(488,294)],[(470,402),(556,393)],[(496,401),(532,452),(560,440)],
 [(580,660),(688,668),(705,622)],[(580,660),(580,770),(598,802),(600,866),(745,866),(748,922)],[(640,690),(688,668),(735,728),(747,790),(746,866)],[(705,640),(775,722),(838,682),(832,662),(715,652)],[(738,782),(804,746),(862,702),(870,636)],[(868,666),(968,668)],[(866,700),(942,696)],[(804,746),(806,796),(770,802),(790,866),(822,868)],[(544,744),(578,744)]]
def casa(t):
    c=Cena(); pa=((.90,.89,.86),(.80,.76,.70),(.66,.60,.54))[t]; te=((.60,.34,.24),(.46,.45,.44),(.82,.81,.79))[t]; L.casinha(c,-3.8,3.8,-6,6,3.,pa,.5,'yX',te,2.5)
    if t: c.cx(-3.8,1.6,-6,2.5,3.2,6.1,pa,LISO,'xXyY'); c.cx(-4.2,2,-6.4,2.9,6.1,6.35,te); c.ret([[(-3,2.56,3.9),(1,2.56,3.9)],[(-3,2.56,5.6),(1,2.56,5.6)]],L.VID,ESP,np.broadcast_to([0,1.,0],(2,2,3)))
    else: c.ret([[(-4.3,-6.5,3.25),(4.3,-6.5,3.25)],[(-4.3,0,5.1),(4.3,0,5.1)]],te,LISO); c.ret([[(-4.3,0,5.1),(4.3,0,5.1)],[(-4.3,6.5,3.25),(4.3,6.5,3.25)]],te,LISO)
    return c
def loja(t):
    c=Cena(); n=(2,4)[t]; w=(13,10)[t]; k=((.52,.49,.46),(.80,.78,.75))[t]; c.cx(-w,w,-8,8,-3,n*3.6,k,LISO,'xXyY'); c.cx(-w-.3,w+.3,-8.3,8.3,n*3.6,n*3.6+.9,(.30,.29,.28))
    for i in range(n):
        for s in (-1,1):
            for j in range(5): a=-w+.6+j*(2*w-.6)/5; b=a+(2*w-.6)/5-.6; y=s*8.05; c.ret([[(a,y,i*3.6+.5),(b,y,i*3.6+.5)],[(a,y,i*3.6+3.0),(b,y,i*3.6+3.0)]],L.VID,ESP,np.broadcast_to([0,s,0.],(2,2,3)))
    return c
def poste():
    c=Cena(); G=(.52,.53,.53); c.tubo([(0,0,-1),(0,0,7.4),(.5,0,8.1),(2.4,0,8.3)],.07,G,INOX,5); c.cx(1.9,2.7,-.14,.14,8.22,8.34,(.30,.30,.31)); c.cx(1.95,2.65,-.11,.11,8.18,8.22,(1.,.95,.80)); return c
L.MOD['kp']=poste
L.MOD.update({'kh%d'%t:(lambda t=t:casa(t)) for t in range(3)}); L.MOD.update({'kl%d'%t:(lambda t=t:loja(t)) for t in range(2)})
def alte():
    m,t,er=encaixe(); e=abs(m); g=math.degrees(math.atan2(m.imag,m.real)); print('encaixe: 1 px =',round(e,3),'m, giro',round(g,2),'erro medio',round(float(er.mean()),1),'m'); c0=(690,470); l=L.Lote(e,c0,g,((c0),((m*complex(*c0)+t).real,(m*complex(*c0)+t).imag)),BORDA); l.n='alte'; q=l.q; rd=l.rd
    l.I.update({k:[] for k in L.MOD}); P=lambda Z,cor:l.pol(Z,cor); l.op.append(('p',l.terr,L.GR))
    for Z in RES: P(Z,(146,152,98))
    for Z in COM: P(Z,(176,138,100))
    lot=[]; eixo=[LineString([q(*p) for p in R]) for R in RUA]
    for Z,pas,com in [(z,10,20) for z in RES]+[(z,18,34) for z in COM]:      # divisa dos lotes
        A=Polygon([q(*p) for p in Z]).buffer(0); x0,y0,x1,y1=A.bounds
        for i in range(int((x1-x0)/pas)):
            s=LineString([(x0+i*pas,y0),(x0+i*pas,y1)]).intersection(A)
            for h in getattr(s,'geoms',[s]):
                if h.length>3: l.op.append(('l',list(h.coords),.45,(206,204,176)))
        for i in range(int((y1-y0)/com)):
            s=LineString([(x0,y0+i*com),(x1,y0+i*com)]).intersection(A)
            for h in getattr(s,'geoms',[s]):
                if h.length>3: l.op.append(('l',list(h.coords),.45,(206,204,176)))
    for Z in MATA: l.mata(Z,15,(1.5,2.3))
    for Z in LAGO:
        A=Polygon([q(*p) for p in Z]).buffer(6).buffer(-3); l.op.append(('p',list(A.buffer(5).exterior.coords),(156,140,96))); l.op.append(('p',list(A.exterior.coords),(38,86,98)))
    for R in RUA: l.via(R,13,(196,190,178)); 
    for R in RUA: l.via(R,8.5)
    for R,w in ((AVE,36),(AV2,24),(AV3,30)): l.via(R,w+5,(200,194,182)); l.via(R,w); l.via(R,w*.22,(92,122,58)); 
    for x,y,r in ((705,620,17),(870,634,17),(546,602,24)):
        p=Point(q(x,y)); l.op.append(('p',list(p.buffer(r+6).exterior.coords),L.AS)); l.op.append(('p',list(p.buffer(r).exterior.coords),(96,128,58)))
    for x,y in ((470,215),(475,90),(500,20)): p=Point(q(x,y)); l.op.append(('p',list(p.buffer(16).exterior.coords),(206,188,160)))
    l.op.append(('l',[q(*p) for p in ((392,278),(448,276))],5,(150,110,76))); l.op.append(('l',[q(*p) for p in ((388,120),(392,200),(396,300),(412,430),(405,540),(378,650),(420,720))],4,(196,120,80)))
    # casas e comercios de exemplo
    viario=unary_union([a.buffer(9) for a in eixo]+[LineString([q(*p) for p in R]).buffer(w/2+5) for R,w in ((AVE,36),(AV2,24),(AV3,30))]); res=unary_union([Polygon([q(*p) for p in Z]).buffer(0) for Z in RES]); pst=[]
    for a in eixo:
        for i in range(int(a.length/10.5)):
            d=(i+.5)*10.5; p,p2=a.interpolate(d),a.interpolate(d+1); ang=math.atan2(p2.y-p.y,p2.x-p.x)
            for s in (-1,1):
                x,y=p.x-math.sin(ang)*s*16,p.y+math.cos(ang)*s*16; k=Point(x,y)
                if rd.random()<.34 and res.contains(k) and not viario.intersects(k.buffer(6)) and all((x-u)**2+(y-w)**2>110 for u,w in pst): pst.append((x,y)); l.I['kh%d'%rd.choice((0,1,1,2))].append([round(x,2),round(y,2),round(ang+(math.pi if s>0 else 0),2),1])
    a=LineString([q(*p) for p in AVE])
    for i in range(int(a.length/46)):
        d=(i+.5)*46; p,p2=a.interpolate(d),a.interpolate(d+1); ang=math.atan2(p2.y-p.y,p2.x-p.x)
        for s in (-1,1):
            x,y=p.x-math.sin(ang)*s*36,p.y+math.cos(ang)*s*36
            if rd.random()<.55 and not viario.intersects(Point(x,y).buffer(8)): l.I['kl%d'%rd.choice((0,0,1))].append([round(x,2),round(y,2),round(ang,2),1])
    def rua(R,of,d,e,k='arl'):
        b=LineString([q(*p) for p in R])
        for i in range(int(b.length/d)):
            p,p2=b.interpolate((i+.5)*d),b.interpolate((i+.5)*d+1); g_=math.atan2(p2.y-p.y,p2.x-p.x)
            for s in ((-1,1) if of else (0,)): l.I[k].append([round(p.x-math.sin(g_)*s*of,2),round(p.y+math.cos(g_)*s*of,2),round(rd.uniform(0,6),2),round(rd.uniform(*e),2)])
    for R in RUA: rua(R,5.6,17,(.55,.8))
    rua(AVE,19.5,13,(.8,1.05)); rua(AVE,0,16,(.9,1.15),'palma'); rua(AV2,13.5,14,(.7,.95)); rua(AV3,16.5,15,(.8,1.1)); rua(AV2,0,18,(.6,.8))
    par=Polygon([q(*p) for p in [(440,8),(495,45),(465,110),(450,240),(458,400),(474,500),(470,640),(425,800),(405,720),(365,650),(398,560),(402,440),(384,260),(386,110)]]).buffer(0).difference(unary_union([Polygon([q(*p) for p in Z]).buffer(8) for Z in LAGO])); x0,y0,x1,y1=par.bounds; n=0
    while n<260:
        x,y=rd.uniform(x0,x1),rd.uniform(y0,y1)
        if par.contains(Point(x,y)): l.I['arl'].append([round(x,2),round(y,2),round(rd.uniform(0,6),2),round(rd.uniform(.8,1.5),2)]); n+=1
    c=Cena(); p=q(540,880)                                       # portico de boas-vindas
    for s in (-1,1):
        for i in range(7): x=p[0]+s*(21+i*.9); y=p[1]-i*3.4; c.cx(x-.25,x+.25,y-1.1,y+1.1,-2,8.5+i*.5,(.46,.40,.35),LISO,'xXyYZ'); l.luz.append((x-s*1.5,y,.6,500,(1.,.78,.5),.15))
    a,b=q(526,850); L.casinha(c,a-9,a+9,b-5,b+5,4.2,(.72,.68,.62),1.2,'yYxX'); a,b=q(470,215); L.play(c,a,b); a,b=q(476,92); L.play(c,a,b)
    for i in range(int(LineString([q(*z) for z in AVE]).length/40)): z=LineString([q(*z) for z in AVE]).interpolate(i*40); l.luz.append((z.x,z.y,11,9000,(1.,.86,.66),.3))
    for R in RUA:
        b=LineString([q(*z) for z in R])
        for i in range(int(b.length/75)): z=b.interpolate((i+.5)*75); l.luz.append((z.x,z.y,8,3800,(1.,.84,.62),.3))
    l.torre=None; l.T=[]; l.laz=c; l.dif=True; l.w=math.ceil(max(max(abs(v) for v in r) for r in l.terr)+8); return l
L.P['alte']=alte
if __name__=='__main__': l=alte(); print({k:len(v) for k,v in l.I.items()},'area',round(Polygon(l.terr).area),'w',l.w,'luzes',len(l.luz),[round(v) for v in l.o])
