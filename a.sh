cd ~/site-jackson && rm -rf up && mkdir up && curl -sL https://codeload.github.com/jacksonpires052-wq/AGENT-02-/tar.gz/site-jackson-imagens | tar xz -C up || exit 1
[ -s ~/wd_cache.json ] || cp up/*/data/wd_cache.json ~/wd_cache.json
bash up/*/atualiza.sh 2>&1 | grep -v "^\s*$" | tail -25
bash up/*/travas_publica.sh 2>&1 | tail -3
