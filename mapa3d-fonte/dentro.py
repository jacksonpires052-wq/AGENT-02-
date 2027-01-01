# botao "Ver por dentro" nos lancamentos que tem planta (colab/dentro). Roda depois do leve2.py e antes do protege.py
import re
C='../mapa3d/cidade/'; s=open(C+'cidade.js').read(); K='itav camp apoe hort boav dour davo'.split()
if '../dentro/?p=' not in s:
    i=s.index('/*fz*/'); assert s.count('/*fz*/')==1
    s=s[:i]+"for(const l of LANC) if('"+' '.join(K)+"'.split(' ').includes(l.k)) l.b=[['../dentro/?p='+l.k,'Ver por dentro em 3D'],...l.b];"+s[i:]; open(C+'cidade.js','w').write(s)
h=open(C+'index.html').read(); h=re.sub(r'(cidade\.js\?v=)\d+',r'\g<1>54',h); open(C+'index.html','w').write(h)
p='../mapa3d/lancamentos/index.html'; h=open(p).read()
for k in K:
    a=f'<div class="bt"><a href="../cidade/?l={k}">'
    if f'../dentro/?p={k}' not in h: assert h.count(a)==1,k; h=h.replace(a,f'<div class="bt"><a href="../dentro/?p={k}">Entrar nas plantas em 3D</a><a href="../cidade/?l={k}">')
open(p,'w').write(h)
