"""Batch the linear background pass with Cycles. Blender -b 01_Bell_Array.blend -P render_set.py -- OUTPUT SCALE SAMPLES FRAME:FRAME"""
import bpy,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from press import pickup
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;r=s.render
p=bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type='OPTIX';p.get_devices()
    for d in p.devices:d.use=(d.type=='OPTIX')
    s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
except Exception as e:print(e);s.cycles.device='CPU'
print('Render device',s.cycles.device,flush=True)
r.resolution_percentage=int(args[1]);s.cycles.samples=int(args[2])
frames=[]
for a in args[3:]:
    if a=='--resume':continue
    if ':' in a:
        lo,hi=map(int,a.split(':'))
        frames.extend(range(lo,hi+1))
    else:frames.append(int(a))
for i in frames:
    t=time.time();dst=out/('Bell_%04d.exr'%i)
    if dst.is_file() and dst.stat().st_size>100000 and dst.with_suffix('.json').is_file() and '--resume' in args:continue
    r.filepath=str(dst)
    s.frame_set(i)
    bpy.ops.render.render(write_still=True)
    pickup(s,dst,i)
    print(f'FRAME {i} {time.time()-t:.2f}s',flush=True)
