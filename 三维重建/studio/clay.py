"""Non-destructive inspection of a scene without lighting, textures or post.
Run inside background Blender. All changes are in memory only.
blender -b --factory-startup -P clay.py -- folder 00.42 01.0064 45.1541
00 uses the prologue's local timeline, 01–48 use zero-based source frames.
"""
from pathlib import Path
import sys,bpy,csv,math
from mathutils import Vector
ART=Path(__file__).resolve().parents[1]
def curved_studio(s):
    """Workbench does not project fisheye rays. Override materials in memory
    and let Cycles trace the actual lens, including both aperture crops."""
    s.render.engine='CYCLES'
    s.cycles.samples=28;s.cycles.adaptive_min_samples=4;s.cycles.adaptive_threshold=.048
    s.cycles.use_denoising=True;s.cycles.max_bounces=1;s.cycles.filter_width=1.26
    s.cycles.device='CPU'
    if s.get('clay_ready',False):
        s.cycles.device=s['clay_device'];return
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type='OPTIX';p.get_devices()
        for d in p.devices:d.use=d.type=='OPTIX'
        if any(x.use for x in p.devices):s.cycles.device='GPU'
    except Exception:pass
    s['clay_device']=s.cycles.device;s['clay_ready']=True
    for ob in s.objects:
        if ob.type=='LIGHT' or (ob.type in ('MESH','CURVE') and not ob.visible_camera):ob.hide_render=True
    bg=next(o for o in s.world.node_tree.nodes if o.type=='BACKGROUND')
    bg.inputs[0].default_value=(.0074,.011,.018,1.)
    bg.inputs[1].default_value=1.
    m=bpy.data.materials.new('Inspection   /   geometry only');m.use_nodes=True
    g=m.node_tree;g.nodes.clear();L=g.links.new
    def new(name):return g.nodes.new('ShaderNode'+name)
    def step(fn,a,b):
        v=new('Math');v.operation=fn
        for j,x in enumerate((a,b)):
            if isinstance(x,float):v.inputs[j].default_value=x
            else:L(x,v.inputs[j])
        return v.outputs[0]
    geo=new('NewGeometry')
    def dot(a,b):
        v=new('VectorMath');v.operation='DOT_PRODUCT';L(a,v.inputs[0])
        if isinstance(b,tuple):v.inputs[1].default_value=b
        else:L(b,v.inputs[1])
        return v.outputs[1]
    n=geo.outputs['Normal']
    diffuse=step('MAXIMUM',dot(n,(-.493,-.634,.593)),0.)
    facing=step('ABSOLUTE',dot(n,geo.outputs['Incoming']),0.)
    shade=step('ADD',step('MULTIPLY',diffuse,.674),.263)
    shade=step('MULTIPLY',shade,step('ADD',step('MULTIPLY',step('MINIMUM',step('MULTIPLY',facing,4.67),1.),.91),.09))
    lamp=new('BsdfPrincipled');lamp.inputs['Base Color'].default_value=(.395,.601,.724,1.)
    lamp.inputs['Roughness'].default_value=.763
    lamp.inputs['Specular IOR Level'].default_value=.116
    lamp.inputs['Emission Color'].default_value=(.097,.129,.153,1.)
    L(shade,lamp.inputs['Emission Strength']);L(lamp.outputs[0],new('OutputMaterial').inputs['Surface'])
    for i,(rot,energy,angle) in enumerate([((.875,.693,1.014),1.905,.27),((-.641,-1.473,.813),1.612,.174),((.113,-.895,-.911),.344,.615)]):
        light=bpy.data.lights.new('Inspection '+str(i),'SUN');light.energy=energy;light.angle=angle
        ob=bpy.data.objects.new(light.name,light);s.collection.objects.link(ob)
        ob.rotation_euler=rot
    s.view_layers[0].material_override=m
def inspect(s,idx,file):
    s.frame_set(idx)
    if s.name.startswith(('03 ','22 ','23 ','24 ','25 ','26 ','27 ','28 ','33 ','34 ','35 ','36 ','37 ')):
        for ob in s.objects:
            if ob.type=='MESH' and not ob.visible_camera:ob.hide_render=True
    if s.name.startswith(('00 ','02 ','05 ','41 ','45 ','46 ','47 ','48 ')):
        for ob in s.objects:
            if ob.type in ('MESH','CURVE','FONT') and not ob.visible_camera:ob.hide_render=True
    if s.camera.data.type!='PANO':s.render.engine='BLENDER_WORKBENCH'
    s.render.resolution_x=1920;s.render.resolution_y=867;s.render.resolution_percentage=100
    s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
    s.render.image_settings.compression=12
    s.render.film_transparent=False
    s.render.use_motion_blur=False
    s.render.use_compositing=False
    s.render.use_sequencer=False
    s.camera.data.dof.use_dof=False
    s.world.color=(.0074,.011,.018)
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=-.18;s.view_settings.gamma=1.
    sh=s.display.shading
    s.display.render_aa='16'
    sh.light='STUDIO';sh.studio_light='paint.sl'
    sh.color_type='SINGLE';sh.single_color=(.465,.635,.721)
    sh.show_specular_highlight=True;sh.show_shadows=True;sh.show_cavity=True
    sh.cavity_type='BOTH';sh.cavity_ridge_factor=1.21;sh.cavity_valley_factor=1.69
    sh.curvature_ridge_factor=1.34;sh.curvature_valley_factor=1.11
    sh.show_object_outline=True;sh.object_outline_color=(.018,.075,.089)
    s.display.matcap_ssao_distance=.327
    s.display.matcap_ssao_samples=18;s.display.shadow_shift=.347
    s.display.light_direction=Vector((-.317,-.711,.578)).normalized()
    if s.camera.data.type=='PANO':curved_studio(s)
    s.render.filepath=str(file)
    bpy.ops.render.render(write_still=True)
def run(argv):
    out=Path(argv[0]);out.mkdir(parents=True,exist_ok=True)
    with (ART/'studio/shots.csv').open(encoding='utf-8-sig') as f:
        bases={row['number']:int(row['source_in']) for row in csv.DictReader(f)}
    for pair in argv[1:]:
        n,fr=pair.split('.')
        path=ART/'opening/01_Bell_Array.blend' if n=='00' else ART/'scenes'/(n+'.blend')
        bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
        s=bpy.context.scene
        k=int(fr) if n=='00' else int(fr)-bases[n]+1
        if k<s.frame_start or k>s.frame_end:raise ValueError((n,k))
        inspect(s,k,out/(n+'_'+fr.zfill(4)+'.png'))
        print('MODEL',pair,'frame',k,flush=True)
if __name__=='__main__':run(sys.argv[sys.argv.index('--')+1:])
