import json,re,io,requests,concurrent.futures as cf
from PIL import Image,ImageDraw
S='https://www.jacksonpires.com/'
w=requests.get(S+'wd.json',timeout=60).json(); w=w if isinstance(w,list) else list(w.values())[0]
print(json.dumps(w[0],ensure_ascii=False)[:1500])
feitos=json.dumps(json.load(open('dados/postados.json')))+open('aprovacao/descartadas.txt').read()
def num(v):
    try: return float(v)
    except Exception: return float(re.sub(r'[^\d]','',str(v)) or 0)
C=[]
for i in w:
    t=json.dumps(i,ensure_ascii=False)
    precos=[num(v) for k,v in i.items() if k in('v','p','preco','valor','venda','vl')]
    f=i.get('f') or []
    if str(i.get('c')) in feitos or len(f)<8: continue
    C.append(i)
import os,datetime
os.makedirs('estoque',exist_ok=True)
_e=[x['codigo'] for x in json.load(open('estoque/estoque.json'))] if os.path.exists('estoque/estoque.json') else []
json.dump({'data':datetime.datetime.utcnow().isoformat(timespec='minutes')+'Z','precos':{str(i['c']):num(i.get('v')) for i in w if str(i.get('c')) in _e}},open('estoque/site.json','w'),indent=0)
json.dump(C,open('amostras/vitrine/todos.json','w'),ensure_ascii=False)
print(len(w),len(C))


# todas as fotos dos escolhidos, 2 imoveis por folha
import os
D={i['c']:i for i in w}
if 'NOVOS' in open('amostras/vitrine/pedido.txt').read():
    jt=set(os.listdir('tratadas'))|set(open('estoque/recusados.txt').read().split())
    N=[i for i in C if 200000<=num(i.get('v'))<=600000 and len(i['f'])>=10 and i['c'] not in jt and 'Sorocaba' in str(i.get('ci')) and re.fullmatch(r'WD\d+',i['c'])]
    N.sort(key=lambda i:-int(i['c'][2:])); L=[i['c'] for i in N[:40]]
    json.dump([{k:v for k,v in i.items() if k!='f'}|{'fotos':len(i['f'])} for i in N[:120]],open('amostras/vitrine/novos.json','w'),ensure_ascii=False,indent=0)
else: L=json.load(open('amostras/vitrine/escolhidos.json'))
def baixa(u):
    try: a=Image.open(io.BytesIO(requests.get(u,timeout=40).content)); from PIL import ImageOps; a=ImageOps.exif_transpose(a).convert('RGB'); a.thumbnail((225,225)); return a
    except Exception as e: print(e); return Image.new('RGB',(200,150))
import glob,os
for f in glob.glob('amostras/vitrine/folha-*.jpg'): os.remove(f)
def pega(c): return c,[baixa(u) for u in D[c]['f'][:32]]
with cf.ThreadPoolExecutor(10) as ex: R=list(ex.map(pega,[c for c in L if c in D]))
for s in range(0,len(R),2):
    V=Image.new('RGB',(8*230,2*(4*230+30)),'white'); d=ImageDraw.Draw(V)
    for j,(c,fs) in enumerate(R[s:s+2]):
        y0=j*(4*230+30); d.text((4,y0+3),f"{c} R${D[c]['v']} {len(D[c]['f'])} fotos",fill='black',font_size=22)
        for k,a in enumerate(fs):
            x,y=(k%8)*230,y0+30+(k//8)*230; V.paste(a,(x,y)); d.rectangle((x,y,x+34,y+24),fill='red'); d.text((x+4,y+1),str(k+1),fill='white',font_size=20)
    V.save(f'amostras/vitrine/folha-{s//2+1:02d}.jpg',quality=80)
