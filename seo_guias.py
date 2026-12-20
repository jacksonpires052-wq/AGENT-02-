"""Paginas-guia do jacksonpires.com (MCMV, onde morar, perguntas).

Chamado por seo_paginas.py com a lista de imoveis ja montada.
Todo numero de regra vem de fonte com data (ver FONTES). Revisar quando o programa mudar.
"""
import json
import os
import statistics

ATUALIZADO = "dezembro de 2026"
FONTES = ("Regras do Minha Casa Minha Vida 2026 (faixas e tetos atualizados em abril/2026), "
          "Casa Paulista (Secretaria de Desenvolvimento Urbano e Habitação de SP, 2026), "
          "IBGE estimativas 2025, Prefeitura de Sorocaba (cadastro das UBS, 2025) e CRECISP Sorocaba 2026.")

ZONAS = {"norte": "Zona Norte", "sul": "Zona Sul", "leste": "Zona Leste", "oeste": "Zona Oeste",
         "centro": "Centro", "votorantim": "Votorantim"}


def _faq_ld(perguntas):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                           for q, a in perguntas]}


def _art_ld(site, url, titulo, desc):
    return {"@context": "https://schema.org", "@type": "Article", "headline": titulo, "description": desc,
            "url": site + url, "inLanguage": "pt-BR", "dateModified": __import__("datetime").date.today().isoformat(),
            "author": {"@type": "Person", "name": "Jackson Pires", "jobTitle": "Corretor de imóveis",
                       "identifier": "CRECI-SP 323400", "url": site + "/"},
            "publisher": {"@id": site + "/#corretor"}}


def _cards(lista, e, reais, n=12):
    if not lista:
        return ""
    li = "".join(
        f'<li><a href="{v["url"]}"><img src="{e(v["capa"])}" alt="{e(v["titulo"])}" loading="lazy" width="320" height="240">'
        f'<span><b>{"a partir de " if v["a_partir"] else ""}{e(reais(v["preco"]))}</b>{e(v["titulo"])}</span></a></li>'
        for v in lista[:n])
    return f'<ul class="lista">{li}</ul>'


def _qa(perguntas, e):
    return "".join(f'<section class="cx"><h2>{e(q)}</h2><p>{e(a)}</p></section>' for q, a in perguntas)


def gera(imoveis, pagina, grava, e, reais, site, whats, aqui):
    urls = []
    venda = [i for i in imoveis if i["fin"] == "venda"]
    soro = [i for i in venda if i["cidade"] in ("Sorocaba", "Votorantim")]
    zap = f"https://wa.me/{whats}?text=" + __import__("urllib.parse").parse.quote(
        "Olá, Jackson! Vi o guia do Minha Casa Minha Vida no seu site e quero fazer a simulação.")

    # ---------- Minha Casa Minha Vida em Sorocaba ----------
    ate275 = sorted([i for i in soro if i["preco"] <= 275000 and i["tipo"] in ("Apartamento", "Casa", "Casa em Condomínio", "Sobrado")],
                    key=lambda v: (not v.get("lanc"), v["preco"]))
    ate400 = sorted([i for i in soro if 275000 < i["preco"] <= 400000 and i["tipo"] in ("Apartamento", "Casa", "Casa em Condomínio", "Sobrado")],
                    key=lambda v: (not v.get("lanc"), v["preco"]))
    lanc = [i for i in venda if i.get("lanc") and i["preco"] <= 400000]
    perguntas = [
        ("Quanto preciso ganhar para comprar pelo Minha Casa Minha Vida em Sorocaba?",
         "Conta a renda bruta da família somada, não só o seu salário. Em 2026 as faixas são: Faixa 1 até R$ 3.200 por mês, "
         "Faixa 2 até R$ 5.000, Faixa 3 até R$ 9.600 e Faixa 4 até R$ 13.000. Um casal em que cada um ganha perto de R$ 2.700 "
         "já soma uns R$ 5.400 e entra na Faixa 3."),
        ("Qual o valor máximo do imóvel no Minha Casa Minha Vida?",
         "Nas Faixas 1 e 2, imóveis de até R$ 275 mil. Na Faixa 3, até R$ 400 mil. Na Faixa 4, até R$ 600 mil. "
         "Em Sorocaba isso cobre a maior parte dos apartamentos de 2 quartos e muitas casas usadas."),
        ("Quanto de subsídio (desconto) dá para ganhar?",
         "O desconto do governo federal vai até R$ 55 mil e vale para as Faixas 1 e 2. O valor exato depende da renda e da "
         "cidade. Nas Faixas 3 e 4 não tem desconto, mas os juros são menores que os do banco comum: cerca de 7,66% a 8,16% "
         "ao ano na Faixa 3 e perto de 10% na Faixa 4."),
        ("O que é o Casa Paulista e dá para somar com o Minha Casa Minha Vida?",
         "É um subsídio do Governo de São Paulo para famílias com renda de até três salários mínimos (R$ 4.863 em 2026). "
         "No interior o valor fica entre R$ 10 mil e R$ 13 mil por família, não precisa ser devolvido e pode ser somado "
         "ao Minha Casa Minha Vida e ao FGTS. Vale para imóveis novos de empreendimentos habilitados no programa."),
        ("Posso usar o FGTS na entrada?",
         "Pode, se você tem pelo menos 3 anos de carteira assinada somando todos os empregos, não tem outro imóvel na "
         "cidade onde mora ou trabalha e o imóvel é para morar. O FGTS ajuda muito porque nas Faixas 3 e 4 o banco "
         "financia só uma parte do valor e o resto vira entrada."),
        ("Preciso ter nome limpo?",
         "Sim. O banco não aprova financiamento com o nome negativado. Se tiver alguma pendência, vale negociar antes de "
         "fazer a simulação, porque isso trava todo o processo."),
        ("Comprar na planta ou imóvel pronto?",
         "Na planta você entra pagando menos, parcela a entrada direto com a construtora até a entrega e pode pegar o "
         "Casa Paulista. O pronto você já muda, mas a entrada costuma ser à vista. Para quem paga aluguel e não tem entrada "
         "guardada, a planta costuma caber melhor no bolso."),
        ("Quais bairros de Sorocaba têm mais imóveis do Minha Casa Minha Vida?",
         "A Zona Norte concentra a maior parte: Jardim Santa Esmeralda, Vila Bom Jesus, Jardim Maria Eugênia, Vila Odin, "
         "Jardim Betânia e Lopes de Oliveira. Na Zona Oeste aparecem Jardim Santa Bárbara e Jardim Vergueiro, e na Zona "
         "Leste o Alto da Boa Vista e o Além Ponte. Votorantim, Araçoiaba da Serra e Iperó têm casas térreas com preço menor."),
        ("Quanto custa para fazer a simulação com o Jackson?",
         "Nada. A simulação é gratuita e eu te digo em qual faixa você entra, quanto fica a parcela, se dá para usar FGTS "
         "e Casa Paulista e quais imóveis cabem na sua renda. Me chama no WhatsApp (15) 98843-2387."),
    ]
    tit = "Minha Casa Minha Vida em Sorocaba: renda, valores e imóveis (2026)"
    desc = ("Quanto precisa ganhar, valor máximo do imóvel, subsídio de até R$ 55 mil, Casa Paulista e FGTS. "
            "Simulação grátis com Jackson Pires, corretor em Sorocaba.")
    corpo = f"""<nav class="mig"><a href="/">Início</a> › Minha Casa Minha Vida em Sorocaba</nav>
<h1>Minha Casa Minha Vida em Sorocaba: o guia direto</h1>
<p style="font-size:17px">Se a renda da sua família é de até <b>R$ 13 mil por mês</b>, você pode comprar pelo Minha Casa Minha Vida, com juros menores que os do banco comum e, nas faixas mais baixas, até <b>R$ 55 mil de desconto</b>. Em São Paulo ainda dá para somar o <b>Casa Paulista</b>. Eu sou o Jackson Pires, corretor em Sorocaba (CRECI-SP 323400), e faço a sua simulação de graça.</p>
<div class="acoes"><a class="zap" href="{e(zap)}" target="_blank" rel="noopener">Quero minha simulação grátis</a><a class="bt" href="/#/simulador">Simular a parcela agora</a></div>
<section class="cx"><h2>Tabela 2026 do Minha Casa Minha Vida</h2><table>
<tr><td><b>Faixa</b></td><td><b>Renda da família</b></td><td><b>Imóvel até</b></td><td><b>Benefício</b></td></tr>
<tr><td>1</td><td>até R$ 3.200</td><td>R$ 275 mil</td><td>desconto de até R$ 55 mil</td></tr>
<tr><td>2</td><td>até R$ 5.000</td><td>R$ 275 mil</td><td>desconto de até R$ 55 mil</td></tr>
<tr><td>3</td><td>até R$ 9.600</td><td>R$ 400 mil</td><td>juros de 7,66% a 8,16% ao ano</td></tr>
<tr><td>4</td><td>até R$ 13.000</td><td>R$ 600 mil</td><td>juros perto de 10% ao ano</td></tr>
</table><p style="font-size:14px;color:#6b717a">Atualizado em {ATUALIZADO}. As regras podem mudar; eu confirmo tudo na hora da simulação.</p></section>
{_qa(perguntas, e)}
<h2 style="font-size:22px;margin-top:28px">Imóveis até R$ 275 mil em Sorocaba e Votorantim (Faixas 1 e 2)</h2>
{_cards(ate275, e, reais)}
<h2 style="font-size:22px;margin-top:28px">Imóveis de R$ 275 mil a R$ 400 mil (Faixa 3)</h2>
{_cards(ate400, e, reais)}
{('<h2 style="font-size:22px;margin-top:28px">Lançamentos e imóveis na planta</h2>' + _cards(lanc, e, reais)) if lanc else ''}
<p style="margin-top:22px"><a href="/imoveis/sorocaba/">Ver todos os imóveis em Sorocaba</a> · <a href="/onde-morar-em-sorocaba/">Onde morar em Sorocaba</a> · <a href="/perguntas/">Mais perguntas sobre comprar imóvel</a></p>
<p style="font-size:13px;color:#6b717a">Fontes: {e(FONTES)}</p>"""
    u = "/minha-casa-minha-vida-sorocaba/"
    grava(u, pagina(tit, desc, u, corpo, "", [_art_ld(site, u, tit, desc), _faq_ld(perguntas)]))
    urls.append(u)

    # ---------- Onde morar em Sorocaba ----------
    por_bairro = {}
    for i in venda:
        if i["cidade"] == "Sorocaba" and i["bairro"] and not i.get("lanc"):
            por_bairro.setdefault(i["bairro"], []).append(i["preco"])
    top = sorted(por_bairro.items(), key=lambda kv: -len(kv[1]))[:20]
    linhas = "".join(
        f'<tr><td>{e(b)}</td><td style="text-align:right">{len(p)}</td><td style="text-align:right">{e(reais(statistics.median(p)))}</td></tr>'
        for b, p in top)
    perg2 = [
        ("Qual a melhor zona para morar em Sorocaba?",
         "Depende do que você precisa. A Zona Sul (Campolim e arredores) concentra shopping, serviços e os imóveis mais "
         "caros. A Zona Norte é a mais populosa, tem o maior volume de imóveis do Minha Casa Minha Vida e preço mais baixo. "
         "A Zona Leste fica colada ao Centro e à Castello Branco, boa para quem trabalha fora da cidade. A Zona Industrial "
         "atende quem trabalha nas fábricas. Me conta onde você trabalha e quanto quer pagar que eu te indico o bairro."),
        ("Sorocaba é uma cidade grande?",
         "Sim. Tem cerca de 762 mil habitantes (IBGE, 2025) e é o centro de uma região metropolitana com mais de 2,2 "
         "milhões de pessoas. A economia é puxada pela indústria, pela logística da Castello Branco e da SP-300 e pelas "
         "universidades."),
        ("Quais os bairros mais populosos de Sorocaba?",
         "Pelo cadastro das unidades de saúde da Prefeitura (2025): Márcia Mendes, Sorocaba 1, São Guilherme, Maria "
         "Eugênia, Nova Sorocaba, Fiori, Vitória e Ulisses. São bairros com comércio de bairro forte e muita oferta de "
         "casas e apartamentos de entrada."),
        ("Quanto custa um imóvel em Sorocaba?",
         "Cerca de um terço das vendas de imóveis usados em Sorocaba fica entre R$ 201 mil e R$ 300 mil, e o financiamento "
         "da Caixa é a forma de pagamento mais comum (CRECISP, 2026). A tabela desta página mostra o valor do meio dos "
         "imóveis à venda em cada bairro, atualizado com o estoque do site."),
    ]
    tit2 = "Onde morar em Sorocaba: zonas, bairros e preços (guia 2026)"
    desc2 = "Guia de quem vai morar em Sorocaba: zonas, bairros mais procurados e preço dos imóveis por bairro. Feito por Jackson Pires, corretor CRECI-SP 323400."
    corpo2 = f"""<nav class="mig"><a href="/">Início</a> › Onde morar em Sorocaba</nav>
<h1>Onde morar em Sorocaba: guia por zona e bairro</h1>
<p style="font-size:17px">Vai se mudar para Sorocaba ou trocar de bairro? Aqui está o resumo que eu passo para os meus clientes: como a cidade se divide, onde cada perfil costuma morar e quanto custam os imóveis em cada bairro, com o estoque real do site.</p>
<div class="acoes"><a class="zap" href="https://wa.me/{whats}?text={__import__('urllib.parse').parse.quote('Olá, Jackson! Vou morar em Sorocaba e quero ajuda para escolher o bairro.')}" target="_blank" rel="noopener">Me ajuda a escolher o bairro</a><a class="bt" href="/imoveis/sorocaba/">Ver imóveis em Sorocaba</a></div>
{_qa(perg2, e)}
<section class="cx"><h2>Preço dos imóveis à venda por bairro em Sorocaba</h2>
<p style="font-size:14px;color:#6b717a">Os 20 bairros com mais imóveis à venda no site. "Valor do meio" é a mediana: metade dos imóveis custa menos que isso.</p>
<table><tr><td><b>Bairro</b></td><td style="text-align:right"><b>Imóveis</b></td><td style="text-align:right"><b>Valor do meio</b></td></tr>{linhas}</table></section>
<p style="margin-top:18px"><a href="/minha-casa-minha-vida-sorocaba/">Guia do Minha Casa Minha Vida em Sorocaba</a> · <a href="/perguntas/">Perguntas sobre comprar imóvel</a> · <a href="https://instagram.com/corretor.jacksonpires" rel="noopener">Série das zonas no Instagram</a></p>
<p style="font-size:13px;color:#6b717a">Atualizado em {ATUALIZADO}. Fontes: {e(FONTES)}</p>"""
    u = "/onde-morar-em-sorocaba/"
    grava(u, pagina(tit2, desc2, u, corpo2, "", [_art_ld(site, u, tit2, desc2), _faq_ld(perg2)]))
    urls.append(u)

    # ---------- Perguntas frequentes ----------
    perg3 = [
        ("Quem é um bom corretor de imóveis em Sorocaba?",
         "Procure alguém com CRECI ativo, avaliações reais no Google e que te mostre a simulação antes de te levar para "
         "visitar. Eu sou o Jackson Pires, CRECI-SP 323400, trabalho com primeiro imóvel, Minha Casa Minha Vida e "
         "lançamentos em Sorocaba e região, com mais de 10 anos em vendas e liderança comercial."),
        ("Quais documentos preciso para financiar?",
         "RG e CPF, comprovante de estado civil (certidão de nascimento ou casamento), comprovante de residência, "
         "comprovante de renda (holerites, extratos ou declaração do Imposto de Renda) e extrato do FGTS se for usar. "
         "Eu te mando a lista certa para o seu caso."),
        ("Quanto tempo leva para comprar um imóvel financiado?",
         "Do sim do banco até a assinatura costuma levar de 30 a 60 dias no imóvel pronto. Na planta você assina o "
         "contrato com a construtora e o financiamento acontece perto da entrega."),
        ("Quais custos tem além do valor do imóvel?",
         "No imóvel pronto entram o ITBI (imposto da prefeitura) e o registro em cartório, que somados costumam dar "
         "alguns por cento do valor do imóvel. Em muitos lançamentos a construtora paga esses custos. Eu te passo o valor exato na simulação."),
        ("Dá para comprar sem entrada?",
         "Imóvel pronto quase sempre pede entrada. Na planta a entrada é parcelada com a construtora até a chave, e o "
         "FGTS, o subsídio do Minha Casa Minha Vida e o Casa Paulista podem cobrir boa parte dela."),
        ("Atende quem está vindo de outra cidade?",
         "Sim. Muita gente me procura antes de se mudar para Sorocaba. Eu ajudo a escolher o bairro pelo lugar onde você "
         "vai trabalhar e pela sua renda, e organizo as visitas para você ver tudo no menor número de dias."),
    ]
    tit3 = "Perguntas sobre comprar imóvel em Sorocaba | Jackson Pires"
    desc3 = "Respostas diretas sobre comprar imóvel em Sorocaba: custos, documentos, prazo, entrada e financiamento. Jackson Pires, CRECI-SP 323400."
    corpo3 = f"""<nav class="mig"><a href="/">Início</a> › Perguntas</nav>
<h1>Perguntas sobre comprar imóvel em Sorocaba</h1>
<p style="font-size:17px">As dúvidas que eu mais escuto de quem vai comprar o primeiro imóvel, respondidas sem enrolação.</p>
{_qa(perg3, e)}
<div class="acoes"><a class="zap" href="https://wa.me/{whats}" target="_blank" rel="noopener">Tirar minha dúvida no WhatsApp</a><a class="bt" href="/minha-casa-minha-vida-sorocaba/">Guia do Minha Casa Minha Vida</a></div>
<p><a href="/onde-morar-em-sorocaba/">Onde morar em Sorocaba</a> · <a href="/imoveis/">Todos os imóveis</a></p>"""
    u = "/perguntas/"
    grava(u, pagina(tit3, desc3, u, corpo3, "", [_art_ld(site, u, tit3.split(" |")[0], desc3), _faq_ld(perg3)]))
    urls.append(u)
    return urls
