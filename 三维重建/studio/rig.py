"""Astra 6.3 • shared physical rig for the NYC reconstruction.
Coordinates are metres, +Z vertical. Source frame numbers in Python are zero-based.
A shot opens on local frame 1. No footage, frame textures or screen-space geometry in this kit.
"""
import bpy, os, sys, math, random, bmesh, warnings
from pathlib import Path
from types import SimpleNamespace
from mathutils import Euler, Matrix, Vector, Quaternion
from math import pi, sin, cos, radians as rad, sqrt, acos, atan2, exp, tan
warnings.filterwarnings("ignore",category=DeprecationWarning)
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
V=Vector
D=rad
TAU=2*pi
G=SimpleNamespace()
def v3(v):return v if getattr(v,'__len__',None) else (v,v,v)
def rgb(c):return (*v3(c),1.)
def angles(v):return tuple(map(rad,v))
def bound(q,l=0.,r=1.):return min(max(l,q),r)
def mix(a,b,t):return a+(b-a)*t
def smooth(a,b,x):
    t=bound((x-a)/(b-a));return t*t*(3-2*t)
def local(frame):return float(frame-G.lo+1)
def key(o,prop,values,style=None):
    for f,x in values:
        if prop.startswith('["'):o[prop[2:-2]]=x
        elif prop=='rotation_euler':setattr(o,prop,angles(x))
        else:setattr(o,prop,x)
        o.keyframe_insert(data_path=prop,frame=local(f))
    return o
def loc(o,*vals):return key(o,'location',vals)
def rotate(o,*vals):return key(o,'rotation_euler',vals)
def scale(o,*vals):return key(o,'scale',[(f,v3(a)) for f,a in vals])
def prop(o,name,val,minimum=None,maximum=None,note=''):
    o[name]=val
    if isinstance(val,(float,int)):
        kws={'description':note or name}
        if minimum is not None:kws['min']=minimum
        if maximum is not None:kws['max']=maximum
        o.id_properties_ui(name).update(**kws)
    return o
def custom(o,name,*vals):
    if name not in o:o[name]=float(vals[0][1])
    return key(o,'["'+name+'"]',[(f,float(x)) for f,x in vals])
def collection(name,parent=None):
    c=bpy.data.collections.new(name);(parent or G.scene.collection).children.link(c);return c
def section(name,parent=None):
    G.collection=collection(name,parent);return G.collection
def create(name,data,pos=(0,0,0),rot=(0,0,0),p=None,c=None):
    o=bpy.data.objects.new(name,data)
    (c or G.collection).objects.link(o)
    if p is not None:o.parent=p
    o.location=pos
    if rot is not None:o.rotation_euler=angles(rot)
    return o
def group(name,pos=(0,0,0),rot=(0,0,0),p=None,c=None,sz=.14):
    o=create(name,None,pos,rot,p,c);o.empty_display_type='PLAIN_AXES';o.empty_display_size=sz;return o
def aim(o,target,up='Y',axis='-Z'):
    o.rotation_euler=(V(target)-o.location).to_track_quat(axis,up).to_euler()
    return o
def rig(label,lo,hi,samples=24,world=.006,seed=63):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.edit.keyframe_new_interpolation_type='BEZIER'
    s=bpy.context.scene;s.name=label
    G.name=label; G.scene=s; G.lo=lo;G.hi=hi;G.mesh={};G.m={};G.fonts={}
    random.seed(seed)
    G.collection=G.ctrl=collection('00    ·    总控与机位   /   RIG')
    G.fx=collection('80    ·    特效锚点   /   FX')
    G.lights=collection('90    ·    灯光   /   LIGHTS')
    s.frame_start=1;s.frame_end=hi-lo+1
    s['source_first']=lo;s['source_last']=hi
    s['timeline_info']='首帧为样片第 %d 帧（从零计）。时长 %d 帧。'%(lo,hi-lo+1)
    for k,x,a,b in [('exposure',0.,-12.,12.),('haze',0.,0.,1.),('grain',1.,0.,4.),('glare',1.,0.,8.),('negative',0.,0.,1.),('shutter_flash',0.,0.,2.),('lift',0.,-1.,1.),('contrast',1.,.1,4.),('vignette',.29,0.,1.)]:
        prop(s,k,x,a,b)
    r=s.render;r.engine='CYCLES';r.resolution_x=3840;r.resolution_y=1734;r.resolution_percentage=100
    r.fps=24;r.fps_base=1.0;r.pixel_aspect_x=r.pixel_aspect_y=1
    r.film_transparent=True;r.use_motion_blur=True;r.motion_blur_shutter=.39
    r.use_persistent_data=True
    r.image_settings.media_type='MULTI_LAYER_IMAGE'
    r.image_settings.file_format='OPEN_EXR_MULTILAYER'
    r.image_settings.color_depth='16';r.image_settings.exr_codec='ZIP'
    r.filepath='//../renders/'+label.split(' ')[0]+'/pass_'
    v=s.view_layers[0];v.name='Film'
    v.use_pass_z=True
    s.view_settings.view_transform='AgX';s.view_settings.exposure=0.
    y=s.cycles;y.samples=samples;y.preview_samples=12;y.use_adaptive_sampling=True
    y.adaptive_threshold=.067;y.adaptive_min_samples=4
    y.max_bounces=4;y.diffuse_bounces=1;y.glossy_bounces=3;y.transmission_bounces=3
    y.transparent_max_bounces=5;y.volume_bounces=0
    y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.denoising_use_gpu=True
    y.sample_clamp_indirect=4.;y.blur_glossy=.66;y.device='GPU';y.seed=630+lo;y.use_animated_seed=False
    w=bpy.data.worlds.new('Black silver');w.use_nodes=True
    n=w.node_tree.nodes.get('Background');n.inputs[0].default_value=rgb(1)
    n.inputs[1].default_value=world;G.world=n.inputs[1]
    s.world=w
    cam=bpy.data.cameras.new('Camera / '+label)
    G.cam=create('CAM  •  '+label,cam)
    cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.clip_start=.025;cam.clip_end=650.
    s.camera=G.cam;cam.passepartout_alpha=1.
    palette()
    return s
def camera(yaw,elev,span,u=.5,v=.5,focus=(0.,0.,0.),roll=0.,dist=0.,frame=None,cam=None,aperture=None):
    """Frame focus at screen fraction u,v. Span specifies width measured at that plane."""
    cam=cam or G.cam;a,b=map(rad,(yaw,elev))
    fwd=V((sin(a)*cos(b),cos(a)*cos(b),-sin(b)))
    q=fwd.to_track_quat('-Z','Y')@Quaternion((0,0,1),rad(roll))
    right=q@V((1,0,0));up=q@V((0,1,0))
    center=V(focus)+right*(.5-u)*span+up*(v-.5)*span*(867./1920.)
    cam.rotation_euler=q.to_euler()
    cam.location=center-fwd*(dist or 58.)
    data=cam.data
    data.type='PERSP' if dist else 'ORTHO'
    if dist:data.lens=36.*dist/span
    else:data.ortho_scale=span
    if aperture is not None:
        data.dof.use_dof=True;data.dof.aperture_fstop=aperture;data.dof.aperture_blades=8
        data.dof.focus_distance=dist or 58.
    if frame is not None:
        for name in ('location','rotation_euler'):cam.keyframe_insert(data_path=name,frame=local(frame))
        data.keyframe_insert(data_path='lens' if dist else 'ortho_scale',frame=local(frame))
        if aperture is not None:data.dof.keyframe_insert(data_path='focus_distance',frame=local(frame))
    G.view=(yaw,elev,span,u,v,V(focus),right,up,fwd)
    return cam
def newcam(name):
    cam=create(name,G.cam.data.copy(),c=G.ctrl)
    return cam
def atframe(f):G.scene.frame_set(round(local(f)))
def mark(f,name,cam=None):
    m=G.scene.timeline_markers.new(name,frame=round(local(f)))
    if cam:m.camera=cam
    return m
def finish(path=None,frame=None):
    s=G.scene
    atframe(frame if frame is not None else G.lo)
    for o in s.objects:o.select_set(False)
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type=='VIEW_3D':
                area=a.spaces.active;area.region_3d.view_perspective='CAMERA';area.region_3d.view_camera_zoom=7
                area.overlay.show_overlays=False
                area.shading.color_type='MATERIAL'
                area.shading.show_cavity=True
                area.shading.cavity_type='WORLD'
    if not path:path=ROOT/'scenes'/(s.name.split(' ')[0]+'.blend')
    path=Path(path);path.parent.mkdir(exist_ok=True,parents=True)
    for f in G.fonts.values():
        if not f.packed_file:
            try:f.pack()
            except Exception:pass
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    print('STAGE',s.name,G.lo,G.hi,'objects',len(s.objects),'meshes',len(bpy.data.meshes),'faces',sum(len(q.polygons) for q in bpy.data.meshes),flush=True)
    return path

def mat(n,v=.11,metal=0.,rough=.4,relief=0.,freq=18.,spec=.5,grain=0):
    if n in G.m:return G.m[n]
    m=bpy.data.materials.new(n);m.use_nodes=True
    m.diffuse_color=rgb(v);m.roughness=rough;m.metallic=metal
    t=m.node_tree;nodes=t.nodes;con=t.links.new
    bs=next(a for a in nodes if a.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=rgb(v)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    bs.inputs['Specular IOR Level'].default_value=spec
    if relief or grain:
        tc=nodes.new('ShaderNodeTexCoord');tc.location=(-1010,160)
        noise=nodes.new('ShaderNodeTexNoise');noise.location=(-805,160)
        noise.inputs['Scale'].default_value=freq;noise.inputs['Detail'].default_value=4.1;noise.inputs['Roughness'].default_value=.72
        con(tc.outputs['Object'],noise.inputs[0])
        ramp=nodes.new('ShaderNodeMapRange');ramp.location=(-560,40)
        ramp.inputs['From Min'].default_value=.23;ramp.inputs['From Max'].default_value=.77
        ramp.inputs['To Min'].default_value=max(.025,rough*.51);ramp.inputs['To Max'].default_value=min(1.,rough*1.67)
        con(noise.outputs['Fac'],ramp.inputs['Value']);con(ramp.outputs[0],bs.inputs['Roughness'])
        if relief:
            bump=nodes.new('ShaderNodeBump');bump.location=(-249,-150)
            bump.inputs['Distance'].default_value=relief/freq
            bump.inputs['Strength'].default_value=.31
            con(noise.outputs[0],bump.inputs['Height']);con(bump.outputs[0],bs.inputs['Normal'])
        if grain:
            col=nodes.new('ShaderNodeValToRGB');col.location=(-476,360)
            col.color_ramp.elements[0].position=.26;col.color_ramp.elements[1].position=.74
            col.color_ramp.elements[0].color=rgb(max(.0001,v*(1.-grain)))
            col.color_ramp.elements[1].color=rgb(v*(1.+grain))
            con(noise.outputs[0],col.inputs[0]);con(col.outputs[0],bs.inputs['Base Color'])
    G.m[n]=m;return m
def bsdf(m):return next(a for a in material(m).node_tree.nodes if a.type=='BSDF_PRINCIPLED')
def material(m):return G.m[m] if isinstance(m,str) else m
def emit(name,power=1.,base=.5,rough=.23,metal=.05):
    m=mat(name,base,metal,rough)
    b=bsdf(m);b.inputs['Emission Color'].default_value=rgb(1.)
    b.inputs['Emission Strength'].default_value=power
    return m
def power(m,*values):
    if isinstance(m,bpy.types.Object):
        return key(m.data,'energy',values)
    return key(bsdf(m).inputs['Emission Strength'],'default_value',values)
def palette():
    mat('Cast iron',.072,.81,.335,.077,26,grain=.46)
    mat('Black paint',.036,.64,.295,.023,28,grain=.38)
    mat('Steel',.248,.94,.251,.017,43,grain=.23)
    mat('Alloy',.173,.91,.295,.051,36,grain=.41)
    mat('Chrome',.49,.978,.172,.006,18)
    mat('Aluminium',.4,.794,.313,.018,25)
    mat('Rubber',.012,.09,.53,.023,40)
    mat('Wire',.02,.31,.315)
    mat('Dark glass',.008,.38,.122)
    mat('Pitch',.001,.02,.94,0.,1,.04)
    mat('Ink',.008,.08,.64,.04,24)
    mat('Paper',.46,.009,.72,.084,36,grain=.44)
    mat('Plaster',.14,.22,.61,.22,6,grain=.65)
    mat('Concrete',.075,.19,.62,.21,9,grain=.71)
    mat('Damp',.058,.32,.326,.204,12.,grain=.76)
    mat('Puddle',.019,.57,.109,.024,8.,grain=.38)
    mat('Casing',.047,.79,.211,.046,19.,grain=.45)
    mat('Bone',.31,.41,.39,.088,21.,grain=.57)
    mat('Enamel',.53,.28,.267,.014,36.)
    emit('White',2.45)
    emit('Dull',.46,.25)
    emit('Tube',7.,.51)
    emit('Arc',15.,.41)

# Shared topology, independent object transforms. Make Single User separates copies in Blender.
IRON='Cast iron';BLACK='Black paint';STEEL='Steel';CHROME='Chrome';DARK='Pitch';CABLE='Wire'
GLASS='Dark glass';RUBBER='Rubber';WHITE='White';ALLOY='Alloy';ALU='Aluminium'
def meshdata(name,vertices,faces,m,smooth=False,bevel=0.,segs=2):
    geom=bpy.data.meshes.new(name+'  /  mesh')
    geom.from_pydata(vertices,[],faces)
    geom.update()
    if bevel:
        bm=bmesh.new();bm.from_mesh(geom)
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=segs,affect='EDGES',profile=.5,clamp_overlap=True)
        bm.to_mesh(geom);bm.free()
    if smooth:
        for f in geom.polygons:
            f.use_smooth=smooth is True or (smooth=='sides' and len(f.vertices)<=4)
    if m:geom.materials.append(material(m))
    return geom
def mesh(name,vertices,faces,m=IRON,p=None,pos=(0,0,0),rot=(0,0,0),smooth=False,bevel=0.):
    return create(name,meshdata(name,vertices,faces,m,smooth,bevel),pos,rot,p)
def box(n,pos,size,m=IRON,b=0.,p=None,rot=(0,0,0),seg=2):
    x,y,z=[.5*t for t in v3(size)];b=min(b,min(x,y,z)*.92)
    k=('box',x,y,z,m,b,seg)
    if k not in G.mesh:
        pts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        G.mesh[k]=meshdata(n,pts,faces,m,False,b,seg)
    return create(n,G.mesh[k],pos,rot,p)
def plane(n,pos,w,h,m,p=None,rot=(0,0,0)):
    k=('sheet',w,h,m)
    if k not in G.mesh:
        x,y=w*.5,h*.5
        G.mesh[k]=meshdata(n,[(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0)],[(0,1,2,3)],m)
    return create(n,G.mesh[k],pos,rot,p)
def lathe(n,pos,profile,m=IRON,N=32,p=None,rot=(0,0,0),seal=True,smooth=True):
    k=('lathe',tuple(map(tuple,profile)),m,N,seal,smooth)
    if k not in G.mesh:
        pts=[];faces=[]
        ring=[(cos(TAU*j/N),sin(TAU*j/N)) for j in range(N)]
        for h,(r,z) in enumerate(profile):
            idx=h*N
            pts.extend((max(r,.00001)*a,max(r,.00001)*b,z) for a,b in ring)
            if h:
                for i in range(N):
                    j=(i+1)%N
                    faces.append((idx-N+i,idx-N+j,idx+j,idx+i))
        if seal:
            faces.append(tuple(range(N-1,-1,-1)))
            faces.append(tuple(idx+i for i in range(N)))
        d=meshdata(n,pts,faces,m,smooth and N>=10)
        if seal:d.polygons[-1].use_smooth=d.polygons[-2].use_smooth=False
        G.mesh[k]=d
    return create(n,G.mesh[k],pos,rot,p)
def cyl(n,pos,r,h,m=IRON,N=24,p=None,rot=(0,0,0),b=0.):
    z=h*.5;b=min(b,.4*r,.7*z)
    v=[(r,-z),(r,z)] if not b else [(r-b,-z),(r-b*.21,-z+b*.26),(r,-z+b),(r,z-b),(r-b*.21,z-b*.26),(r-b,z)]
    return lathe(n,pos,v,m,N,p,rot)
def rod(n,a,b,r,m=IRON,N=12,p=None,bevel=0.):
    v=V(b)-V(a);d=v.length
    o=cyl(n,(V(b)+V(a))*.5,r,round(max(d,.0001),6),m,N,p,b=bevel)
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    return o
def beam(n,a,b,w,d=None,m=IRON,r=.0,p=None,twist=0.):
    delta=V(b)-V(a)
    o=box(n,(V(a)+V(b))*.5,(w,d if d else w,round(delta.length,6)),m,r,p)
    o.rotation_euler=(delta.to_track_quat('Z','Y')@Quaternion((0,0,1),rad(twist))).to_euler()
    return o
def ball(n,pos,r,m=IRON,N=32,p=None,rot=(0,0,0)):
    a,b,c=v3(r);cnt=max(6,round(N*.5))
    v=[(a*sin(pi*i/cnt),-a*cos(pi*i/cnt)) for i in range(cnt+1)]
    o=lathe(n,pos,v,m,N,p,rot,False)
    o.scale=(1.,b/a,c/a)
    return o
def torus(n,pos,r,t,m=IRON,N=40,p=None,rot=(0,0,0),s=10):
    v=[(r+t*cos(TAU*i/s),t*sin(TAU*i/s)) for i in range(s+1)]
    return lathe(n,pos,v,m,N,p,rot,False)
def curve(n,points,r=.01,m=CABLE,p=None,cyclic=False,res=2,soft=False):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=3
    cu.bevel_depth=r;cu.bevel_resolution=res;cu.use_fill_caps=not cyclic
    sp=cu.splines.new('NURBS' if soft else 'POLY')
    sp.points.add(len(points)-1)
    for a,xyz in zip(sp.points,points):a.co=(*xyz,1.)
    if soft:
        sp.order_u=min(len(points),4);sp.use_endpoint_u=not cyclic
    sp.use_cyclic_u=cyclic
    cu.materials.append(material(m))
    return create(n,cu,p=p)
def sag(a,b,dip=.45,off=0.,N=24):
    a,b=V(a),V(b);dr=b-a;v=V((-dr.y,dr.x,0)).normalized()
    points=[]
    for j in range(N+1):
        t=j/N
        points.append(a+dr*t+4*t*(1.-t)*(v*off+V((0,0,-dip))))
    return points
def cord(n,a,b,dip=.45,r=.012,m=CABLE,p=None,off=0.,N=24):
    return curve(n,sag(a,b,dip,off,N),r,m,p,False,1)
def cablekeys(n,sets,r=.012,m=CABLE,p=None,N=20):
    o=curve(n,sag(*sets[0][1:],N=N),r,m,p,False,1)
    for frame,*a in sets:
        for cp,pt in zip(o.data.splines[0].points,sag(*a,N=N)):
            cp.co=(*pt,1.);cp.keyframe_insert(data_path='co',frame=local(frame))
    return o
def plate(n,xz,d,m=IRON,p=None,pos=(0,0,0),rot=(0,0,0),b=0.):
    # Extrude an arbitrary X,Z outline toward the front.
    area=sum(xz[i-1][0]*z-xz[i-1][1]*x for i,(x,z) in enumerate(xz))
    if area<0:xz=list(reversed(xz))
    k=len(xz);pts=[(x,y,z) for y in (-.5*d,.5*d) for x,z in xz]
    fs=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]
    fs+=[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]
    return mesh(n,pts,fs,m,p,pos,rot,False,b)
def rounded(w,h,r,steps=5):
    r=min(w*.5,h*.5,r);pts=[]
    for j,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for k in range(steps+1):
            ang=(j+k/steps)*pi/2
            pts.append(((w*.5-r)*a+r*cos(ang),(h*.5-r)*b+r*sin(ang)))
    return pts
def rim(n,pos,w,h,r,thick,m=IRON,p=None,rot=(0,0,0),N=6):
    o=curve(n,[(x,0,z) for x,z in rounded(w,h,r,N)],thick,m,p,True,2)
    o.location=pos;o.rotation_euler=angles(rot);return o
def fontfile(font):
    if font in G.fonts:return G.fonts[font]
    path=ROOT/'assets'/'fonts'/(font+'.otf') if font.startswith(('Montserrat-','Fira')) else Path(font)
    if not path.is_file():path=ROOT/'assets'/'fonts'/path.name
    f=bpy.data.fonts.load(str(path),check_existing=True) if path.exists() else bpy.data.fonts[0]
    G.fonts[font]=f;return f
def type3(n,txt,pos,h,m='Paper',font='FiraSans-Heavy',p=None,rot=(90,0,0),stretch=1.,depth=.001,tracking=1.,align='CENTER',lead=1.):
    cu=bpy.data.curves.new(n,'FONT');cu.body=txt;cu.font=fontfile(font);cu.size=h
    cu.align_x=align;cu.align_y='CENTER';cu.space_character=tracking;cu.space_line=lead
    cu.extrude=depth;cu.resolution_u=4;cu.fill_mode='BOTH'
    cu.materials.append(material(m))
    o=create(n,cu,pos,rot,p);o.scale=(stretch,1.,1.)
    return o
def light(n,kind,pos,energy,sz,target=None,sz2=None,p=None,angle=51,blend=.32):
    data=bpy.data.lights.new(n,kind)
    data.energy=energy
    if kind=='AREA':
        data.shape='RECTANGLE' if sz2 else 'DISK'
        data.size=sz
        if sz2:data.size_y=sz2
    else:data.shadow_soft_size=sz
    if kind=='SPOT':data.spot_size=rad(angle);data.spot_blend=blend
    o=create(n,data,pos,p=p,c=G.lights)
    if target is not None:aim(o,target)
    return o
def area(n,pos,target,w,sz,sy=None,p=None):
    return light(n,'AREA',pos,w,sz,target,sy,p)
def spot(n,pos,target,w=100,angle=40,r=.1,blend=.5,p=None):
    return light(n,'SPOT',pos,w,r,target,None,p,angle,blend)
def point(n,pos,w=100,r=.1,p=None):return light(n,'POINT',pos,w,r,p=p)
def tracking(o,targets):
    for f,(co,tar) in targets:
        o.location=co;aim(o,tar)
        for k in ('location','rotation_euler'):o.keyframe_insert(data_path=k,frame=local(f))
    return o
def fx(n,kind,pos=(0,0,0),p=None,**kwargs):
    if not isinstance(kind,str) or not kind:
        raise ValueError(f'{n} requires an effect name, got {kind!r}')
    o=group(n,pos,p=p,c=G.fx,sz=.084)
    o.empty_display_type='CIRCLE'
    o['fx_type']=kind
    for k,val in kwargs.items():
        if isinstance(val,list):
            custom(o,k,*val)
        else:prop(o,k,val)
    if 'amount' not in o:prop(o,'amount',1.,0.,15.)
    return o
def board(n,kind,u,v,**kwargs):
    return fx(n,kind,(u,v,0),screen_space=1,**kwargs)

def in_view(u,v,distance=None,cam=None):
    """Position a real object along a ray in the current Blender camera's frame.
    Works for framing drifting objects at different focus distances."""
    cb=cam or G.cam
    right,up,fwd=G.view[-3:]
    if cb.data.type=='ORTHO':w=cb.data.ortho_scale;d=58. if distance is None else distance
    else:
        if distance is None:distance=(G.view[5]-cb.location).dot(fwd)
        w=cb.data.sensor_width*distance/cb.data.lens;d=distance
    return cb.location+d*fwd+(u-.5)*w*right+(.5-v)*w*(867./1920.)*up
