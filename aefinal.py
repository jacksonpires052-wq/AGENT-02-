# Filtra os imoveis da AE (ultimos 14 meses pela data, ja filtrado no ae.py), tira repetidos (internos e com a Mundo House). Saida: ~/ae.json
import json, os, unicodedata, re
H = os.path.expanduser('~')
def slug(s): return re.sub(r'[^a-z0-9]','', unicodedata.normalize('NFD', s or '').encode('ascii','ignore').decode().lower())
CORTE = 0
PRE = 'https://axvliw1bcpyx.objectstorage.sa-vinhedo-1.oci.customer-oci.com/n/axvliw1bcpyx/b/ksi/o/'
ae = [i for i in json.load(open(H+'/ae_bruto.json')) if int(i['c']) >= CORTE and i['v'] > 0]
mundo = json.load(open(H+'/mundo.json'))
def chave(t, br, a, d, v): return (slug(t)[:6], slug(br), int(round(float(a or 0))), int(d or 0), int(round(float(v or 0)/1000)))
vistos = {chave(m.get('t'), m.get('br'), m.get('a'), m.get('d'), m.get('v')) for m in mundo if m.get('v')}
ae.sort(key=lambda i: -int(i['c']))
saida, chaves, capas, rep_m, rep_i = [], set(), set(), 0, 0
for i in ae:
    k = chave(i['t'], i['br'], i['a'], i['d'], i['v'])
    capa = i['f'][0].rsplit('/',1)[-1] if i['f'] else None
    if k in vistos: rep_m += 1; continue
    if k in chaves or (capa and capa in capas): rep_i += 1; continue
    chaves.add(k); capas.add(capa)
    o = {'c': 'AE'+i['c'], 't': i['t'], 'v': i['v'], 'l': i['l'], 'd': i['d'], 's': i['s'], 'g': i['g'], 'a': i['a'],
         'br': i['br'], 'ci': i['ci'], 'e': i['e'], 'f': [('~'+f[len(PRE):]) if f.startswith(PRE) else f for f in i['f'][:10]], 'dt': i['dt']}
    if i.get('lat') and i.get('lng'): o['la'] = round(i['lat'],5); o['lo'] = round(i['lng'],5)
    saida.append(o)
json.dump(saida, open(H+'/ae.json','w'), ensure_ascii=False, separators=(',',':'))
print('AE ultimos 14 meses:', len(ae), '| salvos:', len(saida), '| iguais a Mundo House:', rep_m, '| repetidos na AE:', rep_i, '| bytes', os.path.getsize(H+'/ae.json'))
