# Junta as descricoes dos anuncios (AE Patrimonio e Mundo House) e grava public/desc/NN.json {codigo: texto}
# A descricao completa da Mundo House vem de ~/mh_desc.json, que o fotos.py acabou de guardar.
# Se esse arquivo nao existir ou estiver velho, abre as paginas de novo.
import re, json, os, sys, time, urllib.request, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from texto import limpa
UA = {'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36'}
PUB = os.path.expanduser('~/site-jackson/public/')
def get(u, tent=3):
    for t in range(tent):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8','ignore')
        except Exception: time.sleep(1+t*2)
    return ''
def ler(n):
    try: return json.load(open(PUB+n))
    except Exception: return []
out = {}
def guarda(c, t):
    t = limpa(t)
    if len(t) >= 30: out[c] = t
# AE
ae = ler('ae.json')
def ae1(i):
    c = re.sub(r'\D','',str(i.get('c')))
    h = get(f'https://aepatrimonio.com.br/imovel/{c}/x/')
    m = re.search(r'"DescricaoWeb":("(?:[^"\\]|\\.)*")', h)
    d = json.loads(m.group(1)) if m else ''
    if len(d) < 30:
        m2 = re.search(r'"Descricao":("(?:[^"\\]|\\.)*")', h)
        if m2: d = json.loads(m2.group(1))
    return 'AE'+c, d
with cf.ThreadPoolExecutor(12) as ex:
    for k,(c,d) in enumerate(ex.map(ae1, ae)):
        guarda(c, d)
        if k % 300 == 0: print('ae', k, len(out), flush=True)
# Mundo House (venda e aluguel)
mh = {str(i['c']): i for i in ler('mundo.json') + ler('aluguel.json')}
guardado = os.path.expanduser('~/mh_desc.json')
pronto = {}
if os.path.exists(guardado) and time.time() - os.path.getmtime(guardado) < 6 * 3600:
    try: pronto = json.load(open(guardado))
    except Exception: pronto = {}
if len(pronto) >= len(mh) * 0.5:
    for c in mh:
        if pronto.get(c): guarda(c, pronto[c])
    print('mh pelo fotos.py:', sum(1 for c in mh if c in out), 'de', len(mh), flush=True)
else:
    slug = {}
    def pag(p): return re.findall(r'/imovel/([a-z0-9.-]+?-(\d+))(?=["/?\\])', get(f'https://mundohouse.com.br/busca?page={p}'))
    with cf.ThreadPoolExecutor(12) as ex:
        for res in ex.map(pag, range(1, 260)):
            for s, c in res: slug.setdefault(c, s)
    print('slugs', len(slug), flush=True)
    def mh1(c):
        s = slug.get(c)
        if not s: return c, ''
        h = get(f'https://mundohouse.com.br/imovel/{s}')
        d = re.search(r'>Descri[cç][aã]o</h\d>\s*<div[^>]*>\s*<p[^>]*>(.*?)</p>', h, re.S)
        if d: return c, d.group(1)
        cands = re.findall(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', h)
        return c, max(cands, key=len) if cands else ''
    with cf.ThreadPoolExecutor(12) as ex:
        for k,(c,d) in enumerate(ex.map(mh1, list(mh))):
            guarda(c, d)
            if k % 300 == 0: print('mh', k, len(out), flush=True)
os.makedirs(PUB+'desc', exist_ok=True)
if len(out) < 0.3 * max(1, len(mh) + len(ae)):
    print('AVISO: vieram poucas descricoes (%d). Mantive as que ja estavam no site.' % len(out)); print('FIM_DESC'); sys.exit(0)
sh = {}
for c,t in out.items():
    n = re.sub(r'\D','',c); sh.setdefault(n[-2:].zfill(2), {})[c] = t
# apaga os arquivos antigos para nao sobrar descricao de imovel que ja saiu
for f in os.listdir(PUB+'desc'):
    if re.fullmatch(r'\d\d\.json', f): os.remove(PUB+'desc/'+f)
for k,v in sh.items(): json.dump(v, open(PUB+f'desc/{k}.json','w'), ensure_ascii=False, separators=(',',':'))
print('descricoes', len(out), 'arquivos', len(sh)); print('FIM_DESC')
