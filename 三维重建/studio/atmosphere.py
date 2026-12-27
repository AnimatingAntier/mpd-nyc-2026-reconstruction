"""Volume integration in Blender camera coordinates. Software controls in the .blend empties.
This module creates a hidden, offscreen OpenGL 4.3 context. No UI or media playback.
"""
from functools import lru_cache
from pathlib import Path
import numpy as np,cv2
import math
P=Path(__file__).resolve().parent
ROOT=P.parent
@lru_cache(1)
def context():
    import moderngl as gl
    return gl.create_standalone_context(require=430)
@lru_cache(8)
def shader(name):
    return context().compute_shader((P/(name+'.comp')).read_text(encoding='utf-8'))
@lru_cache(1)
def flow_noise():
    from scipy.ndimage import gaussian_filter
    rng=np.random.default_rng(78266)
    n=112
    cubes=[]
    for k in range(4):
        base=rng.standard_normal((n,n,n),dtype=np.float32)
        layers=[]
        for j in range(4):
            t=gaussian_filter(base,1.1*2**j,mode='wrap')
            layers.append(t/t.std()*2.**(.481*j))
        g=sum(layers);cubes.append(np.float16(g/g.std()))
    v=np.stack(cubes,axis=3)
    return context().texture3d((n,n,n),4,v.tobytes(),dtype='f2')
def setcam(prog,info):
    for k,v in info['optics'].items():
        if k in prog:prog[k].value=tuple(v) if isinstance(v,list) else v
    if 'time' in prog:prog['time'].value=info['frame']/24.
def dispatch(prog,z,channels=1):
    h,w=z.shape;c=context()
    field=c.texture((w,h),channels,dtype='f4')
    depth=c.texture((w,h),1,np.ascontiguousarray(z,dtype=np.float32).tobytes(),dtype='f4')
    depth.use(0);flow_noise().use(1)
    field.bind_to_image(0,read=False,write=True)
    prog.run((w+15)//16,(h+15)//16,1)
    c.memory_barrier()
    result=np.frombuffer(field.read(),dtype=np.float32).reshape((h,w,channels) if channels!=1 else (h,w))
    depth.release();field.release()
    return result
def shafts(y,z,info,lights):
    if 'optics' not in info:return
    prog=shader('shafts');setcam(prog,info)
    reach=24
    row=np.zeros((reach,3,4),np.float32)
    for j,d in enumerate(lights[:reach]):
        a=np.array(d['origin']);b=np.array(d['end']);v=b-a
        v/=max(1.e-5,np.linalg.norm(v))
        row[j,0,:3]=a;row[j,1,:3]=v
        row[j,0,3]=d.get('radius',.12)*d.get('scale',1.)
        row[j,1,3]=d.get('reach',5.)*d.get('scale',1.)
        row[j,2,:]=d.get('slope',.22),d['amount']*d.get('mask',1.),d.get('soft',.56),d.get('seed',j*23.)
    prog['lights'].write(row.tobytes());prog['count'].value=min(reach,len(lights))
    field=dispatch(prog,z)
    h,w=y.shape
    blur=w*(.00275 if 240<=info['frame']<=263 else .00068)
    if blur>.18:
        r=max(1,round(blur*.346))
        if r>1:
            small=cv2.resize(field,(w//r,h//r),interpolation=cv2.INTER_AREA)
            soft=cv2.resize(cv2.GaussianBlur(small,(0,0),blur/r),(w,h))
        else:soft=cv2.GaussianBlur(field,(0,0),blur)
        field=field*.084+soft*.916 if 240<=info['frame']<=263 else field*.291+soft*.709
    y+=(1.012-y)*(1.-np.exp(-field))
def composite(y,z,info,alpha=None):
    for d in info['fx']:
        if d['fx_type']=='rooffog' and d['amount']>.001:highmist(y,z,info,d,alpha)
    lights=[d for d in info['fx'] if d['fx_type']=='shaft' and d.get('amount',0.)>.0001]
    if lights:shafts(y,z,info,lights)
    for d in info['fx']:
        if d['fx_type'] in ('steam_settings','roof_plume') and d['amount']>.001:steam(y,z,info,d)

def steam(y,z,info,settings):
    import os
    base=Path(os.getenv('NYC_SMOKE_HOME',str(ROOT/'renders'/'steam')))
    f=info['frame'];path=base/('S%04d.npz'%f)
    mobile=settings['fx_type']=='roof_plume'
    if mobile:path=base/('T%d_%04d.npz'%(settings['slot'],f))
    if not path.is_file():
        if os.getenv('NYC_VFX_REQUIRED','0')=='1':raise FileNotFoundError(path)
        return
    with np.load(path) as stuff:
        dx=float(stuff['spacing']);field=np.float16(np.float32(stuff['field'])*float(stuff['unit']))
        corner=stuff['origin'].astype('float32')
    if field.max()<.001:return
    if mobile:corner+=np.array(settings['origin'],dtype='float32')
    dims=field.shape[::-1]
    src=context().texture3d(dims,1,field.tobytes(),dtype='f2')
    src.repeat_x=False;src.repeat_y=False;src.repeat_z=False
    src.use(2)
    # Keep the original integration program for the station, taxis and rooftops.
    # Even unused branches in a new kernel can change the last float bit.
    liberty=(1434<=f<=1459 or 1511<=f<=1575)
    g=shader('liberty_volume' if liberty else 'volume')
    setcam(g,info)
    g['corner'].value=tuple(corner)
    g['extent'].value=tuple(n*dx for n in dims)
    g['dx'].value=dx
    g['detail'].value=settings.get('detail',.64)
    g['density'].value=settings.get('density',1.)*settings['amount']*(3.266 if f<348 else 2.861)
    g['power'].value=settings.get('light',1.)
    if liberty:
        g['street'].value=settings.get('street_backlight',0.)
        g['settle'].value=settings.get('street_settle',.932 if g['street'].value else 0.)
    h,w=y.shape
    # Soft media need fewer spatial samples than their opaque holdouts.
    w0=min(2816 if mobile else 2448,w);h0=round(h*w0/w)
    dep=cv2.resize(z,(w0,h0),interpolation=cv2.INTER_NEAREST) if w0!=w else z
    arr=dispatch(g,dep,2)
    src.release()
    if w0!=w:arr=cv2.resize(arr,(w,h),interpolation=cv2.INTER_LINEAR)
    if w>768:arr=cv2.GaussianBlur(arr,(0,0),.000294*w)
    y*=1.-arr[:,:,1]
    y+=arr[:,:,0]

def highmist(y,z,info,d,alpha=None):
    prog=shader('highmist')
    setcam(prog,info)
    prog['sun'].value=(d['u'],d['v'])
    prog['veil'].value=(d['near'],d['far'],d['density'],1.)
    prog['sky'].value=(d.get('floor',.031),d.get('ceiling',.827),d.get('darken',.783),d.get('disturb',.035))
    prog['scatter'].value=(d['w'],d['h'],d.get('structure',.214),d.get('brightness',.371))
    h,w=y.shape
    # Thin wires need a high-resolution matte, even when rendering soft clouds.
    prog['dynamics'].value=(d.get('cloud_pitch',.0117),d.get('front',.82),d.get('shadow_air',.159),d.get('cloud_speed',1.))
    if alpha is None:alpha=np.float32(z<d['far'])
    mask=context().texture((w,h),1,np.ascontiguousarray(alpha,dtype=np.float32).tobytes(),dtype='f4')
    mask.use(3)
    try:field=dispatch(prog,z,2)
    finally:mask.release()
    if w>=860:field=cv2.GaussianBlur(field,(0,0),.00022*w)
    y*=1.-field[:,:,1]*d['amount']
    y+=field[:,:,0]*d['amount']
