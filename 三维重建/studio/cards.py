"""49–52. Optical titles from individual transparent SVG marks and editable JSON controls.
Call cards.frame(source_frame) to compose. Controls use the 1452-unit design grid.
"""
from pathlib import Path
from math import cos,sin,radians
from functools import lru_cache
import json,sys
import numpy as np,cv2,resvg_py
import film
ROOT=Path(__file__).resolve().parents[1]
SHEET=ROOT/'comps'/'credits.json'
ASSETS=ROOT/'assets'/'credits'
@lru_cache(2)
def load_sheet(path):
    return json.loads(Path(path).read_text(encoding='utf8'))
@lru_cache(42)
def ink(name,pixels):
    if not (ASSETS/name).exists():
        # A fresh checkout has no third-party wordmark files.
        from PIL import Image,ImageFont,ImageDraw
        text=Path(name).stem[3:].replace('_',' ')
        typ=ImageFont.truetype(str(ROOT/'assets/fonts/FiraSans-Bold.otf'),136)
        x0,y0,x1,y1=typ.getbbox(text)
        img=Image.new('L',(x1-x0+6,y1-y0+6))
        ImageDraw.Draw(img).text((3-x0,3-y0),text,font=typ,fill=255)
        return np.asarray(img,dtype='float32')/255.
    body=(ASSETS/name).read_text(encoding='utf-8')
    png=resvg_py.svg_to_bytes(svg_string=body,width=pixels,skip_system_fonts=True,shape_rendering='geometric_precision')
    img=cv2.imdecode(np.frombuffer(png,np.uint8),cv2.IMREAD_UNCHANGED)
    return img[:,:,1].astype('float32')*(img[:,:,3].astype('float32')/65025.)
def at(keys,t,fallback=0.):
    if not keys:return fallback
    a,b=zip(*keys)
    return float(np.interp(t,a,b))
def element(dst,q,f,ox,oy,g,unit):
    if not q['visible']:return
    amt=q['opacity']*at(q['opacity_keys'],f,1.)
    zoom=at(q['magnification'],f,1.)*g
    if zoom<=0. or amt<=0.:return
    w,h=q['width']*zoom*unit,q['height']*zoom*unit
    xc=unit*((q['x']+at(q['dx'],f)+.5*q['width']-ox)*g+ox)
    yc=unit*((q['y']+at(q['dy'],f)+.5*q['height']-oy)*g+oy)
    angle=radians(q['rotation']);c=cos(angle);s=sin(angle)
    ww=round(abs(w*c)+abs(h*s)+6);hh=round(abs(w*s)+abs(h*c)+6)
    x0=round(xc-.5*ww);y0=round(yc-.5*hh)
    if q['file']:
        mark=ink(q['file'],max(2,round(q['width']*6.54)))
    else:
        mark=np.ones((32,8),np.float32)
    sh,sw=mark.shape
    # Resample only a small moving mark, using two samples along each axis.
    M=np.array([[2*c*w/sw,-2*s*h/sh],[2*s*w/sw,2*c*h/sh]])
    shift=np.array((2*(xc-x0)-.5,2*(yc-y0)-.5))-M@np.array((.5*sw-.5,.5*sh-.5))
    r=cv2.warpAffine(mark,np.column_stack([M,shift]),(ww*2,hh*2),flags=cv2.INTER_LINEAR)
    r=cv2.resize(r,(ww,hh),interpolation=cv2.INTER_AREA)
    bottom,right=dst.shape
    ymin=max(y0,0);xmin=max(x0,0);ymax=min(bottom,y0+hh);xmax=min(right,x0+ww)
    if xmin>=xmax or ymin>=ymax:return
    v=dst[ymin:ymax,xmin:xmax]
    v[:]=np.maximum(v,r[ymin-y0:ymax-y0,xmin-x0:xmax-x0]*amt)
def frame(f,width=3840,sheet=None):
    config=load_sheet(SHEET) if sheet is None else sheet
    if width==0:width=3840
    height=round(width*1734/3840)
    choice=next((d for d in config['slates'] if d['first']<=f<=d['last']),None)
    if choice is None:return np.zeros((height,width,3),np.float32)
    y=np.zeros((height,width),np.float32)
    unit=width/config['width'];g=at(choice['zoom'],f,1.)
    for q in choice['layers']:
        element(y,q,f,config['x'],config['y'],g,unit)
    s=width/3840
    mask=film.blur(y,s*config['softness'])
    half=film.resize(y,width*.425,method=cv2.INTER_AREA)
    spill=.183*film.blur(half,1.512*s)+.205*film.blur(half,5.4*s)+.104*film.blur(half,11.73*s)
    y=config['white']*mask+film.resize(spill,width,height)*(1.-.934*mask)*config['halation']
    y=np.minimum(1.,y)*at(choice['opacity'],f,1.)
    return film.finish(y,dict(frame=f,grain=config['grain']))
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
    for a in sys.argv[2:]:
        i=int(a)
        x=frame(i)
        print(a,round(x.mean()*255,3),round(x.max()*255,2))
        v=cv2.resize(x,(1452,656),interpolation=cv2.INTER_AREA)
        (out/f'card{i}.png').write_bytes(cv2.imencode('.png',np.clip(v*255+.5,0,255).astype('uint8'))[1].tobytes())
