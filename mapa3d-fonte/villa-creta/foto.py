import sys
from playwright.sync_api import sync_playwright
nm='/home/claude/s3d/nm/node_modules/three/'; pg=sys.argv[1]; W,H,cel=(390,780,True) if sys.argv[2]=='m' else (1280,720,False)
P=[a.split('::') for a in sys.argv[3:]]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':W,'height':H},reduced_motion='reduce',**({'is_mobile':True,'has_touch':True} if cel else {})); g.on('console',lambda m:m.type in('error','warning') and 'GPU stall' not in m.text and print(m.text[:1500])); g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
    g.route('**/three.min.js',lambda r:r.fulfill(path=nm+'build/three.min.js')); g.route('**/OrbitControls.js',lambda r:r.fulfill(path=nm+'examples/js/controls/OrbitControls.js'))
    g.goto('http://127.0.0.1:8833/%s/'%pg); g.wait_for_function('self.zf',timeout=90000); g.wait_for_timeout(4000)
    for n,js,ms in P: 
        r=g.evaluate(js) if js else None; g.wait_for_timeout(int(ms)); g.screenshot(path=f'/tmp/k_{n}.png',timeout=120000); r and print(n,r)
    b.close()
