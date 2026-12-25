"""Limpa a descricao de um anuncio antes de ir para o site.
Tira telefone, link, e-mail, nome de imobiliaria e endereco de rua. Corta frase a frase, nunca o texto inteiro."""
import re, html

RUIM = re.compile(r'(\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4})|creci|patrim[oô]nio|mundo\s*house|imobili[aá]ria|\bwd\b|casas\s*em\s*sorocaba|whats|\bzap\b|https?://|www\.|@|\bligue\b|telefone|\bcontato\b|\bcorretor', re.I)
# nome de rua (palavra com inicial maiuscula depois de "Rua") ou avenida/estrada seguida de numero
RUA = re.compile(
    r'(?i:\bendere[cç]o\b)'
    r'|\b(?:[Rr]ua|RUA|R\.)\s+(?!(?i:sem|tranquila|calma|asfaltada|plana|fechada|particular|principal|residencial|arborizada|larga|de|do|da|com|e|em|bem)\b)[A-ZÀ-Ú0-9][\wÀ-ú.]*'
    r'|(?i:\b(?:av\.?|avenida|alameda|al\.|travessa|tv\.|estrada|rod\.?|rodovia)\s+[^,.;\n]{2,40}?,?\s*(?:n[º°o.]?\s*)?\d{2,5}\b)')


def limpa(t, maximo=3000):
    t = html.unescape(html.unescape(t or ''))
    t = re.sub(r'<br\s*/?>|</p>|</li>', '\n', t, flags=re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = t.replace('\r', '\n').replace('\xa0', ' ')
    # abreviacao de rua por extenso, para a frase nao ser cortada no ponto da abreviacao
    for ab, ex in (('R', 'Rua'), ('Av', 'Avenida'), ('Al', 'Alameda'), ('Rod', 'Rodovia'), ('Tv', 'Travessa')):
        t = re.sub(r'\b' + ab + r'\.\s+(?=[A-ZÀ-Ú0-9])', ex + ' ', t)
    linhas = []
    for l in t.split('\n'):
        l = re.sub(r'[ \t]+', ' ', l).strip()
        if not l:
            if linhas and linhas[-1] != '':
                linhas.append('')
            continue
        frases = [f for f in re.split(r'(?<=[.!?])\s+', l) if f and not RUIM.search(f) and not RUA.search(f)]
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
