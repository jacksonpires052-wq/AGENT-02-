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
