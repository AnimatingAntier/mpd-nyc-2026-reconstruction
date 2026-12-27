"""Shot trims and keyframed, non-destructive overrides for the Blender FX.
The numbers in a tone curve are 0–255 design coordinates. The actual mapping
uses monotone cubic interpolation and a 16-bit index into floating-point values.
"""
from pathlib import Path
from functools import lru_cache
import os,json
import numpy as np,cv2
from scipy.interpolate import PchipInterpolator
D=Path(__file__).resolve().parents[1]/'comps'
@lru_cache(8)
def read_config(name,stamp):
    return json.loads(Path(name).read_text(encoding='utf-8-sig'))
def sheet(key):
    path=Path(os.environ.get('NYC_'+key.upper(),D/(key+'.json')))
    if not path.is_file():
        if 'NYC_'+key.upper() in os.environ:raise FileNotFoundError(path)
        return {}
    return read_config(str(path),path.stat().st_mtime_ns)
def keyed(x,f):
    if isinstance(x,dict) and 'keys' in x:
        times,values=zip(*x['keys'])
        if x.get('hold',False):return values[max(0,np.searchsorted(times,f,side='right')-1)]
        return float(np.interp(f,times,values))
    return x
def props(dst,changes,f):
    for name,value in changes.items():
        if name=='_comment':continue
        if name.startswith('+'):dst[name[1:]]=dst.get(name[1:],0.)+keyed(value,f)
        elif name.startswith('*'):dst[name[1:]]=dst.get(name[1:],1.)*keyed(value,f)
        else:dst[name]=keyed(value,f)
def prepare(info,config=None):
    shot=info['scene'].split()[0];f=info['frame']
    a=sheet('overrides') if config is None else config
    for q in ('all',shot):
        entry=a.get(q,{})
        props(info,entry.get('scene',{}),f)
        if not entry:continue
        fx=[]
        for el in info['fx']:
            props(el,entry.get('kinds',{}).get(el['fx_type'],{}),f)
            props(el,entry.get('objects',{}).get(el.get('name',''),{}),f)
            if el.get('visible',True):fx.append(el)
            elif el['fx_type'] in ('edgepiece','lockup','fuse','type','cue','signature','aperture'):
                # Preserve the topology of a title rig when a single component is muted.
                el['amount']=0.
                if el['fx_type']=='aperture':el.update(rim=0.,shaft=0.)
                fx.append(el)
        info['fx']=fx
    return info
@lru_cache(68)
def lut(knots,values):
    if len(knots)!=len(values) or knots[0]!=0 or knots[-1]!=255:
        raise ValueError('A trim curve needs one value at every input knot, including 0 and 255.')
    u=np.linspace(0.,255.,65536,dtype=np.float64)
    v=PchipInterpolator(knots,values,extrapolate=False)(u)
    return np.ascontiguousarray(np.clip(v/255.,0.,1.),dtype=np.float32)
def trim(y,info):
    cfg=sheet('grade')
    if not cfg.get('enabled',False) or os.environ.get('NYC_FLAT')=='1':return y
    shot=info['scene'].split()[0];f=info['frame']
    p=cfg.get('shots',{}).get(shot,{})
    if not p.get('enabled',True):return y
    m=keyed(p.get('mix',1.),f)
    if m<=0.:return y
    x=tuple(cfg['knots']);v=tuple(p.get('curve',x))
    if x!=v:
        table=lut(x,v)
        idx=np.uint16(np.clip(y,0.,1.)*65535.+.5)
        final=table[idx]
        y=final if m>=1. else cv2.addWeighted(y,1.-m,final,m,0.)
    fine=keyed(p.get('detail',0.),f)*m
    if abs(fine)>.0001:
        # Optical radius is given in 4K output pixels, never applied to graphics or grain.
        radius=max(.37,p.get('radius',2.17)*y.shape[1]/3840.)
        soft=cv2.GaussianBlur(y,(0,0),radius)
        y=cv2.addWeighted(y,1.+fine,soft,-fine,0.)
        y=np.clip(y,0.,1.)
    info['grain']=info.get('grain',1.)*keyed(p.get('grain_scale',1.),f)
    return y
