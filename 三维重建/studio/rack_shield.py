"""The pressed reflector behind the logotype. Machined return flanges,
a bowed nickel field and two separately sprung clamp plates. The gate
opens relative to the two travelling shafts, before the inset is caught.
"""
from rig import *
from rack_drive import mech,spline
from rack_fold import refs
from rack_carriage import optical
from scribe import pen

def satin():
    m=mat('内弧反光板 · 退火镍',.136,.86,.341,.032,81.,grain=.434)
    n=m.node_tree.nodes;l=m.node_tree.links;b=bsdf(m)
    def node(t,x,y):
        a=n.new('ShaderNode'+t);a.location=(x,y);return a
    tc=node('TexCoord',-1020,-390);split=node('SeparateXYZ',-807,-407)
    l.new(tc.outputs['Generated'],split.inputs[0])
    ramp=node('ValToRGB',-611,-374);r=ramp.color_ramp
    r.elements[0].position=0.;r.elements[0].color=rgb(.081)
    r.elements[1].position=1.;r.elements[1].color=rgb(.88)
    for t,c in ((.089,.023),(.397,.013),(.653,.026),(.896,.298),(.963,.44)):
        v=r.elements.new(t);v.color=rgb(c)
    r.interpolation='B_SPLINE'
    l.new(split.outputs['Y'],ramp.inputs[0]);l.new(ramp.outputs[0],b.inputs['Emission Color'])
    power(m,(1606,.0),(1609,.239),(1612,.831),(1615,.887),(1618,1.431),(1623,.884),
          (1628,.891),(1649,.814),(1663,.517),(1675,.0))
    return m

def build(cases):
    section('37    ·    退火镍挡板    /    Shield')
    tray=group('贴合座 · 对心',p=mech('MOTION     /     machine'))
    def cam(f,d):
        _,n,s,m,r=refs(f)
        # The long top shaft and the rising rack have unequal throw.
        y1=n+19.
        y2=spline([(1573,1251.),(1604,877.),(1607,649.),
            (1610,567.),(1613,534.),(1617,502.),(1623,503.),(1631,495.),(1645,485.),(1678,482.)],f)[0]
        y2=max(y1+12.,y2)
        z=d-1.813;sc=z/24.
        return m,(y1+y2)*.5,z,(.291,-.311,.034),(sc*r/394.,sc*(y2-y1)*.01,sc)
    optical(tray,cases,cam)
    leaf=group('挡板 · 左右展开',p=tray)
    # Travel is uniform in depth, telescopic across the open gap.
    scale(leaf,(1573,(.0001,.0001,.0001)),(1605,(.0001,.0001,.0001)),(1607,(.11,.032,.51)),
          (1609,(.592,.651,.756)),(1611,(.936,.971,.94)),(1613,(1.,1.,1.)),(1622,(1.,1.,1.)))
    z=satin()
    def t(x):return .0039*x*x
    # Cross section is slightly crowned. Each of the two parts is a solid.
    for sx,name in ((-1.,'W'),(1.,'E')):
        side=group('反光侧板 · '+name,p=leaf);side.scale=(sx,1.,1.)
        us=[.063,.144,.191,.273,.38,.571,.902,1.359,1.97,2.483,2.733,2.876,3.112,3.294,3.344]
        def hi(x):return .518+.0171*x*x-.781*max(.0,x-2.691)-.036*max(0.,.34-x)
        def lo(x):return -.437+.01*x*x+.46*max(.0,x-2.815)
        def p(x,y):return (x,y,.039-t(x)-.264*y*y)
        vv=[];faces=[]
        for i,x in enumerate(us):
            for y in [lo(x),lo(x)+.024,lo(x)*.41,.021,hi(x)*.52,hi(x)-.011,hi(x)]:
                vv.append(p(x,y))
            vv.extend([(x,hi(x),-.185-t(x)),(x,lo(x),-.185-t(x))])
            if i:
                for k in range(9):
                    a=i*9+k;q=i*9+(k+1)%9
                    faces.append((a-9,a,q,q-9))
        faces+=[tuple(range(9)),tuple(reversed(range(len(vv)-9,len(vv))))]
        panel=mesh('镍面 · '+name,vv,faces,z,p=side,smooth=True)
        panel.visible_glossy=False;panel.visible_diffuse=False;panel.visible_shadow=False
        for i,(a,b) in enumerate(zip(us[:-1],us[1:])):
            rod('锁口 · '+name,p(a,hi(a)),p(b,hi(b)),.008,STEEL,9,side)
        edge=[p(x,hi(x))for x in us]
        pen('上沿反射 · '+name,side,[edge[:4],edge[4:11],edge[10:]],
            [(1607,.0),(1610,.146),(1612,.391),(1615,.38),(1618,.401),(1623,.265),
            (1631,.292),(1642,.312),(1663,.307)],1.174,channel='shield',memory=2,fade=.177,loss=.329,style='lathe')
        # L-shaped inner angle sits along the aperture, behind the frame.
        gusset=group('挡板束角 · '+name,p=side)
        q=[(3.39,.053),(2.72,.642),(3.316,.642),(3.74,.249),(3.774,-.493),
           (2.863,-.436),(3.292,-.196),(3.39,-.078)]
        plate('包角 · '+name,q,.094,BLACK,gusset,(0.,0.,-.182),(-90.,0.,0.),.006)
        for x,y in ((3.416,.417),(3.614,-.291)):
            cyl('屏座螺栓',(x,y,-.094),.037,.067,IRON,8,gusset,b=.002)
        # Small registration ridges trail the clamp as the shaft descends.
        pen('内角线 · '+name,gusset,[[(2.782,.491,.081),(3.233,.111,.079)],[(3.389,-.099,.073),(3.287,-.194,.071)]],
           [(1609,.0),(1612,.078),(1618,.121),(1623,.054),(1649,.038)],1.437,channel='shield',memory=1,fade=.187)
    catches(cases)

def catches(cases):
    """Short hinges below the lower axle. Their top edges catch the
    backlight as the axle reaches the mechanical stop."""
    def seat(f,d):
        _,top,bottom,x,reach=refs(f)
        z=d-2.204
        return x,bottom+21.,z,(.0,.0,.041),z/24.*(reach/411.)
    joint=group('下轴 · 斜座',p=mech('MOTION     /     machine'))
    optical(joint,cases,seat)
    m=emit('顶边 · 反光质感',0.,.062,.441,.41)
    power(m,(1611,.02),(1616,.049),(1621,.128),(1629,.149),(1644,.168),(1660,.181),(1667,.084))
    for sx,lab in ((-1.,'W'),(1.,'E')):
        side=group('滑动肘窝 · '+lab,p=joint)
        scale(side,(1573,(sx*.0001,.0001,.0001)),(1608,(sx*.001,.001,.036)),
              (1611,(sx*.591,.351,.437)),(1614,(sx,.881,.922)),(1617,(sx,1.,1.)))
        scissor=group('浮动肘窝 · '+lab,p=side)
        rotate(scissor,(1607,(73.,19.,.0)),(1614,(35.,5.,-.4)),(1622,(9.,3.,-.521)),(1641,(1.,1.,.0)))
        path=[(.119,.0),(.546,.032),(1.107,.06),(1.921,.023),(2.243,-.004),
            (2.312,-.479),(1.384,-.551),(1.31,-.427),(.638,-.482),(.11,-.264)]
        piece=plate('滑动翼缘 · '+lab,path,.09,m,scissor,(.0,.0,-.179),(-90.,0.,0.),.008)
        piece.visible_glossy=False;piece.visible_shadow=False
        shelf=[(2.739,-.454),(3.165,-.061),(4.208,-.172),(4.591,-.285),
            (4.386,-.397),(3.729,-.424),(3.046,-.457)]
        piece=plate('斜板 · '+lab,shelf,.09,m,scissor,(.0,.0,-.139),(-90.,0.,0.),.007)
        piece.visible_glossy=False;piece.visible_shadow=False
        tooth=group('斜板活动栓'+lab,p=side)
        loc(tooth,(1609,(.196,-.021,.071)),(1616,(.104,.0,.061)),(1621,(.039,-.019,.067)),(1629,(.0,-.016,.068)))
        for dx in (-.009,.018):
            rod('啮合边',(.953,-.706+dx,.06),(1.968,.037+dx,.063),.011,STEEL,9,tooth)
        p=lambda a,b,c=-.073:(a,b,c)
        keys=[(1610,.0),(1613,.127),(1616,.243),(1619,.283),(1624,.329),(1630,.422),(1645,.316),(1662,.217)]
        pen('凹处亮边 · '+lab,scissor,[[p(.119,.0),p(.546,.032),p(1.107,.06),p(1.38,.056)],
           [p(1.491,.062),p(2.243,-.004),p(2.312,-.479)],
           [p(2.739,-.454),p(3.165,-.061),p(4.208,-.172),p(4.591,-.285)],
           [p(4.478,-.343),p(3.729,-.424),p(3.046,-.457),p(2.739,-.454)]],keys,1.383,channel='shield',memory=3,fade=.186,style='lathe')
        pen('浮动销 · '+lab,tooth,[[p(.976,-.689),p(1.181,-.533)], [p(1.52,-.271),p(1.889,-.023)],
            [p(1.639,-.176),p(1.888,-.03),p(1.929,.023)]],[(t,v*(.151 if sx<0 else .795))for t,v in keys],1.684,
            channel='shield',memory=2,fade=.576,loss=.478,style='lathe')
        shaft=group('紧固螺母 · '+lab,p=side)
        loc(shaft,(1612,(.151,.214,.126)),(1619,(.059,.216,.13)),(1629,(.043,.218,.117)))
        for j in range(3):
            cyl('拉丝轴盖',(.045*j,.0,.0),.163,.037,IRON,18,shaft,(.0,90.,.0),.008)
        pen('螺母切痕 · '+lab,shaft,[[p(.051*i,.0),p(.051*i,-.132),p(.051*i+.02,-.18)]for i in range(3)],
             [(t,v*.731)for t,v in keys],1.783,channel='shield',memory=2,fade=.218,style='lathe')
