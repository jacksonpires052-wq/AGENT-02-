# nada em cima da pista: tira a agua do caminho do asfalto e recorta (ou tira) a casa que invade. Roda depois do pontes.py
# uso: livra.py pred.bin_original  (le e grava cid/cidade.json, cid/pred.bin e cid/pred.json)
import json,sys,gzip,base64,math,numpy as np
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
from shapely import STRtree,prepare
from shapely.affinity import rotate,translate
C=json.load(open('cid/cidade.json')); f=np.frombuffer
def linha(r):
    x=z=0;Q=[]
    for i in range(1,len(r)-1,2): x+=r[i];z+=r[i+1];Q.append((x/10,z/10))
    return Q
RU=[(LineString(linha(r)),a[0]/20) for r,a in zip(C['r'],C['ra'])]; VD=[]; VB=[] # VB: parte baixa do viaduto
for k,a,w,_ in C['vd']:
    q=[(a[i]/10,a[i+1]/10,a[i+2]/10) for i in range(0,len(a),3)]; VD.append((LineString([c[:2] for c in q]),w/20+.5))
    for u,v in zip(q,q[1:]):
        if min(u[2],v[2])<1.3 and math.dist(u[:2],v[:2])>.05: VB.append((LineString([u[:2],v[:2]]),w/20+.5))
# 1) agua
def pol(a):
    x=z=0;Q=[]
    for i in range(0,len(a)-1,2): x+=a[i];z+=a[i+1];Q.append((x,z))
    return Polygon(Q).buffer(0)
FX=[l.buffer(w+1.6,cap_style=2,join_style=2) for l,w in RU+VB]; T=STRtree(FX); W=[]; cort=0; a0=a1=0
for t,a in C['w']:
    g=pol(a); a0+=g.area; j=[i for i in T.query(g) if FX[i].intersects(g)]
    if j:
        cort+=1; g=g.difference(unary_union([FX[i] for i in j]))
    for h in getattr(g,'geoms',[g]):
        if h.geom_type!='Polygon' or h.area<60: continue
        # furo (rua que da a volta dentro da agua): parte em dois para nao sobrar agua por cima
        P=[h]
        while any(p.interiors for p in P):
            N=[]
            for p in P:
                if not p.interiors: N.append(p); continue
                c=p.interiors[0].centroid; x0,y0,x1,y1=p.bounds
                for b in(box(x0-1,y0-1,c.x,y1+1),box(c.x,y0-1,x1+1,y1+1)):
                    q=p.intersection(b); N+=[u for u in getattr(q,'geoms',[q]) if u.geom_type=='Polygon' and u.area>20]
            P=N
        for p in P:
            a1+=p.area; Q=[(round(x,1),round(y,1)) for x,y in p.simplify(.25).exterior.coords[:-1]]
            if len(Q)<3: continue
            o=[*Q[0]]; 
            for u,v in zip(Q,Q[1:]): o+=[round(v[0]-u[0],1),round(v[1]-u[1],1)]
            W.append([t,[int(v) if v==int(v) else v for v in o]])
print('aguas',len(C['w']),'cortadas pela pista',cort,'->',len(W),'area tirada m2',round(a0-a1)); C['w']=W
resto=sum(FX[i].buffer(-1.3).intersection(g).area for g in map(lambda w:pol(w[1]),W) for i in T.query(g)); print('agua em cima da pista depois (m2)',round(resto,1))
json.dump(C,open('cid/cidade.json','w'),ensure_ascii=False,separators=(',',':'))
# 2) casas
t=gzip.decompress(open(sys.argv[1],'rb').read()); N=int(f(t,np.uint32,1)[0]); g=f(t,np.uint8,offset=4); V=[]
for r in range(3):
    e=g[r*2*N:(r*2+1)*N].astype(int)|(g[(r*2+1)*N:(r*2+2)*N].astype(int)<<8); V.append(np.cumsum(np.where(e&1,-((e+1)>>1),e>>1)))
X=((V[0]+32768)&65535)-32768; Z=((V[1]+32768)&65535)-32768; B=V[2]&65535; Wd,Ld,A,H=[g[(6+k)*N:(7+k)*N].astype(int) for k in range(4)]
L=RU+VD; FP=[l.buffer(w+.9,join_style=2) for l,w in L]; TP=STRtree(FP); [prepare(p) for p in FP]
from shapely import points
R0=np.hypot(Wd,Ld)/4; i,j=TP.query(points(X/2,Z/2),predicate='dwithin',distance=R0); per={}
for a,b in zip(i,j): per.setdefault(int(a),[]).append(int(b))
tira=[];rec=0
def ret(x,z,w,l,an): return translate(rotate(box(-w,-l,w,l),an,origin=(0,0)),x,z)
for a,js in per.items():
    x,z,w,l,an=X[a]/2,Z[a]/2,Wd[a]/4,Ld[a]/4,A[a]*90/255-45; r=ret(x,z,w,l,an); js=[b for b in js if FP[b].intersects(r)]
    if not js: continue
    co,si=math.cos(math.radians(an)),math.sin(math.radians(an)); best=None
    for ex,s in((0,1),(0,-1),(1,1),(1,-1)):
        D=(w,l)[ex]*2; c=.5
        while c<D-3.9:
            w2,l2=(w-c/2,l) if ex==0 else (w,l-c/2); u,v=(-s*c/2,0) if ex==0 else (0,-s*c/2); x2,z2=x+u*co-v*si,z+u*si+v*co
            if best and w2*l2<=best[0]: break
            if not any(FP[b].intersects(ret(x2,z2,w2,l2,an)) for b in js): best=(w2*l2,x2,z2,w2,l2); break
            c+=.5
    if not best or best[0]<w*l*.3: tira.append(a); continue
    rec+=1; 
    mesmo=lambda v,o:min(max(v,o//3000*3000),o//3000*3000+2999) # nao sai do quadrado de 1,5 km: a ordem do arquivo depende dele
    X[a],Z[a]=mesmo(round(best[1]*2),X[a]),mesmo(round(best[2]*2),Z[a]); Wd[a],Ld[a]=max(2,int(best[3]*4)),max(2,int(best[4]*4))
Wd[tira]=Ld[tira]=H[tira]=0 # tamanho zero em vez de apagar: a cor do telhado das outras vem da posicao na lista
print('casas',N,'na pista',rec+len(tira),'recortadas',rec,'tiradas',len(tira));
t=np.uint32(N).tobytes()
for v in(X,Z,B):
    e=np.diff(v.astype(np.int64),prepend=0); e=((e+32768)&65535)-32768; e=np.where(e>=0,2*e,-2*e-1).astype(np.uint16); t+=(e&255).astype(np.uint8).tobytes()+(e>>8).astype(np.uint8).tobytes()
for c in(Wd,Ld,A,H): t+=c.astype(np.uint8).tobytes()
open('cid/pred.bin','wb').write(gzip.compress(t,9))
json.dump({'n':N,'d':base64.b64encode(X.astype('<i2').tobytes()+Z.astype('<i2').tobytes()+b''.join(c.astype(np.uint8).tobytes() for c in(Wd,Ld,A,H))+B.astype('<u2').tobytes()).decode()},open('cid/pred.json','w'))
