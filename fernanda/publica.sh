#!/bin/bash
# Baixa o site da Fernanda no ar, coloca as travas e publica de novo. Guarda copia do original.
set -e
U=$(cd "$(dirname "$0")" && pwd)
mkdir -p ~/fernanda/public ~/fernanda/original && cd ~/fernanda
firebase hosting:sites:list --project fernandabrandao-ab276 | grep -i fernandabrandao
for f in index.html fernanda.jpg og.png; do
  u="https://fernandabrandao.web.app/$f"; [ "$f" = index.html ] && u="https://fernandabrandao.web.app/"
  curl -sfL "$u" -o "public/$f"; [ -f "original/$f" ] || cp "public/$f" "original/$f"
done
ls -la public
python3 "$U/travas.py" public/index.html
cp "$U/../deploy/robots.txt" public/robots.txt
sed -i 's#jacksonpires.com · conteúdo protegido#fernandabrandao.web.app · conteúdo protegido#; /isabelle/d; /novo\/painel/d' public/robots.txt
cat > firebase.json <<'J'
{"hosting":{"site":"fernandabrandao","public":"public","headers":[{"source":"**","headers":[
{"key":"X-Robots-Tag","value":"noai, noimageai"},{"key":"X-Frame-Options","value":"SAMEORIGIN"},
{"key":"Content-Security-Policy","value":"frame-ancestors 'self'"},{"key":"X-Content-Type-Options","value":"nosniff"},
{"key":"Referrer-Policy","value":"strict-origin-when-cross-origin"},{"key":"Strict-Transport-Security","value":"max-age=31536000; includeSubDomains"},{"key":"Permissions-Policy","value":"camera=(), microphone=(), payment=(), usb=()"},{"key":"Cache-Control","value":"no-cache"}]}]}}
J
firebase deploy --only hosting --project fernandabrandao-ab276 2>&1 | tail -2
echo FIM_FERNANDA
