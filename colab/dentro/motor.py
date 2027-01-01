# Motor: pecas viram "retalhos" (grades de pontos) com cor, material e espaco no mapa de luz
# coordenadas: x direita, y para baixo na planta (sul), z para cima. Exporta em (x, z, y) para o three.js
import numpy as np, json, struct, math
LISO,MAD,PORC,AZUL,MOVEL,TEC,INOX,GRAN,FOLHA,TAPR,ASF,GRAMA,FACH,AGUA,TETO,CAPA,ESP,CHAO=range(18)
class Cena:
    def __init__(s): s.R=[]; s.V=[]; s.M=np.eye(4); s.cam=0
    def pt(s,P): P=np.asarray(P,float); return P@s.M[:3,:3].T+s.M[:3,3]
    def ret(s,P,cor,mat=LISO,N=None,cam=None):           # P: (a,b,3)
        P=s.pt(P); 
        if N is not None: N=np.asarray(N,float)@s.M[:3,:3].T
        s.R.append((P,N,cor,mat,s.cam if cam is None else cam))
    def quad(s,a,b,c,d,cor,mat=LISO): s.ret([[a,d],[b,c]],cor,mat)
    def vidro(s,a,b,c,d,t=0): s.V.append((s.pt([a,b,c,d]),t))
    def cx(s,x0,x1,y0,y1,z0,z1,cor,mat=LISO,faces='xXyYzZ',topo=None):
        t=topo or cor
        if 'z' in faces: s.quad((x0,y0,z0),(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),cor,mat)
        if 'Z' in faces: s.quad((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),t,mat)
        if 'x' in faces: s.quad((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0),cor,mat)
        if 'X' in faces: s.quad((x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1),cor,mat)
        if 'y' in faces: s.quad((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),cor,mat)
        if 'Y' in faces: s.quad((x0,y1,z0),(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),cor,mat)
    def fofo(s,x0,x1,y0,y1,z0,z1,cor,mat=LISO,r=.04,b=0,base=False):  # caixa de cantos redondos; b = barriga
        r=min(r,(x1-x0)/2.01,(y1-y0)/2.01,(z1-z0)/2.01); C=np.array([x0+x1,y0+y1,z0+z1])/2; H=np.array([x1-x0,y1-y0,z1-z0])/2
        def eixo(h): return np.array([-h,-h+r*.45,-h+r]+([0] if b else [])+[h-r,h-r*.45,h])
        for ax in range(3):
            for sg in (-1,1):
                if ax==2 and sg<0 and not base: continue
                u,v=[k for k in range(3) if k!=ax]; A,B=np.meshgrid(eixo(H[u]),eixo(H[v]),indexing='ij'); P=np.zeros(A.shape+(3,)); P[...,u]=A; P[...,v]=B; P[...,ax]=sg*H[ax]
                I=np.clip(P,-(H-r),H-r); D=P-I; N=D/np.linalg.norm(D,axis=-1,keepdims=True); Q=I+N*r
                if b: f=(1-(A/H[u])**2)*(1-(B/H[v])**2); Q[...,ax]+=sg*b*f*(1 if ax==2 else .4)
                s.ret(Q+C,cor,mat,N)
    def cil(s,x,y,r,z0,z1,cor,mat=LISO,n=20,r1=None,topo=True,ey=1):
        r1=r if r1 is None else r1; a=np.linspace(0,2*np.pi,n+1); ca,sa=np.cos(a),np.sin(a)
        P=np.stack([np.stack([x+r*ca,y+r*sa*ey,z0+0*a],-1),np.stack([x+r1*ca,y+r1*sa*ey,z1+0*a],-1)],1); N=np.repeat(np.stack([ca,sa,0*a+(r-r1)/max(z1-z0,.01)],-1)[:,None],2,1); s.ret(P,cor,mat,N/np.linalg.norm(N,axis=-1,keepdims=True))
        if topo: s.disco(x,y,r1,z1,cor,mat,n,ey)
    def disco(s,x,y,r,z,cor,mat=LISO,n=20,ey=1,ri=0):
        a=np.linspace(0,2*np.pi,n+1); P=np.stack([np.stack([x+q*np.cos(a),y+q*np.sin(a)*ey,z+0*a],-1) for q in (max(ri,r*.03),r)],1); s.ret(P,cor,mat,np.broadcast_to([0,0,1.],P.shape))
    def torno(s,x,y,perfil,cor,mat=LISO,n=20,ey=1):     # perfil [(r,z)]
        a=np.linspace(0,2*np.pi,n+1); p=np.array(perfil,float); p[:,0]=np.maximum(p[:,0],p[:,0].max()*.03); P=np.stack([np.stack([x+r*np.cos(a),y+r*np.sin(a)*ey,z+0*a],-1) for r,z in p],1); d=np.gradient(p,axis=0); N=np.stack([np.stack([np.cos(a)*dz,np.sin(a)*dz,-dr+0*a],-1) for dr,dz in d],1); s.ret(P,cor,mat,N/np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-6))
    def tubo(s,p,r,cor,mat=INOX,n=8):
        p=np.array(p,float); a=np.linspace(0,2*np.pi,n+1); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); L=[];Ns=[]; u=np.cross(T[0],[0,0,1.] if abs(T[0][2])<.9 else [1.,0,0])
        for q,t in zip(p,T): u=u-t*(u@t); u/=np.linalg.norm(u); w=np.cross(t,u); nn=np.outer(np.cos(a),u)+np.outer(np.sin(a),w); L.append(q+nn*r); Ns.append(nn)
        s.ret(np.array(L),cor,mat,np.array(Ns))
    def folha(s,o,d,comp,larg,cai,cor,n=5):               # folha curva de planta
        d=np.array(d,float); d/=np.linalg.norm(d); lado=np.cross(d,[0,0,1.]); lado/=max(np.linalg.norm(lado),1e-6); L=[]
        for i in range(n+1):
            t=i/n; c=np.array(o)+d*comp*t-np.array([0,0,1.])*cai*t*t*comp; w=larg*math.sin(math.pi*min(.999,.12+.88*t))**.8/2; L.append([c-lado*w,c+lado*w])
        s.ret(L,cor,FOLHA)
class em:                                                # contexto de posicao
    def __init__(s,c,x=0,y=0,z=0,g=0,esp=False): s.c=c; s.a=c.M; co,si=math.cos(g),math.sin(g); m=np.eye(4); m[:2,:2]=[[co,-si],[si,co]]; m[:3,3]=[x,y,z]; e=np.diag([-1. if esp else 1.,1,1,1]); s.m=s.a@m@e
    def __enter__(s): s.c.M=s.m
    def __exit__(s,*a): s.c.M=s.a
class Vox:                                               # solido por grade: soma e tira caixas, sem face duplicada
    def __init__(s): s.o=[]
    def soma(s,x0,x1,y0,y1,z0,z1,cor,mat=LISO,topo=None): s.o.append((min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),z0,z1,(tuple(cor),mat,topo)))
    def tira(s,x0,x1,y0,y1,z0,z1): s.o.append((min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),z0,z1,None))
    def faz(s,c,base=False,maxl=99,cam=None):
        q=lambda v:round(v,3); X,Y,Z=[np.array(sorted({q(o[k]) for o in s.o}|{q(o[k+1]) for o in s.o})) for k in (0,2,4)]; ix=[{v:i for i,v in enumerate(E)} for E in (X,Y,Z)]
        ids={};L=[None]; G=np.zeros((len(X)-1,len(Y)-1,len(Z)-1),np.int32)
        for o in s.o:
            if o[6] is None: k=0
            else:
                if o[6] not in ids: ids[o[6]]=len(L); L.append(o[6])
                k=ids[o[6]]
            G[ix[0][q(o[0])]:ix[0][q(o[1])],ix[1][q(o[2])]:ix[1][q(o[3])],ix[2][q(o[4])]:ix[2][q(o[5])]]=k
        E=(X,Y,Z)
        for ax in range(3):
            H=np.moveaxis(G,ax,0); u,v=[k for k in range(3) if k!=ax]
            for sg in (-1,1):
                viz=np.zeros_like(H); 
                if sg>0: viz[:-1]=H[1:]
                else: viz[1:]=H[:-1]
                F=np.where((H>0)&(viz==0),H,0)
                for i in range(F.shape[0]):
                    f=F[i].copy(); p=E[ax][i+(sg>0)]
                    if ax==2 and sg<0 and not base and i==0: continue
                    while True:
                        nz=np.argwhere(f)
                        if not len(nz): break
                        a,b=nz[0]; k=f[a,b]; b1=b+1
                        while b1<f.shape[1] and f[a,b1]==k and E[v][b1+1]-E[v][b]<=maxl: b1+=1
                        a1=a+1
                        while a1<f.shape[0] and (f[a1,b:b1]==k).all() and E[u][a1+1]-E[u][a]<=maxl: a1+=1
                        f[a:a1,b:b1]=0; P=np.zeros((2,2,3)); P[...,ax]=p; P[0,:,u]=E[u][a]; P[1,:,u]=E[u][a1]; P[:,0,v]=E[v][b]; P[:,1,v]=E[v][b1]
                        cor,mat,topo=L[k]; N=np.zeros((2,2,3)); N[...,ax]=sg
                        if ax==2 and sg>0 and topo: cor,mat=topo
                        c.ret(P,cor,mat,N,cam)
def empacota(c,res,m=2,ocupa=.93):
    T=[]
    for P,*_ in c.R: T.append((np.linalg.norm(np.diff(P,axis=0),axis=-1).sum(0).max(),np.linalg.norm(np.diff(P,axis=1),axis=-1).sum(1).max()))
    T=np.array(T); lo,hi=.5,400
    def tenta(d):
        wh=np.maximum(2,np.ceil(T*d)).astype(int); rot=wh[:,0]<wh[:,1]; W=np.where(rot,wh[:,1],wh[:,0]); H=np.where(rot,wh[:,0],wh[:,1])
        if W.max()+m*2>res: return None
        o=np.lexsort((-W,-H)); x=y=m; h=0; pos=np.zeros((len(T),2),int)
        for i in o:
            if x+W[i]+m>res: x=m; y+=h+m; h=0
            if y+H[i]+m>res: return None
            pos[i]=x,y; x+=W[i]+m; h=max(h,H[i])
        return pos,W,H,rot
    for _ in range(22):
        d=(lo+hi)/2; r=tenta(d)
        if r: lo=d; best=r
        else: hi=d
    pos,W,H,rot=best; UV=[]
    for i,(P,*_) in enumerate(c.R):
        a,b=P.shape[:2]; acc=lambda D:np.concatenate([[0],np.cumsum(D)])/max(D.sum(),1e-9)
        u=acc(np.linalg.norm(np.diff(P,axis=0),axis=-1).mean(1)+1e-9); v=acc(np.linalg.norm(np.diff(P,axis=1),axis=-1).mean(0)+1e-9); U,V=np.meshgrid(u,v,indexing='ij')
        if rot[i]: U,V=V,U
        UV.append(np.stack([(pos[i,0]+.5+U*(W[i]-1))/res,(pos[i,1]+.5+V*(H[i]-1))/res],-1))
    return UV,lo
def malha(c,UV):
    ordem=sorted(range(len(c.R)),key=lambda i:c.R[i][4]); V=[];N=[];C=[];U=[];I=[];grp=[];n=0;ult=None
    for i in ordem:
        P,Nn,cor,mat,cam=c.R[i]; a,b=P.shape[:2]; d1=P[-1,0]-P[0,0]; g=np.zeros(3)
        A,B,D=P[:-1,:-1],P[1:,:-1],P[:-1,1:]; E=P[1:,1:]; g=np.cross(E-A,D-B).reshape(-1,3); fn=g.sum(0)
        if Nn is None: k=fn/max(np.linalg.norm(fn),1e-9); 
        if Nn is None:
            G=np.zeros_like(P); gg=np.cross(E-A,D-B); G[:-1,:-1]+=gg; G[1:,:-1]+=gg; G[:-1,1:]+=gg; G[1:,1:]+=gg; Nn=G/np.maximum(np.linalg.norm(G,axis=-1,keepdims=True),1e-9); vira=False
        else: 
            nm=(Nn[:-1,:-1]+Nn[1:,1:]).reshape(-1,3); vira=(g*nm).sum()<0
        if cam!=ult: grp.append([cam,len(I)]); ult=cam
        idx=np.arange(a*b).reshape(a,b)+n; q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)
        if vira: q=q[:,::-1]
        # tira quads sem area
        ar=np.linalg.norm(g,axis=1); I+=q[ar>1e-9].tolist(); V.append(P.reshape(-1,3)); N.append(Nn.reshape(-1,3)); U.append(UV[i].reshape(-1,2)); C.append(np.tile(list(cor)+[mat/255.],(a*b,1))); n+=a*b
    return np.concatenate(V),np.concatenate(N),np.concatenate(C),np.concatenate(U),np.array(I,np.int64),grp
def grava(nome,c,V,N,C,U,I,grp,extra=None):
    # base (x,y,z) com y para baixo e' canhota: trocar para (x,z,y) deixa destra, mantendo o sentido visto de fora
    s=max(1e-6,np.abs(V).max()/32000); p=np.round(V[:,[0,2,1]]/s).astype('<i2'); n=np.round(np.clip(N[:,[0,2,1]],-1,1)*127).astype('i1'); k=np.round(np.clip(C,0,1)*255).astype('u1'); u=np.round(np.clip(U,0,1)*65535).astype('<u2')
    t=np.concatenate([I[:,[0,2,1]],I[:,[0,3,2]]]) if 0 else np.stack([I[:,0],I[:,2],I[:,1],I[:,0],I[:,3],I[:,2]],1); g=[[a,b*6] for a,b in grp]; W='<u4' if len(V)>65535 else '<u2'; t=t.reshape(-1).astype(W)
    vd=np.array([np.append(q,tt) for P,tt in c.V for q in P[:,[0,2,1]]],'<f4').reshape(-1,4) if c.V else np.zeros((0,4),'<f4')
    h=dict(s=float(s),nv=len(V),ni=len(t),i32=W=='<u4',g=g,vd=len(vd),**(extra or {})); H=json.dumps(h,ensure_ascii=False,separators=(',',':')).encode(); H+=b' '*(-len(H)%4); z=lambda b:b+b'\0'*(-len(b)%4)
    open(nome,'wb').write(struct.pack('<I',len(H))+H+z(p.tobytes())+z(np.pad(n,((0,0),(0,1))).tobytes())+k.tobytes()+u.tobytes()+z(t.tobytes())+vd.tobytes())
