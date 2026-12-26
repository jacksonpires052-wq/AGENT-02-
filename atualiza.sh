#!/bin/bash
# Atualiza o estoque (Mundo House venda e aluguel, Imobiliaria WD (estoque todo), sem AE; Mundo House dos ultimos 3 anos), fotos, informacoes e descricoes, e publica.
cd ~/site-jackson; U=$(ls -d up/*/ | head -1)
echo "== Mundo House venda"; python3 ${U}mundo.py ~/mundo.json 2>&1 | tail -2 && cp ~/mundo.json public/mundo.json
echo "== Mundo House aluguel"; python3 ${U}mundo.py public/aluguel.json Aluguel 2>&1 | tail -1
echo "== Imobiliaria WD (estoque todo)"; python3 ${U}wd.py ~/wd.json 999 2>&1 | tail -2 && python3 ${U}wd_fotos.py ~/wd.json ~/wd_cache.json 2>&1 | tail -2 && python3 ${U}wd_corrige.py ~/wd.json && cp ~/wd.json public/wd.json
echo "== AE: retirada do site (dez/2026)"; echo "[]" > public/ae.json
echo "== Fotos e informacoes"; python3 ${U}fotos/fotos.py 2>&1 | grep -E "slugs|fotos antes|descricoes completas|ALERTA|ganharam|condominio em|FIM"
echo "== Descricoes"; python3 ${U}desc/desc.py 2>&1 | tail -2
echo "== WD: descricao, IPTU, condominio e itens"; python3 ${U}wd_info.py ~/wd_cache.json public 2>&1 | tail -2
echo "== Caracteristicas"; python3 ${U}fotos/carac.py
echo "== Paginas do Google"; python3 ${U}seo_paginas.py public | tail -1
cp ${U}deploy/jp.js public/jp.js
echo "== Publicando"; firebase deploy --only hosting --project fernandabrandao-ab276 2>&1 | tail -1
echo FIM_ATUALIZA
