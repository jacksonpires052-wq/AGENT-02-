# capricho nos 200 m em volta de cada lancamento: calcada com guia, faixa de pedestre, poste, carro parado, arvore de rua, muro e os lugares de verdade vistos no satelite.
# Ruas do OpenStreetMap (cidade.json), casas do Google Open Buildings (pred.bin). Grava mapa3d/lanc/<k>/ent.json. uso: python3 entorno200.py [k...]
import json,gzip,math,random,sys,numpy as np
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon
from shapely.ops import unary_union
from shapely import STRtree,constrained_delaunay_triangles as tri,affinity
M='../mapa3d/'; C=M+'cidade/'; D=json.load(open(C+'cidade.json')); LV=[6.2,7.5,9.5,11.5]; R0=200
def abre(a,i):
    o=[];x=z=0
    for q in range(i,len(a),2): x+=a[q]; z+=a[q+1]; o.append((x,z))
    return o
RU=[(LineString(p),r[0]) for r in D['r'] for p in [abre(r,1)] if len(p)>1]; AR=STRtree([r[0] for r in RU])
b=gzip.decompress(open(C+'pred.bin','rb').read()); N=int(np.frombuffer(b,np.uint32,1)[0]); g=np.frombuffer(b,np.uint8,offset=4); o=[]
for r,tp in enumerate((np.int16,np.int16,np.uint16)): e=g[r*2*N:(r*2+1)*N].astype(int)|(g[(r*2+1)*N:(r*2+2)*N].astype(int)<<8); e=np.where(e&1,-((e+1)>>1),e>>1); o.append((np.cumsum(e)&65535).astype(np.uint16).astype(tp))
X,Z=o[0]/2,o[1]/2; W,Lg,ANG,ALT=[g[(6+i)*N:(7+i)*N].astype(float) for i in range(4)]
W,Lg=W/2,Lg/2; GI=ANG*90/255-45                              # larguras em meio metro; giro de -45 a 45 graus
def mundo(j,p): a=math.radians(j['g']); return (j['o'][0]+p[0]*math.cos(a)-p[1]*math.sin(a),j['o'][1]+p[0]*math.sin(a)+p[1]*math.cos(a))
VD,CZ,AR_,BR,AZ,SB,CO=(.30,.43,.17),(.60,.585,.56),(.80,.71,.55),(.90,.90,.87),(.15,.52,.62),(.72,.40,.24),(.76,.735,.69)
# vistos no satelite: gramado, areia, piscina (pontos do mundo em metros)
s_=lambda k,x0,z0,P:[(x0+(x)*k,z0+(y)*k) for x,y in P]
LUG=dict(camp=[('campo',s_(.489,1320,-1020,[(266,15),(376,5),(390,195),(282,207)])),('campo',s_(.489,1320,-1020,[(384,0),(494,0),(500,188),(396,195)])),('areia',s_(.489,1320,-1020,[(350,210),(392,207),(394,250),(354,253)])),('areia',s_(.489,1320,-1020,[(404,200),(446,197),(450,244),(408,248)])),('grama',s_(.489,1320,-1020,[(725,110),(770,75),(840,85),(858,150),(825,210),(750,200),(715,160)]))],
 apoe=[('agua',s_(.357,-2501,1374,[(282,605),(365,552),(376,600),(292,638)])),('agua',s_(.357,-2501,1374,[(292,655),(342,640),(356,680),(306,696)])),('agua',s_(.357,-2501,1374,[(262,545),(282,540),(288,560),(268,566)])),('piso',s_(.357,-2501,1374,[(255,530),(460,535),(415,640),(365,710),(300,705),(255,620)])),('campo',s_(.357,-2501,1374,[(405,750),(560,845),(500,900),(345,900)])),('grama',s_(.357,-2501,1374,[(480,550),(640,620),(600,780),(430,650)]))])
for k in LUG: LUG[k].sort(key=lambda q:q[0]=='agua')
COR=dict(campo=VD,areia=AR_,grama=(.36,.47,.22),agua=AZ,piso=(.66,.61,.53))
EX={'zafira':'zf','creta':'cr'}                                # os dois primeiros ja tem um entorno proprio ate uns 16 m
def faz(k):
    j=D[EX[k]] if k in EX else D['lz'][k]; T=Polygon([mundo(j,p) for p in j['t']]).buffer(0).buffer(16 if k in EX else 0); A=T.buffer(R0 if k!='alte' else 120); rd=random.Random(5); ox,oz=j['o']; casas=[]
    x0,y0,x1,y1=A.bounds
    for i in np.where((X>x0-30)&(X<x1+30)&(Z>y0-30)&(Z<y1+30))[0]: casas.append(affinity.rotate(box(X[i]-W[i]/2,Z[i]-Lg[i]/2,X[i]+W[i]/2,Z[i]+Lg[i]/2),GI[i],origin='center'))
    cs=unary_union(casas) if casas else Polygon(); ru=[(RU[i][0].intersection(A.buffer(30)),RU[i][1]) for i in AR.query(A)]; ru=[(h,c) for g_,c in ru for h in getattr(g_,'geoms',[g_]) if h.geom_type=='LineString' and h.length>4]
    asf=unary_union([h.buffer(LV[c]/2-.15,cap_style=1) for h,c in ru]); fora=unary_union([h.buffer(LV[c]/2+(2.2 if c<2 else 2.8),cap_style=2,join_style=2,mitre_limit=2) for h,c in ru]); mal=[]; 
    def poe(P,cor,tp):
        for q in getattr(P,'geoms',[P]):
            if q.geom_type!='Polygon' or q.area<.4: continue
            q=q.simplify(.05); q=q.segmentize(9)
            for t in tri(q).geoms: c=list(t.exterior.coords)[:3]; mal.append((cor,tp,[round(v*10) for p in c for v in (p[0]-ox,p[1]-oz)]))
    cal=fora.difference(asf).intersection(A).difference(T.buffer(.6)).difference(cs.buffer(.1)); guia=asf.buffer(.28).difference(asf).intersection(A).difference(T.buffer(.6)); poe(cal.difference(guia),CO,1); poe(guia,(.86,.85,.82),2)
    for tp,P in LUG.get(k,[]):
        q=Polygon(P).buffer(0).difference(asf); poe(q,COR[tp],1 if tp!='agua' else 2)
        if tp=='campo':
            c=list(Polygon(P).minimum_rotated_rectangle.buffer(-2.2,join_style=2).exterior.coords)[:4]; L=[LineString(c+c[:1])]; a,b_=(0,1) if math.dist(c[0],c[1])>math.dist(c[1],c[2]) else (1,2); m1=((c[a][0]+c[b_][0])/2,(c[a][1]+c[b_][1])/2); d=(b_+1)%4; e=(a+3)%4; m2=((c[d][0]+c[e][0])/2,(c[d][1]+c[e][1])/2); L.append(LineString([m1,m2])); cc=Point((m1[0]+m2[0])/2,(m1[1]+m2[1])/2); L.append(cc.buffer(7).exterior); [poe(l.buffer(.12),(.93,.94,.9),2) for l in L]
    # faixa de pedestre nas esquinas de avenida
    nos={}
    for h,c in ru:
        for p,q in ((h.coords[0],h.coords[1]),(h.coords[-1],h.coords[-2])): nos.setdefault((round(p[0]),round(p[1])),[]).append((c,p,q))
    zeb=[]
    for n,V in nos.items():
        if len(V)<3 or max(v[0] for v in V)<1 or not A.contains(Point(n)): continue
        lg=max(LV[v[0]] for v in V)
        for c,p,q in V:
            l=math.dist(p,q)
            if l<lg+6: continue
            ux,uy=(q[0]-p[0])/l,(q[1]-p[1])/l; d=lg/2+2.6; w=LV[c]/2-.5; i=-w
            while i<w-.3: cx,cy=p[0]+ux*(d+1.5)-uy*(i+.25),p[1]+uy*(d+1.5)+ux*(i+.25); zeb.append(affinity.rotate(box(cx-1.5,cy-.24,cx+1.5,cy+.24),math.degrees(math.atan2(uy,ux)),origin=(cx,cy))); i+=1.0
    for z in zeb: poe(z,(.90,.90,.87),3)
    I={q:[] for q in ('poste','arl','car0','car1','car2','car3')}; livre=lambda x,y,r:not cs.intersects(Point(x,y).buffer(r)) and not T.buffer(1.5).contains(Point(x,y)); pos=[]
    def linha(h,c,of,d,ini,pr,k_,gir=0,esc=None,r=.6,de=0):
        for i in range(int((h.length-ini)/d)+1):
            u=ini+i*d
            if u>h.length-6 or u<6 or rd.random()>pr: continue
            p,q=h.interpolate(u),h.interpolate(u+1); a=math.atan2(q.y-p.y,q.x-p.x); lado=(1 if i%2 else -1) if de==0 else de; x,y=p.x-math.sin(a)*of*lado,p.y+math.cos(a)*of*lado
            if not A.contains(Point(x,y)) or not livre(x,y,r) or any((x-v)**2+(y-w)**2<16 for v,w in pos) or (k_!='car' and asf.contains(Point(x,y))): continue
            pos.append((x,y)); kk=k_ if k_!='car' else 'car%d'%rd.choice((0,0,1,1,2,3)); I[kk].append([round(x-ox,2),round(y-oz,2),round(a+(-math.pi/2*lado if k_=='poste' else math.pi*rd.choice((0,1)) if k_=='car' else rd.uniform(0,6)),2),round(rd.uniform(*esc),2) if esc else 1])
    for h,c in ru:
        m=LV[c]/2; linha(h,c,m+.55,34,17,1,'poste',r=.3)
        for s in (-1,1):
            linha(h,c,m+1.15,15,9+4*(s>0),.38 if c<2 else .55,'arl',esc=(.5,.85),r=1.6,de=s)
            if c==0: linha(h,c,m-1.05,9.5,12,.24,'car',r=.2,de=s)
    import os; os.makedirs(M+'lanc/'+k,exist_ok=True); json.dump(dict(m=mal_(mal),i={q:v for q,v in I.items() if v}),open(M+'lanc/'+k+'/ent.json','w'),separators=(',',':')); print(k,'casas',len(casas),'ruas',len(ru),'calcada m2',round(cal.area),'tri',len(mal),{q:len(v) for q,v in I.items()},'faixas',len(zeb),os.path.getsize(M+'lanc/'+k+'/ent.json')//1024,'KB')
def mal_(L):
    o={}
    for c,t,p in L: o.setdefault((c,t),[]).extend(p)
    return [[*[round(v,3) for v in c],t,p] for (c,t),p in o.items()]
if __name__=='__main__':
    print('exemplo',X[:3],W[:3],Lg[:3],ANG[:3],ALT[:3])
    for k in sys.argv[1:] or [*D['lz'],*EX]: faz(k)
