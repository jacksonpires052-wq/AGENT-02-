import math,random,json,sys,numpy as np
from motor import *; from plantas import P,COR; import decora as DE
BR=(.90,.89,.86); CL=(.80,.79,.76); ESC=(.17,.16,.155); MD=(.72,.57,.42); MDE=(.47,.35,.25); CZ=(.52,.50,.49); CZE=(.30,.30,.31); PT=(.045,.045,.05); LOU=(.93,.93,.92); GR=(.66,.61,.56); VD=(.24,.42,.14)
PD=2.70; HC=1.25; ESP_=.13
def lat(c,x0,x1,y0,y1,z0,z1,cor,mat=LISO,r=.015): c.fofo(x0,x1,y0,y1,z0,z1,cor,mat,r)
def travesseiro(c,x,y,w,d,z,cor,g=0):
    with em(c,x,y,z,g): c.fofo(-w/2,w/2,-d/2,d/2,0,.1,cor,TEC,.045,b=.035)
def lencol(c,W,y0,y1,z,cor,cai=.28,sem=1,on=.012):      # manta com ondas e barra caida
    rd=random.Random(sem); nx,ny=26,12; X=np.linspace(-W/2-cai,W/2+cai,nx+1); L=[]
    f=[(rd.uniform(3,9),rd.uniform(2,7),rd.uniform(0,6)) for _ in range(5)]
    for x in X:
        r=[]
        for y in np.linspace(y0,y1,ny+1):
            e=max(0,abs(x)-W/2); k=min(1,e/.05); w=sum(math.sin(a*x*2+b*y+p) for a,b,p in f)*on
            px=math.copysign(min(abs(x),W/2)+.035*math.sin(min(1,e/.06)*1.57)+(.018*math.sin(y*16+p_)*min(1,e/.2) if (p_:=f[0][2]) or 1 else 0),x); r.append((px,y+(w*.5 if 0 else 0),z+.02-max(0,e-.02)+w*(1-k)*.8+(.0 if e else .01)))
        L.append(r)
    c.ret(L,cor,TEC)
def cama(c,W,D,cor,dupla=1):
    M=min(W,1.42 if dupla else .9); x=W/2
    with em(c,x,0):
        lat(c,-M/2-.03,M/2+.03,.0,.06,0,1.05,MDE if dupla else CL,MOVEL,.02); c.fofo(-M/2,M/2,.06,D-.02,.08,.3,CL,TEC,.03); c.fofo(-M/2+.01,M/2-.01,.07,D-.02,.3,.52,LOU,TEC,.07)
        lencol(c,M-.02,D*.42,D+.015,.565,cor,.30,int(W*99),.007); lencol(c,M,D*.27,D*.47,.59,BR,.26,7,.004)
        n=2 if dupla else 1
        for i in range(n):
            q=(i-.5)*M*.48 if n==2 else 0; travesseiro(c,q,.27,.62 if dupla else .66,.38,.52,LOU,.04*(1-2*i)); travesseiro(c,q,.40,.5,.3,.60,cor,.1*(1-2*i))
def abajur(c,x,y,z):
    c.cil(x,y,.06,z,z+.02,LOU,n=14); c.cil(x,y,.012,z+.02,z+.16,INOXC,INOX,8,topo=False); c.torno(x,y,[(.10,z+.15),(.075,z+.32),(0,z+.325)],(1,.94,.80),TEC,16)
INOXC=(.72,.72,.73)
def vaso_planta(c,x,y,z,r,h,sem=0,n=22,lim=None):
    rd=random.Random(sem+int(x*99)); c.torno(x,y,[(r*.55,z),(r*.75,z+h*.32),(r*.72,z+h*.34),(r*.6,z+h*.30),(0,z+h*.30)],LOU if sem%2 else CZE,LISO,14)
    for i in range(n):
        a=i*2.4+rd.random(); e=.25+1.0*(i/n); k=rd.uniform(.75,1.15); c.folha((x,y,z+h*.3),(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)),h*.85*k,r*.42,.45*math.cos(e),(VD[0]*k,VD[1]*k,VD[2]*k))
        if lim: P_=c.R[-1][0]; P_[...,0]=np.clip(P_[...,0],lim[0],lim[1]); P_[...,1]=np.clip(P_[...,1],lim[2],lim[3])
def cadeira(c,cor=(.50,.46,.42)):                       # origem no assento, encosto em -y
    for x in (-.17,.17):
        for y in (-.17,.17): c.tubo([(x*.85,y*.85,.42),(x*1.15,y*1.15,0)],.013,MDE,MOVEL,6)
    c.fofo(-.22,.22,-.21,.21,.42,.49,cor,TEC,.035)
    a=np.linspace(-1.15,1.15,11); L=[[(math.sin(t)*.235,-math.cos(t)*.23+.03,z) for z in (.47,.62,.78+.06*math.cos(t))] for t in a]; c.ret(L[::-1],cor,TEC); c.ret([[(p[0]*1.1,p[1]*1.1-.004,p[2]) for p in l] for l in L],cor,TEC); c.ret([[l[2],(l[2][0]*1.1,l[2][1]*1.1-.004,l[2][2])] for l in L],cor,TEC)
def movel(c,t,W,D,cor,k):
    if t in('cama','camas'): cama(c,W,D,cor,t=='cama')
    elif t=='criado': lat(c,.01,W-.01,.01,D-.01,.08,.46,LOU,LISO,.02); lat(c,.03,W-.03,D-.015,D+.002,.27,.44,CL,LISO,.008); abajur(c,W*.5,D*.42,.46)
    elif t=='arm':
        n=2 if W<1.3 else 3
        for cam,z0,z in ((0,0,HC),(1,HC,2.35)):
            c.cam=cam; c.cx(0,W,0,D-.03,z0,z,CL,LISO,'xXyY'); c.quad((0,0,z),(W,0,z),(W,D,z),(0,D,z),(.80,.72,.62) if cam==0 else CL,CAPA if cam==0 else LISO)
            for i in range(n): a,b=W*i/n+.006,W*(i+1)/n-.006; c.cx(a,b,D-.03,D,z0+(.05 if cam==0 else 0),z-(.03 if cam else 0),(MD if i%2 else LOU),MOVEL if i%2 else LISO,'xXY')
        c.cam=0
        for i in range(n): a,b=W*i/n+.006,W*(i+1)/n-.006; lat(c,b-.05 if i==0 else a+.03,b-.03 if i==0 else a+.05,D,D+.015,.9,1.2,INOXC,INOX,.004)
    elif t=='tv': 
        lat(c,0,W,.0,D,.18,.52,MD,MOVEL,.012)
        for i in range(3): lat(c,W*i/3+.008,W*(i+1)/3-.008,D-.004,D+.008,.2,.5,MDE,MOVEL,.004)
        w=min(W*.92,1.25); lat(c,W/2-w/2,W/2+w/2,.02,.055,.72,.72+w*.57,PT,INOX,.008); vaso_planta(c,W*.1,D*.5,.52,.05,.22,3,9)
    elif t in('sofa','polt','sofae'):
        cs={'sofa':CZ,'polt':(.33,.30,.28),'sofae':(.33,.30,.28)}[t]; b=.16; D_=min(D,.95); w0,w1=0,W
        c.fofo(w0,w1,.02,D_,.1,.4,cs,TEC,.03); c.fofo(w0,w1,0,.2,.1,.80,cs,TEC,.05)
        for a in (w0,w1-b): c.fofo(a,a+b,.02,D_,.1,.60,cs,TEC,.05)
        n=1 if t=='polt' else 2
        for i in range(n):
            a=w0+b+(w1-w0-2*b)*i/n; e=w0+b+(w1-w0-2*b)*(i+1)/n; c.fofo(a+.005,e-.005,.2,D_+.01,.38,.52,cs,TEC,.05,b=.015); c.fofo(a+.01,e-.01,.14,.33,.5,.88,cs,TEC,.07,b=.02)
        if t!='polt': travesseiro(c,b+.28,.44,.42,.42,.55,cor,.5); travesseiro(c,W-b-.28,.44,.42,.42,.55,LOU,-.4)
    elif t=='pufe': c.fofo(0,W,0,D,.05,.42,(.33,.30,.28),TEC,.06,b=.02)
    elif t=='gela': 
        z=1.76; lat(c,.02,W-.02,.03,D-.06,.03,z,INOXC,INOX,.015); lat(c,.02,W-.02,D-.055,D,.05,1.12,INOXC,INOX,.012); lat(c,.02,W-.02,D-.055,D,1.135,z,INOXC,INOX,.012); lat(c,.07,.095,D,D+.035,.6,1.08,CZE,INOX,.006); lat(c,.07,.095,D,D+.035,1.17,1.5,CZE,INOX,.006)
    elif t=='bancada':
        c.cx(0,W,.02,D-.05,.1,.86,LOU,LISO); c.cx(.0,W,.02,D-.1,0,.1,CZE); n=max(2,round(W/.42))
        for i in range(n): lat(c,W*i/n+.004,W*(i+1)/n-.004,D-.05,D-.03,.12,.84,LOU,LISO,.004); lat(c,W*(i+.5)/n-.07,W*(i+.5)/n+.07,D-.03,D-.015,.78,.795,INOXC,INOX,.003)
        lat(c,-.005,W+.005,0,D,.86,.90,GR,GRAN,.006); c.cx(0,W,0,.02,.9,1.02,GR,GRAN)
        q=W*.68; c.cx(q-.24,q+.24,D*.22,D*.8,.901,.904,INOXC,INOX,'xXyYZ'); c.cx(q-.21,q+.21,D*.27,D*.75,.9045,.905,(.35,.35,.36),INOX,'Z'); c.tubo([(q,D*.14,.9),(q,D*.14,1.12),(q,D*.17,1.18),(q,D*.3,1.19),(q,D*.36,1.13)],.011,INOXC)
        k.append((W,D))
    elif t=='fogao':
        lat(c,.01,W-.01,.03,D-.04,.05,.88,INOXC,INOX,.01); lat(c,.05,W-.05,D-.045,D-.03,.2,.66,PT,INOX,.006); lat(c,.05,W-.05,D-.03,D-.0,.70,.72,INOXC,INOX,.006); c.cx(.02,W-.02,.04,D-.05,.881,.886,PT,INOX,'Z')
        for x in (.28,.72):
            for y in (.3,.68): c.cil(W*x,D*y,.045,.886,.9,CZE,INOX,14); c.disco(W*x,D*y,.085,.905,PT,INOX,18,1,.07)
        for i in range(4): c.cil(W*(.2+.2*i),D-.03,.0,.8,.8,PT)
    elif t=='tanque': lat(c,.02,W-.02,.0,D-.0,.5,.88,LOU,LISO,.03); c.cx(.07,W-.07,.08,D-.06,.881,.882,(.62,.63,.64),LISO,'Z'); lat(c,W*.35,W*.65,.02,.16,0,.5,LOU,LISO,.03); c.tubo([(W/2,.0,1.08),(W/2,.12,1.08),(W/2,.14,1.02)],.012,INOXC)
    elif t=='lava': lat(c,.01,W-.01,.02,D-.02,.03,.9,LOU,LISO,.025); c.disco(W/2,D*.55,.2,.905,(.12,.13,.15),INOX,24); c.disco(W/2,D*.55,.23,.904,INOXC,INOX,24,1,.19); lat(c,.04,W-.04,.03,.12,.9,.96,CL,LISO,.01)
    elif t=='vaso':
        c.torno(W/2,D*.62,[(.11,0),(.12,.14),(.17,.33),(.185,.39),(.18,.41),(.0,.415)],LOU,LISO,22,1.28); c.fofo(W/2-.18,W/2+.18,.02,.2,.36,.76,LOU,LISO,.035); lat(c,W/2-.03,W/2+.03,.08,.12,.76,.77,INOXC,INOX,.006); c.fofo(W/2-.1,W/2+.1,.1,.35,0,.36,LOU,LISO,.03)
    elif t=='pia':
        lat(c,.0,W,.02,D-.02,.5,.8,MD,MOVEL,.008); lat(c,-.0,W,0,D,.8,.84,GR,GRAN,.006); c.fofo(W/2-.17,W/2+.17,D*.24,D*.86,.84,.93,LOU,LISO,.02); c.cx(W/2-.14,W/2+.14,D*.3,D*.8,.9305,.931,(.72,.73,.74),LISO,'Z'); c.tubo([(W/2,D*.13,.84),(W/2,D*.13,1.02),(W/2,D*.35,1.03)],.011,INOXC); c.cam=1; c.cx(W/2-.25,W/2+.25,.005,.02,1.27,1.95,(.75,.82,.85),ESP); c.cam=0
    elif t=='mesaL':                                     # escrivaninha em L: laterais oeste e sul
        z=.74; lat(c,0,.5,0,D,z,z+.035,(.72,.60,.46),MOVEL,.006); lat(c,.5,W,D-.5,D,z,z+.035,(.72,.60,.46),MOVEL,.006); lat(c,W-.04,W,D-.48,D-.02,0,z,LOU); lat(c,.02,.48,0,.04,0,z,LOU); lat(c,.02,.3,D-.35,D-.02,0,z,LOU)
        lat(c,.10,.13,D*.36,D*.36+.55,z+.12,z+.46,PT,INOX,.006); lat(c,.09,.22,D*.36+.22,D*.36+.33,z+.035,z+.05,CZE); lat(c,.26,.40,D*.36+.08,D*.36+.47,z+.035,z+.05,LOU); abajur(c,W-.18,D-.2,z+.035); vaso_planta(c,.2,.16,z+.035,.05,.25,2,10)
def aberturas(p): return [(k,*s) for k in 'djbv' for s in p.get(k,[])]
PORTA=False                                            # pedido de 02/01/2027: plantas sem folha de porta, passagem livre (a porta de entrada fica)
Z_={'d':(0,2.12),'j':(1.0,2.2),'b':(1.55,2.15),'v':(0,2.2)}
def dentro_pf(p,x,y,pad=0): return any(a+pad<x<b-pad and d+pad<y<e-pad for _,a,d,b,e in p['pf'])
def monta(nome):
    p=P[nome]; e=p['esc']; xs=[v for s in p['w'] for v in s[::2]]; ys=[v for s in p['w'] for v in s[1::2]]; OX,OY=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2; X=lambda v:(v-OX)/e; Y=lambda v:(v-OY)/e; t=ESP_/2
    c=Cena(); seg=[(X(a),Y(b),X(d),Y(f)) for a,b,d,f in p['w']]; ab=[(k,X(a),Y(b),X(d),Y(f)) for k,a,b,d,f in aberturas(p)]
    fecha=[]
    for cam,z0,z1 in ((0,0,HC),(1,HC,PD)):
        v=Vox()
        for k,a,b,d,f in p['pf']:
            if k=='ban': 
                q=t+.012; x0,x1,y0,y1=X(a),X(d),Y(b),Y(f)
                if all(any(abs(s[0]-s[2])<.01 and abs(s[0]-xx)<.06 or abs(s[1]-s[3])<.01 and abs(s[1]-yy)<.06 for s in seg) for xx,yy in ((x0,99),(x1,99),(99,y0),(99,y1))): v.soma(x0,x1,y0,y1,z0,z1,LOU,AZUL,(ESC,CAPA)); v.tira(x0+q,x1-q,y0+q,y1-q,z0,z1)
        for a,b,d,f in seg: v.soma(min(a,d)-t,max(a,d)+t,min(b,f)-t,max(b,f)+t,z0,z1,BR,LISO,(ESC,CAPA) if cam==0 else None)
        for m_ in p['mo']:
            if m_[0]=='shaft': v.soma(X(m_[1])-.03,X(m_[3])+.03,Y(m_[2])-.03,Y(m_[4])+.03,z0,z1,BR,LISO,(ESC,CAPA) if cam==0 else None)
        for k,a,b,d,f in ab:
            h0,h1=max(Z_[k][0],z0),min(Z_[k][1],z1); q=t+.05
            if h1>h0: v.tira(min(a,d)-(q if a==d else 0),max(a,d)+(q if a==d else 0),min(b,f)-(q if b==f else 0),max(b,f)+(q if b==f else 0),h0,h1)
        if cam==0:
            for a,b,d,f in p.get('m',[]): v.soma(min(X(a),X(d))-t,max(X(a),X(d))+t,min(Y(b),Y(f))-t,max(Y(b),Y(f))+t,0,1.1,BR,LISO,((.55,.55,.55),LISO))
        v.faz(c,maxl=2.5,cam=cam)
    # pisos, tetos, rodape
    for k,a,b,d,f in p['pf']:
        x0,x1,y0,y1=X(a),X(d),Y(b),Y(f); n=max(1,int((x1-x0)/2.2)); mat={'mad':MAD,'ban':AZUL,'por':PORC,'ter':PORC}[k]; cr={'mad':(.76,.63,.50),'ban':(.86,.86,.85),'por':(.70,.69,.67),'ter':(.62,.61,.60)}[k]
        z=.0 if k!='ban' else -.0; c.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),cr,mat)
        if k!='ter': c.ret([[(x0,y0,PD),(x0,y1,PD)],[(x1,y0,PD),(x1,y1,PD)]],(.95,.95,.94),TETO,np.broadcast_to([0,0,-1.],(2,2,3)),2)
        if k!='ter': DE.spots(c,x0,x1,y0,y1)
    for a,b,d,f in seg: c.quad((min(a,d)-t,min(b,f)-t,-.012),(max(a,d)+t,min(b,f)-t,-.012),(max(a,d)+t,max(b,f)+t,-.012),(min(a,d)-t,max(b,f)+t,-.012),(.5,.5,.5))
    ob=[(X(m[1]),Y(m[2]),X(m[3]),Y(m[4])) for m in p['mo'] if m[3] and m[0] not in('tapr','tapq','tapc','arm')]
    ext=[]
    for k,a,b,d,f in ab:
        hz=b==f; L=abs(d-a)+abs(f-b); x0,y0=min(a,d),min(b,f); z0,z1=Z_[k]; al=ESC if k in 'jbv' else LOU
        with em(c,x0,y0,0,0 if hz else math.pi/2):       # u ao longo do vao, v atraves
            s=.035
            if k!='d':
                for q0,q1,w0,w1 in ((0,L,z0,z0+s),(0,L,z1-s,z1),(0,s,z0,z1),(L-s,L,z0,z1)): 
                    for cam,h0,h1 in ((0,w0,min(w1,HC)),(1,max(w0,HC),w1)):
                        if h1>h0: c.cam=cam; c.cx(q0,q1,-.04,.04,h0,h1,al)
                n=2 if k!='b' else 1
                for i in range(n):
                    u0,u1=s+(L-2*s)*i/n-(.02 if i else 0),s+(L-2*s)*(i+1)/n+(.02 if n>1 and not i else 0); vv=.014*(1-2*i) if n>1 else 0
                    if k=='v' and i: u0-=(u1-u0)*.62; u1-=(L-2*s)/n*.62          # folha aberta
                    for q0,q1 in ((u0,u0+.03),(u1-.03,u1)):
                        for cam,h0,h1 in ((0,z0+s,min(z1-s,HC)),(1,max(z0+s,HC),z1-s)):
                            if h1>h0: c.cam=cam; c.cx(q0,q1,vv-.01,vv+.01,h0,h1,al)
                    for cam,h0,h1 in ((0,z0+s,min(z1-s,HC)),(1,max(z0+s,HC),z1-s)):
                        if h1>h0: c.vidro((u0,vv,h0),(u1,vv,h0),(u1,vv,h1),(u0,vv,h1),cam)
                c.cam=0
                if k in 'jv' and L>.9:
                    ar={}
                    for sg in (-1,1):
                        mx,my=(a+d)/2*e+OX+(0 if hz else -sg*.3*e),(b+f)/2*e+OY+(sg*.3*e if hz else 0); q=[(g_[3]-g_[1])*(g_[4]-g_[2]) for g_ in p['pf'] if g_[1]<mx<g_[3] and g_[2]<my<g_[4] and g_[0]!='ban']; ar[sg]=max(q) if q else 0
                    sg=max(ar,key=ar.get)
                    if ar[sg]:
                        tem=[1,1]
                        for m_ in p['mo']:
                            if m_[0] not in('cama','camas','arm','gela','tv','escr','criado','shaft') or not m_[3]: continue
                            u0,u1=(X(m_[1])-x0,X(m_[3])-x0) if hz else (Y(m_[2])-y0,Y(m_[4])-y0); w0_,w1_=(Y(m_[2])-y0,Y(m_[4])-y0) if hz else (x0-X(m_[3]),x0-X(m_[1])); n0=min(abs(w0_),abs(w1_)); mesmo=(w0_+w1_)*sg>0 and n0<.3
                            if not mesmo or m_[0] in('cama','camas') and len(m_)>5 and m_[5] not in(('N','S') if hz else ('E','W')): continue
                            for q_,(a0,a1) in enumerate(((-.14,.30),(L-.30,L+.14))):
                                if u0<a1 and u1>a0: tem[q_]=0
                        DE.cortina(c,L,sg,k=='v',tem=tem)
                if k in 'jb' and z0<HC: c.fofo(-.03,L+.03,-t-.02,t+.02,z0-.03,z0,GR,GRAN,.006)
            else:
                fora=[sg for sg in (-1,1) if not dentro_pf(p,(a+d)/2*e+OX+(0 if hz else sg*.3*e),(b+f)/2*e+OY+(sg*.3*e if hz else 0))]
                for q0,q1 in ((-.0,.03),(L-.03,L)):
                    for cam,h0,h1 in ((0,0,HC),(1,HC,2.12)): c.cam=cam; c.cx(q0,q1,-t-.015,t+.015,h0,h1,LOU)
                c.cam=1; c.cx(.03,L-.03,-t-.015,t+.015,2.09,2.12,LOU); 
                if fora:
                    ext.append((x0,y0,L,hz))
                    for cam,h0,h1 in ((0,0,HC),(1,HC,2.09)): c.cam=cam; c.cx(.03,L-.03,-.02,.02,h0,h1,MDE,MOVEL,topo=ESC)
                    c.cam=0; v_=fora[0]*-1; c.cx(L-.14,L-.05,min(v_*.02,v_*.07),max(v_*.02,v_*.07),1.0,1.03,INOXC,INOX)
        if PORTA and k=='d' and not fora:                          # folha aberta encostada na parede mais proxima
            best=None
            for e0 in (0,1):
                hx,hy=(x0+(L-.03 if e0 else .03),y0) if hz else (x0,y0+(L-.03 if e0 else .03))
                for sg in (-1,1):
                    x2,y2=(hx,hy+sg*(L+t)) if hz else (hx+sg*(L+t),hy); mx,my=(hx+x2)/2,(hy+y2)/2
                    pa=min([99]+[abs(s[0]-mx) if hz and s[0]==s[2] and min(s[1],s[3])-.1<my<max(s[1],s[3])+.1 else abs(s[1]-my) if not hz and s[1]==s[3] and min(s[0],s[2])-.1<mx<max(s[0],s[2])+.1 else 99 for s in seg]); hit=sum(o[0]-.03<mx+(x2-hx)*r<o[2]+.03 and o[1]-.03<my+(y2-hy)*r<o[3]+.03 for o in ob for r in (-.25,0,.3,.48)); sc=min(pa,2)+hit*3+(5 if not dentro_pf(p,x2*e+OX,y2*e+OY) else 0)
                    if best is None or sc<best[0]: best=(sc,hx,hy,sg)
            _,hx,hy,sg=best
            for cam,h0,h1 in ((0,.01,HC),(1,HC,2.08)):
                c.cam=cam
                if hz: c.cx(hx-.018,hx+.018,min(hy+sg*t,hy+sg*(L+t-.06)),max(hy+sg*t,hy+sg*(L+t-.06)),h0,h1,LOU,topo=(.75,.75,.74))
                else: c.cx(min(hx+sg*t,hx+sg*(L+t-.06)),max(hx+sg*t,hx+sg*(L+t-.06)),hy-.018,hy+.018,h0,h1,LOU,topo=(.75,.75,.74))
            c.cam=0
            for q in (-.04,.04): 
                xx,yy=(hx+q,hy+sg*(L+t-.13)) if hz else (hx+sg*(L+t-.13),hy+q); c.fofo(xx-.02,xx+.02,yy-.02,yy+.02,1.0,1.04,INOXC,INOX,.01)
        c.cam=0
    for a,b,d,f in [(X(q[0]),Y(q[1]),X(q[2]),Y(q[3])) for q in p.get('g',[])]:
        hz=b==f; L=abs(d-a)+abs(f-b)
        with em(c,min(a,d),min(b,f),0,0 if hz else math.pi/2):
            c.cx(0,L,-.035,.035,1.06,1.11,ESC,INOX); c.cx(0,L,-.05,.05,0,.09,BR); n=max(2,round(L/1.1))
            for i in range(n+1): c.cx(L*i/n-.018,L*i/n+.018,-.018,.018,.09,1.06,ESC,INOX)
            for i in range(n): c.vidro((L*i/n+.02,0,.11),(L*(i+1)/n-.02,0,.11),(L*(i+1)/n-.02,0,1.05),(L*i/n+.02,0,1.05),0)
    for x0,y0,x1,y1,cr,mt,z0,z1 in p.get('pa',[]):
        for cam,h0,h1 in ((0,z0,min(z1,HC)),(1,max(z0,HC),z1)): c.cam=cam; c.cx(X(x0),X(x1),Y(y0),Y(y1),h0,h1,cr,mt)
    c.cam=0; ka=[]; cor=COR[nome]
    for m in p['mo']:
        k,a,b,d,f=m[:5]; la=m[5] if len(m)>5 else 'N'; x0,x1,y0,y1=X(a),X(d),Y(b),Y(f)
        if k=='planta': 
            px,py=X(a),Y(b); vx=[s[0] for s in seg if abs(s[0]-s[2])<.01 and min(s[1],s[3])-.4<py<max(s[1],s[3])+.4]; vy=[s[1] for s in seg if abs(s[1]-s[3])<.01 and min(s[0],s[2])-.4<px<max(s[0],s[2])+.4]; q=t+.03
            vaso_planta(c,px,py,0,.16,.82,int(a)%2,26,(max([-99]+[v+q for v in vx if v<px]),min([99]+[v-q for v in vx if v>px]),max([-99]+[v+q for v in vy if v<py]),min([99]+[v-q for v in vy if v>py]))); continue
        if k=='shaft': continue
        if k=='tapr': c.disco((x0+x1)/2,(y0+y1)/2,(x1-x0)/2,.012,(.25,.32,.38),TAPR,40); continue
        if k in('tapq','tapc'): DE.tapete(c,x0,x1,y0,y1,cor,int(a)); continue
        if k=='box':
            c.cam=0; vs=[q for q in p['mo'] if q[0]=='vaso']; q=min(vs,key=lambda q:abs((q[1]+q[3])/2-(a+d)/2)+abs((q[2]+q[4])/2-(b+f)/2)); vx,vy=X((q[1]+q[3])/2),Y((q[2]+q[4])/2); cxm,cym=(x0+x1)/2,(y0+y1)/2; hz=abs(vy-cym)>abs(vx-cxm)
            if nome=='C' and b>600 or nome=='D' or nome=='B': hz=False
            A,B=((x0-.02,y1 if vy>cym else y0),(x1+.02,y1 if vy>cym else y0)) if hz else ((x1 if vx>cxm else x0,y0-.02),(x1 if vx>cxm else x0,y1+.02))
            for cam,h0,h1 in ((0,.03,HC),(1,HC,1.9)): c.vidro((*A,h0),(*B,h0),(*B,h1),(*A,h1),cam)
            c.cx(min(A[0],B[0])-.012,max(A[0],B[0])+.012,min(A[1],B[1])-.012,max(A[1],B[1])+.012,0,.03,INOXC,INOX)
            sx,sy=(cxm,y0 if vy>cym else y1) if hz else (x0 if vx>cxm else x1,cym); dx,dy=(0,.3 if vy>cym else -.3) if hz else (.3 if vx>cxm else -.3,0); c.cam=1; c.tubo([(sx,sy,2.05),(sx+dx*.9,sy+dy*.9,2.07),(sx+dx,sy+dy,2.02)],.011,INOXC); c.cil(sx+dx,sy+dy,.11,1.99,2.01,INOXC,INOX,18); c.cam=0; c.cx(cxm-.06,cxm+.06,cym-.06,cym+.06,0,.004,INOXC,INOX,'Z'); continue
        if k=='mesa':
            bk=nome in 'AD'; tp=MD if bk else LOU; lat(c,x0,x1,y0,y1,.72,.76,tp,MOVEL if bk else LISO,.01)
            for qx in (x0+.06,x1-.06):
                for qy in (y0+.06,y1-.06): lat(c,qx-.025,qx+.025,qy-.025,qy+.025,0,.72,MDE,MOVEL,.005)
            for i in (0,1):
                for sg in (-1,1):
                    if la=='WE': qx,qy,g=((x0-.05,y0+(y1-y0)*(.25+.5*i),-math.pi/2) if sg<0 else (x1+.05,y0+(y1-y0)*(.25+.5*i),math.pi/2)); px,py=(x0+.17 if sg<0 else x1-.17),qy
                    else: qx,qy,g=((x0+(x1-x0)*(.25+.5*i),y0-.05,0) if sg<0 else (x0+(x1-x0)*(.25+.5*i),y1+.05,math.pi)); px,py=qx,(y0+.15 if sg<0 else y1-.15)
                    with em(c,qx,qy,0,g): cadeira(c)
                    c.torno(px,py,[(.118,.777),(.115,.779),(.07,.765),(.0,.764)],LOU,LISO,18)
            vaso_planta(c,(x0+x1)/2,(y0+y1)/2,.76,.05,.26,1,9); DE.mesa(c,x0,x1,y0,y1,la); continue
        if k in('redonda','redb','lat'):
            r=(x1-x0)/2; qx,qy=(x0+x1)/2,(y0+y1)/2; z={'redonda':.73,'redb':.36,'lat':.5}[k]; tp=MD if k!='redb' else (.70,.57,.40); c.torno(qx,qy,[(r*.97,z-.03),(r,z-.015),(r*.985,z),(0,z)],tp,MOVEL,28)
            if k=='redb': c.cil(qx,qy,r*.85,.02,z-.03,(.2,.2,.17),TEC,24,topo=False); c.disco(qx,qy,r*.36,z+.004,LOU,LISO,20); vaso_planta(c,qx,qy,z,.06,.25,1,10)
            else: c.cil(qx,qy,.03,.02,z-.03,CZE,INOX,10,topo=False); c.torno(qx,qy,[(r*.6,0),(r*.58,.015),(0,.03)],CZE,INOX,20); vaso_planta(c,qx,qy,z,.055,.24,1,10)
            if k=='redonda': DE.pendente(c,qx,qy,1.62,DE.OU,.14,1)
            if k=='redonda':
                w,h=[(q[3]-q[1],q[4]-q[2]) for q in p['pf'] if q[1]<(a+d)/2<q[3] and q[2]<(b+f)/2<q[4]][0]; ve=p.get('ve',0)
                for sg in (-1,1):
                    dx,dy=(0,sg*(r+.12)) if ve else (sg*(r+.12),0)
                    with em(c,qx+dx,qy+dy,0,(0 if sg<0 else math.pi) if ve else (-math.pi/2 if sg<0 else math.pi/2)): cadeira(c,LOU)
            continue
        if k=='cad':
            with em(c,X(a),Y(b),0,math.pi/2): cadeira(c,PT)
            continue
        if k in('esc1','esc2'): escada(c,k,p,X,Y,0); continue
        W,D=(x1-x0,y1-y0) if la in 'NS' else (y1-y0,x1-x0); o={'N':(x0,y0,0),'S':(x1,y1,math.pi),'W':(x0,y1,-math.pi/2),'E':(x1,y0,math.pi/2)}[la]; w0=len(ka)
        with em(c,o[0],o[1],0,o[2]):
            movel(c,k,W,D,cor,ka); DE.poe(c,k,W,D,cor,sum(map(ord,nome))+int(a+b),m[6] if len(m)>6 else .68)
            if k=='bancada': c.cam=1; lat(c,0,W,.0,.33,1.5,2.2,LOU,LISO,.008); [lat(c,W*i/3+.004,W*(i+1)/3-.004,.33,.348,1.51,2.19,(MD if i==1 else LOU),MOVEL if i==1 else LISO,.004) for i in range(3)]; c.cam=0
    if nome=='E2': escada(c,'esc1',p,X,Y,-2.86)
    if nome=='F2': escada(c,'esc2',p,X,Y,-2.86)
    return c,dict(OX=OX,OY=OY,e=e,seg=seg,ab=ab,ext=ext)
def escada(c,k,p,X,Y,dz):
    H=2.86; cor=(.80,.79,.77)
    if k=='esc1': bx=(473,608,755,885,778) if dz else (473,608,868,1048,765); xa,xm,ya,ym,xb=X(bx[0]),X(bx[1]) if dz else X(590),Y(552) if dz else Y(868),Y(757) if dz else Y(1048),X(bx[4]); yb=Y(882) if dz else Y(1172); R=[('h',xb,xm,ym,yb,6),('q',xa,xm,ym,yb),('v',ym,ya,xa,xm,7)]
    else: 
        if dz: xa,xb,ya,ym,yb,x0=X(1957),X(2093),Y(388),Y(518),Y(858),X(1860)
        else: xa,xb,ya,ym,yb,x0=X(793),X(918),Y(557),Y(684),Y(1008),X(685)
        R=[('v',yb,ym,xa,xb,9),('q2',xa,xb,ya,ym),('h',xa,x0,ya,ym,4)]
    n=16; h=H/n; i=0
    def deg(x0,x1,y0,y1,z): c.cx(min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),max(dz,z-h-.12)+0,z,cor,LISO,'xXyYzZ')
    for r in R:
        if r[0]=='h':
            for j in range(r[5]): i+=1; deg(r[1]+(r[2]-r[1])*j/r[5],r[1]+(r[2]-r[1])*(j+1)/r[5],r[3],r[4],dz+h*i)
        elif r[0]=='v':
            for j in range(r[5]): i+=1; deg(r[3],r[4],r[1]+(r[2]-r[1])*j/r[5],r[1]+(r[2]-r[1])*(j+1)/r[5],dz+h*i)
        else:                                            # 3 degraus em leque; pivo no canto interno
            x0,x1,y0,y1=r[1:]; pv=(x1,y0) if r[0]=='q' else (x0,y1); Q=[(x1,y1),(x0,y1),(x0,y1),(x0,y0)] if r[0]=='q' else [(x1,y1),(x1,y0),(x1,y0),(x0,y0)]
            if r[0]=='q': K=[(x1,y1),(x0+(x1-x0)*.42,y1),(x0,y1),(x0,y0+(y1-y0)*.42),(x0,y0)]
            else: K=[(x1,y1),(x1,y0+(y1-y0)*.42),(x1,y0),(x0+(x1-x0)*.42,y0),(x0,y0)]
            for T in ([K[0],K[1]],[K[1],K[2],K[3]],[K[3],K[4]]):
                i+=1; z=dz+h*i; zb=max(dz,z-h-.12); pol=[pv]+T
                tri=pol if len(pol)==4 else pol+[pol[-1]]; c.ret([[(*tri[0],z),(*tri[1],z)],[(*tri[3],z),(*tri[2],z)]],cor,LISO,np.broadcast_to([0,0,1.],(2,2,3)))
                for u,v in zip(pol,pol[1:]+pol[:1]): d=np.array(v)-u; nn=np.array([d[1],-d[0],0]); m=np.mean(pol,0); nn*=np.sign(nn[:2]@(np.array(u)-m)) or 1; c.ret([[(*u,zb),(*u,z)],[(*v,zb),(*v,z)]],cor,LISO,np.broadcast_to(nn/np.linalg.norm(nn),(2,2,3)))
if __name__=='__main__':
    for n in P:
        c,i=monta(n); UV,d=empacota(c,2048); V,N,C,U,I,g=malha(c,UV); print(n,'retalhos',len(c.R),'vertices',len(V),'quads',len(I),'px/m',round(d),'vidro',len(c.V),g)
