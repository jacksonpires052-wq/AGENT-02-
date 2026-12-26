"""Completa os imoveis da WD com todas as fotos e o nome do condominio, abrindo a pagina de cada um.
Da mesma pagina guarda a descricao, o IPTU e o condominio do mes, banheiros, area do terreno e os itens marcados
(o wd_info.py leva isso para o site). Nunca guarda nome de rua.
Guarda o que ja buscou em cache, entao da segunda vez em diante so busca os imoveis novos.
uso: python3 wd_fotos.py wd.json cache.json"""
import re, sys, json, html, time, os, urllib.request, concurrent.futures as cf
SITE = "https://casasemsorocaba.casa"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36"}
arq, cache_arq = sys.argv[1], sys.argv[2]
dados = json.load(open(arq))
cache = json.load(open(cache_arq)) if os.path.exists(cache_arq) else {}

def dinheiro(s):
    m = re.search(r"R\$\s*([\d.]+),(\d{2})", s or "")
    return float(m.group(1).replace(".", "") + "." + m.group(2)) if m else 0


def numero(s):
    m = re.search(r"[\d.]+(?:,\d+)?", s or "")
    return float(m.group().replace(".", "").replace(",", ".")) if m else 0


def detalhes(h):
    """O que a pagina publica do imovel mostra alem das fotos. So a parte do imovel (antes dos parecidos)."""
    fim = h.find('class="imovel-item"')
    p = h[h.find('<main id="body">'):fim if fim > 0 else len(h)]
    o = {}
    d = re.search(r"<read-more-full[^>]*>(.*?)<read-more-button", p, re.S) or re.search(r'imovel--content--item--descricao">\s*<small>[^<]*</small>\s*<section[^>]*>(.*?)</section>', p, re.S)
    if d:
        o["d"] = d.group(1)
    ic = {k: v for k, v in re.findall(r'data-icon="([a-z_]+)"><i[^>]*></i><small>([^<]*)', p)}
    for chave, campo in (("banheiros", "bh"), ("lavabos", "lv")):
        if numero(ic.get(chave)):
            o[campo] = int(numero(ic.get(chave)))
    for chave, campo in (("area_terreno", "te"), ("area_total", "at")):
        if numero(ic.get(chave)):
            o[campo] = numero(ic.get(chave))
    # valores do mes (tabela "Valores mensais")
    for nome, valor in re.findall(r'imovel--precos--table--item">\s*<td>\s*<span>([^<]+)</span>\s*</td>\s*<td>\s*<span>([^<]+)</span>', p):
        n = html.unescape(nome).strip().lower()
        if n.startswith("iptu"):
            o["ip"] = dinheiro(valor)
        elif n.startswith("condom"):
            o["cv"] = dinheiro(valor)
    # itens marcados (acessorios, lazer, seguranca...). Posicao, vista, piso e topografia ficam de fora.
    car = []
    for titulo, corpo in re.findall(r'imovel--content--checks[^"]*">\s*<small>([^<]+)</small>\s*<section>(.*?)</section>', p, re.S):
        if re.search(r"posi[cç][aã]o|vista|piso|topografia|acesso", titulo, re.I):
            continue
        for x in re.findall(r'ig-check"></i>\s*<span>([^<]+)</span>', corpo):
            x = html.unescape(x).strip()
            if x and x not in car:
                car.append(x)
    if car:
        o["car"] = car[:40]
    return {k: v for k, v in o.items() if v}


def pega(cod):
    for t in range(2):
        try:
            h = urllib.request.urlopen(urllib.request.Request(f"{SITE}/imovel/x--cod-{cod}", headers=UA), timeout=20).read().decode("utf-8", "replace")
            fotos = []
            for u in re.findall(r"https://storage\.robustcrm\.com\.br/imobiliariawd/files/imoveis/" + cod + r"/media/[\w\-.]+", h):
                if re.search(r"--(small|mini)\.\w+$", u) or u in fotos:
                    continue
                fotos.append(u)
            cond = re.search(r'imovel--condominio"\s*>\s*Cond\.\s*<b>([^<]+)</b>', h)
            return cod, {"f": fotos[:100], "todas": 1, "cond": html.unescape(cond.group(1)).strip() if cond else "", "v": 2, **detalhes(h)}
        except Exception:
            time.sleep(2 + 3 * t)
    return cod, None

# quem esta no cache sem os detalhes (versao antiga) e buscado de novo uma vez
# e quem tem poucas fotos (menos de 6) e olhado de novo toda vez, porque a imobiliaria costuma completar depois;
# quem parou no limite antigo de 40 fotos e buscado mais uma vez
def precisa(c):
    return c.get("v") != 2 or len(c.get("f") or []) < 6 or (len(c["f"]) == 40 and not c.get("todas"))
falta = [i["c"][2:] for i in dados if precisa(cache.get(i["c"][2:], {}))]
print("no cache:", len(cache), "| buscar agora:", len(falta), flush=True)
feitos = 0
with cf.ThreadPoolExecutor(4) as ex:
    for cod, r in ex.map(pega, falta):
        feitos += 1
        # pagina que voltou com menos fotos do que ja tinhamos nao apaga as que temos
        if r and len(r["f"]) >= len((cache.get(cod) or {}).get("f") or []):
            cache[cod] = r
        if feitos % 50 == 0:
            json.dump(cache, open(cache_arq, "w")); print("  ", feitos, "de", len(falta), flush=True)
json.dump(cache, open(cache_arq, "w"))
mais = 0
for i in dados:
    c = cache.get(i["c"][2:])
    if not c:
        continue
    if len(c["f"]) > len(i.get("f", [])):
        i["f"] = c["f"]; mais += 1
    if c["cond"]:
        i["e"] = "Condomínio: " + c["cond"]
        if i["t"] in ("Casa", "Sobrado", "Terreno"):
            i["t"] += " em Condomínio"
json.dump(dados, open(arq, "w"), ensure_ascii=False, separators=(",", ":"))
print("fotos completas em", mais, "imoveis | com condominio:", sum(1 for i in dados if i.get("e")), flush=True)
