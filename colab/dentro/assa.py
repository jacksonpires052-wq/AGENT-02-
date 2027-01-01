# assa a luz (ceu + sol + rebatida) no mapa de luz. uso: python3 assa.py nome RES AMOSTRAS
import sys,time,numpy as np,bpy,math
from motor import *
def pose_(V,x,y,g,s=1): co,si=math.cos(g),math.sin(g); W=V*s; return np.stack([W[:,0]*co-W[:,1]*si+x,W[:,0]*si+W[:,1]*co+y,W[:,2]],1)

def assa(nome,c,res,am,sol=(38,215,3.2,9),ceu=1.0,extra=None,cor_ceu=(.86,.92,1.0),escala=2.6,fora=(TETO,),pose=None,luzes=None,saida=None):
    t0=time.time(); UV,d=empacota(c,res); V,N,C,U,I,g=malha(c,UV); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'
    dev='CPU'
    try:
        pf=bpy.context.preferences.addons['cycles'].preferences
        for tp in ('OPTIX','CUDA'):
            try: pf.compute_device_type=tp; pf.get_devices(); on=[x for x in pf.devices if x.type==tp]
            except Exception: on=[]
            if on:
                for x in pf.devices: x.use=x.type==tp
                S.cycles.device='GPU'; dev=tp; break
    except Exception as e: print(e)
    ma=np.repeat(np.round(C[I[:,0],3]*255).astype(int),1); fica=~np.isin(ma,fora); J=I[fica][:,[0,3,2,1]]   # y vira -y: inverte o sentido
    def obj(n,V,J,C,U=None):
        me=bpy.data.meshes.new(n); W=V.copy(); W[:,1]*=-1; me.vertices.add(len(W)); me.vertices.foreach_set('co',W.astype(np.float32).reshape(-1)); me.loops.add(J.size); me.loops.foreach_set('vertex_index',J.astype(np.int32).reshape(-1)); me.polygons.add(len(J)); me.polygons.foreach_set('loop_start',np.arange(0,J.size,4,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(J),4,np.int32)); me.update(calc_edges=True)
        if U is not None: uv=me.uv_layers.new(name='l'); uv.data.foreach_set('uv',np.stack([U[J.reshape(-1),0],1-U[J.reshape(-1),1]],1).reshape(-1))
        a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); k=np.ones((len(V),4)); k[:,:3]=C[:,:3]**2.2; a.data.foreach_set('color',k.reshape(-1)); o=bpy.data.objects.new(n,me); S.collection.objects.link(o)
        m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); b=nt.nodes.new('ShaderNodeBsdfDiffuse'); q=nt.nodes.new('ShaderNodeVertexColor'); q.layer_name='c'; s=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(q.outputs[0],b.inputs[0]); nt.links.new(b.outputs[0],s.inputs[0]); me.materials.append(m); return o,nt
    pz_=pose_
    o,nt=obj(nome,pz_(V,*pose) if pose else V,J,C,U)
    if extra: obj('extra',*extra)
    im=bpy.data.images.new('l',res,res,float_buffer=True); im.generated_color=(0,0,0,1); q=nt.nodes.new('ShaderNodeTexImage'); q.image=im; nt.nodes.active=q
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*cor_ceu,1); w.node_tree.nodes['Background'].inputs[1].default_value=ceu
    if sol: L=bpy.data.lights.new('s','SUN'); L.energy=sol[2]; L.angle=math.radians(sol[3]); L.color=(1,.90,.76); so=bpy.data.objects.new('s',L); so.rotation_euler=(math.radians(90-sol[0]),0,math.radians(sol[1])); S.collection.objects.link(so)
    for lx,ly,lz_,pw,cr,rz in luzes or []:
        L=bpy.data.lights.new('p','POINT'); L.energy=pw; L.color=cr; L.shadow_soft_size=rz; q_=bpy.data.objects.new('p',L); q_.location=(lx,-ly,lz_); S.collection.objects.link(q_)
    S.cycles.sample_clamp_indirect=4 if luzes else 0
    S.cycles.samples=am; S.cycles.max_bounces=5; S.cycles.diffuse_bounces=4; S.render.bake.use_pass_direct=True; S.render.bake.use_pass_indirect=True; S.render.bake.use_pass_color=False; S.render.bake.margin=2; S.render.bake.margin_type='EXTEND'
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.bake(type='DIFFUSE'); a=np.array(im.pixels[:],np.float32).reshape(res,res,4)[::-1,:,:3]
    from PIL import Image
    Image.fromarray((np.sqrt(np.clip(a/escala,0,1))*255+.5).astype(np.uint8)).save((saida or nome)+'.png'); print(saida or nome,dev,'px/m %.0f'%d,'media %.2f max %.2f'%(a[a.sum(2)>0].mean(),np.percentile(a,99.5)),'%.0fs'%(time.time()-t0),flush=True)
    return V,N,C,U,I,g
if __name__=='__main__':
    import aptos,nav
    n,res,am=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    for k in (aptos.P if n=='aptos' else [n]):
        c,i=aptos.monta(k); r=assa('ap_'+k,c,res,am); grava('ap_'+k+'.bin',c,*r,extra=dict(luz=2.6,nav=nav.nav(k,i)))
