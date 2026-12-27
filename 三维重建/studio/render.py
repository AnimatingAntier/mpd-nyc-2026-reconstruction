"""Background batch utility. Each shot is a stand-alone Blender file.
Render pass, camera information and all keyed FX controls to a specified folder.
-- <folder> <resolution percent> <samples> <source frames or A:B> [--resume]
"""
from pathlib import Path
import os,sys,time,math,json
import bpy
from math import atan2,hypot
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene;r=s.render
out=Path(args[0]);out.mkdir(parents=True,exist_ok=True)
r.resolution_percentage=int(args[1])
if int(args[2])>0:s.cycles.samples=int(args[2])
if r.resolution_percentage<50:
    s.cycles.adaptive_min_samples=min(2,s.cycles.samples)
    r.use_motion_blur=s.cycles.samples>3
r.threads_mode='FIXED';r.threads=9
r.use_persistent_data=True
pref=bpy.context.preferences.addons['cycles'].preferences
try:
    pref.compute_device_type='OPTIX';pref.get_devices()
    for d in pref.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
except Exception as e:print(e);s.cycles.device='CPU'
print('RENDER',s.name,s.cycles.device,s.cycles.samples,'samples','size',r.resolution_percentage,'percent',flush=True)
def metadata(i):
    cam=s.camera
    info={'scene':s.name,'frame':i,'camera':cam.name,'fx':[]}
    m=cam.matrix_world.to_3x3().normalized()
    info['optics']={'eye':list(cam.matrix_world.translation),'right':list(m.col[0]),'up':list(m.col[1]),'forward':list(-m.col[2]),'ortho':int(cam.data.type=='ORTHO'),'width':cam.data.ortho_scale if cam.data.type=='ORTHO' else cam.data.sensor_width/cam.data.lens,'focus':cam.data.dof.focus_distance,'fstop':cam.data.dof.aperture_fstop if cam.data.dof.use_dof else 0.}
    equidistant=cam.data.type=='PANO' and cam.data.panorama_type=='FISHEYE_LENS_POLYNOMIAL' and 'projection' in cam
    if equidistant:
        length=-1./cam.data.fisheye_polynomial_k1
        info['optics'].update(projection='equidistant',gate=36./cam.data.sensor_width,mm=length,focal=length/cam.data.sensor_width,
                              coefficient=cam.data.fisheye_polynomial_k1,sensor_width=cam.data.sensor_width)
    def project_point(co):
        if not equidistant:return world_to_camera_view(s,cam,co)
        q=cam.matrix_world.inverted()@co
        plane=hypot(q.x,q.y)
        radius=info['optics']['focal']*atan2(plane,-q.z)/max(plane,1.e-10)
        return Vector((.5+q.x*radius,.5+q.y*radius*r.resolution_x/r.resolution_y,q.length))
    for name in ('exposure','haze','grain','glare','negative','shutter_flash','lift','contrast','vignette','streaks','patina','sharpen'):
        info[name]=s.get(name,0.)
    for o in s.objects:
        if 'fx_type' not in o or o.hide_render:continue
        d={k:o[k] for k in o.keys() if isinstance(o[k],(str,float,int))}
        if o.get('screen_space',False):
            u,v,z=o.location.x,o.location.y,0.
        else:
            c=o.matrix_world.translation;d['origin']=list(c);q=project_point(c)
            u,v,z=q.x,1.-q.y,q.z
            other=project_point(c+cam.matrix_world.to_quaternion()@Vector((1,0,0)))
            d['unit']=float(info['optics']['focal']/max(.001,z) if equidistant else other.x-u)
        if 'b_x' in d:
            dest=o.get('link_to'); q=dest.matrix_world.translation if dest else Vector((d['b_x'],d['b_y'],d['b_z']))
            d['end']=list(q)
            end=project_point(q)
            d.update(bu=float(end.x),bv=float(1-end.y))
        d.update(u=float(u),v=float(v),depth=float(z),name=o.name,scale=float(o.matrix_world.to_scale()[0]))
        if d['fx_type']=='tower_grain':
            grid=bpy.data.node_groups.get('37  ·  基准网格与微孔   /   Register')
            pitch=grid.nodes.get('格距  /  在 1920 宽度上') if grid else None
            if pitch:d['subcell']=float(max(2.,pitch.outputs[0].default_value*.25))
        if d['fx_type']=='pen_trace':
            d['gate_u']=d['u'];d['gate_v']=d['v']
        info['fx'].append(d)
    if any(d['fx_type']=='pen_trace' for d in info['fx']):
        sys.dont_write_bytecode=True
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from scribe import expose
        expose(s,info['fx'])
    return info
req=[]
lo=s['source_first'];hi=s['source_last']
for a in args[3:]:
    if a.startswith('--'):continue
    if ':' in a:
        j,k=map(int,a.split(':'));req.extend(range(j,k+1))
    else:req.append(int(a))
if not req:req=list(range(lo,hi+1))
start=time.perf_counter();done=0
for i in req:
    assert lo<=i<=hi,(i,lo,hi)
    dst=out/f'F{i:04d}.exr';meta=dst.with_suffix('.json')
    if '--resume' in args and dst.is_file() and dst.stat().st_size>10000 and meta.is_file():continue
    t=time.perf_counter()
    s.frame_set(i-lo+1)
    bpy.context.view_layer.update()
    data=metadata(i)
    if '--meta' not in args:
        r.filepath=str(dst)
        bpy.ops.render.render(write_still=True)
    meta.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
    done+=1
    print('FRAME %04d   %.2fs   mean %.2fs   %d of %d'%(i,time.perf_counter()-t,(time.perf_counter()-start)/done,done,len(req)),flush=True)
