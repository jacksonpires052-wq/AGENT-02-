"""Coloca as travas contra copia no site da Fernanda (index.html baixado do site no ar)."""
import re,sys
f=sys.argv[1]
TRAVA='''<!-- Conteúdo, textos, fotos e design: Fernanda Brandão (fernandabrandao.web.app). Todos os direitos reservados. Proibido copiar, clonar ou reproduzir este site, no todo ou em parte. -->
<meta name="robots" content="noai, noimageai">
<meta name="copyright" content="Fernanda Brandão · fernandabrandao.web.app · todos os direitos reservados">
<meta name="author" content="Fernanda Brandão">
<meta name="fb-origem" content="fernandabrandao.web.app/FB2026">
<script>(function(){var ok=["fernandabrandao.web.app","fernandabrandao.firebaseapp.com","localhost","127.0.0.1"];var h=location.hostname;if(ok.indexOf(h)<0&&!/\\.claudeusercontent\\.com$|claude\\.ai$/.test(h)){try{document.documentElement.innerHTML='<div style="font-family:sans-serif;padding:40px;text-align:center"><h2>Este conteúdo pertence a Fernanda Brandão</h2><p>Cópia não autorizada.</p></div>';}catch(e){}var u="https://firestore.googleapis.com/v1/projects/fernandabrandao-ab276/databases/(default)/documents/clones";try{fetch(u,{method:"POST",keepalive:true,headers:{"Content-Type":"application/json"},body:JSON.stringify({fields:{site:{stringValue:"fernandabrandao.web.app"},host:{stringValue:h.slice(0,190)},url:{stringValue:location.href.slice(0,490)},ref:{stringValue:(document.referrer||"").slice(0,490)},t:{timestampValue:new Date().toISOString()}}})});}catch(e){}setTimeout(function(){location.replace("https://fernandabrandao.web.app/");},400);}if(window.top!==window.self){try{if(window.top.location.hostname!==h)throw 0;}catch(e){window.top.location.href=location.href;}}document.addEventListener("contextmenu",function(e){if(e.target&&e.target.closest&&e.target.closest("img,video,picture,svg,figure"))e.preventDefault();});document.addEventListener("dragstart",function(e){if(e.target&&e.target.tagName==="IMG")e.preventDefault();});try{console.log("%cfernandabrandao.web.app · conteúdo protegido. Cópia não autorizada.","font-weight:bold;color:#d71024");}catch(e){}})();</script>
<style>img{-webkit-user-drag:none;-webkit-touch-callout:none}</style>
'''
AVISO='<div aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden">Aviso de direitos: este site e todo o seu conteúdo pertencem a Fernanda Brandão (fernandabrandao.web.app). Não é permitido copiar, clonar ou reproduzir este site ou partes dele.</div>'
s=open(f,encoding='utf-8').read()
AJUSTE='<style id="ajuste-celular">footer.site-footer,.site-footer{padding-left:20px!important;padding-right:20px!important}h1,h2,h3,p,li,b,strong,span,a{overflow-wrap:anywhere}img{max-width:100%;height:auto}</style>'
if 'ajuste-celular' not in s:
    s=s.replace('</head>',AJUSTE+'\n</head>',1)
if 'fb-origem' in s:
    open(f,'w',encoding='utf-8').write(s); print('ja tem travas, ajuste ok'); sys.exit()
s=re.sub(r'(<head[^>]*>)',lambda m:m.group(1)+'\n'+TRAVA,s,count=1)
i=s.index('</head>'); j=s.index('<body',i); k=s.index('>',j)+1
s=s[:k]+'\n'+AVISO+s[k:]
open(f,'w',encoding='utf-8').write(s); print('travas ok')
