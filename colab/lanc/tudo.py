# assa os 8 lancamentos (dia e noite). uso: blender -b --python tudo.py -- RES AMOSTRAS SAIDA [quais...]   (ou python3 com bpy)
import sys,os,json,math,warnings; os.environ['MPLBACKEND']='Agg'; AQ=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[AQ+'/lib',AQ,AQ+'/../creta']; import numpy as np; warnings.filterwarnings('ignore')
from motor import *; import assa as A, fora, lanc as L, alteza, publico
from shapely.geometry import Polygon,LineString; from shapely.ops import unary_union
from PIL import Image,ImageDraw,ImageFilter
AR=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; RS,AM,SA=int(AR[0]),int(AR[1]),AR[2]; Q=AR[3:] or list(L.P)
TARDE=bool(os.environ.get('TARDE')); SOL=(25,32,5.6,1.6,(1,.80,.56)) if TARDE else (38,32,4.2,2.5)   # TARDE=1: sol baixo e quente, sombra comprida
def simples(c): UV=[np.zeros(r[0].shape[:2]+(2,)) for r in c.R]; return malha(c,UV)
def junta(M):
    V=[];J=[];C=[];n=0
    for v,j,c in M: V.append(v); J.append(j+n); C.append(c); n+=len(v)
    return np.concatenate(V),np.concatenate(J),np.concatenate(C)
def grupos(c):                                               # pecas que se tocam andam juntas quando o piso sobe ou desce
    B=[(P.reshape(-1,3).min(0)-.25,P.reshape(-1,3).max(0)+.25) for P,*_ in c.R]; lo=np.array([b[0][:2] for b in B]); hi=np.array([b[1][:2] for b in B]); n=len(B); g=-np.ones(n,int); k=0
    for i in range(n):
        if g[i]>=0: continue
        fila=[i]; g[i]=k
        while fila:
            a=fila.pop(); m=(g<0)&(lo[:,0]<=hi[a,0])&(hi[:,0]>=lo[a,0])&(lo[:,1]<=hi[a,1])&(hi[:,1]>=lo[a,1]); w=np.where(m)[0]; g[w]=k; fila+=w.tolist()
        k+=1
    c.R=[(*r[:4],int(q)) for r,q in zip(c.R,g)]; return [[round(float(v),1) for v in ((lo[g==i].min(0)+hi[g==i].max(0))/2)] for i in range(k)]
def piso(l,arq,dia,noite):
    T=Polygon(l.terr).buffer(0); M=T.buffer(.8); x0,y0,x1,y1=M.bounds; W=4096 if max(x1-x0,y1-y0)>300 or getattr(l,'interno',0) or getattr(l,'fino',0) else 2048; W=min(W,max(1024,RS*2)); k=W/max(x1-x0,y1-y0); SS=1; w,h=round((x1-x0)*k),round((y1-y0)*k); im=Image.new('RGB',(w,h),L.GR); d=ImageDraw.Draw(im); q=lambda P:[((x-x0)*k,(y-y0)*k) for x,y in P]; rd=l.rd
    def manchas(n,a,b):
        for _ in range(n): x,y,r=rd.uniform(x0,x1),rd.uniform(y0,y1),rd.uniform(a,b); g=rd.randint(-12,12); d.ellipse([*q([(x-r,y-r*.7)])[0],*q([(x+r,y+r*.7)])[0]],fill=(102+g,128+g,60+g//2))
    first=True
    for o in l.op:
        t=o[0]
        if t=='p' and len(o[1])>2: d.polygon(q(o[1]),fill=o[2]); (o[2]==L.GR) and manchas(260,.6,4)
        elif t=='g':                                            # piso de placas com junta
            a,b,c_,e=o[1]; nx_,ny_=max(1,round((c_-a)/o[2])),max(1,round((e-b)/o[2]))
            for i in range(nx_):
                for j in range(ny_): v=rd.randint(-9,9); p0,p1=q([(a+(c_-a)*i/nx_,b+(e-b)*j/ny_),(a+(c_-a)*(i+1)/nx_,b+(e-b)*(j+1)/ny_)]); d.rectangle([*p0,*p1],fill=tuple(w_+v for w_ in o[3]),outline=tuple(w_-34 for w_ in o[3]),width=max(1,round(.02*k)))
        elif t=='l' and len(o[1])>3 and LineString(o[1]).buffer(o[2]/2,join_style=1).interiors:      # rua em anel: nao pode tapar o miolo
            for lg,cr in (((o[2]+.5,(196,192,184)),) if o[3]==L.AS else ())+((o[2],o[3]),):
                b=LineString(o[1]).buffer(lg/2,join_style=1); m_=Image.new('L',(w,h),0); dm=ImageDraw.Draw(m_); dm.polygon(q(b.exterior.coords),fill=255); [dm.polygon(q(r.coords),fill=0) for r in b.interiors]; im.paste(cr,(0,0),m_)
        elif t=='l':
            b=LineString(o[1]).buffer(o[2]/2,cap_style=2,join_style=1); bb=LineString(o[1]).buffer(o[2]/2+.25,cap_style=2); 
            if o[3]==L.AS: d.polygon(q(bb.exterior.coords),fill=(196,192,184))
            d.polygon(q(b.exterior.coords),fill=o[3])
        elif t=='f':
            s=LineString(o[1])
            for i in range(int(s.length/6)): d.line(q([s.interpolate(i*6).coords[0],s.interpolate(i*6+2.6).coords[0]]),fill=(235,235,228),width=max(1,round(.16*k)))
        elif t=='v':
            a,b,c,e=o[1]; a,c=min(a,c),max(a,c); b,e=min(b,e),max(b,e); d.rectangle([*q([(a,b)])[0],*q([(c,e)])[0]],fill=L.VG); hz=c-a>e-b; n=max(1,round(((c-a) if hz else (e-b))/o[2]))
            for i in range(int(((c-a) if hz else (e-b))/.45)):    # concregrama
                u=i*.45; d.line(q([(a+u,b),(a+u,e)] if hz else [(a,b+u),(c,b+u)]),fill=(150,160,118),width=max(1,round(.12*k)))
            for i in range(n+1): u=(c-a)*i/n if hz else (e-b)*i/n; d.line(q([(a+u,b),(a+u,e)] if hz else [(a,b+u),(c,b+u)]),fill=(238,236,228),width=max(1,round(.13*k)))
        elif t=='q':
            a,b,c,e=o[1]; a,c=min(a,c),max(a,c); b,e=min(b,e),max(b,e); i=.7; wd=max(1,round(.12*k)); d.rectangle([*q([(a+i,b+i)])[0],*q([(c-i,e-i)])[0]],outline=o[2],width=wd); m=((a+c)/2,(b+e)/2); d.line(q([(m[0],b+i),(m[0],e-i)] if c-a>e-b else [(a+i,m[1]),(c-i,m[1])]),fill=o[2],width=wd); r=min(c-a,e-b)*.14; d.ellipse([*q([(m[0]-r,m[1]-r)])[0],*q([(m[0]+r,m[1]+r)])[0]],outline=o[2],width=wd)
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(.6)),float); al=Image.new('L',(w,h),0); D=ImageDraw.Draw(al)
    for p in (M.geoms if hasattr(M,'geoms') else [M]): D.polygon(q(p.exterior.coords),fill=255)
    al=al.filter(ImageFilter.GaussianBlur(.35*k)); N=np.random.default_rng(3).normal(0,1,(h,w,1)); a=a*(1+.035*N)
    for nome,lz,f in ((arq,dia,1.95*.93),(arq+'n',noite,1.5)):
        z=Image.open(lz).convert('RGB'); R=z.size[0]; u=lambda v:(v+l.w)/(2*l.w)*R; z=z.crop((u(x0),u(y0),u(x1),u(y1))).resize((w,h),Image.BICUBIC); o=Image.fromarray(np.clip(a*np.asarray(z,float)/255*f,0,255).astype('u1')); dw=ImageDraw.Draw(o); [dw.rectangle([*q([(r[0],r[1])])[0],*q([(r[2],r[3])])[0]],fill=(72,166,180) if f>1.6 else (38,104,120)) for r in getattr(l,'agua',[])]; o=o.convert('RGBA'); o.putalpha(al); o.save(nome+'.webp',quality=80,method=6)
    return [round(v,2) for v in (x0,y0,x1,y1)]
def um(n):
    l=L.P[n](); D=SA+'/'+n; os.makedirs(D,exist_ok=True); tc,lc=l.torre,l.laz
    for _,(ax,ay),(bx,by),h,cor in l.lz:
        w=math.hypot(bx-ax,by-ay)
        with em(lc,ax,ay,0,math.atan2(by-ay,bx-ax)): lc.cx(.0,w,-.08,.08,-2.5,h-.1,cor,LISO,'yY'); lc.cx(-.02,w+.02,-.13,.13,h-.1,h,(.86,.84,.80),LISO)
    G=grupos(lc); inv=lambda I:I[:,[0,3,2,1]]; TM=simples(tc) if tc else None; LM=simples(lc); mod={k:simples(f()) for k,f in L.MOD.items() if l.I.get(k)}; inst=[]
    for k,V in l.I.items():
        for p in V: m=mod[k]; v=fora.pose(m[0],*p[:4]); v=v+[0,0,p[4]] if len(p)>4 else v; inst.append((v,inv(m[4]),m[2]))
    T=[(fora.pose(TM[0],*p),inv(TM[4]),TM[2]) for p in l.T]; lz=(LM[0],inv(LM[4]),LM[2]); W=l.w; pl=(np.array([[-W*4,-W*4,-.02],[W*4,-W*4,-.02],[W*4,W*4,-.02],[-W*4,W*4,-.02]]),np.array([[0,3,2,1]]),np.array([[.46,.49,.38,0]]*4))
    s=math.radians(l.g); CE=dict(sol=(SOL[0],getattr(l,'sol',SOL[1]),*SOL[2:]),ceu=.95 if TARDE else .85,cor_ceu=(.68,.82,1.0) if TARDE else (.80,.86,1.0),escala=4.5,fora=()); NO=dict(sol=None,ceu=.045,cor_ceu=(.45,.6,1.),escala=1.5,fora=(),luzes=l.luz)
    if getattr(l,'interno',0): CE=dict(sol=(SOL[0],32,*SOL[2:]),ceu=1.1,cor_ceu=(.86,.90,1.0),escala=4.5,fora=(),luzes=l.luz)   # por dentro: luz acesa tambem de dia
    qt=range(len(l.T)) if l.dif or not l.T else [len(l.T)//2]; ex=inst+[pl]
    for sf,K in (('',CE),('n',NO)):
        for j,i in enumerate(qt):
            r=A.assa('t',tc,RS,AM,extra=junta([lz]+ex+[t for u,t in enumerate(T) if u!=i]),pose=(*l.T[i],),saida=D+'/t%d'%(j+1)+sf,**K)
            if not sf and j==0: grava(D+'/torre.bin',tc,*r,extra=dict(luz=4.5))
        r=A.assa('l',lc,RS//2 if len(lc.R)<900 else RS,AM,extra=junta(T+ex),saida=D+'/lazer'+sf,**K)
        if not sf: grava(D+'/lazer.bin',lc,*r,extra=dict(luz=4.5))
        c=Cena(); c.quad((-W,-W,0),(W,-W,0),(W,W,0),(-W,W,0),(.46,.49,.38)); A.assa('c',c,RS,AM,extra=junta(T+[lz]+inst),saida=D+'/luz'+sf,**K)
    tx=piso(l,D+'/chao',D+'/luz.png',D+'/luzn.png'); json.dump(dict(sol=getattr(l,'sol',SOL[1]),t=[[*map(lambda v:round(v,3),p),(i if l.dif else 0)] for i,p in enumerate(l.T)],nt=len(qt),tx=tx,i={k:v for k,v in l.I.items() if v},lg=G,pl=int(n in('itav','apoe'))),open(D+'/cena.json','w'),separators=(',',':'))
    for f in os.listdir(D):
        if f[0] in 'tl' and f.endswith('.png'):
            if f[:3]!='luz': Image.open(D+'/'+f).save(D+'/'+f[:-3]+'webp',quality=82,method=6)
            os.remove(D+'/'+f)
    json.dump(dict(o=[round(v,2) for v in l.o],g=round(l.g,3),t=[[round(v,2) for v in p] for p in l.terr]),open(D+'/lugar.json','w')); print('PRONTO',n,sum(os.path.getsize(D+'/'+f) for f in os.listdir(D))//1024,'KB',flush=True)
for n in Q:
    if n in L.P: um(n)
if not AR[3:] or 'm' in Q:
    for k in ('arl','kh0','kh1','kh2','kl0','kl1','kp'): c=L.MOD[k](); grava(SA+'/m_'+k+'.bin',c,*simples(c))
print('PRONTO TUDO')
