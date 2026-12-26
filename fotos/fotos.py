# Puxa TODAS as fotos e as informacoes extras de cada imovel (Mundo House venda e aluguel, AE ultimos 12 meses)
# Grava public/fotos/NN.json {codigo: [fotos]} e public/info/NN.json {codigo: {...}}
# Da Mundo House guarda tambem a descricao completa em ~/mh_desc.json (o desc.py usa, sem abrir as paginas de novo)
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
def campo(h, k):
    m = re.search(r'"%s":("((?:[^"\\]|\\.)*)"|-?[\d.]+|null|true|false|\[[^\]]*\])' % k, h)
    if not m: return None
    try: return json.loads(m.group(1))
    except Exception: return None
def num(v):
    try: return float(v or 0)
    except Exception: return 0
def lista(v):
    if isinstance(v, dict): v = [k for k, x in v.items() if str(x).lower() in ('sim', 'true', '1')]
    if not isinstance(v, list): return []
    return [str(x.get('Nome') or x.get('Descricao') or '') if isinstance(x, dict) else str(x) for x in v if x][:40]
FOTOS, INFO = {}, {}
def guarda_info(c, d):
    d = {k: v for k, v in d.items() if v not in (None, '', 0, 0.0, [], {})}
    if d: INFO[c] = d
# ---------- AE Patrimonio ----------
def ae1(i):
    c = re.sub(r'\D','',str(i.get('c'))); h = get(f'https://aepatrimonio.com.br/imovel/{c}/x/')
    if '"Codigo"' not in h: return 'AE'+c, [], {}
    L = []
    for f in re.findall(r'"Foto":"((?:[^"\\]|\\.)*)"', h):
        f = json.loads('"'+f+'"')
        if f.startswith('http'):
            f = '~'+f[len(AEP):] if f.startswith(AEP) else f
            if f not in L: L.append(f)
    inf = {'at': num(campo(h,'AreaTotal')), 'ap': num(campo(h,'AreaPrivativa')), 'bh': int(num(campo(h,'BanheiroSocialQtd'))),
           'cond': num(campo(h,'ValorCondominio')), 'iptu': num(campo(h,'ValorIptu')), 'tour': campo(h,'TourVirtual') or '',
           'car': lista(campo(h,'Caracteristicas')), 'inf': lista(campo(h,'InfraEstrutura'))}
    return 'AE'+c, L, inf
ae = ler('ae.json')
with cf.ThreadPoolExecutor(12) as ex:
    for k,(c,L,inf) in enumerate(ex.map(ae1, ae)):
        if L: FOTOS[c] = L
        guarda_info(c, inf)
        if k % 300 == 0: print('ae', k, '/', len(ae), flush=True)
print('AE com fotos:', sum(1 for c in FOTOS if c.startswith('AE')), flush=True)
# ---------- Mundo House ----------
mh = {str(i['c']): i for i in ler('mundo.json') + ler('aluguel.json')}
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mundo import extrair
slug, DADOS = {}, {}
def pag(a):
    fin, p = a
    u = f'https://mundohouse.com.br/busca?finalidade={fin}&page={p}' if fin else f'https://mundohouse.com.br/busca?page={p}'
    h = get(u)
    try: arr, _ = extrair(h)
    except Exception: arr = []
    return re.findall(r'/imovel/([a-z0-9.-]+?-(\d+))(?=["/?\\])', h), arr
with cf.ThreadPoolExecutor(12) as ex:
    for res, arr in ex.map(pag, [('',p) for p in range(1,260)] + [('Venda',p) for p in range(1,260)] + [('Aluguel',p) for p in range(1,60)]):
        for s, c in res: slug.setdefault(c, s)
        for o in arr: DADOS.setdefault(str(o.get('Codigo')), o)
print('slugs', len(slug), '| no site', len(mh), '| achados', sum(1 for c in mh if c in slug), flush=True)
def mh1(c):
    s = slug.get(c)
    bruto = get(f'https://mundohouse.com.br/imovel/{s or "x-" + c}')   # o site de origem abre so pelo codigo
    h = bruto and bruto.replace('\\"', '"').replace('\\/', '/')
    F = []
    # cada foto e um bloco {...} com Foto, Ordem, Codigo e ExibirNoSite, em qualquer ordem
    for m in re.finditer(r'\{[^{}]*"Foto":"[^"]+"[^{}]*\}', h):
        b = m.group(0); g = lambda k: (re.search(r'"%s":"?([^",}]*)' % k, b) or [0, ''])[1]
        if g('Codigo') == c and not g('ExibirNoSite').lower().startswith('n'):
            F.append((int(re.sub(r'\D', '', g('Ordem')) or 0), g('Foto')))
    L = []
    for _, f in sorted(F):
        f = f[len(MB):] if f.startswith(MB) else f
        if f not in L: L.append(f)
    # fotos do condominio que a propria imobiliaria mostra no anuncio: so entram quando o imovel tem menos de 5 fotos,
    # e o site avisa que sao do condominio
    FE = []
    me = re.search(r'"fotoEmpreendimento":(\[.*?\])', h)
    if len(L) < 5 and me:
        for b in re.findall(r'\{[^{}]*\}', me.group(1)):
            f = re.search(r'"Foto":"([^"]+)"', b)
            if f and not re.search(r'"ExibirNoSite":"n', b, re.I):
                f = f.group(1); f = f[len(MB):] if f.startswith(MB) else f
                if f not in L and f not in FE: FE.append(f)
    o = DADOS.get(c) or {}
    vids = re.findall(r'"videos":\[(.*?)\]', h)
    vid = [v for v in re.findall(r'https?://[^"\s]+', vids[0])] if vids else []
    val = lambda k: num((re.search(r'"%s":"?([\d.]+)' % k, h) or [0, 0])[1])
    inf = {'at': num(o.get('AreaTotal')), 'ap': num(o.get('AreaPrivativa')), 'bh': int(num(o.get('TotalBanheiros'))),
           'constr': o.get('Construtora') or '', 'vid': vid[:3], 'cond': val('valorCondominio'), 'iptu': val('valorIptu'), 'fe': FE[:12]}
    d = re.search(r'>Descri[cç][aã]o</h\d>\s*<div[^>]*>\s*<p[^>]*>(.*?)</p>', bruto, re.S)
    return c, L, inf, d.group(1) if d else ''
DESC_MH = {}
with cf.ThreadPoolExecutor(12) as ex:
    for k,(c,L,inf,d) in enumerate(ex.map(mh1, list(mh))):
        if L: FOTOS[c] = L
        guarda_info(c, inf)
        if d: DESC_MH[c] = d
        if k % 300 == 0: print('mh', k, '/', len(mh), flush=True)
json.dump(DESC_MH, open(os.path.expanduser('~/mh_desc.json'), 'w'), ensure_ascii=False)
print('descricoes completas da Mundo House:', len(DESC_MH), '| com condominio:', sum(1 for c, i in INFO.items() if not c.startswith('AE') and i.get('cond')), '| com IPTU:', sum(1 for c, i in INFO.items() if not c.startswith('AE') and i.get('iptu')), flush=True)
# so as fotos da pasta da capa (protecao contra foto de outro imovel)
pasta = lambda f: f.rsplit('/', 1)[0]
for c in list(FOTOS): FOTOS[c] = [f for f in FOTOS[c] if pasta(f) == pasta(FOTOS[c][0])]
antes = sum(len(i.get('f') or []) for i in ae) + sum(len(i.get('f') or []) for i in mh.values())
print('fotos antes:', antes, '| agora:', sum(len(v) for v in FOTOS.values()), '| imoveis com fotos:', len(FOTOS), '| com info:', len(INFO), flush=True)
def grava(pasta_, D):
    os.makedirs(PUB+pasta_, exist_ok=True); sh = {}
    for c,v in D.items():
        n = re.sub(r'\D','',c); sh.setdefault(n[-2:].zfill(2), {})[c] = v
    for k,v in sh.items(): json.dump(v, open(PUB+f'{pasta_}/{k}.json','w'), ensure_ascii=False, separators=(',',':'))
def total_no_site():
    t = 0
    for n in (os.listdir(PUB+'fotos') if os.path.isdir(PUB+'fotos') else []):
        try: t += sum(len(v) for v in json.load(open(PUB+'fotos/'+n)).values())
        except Exception: pass
    return t
velho, novo = total_no_site(), sum(len(v) for v in FOTOS.values())
# protecao: se o site de origem mudar e as fotos sumirem, fica o que ja estava publicado
if velho and novo < 0.6 * velho:
    print('ALERTA_FOTOS: vieram', novo, 'fotos e o site tinha', velho, '- mantive as fotos que ja estavam', flush=True)
else:
    grava('fotos', FOTOS)
grava('info', INFO)
# imovel sem nenhuma foto propria nao aparecia no site: entra com as fotos do condominio, marcado com fc=1
for n in ('mundo.json', 'aluguel.json'):
    J, k = ler(n), 0
    for i in J:
        c = str(i['c'])
        if i.get('f') and not i.get('fc'): continue
        if FOTOS.get(c): i['f'] = FOTOS[c][:5]; i.pop('fc', None); k += 1
        elif (INFO.get(c) or {}).get('fe'): i['f'] = INFO[c]['fe'][:5]; i['fc'] = 1; k += 1
    if k: json.dump(J, open(PUB+n, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('sem foto que ganharam foto em', n, ':', k, flush=True)
print('fotos do condominio em', sum(1 for v in INFO.values() if v.get('fe')), 'imoveis com menos de 5 fotos', flush=True)
print('FIM_FOTOS')
