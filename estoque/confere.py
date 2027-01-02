"""Mostra a situacao do estoque. Le dados do site gravados por vitrine.py em estoque/site.json."""
import json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); j=lambda p:json.load(open(f'{R}/{p}'))
E=j('estoque/estoque.json'); post={str(p.get('codigo')) for p in j('dados/postados.json')}
fila=[l.strip() for l in open(f'{R}/aprovacao/fila-tratada.txt') if l.strip()]
S=j('estoque/site.json') if os.path.exists(f'{R}/estoque/site.json') else None
pront=[c for c in fila if c not in post and os.path.exists(f'{R}/posts/{c}/{c}-legenda.txt')]
print('DATA DO SITE:',S and S['data']); print('FILA PRONTA:',len(pront),pront); ag=[]
for x in E:
    c=x['codigo']
    if c in post: print(c,'JA POSTADO: tirar do estoque'); continue
    if c in fila: continue
    d=j(f'tratadas/{c}/dados.json') if os.path.exists(f'{R}/tratadas/{c}/dados.json') else {}
    av=[]
    if S:
        v=S['precos'].get(c)
        if v is None: av.append('SAIU DO SITE')
        elif d and int(v)!=int(d.get('preco',0)): av.append(f"PRECO MUDOU {d.get('preco')} -> {v}")
    falta=[n for n in x['fotos'] if not os.path.exists(f'{R}/amostras/cinema/orig/{c}-{n:02d}.jpg')]
    if falta: av.append(f'FALTAM FOTOS {falta}')
    if not os.path.exists(f'{R}/tratadas/{c}/legenda.txt'): av.append('SEM LEGENDA')
    ok=not av
    if ok: ag.append(c)
    print(c,'ok' if ok else av,'| impacto' if x.get('legenda_impacto') else '| legenda antiga')
print('ESPERANDO O FLOW:',len(ag),ag); print('DIAS DE POST (3 por dia):',round((len(pront)+len(ag))/3,1))
