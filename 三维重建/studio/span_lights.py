"""03    •    A slotted tracing lamp and two travelling pools.
Only the stonework receives the projected light. A transparent filter at the
front of the lamp casts a soft moving shadow across the individual stones.
The holders are empties with editable transforms and are not projection images.
"""
from span_motion import *

def receiver(o,selection):
    o.light_linking.receiver_collection=selection
    return o

def sunlight(name,direction,energy,ang,selection):
    d=bpy.data.lights.new(name,'SUN');d.energy=energy;d.angle=rad(ang)
    o=create(name,d,direction,c=G.lights);aim(o,(0.,0.,0.))
    return receiver(o,selection)

def lamp_gate(parent,slot,beams):
    # World-space ellipses on a single shadow-only, transparent sheet.
    material_name='Moving flag   |   遮光片通光量'
    m=bpy.data.materials.new(material_name);m.use_nodes=True
    t=m.node_tree;n=t.nodes;link=t.links.new;n.clear()
    out=n.new('ShaderNodeOutputMaterial');out.location=(1000,130)
    trans=n.new('ShaderNodeBsdfTransparent');trans.location=(770,130)
    link(trans.outputs[0],out.inputs[0])
    def mathnode(op,x,y,a,b):
        u=n.new('ShaderNodeMath');u.operation=op;u.location=(x,y)
        for k,value in enumerate((a,b)):
            if isinstance(value,(float,int)):u.inputs[k].default_value=value
            else:link(value,u.inputs[k])
        return u.outputs[0]
    accum=None
    for j,(label,keys) in enumerate(beams):
        o=group(label,p=parent,c=G.lights);o.empty_display_type='SPHERE';o.empty_display_size=1.
        loc(o,*[(f,(x,slot,z)) for f,x,z,rx,rz,rot,v in keys])
        scale(o,*[(f,(rx,2.,rz)) for f,x,z,rx,rz,rot,v in keys])
        rotate(o,*[(f,(0.,rot,0.))for f,x,z,rx,rz,rot,v in keys])
        y=910-j*392
        tc=n.new('ShaderNodeTexCoord');tc.object=o;tc.location=(-1110,y)
        r=n.new('ShaderNodeVectorMath');r.operation='DOT_PRODUCT';r.location=(-918,y)
        link(tc.outputs['Object'],r.inputs[0]);link(tc.outputs['Object'],r.inputs[1])
        rim=mathnode('SUBTRACT',-719,y,1.,r.outputs['Value']);rim.node.use_clamp=True
        ramp=mathnode('POWER',-527,y,rim,2.571)
        glow=n.new('ShaderNodeValue');glow.location=(-530,y-190);glow.label=label
        key(glow.outputs[0],'default_value',[(f,v) for f,x,z,rx,rz,rot,v in keys])
        v=mathnode('MULTIPLY',-332,y,ramp,glow.outputs[0])
        accum=mathnode('ADD',-170+167*j,y+150,accum,v) if accum else v
    link(accum,trans.inputs['Color'])
    o=plane('Barn door   ·   投影灯闸',(0,slot,2.),34.,30.,m,parent,(90.,0.,0.))
    o.visible_camera=False;o.visible_glossy=False;o.visible_diffuse=False;o.visible_transmission=False
    o.display_type='WIRE'
    return o

def sweep(refs):
    (near,a),(mid,b,b2),(far,c)=refs
    # The eye moves independently of these cutters and lamps.
    section('04    ·    近墩遮光   /   FLAG')
    beams=[
    ('Crown sweep   ·   砖面掠光',[
    (111,3.423,.463,3.61,3.869,-5.,.217),
    (115,3.462,1.143,3.172,3.62,-2.,.221),
    (116,3.462,1.143,3.172,3.62,-2.,.221),
    (121,3.403,1.954,2.929,2.795,3.,.192),
    (124,3.41,2.136,2.874,2.266,4.,.247),
    (126,3.469,2.485,3.047,2.163,4.,.399),
    (129,3.462,2.927,2.951,1.937,4.,.456),
    (132,3.433,3.319,3.158,1.961,5.,.439),
    (135,3.523,3.916,3.092,1.912,4.,.448),
    (137,3.338,4.406,3.673,1.945,-.5,.361),
    (138,2.84,4.574,3.966,2.316,-5.,.273),
    (139,2.321,5.063,4.687,2.586,-4.,.225)]),
    ('Rib accent   ·   中肋追光',[
    (111,1.014,.303,1.027,4.369,.0,.148),
    (116,1.116,1.11,1.22,4.244,-2.,.183),
    (121,1.127,2.168,1.323,3.527,0.,.163),
    (127,1.116,2.953,1.201,2.982,0.,.194),
    (128,1.126,3.008,1.227,2.95,0.,.207),
    (131,1.082,3.321,1.289,2.288,-3.,.659),
    (132,1.089,3.438,1.291,2.337,0.,.774),
    (134,1.058,3.801,1.285,2.178,0.,.698),
    (137,1.134,4.381,1.241,2.219,0.,.327),
    (139,.786,5.12,1.52,2.666,0.,.117)]),
    ('Rebound   ·   基座回光',[
    (111,5.1,-6.6,6.92,2.78,0.,.0),
    (124,4.81,-4.38,6.12,3.37,-6.,.184),
    (127,4.685,-3.589,5.67,3.479,-7.,.273),
    (131,4.433,-2.583,5.859,3.238,-7.,.368),
    (134,3.224,-1.676,5.601,3.195,-8.,.505),
    (136,3.108,-1.017,4.836,3.158,-7.,.732),
    (137,2.387,-.604,4.479,3.197,-8.4,.812),
    (138,1.812,-.088,3.829,3.263,-8.2,.848),
    (139,1.292,.56,4.107,3.08,-5.7,.507)])]
    lamp_gate(a,-3.819,beams)
    keylight=sunlight('Pattern projector   ·   石材主光',(.891,-1.,-.197),3.368,2.819,near)
    # Early, isolated grazing pool on the two recessed shafts.
    second=spot('Bounce B   ·   中墩暖边',(3.6,.74,2.029),(3.3,4.3,1.603),79.,82.,.41,.94,b)
    receiver(second,mid)
    tracking(second,[(111,((4.928,.62,1.361),(4.898,4.237,.352))),(116,((4.122,.535,.908),(4.098,4.478,.374))),
        (121,((3.924,.776,.966),(4.096,4.294,.428))),(125,((3.821,.628,1.28),(3.901,4.333,.519))),(130,((2.073,.757,3.49),(1.99,4.08,3.))),(139,((1.374,-.156,2.4),(1.774,4.147,1.529)))])
    power(second,(111,166.),(113,115.),(116,74.),(121,64.),(125,44.),(127,14.),(131,8.),(135,23.),(137,13.),(139,8.))
    back=area('Bounce C   ·   后墩柔光',(2.19,6.48,2.884),(1.577,10.3,2.23),76.,3.021,2.622,c)
    receiver(back,far)
    power(back,(111,3.),(116,17.),(123,15.),(131,12.),(139,6.))
    # The wet top of the abacus catches a small crescent of reverse light.
    ledge=area('Sill backlight   ·   座顶逆光',(-4.12,.649,1.234),(-2.49,-2.231,-.951),96.,1.526,.442,a)
    receiver(ledge,near)
    power(ledge,(111,119.),(116,92.),(125,162.),(132,125.),(136,53.),(139,4.1))
    graze=spot('Toe fill  ·  石阶微光',(-3.88,-5.41,-.84),(-2.01,-2.729,-1.971),12.,36.,.116,.98,a)
    receiver(graze,near)
    power(graze,(111,16.),(116,29.),(124,24.),(134,17.),(139,6.))

    # A narrow spill under the eastern corner. Place the lamps inside the flag.
    side=spot('Inner return   ·   转角反射',(4.626,-1.373,1.972),(1.913,-1.568,1.946),13.,83.,.286,.98,a)
    receiver(side,near)
    power(side,(111,7.659),(116,6.419),(124,6.312),(129,5.253),(135,1.843),(139,.913))
    tracking(side,[(111,((4.626,-1.373,1.837),(1.913,-1.568,1.596))),(116,((4.426,-1.458,1.972),(1.917,-1.58,1.885))),
      (126,((4.353,-1.397,3.011),(1.876,-1.27,2.935))),(135,((4.21,-1.273,3.743),(1.978,-1.166,3.501)))])
    west=area('Toe recess   ·   西侧基脚',(-3.617,-3.57,-.77),(-2.567,-2.67,-1.297),6.1,.071,.624,a)
    receiver(west,near)
    power(west,(111,3.163),(115,2.614),(120,2.728),(126,2.947),(133,2.711),(137,2.367),(139,6.071))
    east=area('Sill lip   ·   东侧勒脚',(3.777,-1.43,-1.651),(2.55,-.872,-1.1),1.,1.571,.33,a)
    receiver(east,near)
    power(east,(111,.069),(116,.009),(122,.247),(127,.658),(133,.446),(135,2.569),(137,7.214),(139,.164))
    reb=spot('Last rebound   ·   迎光面',(-1.89,-3.359,-.223),(-1.54,-2.325,.127),2.,93.,.244,.864,a)
    receiver(reb,near)
    power(reb,(111,.0),(133,.0),(136,.114),(138,3.052),(139,5.677))
    ob=area('Side of arch   ·   中墩内壁',(.326,1.597,1.294),(.352,4.39,1.388),12.,1.279,3.109,b)
    receiver(ob,mid)
    power(ob,(111,3.516),(113,1.147),(116,.05),(121,.01),(129,.015),(136,.261),(139,.861))

    spill=area('West joint   ·   中肋回光',(-1.472,-3.658,.034),(-.729,-2.303,.173),1.,.448,1.17,a)
    receiver(spill,near)
    power(spill,(111,.0),(116,.027),(121,.537),(124,.059),(127,.0),(133,.0),(136,.295),(137,1.44),(138,1.886),(139,3.786))
    b_reveal=area('Passing shaft   ·   中墩掠光',(1.741,3.31,2.487),(1.741,4.188,2.42),4.,.821,3.761,b)
    receiver(b_reveal,mid)
    tracking(b_reveal,[(131,((2.754,3.203,2.431),(2.642,4.193,2.439))),
        (135,((2.332,3.147,2.476),(2.337,4.193,2.467))),
        (137,((1.931,3.137,2.432),(1.852,4.187,2.427))),
        (139,((1.367,3.111,2.324),(1.254,4.182,2.342)))])
    power(b_reveal,(111,0.),(132,0.),(135,3.591),(137,7.853),(138,11.414),(139,15.948))

    # Selective spill down the two ends of the abacus.
    beamlet=spot('West abacus   ·   勒脚柔光',(-3.747,-3.543,-1.231),(-2.578,-2.635,-1.454),1.,52.,.172,.979,a)
    receiver(beamlet,near)
    power(beamlet,(111,3.388),(116,4.677),(121,4.362),(126,3.219),(131,2.792),(135,.72),(139,.12))
    through=spot('Rocking shoe   ·   东缘闪光',(3.233,.916,.06),(2.703,-.054,-.965),1.,42.,.073,.811,a)
    receiver(through,near)
    power(through,(111,169.),(112,13.817),(113,.132),(117,.0),(132,0.),(135,2.163),(139,.081))
    back_edge=area('B2 reveal   ·   中墩立缘',(1.906,3.246,1.527),(-.313,4.724,1.498),12.,1.214,3.651,b2)
    receiver(back_edge,mid)
    power(back_edge,(111,14.6),(113,11.437),(116,9.767),(121,12.26),(125,7.),(129,.116),(139,.327))
    inlet=area('Soft sill   ·   中墩座边',(-1.237,2.741,.731),(-1.19,4.341,.416),2.911,1.697,1.178,b2)
    receiver(inlet,mid)
    power(inlet,(111,6.747),(113,5.173),(116,5.383),(121,6.239),(124,4.671),(127,.0),(139,.0))
