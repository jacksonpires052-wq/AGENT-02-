"""Conta o que esta publicado: descricoes, informacoes, fotos e caracteristicas.
uso: python3 medir.py pasta_public"""
import json, glob, os, sys
P = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/site-jackson/public')


def junta(p):
    D = {}
    for f in glob.glob(os.path.join(P, p, '*.json')):
        try:
            D.update(json.load(open(f)))
        except Exception:
            pass
    return D


def n(arq):
    try:
        return len(json.load(open(os.path.join(P, arq))))
    except Exception:
        return 0


d, i, f = junta('desc'), junta('info'), junta('fotos')
try:
    c = json.load(open(os.path.join(P, 'carac.json')))['d']
except Exception:
    c = {}
wd = lambda D: sum(1 for k in D if k.startswith('WD'))
print('venda %d aluguel %d wd %d | desc %d (wd %d) media %d letras | info %d (wd %d) iptu %d cond %d | fotos %d imoveis %d fotos | carac %d (wd %d)' % (
    n('mundo.json'), n('aluguel.json'), n('wd.json'), len(d), wd(d), sum(len(v) for v in d.values()) // max(1, len(d)),
    len(i), wd(i), sum(1 for v in i.values() if v.get('iptu')), sum(1 for v in i.values() if v.get('cond')),
    len(f), sum(len(v) for v in f.values()), len(c), wd(c)))
