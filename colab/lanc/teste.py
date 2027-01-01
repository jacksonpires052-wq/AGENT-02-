import sys; sys.path[:0]=['/home/claude/sj/colab/lanc','/home/claude/sj/colab/creta']
import lanc as L,alteza,time
from motor import *
for k in (sys.argv[1:] or L.P):
    t=time.time(); l=L.P[k](); r=[]
    for n,c in (('torre',l.torre),('lazer',l.laz)):
        UV=[np.zeros(x[0].shape[:2]+(2,)) for x in c.R]; V,N,C,U,I,g=malha(c,UV); r.append((n,len(c.R),len(V),len(I)))
    print(k,'blocos/torres',len(l.T),r,'area',round(L.Polygon(l.terr).area),'centro',[round(v) for v in l.o],'g',round(l.g,1),{a:len(b) for a,b in l.I.items()},'%.1fs'%(time.time()-t))
