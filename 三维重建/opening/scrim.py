"""Traveling cut softbox for the lower quadrant. The shape of the
card is laid out in the specular reflection plane, in metres, not in
screen space. Only glossy rays see this mounted card.
"""
import bpy
def install(z):
    collection,obj,material,key,loc=[z[i]for i in ('new_collection','obj','material','key','keyloc')]
    deck=collection('11     /     暗房与控光板   ·   Flags')
    # The raked edge folds over the far rim. The light is progressively
    # returned through the top corner of the quadratic reflector.
    course=[(-4.02,-8.9,4.57),(-4.04,-4.26,4.53),(-4.62,-3.47,4.54),
            (-5.74,-2.28,4.54),(-6.82,-1.17,4.53),(-7.95,.74,4.51),
            (-9.37,3.48,4.31),(-10.33,4.65,4.1),(-10.63,5.81,3.64),
            (-10.3,5.9,2.84),(-10.05,5.62,2.2),(-10.35,4.87,1.32),
            (-11.04,4.49,.51),(-11.64,3.81,-.59),(-12.45,2.87,-2.85)]
    m=material('Folded bounce    /    West shell',.0,.0,.7)
    t=m.node_tree
    emit=t.nodes.new('ShaderNodeEmission')
    # Pass the reflection of this card to the south-west reflector only.
    # Locate the source point of the incoming segment so other surfaces
    # keep their own original reflection, even across camera movement.
    def node(name,x,y):
        a=t.nodes.new(name);a.location=(x,y);return a
    geo=node('ShaderNodeNewGeometry',-1250,290)
    path=node('ShaderNodeLightPath',-1250,-207)
    ray=node('ShaderNodeVectorMath',-1000,311);ray.operation='SCALE'
    t.links.new(geo.outputs['Incoming'],ray.inputs[0]);t.links.new(path.outputs['Ray Length'],ray.inputs['Scale'])
    at=node('ShaderNodeVectorMath',-815,301);at.operation='ADD'
    t.links.new(geo.outputs['Position'],at.inputs[0]);t.links.new(ray.outputs[0],at.inputs[1])
    axes=node('ShaderNodeSeparateXYZ',-605,301);t.links.new(at.outputs[0],axes.inputs[0])
    west=node('ShaderNodeMath',-403,401);west.operation='LESS_THAN'
    south=node('ShaderNodeMath',-403,211);south.operation='LESS_THAN'
    for ix,sel,cut in [(0,west,-5.021),(1,south,-.51)]:
        sel.inputs[1].default_value=cut;t.links.new(axes.outputs[ix],sel.inputs[0])
    area=node('ShaderNodeMath',-199,320);area.operation='MULTIPLY'
    t.links.new(west.outputs[0],area.inputs[0]);t.links.new(south.outputs[0],area.inputs[1])
    emit.location=(-173,-122)
    tr=node('ShaderNodeBsdfTransparent',-173,67)
    mix=node('ShaderNodeMixShader',70,293)
    t.links.new(area.outputs[0],mix.inputs[0]);t.links.new(tr.outputs[0],mix.inputs[1]);t.links.new(emit.outputs[0],mix.inputs[2])
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');out.location=(315,300)
    t.links.new(mix.outputs[0],out.inputs['Surface'])
    strength=emit.inputs['Strength']
    for f,w in [(1,0.),(12,0.),(16,1.07),(18,4.3),(23,15.8),(29,13.7),(43,14.8),(67,12.3),(74,11.7),(78,7.5),(83,.0),(96,.0)]:
        strength.default_value=2.171*w;strength.keyframe_insert(data_path='default_value',frame=f)
    if hasattr(m,'cycles'):m.cycles.emission_sampling='NONE'
    vertices=[];faces=[]
    for i,(x,y,height) in enumerate(course):
        vertices.extend(((x,y,height),(-20.,y,height)))
        if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
    name='西南反光卡 · cut and fold'
    me=bpy.data.meshes.new(name);me.from_pydata(vertices,[],faces);me.materials.append(m);me.update()
    piece=obj(name,me,deck)
    piece.visible_shadow=False;piece.visible_camera=False;piece.visible_volume_scatter=False
    piece.visible_diffuse=False;piece.visible_transmission=False
    piece.display_type='WIRE'
    loc(piece,[(1,(-3.,1.2,.2)),(13,(-1.,1.7,.51)),(17,(.61,.96,.19)),(24,(.21,.37,-.113)),(42,(.0,.0,.0)),(67,(-.016,-.061,.124)),(74,(.0,-.07,.17)),(82,(1.42,-.95,.33)),(93,(1.92,-2.46,.4))])
    key(piece,'rotation_euler',[(f,(0.,.0,y))for f,y in ((1,-.446),(15,-.19),(24,.012),(42,.0),(74,-.018),(85,.41))])
