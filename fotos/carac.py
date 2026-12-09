# Junta por imovel: banheiros, condominio, IPTU e caracteristicas (lidas da descricao e da ficha). Saida: public/carac.json
# formato: {codigo: [banheiros, condominio, iptu, bits]}
import json, glob, os, re, unicodedata
PUB = os.path.expanduser('~/site-jackson/public/')
CAR = [("Piscina", r"piscina"), ("Churrasqueira", r"churrasqueira"), ("Varanda", r"varanda|sacada"), ("Mobiliado", r"mobiliad"),
       ("Quintal", r"quintal"), ("Espaço gourmet", r"gourmet"), ("Academia", r"academia|fitness"), ("Playground", r"playground|brinquedoteca"),
       ("Salão de festas", r"salao de festa"), ("Ar-condicionado", r"ar[- ]condicionado|split"), ("Armários planejados", r"planejad"),
       ("Elevador", r"elevador"), ("Portaria 24h", r"portaria|guarita"), ("Closet", r"closet"), ("Lavabo", r"lavabo"),
       ("Escritório", r"escritorio|home office"), ("Edícula", r"edicula"), ("Aceita pet", r"\bpet\b|aceita (animais|pet)"),
       ("Quadra esportiva", r"quadra"), ("Sauna", r"sauna"), ("Aceita financiamento", r"financ")]
norm = lambda t: unicodedata.normalize('NFD', t or '').encode('ascii','ignore').decode().lower()
def junta(p):
    D = {}
    for f in glob.glob(PUB + p + '/*.json'):
        try: D.update(json.load(open(f)))
        except Exception: pass
    return D
desc, info = junta('desc'), junta('info')
out = {}
for c in set(desc) | set(info):
    i = info.get(c, {}); t = norm(desc.get(c, '') + ' ' + ' '.join(i.get('car', []) + i.get('inf', [])))
    bits = 0
    for k, (_, rx) in enumerate(CAR):
        if re.search(rx, t): bits |= 1 << k
    v = [int(i.get('bh') or 0), int(i.get('cond') or 0), int(i.get('iptu') or 0), bits]
    if any(v): out[c] = v
json.dump({"nomes": [n for n, _ in CAR], "d": out}, open(PUB + 'carac.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('carac', len(out), 'bytes', os.path.getsize(PUB + 'carac.json'))
