import numpy as np,base64
from aptos import P,ESP_
from comodos import K
def nav(n,i):
    p=P[n]; e,OX,OY=i['e'],i['OX'],i['OY']; C=.1; t=ESP_/2+.16; xs=[v for s in i['seg'] for v in s[::2]]; ys=[v for s in i['seg'] for v in s[1::2]]; x0,y0=min(xs),min(ys); w=int((max(xs)-x0)/C)+2; h=int((max(ys)-y0)/C)+2
    Xg,Yg=np.meshgrid(x0+(np.arange(w)+.5)*C,y0+(np.arange(h)+.5)*C); L=np.zeros((h,w),bool)
    r=lambda a,b,d,f:(Xg>=a-1e-6)&(Xg<=d+1e-6)&(Yg>=b-1e-6)&(Yg<=f+1e-6); X=lambda v:(v-OX)/e; Y=lambda v:(v-OY)/e
    for _,a,b,d,f in p['pf']: L|=r(X(a),Y(b),X(d),Y(f))
    W=np.zeros_like(L)
    for a,b,d,f in i['seg']: W|=r(min(a,d)-t,min(b,f)-t,max(a,d)+t,max(b,f)+t)
    for q in p.get('g',[])+p.get('m',[]): W|=r(min(X(q[0]),X(q[2]))-t-.1,min(Y(q[1]),Y(q[3]))-t-.1,max(X(q[0]),X(q[2]))+t+.1,max(Y(q[1]),Y(q[3]))+t+.1)
    for k,a,b,d,f in i['ab']:
        if k in 'dv':
            fora=k=='d' and any(abs(a-q[0])<.01 and abs(b-q[1])<.01 for q in i['ext'])
            if not fora:
                m=.1; hz=b==f; W&=~r(min(a,d)+(m if hz else -.5),min(b,f)+(-.5 if hz else m),max(a,d)-(m if hz else -.5),max(b,f)-(-.5 if hz else m))
                if k=='v': W|=r(min(a,d)+0,min(b,f)-.1,(a+d)/2-.1,max(b,f)+.1) if 0 else np.zeros_like(W)
    for m in p['mo']:
        if m[3] and m[0] not in('tapr','tapq','tapc','box') and not (m[0][:3]=='esc'): f_=.03 if m[0] in('sofae','polt','redb','pufe') else .12; W|=r(X(m[1])-f_,Y(m[2])-f_,X(m[3])+f_,Y(m[4])+f_)
        if m[0]=='planta': W|=r(X(m[1])-.2,Y(m[2])-.2,X(m[1])+.2,Y(m[2])+.2)
        if m[0]=='esc1': W|=r(X(473),Y(960),X(770),Y(1172))
        if m[0]=='esc2': W|=r(X(790),Y(557),X(920),Y(1010))
    G=L&~W; lab=np.zeros(G.shape,int); n_=0; q0=[]
    from collections import deque
    for s in zip(*np.nonzero(G)):
        if lab[s]: continue
        n_+=1; Q=deque([s]); lab[s]=n_; q=0
        while Q:
            a,b=Q.popleft(); q+=1
            for u,v in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                if 0<=u<h and 0<=v<w and G[u,v] and not lab[u,v]: lab[u,v]=n_; Q.append((u,v))
        q0.append(q)
    k=1+int(np.argmax(q0)); F=lab==k; R=[]
    for nm,md,a,b,c,d in K[n]:
        x,y=X(a),Y(b); D=np.where(F,(Xg-x)**2+(Yg-y)**2,1e9); j=np.unravel_index(D.argmin(),D.shape); 
        if D.min()>.5: print('  longe',n,nm,round(D.min()**.5,2))
        R.append([nm,md,round(float(Xg[j]),2),round(float(Yg[j]),2),round(X(c),2),round(Y(d),2)])
    bits=np.packbits(F.reshape(-1),bitorder='little'); print(n,'andavel m2',round(F.sum()*C*C,1),'ilhas',sorted(q0)[-4:]); return dict(nx=w,ny=h,x0=round(x0,3),y0=round(y0,3),g=base64.b64encode(bits.tobytes()).decode(),r=R)
if __name__=='__main__':
    from aptos import monta
    for n in P: nav(n,monta(n)[1])
