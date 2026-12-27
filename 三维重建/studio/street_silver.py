"""Directional return from the metal surfaces. Object colour supplies the
return strength so that linked geometry can still take individual cues."""
from street_forge import *
from tower_cells import Nodes
def pearl(m,phase=1.,floor=.31,strip=False):
    b=bsdf(m)
    a=Nodes(m.node_tree);N=a.add;L=a.link;op=a.op
    o=N('ShaderNodeObjectInfo','物件独立增益',-1392,-537)
    u=N('ShaderNodeSeparateColor','分通道',-1156,-517)
    L(o.outputs['Color'],u.inputs[0])
    tc=N('ShaderNodeTexCoord','局部定标',-1530,-838)
    tex=N('ShaderNodeTexNoise','锌晶',-1271,-845)
    L(tc.outputs['Object'],tex.inputs[0])
    L(87.,tex.inputs['Scale']);L(2.381,tex.inputs['Detail']);L(.731,tex.inputs['Roughness'])
    n=op('ADD',op('MULTIPLY',tex.outputs[0],1.47,'晶点',-1043,-918),.245,'底色',-819,-925)
    v=N('ShaderNodeLayerWeight','侧缘',-928,-609)
    L(.411,v.inputs['Blend'])
    t=op('ADD',op('MULTIPLY',v.outputs['Facing'],1.22,'掠射',-687,-622),floor,'中央',-478,-626)
    amp=op('MULTIPLY',u.outputs[0],n,'强度',-659,-816)
    mixed=op('MULTIPLY',amp,t,'反镀膜',-248,-745)
    if strip:
        geo=N('ShaderNodeNewGeometry','截面法线',-1255,-1406)
        dot=N('ShaderNodeVectorMath','条形虚光源',-989,-1323);dot.operation='DOT_PRODUCT'
        L(geo.outputs['Normal'],dot.inputs[0]);L((-.766,-.432,.627),dot.inputs[1])
        r=N('ShaderNodeMapRange','聚光边界',-749,-1241);r.interpolation_type='SMOOTHSTEP'
        for j,y in enumerate([dot.outputs['Value'],.389,.973,.152,2.341]):L(y,r.inputs[j])
        mixed=op('MULTIPLY',amp,r.outputs[0],'拉丝棱边',-225,-1071)
    L(mixed,b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=phase
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return m
def materials():
    pearl(mat('灯头  /  镀锌反射',.272,.784,.316,.066,54.,grain=.819),1.36,.44)
    pearl(mat('长臂  /  侧反光',.461,.747,.298,.038,35.,grain=.686),1.44,.114,True)
    pearl(mat('亮镍  /  抱箍',.241,.796,.341,.067,43.,grain=.687),1.32,.43)
    pearl(mat('穿线杆  /  釉质',.316,.798,.293,.064,56.,grain=.569),1.05,.28)
def assign(o,m):
    if o.type not in ('MESH','CURVE','FONT') or not o.material_slots:return o
    slot=o.material_slots[0];slot.link='OBJECT';slot.material=material(m)
    return o
def response(o,steps):
    if isinstance(steps,(int,float)):
        o.color=(steps,steps,steps,1.)
    else:key(o,'color',[(f,(v,v,v,1.))for f,v in steps])
def illuminate(b,skin,rail):
    body=next(q for q in b.shade.children if q.name.startswith('Shell'))
    response(assign(body,'灯头  /  镀锌反射'),skin)
    response(assign(b.tube,'长臂  /  侧反光'),rail)
    response(assign(b.coupling,'亮镍  /  抱箍'),skin)
def accent(p,n,m,steps):
    for q in p.children:
        if q.name.startswith(n):response(assign(q,m),steps)
