#!/bin/bash
# Atualiza o estoque e os dados SEM publicar, para conferir os numeros antes. Depois o p.sh publica.
# Guarda uma copia dos dados de antes em ~/bkp_dados (para voltar atras se algo vier errado).
cd ~/site-jackson && rm -rf up && mkdir up && curl -sL https://codeload.github.com/jacksonpires052-wq/AGENT-02-/tar.gz/site-jackson-imagens | tar xz -C up || exit 1
[ -s ~/wd_cache.json ] || cp up/*/data/wd_cache.json ~/wd_cache.json
U=$(ls -d up/*/ | head -1)
B=~/bkp_dados
# a copia de antes so e refeita se tiver mais de 3 horas (numa segunda tentativa vale a primeira copia)
if [ ! -d $B ] || [ $(( $(date +%s) - $(stat -c %Y $B) )) -gt 10800 ]; then
  rm -rf $B; mkdir -p $B
  cp -r public/fotos public/info public/desc $B/ 2>/dev/null
  cp public/carac.json public/mundo.json public/aluguel.json public/wd.json ~/wd_cache.json $B/ 2>/dev/null
fi
echo "ANTES: $(python3 ${U}medir.py public)"
grep -v "firebase deploy" ${U}atualiza.sh > ~/at_sem.sh
bash ~/at_sem.sh 2>&1 | grep -v "^\s*$"
echo "DEPOIS: $(python3 ${U}medir.py public)"
echo FIM_B
