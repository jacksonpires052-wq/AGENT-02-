# foto.py RAIZ SAIDA [nomes]  : prints do mapa com relevo e satelite de mentira (sem rede)
import sys,io,json,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
raiz,saida=sys.argv[1:3]; quais=sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3] else None; tela=sys.argv[4] if len(sys.argv)>4 else 'd'
nm='/home/claude/t/node_modules/three/'
def ter(r):
    z,x,y=[int(q) for q in r.request.url.split('/terrarium/')[1].replace('.png','').split('/')]
    j,i=np.mgrid[0:256,0:256]; X=(x+i/256)*9784*.917; Y=(y+j/256)*9784*.917
    h=640+45*np.sin(X/2100)*np.cos(Y/1700)+28*np.sin(X/800+1)*np.sin(Y/950)+10*np.sin(X/300)
    if __import__('os').environ.get('BRABO'): h=h+9*np.sin(X/110)*np.sin(Y/90)+4*np.sin(X/45+Y/60)
    v=h+32768; a=np.zeros((256,256,3),np.uint8); a[...,0]=v//256; a[...,1]=v%256; a[...,2]=(v%1)*256
    b=io.BytesIO(); Image.fromarray(a).save(b,'PNG'); r.fulfill(body=b.getvalue(),content_type='image/png',headers={'Access-Control-Allow-Origin':'*'})
def sat(r):
    p=r.request.url.split('?')[0].split('/'); z,y,x=int(p[-3]),int(p[-2]),int(p[-1]); s=2**(18-z)
    j,i=np.mgrid[0:128,0:128]; X=(x+i/128)*s*140; Y=(y+j/128)*s*140; n=np.sin(X/420)*np.cos(Y/530)+.6*np.sin(X/170+Y/230)
    a=np.where((n>.55)[...,None],[44,62,38],np.where((n<-.5)[...,None],[150,140,120],[128,120,104])).astype(float); a+=np.random.default_rng(x*7+y).normal(0,5,a.shape)
    b=io.BytesIO(); Image.fromarray(a.clip(0,255).astype(np.uint8)).save(b,'JPEG'); r.fulfill(body=b.getvalue(),content_type='image/jpeg',headers={'Access-Control-Allow-Origin':'*'})
CAM=json.load(open(__file__.replace('foto.py','cam.json')))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    w,h=(1280,720) if tela=='d' else (390,780)
    g=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce',**({'is_mobile':True,'has_touch':True} if tela=='m' else {}))
    g.on('console',lambda m:m.type in('error','warning') and 'GPU stall' not in m.text and print('CON',m.text[:900])); g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
    g.add_init_script("self.CHAVE='x';try{localStorage.setItem('gesto2','1')}catch(e){}")
    def serve(r):
        f=r.request.url.split('://mapa.test/')[1].split('?')[0]; f=f+'index.html' if f.endswith('/') or not f else f
        try: r.fulfill(path=raiz+'/'+f)
        except Exception: r.fulfill(status=404,body='')
    g.route('**/*',lambda r:r.abort()); g.route('http://mapa.test/**',serve)
    g.route('**/three.min.js',lambda r:r.fulfill(path=nm+'build/three.min.js')); g.route('**/OrbitControls.js',lambda r:r.fulfill(path=nm+'examples/js/controls/OrbitControls.js')); g.route('**/terrarium/**',ter); g.route('**/World_Imagery/**',sat)
    g.goto('http://mapa.test/cidade/'); g.wait_for_function('self.jc',timeout=400000); g.wait_for_timeout(4000)
    print('abertura ms',g.evaluate('Math.round(performance.now())')-4000)
    if quais!=['-']: print('tri vias',g.evaluate("(()=>{let t=0;jc.cena.traverse(o=>{if(o.isMesh&&o.geometry.attributes.aC&&o.geometry.index&&o.material.fragmentShader)t+=o.geometry.index.count/3});return t})()"))
    if tela=='d' and __import__('os').environ.get('LIMPO'): g.add_style_tag(content='body>*:not(#c):not(canvas){visibility:hidden!important}#c{visibility:visible!important}')
    if quais==['audita']: print(json.dumps(g.evaluate(open(__file__.replace('foto.py','audita.js')).read()),indent=0)); raise SystemExit
    if quais==['usa']:
        for n,e,w in (('bairro',"jc.abre('Parque Campolim')",11000),('rota',"jc.fecha();document.querySelector('#flt [data-m=trab],[data-m=rota]')&&document.querySelector('#flt [data-m=trab],[data-m=rota]').click()",3000),('carro',"jc.fecha();jc.voa(-560,420,400,200);jc.comeca('carro')",9000),('pe',"jc.para();jc.comeca('pe')",9000)):
            g.evaluate(e); g.wait_for_timeout(w); g.screenshot(path=f'{saida}/{n}{tela}.png',timeout=180000); print('ok',n)
        raise SystemExit
    for n,(x,z,d,a,inc,noite) in CAM.items():
        if quais and n not in quais: continue
        # camera: alvo x,z; distancia d; azimute a (graus); inclinacao inc (graus acima do chao)
        g.evaluate("([x,z,d,a,i,n])=>{const c=jc.cam,t=jc.ctl.target,r=Math.PI/180,y=jc.H(x,z);jc.fecha();jc.ctl.autoRotate=false;jc.poeHora(n?21:14,1);jc.voa(x,z,d,d*.5);setTimeout(()=>{const P=()=>{t.set(x,y,z);c.position.set(x+d*Math.cos(i*r)*Math.sin(a*r),y+d*Math.sin(i*r),z+d*Math.cos(i*r)*Math.cos(a*r));c.lookAt(t)};P();self.__p=setInterval(P,30);setTimeout(()=>clearInterval(self.__p),6500)},3500)}",[x,z,d,a,inc,noite])
        g.wait_for_timeout(9500); g.screenshot(path=f'{saida}/{n}{tela}.png',timeout=180000); print('ok',n,flush=True)
