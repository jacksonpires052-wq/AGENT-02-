# sem bolinhas: alfinete de lugar so aparece ao tocar num tema; Em obra mostra so obra confirmada, sem ponto. Roda depois do lanc3d.py e antes do leve2.py
p='../mapa3d/cidade/cidade.js'; s=open(p).read()
def t_(a,b):
    global s
    if b in s and a not in s: return
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
t_("pts().filter(p=>TSO===null||p[0]===TSO)","TSO===null?[]:pts().filter(p=>p[0]===TSO)")
if "PQn=pz?[]:TSO===null?[]" not in s: raise SystemExit('alfinetes')
t_("'O que cada cor mostra'","'O que tem aqui dentro'")
t_("Toque num tema para ver só ele e os nomes.","Toque num tema para ver onde fica.")
t_(".then(j=>{ OB=j; })",".then(j=>{ j.o=j.o.filter(o=>!o.o); j.v=[]; OB=j; })")
a="      { const V=[]; for(const o of L) V.push(o.x,H(o.x,o.z)+30,o.z); if(V.length){"
if a in s: i=s.index(a); k=s.index("      const R=L.flatMap(o=>(o.L||[]).map(par))",i); s=s[:i]+s[k:]
t_("${OC.map(([n,k])=>`<button data-of=","${OC.filter(([,k])=>!k||T.some(o=>o.g===k)).map(([n,k])=>`<button data-of=")
open(p,'w').write(s)
