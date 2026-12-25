#!/bin/bash
# Confere o contador de acessos como um visitante qualquer, sem login e sem somar nada:
# gravar sem efeito tem de dar 200, ler tem de dar 403 e uma chave fora da lista tem de dar 403.
P=fernandabrandao-ab276; D=$(TZ=America/Sao_Paulo date +%F)
DOC="projects/$P/databases/(default)/documents/sites/jacksonpires/acessos/$D"
U="https://firestore.googleapis.com/v1/projects/$P/databases/(default)/documents:commit"
grava() { curl -s -o /dev/null -w "%{http_code}" -X POST "$U" -H "Content-Type: application/json" -d "{\"writes\":[{\"update\":{\"name\":\"$DOC\"},\"updateMask\":{\"fieldPaths\":[]},\"updateTransforms\":[{\"fieldPath\":\"$1\",\"increment\":{\"integerValue\":\"$2\"}}]}]}"; }
G=$(grava pg 0); F=$(grava chave_que_nao_existe 1); L=$(curl -s -o /dev/null -w "%{http_code}" "https://firestore.googleapis.com/v1/$DOC")
echo "CONTADOR dia $D | gravar sem efeito: $G (certo 200) | chave fora da lista: $F (certo 403) | ler sem login: $L (certo 403)"
