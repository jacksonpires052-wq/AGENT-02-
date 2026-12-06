# Puxa TODAS as fotos de cada imovel (Mundo House venda e aluguel, AE ultimos 12 meses) e grava public/fotos/NN.json {codigo: [fotos]}
import re, json, os, time, urllib.request, concurrent.futures as cf
UA = {'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36'}
PUB = os.path.expanduser('~/site-jackson/public/')
MB = 'https://cdn.vistahost.com.br/mundohou/vista.imobi/fotos/'
AEP = 'https://axvliw1bcpyx.objectstorage.sa-vinhedo-1.oci.customer-oci.com/n/axvliw1bcpyx/b/ksi/o/'
def get(u, tent=3):
    for t in range(tent):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8','ignore')
        except Exception: time.sleep(1+t*2)
    return ''
def ler(n):
    try: return json.load(open(PUB+n))
    except Exception: return []
out = {}
# AE Patrimonio (so o que ja esta no site: ultimos 12 meses)
def ae1(i):
    c = re.sub(r'\D','',str(i.get('c'))); h = get(f'https://aepatrimonio.com.br/imovel/{c}/x/'); L = []
    for f in re.findall(r'"Foto":"((?:[^"\\]|\\.)*)"', h):
        f = json.loads('"'+f+'"')
        if f.startswith('http'):
            f = '~'+f[len(AEP):] if f.startswith(AEP) else f
            if f not in L: L.append(f)
    return 'AE'+c, L
ae = ler('ae.json')
with cf.ThreadPoolExecutor(12) as ex:
    for k,(c,L) in enumerate(ex.map(ae1, ae)):
        if L: out[c] = L
        if k % 300 == 0: print('ae', k, '/', len(ae), flush=True)
print('AE com fotos:', sum(1 for c in out if c.startswith('AE')), flush=True)
# Mundo House (venda e aluguel)
mh = {str(i['c']): i for i in ler('mundo.json') + ler('aluguel.json')}
slug = {}
def pag(a):
    fin, p = a
    u = f'https://mundohouse.com.br/busca?finalidade={fin}&page={p}' if fin else f'https://mundohouse.com.br/busca?page={p}'
    return re.findall(r'/imovel/([a-z0-9-]+?-(\d+))(?=["/?\\])', get(u))
with cf.ThreadPoolExecutor(12) as ex:
    for res in ex.map(pag, [('',p) for p in range(1,260)] + [('Aluguel',p) for p in range(1,60)]):
        for s, c in res: slug.setdefault(c, s)
print('slugs', len(slug), 'de', len(mh), flush=True)
RX = re.compile(re.escape(MB) + r'([^"\\\s?<>]+?\.(?:jpe?g|png|webp))', re.I)
def mh1(c):
    s = slug.get(c)
    if not s: return c, []
    h = get(f'https://mundohouse.com.br/imovel/{s}').replace('\\/', '/').replace('\\"', '"')
    ja = [re.sub(r'_p(\.\w+)$', r'\1', f) for f in (mh[c].get('f') or []) if not f.startswith('http')]
    # 1) fotos da galeria do proprio imovel (campo "Foto"); 2) se nao achar, so as da mesma pasta das que ja temos
    cand = re.findall(r'"Foto"\s*:\s*"' + re.escape(MB) + r'([^"]+)"', h)
    if not cand:
        pastas = {f.rsplit('/',1)[0] for f in ja if '/' in f}
        cand = [f for f in RX.findall(h) if pastas and f.rsplit('/',1)[0] in pastas]
    L = []
    for f in ja + cand:
        f = re.sub(r'_p(\.\w+)$', r'\1', f)
        if f not in L: L.append(f)
    return c, L if len(L) > len(ja) else []
with cf.ThreadPoolExecutor(12) as ex:
    for k,(c,L) in enumerate(ex.map(mh1, list(mh))):
        if L: out[c] = L
        if k % 300 == 0: print('mh', k, '/', len(mh), flush=True)
# compara com o que ja tinha
antes = sum(len(i.get('f') or []) for i in ae) + sum(len(i.get('f') or []) for i in mh.values())
pasta = lambda f: f.rsplit('/', 1)[0]
for c in list(out): out[c] = [f for f in out[c] if pasta(f) == pasta(out[c][0])]
print('fotos antes:', antes, '| agora:', sum(len(v) for v in out.values()), '| imoveis:', len(out), flush=True)
os.makedirs(PUB+'fotos', exist_ok=True)
sh = {}
for c,L in out.items():
    n = re.sub(r'\D','',c); sh.setdefault(n[-2:].zfill(2), {})[c] = L
for k,v in sh.items(): json.dump(v, open(PUB+f'fotos/{k}.json','w'), ensure_ascii=False, separators=(',',':'))
print('arquivos', len(sh)); print('FIM_FOTOS')
