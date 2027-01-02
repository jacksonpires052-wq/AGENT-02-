#!/bin/bash
# Publica as travas contra copia no site do Jackson (jacksonpires.com).
set -e
cd ~/site-jackson; U=$(ls -d up/*/ | head -1)
rm -rf public/cacau public/prime public/isabelle public/links public/acessos && cp -r ${U}deploy/cacau ${U}deploy/prime ${U}deploy/isabelle ${U}deploy/links ${U}deploy/acessos public/
cp ${U}deploy/jp.js public/jp.js
cp ${U}deploy/novo/*.webp public/novo/; cp ${U}deploy/novo/index.html public/novo/index.html; cp ${U}deploy/novo/prime/index.html public/novo/prime/index.html; cp ${U}deploy/novo/painel/index.html public/novo/painel/index.html
read ID KEY < ~/fbcfg.txt; sed -i "s/__FBKEY__/$KEY/g; s/__APPID__/$ID/g" public/novo/index.html public/novo/painel/index.html public/isabelle/index.html public/acessos/index.html
cp public/novo/index.html public/index.html; sed -i 's#og:url" content="https://jacksonpires.com/novo/"#og:url" content="https://jacksonpires.com/"#' public/index.html
[ -f public/wd.json ] || { [ -f ${U}deploy/wd.json ] && cp ${U}deploy/wd.json public/wd.json && echo "wd.json do GitHub copiado"; }
python3 ${U}seo_paginas.py public | tail -1
cp ${U}deploy/google*.html public/ 2>/dev/null; cp ${U}deploy/robots.txt public/robots.txt; python3 ${U}travas_firebase.py firebase.json
bash ${U}mapa_site.sh ${U} public firebase.json || echo "AVISO_MAPA: o mapa ou o botao 3D nao entrou, conferir"
# As regras do banco sobem ANTES do site: o contador novo grava campos que so as regras novas aceitam.
# Se as regras nao subirem, o site nao e publicado (o site antigo continua contando normal).
R=$(cd ~/site-jackson && pwd); mkdir -p ~/regras && cp ${U}firestore.rules ~/regras/firestore.rules
(cd ~/regras && echo '{"firestore":{"rules":"firestore.rules"}}' > firebase.json && firebase deploy --only firestore:rules --project fernandabrandao-ab276 > saida.txt 2>&1) || true
grep -q "Deploy complete" ~/regras/saida.txt || { echo "ERRO_REGRAS: as regras nao subiram e o site NAO foi publicado"; tail -6 ~/regras/saida.txt; exit 1; }
cd "$R"
firebase deploy --only hosting --project fernandabrandao-ab276 2>&1 | tail -1
echo FIM_REGRAS
echo FIM_JACKSON
