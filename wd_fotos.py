"""Completa os imoveis da WD com todas as fotos e o nome do condominio, abrindo a pagina de cada um.
Guarda o que ja buscou em cache, entao da segunda vez em diante so busca os imoveis novos.
uso: python3 wd_fotos.py wd.json cache.json"""
import re, sys, json, html, time, os, urllib.request, concurrent.futures as cf
SITE = "https://casasemsorocaba.casa"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36"}
arq, cache_arq = sys.argv[1], sys.argv[2]
dados = json.load(open(arq))
cache = json.load(open(cache_arq)) if os.path.exists(cache_arq) else {}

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
            return cod, {"f": fotos[:40], "cond": html.unescape(cond.group(1)).strip() if cond else ""}
        except Exception:
            time.sleep(2 + 3 * t)
    return cod, None

falta = [i["c"][2:] for i in dados if i["c"][2:] not in cache]
print("no cache:", len(cache), "| buscar agora:", len(falta), flush=True)
feitos = 0
with cf.ThreadPoolExecutor(4) as ex:
    for cod, r in ex.map(pega, falta):
        feitos += 1
        if r:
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
