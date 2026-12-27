"""Astra 6.3  /  MPD NYC  /  Opening set
Blender 5.1 • build with --background --factory-startup --python stage.py -- <scratch folder>
All dimensions are scene units. No textures, plugins or downloaded objects are used.
"""
import bpy, math, os, sys, random
from math import pi, sin, cos, radians, exp, sqrt
from mathutils import Vector, Euler
from pathlib import Path
B=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
TMP=Path(args[0]) if args else B/'renders'
TMP.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='Astra 6.3   /   01   ·   Bell array'
s.frame_start=1; s.frame_end=96
r=s.render
r.engine='CYCLES'
r.fps=24
r.resolution_x=3840; r.resolution_y=1734; r.resolution_percentage=100
r.film_transparent=True
r.use_motion_blur=True
r.motion_blur_shutter=.39
r.use_persistent_data=True
r.image_settings.file_format='OPEN_EXR'
r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='16'
r.image_settings.exr_codec='ZIP'
r.filepath='//renders/Bell_'
s.view_settings.view_transform='AgX'
s.view_settings.exposure=-.35
s.cycles.samples=48
s.cycles.preview_samples=12
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.045
s.cycles.adaptive_min_samples=6
s.cycles.max_bounces=4; s.cycles.glossy_bounces=3; s.cycles.diffuse_bounces=1
s.cycles.use_denoising=True
s.cycles.denoising_use_gpu=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.sample_clamp_indirect=3.5
s.cycles.blur_glossy=.8
s.cycles.seed=630
s.cycles.use_animated_seed=False
p=bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type='OPTIX'; p.get_devices()
    for d in p.devices: d.use=(d.type=='OPTIX')
    s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
except: s.cycles.device='CPU'
world=bpy.data.worlds.new('Black stage  ·  cold fill')
world.use_nodes=True
nd=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
nd.inputs['Color'].default_value=(.7,.74,.75,1)
nd.inputs['Strength'].default_value=.011
s.world=world
def new_collection(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
controls=new_collection('01     /     Dolly & controls')
lights=new_collection('02     /     Travelling light rig')
racks=new_collection('03     /     Split spindles')
belts=new_collection('04     /     Bell housings')
sets=new_collection('05     /     Echo rack')
def obj(name,data,c):
    o=bpy.data.objects.new(name,data); c.objects.link(o); return o
def ctrl(name,c=controls,parent=None):
    a=obj(name,None,c);a.empty_display_type='PLAIN_AXES';a.empty_display_size=.35
    if parent is not None:a.parent=parent
    return a
def key(o,path,table):
    for f,v in table:
        setattr(o,path,v);o.keyframe_insert(data_path=path,frame=f)
def keyloc(o,table): key(o,'location',table)
def material(name,color,metal,rough,texture=0,scale=13):
    m=bpy.data.materials.new(name);m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(color,color,color,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if texture:
        t=m.node_tree; nt=t.nodes; link=t.links.new
        tc=nt.new('ShaderNodeTexCoord');tc.location=(-860,130)
        noi=nt.new('ShaderNodeTexNoise');noi.location=(-625,120)
        noi.inputs['Scale'].default_value=scale
        noi.inputs['Roughness'].default_value=.68;noi.inputs['Detail'].default_value=4
        link(tc.outputs['Object'],noi.inputs['Vector'])
        b=nt.new('ShaderNodeBump');b.location=(-335,-145)
        b.inputs['Distance'].default_value=texture/scale;b.inputs['Strength'].default_value=.28
        link(noi.outputs['Fac'],b.inputs['Height']);link(b.outputs['Normal'],bs.inputs['Normal'])
        ma=nt.new('ShaderNodeMapRange');ma.location=(-350,170)
        ma.inputs['To Min'].default_value=rough*.62;ma.inputs['To Max'].default_value=rough*1.38
        link(noi.outputs['Fac'],ma.inputs['Value']);link(ma.outputs['Result'],bs.inputs['Roughness'])
    m.diffuse_color=(color,color,color,1);m.roughness=rough;m.metallic=metal;return m
satin=material('01  /  Cast graphite',.072,.88,.325,.055,19)
ebony=material('02  /  Black lacquer',.024,.71,.30,.021,11)
steel=material('03  /  Turned steel',.295,.99,.245,.012,24)
edge=material('04  /  Tarnished chrome',.36,.975,.19,.015,28)
belt=material('05  /  Machined iron',.139,.93,.29,.043,27)
rubber=material('06  /  Cable rubber',.012,.15,.53)
skin=material('07  /  Black enamel',.04,.78,.30,.043,37)
rib=material('08  /  Satin black',.03,.885,.225,.017,9)
# Mesh construction. Keep the parts of one assembly together, with independent material slots.
class Build:
    def __init__(self):self.v=[];self.f=[];self.idx=[];self.mats=[];self.sm=[]
    def face(self,seq,mat,smooth=True):
        self.f.append(seq);self.sm.append(smooth)
        if mat not in self.mats:self.mats.append(mat)
        self.idx.append(self.mats.index(mat))
    def turn(self,start,end,profile,mat,n=48,seal=True,angle=0):
        a=Vector(start);v=Vector(end)-a;w=v.normalized()
        u=w.orthogonal().normalized();z=w.cross(u).normalized()
        ring=[cos(2*pi*i/n+angle)*u+sin(2*pi*i/n+angle)*z for i in range(n)]
        prev=None
        for k,(t,radius) in enumerate(profile):
            x=a+t*v
            ii=len(self.v)
            self.v.extend([x+radius*d for d in ring])
            if prev is not None:
                for i in range(n):
                    j=(i+1)%n
                    self.face((prev+i,prev+j,ii+j,ii+i),mat,n>=12)
            elif seal:self.face(tuple(ii+i for i in reversed(range(n))),mat,False)
            prev=ii
        if seal:self.face(tuple(ii+i for i in range(n)),mat,False)
    def rod(self,a,b,radius,mat,n=16,bevel=0):
        if bevel:
            d=min(.26,bevel/(Vector(b)-Vector(a)).length)
            e=min(radius*.3,bevel)
            seq=[(0,radius-e),(.34*d,radius-e*.26),(d,radius),(1-d,radius),(1-.34*d,radius-e*.26),(1,radius-e)]
        else:seq=[(0,radius),(1,radius)]
        self.turn(a,b,seq,mat,n)
    def path(self,pts,radius,mat,n=8,loop=False):
        offset=len(self.v);points=[Vector(p) for p in pts];total=len(points)
        normal=None
        for k,p in enumerate(points):
            tang=(points[(k+1)%total if loop else min(k+1,total-1)]-points[(k-1)%total if loop else max(k-1,0)]).normalized()
            normal=tang.orthogonal().normalized() if normal is None else (normal-tang.dot(normal)*tang).normalized()
            v=tang.cross(normal)
            self.v.extend([p+radius*(cos(2*pi*i/n)*normal+sin(2*pi*i/n)*v) for i in range(n)])
        for k in range(total if loop else total-1):
            a=offset+k*n;b=offset+((k+1)%total)*n
            for i in range(n):
                j=(i+1)%n;self.face((a+i,a+j,b+j,b+i),mat,n>=7)
    def ring(self,r,z,t,mat,n=192):
        self.path([(r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for i in range(n)],t,mat,9,True)
    def finish(self,name,coll,parent):
        m=bpy.data.meshes.new(name);m.from_pydata(self.v,[],self.f);m.update()
        for mat in self.mats:m.materials.append(mat)
        m.polygons.foreach_set('material_index',self.idx);m.polygons.foreach_set('use_smooth',self.sm)
        a=obj(name,m,coll);a.parent=parent;return a
# Quarter assembly instanced with independent movement on its two axes.
stage=ctrl('MASTER   |   Switchyard')
spindle=Build()
A=spindle
def shaft(x,z=0,y=0):return (x,y+.045*x,z-.026*x)
A.turn(shaft(0),shaft(4.63),[(0,.39),(.01,.414),(.032,.41),(.05,.381),(.092,.303),(.12,.296),(.135,.302),(.16,.305),(.18,.303),(.88,.358),(.885,.40),(.891,.403),(.952,.406),(1,.34)],satin,64)
for x,wide,rr,material_ in [(0,.063,.585,belt),(.067,.021,.54,ebony),(.09,.045,.468,steel),(.41,.045,.335,rib),(.501,.013,.325,edge),(.562,.062,.336,belt),(.643,.025,.32,steel),(3.72,.051,.372,rib),(3.84,.083,.427,belt),(4.1,.315,.45,ebony),(4.43,.158,.394,steel)]:
    A.rod(shaft(x),shaft(x+wide),rr,material_,56,min(wide*.2,.018))
for k in range(12):
    a=k*2*pi/12
    A.rod((.045,.503*cos(a),.503*sin(a)),(.11,.503*cos(a),.503*sin(a)),.036,belt,6)
A.rod((3.92,-.47,-.09),(3.95,.79,-.09),.25,rib,36,.027)
A.rod((4.01,-1.05,-.13),(4.02,.05,-.13),.122,ebony,24,.015)
A.rod((4.19,.27,.087),(5.48,1.6,.08),.148,belt,36,.018)
A.rod((4.045,-.883,-.085),(5.824,.357,-.042),.026,steel,18)
A.rod((4.02,-.95,-.075),(4.02,.1,-.075),.152,ebony,32,.02)
A.rod((4.068,-.893,-.07),(5.86,.281,.05),.044,steel,18)
A.rod((4.48,-.825,-.04),(5.56,.02,.093),.021,edge,12)
A.rod((4.823,-.241,-.10),(6.224,.887,-.046),.017,belt,16)
A.rod((4.15,-.915,-.12),(4.08,-.667,-.08),.185,belt,28,.02)
A.rod((3.88,-.89,-.14),(4.23,-.89,.21),.138,steel,9,.022)
A.rod((4.13,.59,.12),(4.17,1.43,.11),.095,ebony,19)
A.rod((4.28,.05,.12),(5.42,.91,.12),.226,rib,36,.028)
A.rod((4.82,.45,.12),(4.89,.505,.12),.256,belt,36,.011)
A.rod((4.99,.58,.12),(5.09,.66,.12),.26,ebony,36,.022)
A.rod((4.49,.32,.13),(5.08,1.13,.12),.037,edge,15)
A.rod((1.00,.365,-.05),(3.03,1.046,-.06),.026,steel,18)
A.rod((4.94,1.021,.03),(2.58,.998,.03),.032,steel,16)
A.rod((4.96,.595,.03),(2.528,1.001,.03),.028,belt,16)
A.rod((3.996,.6,.03),(3.05,1.00,.03),.018,belt,12)
A.rod((2.49,1.008,.03),(2.53,.958,-.02),.075,belt,8)
A.rod((1.99,.377,-.07),(1.055,1.299,-.07),.033,belt,13)
A.rod((1.99,.377,-.03),(1.056,1.302,-.03),.016,edge,10)
A.rod((1.18,1.19,-.037),(.978,1.385,-.037),.064,steel,25,.012)
for z in (-.41,.02):
    A.path([(1.34+3.635*t, .43+.51*t-.192*sin(pi*t), z-.068*sin(2*pi*t)) for t in [i/26 for i in range(27)]],.012,belt,8)
A.rod((2.44,.283,-.01),(2.66,1.012,-.03),.058,satin,12)
A.rod((2.86,.34,-.14),(3.16,1.03,-.14),.026,belt,12)
A.rod((2.47,.404,-.135),(3.13,1.03,-.135),.022,rib,12)
# Edge of each dish: a shallow stamped shell, rolled beads, service cage and braided looms.
bell=Build()
a=bell
profile=[(-.64,4.055),(-.623,4.143),(-.601,4.155),(-.562,4.17),(-.517,4.155),(-.392,4.12),(-.349,4.114),(-.31,4.1)]
for k in range(61):
    u=k/60
    profile.append((-.28+2.2*(sin(u*pi/2)**1.01),4.09*cos(.96*pi*.5*u)))
a.turn((0,0,0),(0,0,1),profile,skin,224)
for rr,z,t,m in [(4.077,-.21,.012,belt),(4.099,-.32,.012,ebony),(4.162,-.60,.031,satin)]:
    a.ring(rr,z,t,m)
def cyl(r,a,z):return (r*cos(a),r*sin(a),z)
for k in range(16):
    t0=2*pi*k/16+.017
    a.path([cyl(4.098*cos(.99*.5*pi*q/60),t0,-.276+2.204*sin(.5*pi*q/60)) for q in range(36)],.011,rib)
# The two perpendicular drive trains are animated independently.
template=None;shell=None
for sx,lr in [(-1,'W'),(1,'E')]:
    ram=ctrl('Axial drive   /   '+lr,controls,stage)
    keyloc(ram,[(1,(sx*.84,0,0)),(6,(sx*.819,0,0)),(10,(sx*.27,0,0)),(13,(sx*.13,0,0)),(16,(sx*.007,0,0)),(17,(sx*.044,0,0)),(21,(sx*.018,0,0)),(76,(sx*.018,0,0)),(79,(sx*.113,0,0)),(86,(sx*.89,0,0)),(96,(sx*1.17,0,0))])
    for sy,ud in [(1,'N'),(-1,'S')]:
        name=ud+lr
        slider=ctrl('Radial strut   /   '+name,controls,ram)
        keyloc(slider,[(1,(0,sy*.76,0)),(7,(0,sy*.88,0)),(13,(0,sy*1.035,0)),(17,(0,sy*1.09,0)),(27,(0,sy*.99,0)),(50,(0,sy*.927,0)),(74,(0,sy*.86,0)),(85,(0,sy*1.37,0)),(96,(0,sy*1.81,0))])
        if template is None:
            part=A.finish('Bell crank   /   '+name,racks,slider);template=part.data
        else: part=obj('Bell crank   /   '+name,template,racks);part.parent=slider
        part.scale=(sx,sy,1)
        sh=ctrl('Flywheel   /   '+name,controls,ram)
        keyloc(sh,[(1,(sx*8.14,sy*4.49,.05)),(15,(sx*8.36,sy*4.71,.0)),(33,(sx*8.451,sy*4.817,-.1)),(74,(sx*8.209,sy*4.643,-.17)),(89,(sx*8.53,sy*5.38,.16)),(96,(sx*8.83,sy*5.95,.21))])
        if shell is None:
            dome=bell.finish('Reflector   /   '+name,belts,sh);shell=dome.data
        else: dome=obj('Reflector   /   '+name,shell,belts);dome.parent=sh
        key(dome,'rotation_euler',[(f,(-sy*.09+dy,sx*.075+dx,sx*sy*phi)) for f,phi,dx,dy in [(1,-.38,-.06,.08),(17,.04,.0,.01),(62,.11,.008,0),(76,.14,.0,0),(96,.52,.06,.11)]])
        # Additional horizontal layers pass through the focal plane on the opening move.
        for n in range(1,6):
            aux=obj('Echo %02d   /   '%n+name,template,sets);aux.parent=ram;aux.scale=(sx,sy,1)
            keyloc(aux,[(1,(0,sy*(.82+1.54*n),-.12*n)),(6,(0,sy*(.88+1.54*n),-.22*n)),(12+n,(0,sy*(1.1+1.9*n),-.8*n)),(17+n,(0,sy*(3.3+2.4*n),-.9*n)),(24+n,(0,sy*(6.9+2.2*n),-.72*n))])
# Dolly, focus pull and three animated strip lights. No external bitmaps.
camera=obj('Camera   |   45 mm',bpy.data.cameras.new('Cooke 45'),controls)
s.camera=camera;camera.data.lens=45;camera.data.sensor_width=36
camera.data.sensor_fit='HORIZONTAL';camera.data.dof.use_dof=True
focus=ctrl('Focus  |  Axis')
focus.empty_display_size=.13
keyloc(focus,[(1,(0,-.54,.70)),(12,(0,.5,.28)),(26,(0,.32,.15)),(78,(0,0,.12)),(96,(0,0,2.15))])
camera.data.dof.focus_object=focus
camera.data.dof.aperture_blades=8
key(camera.data.dof,'aperture_fstop',[(1,.065),(8,.1),(18,.265),(34,.45),(72,.45),(90,.067)])
camera.rotation_mode='QUATERNION'
def orient(o,point,roll=0):
    v=Vector(point)-o.location
    from mathutils import Matrix
    fwd=v.normalized(); right=fwd.cross(Vector((0,1,0))).normalized(); up=right.cross(fwd)
    q=Matrix((right,up,-fwd)).transposed().to_quaternion()@Euler((0,0,roll)).to_quaternion()
    if q.dot(o.rotation_quaternion)<0:q.negate()
    o.rotation_quaternion=q
for f,pos,look,roll in [
    (1,(-1.42,-5.85,12.3),(-.18,-.455,.12),-.038),(5,(-1.04,-3.65,14.2),(-.08,-.23,.0),-.023),
    (11,(.425,-1.53,17.2),(.125,.155,.0),.021),(16,(.27,-.32,21.16),(.155,-.175,.0),.005),
    (21,(.235,.22,23.35),(.135,-.221,.0),-.004),(31,(.18,.128,23.93),(.115,-.178,.0),-.003),
    (63,(-.12,-.22,24.37),(.085,-.123,.0),.002),(76,(-.185,-.21,24.46),(.068,-.13,.0),.0028),
    (83,(-.554,-.683,25.04),(-.053,-.08,0),-.016),(88,(-1.015,-1.68,26.05),(-.252,.1,.0),-.025),(96,(-1.245,-2.085,26.97),(-.255,.15,0),-.025)]:
    camera.location=pos;orient(camera,look,roll)
    camera.keyframe_insert(data_path='location',frame=f);camera.keyframe_insert(data_path='rotation_quaternion',frame=f)
def panel(name,size,sizey,cues,spread=148):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='RECTANGLE';data.size=size;data.size_y=sizey;data.spread=radians(spread)
    o=obj(name,data,lights);o.rotation_mode='QUATERNION'
    for f,power,p0,p1,roll in cues:
        o.location=p0;orient(o,p1,radians(roll));data.energy=power
        o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_quaternion',frame=f);data.keyframe_insert(data_path='energy',frame=f)
    return o
panel('01   /   Counter light',6.5,1.15,[
(1,450,(-3.,-5.,-5.),(0,0,0),-10),(6,710,(-1.5,2.,-5.),(0,.13,0),-13),
(12,720,(1.2,4.,-6.3),(-.15,.2,0),-5),(20,240,(4.5,4.3,-5.8),(1.,-.72,0),22),
(50,215,(5.24,4.,-5.5),(2,-.5,0),25),(75,270,(5.4,4.3,-5.6),(2,.2,0),24),(84,65,(7,2,-4),(0,0,0),28),(90,0,(10,2,-4),(0,0,0),34)])
panel('02   /   Rim strip',5.5,.58,[
(1,95,(2.5,4.9,3.),(1,0,0),40),(7,165,(-3.5,3.5,2.8),(-2,0,0),14),(15,340,(-6.0,2.7,2.7),(-3,.6,0),-82),
(23,118,(-8.5,2.1,6.7),(-2,1,0),-31),(52,85,(-8.4,1.9,7.7),(-1,1,0),-28),(76,72,(-8.4,1.6,7.9),(-2,1,0),-21),
(81,350,(-8.64,1.58,6.68),(-3,1,0),-3),(85,0,(-2.1,2,4.8),(0,0,0),28)])
panel('03   /   Moving softbox',7.2,5.2,[
(1,20,(-12,7,5),(-9,4,1),-22),(9,220,(-12,5.2,5.2),(-9,3.3,1),-12),
(12,2500,(-11.1,2.5,5.15),(-9,1.9,1),-4),(16,2660,(-10.7,-.7,5.35),(-9,-1.3,1),3),
(25,1120,(-10.15,-4.57,5.65),(-9,-3.87,1),-16),(43,1290,(-10.1,-4.15,5.47),(-8.9,-3.82,1),-20),
(68,1020,(-10.24,-4.05,5.80),(-8.6,-3.49,1),-22),(76,750,(-10.27,-4.92,5.35),(-8.76,-4.09,1),-15),(85,0,(-12.72,-7.95,3.75),(-9.,-5.39,1),-11)],94)
panel('04   /   High edge',4.9,.52,[
(1,45,(9.0,-2.,4.65),(4.,-1,0),60),(8,225,(8.,-.73,4.2),(5.,-.2,0),72),
(16,133,(7.,3.,3.6),(4.,1,0),69),(29,163,(4.1,5.26,3.1),(4,2.55,.1),-36),
(75,168,(3.64,5.15,3.2),(4.32,2.48,.1),-41),(83,489,(2.12,1.07,2.38),(3.65,.93,.1),-25),(87,0,(1.3,.74,2.7),(2.36,.66,.1),-36)])
panel('05   /   Left return',3.,2.6,[
(1,425,(-4.5,-3.5,-4.),(-2.,1.,0),90),(16,715,(-4.,-.65,-3.25),(-3.,-2.,0),15),
(30,375,(-5.6,-3.4,-3.74),(-3.,-1.,0),-20),(70,285,(-5.48,-3.71,-3.74),(-3.,-1.1,0),-25),(85,0,(-7.7,-2.92,-2.3),(-4.,-.79,0),-49)])
sys.path.insert(0,str(B));sys.dont_write_bytecode=True
import press
press.install(globals())
import cradle
cradle.install(globals())
for f,tag in [(1,'Preroll'),(6,'Scan'),(16,'Contact'),(25,'Lock'),(74,'Release'),(84,'Throw'),(93,'Lamp cue')]:
    s.timeline_markers.new(tag,frame=f)
s.frame_set(16)
bpy.context.preferences.filepaths.save_version=0
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(B/'01_Bell_Array.blend'),compress=True)
print('STAGE READY',len(s.objects),sum(len(m.polygons) for m in bpy.data.meshes),'faces',s.cycles.device)
