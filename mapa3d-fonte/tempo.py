# tempo de carro de cada bairro para todos os outros, pelas ruas do OpenStreetMap, sem transito. Gera cid/tempo.bin (628x628, 1 byte = minutos)
import json,math,collections,numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.spatial import cKDTree
KX=111320*math.cos(math.radians(23.4925))*1.0012; KY=110750; f=lambda lo,la:((lo+47.445)*KX,-(la+23.4925)*KY)
V={'motorway':95,'motorway_link':50,'trunk':75,'trunk_link':45,'primary':42,'primary_link':35,'secondary':36,'tertiary':30}
N={};I=[];J=[];W=[]
def no(p):
    k=(round(p['lat'],6),round(p['lon'],6)); return N.setdefault(k,len(N))
for fn in ('av.e.json','ruas.e.json'):
    for e in json.load(open(fn)):
        v=V.get(e.get('tags',{}).get('highway'),22)/3.6*.9; g=e.get('geometry') or []
        for a,b in zip(g,g[1:]):
            if a and b: i,j=no(a),no(b); d=max(.01,math.dist(f(a['lon'],a['lat']),f(b['lon'],b['lat']))/v); I+=[i,j];J+=[j,i];W+=[d,d]
X=np.array([f(k[1],k[0]) for k in N]); n=len(N); D={}
for i,j,w in zip(I,J,W): D[(i,j)]=min(w,D.get((i,j),1e9))
G=csr_matrix((list(D.values()),([k[0] for k in D],[k[1] for k in D])),(n,n)); nc,co=connected_components(G,False); ok=np.where(co==np.bincount(co).argmax())[0]; kt=cKDTree(X[ok])
c=json.load(open('cid/cidade.json')); B=c['b']; P=np.array([(b[1],b[2]) for b in B],float); q=ok[kt.query(P)[1]]; T=dijkstra(G,indices=q)[:,q]
M=np.clip(np.round(T/60+1.5),1,250).astype('u1'); 
for k in range(len(B)): M[k,k]=max(2,min(8,round(math.sqrt(1)*3)))
M.tofile('cid/tempo.bin'); nm=[b[0] for b in B]; g=lambda a,b:int(M[nm.index(a),nm.index(b)])
print(M.shape,'media',M.mean().round(1),'max',M.max()); print('Campolim-Centro',g('Parque Campolim','Centro') if 'Centro' in nm else '', 'ja no mapa',c['tm'][nm.index('Parque Campolim')], 'simetria',np.abs(M.astype(int)-M.T).max()); print([x for x in nm if x in('Éden','Centro','Zona Industrial')], [x for x in nm if 'ndustrial' in x])
