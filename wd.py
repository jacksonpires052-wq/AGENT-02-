"""Baixa os imóveis da Imobiliária WD (casasemsorocaba.casa, parceira) e gera wd.json compacto.
Fica só com o que foi cadastrado nos últimos N meses (padrão 16).
A data vem do Last-Modified da primeira foto no storage do RobustCRM (o site não mostra data).
uso: python3 wd.py saida.json [meses]"""
import re, json, sys, time, html, datetime as dt, urllib.request, concurrent.futures as cf
from email.utils import parsedate_to_datetime

SITE = "https://casasemsorocaba.casa"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36"}


def get(url, tent=2, head=False):
    for t in range(tent):
        try:
            req = urllib.request.Request(url, headers=UA, method="HEAD" if head else "GET")
            r = urllib.request.urlopen(req, timeout=15)
            return r if head else r.read().decode("utf-8", "replace")
        except Exception:
            time.sleep(1 + 2 * t)
    return None


def num(s):
    s = (s or "").replace(".", "").replace(",", ".")
    m = re.search(r"[\d.]+", s)
    try:
        return float(m.group()) if m else 0
    except Exception:
        return 0


def cards(h):
    out = []
    for bloco in re.split(r'<div class\s*=\s*"imovel-item"', h)[1:]:
        m = re.search(r"cod-(\d+)", bloco)
        if not m:
            continue
        cod = m.group(1)
        ic = {k: v for k, v in re.findall(r'data-icon="([a-z_]+)"><i[^>]*></i><small>([^<]*)', bloco)}
        tipo = re.search(r'ig-imovel"></i><span>([^<]+)', bloco)
        loc = re.search(r'imovel-item--localizacao[^>]*>\s*([^<]*?),\s*<small>([^<]*)</small>', bloco)
        preco = re.search(r"Valor de venda</small><b>\s*R\$\s*([\d.]+,\d{2})\s*</b>", bloco)
        fotos = re.findall(r'<img src="(https://storage\.robustcrm\.com\.br/[^"]+)"', bloco)
        out.append({
            "cod": cod,
            "tipo": html.unescape(tipo.group(1)).strip() if tipo else "",
            "br": html.unescape(loc.group(1)).strip() if loc else "",
            "ci": html.unescape(loc.group(2)).strip() if loc else "",
            "v": num(preco.group(1)) if preco else 0,
            "d": int(num(ic.get("quartos"))), "s": int(num(ic.get("suites"))), "g": int(num(ic.get("vagas"))),
            "a": num(ic.get("area_privativa") or ic.get("area_total") or ic.get("area_terreno")),
            "at": num(ic.get("area_terreno")),
            "f": [re.sub(r"--small(\.\w+)$", r"\1", u) for u in fotos],
        })
    return out


def tipo_curto(t, cond):
    x = re.sub(r"\s*\d+\s*quartos?$", "", t).strip()
    x = {"Lote / Terreno": "Terreno", "Chácara / Sítio / Granja": "Chácara"}.get(x, x)
    if cond and x in ("Casa", "Sobrado", "Terreno"):
        x += " em Condomínio"
    return x


def detalhe(c):
    h = get(f"{SITE}/imovel/x--cod-{c['cod']}") or ""
    cond = re.search(r'imovel--condominio"\s*>\s*Cond\.\s*<b>([^<]+)</b>', h)
    fotos = re.findall(rf"https://storage\.robustcrm\.com\.br/[^\"' )]+/imoveis/{c['cod']}/media/[^\"' )]+", h)
    grandes = []
    for u in fotos:
        if re.search(r"--(small|mini)\.\w+$", u) or u in grandes:
            continue
        grandes.append(u)
    c["cond"] = html.unescape(cond.group(1)).strip() if cond else ""
    if grandes:
        c["f"] = grandes[:30]
    return c


def data_foto(c):
    if not c["f"]:
        return None
    r = get(c["f"][0], head=True)
    try:
        return parsedate_to_datetime(r.headers.get("Last-Modified")).date() if r else None
    except Exception:
        return None


def main():
    saida = sys.argv[1] if len(sys.argv) > 1 else "wd.json"
    meses = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 16
    corte = dt.date.today() - dt.timedelta(days=round(meses * 30.44))
    h1 = get(f"{SITE}/imoveis?negociacao=venda&order=recentes&page=1") or ""
    tot = int((re.search(r"Página 2 de (\d+)", h1) or [0, 1])[1])
    print("paginas", tot, flush=True)
    paginas = {1: h1}
    with cf.ThreadPoolExecutor(6) as ex:
        for n, h in zip(range(2, tot + 1), ex.map(lambda n: get(f"{SITE}/imoveis?negociacao=venda&order=recentes&page={n}"), range(2, tot + 1))):
            paginas[n] = h or ""
    todos, vistos = [], set()
    for n in sorted(paginas):
        for c in cards(paginas[n]):
            if c["cod"] not in vistos and c["v"] > 0:
                vistos.add(c["cod"]); todos.append(c)
    print("imoveis", len(todos), flush=True)
    with cf.ThreadPoolExecutor(16) as ex:
        datas = list(ex.map(data_foto, todos))
    novos = []
    for c, d in zip(todos, datas):
        if d and d >= corte:
            c["dt"] = d.isoformat(); novos.append(c)
    print("ultimos", meses, "meses:", len(novos), "| sem data:", sum(1 for d in datas if not d), flush=True)
    if "--detalhe" in sys.argv:
        with cf.ThreadPoolExecutor(10) as ex:
            novos = list(ex.map(detalhe, novos))
    else:
        for c in novos:
            c["cond"] = ""
    out = []
    for c in novos:
        r = {"c": "WD" + c["cod"], "t": tipo_curto(c["tipo"], c["cond"]), "v": int(c["v"]), "d": c["d"], "s": c["s"], "g": c["g"],
             "a": round(c["a"]) if c["a"] else round(c["at"]), "br": c["br"], "ci": re.sub(r",\s*SP$", "", c["ci"]),
             "f": c["f"], "dt": c["dt"]}
        if c["cond"]:
            r["e"] = "Condomínio: " + c["cond"]
        out.append(r)
    json.dump(out, open(saida, "w"), ensure_ascii=False, separators=(",", ":"))
    print("salvo", saida, len(out))


if __name__ == "__main__":
    main()
