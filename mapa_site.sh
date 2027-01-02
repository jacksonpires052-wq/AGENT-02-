#!/bin/bash
# Poe o mapa 3D dentro do site: mapa_site.sh PASTA_DO_REPOSITORIO PASTA_PUBLIC FIREBASE_JSON
# Chamado pelo no_ar.sh e pelo travas_publica.sh, para a atualizacao do estoque nao apagar o botao nem a trava.
# Liberado pelo Jackson em 02/01/2027. Comentarios e notas ficam escondidos ate ele dizer "pode ligar".
set -e
U=${1%/}; W=$2; F=$3; T=$(mktemp -d)
cp -r $U/mapa3d/. $T/; rm -f $T/index.html
# vai para o ar so o codigo embaralhado
find $T -name '*.pub.js' | while read p; do mv "$p" "${p%.pub.js}.js"; done
find $T/b -name index.html -exec sed -i 's#__H__#https://jacksonpires.com#g' {} +
sed -i 's#</head>#<style id="sem-com">[data-m="mur"],[data-g_^="c|"],[data-g_^="o|"],[data-g_^="n|"],[data-q],\#cmf{display:none!important}</style></head>#' $T/cidade/index.html
grep -q 'id="sem-com"' $T/cidade/index.html; grep -q 'self.CHAVE=' $T/cidade/index.html
cp -r $T/. $W/; rm -rf $T
for f in $W/index.html $W/novo/index.html; do python3 $U/mapa3d-fonte/botao3d.py $f $f.tmp && mv $f.tmp $f; done
python3 $U/mapa3d-fonte/trava_copia.py $W
# arquivos pesados no Cloudflare: so quando o endereco esta em cdn.txt
C=$(cat $U/mapa3d-fonte/cdn.txt 2>/dev/null || true); [ -z "$C" ] || python3 $U/mapa3d-fonte/cdn.py $W $C
python3 - $F <<'P'
import json,sys
c=json.load(open(sys.argv[1])); h=c['hosting']; h=h[0] if isinstance(h,list) else h; L=h.setdefault('headers',[])
for x in L:
    for y in x.get('headers',[]):
        if y['key']=='Permissions-Policy': y['value']='camera=(), microphone=(self), payment=(), usb=()'  # busca por voz do mapa
L[:]=[x for x in L if x.get('source')!='**/*.bin']; L.append({'source':'**/*.bin','headers':[{'key':'Cache-Control','value':'public, max-age=604800'}]})
json.dump(c,open(sys.argv[1],'w'),indent=2)
P
echo "MAPA_NO_SITE: $(find $W -type f | wc -l) arquivos, $(du -sh $W | cut -f1)"
