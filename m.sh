#!/bin/bash
# Link de teste do mapa 3D. Nao toca no site: usa um canal separado do Firebase, que some em 30 dias
set -e
P=fernandabrandao-ab276; U=https://raw.githubusercontent.com/jacksonpires052-wq/AGENT-02-/${1:-site-jackson-imagens}/mapa3d
D=$(mktemp -d); mkdir $D/public; cd $D
for f in index.html centro.json det.webp cat.webp cat.json; do curl -fsSL $U/$f -o public/$f; done
mkdir public/cidade; for f in index.html cidade.js cidade.json pred.json arv.webp arvm.webp nomes.json mer.json mer.webp cated.json cated.webp ciane.json ciane.webp iguatemi.json iguatemi.webp scid.json scid.webp sshop.json sshop.webp rodo.json rodo.webp; do curl -fsSL $U/cidade/$f -o public/cidade/$f; done
grep -q 'self.CHAVE=' public/index.html || { echo "sem chave"; exit 1; }
cat > firebase.json <<'J'
{"hosting":{"site":"jacksonpires","public":"public","headers":[{"source":"**","headers":[{"key":"X-Robots-Tag","value":"noindex"},{"key":"Cache-Control","value":"no-cache"},{"key":"Referrer-Policy","value":"strict-origin-when-cross-origin"}]}]}}
J
(command -v firebase >/dev/null && firebase hosting:channel:deploy mapa --project $P --expires 30d --non-interactive || npx -y firebase-tools hosting:channel:deploy mapa --project $P --expires 30d --non-interactive) | grep -iE "url|https|erro|error" 
echo FIM-MAPA
