"""Incidence line on the rods and the lip inside the roller bed.
Actual sections, parented independently to their physical hinges.
"""
from math import pi,sin,cos,exp
import bpy
from mathutils import Vector
def scribe(z,q,shoe,section):
    B,material=z['Build'],z['material']
    north=q[0]=='N'
    west=q[1]=='W'
    def conductor(note,amp):
        m=material(note+'   /   '+q,.292,.972,.236)
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        attr=m.node_tree.nodes.new('ShaderNodeAttribute')
        attr.attribute_name='taper'
        attr.location=(-437,-296)
        m.node_tree.links.new(attr.outputs['Fac'],bs.inputs['Emission Color'])
        if hasattr(m,'cycles'):m.cycles.emission_sampling='NONE'
        for f,gain in [(1,.04),(7,.26),(11,.04),(15,.326),(18,.76),(23,.47),(31,.93),(52,1.01),(74,.86),(78,1.41),(82,.03),(91,.0)]:
            k=bs.inputs['Emission Strength'];k.default_value=gain*amp;k.keyframe_insert(data_path='default_value',frame=f)
        return m
    def trace(ob,title,start,end,r,level,m,lower=1.,bias=.0):
        a=B()
        density=[]
        v=Vector(start);w=Vector(end)
        N=63;sides=9
        a.path([v.lerp(w,k/(N-1))for k in range(N)],r,m,sides)
        for i in range(N):
            t=i/(N-1)
            gain=min(1.,t*13.,(1.-t)*7.)*(.18+.81*exp(-((t-.43-bias)/(.385*lower))**2))*(.93+.061*cos(7.4*t))
            density.extend([level*gain]*sides)
        o=a.finish(title+'   /   '+q,section,ob);me=o.data
        p=me.attributes.new('taper','FLOAT','POINT');p.data.foreach_set('value',density)
        o.visible_shadow=False;o.visible_glossy=False;o.visible_transmission=False;o.visible_diffuse=False
    a=conductor('Latch strip light',(17.1 if north else 9.5) if west else .98)
    trace(shoe,'肘杆   ·   向光边',(4.203,.045,.243),(5.993,1.235,.266),.0101 if north else .0083,1.,a,.944,-.079)
    trace(shoe,'肘杆   ·   反光边',(4.306,.221,.298),(5.83,1.338,.261),.0061,.53 if north else .214,a,.774,.129)
    trace(shoe,'接合端   ·   锁销',(4.081,.038,.336),(4.218,.024,.317),.0097,1.34,a,.98,.013)
    b=conductor('Lacquered bed / low strip',(3.41 if west else 1.42))
    body=bpy.data.objects['Bell crank   /   '+q]
    trace(body,'局部抛光   ·   轴身底缘',(1.751,-.245,.026),(3.618,-.194,-.031),.0057,.436,b,1.43,.11)
    trace(body,'楔臂   ·   接缝',(4.632,.66,.179),(2.538,1.001,.113),.0073,1.66,b,.93,.071)
    trace(body,'楔臂   ·   直边',(4.658,1.014,.071),(2.56,1.015,.08),.0051,.471,b,.87,.052)
    trace(body,'拉杆   ·   柱塞',(1.97,.418,.061),(1.072,1.294,.033),.0057,.211,b,1.28,.2)
