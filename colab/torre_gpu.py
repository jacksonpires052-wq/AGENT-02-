# lancamentos por fora na placa de video (Colab). uso: %run torre_gpu.py itav [rodo ...]
import os,subprocess,time,glob,sys,urllib.request as u
def sh(c): return subprocess.run(c,shell=True,capture_output=True,text=True)
R='https://raw.githubusercontent.com/jacksonpires052-wq/AGENT-02-/site-jackson-imagens/colab/'
def pega(d,p,L):
    os.makedirs(d,exist_ok=True)
    for f in L: open(d+'/'+f+'.py','wb').write(u.urlopen(u.Request(R+p+'/'+f+'.py?t=%d'%time.time(),headers={'User-Agent':'creta'}),timeout=60).read())
pega('/content/lanc','lanc',('lanc','alteza','publico','tudo')); pega('/content/creta','creta',('motor','plantas','fora','assa'))
B=glob.glob('/content/blender-*/blender'); assert B,'sem blender: rode antes a celula da rodoviaria'
Q=' '.join(sys.argv[1:]); t=time.time(); sh('rm -rf /content/saidat'); p=subprocess.Popen(f'{B[0]} -b --python tudo.py -- 4096 384 /content/saidat {Q}',shell=True,cwd='/content/lanc',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); L=[]
for l in p.stdout:
    L.append(l)
    if 'media' in l or 'PRONTO' in l or 'Error' in l: print(round(time.time()-t),l.strip(),flush=True)
if not any('PRONTO' in l for l in L): print(''.join(L)[-2500:])
sh('cd /content/saidat; rm -f ../torres-3d.zip; zip -q -r ../torres-3d.zip .'); print('FIM',os.path.getsize('/content/torres-3d.zip')//1024,'KB')
from google.colab import files; files.download('/content/torres-3d.zip')
