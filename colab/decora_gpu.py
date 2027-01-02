# decoracao de todos os apartamentos na placa de video (Colab). Roda numa celula: exec(urlopen(...).read())
import os,subprocess,time,glob,urllib.request as u
def sh(c): return subprocess.run(c,shell=True,capture_output=True,text=True)
print(sh('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader').stdout or 'SEM PLACA')
R='https://raw.githubusercontent.com/jacksonpires052-wq/AGENT-02-/site-jackson-imagens/colab/'
def pega(d,p,L):
    os.makedirs(d,exist_ok=True)
    for f in L: open(d+'/'+f.split('/')[-1]+'.py','wb').write(u.urlopen(u.Request(R+(f if '/' in f else p+'/'+f)+'.py?t=%d'%time.time(),headers={'User-Agent':'creta'}),timeout=60).read())
pega('/content/dec/dentro','dentro',('motor','assa','plantas','aptos','nav','decora','aps'))
for d in ('creta','zafira'): pega('/content/dec/'+d,d,('motor','assa','plantas','aptos','nav','comodos','fora','decora','dentro/aps'))
B=glob.glob('/content/blender-*/blender'); assert B,'sem blender: rode antes a celula da rodoviaria'
t=time.time()
import sys
for d in (sys.argv[1:] or ('dentro','creta','zafira')):
    sh(f'rm -rf /content/dec/{d}/lib'); sh(f'cp -r /content/creta/lib /content/dec/{d}/lib'); p=subprocess.Popen(f'{B[0]} -b --python aps.py -- 2048 512 /content/saidec/{d}',shell=True,cwd='/content/dec/'+d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); L=[]
    for l in p.stdout:
        L.append(l)
        if 'PRONTO' in l or 'Error' in l: print(round(time.time()-t),d,l.strip(),flush=True)
    if not any('PRONTO' in l for l in L): print(''.join(L)[-2500:])
sh('cd /content/saidec; rm -f ../decoracao.zip; zip -q -r ../decoracao.zip .'); print('FIM',os.path.getsize('/content/decoracao.zip')//1024,'KB')
from google.colab import files; files.download('/content/decoracao.zip')
