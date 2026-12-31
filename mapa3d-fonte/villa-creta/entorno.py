# entorno do Villa Creta no mapa: calcada, entrada, verde, talude. Tracado do OSM + implantacao do book
import json,math,base64,random,numpy as np,sys
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import points,distance,contains
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,'/home/claude/creta'); import fora
O=(-3992.8,3876.5); GI=-83.41; b=math.radians(GI); ri=(math.cos(b),math.sin(b)); up=(math.sin(b),-math.cos(b)); px=fora.PX
L=lambda x,z:((x-O[0])*ri[0]+(z-O[1])*ri[1],-((x-O[0])*up[0]+(z-O[1])*up[1])); W=lambda x,y:(O[0]+x*ri[0]-y*up[0],O[1]+x*ri[1]-y*up[1])
T=Polygon([px(*p) for p in fora.TERR]).buffer(0); rl=lambda P:LineString([L(*p) for p in P]); KX=111320*math.cos(math.radians(23.4925))*1.0012; KY=110750
R={e['id']:rl([((p['lon']+47.445)*KX,-(p['lat']+23.4925)*KY) for p in e['geometry']]) for e in json.load(open('/home/claude/s3d/ruas.e.json')) if e['id'] in (693385831,754066098)}
af,br=R[693385831],R[754066098]; gate=Point(px(915,1083)); print('divisa ate o eixo da Affonso',round(min(af.distance(Point(px(x,1117))) for x in (840,1200,1600)),1),round(max(af.distance(Point(px(x,1117))) for x in (840,1200,1600)),1),'ate a Braion',round(T.distance(br),1),'portaria ate o eixo',round(af.distance(gate),1))
MV=3.9; via=unary_union([af.buffer(MV,cap_style=2),br.buffer(MV,cap_style=2)])
# area mexida: ate o asfalto dos dois lados da esquina e um respiro nos fundos
lados=T.buffer(9); frente=T.buffer(16).intersection(unary_union([af.buffer(16),br.buffer(16)])); Q=unary_union([lados,frente]).difference(via); Q=max(Q.geoms,key=lambda g:g.intersection(T).area) if hasattr(Q,'geoms') else Q; Q=Q.buffer(-1).buffer(1)
leste=[g for g in [Q]]; esq=unary_union([af.buffer(.1),br.buffer(.1)])
x0,y0,x1,y1=[math.floor(Q.bounds[0])-3,math.floor(Q.bounds[1])-3,math.ceil(Q.bounds[2])+3,math.ceil(Q.bounds[3])+3]; S=1.5; nx,nz=int((x1-x0)/S)+1,int((y1-y0)/S)+1
rot=lambda P:Polygon([px(*p) for p in P]); entr=rot([(850,1080),(958,1080),(958,1120),(975,1190),(836,1190),(850,1120)])
G=points(*[a.astype(float) for a in np.meshgrid(x0+np.arange(nx)*S,y0+np.arange(nz)*S)]); d=distance(G,T); e=np.where(contains(Q,G),distance(G,Q.boundary),0); u=np.clip(e/(d+e+1e-6),0,1); w=u*u*(3-2*u); w[d<=.01]=1
RX=2048; q=RX/max(x1-x0,y1-y0); im=Image.new('RGB',(RX,RX),(100,116,64)); D=ImageDraw.Draw(im); pt=lambda c:[((x-x0)*q,(y-y0)*q) for x,y in c]; rd=random.Random(4)
for _ in range(2600): x,y,r=rd.uniform(x0,x1),rd.uniform(y0,y1),rd.uniform(.5,3.5); g=rd.randint(-13,13); D.ellipse([*pt([(x-r,y-r*.7)])[0],*pt([(x+r,y+r*.7)])[0]],fill=(100+g+rd.randint(-3,6),116+g,64+g//2))
im=im.filter(ImageFilter.GaussianBlur(3)); D=ImageDraw.Draw(im)
def pol(g,cor):
    for h in (g.geoms if hasattr(g,'geoms') else [g]):
        if h.geom_type=='Polygon' and h.area>.05: D.polygon(pt(h.exterior.coords),fill=cor)
GUIA=(192,188,180); CAL=(182,176,166); ASF=(86,84,88)
ladoT=T.buffer(12); pas=via.buffer(3.1).difference(via).intersection(ladoT); pol(via.buffer(.35).intersection(ladoT),GUIA); pol(pas.difference(via.buffer(.3)),CAL)
for l in (af,br):
    for s in np.arange(0,l.length,1.6):
        a,c=l.interpolate(s),l.interpolate(s+.2); n=np.array([-(c.y-a.y),c.x-a.x]); n/=np.linalg.norm(n)+1e-9
        for k in (1,-1):
            p0,p1=(a.x+n[0]*k*(MV+.3),a.y+n[1]*k*(MV+.3)),(a.x+n[0]*k*(MV+3.1),a.y+n[1]*k*(MV+3.1)); m=Point((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)
            if ladoT.contains(m) and not T.contains(m) and not entr.contains(m): D.line(pt([p0,p1]),fill=(160,154,146),width=1)
pol(entr.buffer(.3),GUIA); pol(entr,ASF)
for i in range(9): pol(rot([(852+i*11,1121),(858+i*11,1121),(858+i*11,1140),(852+i*11,1140)]).intersection(entr),(236,236,230))
al=Image.new('L',(RX,RX),0); DA=ImageDraw.Draw(al); g=Q.buffer(-.6); [DA.polygon(pt(h.exterior.coords),fill=255) for h in (g.geoms if hasattr(g,'geoms') else [g])]; al=al.filter(ImageFilter.GaussianBlur(.5*q)); im=im.convert('RGBA'); im.putalpha(al); im.save('pag/entorno.webp',quality=82,method=6)
pos=fora.onde(); I={k:[] for k in pos}; dur=unary_union([via.buffer(3.2),entr.buffer(1)])
for kk,Ls in pos.items():
    for a in Ls:
        p=Point(a[0],a[1]); ins=T.contains(p)
        if ins or (kk[:3]!='car' and Q.contains(p) and not dur.contains(p)): I[kk].append(a)
P=[]; zona=Q.buffer(-1.6).difference(T.buffer(2)).difference(dur)
for _ in range(1500):
    p=Point(rd.uniform(x0,x1),rd.uniform(y0,y1))
    if zona.contains(p) and all(p.distance(r)>4.6 for r in P): P.append(p); I['arv'].append([round(p.x,2),round(p.y,2),round(rd.uniform(0,6),2),round(rd.uniform(.55,.95),2)])
    if len(P)>=34: break
pa=af.interpolate(af.project(gate)); json.dump(dict(x=x0,z=y0,s=S,nx=nx,nz=nz,t=max(x1-x0,y1-y0),w=base64.b64encode(np.round(w*255).astype('u1').tobytes()).decode(),i=I,g=[round(pa.x,2),round(pa.y,2)]),open('pag/entorno.json','w'),separators=(',',':'))
C='/home/claude/s3d/cid/'; c=json.load(open(C+'cidade.json')); c['mp']=c['mp'][:22]+[[[round(v) for v in W(*p)] for p in list(Q.simplify(1).exterior.coords)[:-1]]]; c['cr']=dict(o=O,g=GI,t=[[round(a,2),round(b_,2)] for a,b_ in T.exterior.coords][:-1]); json.dump(c,open(C+'cidade.json','w'),ensure_ascii=False,separators=(',',':')); print('mp',len(c['mp']),{a:len(v) for a,v in I.items()},'malha',nx,nz)
j=json.load(open(C+'pred.json')); N=j['n']; Bf=base64.b64decode(j['d']); F=[np.frombuffer(Bf,tt,N,N*o) for tt,o in(('<i2',0),('<i2',2),('u1',4),('u1',5),('u1',6),('u1',7),('<u2',8),('u1',10))]; X,Z=F[0]/2,F[1]/2; kk=np.ones(N,bool)
for i in np.where(np.hypot(X-O[0],Z-O[1])<130)[0]:
    if T.buffer(4).contains(Point(L(X[i],Z[i]))): kk[i]=False
print('construcoes tiradas',int((~kk).sum()),'de',N); json.dump({'n':int(kk.sum()),'d':base64.b64encode(b''.join(a[kk].tobytes() for a in F)).decode()},open(C+'pred.json','w'),separators=(',',':'))
im.convert('RGB').resize((700,700)).save('/tmp/e.png')
