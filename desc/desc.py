# Puxa as descricoes dos anuncios (AE Patrimonio e Mundo House) e grava public/desc/NN.json {codigo: texto}
import re, json, os, time, html, urllib.request, concurrent.futures as cf
UA = {'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36'}
PUB = os.path.expanduser('~/site-jackson/public/')
def get(u, tent=3):
    for t in range(tent):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8','ignore')
        except Exception: time.sleep(1+t*2)
    return ''
RUIM = re.compile(r'(\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4})|creci|patrim[oô]nio|mundo\s*house|whats|https?://|www\.|@|ligue|telefone|contato|imobili[aá]ria', re.I)
def limpa(t):
    t = html.unescape(t or '')
    t = re.sub(r'<br\s*/?>', '\n', t, flags=re.I); t = re.sub(r'<[^>]+>', ' ', t)
    t = t.replace('\r', '\n')
    linhas = []
    for l in t.split('\n'):
        l = re.sub(r'[ \t]+', ' ', l).strip()
        if not l: 
            if linhas and linhas[-1] != '': linhas.append('')
            continue
        if RUIM.search(l): continue
        linhas.append(l)
    return '\n'.join(linhas).strip()[:3000]
out = {}
def guarda(c, t):
    t = limpa(t)
    if len(t) >= 30: out[c] = t
# AE
ae = json.load(open(PUB+'ae.json'))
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
# Mundo House
mh = json.load(open(PUB+'mundo.json'))
slug = {}
def pag(p): return re.findall(r'/imovel/([a-z0-9.-]+?-(\d+))(?=["/?])', get(f'https://mundohouse.com.br/busca?page={p}'))
with cf.ThreadPoolExecutor(12) as ex:
    for res in ex.map(pag, range(1, 200)):
        for s, c in res: slug.setdefault(c, s)
print('slugs', len(slug), flush=True)
def mh1(i):
    c = str(i['c']); s = slug.get(c)
    if not s: return c, ''
    h = get(f'https://mundohouse.com.br/imovel/{s}'); u = h.replace('\\"', '"').replace('\\n', '\n')
    cands = re.findall(r'"Descricao(?:Web)?":"(.*?)","', u) + re.findall(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', h)
    return c, max(cands, key=len) if cands else ''
with cf.ThreadPoolExecutor(12) as ex:
    for k,(c,d) in enumerate(ex.map(mh1, mh)):
        guarda(c, d)
        if k % 300 == 0: print('mh', k, len(out), flush=True)
os.makedirs(PUB+'desc', exist_ok=True)
sh = {}
for c,t in out.items():
    n = re.sub(r'\D','',c); sh.setdefault(n[-2:].zfill(2), {})[c] = t
for k,v in sh.items(): json.dump(v, open(PUB+f'desc/{k}.json','w'), ensure_ascii=False, separators=(',',':'))
print('descricoes', len(out), 'arquivos', len(sh)); print('FIM_DESC')
