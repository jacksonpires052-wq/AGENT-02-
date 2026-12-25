"""Coloca no firebase.json os cabecalhos contra copia e contra o site ser aberto dentro de outro."""
import json,sys
p=sys.argv[1] if len(sys.argv)>1 else "firebase.json"
c=json.load(open(p)); h=c.setdefault("hosting",{}); hs=h.setdefault("headers",[])
hs[:]=[x for x in hs if x.get("source")!="**/*@(html|json)" or not any(y.get("key")=="X-Robots-Tag" for y in x.get("headers",[]))]
hs.append({"source":"**","headers":[
 {"key":"X-Robots-Tag","value":"noai, noimageai"},
 {"key":"X-Frame-Options","value":"SAMEORIGIN"},
 {"key":"Content-Security-Policy","value":"frame-ancestors 'self'"},
 {"key":"X-Content-Type-Options","value":"nosniff"},
 {"key":"Referrer-Policy","value":"strict-origin-when-cross-origin"},{"key":"Strict-Transport-Security","value":"max-age=31536000; includeSubDomains"},{"key":"Permissions-Policy","value":"camera=(), microphone=(), payment=(), usb=()"}]})
hs[:]=[x for x in hs if x.get("source")!="**/*.@(jpg|jpeg|png|webp|avif|gif|svg|mp4|woff2|ico)"]
hs.append({"source":"**/*.@(jpg|jpeg|png|webp|avif|gif|svg|mp4|woff2|ico)","headers":[{"key":"Cache-Control","value":"public, max-age=2592000"}]})
# app de acessos: fora do Google e sempre a versao mais nova
hs[:]=[x for x in hs if x.get("source") not in ("/acessos/**","/acessos/","/acessos")]
for fonte in ("/acessos/**","/acessos/"):
  hs.append({"source":fonte,"headers":[{"key":"X-Robots-Tag","value":"noindex, nofollow, noai, noimageai"},{"key":"Cache-Control","value":"no-cache"}]})
seen=set(); out=[]
for x in hs:
  k=json.dumps(x,sort_keys=True)
  if k not in seen: seen.add(k); out.append(x)
h["headers"]=out
json.dump(c,open(p,"w"),indent=2); print("travas no firebase.json ok")
