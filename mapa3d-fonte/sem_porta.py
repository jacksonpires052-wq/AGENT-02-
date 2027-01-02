# tira a folha das portas internas das plantas ja calculadas e alarga a passagem, sem refazer a luz. uso: sem_porta.py dentro|creta|zafira
import sys,os,json,numpy as np
T=sys.argv[1]; RZ=os.path.abspath('..'); os.chdir(RZ+'/colab/'+T); sys.path[:0]=[os.getcwd()]
import types
s=open('aptos.py').read(); a="            for cam,h0,h1 in ((0,.01,HC),(1,HC,2.08)):"; b="c.fofo(xx-.02,xx+.02,yy-.02,yy+.02,1.0,1.04,INOXC,INOX,.01)\n"; assert s.count(a)==1 and s.count(b)==1
s=s.replace(a,"            _r0=len(c.R)\n"+a).replace(b,b+"            FOLHA.append((_r0,len(c.R)))\n").replace("PORTA=False","PORTA=True;FOLHA=[]")
A=types.ModuleType('aptos'); sys.modules['aptos']=A; exec(compile(s,'aptos.py','exec'),A.__dict__)
import nav
for k in A.P:
    f=f'{RZ}/mapa3d/{T}/ap_{k}.bin'
    if not os.path.exists(f): print('sem arquivo',k); continue
    A.FOLHA.clear(); c,i=A.monta(k); pts=np.concatenate([np.asarray(r[0]).reshape(-1,3) for x,y in A.FOLHA for r in c.R[x:y]]) if A.FOLHA else np.zeros((0,3))
    B=open(f,'rb').read(); n=int.from_bytes(B[:4],'little'); h=json.loads(B[4:4+n]); o=4+n; nv=h['nv']; al=lambda v:(v+3)//4*4; P=np.frombuffer(B,'<i2',nv*3,o).reshape(-1,3).astype(int); oi=o+al(nv*6)+nv*12; W='<u4' if h['i32'] else '<u2'; I=np.frombuffer(B,W,h['ni'],oi); fim=oi+al(h['ni']*I.itemsize)
    q=np.round(pts[:,[0,2,1]]/h['s']).astype(int); S={(a+x,b_+y,d+z) for a,b_,d in q.tolist() for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1)}; m=np.array([tuple(v) in S for v in P.tolist()]); t=m[I.reshape(-1,3)].all(1); g=h['g']; lim=[x[1] for x in g]+[h['ni']]
    partes=[I.reshape(-1,3)[lim[j]//3:lim[j+1]//3][~t[lim[j]//3:lim[j+1]//3]] for j in range(len(g))]; J=np.concatenate(partes).reshape(-1).astype(W); u=0
    for j,x in enumerate(partes): g[j][1]=u; u+=len(x)*3
    h['ni']=len(J); rs=h['nav'].get('r'); h['nav']=nav.nav(k,i); H=json.dumps(h,ensure_ascii=False,separators=(',',':')).encode(); H+=b' '*(-len(H)%4); jb=J.tobytes(); jb+=b'\0'*(-len(jb)%4)
    print('  portas',len(A.FOLHA),'triangulos tirados',int(t.sum()),'esperado',sum((r[0].shape[0]-1)*(r[0].shape[1]-1)*2 for x,y in A.FOLHA for r in c.R[x:y]),'comodos iguais',[r[0] for r in rs]==[r[0] for r in h['nav']['r']])
    open(f,'wb').write(len(H).to_bytes(4,'little')+H+B[o:oi]+jb+B[fim:])
