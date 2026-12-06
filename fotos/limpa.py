# Deixa em cada imovel so as fotos da mesma pasta da capa (tira fotos de imoveis parecidos que vieram junto)
import json, glob, os
PUB = os.path.expanduser('~/site-jackson/public/')
pasta = lambda f: f.rsplit('/', 1)[0]
antes = depois = mud = 0
for p in glob.glob(PUB + 'fotos/*.json'):
    d = json.load(open(p))
    for c, L in d.items():
        b = pasta(L[0]); N = [f for f in L if pasta(f) == b]
        antes += len(L); depois += len(N); mud += len(N) != len(L); d[c] = N
    json.dump(d, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print('fotos antes:', antes, '| depois:', depois, '| imoveis corrigidos:', mud); print('FIM_LIMPA')
