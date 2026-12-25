"""Confere as descricoes publicadas: nenhuma pode ter telefone, link, e-mail, nome de imobiliaria,
endereco de rua nem resto de codigo. Tambem avisa se alguma ainda nao passou pelo filtro atual.
uso: python3 confere_texto.py pasta_public   (sai com erro se achar problema)"""
import json, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texto
P = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/site-jackson/public')
D = {}
for f in glob.glob(os.path.join(P, 'desc', '*.json')):
    try:
        D.update(json.load(open(f)))
    except Exception:
        pass
ruins, velhas = [], []
for k, v in D.items():
    if texto.limpa(v) != v:
        velhas.append(k)
    for l in v.split('\n'):
        for f in re.split(r'(?<=[.!?])\s+', l):
            if f and (texto.RUIM.search(f) or texto.RUA.search(f) or texto.LIXO.search(f)):
                ruins.append((k, f[:90]))
print('descricoes: %d | media %d letras | com contato, endereco ou resto de codigo: %d | fora do filtro atual: %d' % (
    len(D), sum(len(v) for v in D.values()) // max(1, len(D)), len(set(k for k, _ in ruins)), len(velhas)))
for k, f in ruins[:8]:
    print('   PROBLEMA', k, '|', f)
if velhas[:8]:
    print('   fora do filtro:', ', '.join(velhas[:8]))
if not D:
    print('   nenhuma descricao encontrada')
sys.exit(1 if (ruins or velhas or not D) else 0)
