"""Two optional antialiased Cycles utility passes for the backlight units.
The extra scalar controls are object attributes on each rendered part. They affect
the scattering model, never the colour of an object's surface. Shared meshes
can therefore have different positions within the same volume of smoke.
"""
from rig import *

LAYERS=(('Air','mist_weight','空气散射量'),('Cast','ray_weight','体积投影量'))

def pair(ob,air,cut,deep=True):
    targets=[ob]+list(ob.children_recursive) if deep else [ob]
    for target in targets:
        if target.type not in ('MESH','CURVE','FONT','SURFACE'):continue
        for (_,key,label),value in zip(LAYERS,(air,cut)):
            target[key]=float(value)
            target.id_properties_ui(key).update(min=0.,max=3.,soft_min=0.,soft_max=1.5,description=label+'  /  Cycles AOV')
def slash(ob,level,deep=True):
    for part in ([ob]+list(ob.children_recursive) if deep else [ob]):
        if part.type not in ('MESH','CURVE','FONT','SURFACE'):continue
        part['beam_stop']=level*1.
        part.id_properties_ui('beam_stop').update(min=0.,max=12.,soft_max=2.,description='雾层投射密度 / Light path')
def attach(scene,penumbra=False):
    slots=LAYERS+(('Ray','beam_stop','雾层投射密度'),) if penumbra else LAYERS
    for layout in scene.view_layers:
        for channel,attribute,label in slots:
            a=layout.aovs.add();a.name=channel;a.type='VALUE'
    for m in bpy.data.materials:
        if not m.node_tree:continue
        g=m.node_tree
        for i,(channel,attribute,label) in enumerate(slots):
            f=g.nodes.new('ShaderNodeAttribute');f.attribute_type='OBJECT';f.attribute_name=attribute
            f.location=(437,1131-243*i);f.label=label
            a=g.nodes.new('ShaderNodeOutputAOV');a.aov_name=channel;a.location=(701,1126-243*i)
            g.links.new(f.outputs['Factor'],a.inputs['Value'])
    scene['aov_controls']='部件自定义属性 mist_weight 控制雾中散射，ray_weight 控制对光束的遮蔽。修改后需重渲。'
