"""Structured controls for the 96 title frames and the three closing slates.
All design coordinates remain editable. No video decoding is involved.
"""
from pathlib import Path
import copy,json,gzip,functools
import desk,cards
ROOT=Path(__file__).resolve().parents[1]
def labels(k):
    glyphs=json.loads((ROOT/'opening/glyphs.json').read_text(encoding='utf8'))
    fx=[dict(name=name,slot=slot,fx_type='cue',amount=1.,time_offset=0.) for slot,name in [
        ('back','Bell array / 三维灯阵'),('crossbars','Registration / 十字定位'),
        ('scan','Scan / 扫描线'),('memory','Exposures / 活字重影'),
        ('guides','Pickup / 机械引线'),('street','Street / 地铁灯光接续'),('pointers','Signals / 双色标记'),('leading','Exit / 收尾引线')]]
    for i,g in enumerate(glyphs):
        fx.append(dict(name='%02d · %s'%(i+1,g['ch']),slot=i,fx_type='type',size=1.,amount=1.,
                    shift_x=0.,shift_y=0.,spin=0.,time_offset=0.))
    return dict(scene='00  •  片头声明',frame=k+1,grain=1.,glare=1.,ink=1.,wear=1.,motes=True,fx=fx)
def title_control(k,settings=None):
    data=desk.prepare(labels(k),settings)
    a={q['slot']:q for q in data['fx']}
    a['master']=data
    return a
def slates(f):
    cfg=cards.load_sheet(cards.SHEET)
    q=next((s for s in cfg['slates'] if s['first']<=f<=s['last']),None)
    info=dict(scene='52  •  片尾留黑',frame=f,fx=[])
    if q is not None:
        info.update(white=cfg['white'],softness=cfg['softness'],grain=cfg['grain'],halation=cfg['halation'],
                scene=str(q['id'])+'  •  署名')
        for layer in q['layers']:
            a=dict(name=layer['name'],fx_type='signature',amount=layer['opacity'],time_offset=0.,size=1.)
            for key in ('x','y','width','height','rotation','visible'):a[key]=layer[key]
            info['fx'].append(a)
    return info
def title_sheet(f,settings=None):
    cfg=copy.deepcopy(cards.load_sheet(cards.SHEET))
    info=desk.prepare(slates(f),settings)
    for k in ('white','softness','grain','halation'):
        if k in info:cfg[k]=info[k]
    for sheet in cfg['slates']:
        if not sheet['first']<=f<=sheet['last']:continue
        els={q['name']:q for q in info['fx']}
        for o in sheet['layers']:
            q=els.get(o['name'])
            if not q:o['visible']=False;continue
            for k in ('x','y','width','height','rotation','visible'):o[k]=q[k]
            o['opacity']=q['amount']
            for channel in ('dx','dy','opacity_keys','magnification'):
                o[channel]=[[fr+q['time_offset'],v] for fr,v in o[channel]]
            if q.get('size',1.)!=1.:
                o['magnification']=[[t,val*q['size']] for t,val in o['magnification']] or [[f,q['size']]]
    return cfg
@functools.lru_cache(maxsize=2)
def archived(shot):
    with gzip.open(ROOT/'comps'/'motion'/(shot+'.json.gz'),'rt',encoding='utf8') as stream:
        return json.load(stream)
def baseline(shot,k):
    if shot=='00':return labels(k)
    f=k-96
    if f>=1677:return slates(f)
    path=ROOT/'renders'/shot/('F%04d.json'%f)
    if path.is_file():return json.loads(path.read_text(encoding='utf-8-sig'))
    return copy.deepcopy(archived(shot)[path.stem])
