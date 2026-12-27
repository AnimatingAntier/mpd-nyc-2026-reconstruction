"""Rigging, aggregate and a weathered lip. All measurements in stage units."""
from liberty_crown import *
def rig_wire(root):
    # Each conductor has its own attachment, slack and depth. A separate soft
    # bundle hangs down through the void between the sleeve and the figure.
    g=group('Lowering lines  /  吊索与回路',p=root)
    mat('Oxidised strand',.047,.822,.349,.079,14.,grain=.518)
    m=material('Oxidised strand')
    b=bsdf(m);nt=m.node_tree
    g1=nt.nodes.new('ShaderNodeLayerWeight');g1.location=(-774,38)
    v1=nt.nodes.new('ShaderNodeValToRGB');v1.location=(-490,38)
    v1.color_ramp.elements[0].color=rgb(.051)
    v1.color_ramp.elements[0].position=.186
    v1.color_ramp.elements[1].color=rgb(1.)
    v1.color_ramp.elements[1].position=.421
    nt.links.new(g1.outputs['Facing'],v1.inputs[0])
    nt.links.new(v1.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.059
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    # Paid-out length of each run differs. The catenaries are joined at
    # their lowest point with a horizontal tangent, and separate clamps.
    spans=[
        (-4.6111,-0.0086,5.3408,-3.5598,0.3203,3.5135,-2.7048,0.4924,5.0395),
        (-5.0064,-0.0569,5.1148,-3.7952,0.2729,3.2643,-2.7392,0.425,5.19),
        (-5.0493,-0.3237,5.4541,-3.5783,0.0599,2.4933,-2.6741,0.189,4.8954),
        (-4.9958,-0.0648,5.4807,-3.8107,0.341,2.0771,-2.8099,0.4394,5.1026),
        (-4.8258,-0.278,5.1257,-3.5569,0.1154,1.9717,-2.6983,0.214,4.999),
        (-4.689,-0.2122,5.0033,-2.9455,0.1954,1.5437,-1.5643,0.3674,3.0514),
        (-5.0069,-0.4758,5.0615,-3.6465,-0.0385,1.0078,-2.579,0.0162,4.9247),
        (-5.1698,-0.3616,5.4153,-4.9791,0.0147,2.6498,-4.8369,0.147,5.0142),
        (-2.6989,-0.6251,4.9801,-2.3614,-0.2053,1.322,-1.7453,-0.0579,3.3611),
        (-2.4819,-0.6696,5.2684,-2.1941,-0.2189,0.9801,-1.8303,-0.114,3.8963)]
    edge=emit('Pendant • glancing silver',.384,.012,.157,.68)
    if hasattr(edge.cycles,'emission_sampling'):edge.cycles.emission_sampling='NONE'
    for j,sp in enumerate(spans):
        a,b,c=np.reshape(sp,(3,3))
        runs=[]
        for n,k in enumerate([a,c]):
            t=np.linspace(1.,.0,76) if n==0 else np.linspace(.0,1.,76)[1:]
            q=b+(k-b)*t[:,None]
            fall=.91 if j!=7 else 1.59
            q[:,2]=b[2]+(k[2]-b[2])*(np.cosh(fall*t)-1.)/(np.cosh(fall)-1.)
            runs.append(q)
        v=np.concatenate(runs)
        r=[.0058,.0056,.0064,.0061,.0061,.0052,.0068,.0041,.0058,.0061][j]
        curve('Pendant wire %02d'%j,v,r,'Oxidised strand' if j not in [7,8,9] else BLACK,g,res=3)
        if j in [0,1,2,3,4,5]:
            line=v[62+j%3*5:114+(j%4)*7].copy()
            line+=np.array([r*.49,-r*.91,.001])
            curve('Rain trace',line,r*.447 if j!=4 else r*.561,'Pendant • glancing silver',g,res=1)
    for j,(x0,z0,x1,z1) in enumerate([(-2.528,4.8,-2.279,.34),(-2.357,4.455,-2.235,.201),
            (-2.1,3.211,-2.09,.516),(-2.028,3.376,-1.926,.478),(-1.876,3.066,-1.775,.176),(-2.133,2.441,-2.368,.522)]):
        a=(x0,-.34-.013*j,z0);b=(x1,-.739-.009*j,z1-.313)
        cord('Crown return',a,b,.237+.038*j,.0043 if j%2 else .0061,BLACK,g,off=-.091+.018*j,N=43)
    for j,(x0,x1) in enumerate([(-6.069,-5.601),(-5.941,-5.27),(-6.026,-5.087),(-5.712,-4.626),
                                  (-5.627,-4.461),(-5.354,-4.479),(-5.264,-4.319)]):
        pts=[(x0,-1.533,4.458),(x0+.064,-1.56,3.486),(x0*.59+x1*.41,-1.61,2.263),
             (x1-.006,-1.638,-.111)]
        curve('Near leads %02d'%j,pts,.0067+.00051*(j%3),'Oxidised strand',g,res=2,soft=True)
    return g
def cast_props(near,root,crossing,curb,scaffold,rigging,sleeve,head):
    section('59    ·    空中索具与风化石沿')
    if near:
        rig_wire(rigging)
        from liberty_basalt import pour
        lip=pour(curb)
        q=area('Wet curb return',(-3.714,-8.121,1.062),(-2.154,-8.637,.261),93.,1.114,.076)
        c=bpy.data.collections.new('Kerb • cap')
        for o in lip.children_recursive:
            if o.type in ('MESH','CURVE'):c.objects.link(o)
        q.light_linking.receiver_collection=c
        # A cluster of distant office lights lies behind the left edge
        # of the sculpture. Heights and tilt are independent per fixture.
        for x,y,z,w,h in [
            (-6.69,8.147,5.804,.073,.131),(-6.53,8.174,5.778,.117,.163),(-6.337,8.139,5.751,.063,.106),
            (-5.621,8.17,5.263,.122,.059),(-4.572,8.167,4.679,.053,.114),
            (-5.061,8.151,5.781,.043,.081),(-6.914,8.223,4.77,.047,.057)]:
            box('Lost light  /  残窗',(x,y,z),(w,.021,h),'White',.0041,crossing)
    for o in list(scaffold.children_recursive):
        if o.name.startswith(('Baluster','Diagonal brace','Guard rail','Ladder tread','Standard','Wing bolt','I beam')):
            if o.name.startswith('Baluster'):
                if int(o.name.split('.')[-1])%3 if '.' in o.name else 0:
                    o.hide_render=True;o.hide_set(True);continue
            o.scale.x*=.79;o.scale.y*=.79
        if o.name.startswith(('Long ladder','Rung')):o.location.x-=.161
    if near:
        for o in scaffold.children_recursive:
            if o.name.startswith('Reinforcement') and o.location.y>.0:o.hide_render=True
            if o.name.startswith(('I beam','Deck plank','Guard rail')) and o.parent.name.startswith('Frame 2'):
                o.location.x+=.032
                if o.name.startswith('I beam'):o.scale.z*=.719
            if o.name.startswith(('Ladder tread','Standard','Guard rail','Depth beam')) and o.location.y>.04:
                o.hide_render=True
        for q in scaffold.children:
            if q.name.startswith('Frame 2'):q.location.z+=.051;q.location.x-=.188
            if q.name.startswith('Frame 1'):q.location.x-=.129;q.location.z+=.026
    else:
        scaffold.location.x+=.391;scaffold.location.z+=.207
        # Screen the unlit housings, leave the eastern stands outlined.
        for j in range(2):
            box('Back of scaffold / 黑色围挡',(1.09+j*1.772,.47,1.161+.331*j),(1.817,.133,2.212+.717*j),BLACK,.027,scaffold)
        cloth=next(q for q in sleeve.children if 'drapery edge' in q.name)
        box('Return plinth',(-3.91,-3.587,.067),(1.971,.637,.119),IRON,.028,crossing)
        for i in range(31):
            box('Fin on trench',(-4.809+.061*i,-3.833,.099),(.033,.19,.071),STEEL,.007,crossing)
