"""The ignition spreads over the prismatic bowl, separately from arm motion."""
from street_forge import *
from tower_cells import Nodes
def develop(m,keys,scale=.159,edge=.071):
    b=bsdf(m)
    a=Nodes(m.node_tree);N=a.add;L=a.link;op=a.op
    c=N('ShaderNodeTexCoord','透镜坐标',-1375,-461)
    n=N('ShaderNodeVectorMath','灯碗横截面',-1161,-467);n.operation='MULTIPLY'
    L(c.outputs['Object'],n.inputs[0]);L((1/scale,1/scale,0.),n.inputs[1])
    v=N('ShaderNodeVectorMath','离心距',-937,-517);v.operation='LENGTH'
    L(n.outputs[0],v.inputs[0])
    e=N('ShaderNodeTexNoise','灯丝边缘',-929,-774)
    L(n.outputs[0],e.inputs[0]);L(9.,e.inputs['Scale']);L(.827,e.inputs['Roughness'])
    warp=op('MULTIPLY',e.outputs[0],.181,'杂散光',-692,-824)
    r=op('ADD',v.outputs['Value'],warp,'晕边',-456,-678)
    aperture=a.scalar('发光行程   /   火点到全碗',keys,-928,-336)
    diff=op('SUBTRACT',aperture,r,'行进面',-211,-507)
    f=N('ShaderNodeMapRange','从内向外',37,-619);f.interpolation_type='SMOOTHSTEP'
    for j,p in enumerate([diff,-edge*2.19,edge*1.94,.045,1.]):L(p,f.inputs[j])
    old=b.inputs['Emission Color'].links[0].from_socket
    t=N('ShaderNodeSeparateXYZ','灯丝',-873,-1269)
    L(n.outputs[0],t.inputs[0])
    dist=op('ABSOLUTE',t.outputs[0],None,'轴向',-617,-1282)
    arc=N('ShaderNodeMapRange','弧芯泛白',-379,-1244);arc.interpolation_type='SMOOTHSTEP'
    for j,v in enumerate([dist,.053,.466,1.176,.524]):L(v,arc.inputs[j])
    smooth=op('MULTIPLY',f.outputs[0],arc.outputs[0],'晶体衰减',299,-654)
    q=op('MULTIPLY',old,smooth,'棱镜输出',307,-203)
    L(q,b.inputs['Emission Color'])
    b.location=(587,114)
    for out in m.node_tree.nodes:
        if out.type=='OUTPUT_MATERIAL':out.location=(942,131)
def afterglow(age):
    return val([(-1.,.0),(-.126,.314),(.0,.558),(.8,.671),(1.79,.769),(2.61,.841),(3.519,.958),(5.,1.104)],age)
def sparkle(b,f,cue):
    rise=f-cue
    return max(0.,min(1.,b))*smooth(-.57,-.054,rise)
