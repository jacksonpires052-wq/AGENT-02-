"""Recorta em 4:5 (1080x1350) as fotos do estoque, prontas para o Flow.
uso: python3 estoque/recorta.py PASTA_SAIDA [CODIGO ...]   (sem codigo: todos)
Nome: <codigo>f1.jpg (capa) ate f9. Precisa das originais em amostras/cinema/orig/."""
import json,os,sys
from PIL import Image,ImageOps
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out=sys.argv[1]; pede=set(sys.argv[2:]); os.makedirs(out,exist_ok=True)
for x in json.load(open(f'{R}/estoque/estoque.json')):
    c=x['codigo']
    if pede and c not in pede: continue
    for k,n in enumerate(x['fotos'],1):
        p=f'{R}/amostras/cinema/orig/{c}-{n:02d}.jpg'
        if not os.path.exists(p): print('FALTA',p); continue
        a=ImageOps.exif_transpose(Image.open(p)).convert('RGB'); cx=x.get('corte',{}).get(f'{n:02d}',.5); cy=.6 if a.height>a.width*1.5 else .5
        ImageOps.fit(a,(1080,1350),Image.LANCZOS,centering=(cx,cy)).save(f'{out}/{c.lower()}f{k}.jpg',quality=92)
    print('ok',c,len(x['fotos']))
