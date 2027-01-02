# encaixa predios-3d-parteN.zip (caderno predios.ipynb) so nas paginas separadas: mapa3d/lanc/<k>x. O mapa da cidade continua com os arquivos leves. uso: recebe_predios.py a.zip [b.zip]
import sys,zipfile,os,shutil,subprocess,tempfile,json
from PIL import Image
KS=('hort','boav','camp','apoe','dour','davo'); feitos=[]
for z in sys.argv[1:]:
    D=tempfile.mkdtemp(); Z=zipfile.ZipFile(z); Z.extractall(D,[n for n in Z.namelist() if n.split('/')[0] in KS and '..' not in n and n.rsplit('.',1)[-1] in('webp','bin','json')])
    for k in KS:
        o=f'{D}/{k}'; v=f'../mapa3d/lanc/{k}'; d=v+'x'
        if not os.path.exists(o+'/torre.bin'): continue
        os.makedirs(d,exist_ok=True); a,b=json.load(open(o+'/cena.json')),json.load(open(v+'/cena.json')); print(k,'torres iguais',a['t']==b['t'],'chao igual',a['tx']==b['tx'],'copias',{q:(len(a['i'].get(q,[])),len(b['i'].get(q,[]))) for q in set(a['i'])|set(b['i']) if len(a['i'].get(q,[]))!=len(b['i'].get(q,[]))})
        shutil.copy(v+'/cena.json' if a['t']==b['t'] and a['tx']==b['tx'] else o+'/cena.json',d)
        for f in sorted(os.listdir(o)):
            if f.endswith('.bin') or f.startswith('chao'): shutil.copy(f'{o}/{f}',d)
            elif f.endswith('.webp'): Image.open(f'{o}/{f}').convert('RGB').save(D+'/a.png'); subprocess.run(['python3','limpa_luz.py',D+'/a.png',D+'/b.png'],check=True,stdout=subprocess.DEVNULL); Image.open(D+'/b.png').save(f'{d}/{f}',quality=84,method=6)
        feitos.append(k); print('  ',{f:os.path.getsize(f'{d}/{f}')//1024 for f in sorted(os.listdir(d))})
p='../mapa3d/dentro/index.html'; h=open(p).read()
for k in feitos:
    x=f'"k":"{k}",'; y=x+f'"dir":"../lanc/{k}x/",'
    if y not in h: assert h.count(x)==1,(k,h.count(x)); h=h.replace(x,y)
open(p,'w').write(h)
m=open('../m.sh').read(); a='pb rodo; pb ifsp; pb rodop; pb ifspp\n'
if 'px(){' not in m: assert m.count(a)==1; m=m.replace(a,a+'px(){ k=$1; shift; mkdir -p public/lanc/$k; for f in cena.json torre.bin lazer.bin lazer.webp lazern.webp chao.webp chaon.webp $*; do curl -fsSL $U/lanc/$k/$f -o public/lanc/$k/$f; done; }\n')
for k in feitos:
    l=f"px {k}x "+' '.join(sorted(f for f in os.listdir(f'../mapa3d/lanc/{k}x') if f[0]=='t' and f.endswith('.webp')))+'\n'
    if l not in m: i=m.index('\n',m.index('px(){'))+1; m=m[:i]+l+m[i:]
open('../m.sh','w').write(m); print(feitos)
