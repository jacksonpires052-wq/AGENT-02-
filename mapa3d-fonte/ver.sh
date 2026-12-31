#!/bin/bash
# religa o servidor se caiu e tira os prints: ver.sh "nomes" (vazio = todos)
curl -s -o /dev/null --noproxy 127.0.0.1 http://127.0.0.1:8833/ || { cd /tmp/raiz; setsid nohup python3 -m http.server 8833 --bind 127.0.0.1 >/dev/null 2>&1 & sleep 2; }
cd /home/claude/s3d; for t in m d; do python3 gt.py x $t $1 >/tmp/g$t.txt 2>&1; done
grep -h "ERR \|Error" /tmp/gm.txt /tmp/gd.txt | grep -v TUNN
