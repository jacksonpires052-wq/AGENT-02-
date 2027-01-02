#!/bin/bash
# Link de teste do mapa 3D. Nao toca no site: usa um canal separado do Firebase, que some em 30 dias
set -e
P=fernandabrandao-ab276; U=https://raw.githubusercontent.com/jacksonpires052-wq/AGENT-02-/${1:-site-jackson-imagens}/mapa3d
D=$(mktemp -d); mkdir $D/public; cd $D
for f in index.html centro.json det.webp cat.webp cat.json; do curl -fsSL $U/$f -o public/$f; done
mkdir public/cidade; for f in index.html cidade.js cidade.json pred.json arv.webp arvm.webp nomes.json mer.json mer.webp cated.json cated.webp ciane.json ciane.webp iguatemi.json iguatemi.webp scid.json scid.webp sshop.json sshop.webp rodo.json rodo.webp videos.json tempo.bin linhas.json malha.bin malha.json pred.bin obras.json imoveis.json escolas.json negocios.json pas.webp; do curl -fsSL $U/cidade/$f -o public/cidade/$f; done
curl -fsSL $U/arvore.pub.js -o public/arvore.js; curl -fsSL $U/cor.pub.js -o public/cor.js; curl -fsSL ${U%/mapa3d}/deploy/jp.js -o public/jp.js; curl -fsSL ${U%/mapa3d}/deploy/robots.txt -o public/robots.txt
mkdir public/direitos; curl -fsSL $U/direitos/index.html -o public/direitos/index.html
mkdir public/zafira public/lancamentos public/creta; for f in index.html planta.js predio.js t1n.webp t2n.webp lazern.webp chao_luzn.webp cena.json torre.bin lazer.bin t1.webp t2.webp lazer.webp chao.webp chao_luz.webp entorno.webp entorno.json ap_A.bin ap_A.webp ap_B.bin ap_B.webp ap_C.bin ap_C.webp ap_D.bin ap_D.webp ap_E1.bin ap_E1.webp ap_E2.bin ap_E2.webp ap_F1.bin ap_F1.webp ap_F2.bin ap_F2.webp m_arb.bin m_arv.bin m_palma.bin m_car0.bin m_car1.bin m_car2.bin m_car3.bin; do curl -fsSL $U/zafira/$f -o public/zafira/$f; done
for f in index.html planta.js predio.js cena.json torre.bin lazer.bin t1.webp t1n.webp lazer.webp lazern.webp chao.webp chao_luz.webp chao_luzn.webp entorno.webp entorno.json ap_A.bin ap_A.webp ap_B.bin ap_B.webp ap_C.bin ap_C.webp ap_D.bin ap_D.webp m_arb.bin m_arv.bin m_palma.bin m_car0.bin m_car1.bin m_car2.bin m_car3.bin; do curl -fsSL $U/creta/$f -o public/creta/$f; done
for f in index.html zafira.webp creta.webp itav.webp camp.webp apoe.webp hort.webp boav.webp dour.webp davo.webp alte.webp vere.webp; do curl -fsSL $U/lancamentos/$f -o public/lancamentos/$f; done
mkdir -p public/lanc; for f in m_arl m_kh0 m_kh1 m_kh2 m_kl0 m_kl1 m_kp; do curl -fsSL $U/lanc/$f.bin -o public/lanc/$f.bin; done
lc(){ k=$1; shift; mkdir -p public/lanc/$k; for f in cena.json ent.json lazer.bin lazer.webp lazern.webp chao.webp chaon.webp $*; do curl -fsSL $U/lanc/$k/$f -o public/lanc/$k/$f; done; }
T2="torre.bin t1.webp t1n.webp t2.webp t2n.webp"; T1="torre.bin t1.webp t1n.webp"; lc itav $T2; lc hort $T2; lc boav $T2; lc camp $T2 t3.webp t3n.webp; lc apoe $T1; lc dour $T1; lc davo $T1; lc alte
pb(){ mkdir -p public/lanc/$1; for f in cena.json lazer.bin lazer.webp lazern.webp chao.webp chaon.webp; do curl -fsSL $U/lanc/$1/$f -o public/lanc/$1/$f; done; }; pb rodo; pb ifsp; pb rodop; pb ifspp
pb vere; curl -fsSL $U/lanc/vere/ent.json -o public/lanc/vere/ent.json; mkdir -p public/dentro/viz; for f in lanc/vere/{torre.bin,t1.webp,t1n.webp,t2.webp,t2n.webp,t3.webp,t3n.webp} dentro/ap_ve{1,2}.{bin,webp} dentro/viz/vere.{json,webp}; do curl -fsSL $U/$f -o public/$f; done
for k in zafira creta; do mkdir -p public/lanc/$k; curl -fsSL $U/lanc/$k/ent.json -o public/lanc/$k/ent.json; done
mkdir -p public/dentro; for f in index.html danca.bin viola.mp3 $(for k in it1 it2 cp46 cp38 cp37 bv46 bv50 ht47 ht43 mr1 mr2 ap97 ap93 ap99 ap91; do echo ap_$k.bin ap_$k.webp; done); do curl -fsSL $U/dentro/$f -o public/dentro/$f; done
mkdir -p public/dentro/viz; for k in itav camp apoe hort boav dour davo rodo ifsp; do for x in json webp; do curl -fsSL $U/dentro/viz/$k.$x -o public/dentro/viz/$k.$x; done; done
mkdir public/b; for k in $(curl -fsSL $U/b/lista.txt); do mkdir public/b/$k; for f in index.html f.jpg; do curl -fsSL $U/b/$k/$f -o public/b/$k/$f; done; sed -i 's#__H__#https://jacksonpires--mapa-e4bn49wv.web.app#g' public/b/$k/index.html; done
# codigo embaralhado, com aviso e trava (protege.py)
for f in cidade/cidade creta/planta creta/predio zafira/planta zafira/predio dentro/dentro dentro/jogo dentro/vida dentro/danca dentro/musica dentro/original; do curl -fsSL $U/$f.pub.js -o public/$f.js; done
grep -q 'self.CHAVE=' public/index.html || { echo "sem chave"; exit 1; }
cat > firebase.json <<'J'
{"hosting":{"site":"jacksonpires","public":"public","headers":[{"source":"**","headers":[{"key":"X-Robots-Tag","value":"noindex, noai, noimageai"},{"key":"tdm-reservation","value":"1"},{"key":"X-Frame-Options","value":"SAMEORIGIN"},{"key":"Content-Security-Policy","value":"frame-ancestors 'self'"},{"key":"X-Content-Type-Options","value":"nosniff"},{"key":"Permissions-Policy","value":"camera=(), payment=(), usb=()"},{"key":"Cache-Control","value":"no-cache"},{"key":"Referrer-Policy","value":"strict-origin-when-cross-origin"}]},{"source":"**/*.@(webp|bin)","headers":[{"key":"Cache-Control","value":"public, max-age=604800"}]}]}}
J
# site completo no link de teste: copia do que esta publicado hoje + botao Sorocaba 3D + mapa. O site real nao muda e as regras do banco nao sobem
S=~/site-jackson; R=${U%/mapa3d}
if [ -f $S/public/novo/index.html ] && [ -f ~/fbcfg.txt ]; then
  curl -fsSL $U/s3d.webp -o public/s3d.webp; curl -fsSL $R/mapa3d-fonte/botao3d.py -o botao3d.py
  cp -r $S/public tudo; rm -f public/index.html public/robots.txt; cp -r public/. tudo/
  python3 botao3d.py $S/public/index.html tudo/index.html; python3 botao3d.py $S/public/novo/index.html tudo/novo/index.html
  curl -fsSL $R/mapa3d-fonte/trava_copia.py -o trava_copia.py; python3 trava_copia.py tudo
  C=$(curl -fsSL $R/mapa3d-fonte/cdn.txt 2>/dev/null || true); [ -z "$C" ] || { curl -fsSL $R/mapa3d-fonte/cdn.py -o cdn.py; python3 cdn.py tudo $C; }
  # a trava contra copia passa a aceitar o endereco de teste (so nesta copia)
  grep -rlF 'if(ok.indexOf(h)<0&&!/\.claude' tudo --include=*.html | tr '\n' '\0' | xargs -0 -r sed -i 's#if(ok.indexOf(h)<0&&!/\\.claude#if(ok.indexOf(h)<0\&\&!/^jacksonpires--[a-z0-9-]+\\.web\\.app$/.test(h)\&\&!/\\.claude#'
  grep -qF 'jacksonpires--[a-z0-9-]+' tudo/index.html || { echo "TRAVA: a pagina inicial mandaria o teste para o site"; exit 1; }
  python3 - $S/firebase.json <<'PY'
import json,sys
t=json.load(open('firebase.json'))['hosting']; c=json.load(open(sys.argv[1]))['hosting']; c=c[0] if isinstance(c,list) else c
for k in ('rewrites','redirects','cleanUrls','trailingSlash'):
    if k in c: t[k]=c[k]
t['public']='tudo'; json.dump({'hosting':t},open('firebase.json','w')); print('site completo:',[k for k in t])
PY
  echo "tamanho: $(du -sh tudo | cut -f1), $(find tudo -type f | wc -l) arquivos"
fi
(command -v firebase >/dev/null && firebase hosting:channel:deploy mapa --project $P --expires 30d --non-interactive || npx -y firebase-tools hosting:channel:deploy mapa --project $P --expires 30d --non-interactive) | grep -iE "url|https|erro|error" 
# prova de data gratis (OpenTimestamps). Se falhar, a publicacao nao para
( mkdir -p ~/provas; cd ~/provas; N=mapa-$(date +%Y%m%d-%H%M).sha256; (cd $D/public; find . -type f -print0 | sort -z | xargs -0 sha256sum) > $N; pip install -q --user opentimestamps-client >/dev/null 2>&1; timeout 60 ~/.local/bin/ots stamp $N >/dev/null 2>&1 && echo "prova de data: $N" ) || true  # PROVA.sha256
echo FIM-MAPA
