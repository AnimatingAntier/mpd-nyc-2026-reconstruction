"""Compare three independent shape keys at frame 31 of shot 45.
Run with Blender in background, specifying a new, empty output directory
after --. Nothing is saved to the scene. Uses the original camera.
"""
import sys, json, hashlib
from pathlib import Path
import bpy
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import clay
s=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
if out.exists() and any(out.iterdir()):raise FileExistsError('Choose an empty output directory')
out.mkdir(exist_ok=True,parents=True)
if s.frame_end!=65 or not s.camera or not s.name.startswith('45'):raise RuntimeError('Open shot 45')
s.frame_set(31)
bpy.context.view_layer.update()
arm=s.objects['Arm • repoussé']
keys=arm.data.shape_keys.key_blocks
modes=['Wrist','Forearm','Elbow']
changes={tag:next(k for k in keys if k.name.startswith(tag+' ')) for tag in modes}
if any(abs(k.value)>.00001 for k in changes.values()):raise RuntimeError('This demo expects neutral keys')
ref=np.array([957.,393.])
e=np.array([.494,1.]);e/=np.linalg.norm(e)
r=np.array([e[1],-e[0]])
def project():
    deps=bpy.context.evaluated_depsgraph_get()
    surface=arm.evaluated_get(deps)
    d=surface.data
    v=np.empty((len(d.vertices),3),'f')
    d.vertices.foreach_get('co',v.ravel())
    l=np.empty((len(d.edges),2),'i')
    d.edges.foreach_get('vertices',l.ravel())
    cam=s.camera
    projection=cam.calc_matrix_camera(deps,x=1920,y=867,scale_x=s.render.pixel_aspect_x,scale_y=s.render.pixel_aspect_y)
    t=np.array(projection@cam.matrix_world.normalized().inverted()@surface.matrix_world)
    p=v@t[:,:3].T+t[:,3]
    assert np.isfinite(p).all() and p[:,3].min()>0
    film=(p[:,:2]/p[:,3:4])*np.array([960.,-433.5])+np.array([960.,433.5])
    return (film-ref)@np.stack((r,e)).T,l
def sample(mesh,t):
    v,l=mesh
    u,w=v[l[:,0]],v[l[:,1]]
    good=(u[:,1]<=t)!=(w[:,1]<=t)
    a,b=u[good],w[good]
    j=a[:,0]+(b[:,0]-a[:,0])*((t-a[:,1])/(b[:,1]-a[:,1]))
    low,high=float(j.min()),float(j.max())
    return dict(ends=np.stack((ref+t*e+low*r,ref+t*e+high*r)).round(3).tolist(),width=round(high-low,3))
def state():
    mesh=project()
    return [sample(mesh,t)for t in (36.,180.,286.)]
record={}
def expose(name):
    bpy.context.view_layer.update()
    target=out/(name+'.png')
    record[name]=state()
    clay.inspect(s,31,target)
    print('INSPECT',name,[r['width']for r in record[name]],flush=True)
expose('neutral')
for i,label in enumerate(modes):
    k=changes[label];values=[]
    try:
        for j in range(-3,4):
            name=label.lower()+'_'+str(j+3)
            k.value=j/4.
            if j:expose(name)
            else:record[name]=record['neutral']
            values.append(record[name][i]['width'])
    finally:
        k.value=0.
    assert all(y>x for x,y in zip(values,values[1:])),(label,values)
bpy.context.view_layer.update()
assert state()==record['neutral']
assert all(k.value==0 for k in changes.values())
assert s.frame_current==31
info=dict(shot='45',frame=31,source=1541,edit=1637,design_width=1920,values=[j/4. for j in range(-3,4)],keys=[k.name for k in changes.values()],original_restored=True,positions=record)
(out/'arm.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),encoding='utf8')
print('ARM PROOF',len(list(out.glob('*.png'))),'unique images',flush=True)
