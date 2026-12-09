#!/bin/bash
# Painel do jacksonpires.com: regras, dominios do login, convite de primeiro acesso e deploy
P=fernandabrandao-ab276; SITE=jacksonpires; C=$1
T=$(gcloud auth print-access-token); A=(-H "Authorization: Bearer $T" -H "Content-Type: application/json" -H "x-goog-user-project: $P")
read ID KEY < ~/fbcfg.txt
cd ~/site-jackson && rm -rf up && mkdir up && curl -sL https://codeload.github.com/jacksonpires052-wq/AGENT-02-/tar.gz/$C | tar xz -C up && D=$(ls -d ~/site-jackson/up/*)
echo "1) Regras"; mkdir -p ~/regras && cp $D/firestore.rules ~/regras/ && cd ~/regras && echo '{"firestore":{"rules":"firestore.rules"}}' > firebase.json && firebase deploy --only firestore:rules --project $P --non-interactive 2>&1 | grep -E "Deploy complete|Error|released"; cd ~/site-jackson
echo "2) Dominios do login"
CUR=$(curl -s "${A[@]}" "https://identitytoolkit.googleapis.com/admin/v2/projects/$P/config" | python3 -c "import sys,json;print(json.dumps(sorted(set(json.load(sys.stdin).get('authorizedDomains',[])+['jacksonpires.com','www.jacksonpires.com','jacksonpires.web.app']))))")
curl -s -X PATCH "${A[@]}" "https://identitytoolkit.googleapis.com/admin/v2/projects/$P/config?updateMask=authorizedDomains" -d '{"authorizedDomains":'"$CUR"'}' | python3 -c "import sys,json;j=json.load(sys.stdin);print('ERRO',j['error']['message']) if 'error' in j else print('ok',len(j.get('authorizedDomains',[])),'dominios')"
echo "3) Convite"
COD=$(python3 -c "import secrets;print('JP-'+secrets.token_hex(3).upper())")
curl -s -X PATCH "${A[@]}" "https://firestore.googleapis.com/v1/projects/$P/databases/(default)/documents/convites/$COD" -d '{"fields":{"site":{"stringValue":"'$SITE'"}}}' | grep -o '"site"' | head -1
echo "CODIGO=$COD"
echo "4) Site + painel"
rm -rf public/novo && cp -r $D/deploy/novo public/
sed -i "s/__FBKEY__/$KEY/g; s/__APPID__/$ID/g" public/novo/index.html public/novo/painel/index.html
grep -c "__FBKEY__\|__APPID__" public/novo/index.html public/novo/painel/index.html
firebase deploy --only hosting --project $P --non-interactive 2>&1 | grep -E "Hosting URL|Error"
echo FIM_PAINEL
