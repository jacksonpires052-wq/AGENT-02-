import bpy,json,math,numpy as np,sys,os
from mathutils import Matrix,Vector
if '--' in sys.argv: sys.argv=['x']+sys.argv[sys.argv.index('--')+1:]
S=json.load(open('cena2.json')); W=int(sys.argv[1]); SP=int(sys.argv[2]); OUT=sys.argv[3]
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
c2=lambda a:np.stack([a[...,0],-a[...,2],a[...,1]],-1); lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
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
def malha(n,p,c,m,u=None,liso=False):
    p=c2(np.array(p,float).reshape(-1,3)); k=len(p)//3; me=bpy.data.meshes.new(n); me.from_pydata(p.tolist(),[],np.arange(k*3).reshape(-1,3).tolist())
    q=p.reshape(-1,3,3); nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    t=np.stack([-nn[:,1],nn[:,0],0*nn[:,0]],1); f=np.linalg.norm(t,axis=1)<.12; t[f]=(.79,.61,0); t/=np.linalg.norm(t,axis=1,keepdims=True); b=np.cross(nn,t); b[b[:,2]<-.01]*=-1
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.stack([(q*t[:,None]).sum(-1),(q*b[:,None]).sum(-1)],-1).ravel())
    if u is not None and len(u): me.uv_layers.new(name='orig').data.foreach_set('uv',np.array(u,float).ravel())
    col=lin(np.repeat(np.array(c,float).reshape(-1,3),3,0)/255); me.color_attributes.new('Col','FLOAT_COLOR','CORNER').data.foreach_set('color',np.c_[col,np.ones(len(col))].ravel()); me.materials.append(m)
    if liso:
        import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.002); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.6)
    o=bpy.data.objects.new(n,me); C.objects.link(o); return o
reb=dict(tex='painted_plaster_wall',esc=3.2,vc=1,sat=.08,val=1.75,forca=.9,sujo=.45)
vid=mat('vidro',cor=(.035,.05,.06),rough=.06,mancha=0); vid.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.9
G=S['g']; par=mat('par',**reb)
for n,v in G.items():
    m=None; u=None; ls=False; c=v['c']; p=v['p']
    if n.startswith('par'): m=par
    elif n=='laje': m=mat(n,'concrete_floor_worn_001',4,vc=.4,val=1.2)
    elif n=='telha': m=mat(n,'clay_roof_tiles_02',2.2,forca=1.3,val=1.2)
    elif n in('rua','outra'): m=mat(n,'asphalt_02',4)
    elif n=='marco': m=mat(n,**{**reb,'sujo':.6,'val':1.8,'bev':.035,'mancha':.28}); ls=True
    elif n=='escuro': m=mat(n,'grey_plaster',2,cor=(.05,.03,.02),vc=1,rough=.35,val=.5,mancha=0)
    elif n=='relogio': m=mat(n,cor=(.8,.78,.7),rough=.3,mancha=0)
    elif n=='piso': m=mat(n,'concrete_pavement',2.4,img='t_piso.png',alfa=True,forca=.8,sat=.8,val=.8,mancha=.3); u=v['u']
    elif n.startswith('tex'): m=mat(n,img=f't_{n}.png',alfa=True,trans=True,rough=.5,mancha=0,val=1.0,sat=.85); u=v['u']
    elif n=='carro': m=mat(n,vc=1,rough=.18,mancha=0)
    elif n=='cor':
        a=np.array(c,float).reshape(-1,3); P=np.array(p,float).reshape(-1,9); g=(a[:,2]<.75*a[:,1])&(a[:,1]<150)&(a[:,1]>a[:,0]*.7)&(a[:,0]<a[:,1]*1.4); pal=g&(np.abs(a[:,0]-0x6f)<3)&(np.abs(a[:,1]-0x9a)<3); g&=~pal; tr=(np.abs(a-[0x9d,0x96,0x8a]).max(1)<3)
        malha('tronco',P[tr],a[tr],mat('tronco','concrete_floor_worn_001',1.1,vc=.7,val=1.7,forca=1.5,mancha=.45),liso=True)
        sh=P[g].reshape(-1,3,3).mean(1); r=~g&~tr; p=P[r]; c=a[r]; m=mat(n,vc=1,rough=.55,mancha=.15)
    else: continue
    if n=='marco':
        a=np.array(c,float).reshape(-1,3); P=np.array(p,float).reshape(-1,3,3); k=(np.abs(a-[0x8d,0x6a,0x58]).max(1)<3); mi=P[k][:,:,1].min(); f=np.repeat(k,3).reshape(-1,3)&(P[:,:,1]<mi+.3); P[:,:,1][f]-=2.5; p=P
    if n=='relogio':
        P=np.array(p,float).reshape(-1,3,3); pre=mat('pre',cor=(.03,.035,.05),rough=.4,mancha=0)
        for q in P.reshape(-1,24,3,3):
            ce=(q.reshape(-1,3).max(0)+q.reshape(-1,3).min(0))/2; nr=np.cross(q[0][1]-q[0][0],q[0][2]-q[0][0]); nr/=np.linalg.norm(nr); up=np.array([0,1.,0]); si=np.cross(up,nr); tr=[]
            def ba(an,r0,r1,w):
                d=up*math.cos(an)+si*math.sin(an); e=np.cross(nr,d); o=ce+nr*.05; A=[o+d*r0-e*w,o+d*r0+e*w,o+d*r1+e*w,o+d*r1-e*w]; tr.extend([A[0],A[1],A[2],A[0],A[2],A[3]])
            for i in range(12): ba(i*math.pi/6,1.18,1.5,.075 if i%3 else .12)
            for i in range(48): ba(i*math.pi/24,1.6,1.7,.12)
            ba(-math.pi/2,-.2,.85,.07); ba(0,-.25,1.2,.05); malha('ponteiro',np.array(tr),np.zeros((len(tr)//3,3)),pre)
    malha(n,p,c,m,u,ls)
# vidro das janelas e portas de loja, medidos igual ao mapa
Q=[]
for n,v in G.items():
    if n not in('par1','par2','par4','par5'): continue
    tp=int(n[3]); P=np.array(v['p'],float).reshape(-1,3,3); U=np.array(v['u'],float).reshape(-1,3,2)
    for t,u in zip(P,U):
        # triangulo de baixo de cada parede
        i0=[i for i in range(3) if u[i][0]==0 and u[i][1]<0]; i1=[i for i in range(3) if u[i][0]>0 and u[i][1]<0]; i2=[i for i in range(3) if u[i][0]==0 and u[i][1]>0]
        if not(i0 and i1 and i2): continue
        A,B,Tp=t[i0[0]],t[i1[0]],t[i2[0]]; L=u[i1[0]][0]; h=u[i2[0]][1]; b0=Tp[1]-h; d=(B-A)/L; d[1]=0; nr=np.array([d[2],0,-d[0]]); com=tp==4 or h>7
        def q(x0,x1,y0,y1): 
            if y1>h-.3: return
            o=A+nr*.03; a,b=o+d*x0,o+d*x1; Q.append([[a[0],b0+y0,a[2]],[b[0],b0+y0,b[2]],[b[0],b0+y1,b[2]],[a[0],b0+y0,a[2]],[b[0],b0+y1,b[2]],[a[0],b0+y1,a[2]]])
        lg={1:3.1,2:3.6,4:3.1,5:1.5}[tp]; f={1:(.26,.74,.3,.8),4:(.26,.74,.3,.8),2:(.12,.88,.3,.86),5:(.05,.95,.34,.78)}[tp]
        if com:
            for i in range(int(L/4.6)): q((i+.08)*4.6,(i+.92)*4.6,.02,2.6)
        for r in range(1 if com else 0,30):
            if .5+3*r+3*f[3]>h-.8: break
            for i in range(int(L/lg)): q((i+f[0])*lg,(i+f[1])*lg,.5+3*(r+f[2]),.5+3*(r+f[3]))
malha('janelas',np.array(Q),np.zeros((len(Q)*2,3)),vid)
H=np.array(S['chao']).reshape(67,67); P=[]; pt=lambda i,j:(-520+i*10,H[j,i]+.02,-310+j*10)
for j in range(66):
    for i in range(66): P+=[*pt(i,j),*pt(i,j+1),*pt(i+1,j),*pt(i+1,j),*pt(i,j+1),*pt(i+1,j+1)]
malha('chao',P,np.full((66*66*2,3),150),mat('chao','concrete_pavement',2.4,val=.95))
# arvores reais
bpy.ops.import_scene.gltf(filepath='arv/a.gltf'); ob=[o for o in bpy.context.selected_objects if o.type=='MESH']
for o in ob: o.hide_render=True; o.data.materials[0].blend_method='HASHED' if hasattr(o.data.materials[0],'blend_method') else None
z=[(o.matrix_world@Vector(v)).z for o in ob for v in o.bound_box]; AH=max(z)-min(z); rng=np.random.default_rng(3); print('arvore',len(ob),AH)
def pl(x,y,zz,h,wd=1):
    R=Matrix.Translation((x,-zz,y))@Matrix.Rotation(rng.random()*6.3,4,'Z')@Matrix.Diagonal((h/AH*wd,h/AH*wd,h/AH,1))
    for o in ob: d=o.copy(); d.hide_render=False; d.parent=None; C.objects.link(d); d.matrix_world=R@o.matrix_world
for x,y,zz,s in S['tree']:
    if math.hypot(x+166,zz-20)<3: continue
    pl(x,y-(s*1.5+.7)-.1,zz,s*2.4+1.2,1.05)
v=[]
for x,y,zz in sh:
    if all((x-a)**2+(zz-b)**2>.35 for a,_,b in v): v.append((x,y,zz))
for x,y,zz in v[:260]: pl(x,y-.75,zz,1.25,1.5)
print('arbustos',len(v))
sx,sy,sz=S['sol']; v=Vector((sx,-sz,sy)).normalized(); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; T=w.node_tree; k=T.nodes.new('ShaderNodeTexSky'); k.sun_disc=False; k.sun_elevation=math.asin(v.z); k.sun_rotation=math.atan2(v.x,v.y)
try: k.sky_type='MULTIPLE_SCATTERING'
except Exception as e: print(e)
# nuvem leve no ceu
tc=T.nodes.new('ShaderNodeTexCoord'); mp=T.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.4,1.4,4); T.links.new(tc.outputs['Generated'],mp.inputs[0]); no=T.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.9; no.inputs['Detail'].default_value=10; no.inputs['Roughness'].default_value=.6; T.links.new(mp.outputs[0],no.inputs['Vector']); r=T.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.5; r.inputs[2].default_value=.78; r.inputs[4].default_value=.75; T.links.new(no.outputs[0],r.inputs[0]); mx=T.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; T.links.new(r.outputs[0],mx.inputs[0]); T.links.new(k.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(9,9.2,9.6,1); T.links.new(mx.outputs[2],T.nodes['Background'].inputs[0]); T.nodes['Background'].inputs[1].default_value=.125
l=bpy.data.lights.new('sol','SUN'); l.energy=5.6; l.angle=.0093; l.color=(1,.9,.74); lo=bpy.data.objects.new('sol',l); C.objects.link(lo); lo.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
x,y,z,a,b,c,f=S['cam']; cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); C.objects.link(co); co.location=(x,-z,y); co.rotation_euler=(Vector((a,-c,b))-co.location).to_track_quat('-Z','Y').to_euler(); cd.sensor_fit='VERTICAL'; cd.angle=math.radians(f); cd.clip_end=3000; sc.camera=co
sc.render.filepath=OUT; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
