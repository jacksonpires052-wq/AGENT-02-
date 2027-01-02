# poe no mapa o melhorias-3d.zip do Colab: 4K para computador (lazer4, lazern4) e 2K para celular. uso: recebe_colab.py melhorias-3d.zip
import sys,zipfile,os,shutil,subprocess,tempfile
from PIL import Image
D=tempfile.mkdtemp(); z=zipfile.ZipFile(sys.argv[1]); N=[n for n in z.namelist() if n.split('/')[0] in('ifspp','rodop') and '..' not in n and n.rsplit('.',1)[-1] in('webp','bin','json')]; z.extractall(D,N)
for k in ('ifspp','rodop'):
    o=f'{D}/{k}'; d=f'../mapa3d/lanc/{k}'
    if not os.path.isdir(o): continue
    for f in ('lazer','lazern'):
        im=Image.open(f'{o}/{f}.webp').convert('RGB'); print(k,f,im.size); im.save(f'{D}/a.png'); subprocess.run(['python3','limpa_luz.py',f'{D}/a.png',f'{D}/b.png'],check=True); q=Image.open(f'{D}/b.png')
        if q.size[0]>2048: q.save(f'{d}/{f}4.webp',quality=84,method=6)
        q.resize((2048,2048),Image.LANCZOS).save(f'{d}/{f}.webp',quality=84,method=6)
    for f in os.listdir(o):
        if not f.startswith('lazer') or f.endswith('.bin'): shutil.copy(f'{o}/{f}',d)
    print(k,{f:os.path.getsize(f'{d}/{f}')//1024 for f in sorted(os.listdir(d))})
