# Junta por imovel: banheiros, condominio, IPTU e caracteristicas (lidas da descricao e da ficha). Saida: public/carac.json
# formato: {codigo: [banheiros, condominio, iptu, [indices das caracteristicas]]}
import json, glob, os, re, unicodedata
PUB = os.path.expanduser('~/site-jackson/public/')
CAR = [("Mobiliado", r"mobiliad"), ("Com piscina", r"piscina"), ("Varanda", r"varanda|sacada"),
       ("Academia", r"academia|fitness"), ("Brinquedoteca", r"brinquedoteca"), ("Churrasqueira", r"churrasqueira"),
       ("Espaço gourmet", r"gourmet"), ("Playground", r"playground|parquinho"), ("Quadra de esporte", r"quadra"),
       ("Salão de festas", r"salao de festa"), ("Salão de jogos", r"salao de jogos"),
       ("Ar-condicionado", r"ar[- ]condicionado|split"), ("Armários planejados", r"planejad"), ("Elevador", r"elevador"),
       ("Hidromassagem", r"hidromassagem|jacuzzi|ofuro|spa\b"), ("Jardim", r"jardim de inverno|paisagismo|area verde|com jardim|jardim (frontal|na frente|nos fundos|privativo)"),
       ("Lareira", r"lareira"), ("Quintal", r"quintal"), ("Sauna", r"sauna"),
       ("Área de serviço", r"area de servico"), ("Closet", r"closet"), ("Dependência de empregada", r"dependencia de empregada|quarto de empregada|dependencia completa"),
       ("Edícula", r"edicula"), ("Escritório", r"escritorio|home office"), ("Lavabo", r"lavabo"), ("Lavanderia", r"lavanderia"),
       ("Circuito de segurança", r"cftv|cameras? de seguranca|circuito (fechado|de seguranca)|monitoramento"), ("Guarita", r"guarita"),
       ("Interfone", r"interfone"), ("Portaria", r"portaria"), ("Vigilância/Ronda", r"ronda|vigilancia|seguranca 24")]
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
    cs = [k for k, (_, rx) in enumerate(CAR) if re.search(rx, t)]
    v = [int(i.get('bh') or 0), int(i.get('cond') or 0), int(i.get('iptu') or 0), cs]
    if any(v): out[c] = v
json.dump({"nomes": [n for n, _ in CAR], "d": out}, open(PUB + 'carac.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('carac', len(out), 'bytes', os.path.getsize(PUB + 'carac.json'))
