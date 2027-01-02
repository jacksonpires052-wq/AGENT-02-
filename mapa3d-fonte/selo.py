# selo fixo "interior ilustrativo" em toda tela de dentro (planta, andar e jogo). Roda depois do predio_todos.py e antes do protege.py
M='../mapa3d/'
S='''<div id="ilus" role="note" hidden>Interior ilustrativo. Móveis e decoração não inclusos.</div><style>#ilus{position:fixed;z-index:6;left:14px;top:calc(max(14px,env(safe-area-inset-top)) + 54px);background:#f6c445;color:#1b2430;font-family:inherit;font-weight:600;font-size:11px;line-height:1.2;white-space:nowrap;padding:5px 11px;border-radius:99px;pointer-events:none;box-shadow:0 2px 10px #0004}#ilus[hidden]{display:none}#dica{top:106px!important}#jh{top:calc(max(14px,env(safe-area-inset-top)) + 88px)!important}</style><script>setInterval(()=>{const z=self.zf,e=document.getElementById('ilus');if(!z||!e)return;const d=z.jogo?(z.PR.publico?0:z.dentro.visible):z.modo&&z.modo!=='fora';e.hidden=!d;},250)</script>'''
import re
for f in ('creta','zafira','dentro'):
    p=M+f+'/index.html'; h=open(p).read(); h=re.sub(r'<div id="ilus".*?</script>','',h,flags=re.S); assert h.count('</body>')<=1
    h=h.replace('</body>',S+'</body>') if '</body>' in h else h+S; open(p,'w').write(h); print(f)
