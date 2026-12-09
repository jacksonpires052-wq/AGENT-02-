# Puxa imoveis da AE Patrimonio cadastrados nos ultimos 14 meses (data = data da 1a foto). Saida: ~/ae.json
import re, json, os, sys, time, datetime, html, urllib.request, concurrent.futures as cf
UA = {'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) Chrome/124 Safari/537.36'}
BASE = 'https://aepatrimonio.com.br'
def get(u, tent=3):
    for t in range(tent):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode('utf-8','ignore')
        except Exception as e: time.sleep(2+t*3)
    return ''
lista = get(BASE + '/venda/residencial_comercial/')
pts = {}
for m in re.finditer(r'\{"codigo":(\d+)[^{}]*?"lat":(-?[\d.]+),"lng":(-?[\d.]+)\}', lista):
    pts[int(m.group(1))] = (float(m.group(2)), float(m.group(3)))
print('pontos no mapa:', len(pts), flush=True)
corte = datetime.date.today() - datetime.timedelta(days=426)
def campo(h, k):
    m = re.search(r'"%s":("((?:[^"\\]|\\.)*)"|-?[\d.]+|null)' % k, h)
    if not m: return None
    return json.loads(m.group(1))
def detalhe(c):
    h = get(f'{BASE}/imovel/{c}/x/')
    if not h or '"Codigo"' not in h: return None
    fotos = []
    for f in re.findall(r'"Foto":"((?:[^"\\]|\\.)*)"', h):
        f = json.loads('"'+f+'"')
        if f not in fotos and f.startswith('http'): fotos.append(f)
    datas = []
    for f in fotos:
        m = re.search(r'(\d{2})-(\d{2})-(20\d{2})_', f)
        if m:
            try: datas.append(datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))))
            except: pass
    num = lambda k: float(campo(h,k) or 0) if str(campo(h,k) or '0').replace('.','',1).isdigit() else 0
    return {'c': str(c), 't': campo(h,'Categoria') or '', 'v': num('ValorVenda'), 'l': num('ValorLocacao'),
            'cond': num('ValorCondominio'), 'd': int(num('Dormitorios')), 's': int(num('Suites')), 'g': int(num('Vagas')),
            'a': num('AreaPrivativa') or num('AreaTotal'), 'br': campo(h,'Bairro') or '', 'ci': campo(h,'Cidade') or '',
            'e': campo(h,'Empreendimento') or '', 'f': fotos[:20], 'dt': min(datas).isoformat() if datas else '',
            'lat': pts.get(c,(0,0))[0], 'lng': pts.get(c,(0,0))[1]}
codes = sorted(pts)
# amostra para achar o codigo de corte
amostra = {}
for i in range(0, len(codes), max(1, len(codes)//40)):
    r = detalhe(codes[i])
    if r and r['dt']: amostra[codes[i]] = r['dt']
print('amostra:', ' '.join(f'{k}:{v}' for k,v in sorted(amostra.items())), flush=True)
antes = [k for k,v in sorted(amostra.items()) if v < corte.isoformat()]
inicio = max(antes) if antes else 0
alvo = [c for c in codes if c >= inicio]
print('corte', corte, 'codigo inicial', inicio, 'buscando', len(alvo), flush=True)
saida = []
with cf.ThreadPoolExecutor(4) as ex:
    for n, r in enumerate(ex.map(detalhe, alvo)):
        if r and r['v'] > 0 and r['dt'] and r['dt'] >= corte.isoformat(): saida.append(r)
        if n % 100 == 0: print(n, len(saida), flush=True)
json.dump(saida, open(os.path.expanduser('~/ae_bruto.json'),'w'), ensure_ascii=False)
print('FIM_AE', len(saida))
