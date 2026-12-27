"""Render all sixteen 3D dies in a contact sheet and store the positions
from the composed camera. The sheet only exists in the unsaved render job.
Blender -b 02_Letterpress.blend -P strike.py -- renders/relief 2048 48 1:96
"""
from pathlib import Path
import sys,bpy,json,time,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]);out.mkdir(exist_ok=True,parents=True)
size=int(args[1]);samples=int(args[2])
assert size>=512 and (size%8)==0
frames=[]
for arg in args[3:]:
    if arg.startswith('--'):continue
    if ':' in arg:
        start,stop=map(int,arg.split(':'));frames.extend(range(start,stop+1))
    else:frames.append(int(arg))
def flagged(att):
    return {int(o[att]):o for o in s.objects if att in o}
beds=flagged('bed_slot');heads=flagged('print_slot');hubs=flagged('bearing');dies=flagged('index')
total=range(int(s['engraved']));count=int(s['cells'])
for values in (beds,heads,hubs,dies):assert sorted(values)==list(total)
assert s.camera.data.type=='ORTHO' and len(total)==count**2
r=s.render
x0,y0=r.resolution_x,r.resolution_y
start_scale=s.camera.data.ortho_scale
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    for d in prefs.devices:d.use=(d.type=='OPTIX')
    s.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
except Exception as e:
    print(e);s.cycles.device='CPU'
s.cycles.samples=samples
s.cycles.adaptive_min_samples=min(samples,12)
r.resolution_percentage=100
print('Platen •',len(total),size,'samples',samples,s.cycles.device,flush=True)
s.frame_set(frames[0])
base={i:v.location.copy()for i,v in beds.items()}
def point(p):
    q=world_to_camera_view(s,s.camera,p)
    return (round(1920.*q.x,5),round(107.+(1.-q.y)*867.,5))
for f in frames:
    path=out/f'Die_{f:04d}.exr'
    if '--resume' in args and path.is_file() and path.with_suffix('.json').is_file():continue
    t=time.perf_counter()
    for i,o in beds.items():o.location=base[i]
    r.resolution_x=x0;r.resolution_y=y0;s.camera.data.ortho_scale=start_scale
    s.frame_set(f)
    bpy.context.view_layer.update()
    cam=s.camera.matrix_world.normalized()
    inv=cam.inverted();span=s.camera.data.ortho_scale
    pitch=s['pitch']
    note={'frame':f,'layout':s['layout'],'span':round(pitch*1920./span,6),'tiles':count,'items':[]}
    offsets={}
    for i in total:
        head=heads[i]
        m=head.matrix_world.translation
        actual=dies[i].matrix_world
        half=dies[i]['depth_in_design_px']*.0053
        angle=inv.to_3x3()@actual.to_3x3().normalized()@Vector((0.,0.,1.))
        dx,dy,dz=inv@m
        x=(i%count-(count-1)/2.)*pitch;y=((count-1)/2.-i//count)*pitch
        offsets[i]=cam.to_3x3()@Vector((x-dx,y-dy,0.))
        measure=max(max(abs(u)for u in (inv@actual@Vector(p)-Vector((dx,dy,dz)))[:2])for p in dies[i].bound_box)
        # Allow a safety margin for the chamfer and reconstruction filter.
        if measure>pitch*.485:raise RuntimeError(f'Increase scene.pitch for die {i+1} at {f}')
        note['items'].append(dict(char=dies[i]['character'],origin=point(m),
            pin=point(hubs[i].matrix_world.translation),
            face=point(actual@Vector((0.,0.,half))),axis=[round(float(v),6) for v in angle],
            pressure=round(float(head['pressure']),6),lamp=round(float(head['lamp']),6)))
    if '--meta' not in args:
        for i,q in beds.items():q.location=base[i]+offsets[i]
        r.resolution_x=size;r.resolution_y=size;s.camera.data.ortho_scale=pitch*count
        bpy.context.view_layer.update()
        r.filepath=str(path)
        bpy.ops.render.render(write_still=True)
    target=path.with_suffix('.json')
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(note,indent=1,ensure_ascii=False),encoding='utf8')
    tmp.replace(target)
    print('DIE',f,f'{time.perf_counter()-t:.2f}s',flush=True)
