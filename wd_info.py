"""Leva para o site o que o wd_fotos.py guardou de cada imovel da WD: descricao, IPTU e condominio do mes,
banheiros, area do terreno e itens marcados. Junta nos mesmos arquivos da Mundo House
(public/desc/NN.json e public/info/NN.json), com a chave WD<codigo>.
Roda depois do fotos.py e do desc.py e antes do carac.py.
uso: python3 wd_info.py cache.json [pasta public]"""
import re, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texto import limpa

cache = json.load(open(sys.argv[1]))
PUB = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser("~/site-jackson/public")
ativos = {i["c"]: i for i in json.load(open(os.path.join(PUB, "wd.json")))}

DESC, INFO = {}, {}
for cod, c in cache.items():
    k = "WD" + cod
    if k not in ativos:
        continue
    t = limpa(c.get("d") or "")
    if len(t) >= 30:
        DESC[k] = t
    area = ativos[k].get("a") or 0
    inf = {"bh": c.get("bh"), "cond": c.get("cv"), "iptu": c.get("ip"), "im": 1 if (c.get("ip") or c.get("cv")) else 0,
           "te": c.get("te") if c.get("te") != area else 0, "at": c.get("at") if c.get("at") != area else 0, "ap": area if c.get("at") and c.get("at") != area else 0,
           "car": c.get("car")}
    inf = {a: b for a, b in inf.items() if b}
    if inf:
        INFO[k] = inf


def junta(pasta, D):
    os.makedirs(os.path.join(PUB, pasta), exist_ok=True)
    sh = {}
    for k, v in D.items():
        sh.setdefault(re.sub(r"\D", "", k)[-2:].zfill(2), {})[k] = v
    for n in ["%02d" % x for x in range(100)]:
        arq = os.path.join(PUB, pasta, n + ".json")
        try:
            atual = json.load(open(arq))
        except Exception:
            atual = {}
        atual = {k: v for k, v in atual.items() if not k.startswith("WD")}   # tira as WD da vez passada
        atual.update(sh.get(n, {}))
        if atual:
            json.dump(atual, open(arq, "w"), ensure_ascii=False, separators=(",", ":"))
        elif os.path.exists(arq):
            os.remove(arq)


junta("desc", DESC)
junta("info", INFO)
print("WD no site:", len(ativos), "| com descricao:", len(DESC), "| com IPTU:", sum(1 for v in INFO.values() if v.get("iptu")),
      "| com condominio do mes:", sum(1 for v in INFO.values() if v.get("cond")), "| com itens marcados:", sum(1 for v in INFO.values() if v.get("car")))
print("FIM_WD_INFO")
