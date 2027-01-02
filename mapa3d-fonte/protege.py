# trava contra copia nas paginas do mapa (a mesma do site), aviso de direitos e codigo embaralhado para publicar. Roda por ultimo.
import re,subprocess,os,json
M='../mapa3d/'; dep=open('../deploy/novo/index.html').read()
tv=re.search(r'<script>\(function\(\)\{var ok=\["jacksonpires\.com".*?</script>',dep,re.S).group(0)
tv=tv.replace('if(ok.indexOf(h)<0&&','if(ok.indexOf(h)<0&&!/^jacksonpires--[a-z0-9-]+\\.web\\.app$/.test(h)&&',1); assert 'jacksonpires--' in tv
CAB='<!--trava--><!-- (c) 2026-2027 Jackson de Almeida Pires, CRECI-SP 323400. Copia nao autorizada. --><meta name="robots" content="noai, noimageai"><meta name="tdm-reservation" content="1"><meta name="tdm-policy" content="https://jacksonpires.com/direitos/"><meta name="copyright" content="Jackson de Almeida Pires, CRECI-SP 323400"><meta name="jp-origem" content="jacksonpires.com/JP323400">'+tv+'<!--/trava-->'
for f in ('index.html','cidade/index.html','creta/index.html','zafira/index.html','dentro/index.html','lancamentos/index.html'):
    h=open(M+f).read(); h=re.sub(r'<!--trava-->.*?<!--/trava-->','',h,flags=re.S); assert h.count('<head>')==1,f
    i=h.index('<meta charset="utf-8">')+len('<meta charset="utf-8">'); open(M+f,'w').write(h[:i]+CAB+h[i:])
# credito visivel no mapa
p=M+'cidade/index.html'; h=open(p).read()
if 'href="../direitos/"' not in h:
    n=h.count('<span id="ce">'); assert n==1,('ce',n,re.findall(r'.{60}id="ce".{60}',h)); h=h.replace('<span id="ce">','<a href="../direitos/">© Jackson Pires, CRECI 323400</a> · <span id="ce">'); open(p,'w').write(h)
# quem copiar so o .js leva a trava junto
AV="/* (c) 2026-2027 Jackson de Almeida Pires, CRECI-SP 323400, jacksonpires.com. Todos os direitos reservados. Lei 9.609/98 e Lei 9.610/98. Proibido copiar, adaptar ou usar para treinar IA. JP323400 */\n"
LK='if(!/^(localhost|127\\.0\\.0\\.1|(www\\.)?jacksonpires\\.com|(jacksonpires|fernandabrandao-ab276)(--[a-z0-9-]+)?\\.(web\\.app|firebaseapp\\.com))$/.test(location.hostname)){location.replace("https://jacksonpires.com/");throw 0}\n'
T='/home/claude/nmt/node_modules/.bin/terser'
for f in ('cidade/cidade.js','creta/planta.js','creta/predio.js','zafira/planta.js','zafira/predio.js','dentro/dentro.js','dentro/jogo.js','dentro/vida.js','dentro/danca.js','dentro/musica.js','dentro/original.js','arvore.js','cor.js'):
    r=subprocess.run([T,M+f,'--compress','--mangle'],capture_output=True,text=True); assert r.returncode==0,r.stderr
    o=M+f.replace('.js','.pub.js'); open(o,'w').write(AV+LK+r.stdout); print(f,os.path.getsize(M+f),'->',os.path.getsize(o))
