#!/bin/bash
# Atualiza o estoque (b.sh), espera terminar, confere os numeros e publica. Se o b.sh ja estiver rodando, so espera.
# Se os numeros vierem estranhos, volta os dados de antes e NAO publica.
cd ~/site-jackson || exit 1
roda() { pgrep -f "at_sem[.]sh|/b[.]sh" > /dev/null; }
inicia() {
  echo "comecando a atualizacao do estoque agora (uns 25 minutos)..."
  curl -sL raw.githubusercontent.com/jacksonpires052-wq/AGENT-02-/site-jackson-imagens/b.sh > ~/b.sh
  nohup bash ~/b.sh > ~/b.log 2>&1 < /dev/null &
  sleep 3
}
# uma atualizacao terminada ha mais de 3 horas nao vale: faz de novo
if grep -q FIM_B ~/b.log 2>/dev/null && [ $(( $(date +%s) - $(stat -c %Y ~/b.log) )) -gt 10800 ]; then roda || inicia; fi
# se nao terminou e nao esta rodando (a maquina do Google desligou no meio), comeca de novo
grep -q FIM_B ~/b.log 2>/dev/null || roda || inicia
volta() {
  B=~/bkp_dados
  for p in fotos info desc; do [ -d $B/$p ] && rm -rf public/$p && cp -r $B/$p public/$p; done
  cp $B/carac.json $B/mundo.json $B/aluguel.json $B/wd.json public/ 2>/dev/null
  cp $B/wd.json ~/wd.json 2>/dev/null; cp $B/mundo.json ~/mundo.json 2>/dev/null; cp $B/wd_cache.json ~/wd_cache.json 2>/dev/null
}
n=0
while ! grep -q FIM_B ~/b.log 2>/dev/null; do
  if ! roda; then
    echo "PAROU: a atualizacao do estoque nao esta rodando e nao terminou. Nada novo foi publicado."
    tail -c 400 ~/b.log 2>/dev/null; exit 1
  fi
  n=$((n+1)); [ $n -gt 180 ] && { echo "DEMOROU: passou de 1 hora. Nada novo foi publicado."; exit 1; }
  [ $((n % 3)) -eq 1 ] && echo "atualizando o estoque... $(date +%H:%M) $(pgrep -af 'python3 up' | sed 's#.*/##' | cut -c1-30 | head -1)"
  sleep 20
done
grep -E "^(ANTES|DEPOIS):" ~/b.log
python3 - <<'PY'
import re, os, sys
t = open(os.path.expanduser('~/b.log')).read()
def nums(rot):
    m = re.search(r'^%s: (.*)$' % rot, t, re.M)
    if not m: return None
    s = m.group(1)
    g = lambda p: int(re.search(p, s).group(1))
    try:
        return dict(venda=g(r'venda (\d+)'), aluguel=g(r'aluguel (\d+)'), wd=g(r'aluguel \d+ wd (\d+)'), desc=g(r'desc (\d+)'),
                    media=g(r'media (\d+)'), info=g(r'info (\d+)'), fotos=g(r'imoveis (\d+) fotos'), carac=g(r'carac (\d+)'))
    except Exception:
        return None
a, d = nums('ANTES'), nums('DEPOIS')
if not a or not d:
    print('CONFERE: nao achei os numeros de antes e depois'); sys.exit(1)
minimo = dict(venda=.7, aluguel=.5, wd=.7, desc=.8, media=.9, info=.8, fotos=.6, carac=.8)
ruim = ['%s caiu de %d para %d' % (k, a[k], d[k]) for k in minimo if d[k] < a[k] * minimo[k]]
if 'Traceback' in t: ruim.append('um dos passos deu erro (Traceback)')
if ruim:
    print('CONFERE: ' + '; '.join(ruim)); sys.exit(1)
print('CONFERE: numeros ok')
PY
if [ $? -ne 0 ]; then
  volta
  echo "DADOS_ESTRANHOS: voltei os dados de antes e NAO publiquei"
  grep -n -B2 -A6 Traceback ~/b.log | tail -20
  exit 1
fi
# nenhuma descricao pode ir para o ar com telefone, link, nome de imobiliaria ou endereco de rua
U=$(ls -d up/*/ | head -1)
if ! python3 ${U}confere_texto.py public; then
  volta
  echo "TEXTO_COM_PROBLEMA: voltei os dados de antes e NAO publiquei"
  exit 1
fi
curl -sL raw.githubusercontent.com/jacksonpires052-wq/AGENT-02-/site-jackson-imagens/p.sh | bash
