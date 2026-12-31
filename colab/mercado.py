# Mercado Municipal de Sorocaba, modelado pelas medidas do satelite e olhando fotos. x = fachada, z = rua, y = altura
import bpy,math,numpy as np,sys
from mathutils import Vector
RES=int(sys.argv[1]) if len(sys.argv)>1 else 2048; SP=int(sys.argv[2]) if len(sys.argv)>2 else 24
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; CC=bpy.context.collection
V=[];F=[];K=[]
SAL=(.90,.47,.33);SAL2=(.80,.38,.26);CZ=(.42,.44,.45);BAR=(.16,.11,.10);VID=(.20,.25,.27);VID2=(.50,.57,.52);TEL=(.40,.41,.40);BRA=(.80,.78,.72);AZ=(.10,.33,.68);ESC=(.05,.05,.055);CHA=(.36,.35,.33)
def f(p,c): i=len(V); V.extend(p); F.append(tuple(range(i,i+len(p)))); K.append(c)
def cx(x0,x1,y0,y1,z0,z1,c,t=None,b=True):
    t=t or c
    f([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],c); f([(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],c)
    f([(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],c); f([(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],c)
    f([(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],t)
    if b: f([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],c)
def cil(x,z,r0,r1,y0,y1,c,a0=0,a1=360,n=36,tampa=None,fundo=None):
    A=[math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]; P=lambda r,a,y:(x+r*math.sin(a),y,z+r*math.cos(a))
    for a,b in zip(A,A[1:]): f([P(r0,a,y0),P(r0,b,y0),P(r1,b,y1),P(r1,a,y1)],c)
    if tampa: f([P(r1,a,y1) for a in A[:-1]],tampa)
    if fundo: f([P(r0,a,y0) for a in A[:-1]][::-1],fundo)
def janela(x0,x1,y0,y1,z,s=1,eixo='z',lam=5,mont=3):
    # caixilho recuado com venezianas de vidro
    d=.16*s
    def q(a0,a1,b0,b1,o,c,e=.05):
        if eixo=='z': cx(a0,a1,b0,b1,min(z+o,z+o+e*s),max(z+o,z+o+e*s),c)
        else: cx(min(z+o,z+o+e*s),max(z+o,z+o+e*s),b0,b1,a0,a1,c)
    q(x0-.12,x1+.12,y0-.16,y0,0,CZ,.22); q(x0-.12,x1+.12,y1,y1+.12,0,CZ,.18); q(x0,x1,y0,y1,.01*s,VID,.02)
    for i in range(1,lam): y=y0+(y1-y0)*i/lam; q(x0,x1,y-.05,y+.05,.03*s,(.62,.66,.62),.07)
    for i in range(mont+1): x=x0+(x1-x0)*i/mont; q(x-.05,x+.05,y0,y1,.03*s,CZ,.1)
# corpo do mercado: 53 x 30,5 m
X0,X1,Z0,Z1,H=-26.5,26.5,-13.,17.4,6.6
cx(X0,X1,0,1.15,Z0,Z1,BAR); cx(X0+.06,X1-.06,1.15,H,Z0+.06,Z1-.06,SAL)
for y in (4.95,5.7): cx(X0-.02,X1+.02,y,y+.09,Z0-.02,Z1+.02,SAL2)
cx(X0-.35,X1+.35,H,H+.38,Z0-.35,Z1+.35,CZ,CHA)
# janelas da frente, do fundo e dos lados
def fila(a,b,n,z,s,eixo):
    p=(b-a)/n
    for i in range(n): janela(a+p*i+.55,a+p*(i+1)-.55,2.35,4.35,z,s,eixo)
fila(-26,-12.5,3,Z1-.06,1,'z'); fila(14.5,26,3,Z1-.06,1,'z'); fila(-25,25,11,Z0+.06,-1,'z'); fila(-12,16.5,6,X1-.06,1,'x'); fila(-12,16.5,6,X0+.06,-1,'x')
for x in (-10.9,12.9): # janela redonda ao lado de cada torre
    A=[2*math.pi*i/24 for i in range(24)]; y=4.1
    f([(x+.98*math.sin(-a),y+.98*math.cos(a),Z1+.03) for a in A],SAL2); f([(x+.8*math.sin(-a),y+.8*math.cos(a),Z1+.06) for a in A],ESC)
    for t in (-.3,0,.3): cx(x-.75,x+.75,y+t-.03,y+t+.03,Z1+.06,Z1+.1,CZ)
# telhados de zinco em tres naves, com faixa de vidro no alto (lanternim)
def agua(x0,x1,z0,z1,y0,y1):
    m=(z0+z1)/2; n=int((x1-x0)/.6)
    for s,(a,b) in enumerate(((z1,m),(z0,m))):
        for i in range(n):
            u,v=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; w=(u+v)/2; e=.07; P=[(u,y0,a),(w,y0+e,a),(w,y1+e,b),(u,y1,b)]; Q=[(w,y0+e,a),(v,y0,a),(v,y1,b),(w,y1+e,b)]
            for q in (P,Q): f(q if s==0 else q[::-1],TEL)
    for x,s in ((x0,1),(x1,-1)): p=[(x,y0,z0),(x,y0,z1),(x,y1,m)]; f(p if s==1 else p[::-1],SAL)
y=H+.38
agua(X0,X1,8.6,Z1,y,y+1.5); agua(X0,X1,Z0,-4.6,y,y+1.5)
cx(X0+.3,X1-.3,y,y+2.5,-4.6,8.6,SAL); 
for s,z in ((1,8.6),(-1,-4.6)):
    n=14; p=(X1-X0-1.6)/n
    for i in range(n): janela(X0+.8+p*i+.2,X0+.8+p*(i+1)-.2,y+1.35,y+2.2,z,s,'z',3,3)
agua(X0-.2,X1+.2,-5.1,9.1,y+2.5,y+4.7)
# entrada: bloco central, duas torres redondas, marquise
XC=1.1; ZF=20.6; XT=6.6; R=3.05; HC=10.9
cx(XC-XT,XC+XT,4.3,HC,Z1-1,ZF,SAL); cx(XC-XT,XC+XT,HC,HC+.45,Z1-1,ZF+.25,SAL2)
for i in range(4): # quatro janelas altas do centro
    a=XC-4+i*2.05; janela(a,a+1.75,5.7,9.7,ZF,1,'z',9,2)
for s in (-1,1):
    x=XC+s*XT; z=ZF-.6
    cil(x,z,R,R,1.1,12.4,SAL,tampa=SAL); cil(x,z,R+.03,R+.03,0,1.1,BAR)
    a0,a1=(-150,75) if s<0 else (-75,150)
    for i in range(5):
        yb=5.2+i*1.36; cil(x,z,R+.05,R+.05,yb,yb+.98,VID2,a0,a1,26)
        cil(x,z,R+.09,R+.09,yb+.3,yb+.35,VID,a0,a1,26); cil(x,z,R+.09,R+.09,yb+.63,yb+.68,VID,a0,a1,26)
        for w in (0,1):
            yy=yb-.2 if w==0 else yb+.98
            if w==1 and i<4: continue
            cil(x,z,R+.24,R+.24,yy,yy+.2,CZ,0,360,36,CZ,CZ)
        for k in range(8): g=math.radians(a0+(a1-a0)*k/7); cil(x+(R+.06)*math.sin(g),z+(R+.06)*math.cos(g),.07,.07,yb,yb+.98,CZ,0,360,6)
    cil(x,z,R+.25,R+.85,12.2,12.5,CZ,fundo=CZ); cil(x,z,R+.85,R+.85,12.5,12.85,SAL,tampa=SAL2)
    cil(x,z,.05,.03,12.85,15,CZ,0,360,6)
    # janela baixa ao lado da porta
    janela(x-1.5,x+1.5,1.75,3.2,z+R-.12,1,'z',4,3)
    cx(x-R+.2,x+R-.2,1.1,4.2,z,z+R-.12,SAL); cx(x-R+.2,x+R-.2,0,1.1,z,z+R-.1,BAR)
# marquise com ponta redonda
YM=4.2; mz=ZF+3.9
pt=[(XC-XT-4.4,Z1),(XC-XT-4.4,ZF+.8)]+[(XC-XT-4.4+3.1*(1-math.cos(a)),ZF+.8+3.1*math.sin(a)) for a in np.linspace(.15,math.pi/2,10)]
pt+= [(2*XC-a,b) for a,b in pt[::-1]]
f([(a,YM+.42,b) for a,b in pt],CHA); f([(a,YM,b) for a,b in pt[::-1]],BRA)
for (a,b),(c,d) in zip(pt,pt[1:]): f([(a,YM,b),(c,YM,d),(c,YM+.42,d),(a,YM+.42,b)],CZ)
for x in (-3.1,-1,1,3.1): cil(XC+x,ZF+2.6,.27,.27,0,YM,SAL,0,360,14); cil(XC+x,ZF+2.6,.29,.29,0,1.1,BRA,0,360,14)
cx(XC-3.5,XC+3.5,0,YM,Z1-.5,ZF-.4,ESC); 
for x in (-3.5,-1.2,1.1,3.5): cx(XC+x-.2,XC+x+.2,0,YM,ZF-.5,ZF+.1,SAL)
cx(XC-XT-4.6,XC+XT+4.6,0,.14,Z1,ZF+4.6,CHA)
me=bpy.data.meshes.new('m'); me.from_pydata([(x,-z,y) for x,y,z in V],[],F); me.update()
ca=me.color_attributes.new('cor','FLOAT_COLOR','CORNER'); k=0
for p,c in zip(me.polygons,K):
    for li in p.loop_indices: ca.data[li].color=(*[v**1.9 for v in c],1)
o=bpy.data.objects.new('m',me); CC.objects.link(o); print('faces',len(F))
# letreiro azul em relevo
def texto(s,x,y,z,t):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=t; c.extrude=.09; c.offset=.022; c.align_x='CENTER'; c.resolution_u=2; q=bpy.data.objects.new('t',c); CC.objects.link(q); q.location=(x,-z,y); q.rotation_euler=(math.pi/2,0,0)
    bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.transform(q.matrix_world); bpy.data.objects.remove(q); a=m.color_attributes.new('cor','FLOAT_COLOR','CORNER')
    for e in a.data: e.color=(*[v**1.7 for v in AZ],1)
    w=bpy.data.objects.new('t',m); CC.objects.link(w); return w
w=texto('MERCADO MUNICIPAL',XC,YM+.5,ZF+3.6,1.12)
for x in (w,o): x.select_set(True)
bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,-.01)); ch=bpy.context.object; mc=bpy.data.materials.new('ch'); ch.data.materials.append(mc)
M=bpy.data.materials.new('mat'); M.use_nodes=True; o.data.materials.clear(); o.data.materials.append(M); T=M.node_tree; N=T.nodes; L=T.links
at=N.new('ShaderNodeVertexColor'); at.layer_name='cor'
g=N.new('ShaderNodeNewGeometry'); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.45; n1.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],n1.inputs['Vector'])
mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,.12); L.new(g.outputs['Position'],mp.inputs[0]); n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=1.3; n2.inputs['Detail'].default_value=6; L.new(mp.outputs[0],n2.inputs['Vector'])
def faixa(s,a,b,c,d): r=N.new('ShaderNodeMapRange'); [setattr(r.inputs[i],'default_value',v) for i,v in zip((1,2,3,4),(a,b,c,d))]; L.new(s,r.inputs[0]); return r.outputs[0]
def mul(a,b): m=N.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type='MULTIPLY'; m.inputs[0].default_value=1; L.new(a,m.inputs[6]); L.new(b,m.inputs[7]); return m.outputs[2]
ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=5; ao.samples=SP
c=mul(mul(mul(at.outputs[0],faixa(n1.outputs[0],.3,.7,.86,1.08)),faixa(n2.outputs[0],.35,.7,.84,1.05)),faixa(ao.outputs['AO'],0,1,.30,1.06)); em=N.new('ShaderNodeEmission'); L.new(c,em.inputs[0]); L.new(em.outputs[0],N['Material Output'].inputs[0])
sc.render.engine='CYCLES'; sc.cycles.samples=SP; sc.cycles.use_denoising=False
for tp in ('OPTIX','CUDA'):
    try:
        bpy.ops.preferences.addon_enable(module='cycles'); pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=tp; pr.get_devices()
        if any(x.type==tp for x in pr.devices):
            for x in pr.devices: x.use=x.type==tp
            sc.cycles.device='GPU'; print('PLACA',tp); break
    except Exception as e: pass
for x in bpy.context.selected_objects: x.select_set(False)
o.select_set(True); bpy.context.view_layer.objects.active=o
o.data.uv_layers.new(name='bk'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0005); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0008,area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('bk',RES,RES); t=N.new('ShaderNodeTexImage'); t.image=im; N.active=t
bpy.ops.object.bake(type='EMIT',margin=3); im.filepath_raw='//mer.png' if bpy.data.filepath else __import__('os').getcwd()+'/mer.png'; im.file_format='PNG'; im.save()
me=o.data; me.calc_loop_triangles(); uv=me.uv_layers['bk'].data; P=[];U=[]
for lt in me.loop_triangles:
    for li in lt.loops: v=me.vertices[me.loops[li].vertex_index].co; P.append((v.x,v.z,-v.y)); U.append(tuple(uv[li].uv))
P=np.array(P);U=np.array(U); print('tri',len(P)//3,P.min(0),P.max(0)); h=np.array([len(P),0,0,0],np.uint32)
b=h.tobytes()+np.round(P*500).astype(np.int16).tobytes()+np.round(np.clip(U,0,1)*65535).astype(np.uint16).tobytes()
import base64,json; json.dump({'d':base64.b64encode(b).decode()},open('mer.json','w'))
