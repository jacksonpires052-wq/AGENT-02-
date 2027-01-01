import sys; sys.path.insert(0,'.')
import aptos,nav
from PIL import Image,ImageDraw
for k in (sys.argv[1:] or aptos.P):
    c,i=aptos.monta(k); r=nav.nav(k,i); print('  comodos',len(r['r']),[q[0] for q in r['r']] if 0 else '')
