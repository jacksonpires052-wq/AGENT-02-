#!/usr/bin/env python3
"""Gera as paginas que o Google le no jacksonpires.com.

Uso: python3 seo_paginas.py <pasta public>

Cria, dentro da pasta public:
  imovel/<slug>/index.html   uma pagina por imovel (venda, aluguel e lancamentos)
  imoveis/index.html         lista de cidades
  imoveis/<cidade>/index.html  imoveis da cidade, por bairro
  sitemap.xml, llms.txt, 404.html
Nada de endereco de rua: so bairro e cidade.
"""
import datetime
import html
import json
import os
import re
import shutil
import sys
import unicodedata

PUB = sys.argv[1] if len(sys.argv) > 1 else "public"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
AQUI = os.path.dirname(os.path.abspath(__file__))
SITE = "https://jacksonpires.com"
WHATS = "5515988432387"
HOJE = datetime.date.today().isoformat()
MH_BASE = "https://cdn.vistahost.com.br/mundohou/vista.imobi/fotos/"
AE_BASE = "https://axvliw1bcpyx.objectstorage.sa-vinhedo-1.oci.customer-oci.com/n/axvliw1bcpyx/b/ksi/o/"
TRAVA = open(os.path.join(AQUI, "seo", "trava.html"), encoding="utf-8").read().strip()


def le(nome):
    p = os.path.join(PUB, nome)
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return []


def sem_acento(t):
    return unicodedata.normalize("NFD", t or "").encode("ascii", "ignore").decode().lower().strip()


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", sem_acento(t)).strip("-")


def reais(v):
    return "R$ " + f"{round(v):,}".replace(",", ".")


def e(t):
    return html.escape(str(t or ""), quote=True)


def foto(f):
    if not f:
        return ""
    if f[0] == "~":
        return AE_BASE + f[1:]
    if f.startswith("http"):
        return f
    return MH_BASE + f


def foto_p(f):
    u = foto(f)
    if "robustcrm" in u:
        return re.sub(r"(--small)?(\.\w+)$", r"--small\2", u)
    return u


def cidade_de(ci):
    c = re.sub(r"\s*[-/]\s*SP$", "", ci or "", flags=re.I).strip()
    return c.title() if c.isupper() or c.islower() else c


def bairro_de(br):
    b = (br or "").strip()
    return b.title() if b.isupper() or b.islower() else b


def curto(v):
    """Preco curto para o titulo: R$ 650 mil, R$ 1,2 mi."""
    v = round(v or 0)
    if v >= 1000000:
        return "R$ " + (f"{v / 1e6:.2f}".rstrip("0").rstrip(".")).replace(".", ",") + " mi"
    if v >= 10000:
        return f"R$ {round(v / 1000)} mil"
    return reais(v)


IMOVEIS = []
EXTRA = {"desc": {}, "fotos": {}, "carac": {}, "nomes": []}


def carrega_extras():
    """Descricao, fotos e caracteristicas que a atualizacao do estoque deixou em public/. Se faltar, a pagina sai sem."""
    import glob
    for pasta in ("desc", "fotos"):
        for arq in glob.glob(os.path.join(PUB, pasta, "[0-9][0-9].json")):
            try:
                EXTRA[pasta].update(json.load(open(arq, encoding="utf-8")))
            except Exception:
                pass
    try:
        c = json.load(open(os.path.join(PUB, "carac.json"), encoding="utf-8"))
        EXTRA["carac"], EXTRA["nomes"] = c.get("d") or {}, c.get("nomes") or []
    except Exception:
        pass


def parceiro(i, fin):
    preco = i.get("l") if fin == "aluguel" else i.get("v")
    fotos = [foto(f) for f in (i.get("f") or []) if f]
    if not preco or not fotos:
        return
    if fin == "venda" and str(i.get("c", "")).startswith("WD") and preco < 30000:
        return
    cid, br = cidade_de(i.get("ci")), bairro_de(i.get("br"))
    t, d = i.get("t") or "Imóvel", i.get("d") or 0
    cond = re.sub(r"^Condom[ií]nio:\s*", "", i.get("e") or "", flags=re.I).strip()
    titulo = f"{t}{f' com {d} quarto' + ('s' if d > 1 else '') if d else ''} {'para alugar' if fin == 'aluguel' else 'à venda'}{f' no {br}' if br else ''}{f', {cid}' if cid else ''}"
    cod = str(i["c"])
    mais = [foto(f) for f in (EXTRA["fotos"].get(cod) or []) if f]
    if len(mais) > len(fotos) and mais[0] == fotos[0]:
        fotos = mais
    ca = EXTRA["carac"].get(cod) or [0, 0, 0, []]
    itens = [EXTRA["nomes"][k] for k in (ca[3] if len(ca) > 3 and isinstance(ca[3], list) else []) if isinstance(k, int) and 0 <= k < len(EXTRA["nomes"])]
    IMOVEIS.append(dict(
        cod=cod, spa=("al-" if fin == "aluguel" else "") + cod, fin=fin, tipo=t, titulo=titulo, fc=bool(i.get("fc")),
        cidade=cid, bairro=br, cond=cond, preco=preco, a_partir=False, d=d, s=i.get("s") or 0,
        g=i.get("g") or 0, area=i.get("a") or 0, fotos=fotos[:8], capa=foto_p((i.get("f") or [""])[0]),
        desc=EXTRA["desc"].get(cod) or "", bh=int(ca[0] or i.get("b") or 0), condv=ca[1] or 0, iptu=ca[2] or 0, itens=itens,
        dt=i.get("dt") or "", plantas=[], entrega="",
        url=f"/imovel/{slug(titulo)}-{slug(('al-' if fin == 'aluguel' else '') + cod)}/"))


def lancamentos():
    try:
        dados = json.load(open(os.path.join(AQUI, "seo", "dados.json"), encoding="utf-8"))
        fotos = json.load(open(os.path.join(AQUI, "seo", "fotos.json"), encoding="utf-8"))
    except Exception:
        return
    def img(p):
        if re.match(r"^img/", p):
            return SITE + "/" + p
        if re.match(r"^(https?:|/|data:)", p):
            return p
        return f"https://api.apto.vc/images/realties/{p}.webp?w=1200"
    for r in dados:
        nome, tipo, bairro, zona, entrega, preco, dorm = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
        plantas = r[24] or []
        fa = fotos.get(nome)
        if not fa or not fa[0] or not preco:
            continue
        casa = tipo == "casa"
        qt = f"de {min(dorm)}{' a ' + str(max(dorm)) if len(dorm) > 1 else ''} quartos " if dorm else ""
        titulo = f"{'Casas' if casa else 'Apartamentos'} {qt}no {nome}, {bairro}"
        cid = "Votorantim" if zona == "votorantim" else "Sorocaba"
        ms = [round(p[0]) for p in plantas]
        IMOVEIS.append(dict(
            cod=slug(nome), spa=slug(nome), fin="venda", tipo="Casa" if casa else "Apartamento", titulo=titulo,
            cidade=cid, bairro=bairro, cond=nome, preco=preco, a_partir=True, d=min(dorm) if dorm else 0, s=0,
            g=0, area=min(ms) if ms else 0, fotos=[img(f) for f in fa[0]][:8], capa=img(fa[0][0]), dt="",
            plantas=[(p[0], p[1]) for p in plantas if p[0] and p[1]], entrega=entrega or "", lanc=True,
            url=f"/imovel/{slug(nome)}-lancamento/"))


ESTILO = """*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#1f2329;background:#f4f5f7;line-height:1.55}
a{color:inherit}.w{max-width:1040px;margin:0 auto;padding:0 16px}header{background:#fff;border-bottom:1px solid #e3e5e8}
header .w{display:flex;align-items:center;justify-content:space-between;height:64px}header a.m{font-weight:800;font-size:20px;text-decoration:none}header a.m span{color:#8a9099}
.zap{background:#25d366;color:#fff;text-decoration:none;font-weight:700;border-radius:999px;padding:10px 18px;display:inline-block}
.bt{background:#2b2f36;color:#fff;text-decoration:none;font-weight:700;border-radius:12px;padding:14px 20px;display:inline-block}
nav.mig{font-size:14px;color:#6b717a;margin:18px 0 6px}nav.mig a{text-decoration:none}h1{font-size:28px;line-height:1.2;margin:6px 0 10px}
.pr{font-size:30px;font-weight:800;margin:4px 0 14px}.pr small{font-size:15px;font-weight:500;color:#6b717a}
.ch{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px;padding:0;list-style:none}.ch li{background:#fff;border:1px solid #e3e5e8;border-radius:999px;padding:6px 14px;font-size:15px}
.gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:8px;margin:0 0 20px}.gal img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:12px;background:#dde0e4;display:block}
.cx{background:#fff;border:1px solid #e3e5e8;border-radius:16px;padding:20px;margin:0 0 18px}.cx h2{font-size:20px;margin:0 0 10px}
.acoes{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 22px}table{border-collapse:collapse;width:100%}td{padding:6px 4px;border-bottom:1px solid #eef0f2;vertical-align:top}td[style*=right]{white-space:nowrap}
.lista{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;list-style:none;padding:0;margin:0}
.lista a{display:block;background:#fff;border:1px solid #e3e5e8;border-radius:14px;overflow:hidden;text-decoration:none}.lista img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;background:#dde0e4}
.lista span{display:block;padding:10px 12px;font-size:14px}.lista b{display:block;font-size:16px}
.bai{columns:2 220px;padding-left:18px}footer{background:#2b2f36;color:#c9ced6;margin-top:40px;padding:28px 0;font-size:14px}footer a{color:#fff}
@media(max-width:600px){h1{font-size:23px}.pr{font-size:25px}}"""


def topo():
    return f"""<header><div class="w"><a class="m" href="/">Jackson <span>Pires</span></a><a class="zap" href="https://wa.me/{WHATS}" target="_blank" rel="noopener">WhatsApp</a></div></header>"""


def rodape():
    return f"""<footer><div class="w"><p><b>Jackson Pires · Corretor de imóveis em Sorocaba</b><br>CRECI-SP 323400 · WhatsApp <a href="https://wa.me/{WHATS}">(15) 98843-2387</a> · <a href="https://instagram.com/corretor.jacksonpires" rel="noopener">Instagram</a> · <a href="https://tiktok.com/@corretor.jacksonpires" rel="noopener">TikTok</a> · <a href="https://www.linkedin.com/in/jacksonpires-gerentecomercial" rel="noopener">LinkedIn</a> · <a href="https://maps.app.goo.gl/roZjiH6kVrqGpepv5" rel="noopener">Perfil no Google</a></p>
<p><a href="/">Buscar imóveis</a> · <a href="/minha-casa-minha-vida-sorocaba/">Minha Casa Minha Vida em Sorocaba</a> · <a href="/onde-morar-em-sorocaba/">Onde morar em Sorocaba</a> · <a href="/imoveis/">Todos os imóveis por cidade e bairro</a> · <a href="/cacau/">Imóveis perto do Cacau Park</a></p>
<p>Imóveis da minha carteira e de imobiliárias parceiras. Valores e disponibilidade sujeitos a alteração. Nunca faça pagamento antecipado sem visitar o imóvel.</p></div></footer>"""


def pagina(titulo, desc, canon, corpo, og="", ld=None, pg="pe", im="", og_titulo=""):
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    og = og or SITE + "/novo/og.jpg?v=2"
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title><meta name="description" content="{e(desc)}">{'<meta name="robots" content="noindex">' if canon == "/404.html" else f'<link rel="canonical" href="{SITE}{canon}">'}
<meta name="robots" content="noai, noimageai"><meta name="author" content="Jackson de Almeida Pires">
<meta property="og:type" content="website"><meta property="og:site_name" content="Jackson Pires"><meta property="og:title" content="{e(og_titulo or titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE}{canon}"><meta property="og:image" content="{e(og)}">
<link rel="icon" href="/novo/icone.png">{TRAVA}<style>{ESTILO}</style>{lds}</head><body>{topo()}<main class="w">{corpo}</main>{rodape()}<script src="/jp.js" defer data-pg="{pg}"{f' data-im="{e(im)}"' if im else ''}></script></body></html>"""


AGENTE = {"@type": "RealEstateAgent", "@id": SITE + "/#corretor", "name": "Jackson Pires", "url": SITE + "/",
          "telephone": "+55-15-98843-2387", "identifier": "CRECI-SP 323400"}


def pg_imovel(i, vizinhos):
    aluguel = i["fin"] == "aluguel"
    preco = reais(i["preco"]) + (" por mês" if aluguel else "")
    onde = ", ".join(x for x in [i["bairro"], i["cidade"]] if x)
    fatos = []
    if i["d"]: fatos.append(f"{i['d']}{' ou mais' if i.get('lanc') and i['d'] else ''} quarto{'s' if i['d'] > 1 else ''}")
    if i["s"]: fatos.append(f"{i['s']} suíte{'s' if i['s'] > 1 else ''}")
    if i.get("bh"): fatos.append(f"{i['bh']} banheiro{'s' if i['bh'] > 1 else ''}")
    if i["g"]: fatos.append(f"{i['g']} vaga{'s' if i['g'] > 1 else ''}")
    if i["area"] and i["area"] > 5: fatos.append(f"{'a partir de ' if i.get('lanc') else ''}{round(i['area'])} m²")
    chips = "".join(f"<li>{e(x)}</li>" for x in fatos)
    gal = "".join(f'<img src="{e(u)}" alt="{e(i["titulo"])}, foto {n + 1}{" do condomínio" if i.get("fc") else ""}"{" loading=\"lazy\"" if n else ""} width="640" height="480">' for n, u in enumerate(i["fotos"]))
    msg = f"Olá, Jackson! Vi no seu site o imóvel {i['cod'].upper() if not i.get('lanc') else i['cond']} ({i['titulo']}) e quero saber mais."
    zap = f"https://wa.me/{WHATS}?text=" + __import__("urllib.parse").parse.quote(msg)
    if i.get("lanc"):
        texto = (f"{i['titulo']}. Lançamento com valores a partir de {reais(i['preco'])}"
                 + (f" e entrega prevista para {i['entrega'][5:7]}/{i['entrega'][:4]}" if i["entrega"] else "")
                 + ". Eu te mostro as plantas, a tabela atualizada e faço a simulação do financiamento, inclusive pelo Minha Casa Minha Vida quando o imóvel se encaixa.")
    else:
        texto = (f"{i['tipo']} {'para alugar' if aluguel else 'à venda'}{' no bairro ' + i['bairro'] if i['bairro'] else ''}"
                 f"{', em ' + i['cidade'] if i['cidade'] else ''}{' (' + i['cond'] + ')' if i['cond'] else ''}. "
                 + (f"Tem {', '.join(fatos)}. " if fatos else "")
                 + f"Valor de {preco}. "
                 + ("Agendo a visita com você e cuido da negociação e da papelada." if aluguel else
                    "Agendo a visita, confiro a documentação com você e faço a simulação do financiamento."))
    mes = " · ".join(x for x in [f"Condomínio {reais(i['condv'])}" if i.get("condv") else "", f"IPTU {reais(i['iptu'])}" if i.get("iptu") else ""] if x)
    descricao = ""
    if i.get("desc"):
        par = "".join(f"<p>{e(b).replace(chr(10), '<br>')}</p>" for b in re.split(r"\n\s*\n", i["desc"]) if b.strip())
        descricao = f'<section class="cx"><h2>Descrição</h2>{par}</section>'
    itens = ""
    if i.get("itens"):
        itens = f'<section class="cx"><h2>O que tem</h2><ul class="ch">{"".join(f"<li>{e(x)}</li>" for x in i["itens"])}</ul></section>'
    plantas = ""
    if i["plantas"]:
        linhas = "".join(f"<tr><td>{round(m)} m²</td><td style='text-align:right'>a partir de {reais(p)}</td></tr>" for m, p in i["plantas"])
        plantas = f'<section class="cx"><h2>Plantas e valores</h2><table>{linhas}</table></section>'
    viz = ""
    if vizinhos:
        cards = "".join(f'<li><a href="{v["url"]}"><img src="{e(v["capa"])}" alt="{e(v["titulo"])}" loading="lazy" width="320" height="240"><span><b>{e(reais(v["preco"]))}{"/mês" if v["fin"] == "aluguel" else ""}</b>{e(v["titulo"])}</span></a></li>' for v in vizinhos)
        viz = f'<section><h2 style="font-size:20px">Outros imóveis {"no " + e(i["bairro"]) if i["bairro"] else "na região"}</h2><ul class="lista">{cards}</ul></section>'
    mig = f'<nav class="mig"><a href="/">Início</a> › <a href="/imoveis/{slug(i["cidade"]) or "outras"}/">{e(i["cidade"] or "Outras cidades")}</a>{" › " + e(i["bairro"]) if i["bairro"] else ""}</nav>'
    corpo = f"""{mig}<h1>{e(i['titulo'])}</h1>
<p class="pr">{'<small>a partir de </small>' if i['a_partir'] else ''}{e(reais(i['preco']))}{'<small> por mês</small>' if aluguel else ''}</p>
<ul class="ch">{chips}<li>{e(onde)}</li></ul>
<div class="acoes"><a class="zap" href="{e(zap)}" target="_blank" rel="noopener">Falar com o Jackson no WhatsApp</a><a class="bt" href="/#/imovel/{e(i['spa'])}">Ver todas as fotos e simular a parcela</a></div>
<div class="gal">{gal}</div>{'<p style="color:#6b717a;font-size:14px">Fotos do condomínio. Para conhecer este imóvel, me chama no WhatsApp.</p>' if i.get('fc') else ''}
<section class="cx"><h2>Sobre o imóvel</h2><p>{e(texto)}</p>{f'<p><b>{e(mes)}</b></p>' if mes else ''}<p style="color:#6b717a;font-size:14px">Código {e(i['cod'].upper() if not i.get('lanc') else i['cond'])}. Atendimento de Jackson Pires, corretor de imóveis CRECI-SP 323400.</p></section>
{descricao}{itens}{plantas}{viz}"""
    cod_txt = i["cod"].upper() if not i.get("lanc") else ""
    so_dele = [f"{round(i['area'])} m²" if i["area"] and i["area"] > 5 and not i.get("lanc") else "", curto(i["preco"]) + ("/mês" if aluguel else ""), cod_txt]
    tit = " · ".join([i["titulo"]] + [x for x in so_dele if x])
    if len(tit) > 105:      # nome de bairro muito comprido: sai a area, depois encurta o comeco. Preco e codigo ficam, sao eles que deixam o titulo unico.
        rabo = " · ".join(x for x in so_dele[1:] if x)
        tit = i["titulo"] + " · " + rabo
        if len(tit) > 105:
            tit = i["titulo"][:102 - len(rabo)].rsplit(" ", 1)[0].rstrip(",") + " · " + rabo
    resumo = re.sub(r"\s+", " ", i.get("desc") or "").strip()
    desc = f"{i['titulo']}. {preco}{'. ' + ', '.join(fatos) if fatos else ''}.{' Cód. ' + cod_txt + '.' if cod_txt else ''} Fale com Jackson Pires, corretor CRECI-SP 323400, no WhatsApp."
    ld = [{"@context": "https://schema.org", "@type": "RealEstateListing", "name": i["titulo"], "url": SITE + i["url"],
           "image": i["fotos"][:5], "description": (resumo[:480].rsplit(" ", 1)[0] if len(resumo) > 480 else resumo) or texto,
           **({"datePosted": i["dt"][:10]} if re.match(r"\d{4}-\d\d-\d\d", i["dt"] or "") else {}),
           "offers": {"@type": "Offer", "price": round(i["preco"]), "priceCurrency": "BRL",
                      "businessFunction": "http://purl.org/goodrelations/v1#LeaseOut" if aluguel else "http://purl.org/goodrelations/v1#Sell",
                      "availability": "https://schema.org/InStock", "seller": AGENTE},
           "contentLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": i["cidade"] or None,
                                                              "addressRegion": "SP", "addressCountry": "BR"}}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": i["cidade"] or "Outras cidades", "item": f"{SITE}/imoveis/{slug(i['cidade']) or 'outras'}/"},
              {"@type": "ListItem", "position": 3, "name": i["titulo"], "item": SITE + i["url"]}]}]
    if len(desc) > 160:
        desc = f"{i['titulo']}. {preco}{'. ' + ', '.join(fatos[:3]) if fatos else ''}.{' Cód. ' + cod_txt + '.' if cod_txt else ''} Jackson Pires, CRECI-SP 323400."
    if len(desc) > 160:
        desc = f"{i['titulo']}. {preco}.{' Cód. ' + cod_txt + '.' if cod_txt else ''}"
    if len(desc) > 160:
        desc = desc[:157].rsplit(" ", 1)[0] + "..."
    return pagina(tit, desc, i["url"], corpo, i["capa"], ld, "pi", i["spa"], og_titulo=i["titulo"])


def grava(rel, txt):
    p = os.path.join(PUB, rel.strip("/"), "index.html") if rel.endswith("/") else os.path.join(PUB, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(txt)


def main():
    carrega_extras()
    for i in le("wd.json"):
        parceiro(i, "venda")
    for i in le("mundo.json"):
        parceiro(i, "venda")
    for i in le("aluguel.json"):
        parceiro(i, "aluguel")
    lancamentos()
    # mesma cidade escrita de jeitos diferentes vira uma so (a grafia mais comum)
    def chave(c):
        k = re.sub(r"[^a-z]", "", sem_acento(c))
        k = re.sub(r"sp$", "", k)
        return "aracoiabadaserra" if "aracoiaba" in k else k
    cont = {}
    for i in IMOVEIS:
        if i["cidade"]:
            cont.setdefault(chave(i["cidade"]), {}).setdefault(i["cidade"], 0)
            cont[chave(i["cidade"])][i["cidade"]] += 1
    melhor = {k: max(v, key=lambda n: (v[n], len(n))) for k, v in cont.items()}
    melhor["aracoiabadaserra"] = "Araçoiaba da Serra"
    for i in IMOVEIS:
        if i["cidade"]:
            i["cidade"] = melhor[chave(i["cidade"])]
    vistos, unicos = set(), []
    for i in IMOVEIS:
        if not i.get("lanc"):
            i["titulo"] = re.sub(r", [^,]*$", f", {i['cidade']}", i["titulo"]) if i["cidade"] else i["titulo"]
            i["url"] = f"/imovel/{slug(i['titulo'])}-{slug(i['spa'])}/"
        if i["url"] not in vistos:
            vistos.add(i["url"]); unicos.append(i)
    shutil.rmtree(os.path.join(PUB, "imovel"), ignore_errors=True)
    shutil.rmtree(os.path.join(PUB, "imoveis"), ignore_errors=True)

    por_bairro = {}
    for i in unicos:
        por_bairro.setdefault((i["cidade"], i["bairro"]), []).append(i)
    for i in unicos:
        viz = [v for v in por_bairro[(i["cidade"], i["bairro"])] if v is not i and v["fin"] == i["fin"]][:6]
        grava(i["url"], pg_imovel(i, viz))

    # indice leve para o app de acessos (/acessos/): codigo -> [titulo, preco, foto, endereco, 1 se aluguel]
    shutil.rmtree(os.path.join(PUB, "im"), ignore_errors=True)
    os.makedirs(os.path.join(PUB, "im"), exist_ok=True)
    partes = {}
    for i in unicos:
        k = re.sub(r"[^A-Za-z0-9_-]", "_", i["spa"])[:80]
        n = re.sub(r"\D", "", k)[-2:].zfill(2)
        partes.setdefault(n, {})[k] = [i["titulo"], round(i["preco"]), i["capa"], i["url"], 1 if i["fin"] == "aluguel" else 0]
    for n, v in partes.items():
        json.dump(v, open(os.path.join(PUB, "im", n + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

    cidades = {}
    for i in unicos:
        cidades.setdefault(i["cidade"] or "Outras cidades", []).append(i)
    ordem = sorted(cidades, key=lambda c: (-len(cidades[c]), c))
    total = f"{len(unicos):,}".replace(",", ".")
    itens = "".join(f'<li><a href="/imoveis/{slug(c) if c != "Outras cidades" else "outras"}/">{e(c)}</a> ({len(cidades[c])})</li>' for c in ordem)
    corpo = f"""<nav class="mig"><a href="/">Início</a> › Imóveis</nav><h1>Imóveis em Sorocaba e região por cidade</h1>
<p>Todos os imóveis à venda e para alugar que eu atendo, separados por cidade e bairro. São {total} imóveis entre a minha carteira, lançamentos e imobiliárias parceiras.</p>
<ul class="bai">{itens}</ul>"""
    grava("imoveis/", pagina("Imóveis por cidade e bairro | Jackson Pires", "Imóveis à venda e para alugar em Sorocaba, Votorantim e região, separados por cidade e bairro. Atendimento de Jackson Pires, CRECI-SP 323400.", "/imoveis/", corpo))
    for c in ordem:
        sc = slug(c) if c != "Outras cidades" else "outras"
        bairros = {}
        for i in cidades[c]:
            bairros.setdefault(i["bairro"] or "Outros bairros", []).append(i)
        blocos = []
        for b in sorted(bairros, key=lambda x: sem_acento(x)):
            li = "".join(f'<li><a href="{v["url"]}">{e(v["titulo"])}</a> · {e(reais(v["preco"]))}{"/mês" if v["fin"] == "aluguel" else ""}</li>' for v in sorted(bairros[b], key=lambda v: v["preco"]))
            blocos.append(f'<h2 id="{slug(b)}" style="font-size:19px;margin-top:26px">{e(b)} ({len(bairros[b])})</h2><ul>{li}</ul>')
        indice = " · ".join(f'<a href="#{slug(b)}">{e(b)}</a>' for b in sorted(bairros, key=lambda x: sem_acento(x)))
        corpo = f"""<nav class="mig"><a href="/">Início</a> › <a href="/imoveis/">Imóveis</a> › {e(c)}</nav><h1>Imóveis em {e(c)}</h1>
<p>{len(cidades[c])} imóveis à venda e para alugar em {e(c)}, separados por bairro. Clique no imóvel para ver fotos, valores e falar comigo no WhatsApp.</p>
<p style="font-size:14px">{indice}</p>{''.join(blocos)}"""
        grava(f"imoveis/{sc}/", pagina(f"Imóveis em {c} à venda e para alugar | Jackson Pires",
                                      f"Casas, apartamentos, terrenos e imóveis para alugar em {c}, por bairro. Atendimento de Jackson Pires, corretor CRECI-SP 323400.",
                                      f"/imoveis/{sc}/", corpo))

    import seo_guias
    guias = seo_guias.gera(unicos, pagina, grava, e, reais, SITE, WHATS, AQUI)
    urls = ["/", "/imoveis/", "/cacau/"] + guias + [] + [f"/imoveis/{slug(c) if c != 'Outras cidades' else 'outras'}/" for c in ordem] + [i["url"] for i in unicos]
    # data de cada endereco: a do cadastro do imovel quando existe; guias e listas mudam junto com o estoque
    quando = {i["url"]: i["dt"][:10] for i in unicos if re.match(r"\d{4}-\d\d-\d\d", i.get("dt") or "") and i["dt"][:10] <= HOJE}
    de_imovel = {i["url"] for i in unicos}
    def data(u):
        d = quando.get(u) or ("" if u in de_imovel else HOJE)
        return f"<lastmod>{d}</lastmod>" if d else ""
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"<url><loc>{SITE}{html.escape(u)}</loc>{data(u)}</url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8").write(xml)

    shutil.copy(os.path.join(AQUI, "seo", "llms.txt"), os.path.join(PUB, "llms.txt"))
    corpo = """<h1>Página não encontrada</h1><p>Esse endereço não existe mais ou o imóvel já foi vendido. Veja os imóveis disponíveis:</p>
<p><a class="bt" href="/">Buscar imóveis</a> <a class="bt" href="/imoveis/" style="background:#5b616b">Ver por cidade e bairro</a></p>"""
    open(os.path.join(PUB, "404.html"), "w", encoding="utf-8").write(pagina("Página não encontrada | Jackson Pires", "Página não encontrada.", "/404.html", corpo, pg="p4"))
    print(f"SEO: {len(unicos)} páginas de imóvel, {len(ordem)} cidades, sitemap com {len(urls)} endereços")


main()
