"""第 05、46 镜的合成控制示例。只读现有 EXR，不改场景和 overrides.json。
使用项目的 Python 运行环境执行 studio/exposure_examples.py 输出目录 [05 46]。
每次试验都从当前工程的合成设置开始，坐标按无黑边的原片宽度 1920 定义。
"""
from pathlib import Path
import numpy as np
import cv2,copy,json,sys
import desk,film

ART=Path(__file__).resolve().parents[1]
STUDIES={
    '05':(211, (432,275),{
        'main':{},
        'wires':{'escape_gate':{'wires':0.}},
        'links':{'escape_gate':{'links':0.}},
        'scope':{'escape_gate':{'readouts':0.}},
        'thick':{'diagram':{'*weight':2.5}},
    }),
    '46':(1586,(790,16),{
        'main':{},
        'trace':{'silver':{'visible':False}},
        'trail':{'press_gate':{'afterglow':0.}},
        'weight':{'silver':{'*weight':2.25}},
        'return':{'press_gate':{'return_light':0.}},
    }),
}
def variations(n):
    frame,(x,y),options=STUDIES[n]
    path=ART/'renders'/n/f'F{frame:04d}.exr'
    fx=json.loads(path.with_suffix('.json').read_text('utf-8'))['fx']
    for label,adjustments in options.items():
        sheet=copy.deepcopy(desk.sheet('overrides'))
        objects=sheet.setdefault(n,{}).setdefault('objects',{})
        for control,properties in adjustments.items():
            matches=[el['name'] for el in fx if el.get('channel')==control
                     or el['fx_type']==control
                     or (control=='silver' and el['fx_type']=='pen_trace' and 'channel' not in el)]
            if not matches:raise KeyError(control)
            for obj in matches:objects.setdefault(obj,{}).update(properties)
        img=film.frame(path,settings=sheet)
        assert img.shape==(1734,3840,3)
        tile=img[2*y:2*(y+516),2*x:2*(x+828),::-1]
        yield label,np.uint8(np.rint(255.*np.clip(tile,0.,1.)))
def main(dest,numbers):
    dest.mkdir(exist_ok=True,parents=True)
    cv2.setNumThreads(3)
    for n in numbers:
        for label,img in variations(n):
            out=dest/f'{n}_{label}.jpg'
            ok,jpg=cv2.imencode('.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,99,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
            if not ok:raise OSError(out)
            jpg.tofile(str(out))
            if label=='main':base=img
            change=cv2.absdiff(base,img)
            print(n,label,int((change.max(2)>2).sum()),int(change.max()),flush=True)
if __name__=='__main__':
    if len(sys.argv)<2:raise SystemExit(__doc__)
    main(Path(sys.argv[1]),sys.argv[2:] or list(STUDIES))
