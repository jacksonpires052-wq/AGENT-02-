#!/bin/bash
# Publica o site do Jackson (sem mexer no site da Fernanda): corrige precos da WD e sobe tudo.
cd ~/site-jackson && rm -rf up && mkdir up && curl -sL https://codeload.github.com/jacksonpires052-wq/AGENT-02-/tar.gz/site-jackson-imagens | tar xz -C up || exit 1
python3 up/*/wd_corrige.py ~/wd.json && cp ~/wd.json public/wd.json
bash up/*/travas_publica.sh 2>&1 | tail -3
