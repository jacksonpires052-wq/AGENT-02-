# no passeio a pe, mudar a resolucao nao pode mexer no zoom da camera
p='../mapa3d/dentro/dentro.js'; s=open(p).read()
for a,b in (("if(modo==='andar')cam.clearViewOffset();","const jg=!!(self.zf&&zf.jogo); if(modo==='andar'||jg)cam.clearViewOffset();"),("cam.fov=modo==='andar'?(W<H?74:62):38;","cam.fov=jg?(W<H?76:64):modo==='andar'?(W<H?74:62):38;")): assert s.count(a)==1,a; s=s.replace(a,b)
open(p,'w').write(s); p='../mapa3d/dentro/index.html'; h=open(p).read(); assert 'dentro.js?v=14' in h; open(p,'w').write(h.replace('dentro.js?v=14','dentro.js?v=15'))
