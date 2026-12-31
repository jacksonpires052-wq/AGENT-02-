# entorno do Zafira no mapa: corte no terreno, taludes, entrada, calcada, ciclovia e verde. Tudo no traçado real (OSM) + implantacao do book
import json,math,base64,random,numpy as np,sys
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import points,distance,contains
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,'/home/claude/zafira'); import fora
AX,AZ=map(float,sys.argv[1:3]) if len(sys.argv)>2 else (-826,3215.6); b=math.radians(52); up=(math.sin(b),-math.cos(b)); ri=(math.cos(b),math.sin(b)); k=fora.S_
W=lambda p,q:(AX+k*((p-231)*ri[0]+(1135-q)*up[0]),AZ+k*((p-231)*ri[1]+(1135-q)*up[1])); O=W(560,560)
L=lambda x,z:((x-O[0])*ri[0]+(z-O[1])*ri[1],-((x-O[0])*up[0]+(z-O[1])*up[1])); px=lambda p,q:((p-560)*k,(q-560)*k)
T=Polygon([px(*p) for p in fora.TERR]).buffer(0)
ru=json.load(open('/tmp/ruas_z.json')); rl=lambda P:LineString([L(*p) for p in P])
av=[rl(P) for t,P in ru if 'Comendador' in (t.get('name') or '') and any(abs(x+820)<80 and abs(z-3220)<140 for x,z in P)]
leste=[l for l in av if l.distance(Point(px(231,1135)))<16 ]; via=unary_union([l.buffer(5.75,cap_style=2) for l in av]); cic=rl(next(P for t,P in ru if t['highway']=='cycleway')); ser=rl(next(P for t,P in ru if t['highway']=='service' and P[0]==[-829,3237]))
print('portao ate a avenida',round(min(l.distance(Point(px(231,1092))) for l in av)-5.75,1),'terreno ate a ciclovia',round(T.distance(cic),1),'ate a rua de servico',round(T.distance(ser),1),'terreno x avenida',round(T.intersection(via).area))
# area mexida: terreno + frente ate o asfalto + taludes
fr=[px(-60,1000),px(-60,1420),px(1010,1420),px(1010,880),px(900,950)]; frente=Polygon(fr); lado=T.buffer(6.5); fundo=T.buffer(21).intersection(box(*px(-300,-300),*px(960,560)))
Q=unary_union([lado,fundo,T.buffer(34).intersection(frente)]).difference(unary_union([l.buffer(4.6,cap_style=2) for l in av])); Q=max(Q.geoms,key=lambda g:g.intersection(T).area) if hasattr(Q,'geoms') else Q
Q=Q.difference(ser.buffer(3.2).buffer(0)) if 0 else Q; Q=Q.buffer(-2).buffer(2)
x0,y0,x1,y1=[math.floor(Q.bounds[0])-3,math.floor(Q.bounds[1])-3,math.ceil(Q.bounds[2])+3,math.ceil(Q.bounds[3])+3]; S=2.; nx,nz=int((x1-x0)/S)+1,int((y1-y0)/S)+1; print('area',nx*S,nz*S)
# entrada
rot=lambda P:Polygon([px(*p) for p in P]); ALV=max(px(0,1092)[1]+30,0); entr=rot([(158,1040),(306,1040),(306,1130),(330,1300),(130,1300),(158,1130)]); ilha=rot([(217,1092),(249,1092),(246,1148),(233,1156),(220,1148)])
G=points(*[a.astype(float) for a in np.meshgrid(x0+np.arange(nx)*S,y0+np.arange(nz)*S)]); d=distance(G,T); e=np.where(contains(Q,G),distance(G,Q.boundary),0); u=np.clip(e/(d+e+1e-6),0,1); w=u*u*(3-2*u); en=contains(entr.buffer(3),G); w=np.where(en,u,w); w[d<=.01]=1
# textura
RX=2048; q=RX/max(x1-x0,y1-y0); im=Image.new('RGB',(RX,RX),(98,112,62)); D=ImageDraw.Draw(im); pt=lambda c:[((x-x0)*q,(y-y0)*q) for x,y in c]; rd=random.Random(4)
for _ in range(2600): x,y,r=rd.uniform(x0,x1),rd.uniform(y0,y1),rd.uniform(.5,4.5); g=rd.randint(-13,13); D.ellipse([*pt([(x-r,y-r*.7)])[0],*pt([(x+r,y+r*.7)])[0]],fill=(98+g+rd.randint(-3,6),112+g,62+g//2))
im=im.filter(ImageFilter.GaussianBlur(3.5)); D=ImageDraw.Draw(im)
def fita(l,wd,cor):
    g=l.buffer(wd/2,cap_style=2)
    for h in (g.geoms if hasattr(g,'geoms') else [g]): D.polygon(pt(h.exterior.coords),fill=cor)
def pol(g,cor):
    for h in (g.geoms if hasattr(g,'geoms') else [g]):
        if h.area>.05: D.polygon(pt(h.exterior.coords),fill=cor)
GUIA=(188,184,176); CAL=(172,167,158); ASF=(84,84,88)
for l in av: fita(l,12.6,GUIA)
fita(ser,7.2,GUIA); fita(ser,6.2,ASF); entr=entr.difference(unary_union([l.buffer(1) for l in av]))
cal=unary_union([cic.buffer(3.3,cap_style=2)]); pol(cal,CAL); pol(cal.intersection(ser.buffer(3.1)),ASF)
pol(entr.buffer(.35),GUIA); pol(entr,ASF); fita(cic,2.5,(58,92,158)); 
for s in np.arange(0,cic.length,4.2): a,c=cic.interpolate(s),cic.interpolate(s+1.8); D.line(pt([a.coords[0],c.coords[0]]),fill=(232,232,226),width=max(1,round(.12*q)))
# juntas da calcada e faixa elevada de pedestre na entrada
fx=cic.buffer(3.3,cap_style=2).intersection(entr.difference(ilha.buffer(.3)))
for s in np.arange(0,cic.length,.95):
    if int(s/.95)%2==0:
        a,c=cic.interpolate(s),cic.interpolate(s+.48); n=np.array([-(c.y-a.y),c.x-a.x]); n/=np.linalg.norm(n)+1e-9
        for o in (-2.35,2.35): z=Polygon([(a.x+n[0]*(o-.85),a.y+n[1]*(o-.85)),(c.x+n[0]*(o-.85),c.y+n[1]*(o-.85)),(c.x+n[0]*(o+.85),c.y+n[1]*(o+.85)),(a.x+n[0]*(o+.85),a.y+n[1]*(o+.85))]); pol(z.intersection(entr),(236,236,230))
pol(ilha.buffer(.3),GUIA); pol(ilha,(88,116,56))
for a,c,sg in ((188,1118,1),(277,1118,-1)): x,y=px(a,c); D.polygon(pt([(x-.5,y+.9*sg),(x+.5,y+.9*sg),(x+.5,y-.1*sg),(x+1.05,y-.1*sg),(x,y-1.5*sg),(x-1.05,y-.1*sg),(x-.5,y-.1*sg)]),fill=(236,236,230))
# canteiro de flores junto ao muro da frente
mf=T.exterior.buffer(1.9).difference(T).intersection(frente).difference(entr.buffer(.5)); pol(mf,(74,98,44))
al=Image.new('L',(RX,RX),0); DA=ImageDraw.Draw(al); g=Q.buffer(-1.2); [DA.polygon(pt(h.exterior.coords),fill=255) for h in (g.geoms if hasattr(g,'geoms') else [g])]; al=al.filter(ImageFilter.GaussianBlur(.75*q)); im=im.convert('RGBA'); im.putalpha(al); im.save('/home/claude/zafira/pag/entorno.webp',quality=82,method=6)
# plantas e carros
pos=fora.onde(); I={'palma':[],'arv':[],'arb':[],'car0':[],'car1':[],'car2':[],'car3':[]}; dur=unary_union([via.buffer(1.2),cic.buffer(3.4),ser.buffer(3.8),entr.buffer(.8)])
for kk,Ls in pos.items():
    for a in Ls:
        p=Point(a[0],a[1]); ins=T.contains(p)
        if kk[:3]=='car' and not ins: continue
        if kk!='palma' and kk[:3]!='car' and not ins and not (kk=='arb' and Q.contains(p)): continue
        if not ins and (dur.contains(p) or not Q.contains(p)): continue
        I[kk].append(a)
def poe(n,zona,dm,s0,s1,kk='arv'):
    B=zona.bounds; P=[]
    for _ in range(n*40):
        p=Point(rd.uniform(B[0],B[2]),rd.uniform(B[1],B[3]))
        if zona.contains(p) and all(p.distance(r)>dm for r in P): P.append(p); I[kk].append([round(p.x,2),round(p.y,2),round(rd.uniform(0,6),2),round(rd.uniform(s0,s1),2)])
        if len(P)>=n: break
tal=Q.buffer(-1.5).difference(T.buffer(1.6)).difference(dur); poe(46,tal.difference(frente),4.2,.55,1.05); poe(11,tal.intersection(frente),7,.5,.8); poe(60,tal.difference(frente),2.2,1.2,2.2,'arb')
l=cic.parallel_offset(5.0,'left') if 0 else None
for s in np.arange(0,cic.length,7.5):
    a=cic.interpolate(s); c=cic.interpolate(s+.5); n=np.array([-(c.y-a.y),c.x-a.x]); n/=np.linalg.norm(n)+1e-9
    for o in (-4.4,4.4):
        p=Point(a.x+n[0]*o,a.y+n[1]*o)
        if Q.buffer(-1).contains(p) and not dur.contains(p) and not T.buffer(1.2).contains(p): I['palma'].append([round(p.x,2),round(p.y,2),round(rd.uniform(0,6),2),round(rd.uniform(.8,1.05),2)]); break
gate=L(*W(231,1092)); m=min(av,key=lambda l:l.distance(Point(px(231,1092)))); pa=m.interpolate(m.project(Point(px(231,1092))))
json.dump(dict(x=x0,z=y0,s=S,nx=nx,nz=nz,t=max(x1-x0,y1-y0),w=base64.b64encode(np.round(w*255).astype('u1').tobytes()).decode(),i=I,g=[round(pa.x,2),round(pa.y,2)]),open('/home/claude/zafira/pag/entorno.json','w'),separators=(',',':'))
wd=lambda P:[[round(v) for v in (O[0]+x*ri[0]-y*up[0],O[1]+x*ri[1]-y*up[1])] for x,y in P]
c=json.load(open('/home/claude/s3d/cid/cidade.json')); c['mp']=c['mp'][:21]+[wd(list(Q.simplify(1).exterior.coords)[:-1])]; c['zf']['o']=[round(O[0],2),round(O[1],2)]; json.dump(c,open('/home/claude/s3d/cid/cidade.json','w'),ensure_ascii=False,separators=(',',':')); print('mp',len(c['mp']),'origem',O,{a:len(v) for a,v in I.items()})
j=json.load(open('/home/claude/s3d/cid/pred.json')); N=j['n']; Bf=base64.b64decode(j['d']); F=[np.frombuffer(Bf,tt,N,N*o) for tt,o in(('<i2',0),('<i2',2),('u1',4),('u1',5),('u1',6),('u1',7),('<u2',8),('u1',10))]; X,Z=F[0]/2,F[1]/2; kk=np.ones(N,bool)
for i in np.where(np.hypot(X-O[0],Z-O[1])<130)[0]:
    if T.buffer(3).union(Q.intersection(frente)).contains(Point(L(X[i],Z[i]))): kk[i]=False
print('construcoes tiradas',int((~kk).sum())); json.dump({'n':int(kk.sum()),'d':base64.b64encode(b''.join(a[kk].tobytes() for a in F)).decode()},open('/home/claude/s3d/cid/pred.json','w'),separators=(',',':'))
