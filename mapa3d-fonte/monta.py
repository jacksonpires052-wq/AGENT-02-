import re
p='cid/cidade.js'; s=open(p).read()
def tira(a,b):
    global s
    i=s.index(a); j=s.index(b,i); assert s.count(a)==1; s=s[:i]+s[j:]
open(p,'w').write(s)
r='/home/claude/sj/mapa3d/cidade/'
k=re.search(r'<script>(self\.CHAVE="[^"]*")</script>',open(r+'index.html').read()).group(1)
h=open('cid/index.html').read(); assert '/*CHAVE*/' in h
open(r+'index.html','w').write(h.replace('/*CHAVE*/',k).replace('src="cidade.js"','src="cidade.js?v=44"'))
open(r+'cidade.js','w').write(s.replace('webp?v=14','webp?v=15'))
