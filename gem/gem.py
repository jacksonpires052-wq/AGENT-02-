# Classifica casas geminadas lendo a descricao dos anuncios. Saida: public/gem.json {"mh-AE123":1, "mh-456":0}
import re, json, os, sys, time, html, unicodedata, urllib.request, concurrent.futures as cf
UA = {'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36'}
PUB = os.path.expanduser('~/site-jackson/public/')
def get(u, tent=3):
    for t in range(tent):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8','ignore')
        except Exception: time.sleep(1+t*2)
    return ''
def norm(t): return unicodedata.normalize('NFD', html.unescape(t or '').lower()).encode('ascii','ignore').decode()
NAO = re.compile(r'\b(nao|sem ser|nunca)\s+(e\s+)?(ger?minad|geminhad)|\bisolad[ao]s?\b|\bindependente\b|sem parede (encostad|compartilhad|em comum)')
SIM = re.compile(r'\bger?minad[ao]s?\b|\bgeminhad[ao]s?\b|parede (compartilhad|em comum)|meia parede')
NEG = re.compile(r'\b(nao|sem ser|nunca)\s+(e\s+)?(ger?minad|geminhad)')
def classe(t):
    t = norm(t)
    if not t: return None
    return 1 if (SIM.search(t) and not NEG.search(t)) else 0
def casa(t): return 'casa' in norm(t) or 'sobrado' in norm(t)
out = {}; n = {'ae':0,'mh':0}
# AE
ae = json.load(open(PUB+'ae.json'))
def ae1(i):
    c = re.sub(r'\D','',str(i.get('c')))
    h = get(f'https://aepatrimonio.com.br/imovel/{c}/x/')
    m = re.search(r'"DescricaoWeb":("(?:[^"\\]|\\.)*")', h)
    d = json.loads(m.group(1)) if m else ''
    m2 = re.search(r'"Descricao":("(?:[^"\\]|\\.)*")', h)
    if m2: d += ' ' + json.loads(m2.group(1))
    return 'mh-AE'+c, d
alvo = [i for i in ae if casa(i.get('t',''))]
print('AE casas', len(alvo), flush=True)
with cf.ThreadPoolExecutor(12) as ex:
    for k,(cod,d) in enumerate(ex.map(ae1, alvo)):
        if d: n['ae'] += 1
        r = classe(d)
        if r is not None: out[cod] = r
        if k % 200 == 0: print('ae', k, len(out), flush=True)
# Mundo House: slugs das paginas de busca
mh = json.load(open(PUB+'mundo.json'))
cods = {str(i['c']) for i in mh if casa(i.get('t',''))}
print('MH casas', len(cods), flush=True)
slug = {}
def pag(p):
    return re.findall(r'/imovel/([a-z0-9.-]+?-(\d+))(?=["/?])', get(f'https://mundohouse.com.br/busca?page={p}'))
with cf.ThreadPoolExecutor(12) as ex:
    for res in ex.map(pag, range(1, 200)):
        for s, c in res: slug.setdefault(c, s)
print('slugs', len(slug), flush=True)
def mh1(c):
    s = slug.get(c)
    if not s: return 'mh-'+c, ''
    h = get(f'https://mundohouse.com.br/imovel/{s}')
    u = h.replace('\\"', '"')
    ds = re.findall(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', h) + re.findall(r'"Descricao(?:Web)?":"(.*?)","', u) + re.findall(r'"(?:Caracteristicas|InfraEstrutura)":(\{.*?\})', u)
    txt = ' '.join(ds)
    return 'mh-'+c, txt
with cf.ThreadPoolExecutor(12) as ex:
    for k,(cod,d) in enumerate(ex.map(mh1, sorted(cods))):
        if d: n['mh'] += 1
        r = classe(d)
        if r is not None: out[cod] = r
        if k % 200 == 0: print('mh', k, len(out), flush=True)
json.dump(out, open(PUB+'gem.json','w'), separators=(',',':'))
print('lidos', n, 'geminadas', sum(v==1 for v in out.values()), 'nao', sum(v==0 for v in out.values()))
print('FIM_GEM')
