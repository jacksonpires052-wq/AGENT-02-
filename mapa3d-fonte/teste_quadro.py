from playwright.sync_api import sync_playwright
import sys
nm='/home/claude/s3d/nm/node_modules/three/'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':700,'height':400}); g.on('pageerror',lambda e:print('ERR',str(e.stack)[:500]))
    # primeiro quadro com hora anterior ao carregamento, como no PC dele
    g.add_init_script("{const r=requestAnimationFrame.bind(self);self.requestAnimationFrame=f=>r(t=>f(self.zf&&!self.__ok?(self.__ok=1,t-900):t))}")
    g.route('**/three.min.js',lambda r:r.fulfill(path=nm+'build/three.js')); g.route('**/OrbitControls.js',lambda r:r.fulfill(path=nm+'examples/js/controls/OrbitControls.js'))
    g.goto('http://127.0.0.1:%s/dentro/?p=rodo'%sys.argv[1]); g.wait_for_function('!!(self.zf&&zf.cam)',timeout=90000); g.wait_for_timeout(9000); f=g.evaluate("zf.ren.info.render.frame"); g.wait_for_timeout(3000); print('quadros',g.evaluate("zf.ren.info.render.frame")-f); g.screenshot(path='/tmp/neg.png',timeout=60000); b.close()
