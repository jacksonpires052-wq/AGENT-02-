import bpy,json,math,numpy as np,sys,os
from mathutils import Matrix,Vector
if '--' in sys.argv: sys.argv=['x']+sys.argv[sys.argv.index('--')+1:]
import gzip
S=json.load(gzip.open('dom.json.gz','rt')); W=int(sys.argv[1]); SP=int(sys.argv[2]); OUT=sys.argv[3]; AR=len(sys.argv)>5 and sys.argv[5]=='ar'
bpy.ops.wm.read_factory_settings(use_empty=True)
try: bpy.ops.preferences.addon_enable(module='cycles')
except Exception as e: print(e)
sc=bpy.context.scene; C=bpy.context.collection
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.max_bounces=5; cy.diffuse_bounces=3; cy.glossy_bounces=2; cy.transparent_max_bounces=10
pr=bpy.context.preferences.addons['cycles'].preferences if 'cycles' in bpy.context.preferences.addons else None
if pr:
    for tp in ('OPTIX','CUDA'):
        try: pr.compute_device_type=tp
        except Exception: continue
        pr.get_devices(); d=[x for x in pr.devices if x.type==tp]
        if d:
            for x in pr.devices: x.use=x.type==tp
            sc.cycles.device='GPU'; print('PLACA',tp,[x.name for x in d]); break
sc.render.resolution_x=W; sc.render.resolution_y=W*9//16; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=float(sys.argv[4]) if len(sys.argv)>4 else 0
def mat(n,tex=None,esc=2.,cor=(1,1,1),vc=0.,rough=None,forca=1.,sat=1.,val=1.,met=0.,sujo=0.,bev=0.,img=None,alfa=False,trans=False,mancha=.35):
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links; b=N['Principled BSDF']; b.inputs['Metallic'].default_value=met
    if rough is not None: b.inputs['Roughness'].default_value=rough
    base=None; nor=None
    def mix(a,bb,modo='MULTIPLY',f=1.):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=modo; x.inputs[0].default_value=f; L.new(a,x.inputs[6]); L.new(bb,x.inputs[7]); return x.outputs[2]
    if img:
        i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.abspath(img)); u=N.new('ShaderNodeUVMap'); u.uv_map='orig'; L.new(u.outputs[0],i.inputs[0]); h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; L.new(i.outputs[0],h.inputs['Color']); base=h.outputs[0]
        if alfa: L.new(i.outputs[1],b.inputs['Alpha'])
    if tex:
        uv=N.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/esc,1/esc,1); L.new(uv.outputs[0],mp.inputs[0])
        def im(s,cs):
            i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.abspath(f'tex/{tex}_{s}_1k.jpg'),check_existing=True); i.image.colorspace_settings.name=cs; L.new(mp.outputs[0],i.inputs[0]); return i
        h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat if not img else 0; h.inputs['Value'].default_value=val if not img else 2.1; L.new(im('diff','sRGB').outputs[0],h.inputs['Color']); base=h.outputs[0] if base is None else mix(base,h.outputs[0],f=.75)
        if rough is None: L.new(im('rough','Non-Color').outputs[0],b.inputs['Roughness'])
        nm=N.new('ShaderNodeNormalMap'); nm.uv_map='UVMap'; nm.inputs['Strength'].default_value=forca; L.new(im('nor_gl','Non-Color').outputs[0],nm.inputs['Color']); nor=nm.outputs[0]
    if vc:
        a=N.new('ShaderNodeVertexColor'); a.layer_name='Col'; base=a.outputs[0] if base is None else mix(base,a.outputs[0],f=vc)
    if base is None: r=N.new('ShaderNodeRGB'); r.outputs[0].default_value=(*cor,1); base=r.outputs[0]
    if mancha:
        g=N.new('ShaderNodeNewGeometry'); mp2=N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(.8,.8,.16); L.new(g.outputs['Position'],mp2.inputs[0]); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.65; L.new(mp2.outputs[0],no.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.42; r.inputs[2].default_value=.72; r.inputs[3].default_value=1.; r.inputs[4].default_value=1-mancha; L.new(no.outputs[0],r.inputs[0]); base=mix(base,r.outputs[0])
    if sujo: # sujeira nos cantos: o que o tempo deixa embaixo de moldura e em quina
        ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=1.1; ao.samples=6; r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.25; r.inputs[2].default_value=.95; r.inputs[3].default_value=1-sujo; r.inputs[4].default_value=1; L.new(ao.outputs['AO'],r.inputs[0]); base=mix(base,r.outputs[0])
    if bev: bv=N.new('ShaderNodeBevel'); bv.samples=4; bv.inputs[0].default_value=bev; (L.new(nor,bv.inputs[1]) if nor else 0); nor=bv.outputs[0]
    if nor: L.new(nor,b.inputs['Normal'])
    L.new(base,b.inputs['Base Color'])
    if trans:
        t=N.new('ShaderNodeBsdfTranslucent'); L.new(base,t.inputs[0]); s=N.new('ShaderNodeMixShader'); s.inputs[0].default_value=.35; L.new(b.outputs[0],s.inputs[1]); L.new(t.outputs[0],s.inputs[2]); tp=N.new('ShaderNodeBsdfTransparent'); s2=N.new('ShaderNodeMixShader'); L.new(i.outputs[1],s2.inputs[0]); L.new(tp.outputs[0],s2.inputs[1]); L.new(s.outputs[0],s2.inputs[2]); b.inputs['Alpha'].default_value=1; [L.remove(l) for l in list(b.inputs['Alpha'].links)]; L.new(s2.outputs[0],N['Material Output'].inputs[0])
    return m
n=S['n']; G=S['G']; R=S['R']; D=np.array(S['D'],np.float32).reshape(n,n); rng=np.random.default_rng(5); AG=-1.55
def dist(x,y):
    fx=np.clip((np.asarray(x)+R)/G,0,n-1.001); fy=np.clip((np.asarray(y)+R)/G,0,n-1.001); i=fx.astype(int); j=fy.astype(int); a=fx-i; b=fy-j
    return D[j,i]*(1-a)*(1-b)+D[j,i+1]*a*(1-b)+D[j+1,i]*(1-a)*b+D[j+1,i+1]*a*b
def alt(x,y):
    d=dist(x,y); return np.where(d>0,-2.5*np.clip(1-d/10,0,1)**1.7,-2.5-np.clip(-d,0,6)*.3)
def malha(nm,V,F,ms,uv=None,mi=None,col=None,liso=False):
    V=np.asarray(V,np.float32).reshape(-1,3); F=np.asarray(F,np.int32); k=F.shape[1]; me=bpy.data.meshes.new(nm); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k)); me.polygons.foreach_set('loop_total',np.full(len(F),k))
    for m in (ms if isinstance(ms,list) else [ms]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.update(calc_edges=True)
    if uv is not None: l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uv,np.float32)[F.ravel()].ravel() if len(uv)==len(V) else np.asarray(uv,np.float32).ravel())
    if col is not None: a=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); c=np.asarray(col,np.float32); c=c[F.ravel()] if len(c)==len(V) else np.repeat(c,k,0); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].ravel())
    if liso: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    o=bpy.data.objects.new(nm,me); C.objects.link(o); return o
# 1 forma: terreno com barranco do rio
xs=np.linspace(-R,R,n); X,Y=np.meshgrid(xs,xs); Z=alt(X,Y)+np.where(D>12,(np.sin(X*.07)+np.cos(Y*.05))*.04,0); V=np.stack([X,-Y,Z],-1).reshape(-1,3); I=np.arange(n*n).reshape(n,n); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
dm=D.reshape(-1); col=np.where((dm<7)[:,None],[.55,.46,.36],[1,1,1.]); dc=(D[:-1,:-1]+D[1:,1:]).reshape(-1)/2
mg=mat('grama','leafy_grass',3.,vc=1.,sat=1.1,val=.82,mancha=.45); mt=mat('terra','brown_mud_leaves_01',3.,val=.9,sat=.8); malha('chao',V,F,[mg,mt],uv=np.c_[X.ravel(),Y.ravel()],mi=(dc<3.5).astype(int),col=col,liso=True)
# 2 rio
ma=bpy.data.materials.new('agua'); ma.use_nodes=True; T=ma.node_tree; b=T.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.045,.06,.04,1); b.inputs['Roughness'].default_value=.04; b.inputs['IOR'].default_value=1.33
no=T.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.55; no.inputs['Detail'].default_value=6; no.noise_dimensions='3D'; g=T.nodes.new('ShaderNodeNewGeometry'); mp=T.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.35,1); mp.inputs['Rotation'].default_value=(0,0,math.atan2(-S['t'][1],S['t'][0])); T.links.new(g.outputs['Position'],mp.inputs[0]); T.links.new(mp.outputs[0],no.inputs['Vector']); bu=T.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.22; bu.inputs['Distance'].default_value=.4; T.links.new(no.outputs[0],bu.inputs['Height']); T.links.new(bu.outputs[0],b.inputs['Normal'])
malha('agua',[[-R,R,AG],[R,R,AG],[R,-R,AG],[-R,-R,AG]],[[0,1,2,3]],ma)
# 3 modelo: pistas, calcadas, pontes
def zr(x,y): d=dist(x,y); t=np.clip((14-d)/11,0,1); return .07+1.25*t*t*(3-2*t)
def fita(P,off0,off1,dz,um=4.):
    P=np.asarray(P,np.float32); d=np.diff(P,axis=0); L=np.hypot(d[:,0],d[:,1]); k=L>.05; P=np.r_[P[:1],P[1:][k]]
    if len(P)<2: return None
    q=[P[0]]
    for a,b_ in zip(P[:-1],P[1:]):
        m=max(1,int(np.hypot(*(b_-a))/um)); q+= [a+(b_-a)*i/m for i in range(1,m+1)]
    P=np.array(q); t=np.gradient(P,axis=0); t/=np.maximum(np.hypot(t[:,0],t[:,1]),1e-6)[:,None]; nn=np.c_[-t[:,1],t[:,0]]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; z=zr(P[:,0],P[:,1])+dz
    A=P+nn*off0; B=P+nn*off1; V=np.r_[np.c_[A[:,0],-A[:,1],z],np.c_[B[:,0],-B[:,1],z]]; m=len(P); i=np.arange(m-1); F=np.c_[i,i+1,i+1+m,i+m]; uv=np.r_[np.c_[np.full(m,off0),s],np.c_[np.full(m,off1),s]]; return V,F,uv,P,nn,s,z
class Lote:
    def __init__(s): s.V=[]; s.F=[]; s.U=[]; s.n=0
    def poe(s,r):
        if r is None: return
        s.V.append(r[0]); s.F.append(r[1]+s.n); s.U.append(r[2]); s.n+=len(r[0])
    def caixa(s,c,dx,dy,dz,ang=0.):
        v=np.array([[i,j,k] for k in (0,1) for j in (-.5,.5) for i in (-.5,.5)],np.float32)*[dx,dy,dz]; ca,sa=math.cos(ang),math.sin(ang); v=np.c_[v[:,0]*ca-v[:,1]*sa,v[:,0]*sa+v[:,1]*ca,v[:,2]]+c
        s.V.append(v); s.F.append(np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[1,5,7,3],[3,7,6,2],[2,6,4,0]])+s.n); s.U.append(v[:,:2]); s.n+=8
    def faz(s,nm,m,**k): return malha(nm,np.concatenate(s.V),np.concatenate(s.F),m,uv=np.concatenate(s.U),**k) if s.V else None
RM=np.zeros((n,n),bool)
as_=Lote(); ca=Lote(); fb=Lote(); fa=Lote(); gr=Lote(); po=Lote(); lz=Lote()
for v in sorted(S['vias'],key=lambda v:v['w']):
    w=v['w']; r=fita(v['p'],-w/2,w/2,0); 
    if r is None: continue
    as_.poe(r); P,nn,s,z=r[3:]
    for px,py in P:
        i0=int((px+R)/G); j0=int((py+R)/G); k=int((w/2+3)/G)+1; RM[max(0,j0-k):j0+k+1,max(0,i0-k):i0+k+1]=True
    for sg in (-1,1):
        ca.poe(fita(v['p'],sg*(w/2+.12),sg*(w/2+2.3),.16)); ca.poe(fita(v['p'],sg*(w/2),sg*(w/2+.12),.16))
    nf=v['n']
    if not v['um'] and nf>=2: fa.poe(fita(v['p'],-.22,-.1,.012)); fa.poe(fita(v['p'],.1,.22,.012))
    for k in range(1,nf):
        o=-w/2+k*w/nf
        if not v['um'] and nf%2==0 and k==nf//2: continue
        for a in np.arange(2,s[-1]-4,9.):
            i=np.searchsorted(s,a); j=min(len(s)-1,np.searchsorted(s,a+3.5))
            if j>i: fb.poe(fita(P[i:j+1],o-.07,o+.07,.012))
    fb.poe(fita(v['p'],-w/2+.25,-w/2+.37,.012)); fb.poe(fita(v['p'],w/2-.37,w/2-.25,.012))
    # ponte: laje, guarda-corpo e pilares onde passa sobre a agua
    d=dist(P[:,0],P[:,1]); ang=np.arctan2(-(P[-1,1]-P[0,1]),P[-1,0]-P[0,0])
    for i in range(len(P)-1):
        if d[i]<6:
            a=math.atan2(-(P[i+1,1]-P[i,1]),P[i+1,0]-P[i,0]); c=np.array([P[i,0],-P[i,1],0]); L=float(np.hypot(*(P[i+1]-P[i])))+.3
            po.caixa(c+[0,0,z[i]-.9],L,w+5,.86,a)
            for sg in (-1,1): o=nn[i]*sg*(w/2+2.45); gr.caixa(c+[o[0],-o[1],z[i]+.16],L,.18,1.05,a)
            if d[i]<-1 and i%4==0: po.caixa(c+[0,0,-4.5],1.4,w*.8,z[i]+3.7,a)
    # postes de luz na avenida
    if v['da']:
        for a in np.arange(8,s[-1],32.):
            i=min(len(P)-1,np.searchsorted(s,a)); o=nn[i]*(w/2+.7); c=np.array([P[i,0]+o[0],-(P[i,1]+o[1]),z[i]+.16]); an=math.atan2(nn[i][1],-nn[i][0]); gr.caixa(c,.16,.16,8.6); gr.caixa(c+[-math.cos(an)*1.1,-math.sin(an)*1.1,8.5],2.4,.12,.1,an); lz.caixa(c+[-math.cos(an)*2.1,-math.sin(an)*2.1,8.38],.7,.3,.1,an)
as_.faz('asfalto',mat('asfalto','asphalt_02',3.,val=.62,sat=.7,mancha=.3)); ca.faz('calcada',mat('calcada','concrete_pavement',.9,val=1.05,mancha=.3,sujo=.25))
fb.faz('faixa_b',mat('fb',cor=(.86,.86,.84),rough=.55,mancha=.5)); fa.faz('faixa_a',mat('fa',cor=(.9,.62,.05),rough=.55,mancha=.5)); po.faz('ponte',mat('ponte','concrete_floor_worn_001',2.5,val=.9,sujo=.4)); gr.faz('ferro',mat('ferro',cor=(.32,.34,.36),rough=.45,met=.6,mancha=.2))
ml=bpy.data.materials.new('luz'); ml.use_nodes=True; ml.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.85,.6,1); ml.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.; lz.faz('luz',ml)
# 4/5/6 cor, textura, materiais: casas e predios
PAL=np.array([[.93,.91,.86],[.9,.84,.7],[.86,.78,.62],[.78,.56,.42],[.74,.8,.84],[.88,.88,.88],[.83,.72,.6],[.92,.86,.76],[.7,.74,.66]])
V=[];F=[];U=[];MI=[];CL=[];nv=0
def add(v,f,u,mi,c):
    global nv
    V.append(np.asarray(v,np.float32)); F.append(np.asarray(f)+nv); U.append(np.asarray(u,np.float32)); MI.extend([mi]*len(f)); CL.extend([c]*len(f)); nv+=len(v)
for x,zz,w,l,a,h in S['pred']:
    an=math.radians(-a); c_,s_=math.cos(an),math.sin(an); z0=float(alt(x,zz))-.3; cor=PAL[rng.integers(len(PAL))]*rng.uniform(.9,1.03); casa=w*l<320 and h<22
    if casa: h=max(3.1,min(h,7.5))
    def W(qx,qy,z): return [x+qx*c_-qy*s_,-(zz+qx*s_+qy*c_),z]
    cn=[(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]; per=0
    for i in range(4):
        (ax,ay),(bx,by)=cn[i],cn[(i+1)%4]; L=math.hypot(bx-ax,by-ay); add([W(ax,ay,z0),W(bx,by,z0),W(bx,by,h),W(ax,ay,h)],[[0,1,2,3]],[[per,z0],[per+L,z0],[per+L,h],[per,h]],0,cor); per+=L+1.3
    if casa:
        e=.45; rh=min(w,l)*.3; lg=w>=l; A=(w/2+e,l/2+e)
        if lg: p=[W(-A[0],-A[1],h-.1),W(A[0],-A[1],h-.1),W(A[0],0,h+rh),W(-A[0],0,h+rh),W(-A[0],A[1],h-.1),W(A[0],A[1],h-.1)]; uu=[[-A[0],0],[A[0],0],[A[0],A[1]*1.1],[-A[0],A[1]*1.1],[-A[0],0],[A[0],0]]; gb=[[W(-w/2,-l/2,h),W(-w/2,l/2,h),W(-w/2,0,h+rh)],[W(w/2,l/2,h),W(w/2,-l/2,h),W(w/2,0,h+rh)]]
        else: p=[W(-A[0],-A[1],h-.1),W(-A[0],A[1],h-.1),W(0,A[1],h+rh),W(0,-A[1],h+rh),W(A[0],-A[1],h-.1),W(A[0],A[1],h-.1)]; uu=[[-A[1],0],[A[1],0],[A[1],A[0]*1.1],[-A[1],A[0]*1.1],[-A[1],0],[A[1],0]]; gb=[[W(-w/2,l/2,h),W(w/2,l/2,h),W(0,l/2,h+rh)],[W(w/2,-l/2,h),W(-w/2,-l/2,h),W(0,-l/2,h+rh)]]
        tc=np.array([1,1,1.])*rng.uniform(.75,1.05); add(p,[[0,1,2,3],[5,4,3,2]],uu,1,tc)
        for g3 in gb: add(g3+[g3[2]],[[0,1,2,3]],[[0,90],[1,90],[.5,91],[.5,91]],0,cor)
    else: add([W(*cn[0],h),W(*cn[1],h),W(*cn[2],h),W(*cn[3],h)],[[0,1,2,3]],[cn[0],cn[1],cn[2],cn[3]],2,[.8,.8,.8]); 
mp_=mat('parede','painted_plaster_wall',2.2,vc=1.,val=1.25,sat=.5,mancha=.3,sujo=.3); T=mp_.node_tree; N=T.nodes; L=T.links; b=N['Principled BSDF']
# janelas desenhadas no material: vidro escuro com reflexo, moldura
uv=N.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; sp=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0],sp.inputs[0])
def M(op,a,b_=None,c=None):
    m=N.new('ShaderNodeMath'); m.operation=op
    for i,v in enumerate((a,b_,c)):
        if v is None: continue
        (L.new(v,m.inputs[i]) if hasattr(v,'links') else setattr(m.inputs[i],'default_value',v))
    return m.outputs[0]
def faixa(v,per,a,b_): f=M('FRACT',M('DIVIDE',v,per)); return M('MULTIPLY',M('GREATER_THAN',f,a),M('LESS_THAN',f,b_))
jan=M('MULTIPLY',M('MULTIPLY',faixa(sp.outputs[0],3.4,.3,.72),faixa(M('ADD',sp.outputs[1],.2),3.,.34,.8)),M('LESS_THAN',sp.outputs[1],80.))
bc=b.inputs['Base Color'].links[0].from_socket; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(jan,mx.inputs[0]); L.new(bc,mx.inputs[6]); mx.inputs[7].default_value=(.02,.03,.045,1); L.new(mx.outputs[2],b.inputs['Base Color'])
rl=b.inputs['Roughness'].links; r0=rl[0].from_socket if rl else None; mr=N.new('ShaderNodeMix'); mr.data_type='FLOAT'; L.new(jan,mr.inputs[0]); (L.new(r0,mr.inputs[2]) if r0 else setattr(mr.inputs[2],'default_value',.8)); mr.inputs[3].default_value=.06; L.new(mr.outputs[0],b.inputs['Roughness'])
malha('casas',np.concatenate(V),np.concatenate(F),[mp_,mat('telha','clay_roof_tiles_02',1.6,vc=1.,val=1.05,sat=1.1,mancha=.35,sujo=.2),mat('laje','concrete_floor_worn_001',3.,val=1.1,mancha=.3)],uv=np.concatenate(U),mi=MI,col=np.array(CL))
# vegetacao: arvores reais do Poly Haven, mata ciliar e arbustos
MOD=[]
for nm in ('jacaranda_tree','tree_small_02','island_tree_01','island_tree_02'):
    try:
        bpy.ops.import_scene.gltf(filepath=f'arv/{nm}/a.gltf'); ob=[o for o in bpy.context.selected_objects if o.type=='MESH']
        for o in ob: o.hide_render=True
        z=[(o.matrix_world@Vector(v)).z for o in ob for v in o.bound_box]; MOD.append((ob,max(z)-min(z)))
    except Exception as e: print('sem',nm,e)
def planta(x,y,h,k,wd=1.):
    ob,AH=MOD[k%len(MOD)]; Rm=Matrix.Translation((x,-y,float(alt(x,y))-.15))@Matrix.Rotation(rng.random()*6.3,4,'Z')@Matrix.Diagonal((h/AH*wd,h/AH*wd,h/AH,1))
    for o in ob: d=o.copy(); d.hide_render=False; d.parent=None; C.objects.link(d); d.matrix_world=Rm@o.matrix_world
cx,cy,ax,ay=S['cam']
for x,y,h in S['arv']:
    if math.hypot(x-cx,y-cy)<7: continue
    planta(x,y,h*1.15,rng.integers(4),rng.uniform(.9,1.25))
na=0
for _ in range(9000):
    x,y=rng.uniform(-R+5,R-5,2); d=float(dist(x,y))
    if RM[int((y+R)/G),int((x+R)/G)]: continue
    if 1.5<d<9 and rng.random()<.5 and math.hypot(x-cx,y-cy)<230: planta(x,y,rng.uniform(1.2,2.8),rng.integers(1,4),1.6); na+=1
print('arvores',len(S['arv']),'arbustos',na)
# 7 ceu, 8 luzes, 9 ar
sx,sy,sz=S['sol']; v=Vector((sx,-sz,sy)).normalized(); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; T=w.node_tree; k=T.nodes.new('ShaderNodeTexSky'); k.sun_disc=False; k.sun_elevation=math.asin(v.z); k.sun_rotation=math.atan2(v.x,v.y)
try: k.sky_type='MULTIPLE_SCATTERING'
except Exception as e: print(e)
tc=T.nodes.new('ShaderNodeTexCoord'); mp=T.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.4,1.4,4); T.links.new(tc.outputs['Generated'],mp.inputs[0]); no=T.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.9; no.inputs['Detail'].default_value=10; no.inputs['Roughness'].default_value=.6; T.links.new(mp.outputs[0],no.inputs['Vector']); r=T.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.48; r.inputs[2].default_value=.76; r.inputs[4].default_value=.8; T.links.new(no.outputs[0],r.inputs[0]); mx=T.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; T.links.new(r.outputs[0],mx.inputs[0]); T.links.new(k.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(9,9.2,9.6,1); T.links.new(mx.outputs[2],T.nodes['Background'].inputs[0]); T.nodes['Background'].inputs[1].default_value=.125
l=bpy.data.lights.new('sol','SUN'); l.energy=5.4; l.angle=.0093; l.color=(1,.9,.74); lo=bpy.data.objects.new('sol',l); C.objects.link(lo); lo.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
if AR:
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,40)); ar=bpy.context.object; ar.scale=(2*R,2*R,90); mv=bpy.data.materials.new('ar'); mv.use_nodes=True; T=mv.node_tree; T.nodes.remove(T.nodes['Principled BSDF']); vs=T.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Density'].default_value=.0016; vs.inputs['Anisotropy'].default_value=.55; T.links.new(vs.outputs[0],T.nodes['Material Output'].inputs['Volume']); ar.data.materials.append(mv)
t=np.array(S['t']); nn=np.array(S['nn']); cz=float(alt(cx,cy))+float(sys.argv[6]) if len(sys.argv)>6 else float(alt(cx,cy))+2.4
ALTO=len(sys.argv)>7; pc=np.array([cx,cy])+(nn*16-t*55 if ALTO else 0); cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); C.objects.link(co); co.location=(pc[0],-pc[1],13. if ALTO else max(cz,AG+1.6)); alvo=Vector((ax+t[0]*20,-(ay+t[1]*20),0.)) if ALTO else Vector((ax,-ay,1.5)); co.rotation_euler=(alvo-co.location).to_track_quat('-Z','Y').to_euler(); cd.lens=26 if ALTO else 24; cd.clip_end=3000; sc.camera=co
sc.render.filepath=OUT; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print('FIM-RENDER')
