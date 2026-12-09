#!/bin/bash
# Liga o login por e-mail no projeto e grava a chave do app web
P=fernandabrandao-ab276
T=$(gcloud auth print-access-token); A=(-H "Authorization: Bearer $T" -H "Content-Type: application/json" -H "x-goog-user-project: $P")
echo "a) APIs"; gcloud services enable identitytoolkit.googleapis.com firestore.googleapis.com --project $P 2>&1 | tail -1
echo "b) Iniciar login"; curl -s -X POST "${A[@]}" "https://identitytoolkit.googleapis.com/v2/projects/$P/identityPlatform:initializeAuth" -d '{}' | head -c 200; echo
DOMS='["localhost","'$P'.firebaseapp.com","'$P'.web.app","jacksonpires.web.app","jacksonpires.com","www.jacksonpires.com","kaleuleandro.web.app"]'
curl -s -X PATCH "${A[@]}" "https://identitytoolkit.googleapis.com/admin/v2/projects/$P/config?updateMask=signIn.email.enabled,signIn.email.passwordRequired,authorizedDomains" -d '{"signIn":{"email":{"enabled":true,"passwordRequired":true}},"authorizedDomains":'"$DOMS"'}' | python3 -c "import sys,json;j=json.load(sys.stdin);print('ERRO',j['error']['message']) if 'error' in j else print('ok email',j.get('signIn',{}).get('email'))"
echo "c) App web"
ID=$(firebase apps:list WEB --project $P --json 2>/dev/null | python3 -c "import sys,json;r=json.load(sys.stdin).get('result',[]);print(r[0]['appId'] if r else '')")
[ -z "$ID" ] && ID=$(firebase apps:create WEB "Paineis" --project $P --json 2>/dev/null | python3 -c "import sys,json;print(json.load(sys.stdin)['result']['appId'])")
KEY=$(firebase apps:sdkconfig WEB $ID --project $P --json 2>/dev/null | python3 -c "import sys,json;print(json.load(sys.stdin)['result']['sdkConfig']['apiKey'])")
echo "app=${ID:0:12}... key=${KEY:0:6}..."; [ -n "$KEY" ] && echo "$ID $KEY" > ~/fbcfg.txt
echo FIM_AUTH
