import json,math,glob,collections,unicodedata
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import linemerge
LA0,LO0=-23.4925,-47.445; KX=111320*math.cos(math.radians(LA0))*1.0012; KY=110750.
xy=lambda la,lo:((lo-LO0)*KX,-(la-LA0)*KY); lim=Polygon(json.load(open('lim.json')))
R=json.loads(json.load(open(glob.glob('/tmp/claude-tool-results/*/mcp-Firecrawl-blob-1798730460029*.json')[0]))['rawHtml'])['elements']; N={e['id']:e['tags']['name'] for e in R}
W=collections.defaultdict(list); ok=0
for f in('ruas.e.json','av.e.json'):
    for e in json.load(open(f)):
        n=N.get(e['id']) or e.get('tags',{}).get('name')
        if not n or len(e['geometry'])<2: continue
        ok+=1; W[n].append(LineString([xy(p['lat'],p['lon']) for p in e['geometry']]))
nomes=[];L=[]
for n,ls in sorted(W.items()):
    m=linemerge(ls) if len(ls)>1 else ls[0]; g=list(m.geoms) if hasattr(m,'geoms') else [m]; t=min(60,len(n)*2.0); P=[]
    for l in sorted(g,key=lambda l:-l.length):
        if l.length<max(28,t*.55): continue
        k=max(1,round(l.length/230))
        for i in range(k):
            s=l.length*(i+.5)/k; a=l.interpolate(max(0,s-t/2)); b=l.interpolate(min(l.length,s+t/2)); x,z=(a.x+b.x)/2,(a.y+b.y)/2; c=l.interpolate(s)
            if math.hypot(c.x-x,c.y-z)>3.4 or not lim.contains(Point(x,z)): # curva: procura trecho mais reto
                best=None
                for q in range(-6,7):
                    s2=s+q*12
                    if s2<t/2 or s2>l.length-t/2: continue
                    a2,b2,c2=l.interpolate(s2-t/2),l.interpolate(s2+t/2),l.interpolate(s2); d=math.hypot(c2.x-(a2.x+b2.x)/2,c2.y-(a2.y+b2.y)/2)
                    if best is None or d<best[0]: best=(d,a2,b2)
                if best is None or best[0]>3.4: continue
                a,b=best[1:]; x,z=(a.x+b.x)/2,(a.y+b.y)/2
            if not lim.contains(Point(x,z)) or any(math.hypot(x-u,z-v)<75 for u,v,_ in P): continue
            P.append((round(x),round(z),round(math.degrees(math.atan2(b.y-a.y,b.x-a.x))%180)))
    if P: L.append([len(nomes)]+[v for p in P for v in p]); nomes.append(n)
print('trechos com nome',ok,'ruas',len(nomes),'letreiros',sum((len(l)-1)//3 for l in L))
C=['Escolas','Farmácias','Academias','Shoppings','Mercados','Saúde','Padarias','Restaurantes','Bancos','Postos','Igrejas','Pet shops','Construção','Segurança']
def cat(t):
    a,s,h,l=t.get('amenity',''),t.get('shop',''),t.get('healthcare',''),t.get('leisure','')
    if a=='pharmacy' or h=='pharmacy': return 1
    if a in('school','kindergarten','college','university'): return 0
    if l in('fitness_centre','sports_centre'): return 2
    if s in('mall','department_store'): return 3
    if s in('supermarket','convenience','greengrocer','butcher') or a=='marketplace': return 4
    if s=='bakery': return 6
    if a in('restaurant','fast_food','cafe','bar'): return 7
    if a=='bank': return 8
    if a=='fuel': return 9
    if a=='place_of_worship': return 10
    if s=='pet' or a=='veterinary': return 11
    if s in('hardware','doityourself'): return 12
    if a in('police','fire_station'): return 13
    if a in('hospital','clinic','doctors','dentist') or h: return 5
S=[];v=set()
for e in json.load(open('poi2.json')):
    k=cat(e['tags']); q=e.get('center',e); 
    if k is None or 'lat' not in q: continue
    x,z=xy(q['lat'],q['lon']); n=e['tags']['name'].strip()[:44]; c=(n.lower(),round(x/60),round(z/60))
    if c in v or not lim.contains(Point(x,z)): continue
    v.add(c); S.append([k,n,round(x),round(z)])
print('locais',len(S),collections.Counter(C[s[0]] for s in S)); json.dump({'n':nomes,'r':L,'c':S},open('cid/nomes.json','w'),ensure_ascii=False,separators=(',',':'))
