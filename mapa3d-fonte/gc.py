import sys,io,math,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
nm='/home/claude/s3d/nm/node_modules/three/'; quais=sys.argv[1].split(','); tela=sys.argv[2] if len(sys.argv)>2 else 'd'
def ter(r):
    z,x,y=[int(q) for q in r.request.url.split('/terrarium/')[1].replace('.png','').split('/')]
    j,i=np.mgrid[0:256,0:256]; X=(x+i/256)*9784*.917; Y=(y+j/256)*9784*.917
    h=640+45*np.sin(X/2100)*np.cos(Y/1700)+28*np.sin(X/800+1)*np.sin(Y/950)+10*np.sin(X/300)
    v=h+32768; a=np.zeros((256,256,3),np.uint8); a[...,0]=v//256; a[...,1]=v%256; a[...,2]=(v%1)*256
    b=io.BytesIO(); Image.fromarray(a).save(b,'PNG'); r.fulfill(body=b.getvalue(),content_type='image/png',headers={'Access-Control-Allow-Origin':'*'})
def sat(r):
    p=r.request.url.split('?')[0].split('/'); z,y,x=int(p[-3]),int(p[-2]),int(p[-1]); s=2**(18-z)
    j,i=np.mgrid[0:128,0:128]; X=(x+i/128)*s*140; Y=(y+j/128)*s*140; n=np.sin(X/420)*np.cos(Y/530)+.6*np.sin(X/170+Y/230)
    a=np.where((n>.55)[...,None],[44,62,38],np.where((n<-.5)[...,None],[150,140,120],[128,120,104])).astype(float); a+=np.random.default_rng(x*7+y).normal(0,5,a.shape); 
    b=io.BytesIO(); Image.fromarray(a.clip(0,255).astype(np.uint8)).save(b,'JPEG'); r.fulfill(body=b.getvalue(),content_type='image/jpeg',headers={'Access-Control-Allow-Origin':'*'})
T={'igu':("jc.lugar(jc.TU.K.length?null:JSON.parse(JSON.stringify(self.__ig)))",100),'to3':("jc.tour();jc.TU.t=41",2500),'to1':("jc.tour();jc.TU.t=12.5",2500),'to2':("jc.TU.t=33.5",2500),'and':("document.getElementById('passear').click()",7000),'bu':("jc.fecha();jc.voa(-1373,886,220,90)",9000),'zoo':("(()=>{const q=document.getElementById('q');q.value='zool';q.dispatchEvent(new Event('input'));document.querySelector('#lista [data-l]').click()})()",8000),'uira':("jc.abre('Jardim Uirapuru')",11000),'uira2':("jc.voa(jc.ctl.target.x,jc.ctl.target.z,300,160)",8000),'ruas':("jc.abre('Jardim Marita')",11000),'ruas2':("jc.fecha();jc.voa(jc.ctl.target.x,jc.ctl.target.z,330,200)",9000),'bus0':("document.getElementById('q').focus()",1500),'bus':("(()=>{const q=document.getElementById('q');q.value='shopping';q.dispatchEvent(new Event('input'))})()",1500),'bus2':("document.querySelector('#lista [data-l]').click()",7000),'aer2':("jc.poeTempo(null);jc.AV.t=9;jc.voa(jc.AV.A[0]+300,jc.AV.A[1]+900,520,150)",7000),'hel':("(()=>{const q=jc.AV.he.position;jc.voa(q.x,q.z,200,330)})()",2500),'dbg':("document.title=JSON.stringify([jc.CL.n,jc.CL.c,jc.cam.position.toArray().map(Math.round),jc.ctl.target.toArray().map(Math.round)])",500),'lug2':("jc.muda('lugar')",6000),'chu2':("jc.muda('lugar');jc.poeTempo({nuvem:1,chuva:1,raio:true})",9000),'seco':("jc.poeTempo(null)",9000),'drv':("jc.para();jc.voa(-560,300,400,200);jc.comeca('carro');jc.joy.y=-1",9000),'chuva':("jc.joy.y=0;jc.para();jc.poeTempo({nuvem:1,chuva:1,raio:true});jc.voa(-560,300,900,330)",12000),'lug':("jc.poeTempo(null);jc.muda('lugar');jc.geral()",8000),'aer':("jc.muda('lugar');jc.AV.t=8;jc.voa(jc.AV.A[0],jc.AV.A[1],700,260)",9000),'tp':("document.getElementById('tempo').click()",1500),'matap':("jc.para();jc.voa(-1500,-3000,240,70)",12000),'riox':("jc.para();jc.fecha();jc.voa(-560,300,900,330)",11000),'itu':("jc.para();jc.parque()",9000),'pas':("document.getElementById('passear').click()",1500),'pe':("jc.comeca('pe');jc.joy.y=-1",14000),'carro':("jc.para();jc.comeca('carro')",18000),'trem2':("jc.para();jc.comeca('trem')",16000),'rio2':("jc.para();jc.comeca('rio')",22000),'volta':("jc.para()",5000),'filtro':("jc.filtra(5)",9000),'lista':("document.getElementById('q').focus()",2000),'furtoz':("document.getElementById('q').blur();document.getElementById('lista').hidden=true;jc.muda('furto')",5000),'todas':("jc.muda('furto');jc.filtra(-1);jc.voa(-560,300,900,330)",11000),'riom':("document.querySelector('[data-v=mata]').click()",9000),'geral':("1",3000),'zona':("jc.muda('zona')",5000),'rio':("jc.voa(-560,300,900,330)",9000),'mata':("jc.voa(-1500,-3000,700,240)",12000),'bairro':("jc.fecha();jc.abre('Parque Campolim')",11000),'via':("jc.fecha();jc.voa(-2300,3900,330,120)",12000),'parque':("jc.parque()",9000),'comp':("jc.abre('Wanel Ville')",6000),'trem':("(()=>{const q=jc.TR.v[4].position;jc.voa(q.x,q.z,420,150)})()",9000)}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    w,h=(1280,720) if tela=='d' else (390,780)
    g=b.new_page(viewport={'width':w,'height':h if tela=='d' else 645},reduced_motion='reduce',**({'is_mobile':True,'has_touch':True} if tela=='m' else {})); g.on('console',lambda m:m.type in('error','warning') and 'GPU stall' not in m.text and print(m.text[:900])); g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
    g.add_init_script("self.CHAVE='x';self.JP_API='http://127.0.0.1:8085/v1/';self.webkitSpeechRecognition=self.webkitSpeechRecognition||function(){}")
    g.route('**/three.min.js',lambda r:r.fulfill(path=nm+'build/three.min.js')); g.route('**/OrbitControls.js',lambda r:r.fulfill(path=nm+'examples/js/controls/OrbitControls.js')); g.route('**/terrarium/**',ter); g.route('**/World_Imagery/**',sat)
    g.on('response',lambda r:r.status>=400 and print(r.status,r.url[:120])); g.goto('http://127.0.0.1:8833/cidade/'); g.wait_for_function('self.jc',timeout=240000); g.wait_for_timeout(3000)
    c=g.context.new_cdp_session(g); tt=lambda t,P:c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':k} for k,(x,y) in enumerate(P)]})
    st=lambda:g.evaluate("(()=>{const a=jc.cam.position,b=jc.ctl.target,v=a.clone().sub(b);return [Math.round(b.x),Math.round(b.z),Math.round(v.length()),+Math.atan2(v.x,v.z).toFixed(2),+Math.acos(v.y/v.length()).toFixed(2),visualViewport.scale,jc.bairroSel?1:0]})()")
    g.wait_for_timeout(4000)
    V="JSON.stringify([...document.querySelectorAll('#nomes button')].filter(e=>e.style.visibility==='visible').map(e=>e.textContent))"
    S="[document.querySelector('#card h2')?.textContent,'cartao '+!document.getElementById('card').hidden,'zona '+document.getElementById('fz').value,'volta '+!document.getElementById('volta').hidden,Math.round(jc.cam.position.distanceTo(jc.ctl.target))].join(' | ')"
    ck=lambda q:"document.querySelector('%s').click()"%q
    ck=lambda q:"document.querySelector('%s').click()"%q
    se=lambda i,n:"(()=>{const s=document.getElementById('%s');s.value=[...s.options].find(o=>o.text==='%s').value;s.onchange()})()"%(i,n)
    se=lambda i,n:"(()=>{const s=document.getElementById('%s'),o=[...s.options].find(o=>o.text==='%s');if(!o)return 'SEM';s.value=o.value;s.onchange()})()"%(i,n)
    P=[("document.querySelector('#flt [data-m=trab]').click()",1500,'y'),("document.querySelector('#leg [data-bus=\"1\"]').click()",2500,'y')]
    P+=[(se('tmo','Parque São Bento'),1500,'y'),(se('tw','Zona Industrial'),6500,'y0'),("'Parque São Bento > Zona Industrial: '+jc.GT.rotas().join('  ##  ')",50,'y')]
    P+=[(se('tmo','Wanel Ville'),1500,'y'),(se('tw','Centro'),6500,'y1'),("'Wanel Ville > Centro: '+jc.GT.rotas().join('  ##  ')",50,'y')]
    P+=[(se('tmo','Parque Campolim'),1500,'y'),(se('tw','Centro'),6500,'y2'),("'Parque Campolim > Centro: '+jc.GT.rotas().join('  ##  ')",50,'y')]
    P+=[(se('tmo','Jardim Santa Rosália'),1500,'y'),(se('tw','Parque Campolim'),6500,'y3'),("'Jardim Santa Rosália > Parque Campolim: '+jc.GT.rotas().join('  ##  ')",50,'y')]
    P+=[(se('tmo','Éden'),1500,'y'),(se('tw','Centro'),6500,'y4'),("'Éden > Centro: '+jc.GT.rotas().join('  ##  ')",50,'y')]
    P+=[(se('tmo','Aparecidinha'),1500,'y'),(se('tw','Zona Industrial'),6500,'y5'),("'Aparecidinha > Zona Industrial: '+jc.GT.rotas().join('  ##  ')",50,'y')]
    P+=[(se('tmo','Parque Vitória Régia'),1500,'y'),(se('tw','Centro'),6500,'y6'),("'Parque Vitória Régia > Centro: '+jc.GT.rotas().join('  ##  ')",50,'y')]
    if len(sys.argv)>3: P=[q for q in P if q[2] in sys.argv[3].split(',')]
    for e,t,n in P: print(g.evaluate(e)); g.wait_for_timeout(t); g.screenshot(path=f'/tmp/{n}{tela}.png',timeout=120000)
