"""Corrige o wd.json da Imobiliaria WD:
- bairro que vem como "Cond. X no bairro Y": separa condominio e bairro
- preco errado (no site deles o campo de preco as vezes traz um texto, e virava R$ 2, R$ 3...):
  busca o preco certo na pagina do imovel; se nao achar, tira o imovel do site
uso: python3 wd_corrige.py wd.json"""
import re, sys, json, html, time, urllib.request, concurrent.futures as cf
SITE = "https://casasemsorocaba.casa"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36"}
MIN = 30000
arq = sys.argv[1]
d = json.load(open(arq))

def limpa_cond(n):
    n = re.sub(r"^(Condom[ií]nio|Cond\.?)\s+", "", n.strip(), flags=re.I)
    return n[:1].upper() + n[1:] if n else n

nc = 0
for i in d:
    m = re.match(r"^Cond\.\s*(.+?)\s+no bairro\s+(.+)$", i.get("br", ""), re.I)
    if m:
        nc += 1
        i["br"] = m.group(2).strip()
        cond = limpa_cond(m.group(1))
        if cond and not i.get("e"):
            i["e"] = "Condomínio: " + cond
        if i["t"] in ("Casa", "Sobrado", "Terreno"):
            i["t"] += " em Condomínio"

def preco(cod):
    for t in range(2):
        try:
            h = urllib.request.urlopen(urllib.request.Request(f"{SITE}/imovel/x--cod-{cod}", headers=UA), timeout=20).read().decode("utf-8", "replace")
            m = re.search(r"Valor de venda\s*</small>\s*<b>\s*R\$\s*([\d.]+,\d{2})", h)
            return cod, float(m.group(1).replace(".", "").replace(",", ".")) if m else 0
        except Exception:
            time.sleep(2 + 3 * t)
    return cod, 0

ruins = [i["c"][2:] for i in d if i.get("v", 0) < MIN]
achou = {}
with cf.ThreadPoolExecutor(4) as ex:
    for cod, v in ex.map(preco, ruins):
        achou[cod] = v
saida, tirados = [], []
for i in d:
    cod = i["c"][2:]
    if cod in achou:
        if achou[cod] >= MIN:
            i["v"] = int(achou[cod])
        else:
            tirados.append(i["c"]); continue
    saida.append(i)
# preco certo passado pelo Jackson (sistema da WD), vale mais que o site publico
FIXO = {"WD5947": 1200000}
for i in saida:
    if i.get("c") in FIXO:
        i["v"] = FIXO[i["c"]]
json.dump(saida, open(arq, "w"), ensure_ascii=False, separators=(",", ":"))
print("condominio separado do bairro:", nc, "| preco corrigido:", sum(1 for c in achou.values() if c >= MIN), "| tirados sem preco:", len(tirados), tirados[:10], flush=True)
