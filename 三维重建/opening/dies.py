"""Build an independent, editable printing scene from the 16 paths.
Use Blender 5.1 in background mode. Coordinates in glyphs.json are in
1920 x 1080 design units. One design pixel is 0.01 Blender units.
"""
from pathlib import Path
import bpy, bmesh, math, json, sys
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from math import pi,sin,cos
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
from die_timing import times,motion
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='00 B   /   独立铸字台   ·   Letterpress'
scene.frame_start=1;scene.frame_end=96
scene.render.fps=24
scene.render.resolution_x=3840;scene.render.resolution_y=1734
scene.render.resolution_percentage=100
scene.render.engine='CYCLES';scene.render.film_transparent=True
scene.render.image_settings.file_format='OPEN_EXR'
scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='16'
scene.render.image_settings.exr_codec='ZIP'
scene.render.filepath='//renders/relief/Die_'
scene.render.use_motion_blur=False
scene.render.use_persistent_data=True
cy=scene.cycles
cy.use_adaptive_sampling=True;cy.adaptive_min_samples=12;cy.adaptive_threshold=.028
cy.samples=48;cy.preview_samples=16;cy.max_bounces=3
cy.glossy_bounces=2;cy.diffuse_bounces=1;cy.sample_clamp_indirect=3.2
cy.use_denoising=False;cy.seed=1903
scene.view_settings.view_transform='AgX'
scene.render.filter_size=1.147
scene.world=bpy.data.worlds.new('Enclosure');scene.world.color=(.008,.008,.008)

def group(label):
    q=bpy.data.collections.new(label);scene.collection.children.link(q);return q
tools=group('10   /   相机与条形灯')
sets=[group('2%d   /   %s'% (i+1,word)) for i,word in enumerate(['本视频由','Astra6.3','临摹生成'])]
def obj(name,col,data=None,p=None,pos=(0.,0.,0.)):
    o=bpy.data.objects.new(name,data);col.objects.link(o)
    if p:o.parent=p
    o.location=pos
    if not data:o.empty_display_type='PLAIN_AXES';o.empty_display_size=.099
    return o
def attach(o,attr,t,x):
    if attr.startswith('["'):o[attr[2:-2]]=x
    else:setattr(o,attr,x)
    o.keyframe_insert(data_path=attr,frame=t)
def material(n,value,metal,rough,energy=.0,coat=.0):
    m=bpy.data.materials.new(n);m.use_nodes=True
    m.diffuse_color=(value,value,value,1.)
    m.metallic=metal;m.roughness=rough
    b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
    for key,val in [('Base Color',m.diffuse_color),('Roughness',rough),('Metallic',metal),
        ('Coat Weight',coat),('Coat Roughness',.143),('Emission Color',(1.,1.,1.,1.)),('Emission Strength',energy)]:
        b.inputs[key].default_value=val
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    if metal>.0:
        T=m.node_tree
        tc=T.nodes.new('ShaderNodeTexCoord');tc.location=(-987,-51)
        tex=T.nodes.new('ShaderNodeTexNoise');tex.location=(-751,-51)
        tex.inputs['Scale'].default_value=211.;tex.inputs['Detail'].default_value=3.4
        T.links.new(tc.outputs['Object'],tex.inputs[0])
        rg=T.nodes.new('ShaderNodeMapRange');rg.location=(-488,-68)
        rg.inputs['From Min'].default_value=.266;rg.inputs['From Max'].default_value=.753
        rg.inputs['To Min'].default_value=.67*rough;rg.inputs['To Max'].default_value=1.24*rough
        T.links.new(tex.outputs[0],rg.inputs['Value']);T.links.new(rg.outputs[0],b.inputs['Roughness'])
        n=T.nodes.new('ShaderNodeBump');n.location=(-272,-311)
        n.inputs['Distance'].default_value=.00023;n.inputs['Strength'].default_value=.26
        T.links.new(tex.outputs[0],n.inputs['Height']);T.links.new(n.outputs[0],b.inputs['Normal'])
    return m
porcelain=material('01   /   乳白正面',.492,.361,.364,.759,.134)
wall=material('02   /   烤黑侧壁',.047,.766,.244,.027,.071)
bright=material('03   /   铣亮倒角',.396,.871,.183,.141,.241)
waist=material('04   /   黄铜腰线',.281,.713,.326,.113,.148)
rubber=material('05   /   墨槽',.016,.117,.473,.005,.0)
glass=material('06   /   从动棱边',.482,.853,.146,.263,.221)

def points(paths):
    coords=[(float(x),float(y)) for p in paths for x,y in p]
    a,b=zip(*coords)
    return ((min(a)+max(a))*.5,(min(b)+max(b))*.5,max(a)-min(a),max(b)-min(b))

def fuse(paths,cx,cy):
    # A constrained triangulation labels each triangle with the strokes
    # covering it. The non-zero winding rule joins crossings and leaves
    # the counters of A, a, 6 and 摹 open through both metal faces.
    pos=[];loops=[];sgn=[]
    for ps in paths:
        v=[Vector(((x-cx)*.01,(cy-y)*.01))for x,y in ps]
        if (v[0]-v[-1]).length<1.e-5:v.pop()
        if len(v)<3:continue
        signed=sum(p.x*v[i-1].y-p.y*v[i-1].x for i,p in enumerate(v))
        sgn.append(1 if signed>0. else -1)
        if signed>0.:v.reverse()
        loops.append(list(range(len(pos),len(pos)+len(v))))
        pos.extend(v)
    vs,edges,faces,oldv,olde,oldf=delaunay_2d_cdt(pos,[],loops,0,1.0e-6,True)
    caps=[];skin=set()
    for polygon,ids in zip(faces,oldf):
        if sum(sgn[v] for v in ids)<=0:continue
        poly=list(polygon)
        z=sum(vs[i].x*vs[j].y-vs[i].y*vs[j].x for i,j in zip(poly,poly[1:]+poly[:1]))
        if z<0.:poly.reverse()
        caps.append(poly)
        for i,j in zip(poly,poly[1:]+poly[:1]):
            if (j,i) in skin:skin.remove((j,i))
            else:skin.add((i,j))
    assert caps and skin
    return vs,caps,sorted(skin)

def stamp(g,index,col,holder,thickness):
    center=points(g['coords'])
    vs,caps,skin=fuse(g['coords'],*center[:2])
    # One watertight cast. The three narrow bands use distinct alloys.
    profile=[(.53,0),(.241,1),(.142,3),(.0,1),(-.233,4),(-.301,5),(-.47,1)]
    depth=thickness*.01
    vertices=[];faces=[];ids=[];lookup={}
    def pt(k,i):
        if (k,i) not in lookup:
            lookup[k,i]=len(vertices)
            vertices.append((vs[i].x,vs[i].y,profile[k][0]*depth))
        return lookup[k,i]
    for face in caps:
        faces.extend([[pt(0,i) for i in face],[pt(len(profile)-1,i)for i in reversed(face)]])
        ids.extend([0,4])
    for j,(z,m) in enumerate(profile[1:],1):
        for a,b in skin:
            faces.append((pt(j,a),pt(j,b),pt(j-1,b),pt(j-1,a)))
            ids.append(m)
    label='%02d   /   %s'%(index+1,g['ch'])
    me=bpy.data.meshes.new('Cast   ·   '+label)
    me.from_pydata(vertices,[],faces)
    for m in [porcelain,wall,bright,waist,rubber,glass]:me.materials.append(m)
    for p,v in zip(me.polygons,ids):p.material_index=v
    if me.validate(clean_customdata=True):print('MESH FIX',label)
    me.update(calc_edges=True)
    bm=bmesh.new();bm.from_mesh(me)
    holes=sum(1 for e in bm.edges if not e.is_manifold)
    flipped=sum(1 for e in bm.edges if not e.is_contiguous)
    area=sum(f.calc_area() for f in bm.faces if f.material_index==0)*1.e4
    print('GLYPH',label,len(me.vertices),'verts',len(caps),'triangles',round(area,2),'sq px','open',holes,'reversed',flipped)
    assert not holes and not flipped,label
    bm.free()
    q=obj('字模   ·   '+label,col,me,holder)
    q['index']=index;q['character']=g['ch'];q['ink_bounds']=list(center)
    q['depth_in_design_px']=thickness
    bevel=q.modifiers.new('倒角   /   Chamfer','BEVEL')
    bevel.width=.0057 if index!=10 else .012;bevel.segments=3;bevel.limit_method='ANGLE'
    bevel.angle_limit=.52;bevel.material=2;bevel.harden_normals=True
    bevel.use_clamp_overlap=False
    o=q.modifiers.new('面法线   /   Facing','WEIGHTED_NORMAL')
    o.keep_sharp=True
    return q

def arrange(g,i):
    ch=g['ch'];r=g['row'];c=g['num']
    col=sets[r];cx,cy,w,h=points(g['coords'])
    label='%02d   /   %s'%(i+1,ch)
    root=obj('底座   ·   '+label,col)
    root['bed_slot']=i
    move=obj('行程   ·   '+label,col,p=root)
    move['print_slot']=i
    move['cues']=list(times(r,c))
    # Change the local pin offset to move the axis, or rotate the whole
    # bearing in its own track. The die mesh and its bearings are separate.
    anchor=((-1.)**i)*(.092 if r==1 else .017)
    high=((-1.)**c)*(.089 if r!=1 else .011)
    if ch=='.':anchor=high=0.
    turn=obj('转轴   ·   '+label,col,p=move,pos=(anchor,high,0.))
    turn['bearing']=i
    die=stamp(g,i,col,turn,[10.7,12.2,10.3][r] if ch!='.' else 16.)
    die.location=(-anchor,-high,0.)
    for t in list(range(1,32))+list(range(69,97)):
        k,(dx,dy,dz),angles,amount=motion(r,c,t)
        attach(move,'location',t,((cx+dx-960.)*.01,(540.5-cy-dy)*.01,dz*.01))
        attach(move,'["pressure"]',t,float(k))
        attach(move,'["lamp"]',t,float(amount))
        attach(turn,'rotation_euler',t,angles)
    for attr in ['pressure','lamp']:
        move.id_properties_ui(attr).update(min=0.,max=1.)
    return die

def light(label,wh,tgt,keys):
    data=bpy.data.lights.new(label,'AREA');data.shape='RECTANGLE'
    data.size=wh[0];data.size_y=wh[1];data.energy=keys[0][2]
    o=obj(label,tools,data)
    for t,pt,level in keys:
        attach(o,'location',t,pt)
        attach(o,'rotation_euler',t,(Vector(tgt)-Vector(pt)).to_track_quat('-Z','Y').to_euler())
        attach(data,'energy',t,level)
    return o
cam=obj('版面相机   /   1920 × 867',tools,bpy.data.cameras.new('Film gate'),pos=(0.,0.,17.))
cam.data.type='ORTHO';cam.data.ortho_scale=19.2;scene.camera=cam
cam.data.passepartout_alpha=1.
glyphs=json.loads((ROOT/'glyphs.json').read_text('utf8'))
assert len(glyphs)==16
for i,g in enumerate(glyphs):arrange(g,i)
light('11   /   银边条光',(8.91,.187),(.0,.0,.0),[
 (1,(-3.61,3.311,1.61),9.),(13,(-2.53,.391,2.96),58.),(17,(-.711,-1.3,2.151),51.),
 (24,(2.967,-2.81,1.66),19.),(37,(4.761,-3.734,.987),14.),(71,(4.099,-3.37,1.281),16.),
 (78,(1.677,-.392,1.973),46.),(85,(-3.774,1.319,.911),14.),(96,(-5.,3.7,.87),1.)])
light('12   /   金属反照',(.171,7.11),(.0,.0,.0),[
 (1,(3.18,-.671,.813),81.),(17,(4.91,1.47,1.117),32.),(33,(3.932,.771,.8),19.),
 (71,(3.356,.481,.94),13.),(77,(-.471,-1.71,1.019),37.),(88,(-3.4,2.71,.67),71.)])
light('13   /   面光',(9.,7.),(.0,.0,.0),[(1,(1.3,1.1,6.73),23.),(25,(-1.1,1.267,7.06),36.),(75,(-1.434,1.33,7.21),29.),(91,(3.17,-2.174,4.883),59.)])
light('14   /   黑铬边缘',(7.169,1.091),(.0,.0,.0),[(1,(-2.47,-3.761,-.926),54.),(43,(-3.149,-4.931,-1.639),62.),(90,(-2.171,-2.717,-1.39),47.)])
scene['layout']=''.join(q['ch'] for q in glyphs)
scene['engraved']=16
scene['cells']=4
scene['pitch']=1.6
for f,name in [(6,'啮合'),(12,'第一排'),(16,'落印'),(21,'末行'),(26,'合版'),(74,'起板'),(79,'回程'),(86,'松开')]:scene.timeline_markers.new(name,frame=f)
scene.frame_set(39)
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.overlay.show_overlays=False
            a.spaces.active.region_3d.view_perspective='CAMERA'
            a.spaces.active.region_3d.view_camera_zoom=14
            a.spaces.active.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'02_Letterpress.blend'),compress=True)
print('LETTERPRESS',scene['layout'],len(scene.objects),'objects')
