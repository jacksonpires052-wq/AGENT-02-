"""Limpa a descricao de um anuncio antes de ir para o site.
Tira telefone, link, e-mail, nome de imobiliaria e endereco de rua (inclusive a avenida, estrada ou rodovia onde o imovel fica).
Tira tambem resto de HTML, marcas de texto colado (##, **, >) e as frases prontas da origem.
Corta frase a frase, nunca o texto inteiro."""
import re, html

RUIM = re.compile(r'(\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4})|creci|patrim[oô]nio|mundo\s*house|imobili[aá]ria|\bwd\b|casas\s*em\s*sorocaba|whats|\bzap\b|https?://|www\.|@|\bligue\b|telefone|\bcontato\b|\bcorretor', re.I)
TIPO = r'(?:av\.?|avenida|alameda|al\.|travessa|tv\.|estrada|rod\.?|rodovia)'
RUA = re.compile(
    r'(?i:\bendere[cç]o\b)'
    # rua com nome (palavra com inicial maiuscula ou numero depois de "Rua")
    r'|\b(?:[Rr]ua|RUA|R\.)\s+(?:(?i:d[aeo]s?)\s+)?(?!(?i:sem|tranquila|calma|asfaltada|plana|fechada|particular|principal|residencial|arborizada|larga|de|do|da|com|e|em|bem)\b)[A-ZÀ-Ú0-9][\wÀ-ú.]*'
    # avenida, estrada etc. seguida de numero
    r'|(?i:\b' + TIPO + r'\s+[^,.;\n]{2,40}?,?\s*(?:n[º°o.]?\s*)?\d{2,5}\b)'
    # o imovel fica NA avenida, alameda, travessa, estrada ou rodovia tal (mesmo sem numero)
    r'|(?i:\b(?:n[ao]s?|em)\s+(?:(?:[ao]|charmosa|famosa|conhecida|nobre|movimentada|prestigiada|tradicional|tranquila|bela|linda|importante|principal|pr[oó]pria)\s+)?' + TIPO + r'\s+(?:d[aeo]s?\s+)?)(?!(?i:principal|comercial|movimentada|asfaltada)\b)[A-ZÀ-Ú]'
    # "Localizacao: Avenida tal"
    r'|(?i:\blocaliza[cç][aã]o\s*:\s*(?:n[ao]\s+)?(?:rua|r\.|' + TIPO[3:] + r'\b)'
    r'|(?i:\btravessa\s+d[aeo]s?\s+(?:rua|avenida|av\.?|alameda)\b)'
    r'|(?i:\bfrente\s+(?:para|pra|[aà])\s+(?:[ao]\s+)?(?:rua|avenida|av\.?|alameda|estrada|rodovia)\b)'
    r'|(?i:\besquina\s+(?:(?:com|entre)\s+(?:[ao]s?\s+)?(?:rua|r\.|' + TIPO[3:] + r'|d[aeo]s?\s+(?:rua|r\.|' + TIPO[3:] + r'|oposta\b))')
# resto de codigo de pagina que nao e texto de anuncio
LIXO = re.compile(r':has\(|:is\(|\[data-|=true\]|\]:-?\w|class=|style=|\{\{|\}\}|[<>]|_{2,}|\(preencha')
# frases prontas da origem, que nao dizem nada do imovel
PRONTA = re.compile(r'(?i)^\W*(?:(?:e a[ií],?\s+)?gostou\b|vamos (?:agendar|marcar|visitar)|n[aã]o perca tempo e agende|palavras?[- ]chave|(?:as\s+)?informa[cç][oõ]es (?:est[aã]o|s[aã]o) sujeitas? a altera)')
TAG = re.compile(r'<(?:[^<>"\']|"[^"]*"|\'[^\']*\')*>')
# texto que ja vem grudado da origem (sem espaco entre um item e outro): "garagem.Codigo", "SeparadaCODIGO", "comSala", "7617Gostou", "cozinha1 banheiro"
GRUDE = [re.compile(p) for p in (r'(?<=[.!?:;])(?=[A-ZÀ-Ú][a-zà-ú])', r'(?<=[a-zà-ú])(?=[A-ZÀ-Ú]{2,}\b)', r'(?<=[a-zà-ú])(?<!\bMc)(?=[A-ZÀ-Ú][a-zà-ú])',
                                 r'(?<=\d)(?=[A-ZÀ-Ú][a-zà-ú])', r'(?<=[a-zà-ú]{3})(?=\d+ [A-Za-zÀ-ú])',
                                 r'(?<=[A-Za-zÀ-ú][.!?:;])(?=\d+ [A-Za-zÀ-ú])')]
ITEM = re.compile(r'(?<=[A-Za-zÀ-ú0-9):])-\s(?=[A-ZÀ-Ú0-9])')      # lista grudada: "Quartos- 1 Suite- 2 Vagas"
# frases prontas e codigo do anuncio no meio do texto: saem e viram quebra de linha
MEIO = re.compile(r'(?i)\b(?:e a[ií],?\s+)?gostou\s*(?:\?+|(?=\s*,?\s*vamos (?:agendar|marcar|visitar)))'
                  r'|\bvamos (?:agendar|marcar)(?: uma| a| sua| a sua)? visita\s*[?!.]*|\bvamos visitar\s*[?!.]*'
                  r'|n[aã]o perca tempo e agende(?: j[aá])?(?: a| uma| sua| a sua)? visita\s*[!.?]*'
                  r'|(?:\bas\s+)?\binforma[cç][oõ]es (?:est[aã]o|s[aã]o) sujeitas? a altera[cç][oõ]es?(?: sem (?:aviso )?pr[eé]vio(?: aviso)?)?\s*[.!]*'
                  r'|\bc[oó]d(?:igo)?\.?\s*(?:do im[oó]vel)?\s*:?\s*(?:\d+|x)\b\.?')


def _passo(t, maximo):
    t = t or ''
    # tira as tags (respeitando aspas, porque ha classe com ">" dentro) e desfaz &amp; etc., duas vezes: ha texto escapado em dobro
    for _ in range(2):
        t = re.sub(r'<br\s*/?>|</p>|</li>|</div>|</h\d>', '\n', t, flags=re.I)
        t = TAG.sub(' ', t)
        t = html.unescape(t)
    t = re.sub(r'<br\s*/?>|</p>|</li>|</div>|</h\d>', '\n', t, flags=re.I)
    t = TAG.sub(' ', t)
    t = t.replace('\r', '\n').replace('\xa0', ' ').replace('**', '')
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r' ?\n ?', '\n', t)
    # texto colado de assistente: $47 \text{ m}^2$ vira 47 m²
    t = re.sub(r'\$\s*([\d.,]+)\s*\\?text\s*\{\s*m\s*\}\s*\^\s*\{?2\}?\s*\$', r'\1 m²', t)
    t = re.sub(r'\bm\s*\^\s*2\b', 'm²', t)
    # abreviacao de rua por extenso, para a frase nao ser cortada no ponto da abreviacao
    for ab, ex in (('R', 'Rua'), ('Av', 'Avenida'), ('Al', 'Alameda'), ('Rod', 'Rodovia'), ('Tv', 'Travessa')):
        t = re.sub(r'\b' + ab + r'\.\s+(?=[A-ZÀ-Ú0-9])', ex + ' ', t)
    t = re.sub(r'#[A-Za-zÀ-ú_]\w*', ' ', t)                       # hashtags de rede social
    # com 3 ou mais itens grudados e uma lista: cada item vai para a sua linha; senao, so um espaco
    lista = sum(len(GRUDE[n].findall(t)) for n in (2, 4, 5)) >= 3
    for n, rx in enumerate(GRUDE):
        t = rx.sub('\n' if lista and n in (2, 4, 5) else ' ', t)
    if len(ITEM.findall(t)) >= 3:
        t = ITEM.sub('\n- ', t)
    t = MEIO.sub('\n', t)
    linhas = []
    for l in t.split('\n'):
        l = re.sub(r'[ \t]+', ' ', l).strip()
        l = re.sub(r'^(?:#{1,6}|>+)\s+', '', l)                 # titulo e citacao de texto colado
        l = re.sub(r'^([-*•]\s*)?\?+\s+', r'\1', l).strip()       # emoji que virou "?" na origem
        if not l:
            if linhas and linhas[-1] != '':
                linhas.append('')
            continue
        frases = [f for f in re.split(r'(?<=[.!?])\s+', l)
                  if f and not RUIM.search(f) and not RUA.search(f) and not LIXO.search(f) and not PRONTA.search(f)
                  and re.search(r'[A-Za-zÀ-ú0-9]', f)]
        if frases:
            linhas.append(' '.join(frases))
    while linhas and linhas[-1] == '':
        linhas.pop()
    t = '\n'.join(linhas).strip()
    if len(t) > maximo:
        t = t[:maximo]
        fim = max(t.rfind('. '), t.rfind('.\n'), t.rfind('! '), t.rfind('\n'))
        t = t[:fim + 1].strip() if fim > maximo * 0.6 else t.rsplit(' ', 1)[0]
    return t


def limpa(t, maximo=3000):
    """Repete a limpeza ate o texto parar de mudar: limpar um texto ja limpo nunca muda nada."""
    t = t or ''
    for _ in range(5):
        n = _passo(t, maximo)
        if n == t:
            break
        t = n
    return t
