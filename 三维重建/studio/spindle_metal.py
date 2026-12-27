"""35 and 36. Physical fluted steels, reflective enamel, and the rotating
left-hand bank. Individual cast returns are animated via object colour.
"""
from street_forge import *
import spindle_path as path
import street_silver as silver
from tower_cells import Nodes
from functools import lru_cache
BAR='旋臂  /  八角铝杆'
TIP='旋臂  /  拉伸臂'
RETURN='回廊  /  折光臂'
EDGE0='旋臂  /  亮边'
GRIP='旋臂  /  箍圈'
CAST='旋臂  /  接线箱'
VANE='旋臂  /  百叶'
PAPER='旋臂  /  路牌白字'
FILM='旋臂  /  路牌底'
SHADE='旋臂  /  灯壳'
def directional(m,vanes=False):
    """A travelling strip reflection in tangent space. G positions the
    light across the extrusion while R determines its return strength."""
    w=Nodes(m.node_tree);L=w.link;op=w.op;N=w.add
    P=N('ShaderNodeNewGeometry','分面法线',-1740,1651)
    t=N('ShaderNodeVectorTransform','构件空间',-1502,1681);t.vector_type='NORMAL'
    t.convert_from='WORLD';t.convert_to='OBJECT'
    L(P.outputs['Normal'],t.inputs[0])
    v=N('ShaderNodeSeparateXYZ','点亮一侧',-1283,1712);L(t.outputs[0],v.inputs[0])
    obj=m.node_tree.nodes['分通道']
    a=op('SUBTRACT',v.outputs['X'],obj.outputs[1],'追光相位',-1049,1692)
    g=N('ShaderNodeMapRange','条光宽度',-818,1702);g.interpolation_type='SMOOTHSTEP'
    if vanes:
        tex=N('ShaderNodeTexCoord','遮罩开口',-1623,2018)
        split=N('ShaderNodeSeparateXYZ','上侧亮条',-1341,2071)
        L(tex.outputs['Generated'],split.inputs[0])
        vals=[split.outputs['Z'],.367,.846,.026,3.314]
    else:vals=[a,-.201,.296,.017,3.561]
    for i,q in enumerate(vals):L(q,g.inputs[i])
    b=bsdf(m);o=b.inputs['Emission Color'].links[0].from_socket
    l=op('MULTIPLY',o,g.outputs[0],'银边与暗面',-16,1107)
    L(l,b.inputs['Emission Color'])
def wire_finish(m,rear=False):
    tree=Nodes(m.node_tree);L=tree.link
    tex=tree.add('ShaderNodeTexCoord','侧窗扫光',-1547,947)
    split=tree.add('ShaderNodeSeparateXYZ','光幅',-1318,1087)
    L(tex.outputs['Window'],split.inputs[0])
    mask=tree.add('ShaderNodeMapRange','影线过渡',-1119,1083)
    mask.interpolation_type='SMOOTHSTEP'
    for i,v in enumerate([split.outputs['X'],.735,.814,.006,1.387] if rear else [split.outputs['X'],.139,.327,.007,1.12]):L(v,mask.inputs[i])
    b=bsdf(m)
    a=tree.op('MULTIPLY',b.inputs['Emission Color'].links[0].from_socket,mask.outputs[0],'折射',-186,1084)
    L(a,b.inputs['Emission Color'])
def pole_returns(tube,n):
    silver.assign(tube,BAR)
    keys=[]
    for f in frames():
        angle=n*path.PITCH+path.camera_pose(f)[3]
        lock=val([(1144,.246),(1149,.207),(1156,-.097),(1166,-.347),(1181,-.36)],path.clock(f))
        turn=cos(rad(angle-223.))
        width=lock-.114*turn-.143*sin(.461*n+.57)
        g=gain(n,f,BAR)
        keys.append((f,(g,width,g,1.)))
    key(tube,'color',keys)
def coat():
    topcoat()
    silver.materials()
    specs=[(BAR,.203,.841,.273,.206,74.,1.127,.429),
           (TIP,.146,.911,.213,.073,43.,.947,.611),
           (RETURN,.127,.871,.234,.051,39.,1.01,.614),
           (EDGE0,.581,.836,.246,.036,116.,1.,.719),
           (GRIP,.325,.877,.236,.047,84.,.91,.476),
           (CAST,.097,.776,.282,.063,26.,.883,.363),
           (VANE,.134,.817,.253,.076,54.,1.18,.707),
           (PAPER,.617,.279,.316,.071,71.,.98,.856),
           (FILM,.016,.234,.446,.061,52.,1.,.731),
           (SHADE,.267,.761,.266,.07,75.,.791,.347)]
    for name,t,b,h,r,y,u,v in specs:
        m=silver.pearl(mat(name,t,b,h,r,y,grain=.831),u,v)
        if name==VANE:directional(m,True)
        if name in (TIP,RETURN):wire_finish(m,name==RETURN)
        if name!=BAR:continue
        # The upper end stays less hot than the base as the arms unfurl.
        n=Nodes(m.node_tree);L=n.link;op=n.op
        tex=n.add('ShaderNodeTexCoord','锥管局部坐标',-1567,851)
        split=n.add('ShaderNodeSeparateXYZ','沿棱',-1311,921);L(tex.outputs['Generated'],split.inputs[0])
        g=n.add('ShaderNodeMapRange','根部反光',-1089,1131)
        for i,q in enumerate([split.outputs['Z'],.129,.809,1.161,.933]):L(q,g.inputs[i])
        bs=bsdf(m);old=bs.inputs['Emission Color'].links[0].from_socket
        a=op('MULTIPLY',old,g.outputs[0],'斜面',-298,714)
        # The crystalline finish fractures the long reflected strip into
        # patches in object space, so the rough areas turn with the tube.
        tex0=n.add('ShaderNodeTexNoise','电镀片',-1479,351)
        L(tex.outputs['Object'],tex0.inputs['Vector'])
        L(16.73,tex0.inputs['Scale']);L(4.3,tex0.inputs['Detail']);L(.743,tex0.inputs['Roughness'])
        w=n.add('ShaderNodeMapRange','破碎反光',-1172,348)
        for j,z in enumerate([tex0.outputs[0],.266,.793,.396,1.746]):L(z,w.inputs[j])
        L(op('MULTIPLY',a,w.outputs[0],'锌镀层',-43,376),bs.inputs['Emission Color'])
        directional(m)
    bsdf('Prism detail').inputs['Emission Strength'].default_value=.021
def gate(n,f):
    angle=n*path.PITCH+path.camera_pose(f)[3]
    fall=cos(rad(angle-209.))
    # This is a hard lighting cut across the moving metal, not an opacity animation.
    sun=smooth(-.061,.414,fall)
    rim=smooth(-.174,.173,fall)
    roll=.771+.244*cos(.734*n+1.213-.049*(path.clock(f)-1144.))
    return sun,rim,roll
@lru_cache(None)
def gain(n,f,kind):
    sun,rim,roll=gate(n,f)
    v=smooth(-35.,-4.,n)
    front=smooth(-16.,6.,n)
    toe=.237+.763*v
    kick=(.53+.47*roll)*sun*(.184+.816*toe)
    x=cos(rad(n*path.PITCH+path.camera_pose(f)[3]-187.))
    glint=max(0.,cos(n*.747-.173*(path.clock(f)-1144.)))**5
    u=path.travel(n,f)
    if kind==BAR:
        slide=val([(1144,.723),(1147,.819),(1151,.923),(1155,1.017),(1181,1.065)],path.clock(f))
        slide*=val([(1144,.111),(1153,.29),(1156,.611),(1164,.81),(1181,1.)],path.clock(f)) if n==8 else 1.
        beam=smooth(.187,.681,cos(rad(n*path.PITCH+path.camera_pose(f)[3]-178.)))
        return .00111+(1.54-.158*u)*(.56+.447*roll)*sun*toe*slide+.076*rim*front+.013*glint*(1.-beam)
    if kind==TIP:
        west=smooth(-.09,.53,x)
        return .004+(.681+.52*roll)*(1.-.19*west)*(.411+.738*v)*(.137+1.351*u)
    if kind==EDGE0:return .002+(.009+.786*glint)*(.377+.642*v)+4.031*kick
    if kind==GRIP:return .006+.461*kick+.156*rim+.139*glint
    if kind==CAST:return .002+.241*kick+.047*rim+.081*glint
    if kind==VANE:return .001+1.98*kick+.19*rim+.061*glint+.147*sun
    if kind==PAPER:return .003+.374*glint+3.71*sun*(.811+.159*v)+.14*rim
    if kind==FILM:return .002+.007*kick
    if kind==SHADE:return .003+1.595*smooth(-.033,-.699,x)
    return .0
def frames():
    return range(G.lo-1,G.hi+2)
def rows(n,kind,scale0=1.):
    return [(f,gain(n,f,kind)*(scale0(f)if callable(scale0)else scale0))for f in frames()]
def assign(o,n,kind,k=1.):
    silver.assign(o,kind);silver.response(o,rows(n,kind,k))
    return o
def lamps(s):
    p=group('左侧窗 / 跟随机位',c=G.lights)
    for f in frames():rotate(p,(f,(0.,-path.camera_pose(f)[3],0.)))
    def bar(name,at,end,watts,w,h):
        return area(name,at,end,watts,w,h,p)
    bar('西侧大灯',(-4.31,-1.718,2.083),(-1.359,-.066,1.313),278.,.324,2.319)
    bar('光槽',(-1.584,-3.719,.726),(-2.874,1.571,.0),92.,.063,2.19)
    bar('后逆光',(-2.541,3.447,.542),(-2.44,.019,.691),346.,1.267,.293)
    bar('银边',(-5.613,-.789,-1.317),(-3.113,.238,-.874),144.,2.173,.417)
    bar('东侧窗口',(4.281,1.326,2.137),(2.617,-1.271,2.241),63.,.129,.832)
    bar('反射点',(2.16,-1.411,-3.194),(1.274,.833,-1.137),24.5,.113,.639)
    bar('轮毂上沿',(-1.133,-2.431,1.229),(-.393,-.914,.421),34.,.144,.893)
    bar('白字条形灯',(1.35,1.638,3.351),(.79,-.42,1.764),161.,.227,1.53)
    bar('边缘高光',(2.83,3.018,-1.184),(1.943,.017,-.78),61.,.129,.744)
    # Small strip just grazing the edges of the secondary, unlit run.
    bar('后排折边',(7.691,2.704,2.143),(5.947,4.148,1.73),48.,.451,2.134)
