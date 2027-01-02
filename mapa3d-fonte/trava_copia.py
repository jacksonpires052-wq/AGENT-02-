"""Nao deixa copiar: selecao, copiar, recortar, botao direito, arrastar, salvar, ver codigo e imprimir. Campos de digitar e botoes do site que copiam link seguem normais.
Uso: trava_copia.py PASTA. Fica de fora o que so o Jackson usa (acessos e painel). Pode rodar mais de uma vez."""
import sys,os
T='''<style id="jp-nc">body{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}input,textarea,select,[contenteditable]{-webkit-user-select:text;user-select:text}@media print{body{display:none!important}}</style><script>(function(){var c=function(e){var t=e.target;t=t&&t.nodeType===1?t:t&&t.parentElement;return !!(t&&t.closest&&t.closest("input,textarea,select,[contenteditable]"))},n=function(e){if(!e.isTrusted||c(e))return;e.preventDefault()};["copy","cut","contextmenu","dragstart","selectstart"].forEach(function(k){document.addEventListener(k,n,true)});document.addEventListener("keydown",function(e){var k=(e.key||"").toLowerCase(),m=e.ctrlKey||e.metaKey;if((m&&(k==="s"||k==="u"||k==="p"))||(m&&(e.shiftKey||e.altKey)&&(k==="i"||k==="j"||k==="c"))||k==="f12"||(m&&k==="a"&&!c(e))){e.preventDefault()}},true)})();</script>'''
R=sys.argv[1]; n=0
for d,_,F in os.walk(R):
    r=os.path.relpath(d,R).split(os.sep)
    if 'acessos' in r or 'painel' in r: continue
    for f in F:
        if not f.endswith('.html'): continue
        p=os.path.join(d,f); s=open(p,encoding='utf-8',errors='surrogateescape').read()
        if 'id="jp-nc"' in s or '</head>' not in s: continue
        open(p,'w',encoding='utf-8',errors='surrogateescape').write(s.replace('</head>',T+'</head>',1)); n+=1
print('trava de copia em',n,'paginas')
