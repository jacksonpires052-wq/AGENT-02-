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
json.dump(C,open('amostras/vitrine/todos.json','w'),ensure_ascii=False)
print(len(w),len(C))

L=json.load(open('amostras/vitrine/lista.json')); D={i['c']:i for i in C}
def baixa(u):
    try:
        a=Image.open(io.BytesIO(requests.get(u,timeout=40).content)).convert('RGB'); a.thumbnail((400,400)); r=max(260/a.width,190/a.height); a=a.resize((int(a.width*r)+1,int(a.height*r)+1)); x=(a.width-260)//2;y=(a.height-190)//2; return a.crop((x,y,x+260,y+190))
    except Exception as e: print(e); return Image.new('RGB',(260,190))
L=[c for c in L if c in D]
def pega(c):
    f=D[c]['f']; n=len(f); return c,[baixa(f[k]) for k in (0,1,2,n//2)]
with cf.ThreadPoolExecutor(12) as ex: R=list(ex.map(pega,L))
for s in range(0,len(R),18):
    P=R[s:s+18]; V=Image.new('RGB',(2*1050,9*215),'white'); d=ImageDraw.Draw(V)
    for j,(c,fs) in enumerate(P):
        x,y=(j%2)*1050,(j//2)*215; i=D[c]
        d.text((x+4,y+4),f"{c} R${i['v']} {i['t']} {i['br']} {i['d']}q {i['a']}m2 {len(i['f'])}f".encode('latin-1','replace').decode('latin-1'),fill='black',font_size=17)
        for k,a in enumerate(fs): V.paste(a,(x+k*261,y+25))
    V.save(f'amostras/vitrine/folha-{s//18+1}.jpg',quality=82)
