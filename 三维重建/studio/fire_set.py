"""05 • East stair, west landing and optical survey.
The world origin is at the seam between the east wall and the cheek brace.
The trams, head and enclosure have independent motion relative to that seam.
All trajectories are sparse object keys in the source clock.
"""
from rig import *
from rack_drive import spline,smooth_keys

# Frame, yaw, look-up, roll, focal length (1920 gate), registration x y depth,
# front edge east, near corner west, transformer door and emergency lamp.
KEY=[
(187,-39.86,22.5,-.87,2876,1394,602,9.63,1038,486,597,363,1577,520,1549,51),
(191,-40.0,22.94,-.85,2876,1400,634,9.31,1033,513,584,333,1591,524,1565,52),
(195,-40.12,23.48,-.82,2876,1408,660,9.01,1026,533,575,308,1605,531,1578,54),
(199,-40.2,24.03,-.81,2876,1414,685,8.78,1020,554,568,289,1616,535,1591,59),
(204,-40.37,24.53,-.76,2876,1417,707,8.55,1012,573,562,265,1621,538,1599,65),
(210,-40.83,25.10,-.72,2876,1412,726,8.29,1004,590,557,244,1615,542,1599,74),
(216,-41.30,25.68,-.66,2873,1404,740,8.11,995,603,555,231,1605,544,1593,81),
(223,-41.65,26.41,-.58,2871,1393,752,7.94,984,615,553,220,1593,545,1583,85),
(230,-41.93,27.04,-.56,2871,1382,762,7.83,972,624,553,214,1580,544,1572,85),
(239,-42.27,27.52,-.55,2870,1367,771,7.73,954,633,553,211,1565,541,1559,81)]

A=SimpleNamespace()
def layout(f):
    if f<187:
        return tuple(2.*a-b for a,b in zip(KEY[0][1:],spline(KEY,187+187-f)))
    if f>239:
        return tuple(2.*a-b for a,b in zip(KEY[-1][1:],spline(KEY,239+239-f)))
    return spline(KEY,f)
def frame_keys():return (185,187,191,195,199,204,210,216,223,230,239,241)
def lens(f):
    az,el,roll,fp,u,v,d,*_=layout(f)
    a=rad(az);e=rad(-el)
    forward=V((sin(a)*cos(e),cos(a)*cos(e),-sin(e)))
    q=forward.to_track_quat('-Z','Y')@Quaternion((0.,0.,1.),rad(roll))
    x=q@V((1.,0.,0.));y=q@V((0.,1.,0.))
    eye=-forward*d+x*((960.-u)*d/fp)+y*((v-433.5)*d/fp)
    return eye,forward,x,y,fp
def pick(f,u,v,*,Y=None,d=None):
    eye,z,x,y,fp=lens(f)
    ray=z+x*((u-960.)/fp)+y*((433.5-v)/fp)
    if Y is not None:d=(Y-eye.y)/ray.y
    if d is None:raise ValueError('set the construction plane or the depth')
    return eye+ray*d
def solve(name,func,p=None):
    q=group(name,p=p)
    loc(q,*[(f,func(f,*layout(f)[7:])) for f in frame_keys()])
    smooth_keys(q)
    return q
def survey(name,obj,handles,Y,p=None):
    """Animate a local joint through a measured mechanical path. Y may be
    constant in the parent frame or its own track."""
    rows=[]
    for f in frame_keys():
        atframe(f)
        m=p.matrix_world if p else Matrix.Identity(4)
        u,v=spline(handles,f)
        pt=pick(f,u,v,Y=m.translation.y+(Y(f) if callable(Y) else Y))
        rows.append((f,m.inverted()@pt))
    o=obj or group(name,p=p)
    if obj:o.parent=p
    loc(o,*rows);smooth_keys(o)
    return o
def placement():
    c=G.cam
    for f in frame_keys():
        a,e,r,F,x,y,D=layout(f)[:7]
        camera(a,-e,1920.*D/F,u=x/1920.,v=y/867.,roll=r,dist=D,frame=f)
    smooth_keys(c);smooth_keys(c.data)
    section('01    ·    整体与墙体    /    Blocks')
    A.east=group('东楼 · 主立面')
    A.front=solve('东侧 · 主平台滑座',lambda f,u,v,*a:pick(f,u,v,Y=-.082),A.east)
    A.west=solve('西楼 · 近端平台',lambda f,u,v,x,y,*a:pick(f,x,y,Y=4.74))
    A.door=solve('配电箱 · 底架',lambda f,u,v,h,k,x,y,*a:pick(f,x-4.,y-2.,Y=-.361)+V((0.,.182,0.)),A.east)
    A.lamp=solve('灯箱 · 基准',lambda f,*p:pick(f,p[-2],p[-1],Y=-.211)+V((0.,.127,0.)),A.east)
    A.paint=group('墙画 · 旧漆层',(.744,-.019,1.043),p=A.east)
    A.far=group('西楼 · 墙体',(.49,2.09,-.33),p=A.west)
    A.handrail=group('前沿 · 栏杆',p=A.front)
    A.scans=group('下层 · 测绘原点',(-.52,.657,-.303),p=A.front)
    atframe(216)
def material_set():
    mat('Ditch',.008,.065,.658,.356,24.5,grain=.828)
    mat('Grit',.208,.138,.642,.58,13.2,grain=.87)
    mat('Spalling',.182,.144,.597,.611,12.2,grain=.912)
    mat('Limestone',.264,.061,.651,.624,12.6,grain=.947)
    mat('Ash wet',.098,.26,.548,.483,15.,grain=.88)
    mat('Gasket',.021,.534,.326,.036,22.6,grain=.78)
    mat('Fire iron',.089,.84,.281,.102,38.,grain=.58)
    mat('Lacquer wire',.078,.64,.247,.054,13.,grain=.68)
    mat('Zinc sheet',.271,.889,.221,.063,28.,grain=.548)
    mat('Flint',.021,.784,.312,.119,26.,grain=.769)
    mat('Marker soot',.01,.051,.663,.22,15.,grain=.76)
    mat('Washed ink',.159,.114,.628,.461,13.,grain=.947)
    mat('Rising damp',.088,.167,.549,.154,18.,grain=.772)
    mat('Handpaint',.038,.231,.475,.198,27.,grain=.725)
def landing():
    s=rig('05  •  消防梯与追踪线',187,239,60,.00167,83)
    s['grain']=.858;s['glare']=.828;s['vignette']=.226;s['contrast']=1.184
    s.render.motion_blur_shutter=.302
    s.cycles.adaptive_min_samples=9
    s.cycles.adaptive_threshold=.038
    custom(s,'exposure',(186,-1.18),(188,-.998),(193,-.446),(200,-.294),(211,-.208),(218,-.263),(229,-.367),(240,-.512))
    material_set();placement()
    from fire_iron import architecture
    from fire_electric import circuits
    from fire_light import lighting
    from fire_pens import drafting
    from fire_scope import sensors
    architecture(A)
    circuits(A)
    lighting(A)
    from fire_mill import mill
    mill(A)
    from fire_surface import patina
    patina()
    separations(A)
    drafting(A)
    sensors(A)
    for f,n in [(187,'开门光'),(190,'钢板短闪'),(193,'追踪'),(197,'第一次跨接'),(200,'下层分解'),
                (204,'接通霓虹'),(211,'反相'),(215,'复位'),(218,'电弧'),(222,'消隐'),(231,'末段')]:mark(f,n)
    finish(frame=216)

def separations(S):
    """Real subpixel coverage for the two walls, cabinet, grilles, tubes and lamp.
    Object indices stay editable. No cryptomatte ID or pixel mask is baked in.
    """
    layers=['Cast','Air','Grid','Ray','Fleck','Press']
    for label in layers:
        a=G.scene.view_layers[0].aovs.add();a.name=label;a.type='VALUE'
    palette={}
    for obj in G.scene.objects:
        if obj.type not in ('MESH','CURVE','FONT'):continue
        chain=set();z=obj
        while z is not None:chain.add(z);z=z.parent
        if S.cab in chain:n=3
        elif S.fixture in chain:n=6
        elif S.hand in chain:n=5
        elif S.front in chain or S.flight in chain:n=4
        elif S.far in chain:n=2
        elif S.east in chain:n=1
        else:n=0
        obj.pass_index=n
        if n:
            for m in obj.data.materials:
                if m:palette.setdefault(m,set()).add(n)
    for m,numbers in palette.items():
        nodes=m.node_tree.nodes;wire=m.node_tree.links.new
        info=nodes.new('ShaderNodeObjectInfo');info.location=(310,-620);info.label='05 · Object passes'
        for idx,n in enumerate(sorted(numbers)):
            test=nodes.new('ShaderNodeMath');test.operation='COMPARE'
            test.location=(551.,-380.-181.*idx);test.inputs[1].default_value=float(n);test.inputs[2].default_value=.125
            wire(info.outputs['Object Index'],test.inputs[0])
            out=nodes.new('ShaderNodeOutputAOV');out.aov_name=layers[n-1]
            out.location=(786.,-381.-181.*idx);wire(test.outputs[0],out.inputs['Value'])
