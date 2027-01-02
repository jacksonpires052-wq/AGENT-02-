#!/bin/bash
# Publica o mapa 3D e o botao no jacksonpires.com. NAO sobe regras do banco e nao mexe no estoque. Uso: no_ar.sh COMMIT
set -e
cd ~/site-jackson; C=$1; X=$(mktemp -d); curl -fsSL https://codeload.github.com/jacksonpires052-wq/AGENT-02-/tar.gz/$C | tar xz -C $X; U=$(ls -d $X/*/ | head -1)
B=~/bkp_antes_do_mapa; [ -d $B ] || { mkdir $B; cp -r public $B/public; cp firebase.json $B/; }
echo "antes: $(find public -type f | wc -l) arquivos"
bash ${U}mapa_site.sh $U public firebase.json
grep -q 'class="s3d"' public/index.html; grep -q 'jp-nc' public/index.html; ! grep -q 'jacksonpires--' public/index.html
firebase deploy --only hosting --project fernandabrandao-ab276 2>&1 | tail -4
rm -rf $X; echo FIM-NO-AR
