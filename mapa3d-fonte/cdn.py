"""Faz o mapa buscar os arquivos pesados no Cloudflare. Uso: cdn.py PASTA https://ENDERECO. Se o Cloudflare falhar, volta sozinho para o proprio site."""
import sys,os,re
R,H=sys.argv[1].rstrip('/'),sys.argv[2].rstrip('/')
J='''<script id="jp-cdn">(function(){var H="%s",R=/^\\/(cidade|dentro|lanc|creta|zafira|lancamentos)\\/.*\\.(bin|webp|json|mp3)$/,X=/\\/(negocios|videos)\\.json$/,off=false,f=window.fetch.bind(window);function u(s){if(off||typeof s!=="string")return null;try{var a=new URL(s,location.href);return a.origin===location.origin&&R.test(a.pathname)&&!X.test(a.pathname)?H+a.pathname+a.search:null}catch(e){return null}}window.fetch=function(s,o){var c=u(s);if(!c)return f(s,o);return f(c,o).then(function(r){if(!r.ok)throw 0;return r},function(){throw 0}).catch(function(){off=true;return f(s,o)})};if(window.THREE){THREE.DefaultLoadingManager.setURLModifier(function(s){return u(s)||s});var L=THREE.TextureLoader.prototype.load;THREE.TextureLoader.prototype.load=function(s,a,b,c){var t=this,k=u(s);if(!k)return L.call(t,s,a,b,c);var T=L.call(t,s,a,b,function(){off=true;var N=L.call(t,s,function(n){T.image=n.image;T.needsUpdate=true;a&&a(T)},b,c)});return T}}})();</script>'''%H
n=0
for d in ('cidade','dentro','creta','zafira'):
    p=f'{R}/{d}/index.html'; s=open(p,encoding='utf-8').read()
    s=re.sub(r'<script id="jp-cdn">.*?</script>','',s,flags=re.S)
    m=re.search(r'<script src="[^"]*three\.min\.js"></script>',s); assert m,p
    s=s[:m.end()]+J+s[m.end():]; s=s.replace('url(pas.webp',f'url({H}/cidade/pas.webp'); s=re.sub(r'(<link rel="preload" as="fetch" crossorigin href=")(?!http)',rf'\g<1>{H}/{d}/',s); open(p,'w',encoding='utf-8').write(s); n+=1
p=R+'/lancamentos/index.html'; s=open(p,encoding='utf-8').read(); s=re.sub(r'src="([a-z]+\.webp)',rf'src="{H}/lancamentos/\1',s); open(p,'w',encoding='utf-8').write(s)
for p in (R+'/index.html',R+'/novo/index.html'):
    if os.path.exists(p):
        s=open(p,encoding='utf-8').read().replace('src="/lancamentos/${',f'src="{H}/lancamentos/${{'); open(p,'w',encoding='utf-8').write(s)
print('cloudflare em',n,'paginas do mapa')
