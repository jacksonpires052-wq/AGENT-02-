#!/bin/bash
# Atualiza o estoque (Mundo House venda e aluguel, AE ultimos 14 meses), fotos, informacoes e descricoes, e publica.
cd ~/site-jackson; U=$(ls -d up/*/ | head -1)
echo "== Mundo House venda"; python3 ${U}mundo.py ~/mundo.json 2>&1 | tail -2 && cp ~/mundo.json public/mundo.json
echo "== Mundo House aluguel"; python3 ${U}mundo.py public/aluguel.json Aluguel 2>&1 | tail -1
echo "== AE"; python3 ${U}ae.py 2>&1 | tail -2 && python3 ${U}aefinal.py && cp ~/ae.json public/ae.json
echo "== Fotos e informacoes"; python3 ${U}fotos/fotos.py 2>&1 | grep -E "slugs|fotos antes|FIM"
echo "== Descricoes"; python3 ${U}desc/desc.py 2>&1 | tail -1
echo "== Caracteristicas"; python3 ${U}fotos/carac.py
echo "== Publicando"; firebase deploy --only hosting --project fernandabrandao-ab276 2>&1 | tail -1
echo FIM_ATUALIZA
