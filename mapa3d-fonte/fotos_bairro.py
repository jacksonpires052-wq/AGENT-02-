# pagina de compartilhar de cada bairro, com foto propria (previa no WhatsApp). Fotos tiradas do proprio mapa no PC. uso: fotos_bairro.py lista.json  ([[nome, arquivo]...])
import json,sys,os,re,unicodedata,html,glob
from PIL import Image,ImageDraw,ImageFont
M='../mapa3d/'; F=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if f.endswith('LiberationSans-Bold.ttf')][0]; ft=lambda s:ImageFont.truetype(F,s)
slug=lambda s:re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()).strip('-')
C=json.load(open(M+'cidade/cidade.json')); N=[b[0] for b in C['b']]; V=json.load(open(M+'cidade/imoveis.json'))['v']; S=[]
for n,a in json.load(open(sys.argv[1])):
    i=N.index(n); q=len(V.get(str(i),[])); s=slug(n); S.append(s); d=M+'b/'+s; os.makedirs(d,exist_ok=True)
    im=Image.open(a).convert('RGB').crop((0,50,1200,680)); g=Image.new('L',(1,630)); [g.putpixel((0,y),max(0,min(215,int((y-400)*1.15)))) for y in range(630)]; im.paste(Image.new('RGB',im.size,(9,14,20)),(0,0),g.resize(im.size)); w=ImageDraw.Draw(im)
    z=64
    while w.textlength(n,font=ft(z))>1080: z-=3
    w.text((48,500),n,font=ft(z),fill='#ffffff',anchor='ls'); w.text((48,552),(f'{q} imóveis anunciados' if q>1 else 'Sorocaba em 3D')+' · veja o bairro em 3D',font=ft(30),fill='#f2bf4a',anchor='ls'); w.text((48,596),'Jackson Pires · CRECI 323400 · jacksonpires.com',font=ft(22),fill='#d5dde5',anchor='ls'); w.text((1184,618),'Imagem: Esri e OpenStreetMap',font=ft(13),fill='#aab4be',anchor='rs')
    im.save(d+'/f.jpg',quality=80,optimize=True,progressive=True); t=html.escape(f'{n}, Sorocaba, em 3D'); x=html.escape((f'{q} imóveis anunciados, escolas' if q>1 else 'Escolas, ruas')+f' e como é o {n} visto de cima. Toque e entre no mapa.')
    open(d+'/index.html','w').write(f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><meta name="description" content="{x}"><meta property="og:type" content="website"><meta property="og:title" content="{t}"><meta property="og:description" content="{x}"><meta property="og:image" content="__H__/b/{s}/f.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:url" content="__H__/b/{s}/"><meta property="og:locale" content="pt_BR"><meta name="twitter:card" content="summary_large_image"><script>location.replace("../../cidade/#bairro={s}")</script><meta http-equiv="refresh" content="1;url=../../cidade/#bairro={s}"></head><body style="background:#111820;color:#fff;font-family:system-ui;padding:40px"><a style="color:#f2bf4a" href="../../cidade/#bairro={s}">Abrir {html.escape(n)} no mapa 3D</a></body></html>')
open(M+'b/lista.txt','w').write('\n'.join(S)+'\n'); p=M+'cidade/cidade.js'; j=open(p).read()
a="u=base?base+(k===2?"; assert j.count(a)==1
j=j.replace(a,"u=base&&k!==2&&/*fb*/'"+' '.join(S)+"'.split(' ').includes(slug(b.n))?new URL('../b/'+slug(b.n)+'/',location.href).href:base?base+(k===2?"); open(p,'w').write(j); print(len(S),sum(os.path.getsize(M+f'b/{s}/f.jpg') for s in S)//1024,'KB')
