# ponteio de viola original para a rodoviaria (composicao feita aqui, sem copiar musica nenhuma). Gera mapa3d/dentro/viola.mp3
import numpy as np,subprocess,random
SR=32000; B=60/92; rd=random.Random(12); ng=np.random.default_rng(4)
def corda(f,d,v,br=.5):
    n=int(SR*d); p=max(2,int(SR/f-.5)); b=ng.uniform(-1,1,p); k=max(1,int(4-3*br)); b=np.convolve(np.r_[b,b],np.ones(k)/k,'same')[:p]; b-=b.mean(); o=np.zeros(n); o[:p]=b; g=.9965 if f>200 else .9978
    i=p
    while i<n: m=min(p,n-i); a=o[i-p:i-p+m]; c=np.r_[o[i-p-1] if i-p>0 else 0,a[:-1]]; o[i:i+m]=g*.5*(a+c); i+=m
    return o*v*np.minimum(1,np.arange(n)/40)*np.minimum(1,(n-np.arange(n))/2400)
def par(f,d,v,br): return corda(f,d,v,br)+.55*corda(f*2.003,d,v*.6,br) if f<330 else corda(f,d,v,br)+.7*corda(f*1.0022,d,v*.7,br)   # corda dupla da viola
N=lambda m:440*2**((m-69)/12)
AC=dict(D=(50,57,62,66,69),G=(43,55,62,67,71),A=(45,57,61,64,69),Bm=(47,59,62,66,71),Em=(40,55,59,64,67),F7=(42,54,58,61,66))
A_=['D','D','Bm','G','Em','A','D','A']; B_=['G','D','Em','Bm','G','F7','Bm','A']; F=A_+A_+B_+A_; C=len(F)*4*B; T=np.zeros((int(SR*(C+5)),2))
def poe(x,t,pan): i=int(t*SR); T[i:i+len(x),0]+=x*(1-pan); T[i:i+len(x),1]+=x*pan
for c,a in enumerate(F):                                   # ponteio: baixo do polegar e dedilhado
    h=AC[a]
    for q,(i,v) in enumerate(((0,.5),(2,.22),(3,.26),(1,.3),(4,.28),(2,.2),(3,.26),(1,.22))): poe(par(N(h[i]),2.4,v*rd.uniform(.85,1.1),.45),c*4*B+q*B/2+rd.uniform(0,.012),.42)
M1=[(0,78,1.5),(1.5,81,.5),(2,79,2),(4,78,1),(5,74,1),(6,76,2),(8,74,1),(9,73,.5),(9.5,71,.5),(10,74,2),(12,71,1.5),(13.5,74,.5),(14,71,2),(16,67,1),(17,71,1),(18,76,1.5),(19.5,74,.5),(20,73,1),(21,76,1),(22,73,2),(24,74,3),(28,69,2)]
M2=[(0,83,1),(1,81,.5),(1.5,79,.5),(2,83,2),(4,81,1.5),(5.5,78,.5),(6,74,2),(8,79,1),(9,78,.5),(9.5,76,.5),(10,79,2),(12,78,1),(13,74,1),(14,71,2),(16,74,1),(17,76,.5),(17.5,78,.5),(18,79,2),(20,82,1),(21,78,1),(22,76,2),(24,78,1.5),(25.5,74,.5),(26,71,2),(28,73,1),(29,76,1),(30,81,2)]
for ini,M,te in ((8,M1,-3),(16,M2,-3),(24,M1,-3)):            # melodia em tercas, entra depois de uma volta
    for t,m,d in M:
        s=(ini*4+t)*B; poe(par(N(m-12),d*B+1.4,.42,.75),s+rd.uniform(0,.01),.6)
        lo=m-12-(4 if (m-12-4)%12 in (2,4,6,7,9,11,1) else 3); poe(par(N(lo),d*B+1.1,.22,.6),s+.012,.55)
ir=ng.normal(0,1,(int(SR*1.6),2))*np.exp(-np.arange(int(SR*1.6))/(SR*.35))[:,None]; n=len(T)+len(ir); W=np.stack([np.fft.irfft(np.fft.rfft(T[:,k],n)*np.fft.rfft(ir[:,k],n),n)[:len(T)] for k in (0,1)],1); O=T+W/np.abs(W).max()*np.abs(T).max()*.22
L=int(SR*C); O[:len(O)-L]+=O[L:]; O=O[:L]; O/=np.abs(O).max()/.9   # a cauda volta ao comeco: repete sem corte
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','highpass=f=60,loudnorm=I=-17:TP=-1.5','-ar','44100','-b:a','80k','../mapa3d/dentro/viola.mp3'],input=O.astype('<f4').tobytes(),check=True); print(round(C,1),'s')
