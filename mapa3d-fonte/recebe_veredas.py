# encaixa veredas-3d.zip (caderno veredas.ipynb): limpa o chuvisco, acerta as cores do predio e poe nas pastas. uso: recebe_veredas.py veredas-3d.zip
import sys,zipfile,os,shutil,subprocess,tempfile,json,numpy as np
from PIL import Image
D=tempfile.mkdtemp(); Z=zipfile.ZipFile(sys.argv[1]); Z.extractall(D,[n for n in Z.namelist() if '..' not in n and n.split('/')[0] in('lanc','dentro') and n.rsplit('.',1)[-1] in('webp','bin','json')])
# cor fica no .bin, separada da luz: troca sem recalcular
TR={(.72,.60,.485):(.665,.595,.53),(.72,.615,.505):(.665,.605,.545),(.555,.43,.355):(.49,.415,.375),(.815,.78,.705):(.80,.785,.75),(.79,.75,.675):(.775,.76,.725),(.46,.37,.31):(.40,.35,.325),(.64,.50,.41):(.57,.49,.44),(.58,.47,.40):(.52,.46,.425),(.84,.80,.72):(.83,.815,.775),(.19,.20,.44):(.22,.23,.37)}
def cores(f):
    b=bytearray(open(f,'rb').read()); n=int.from_bytes(b[:4],'little'); h=json.loads(b[4:4+n]); nv=h['nv']; o=4+n+(nv*6+3)//4*4+nv*4; c=np.frombuffer(bytes(b[o:o+nv*4]),np.uint8).reshape(-1,4).copy(); w=c[:,:3].astype(int); t=0
    for a,z in TR.items(): m=(np.abs(w-np.round(np.array(a)*255))<=1).all(1); c[m,:3]=np.round(np.array(z)*255); t+=int(m.sum())
    b[o:o+nv*4]=c.tobytes(); open(f,'wb').write(b); print('cor',os.path.basename(f),t,'de',nv)
def limpa(e,s): Image.open(e).convert('RGB').save(D+'/a.png'); subprocess.run(['python3','limpa_luz.py',D+'/a.png',D+'/b.png'],check=True,stdout=subprocess.DEVNULL); Image.open(D+'/b.png').save(s,quality=85,method=6)
o=D+'/lanc/vere'; d='../mapa3d/lanc/vere'; os.makedirs(d,exist_ok=True)
for f in sorted(os.listdir(o)):
    if f[0] in 'tl' and f.endswith('.webp'): limpa(f'{o}/{f}',f'{d}/{f}')
    else: shutil.copy(f'{o}/{f}',d)
for f in ('torre.bin','lazer.bin'): cores(f'{d}/{f}')
for k in ('ve1','ve2'): shutil.copy(f'{D}/dentro/ap_{k}.bin','../mapa3d/dentro'); limpa(f'{D}/dentro/ap_{k}.webp',f'../mapa3d/dentro/ap_{k}.webp')
print({f:os.path.getsize(f'{d}/{f}')//1024 for f in sorted(os.listdir(d))})
