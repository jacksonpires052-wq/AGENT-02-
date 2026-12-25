#!/bin/bash
# Refaz as descricoes com o filtro de texto atual, sem buscar nada de novo nos sites de origem, confere e publica.
# Se o filtro falhar nos testes ou sobrar contato ou endereco em alguma descricao, volta as descricoes de antes e NAO publica.
cd ~/site-jackson && rm -rf up && mkdir up && curl -sL https://codeload.github.com/jacksonpires052-wq/AGENT-02-/tar.gz/site-jackson-imagens | tar xz -C up || exit 1
U=$(ls -d up/*/ | head -1)
python3 ${U}teste_texto.py > ~/teste_texto.txt 2>&1 || { tail -5 ~/teste_texto.txt; echo "FILTRO_COM_ERRO: nao mexi em nada"; exit 1; }
tail -1 ~/teste_texto.txt
rm -rf ~/bkp_desc; cp -r public/desc ~/bkp_desc; cp public/carac.json ~/bkp_carac.json
echo "ANTES: $(python3 ${U}medir.py public)"
python3 ${U}desc/desc.py 2>&1 | tail -2
python3 ${U}wd_info.py ~/wd_cache.json public 2>&1 | tail -2
python3 ${U}fotos/carac.py
echo "DEPOIS: $(python3 ${U}medir.py public)"
if ! python3 ${U}confere_texto.py public; then
  rm -rf public/desc; cp -r ~/bkp_desc public/desc; cp ~/bkp_carac.json public/carac.json
  echo "TEXTO_COM_PROBLEMA: voltei as descricoes de antes e NAO publiquei"; exit 1
fi
python3 ${U}wd_corrige.py ~/wd.json && cp ~/wd.json public/wd.json
bash ${U}travas_publica.sh 2>&1 | tail -3
