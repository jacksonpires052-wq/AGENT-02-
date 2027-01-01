# tira chuvisco do mapa de luz com o OIDN que vem no bpy
import ctypes as C,numpy as np,sys,glob,os
from PIL import Image
L='/usr/local/lib/python3.13/dist-packages/bpy/lib/'
for f in sorted(glob.glob(L+'libtbb*')): 
    try: C.CDLL(f,mode=C.RTLD_GLOBAL)
    except OSError: pass
o=C.CDLL(L+'libOpenImageDenoise.so.2'); V=C.c_void_p
for n,r,a in (('oidnNewDevice',V,[C.c_int]),('oidnCommitDevice',None,[V]),('oidnNewFilter',V,[V,C.c_char_p]),('oidnSetSharedFilterImage',None,[V,C.c_char_p,V,C.c_int]+[C.c_size_t]*5),('oidnSetFilterBool',None,[V,C.c_char_p,C.c_bool]),('oidnCommitFilter',None,[V]),('oidnExecuteFilter',None,[V]),('oidnGetDeviceError',C.c_int,[V,C.POINTER(C.c_char_p)])): f=getattr(o,n); f.restype=r; f.argtypes=a
d=o.oidnNewDevice(1); o.oidnCommitDevice(d)
for e,s in zip(sys.argv[1::2],sys.argv[2::2]):
    im=np.ascontiguousarray(np.asarray(Image.open(e).convert('RGB'),np.float32)/255); q=np.ascontiguousarray(im**2); h,w,_=im.shape; out=np.zeros_like(im); vazio=im.sum(2)==0
    # preenche os vaos entre as pecas para nao escurecer a borda
    from scipy import ndimage as nd
    i=nd.distance_transform_edt(vazio,return_distances=False,return_indices=True); q=np.ascontiguousarray(q[i[0],i[1]])
    f=o.oidnNewFilter(d,b'RT'); o.oidnSetSharedFilterImage(f,b'color',q.ctypes.data,3,w,h,0,0,0); o.oidnSetSharedFilterImage(f,b'output',out.ctypes.data,3,w,h,0,0,0); o.oidnSetFilterBool(f,b'hdr',True); o.oidnCommitFilter(f); o.oidnExecuteFilter(f); m=C.c_char_p(); print(s,'erro',o.oidnGetDeviceError(d,C.byref(m)),m.value); Image.fromarray((np.sqrt(out.clip(0,1))*255).astype('u1')).save(s,quality=86)
