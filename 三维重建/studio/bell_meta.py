"""Update the prologue's projected mechanical paths without a beauty render.
Run with nyc.cmd meta 00 [first [last]] after editing the trace_xyz data.
"""
import bpy
import sys
from pathlib import Path
import tempfile

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'opening'))
from press import pickup

def reproject(scene,out,first,last):
    if not (1<=first<=last<=96):
        raise ValueError('Choose frame numbers 1 to 96 inclusive')
    if scene.camera is None or not any('pickup' in ob for ob in scene.objects):
        raise ValueError('This scene has no mechanical projection paths or camera')
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.projections-',dir=out) as cache:
        temporary=Path(cache)
        for frame in range(first,last+1):
            scene.frame_set(frame)
            bpy.context.view_layer.update()
            pickup(scene,temporary/f'Bell_{frame:04d}.exr',frame)
        for path in sorted(temporary.glob('Bell_*.json')):
            path.replace(out/path.name)
    print('Updated',last-first+1,'projection records • EXR files left unchanged',flush=True)

if __name__=='__main__':
    folder,begin,end=sys.argv[sys.argv.index('--')+1:]
    reproject(bpy.context.scene,Path(folder),int(begin),int(end))
