"""46 · Polished inspection scoops and stepped shutters on the west carriage.
The housing swivels on its valve, with the same optical return as the rail tips.
Dimensions are in metres. Each slot and catchlight is a separate object.
"""
from rig import *
from rack_drive import part,spline,keypose
from scribe import pen

# Roll and throw of the first reflector plus pitch of its neighbours.
CAM=[
 (1584,384.,184.,39.,179.,-6.7,1.03),
 (1586,438.,148.,33.,169.,-3.4,1.018),
 (1587,471.,131.,30.,163.,-1.8,1.011),
 (1588,497.,112.,28.,159.,-.4,1.),
 (1589,520.,93.,23.,162.,.9,.988),
 (1590,537.,76.,17.,165.,2.8,.98),
 (1591,551.,58.,10.,176.,4.5,.957),
 (1592,560.,41.,6.,188.,5.4,.926),
 (1593,569.,28.,3.,202.,6.,.902),
 (1594,579.,10.,0.,209.,8.,.9),
 (1596,589.,-29.,-4.,162.,11.,.88),
 (1598,601.,-52.,-4.,141.,13.,.86),
 (1601,615.,-77.,11.,120.,15.,.8),
 (1604,636.,-139.,12.,82.,18.,.723),
 (1607,650.,-340.,12.,62.,19.,.63)]
def cant(j,p):
    arm=group('反光杯转臂 · W%02d'%j,p=p)
    poses=[]
    for f in range(1584,1608):
        atframe(f);cm=G.cam.matrix_world;par=p.matrix_world
        x,y,dx,dy,roll,s=spline(CAM,f)
        # Lower inspection heads retract below the common rear rail.
        tail=max(j-1,0);t=smooth(1588,1594,f)
        x+=dx*j+tail*(2.+18.*t)
        y+=dy*j-tail*(4.+t*59.)-tail**2*(2.+4.*t)
        depth=-(cm.inverted()@par.translation).z-1.192-.162*j
        center=par.inverted()@(cm@V(((x-960)*depth/2400,(433.5-y)*depth/2400,-depth)))
        angle=Euler(angles((5.+4.*j,-13.+1.2*j,-roll-2.9*j)))
        R=par.to_quaternion().inverted()@cm.to_quaternion()@angle.to_quaternion()
        # A parallel linkage holds the outer edge at near constant apparent width.
        hw=depth/2400.*s*(1.-.039*j)
        old=par.to_scale()
        sz=V((hw/old.x,hw/old.y,hw/old.z))*150.
        poses.append((f,center,R,sz))
    keypose(arm,poses)
    return arm

def scoop(j):
    prefix='检视灯 W%02d · '%j
    arm=cant(j,part(j,'W'))
    def pt(x,y,z=0.):return (x/150.,-y/150.,z/150.)
    def metal(o):
        o.visible_diffuse=False;o.visible_glossy=False;o.visible_shadow=False
        return o
    # A deep, gently curled return on a relieved strip. The front lip is
    # tapered in both directions. Two narrow black tabs divide its aperture.
    outer=[(-39,16,-9),(-29,9,-6),(-16,3,-3),(-3,.04,0),(7,-.3,1),(15,1,1.8),(23,6,2.7),(27,14,3),(26,24,4),(20,44,1),(6,69,-3),(-10,86,-9)]
    inner=[(-36,21,-13),(-28,20,-7),(-16,19,-3),(-4,19,-1),(5,20,0),(8,21,1),(9,22,1),(9,23,1),(8,28,1),(4,46,-2),(-3,66,-6),(-10,86,-9)]
    a=[];b=[]
    for i in range(78):
        t=(len(outer)-1)*i/77.
        def arc(data):
            st=[(k,*v) for k,v in enumerate(data)]
            return pt(*spline(st,t))
        a.append(arc(outer));b.append(arc(inner))
    mat0=emit(prefix+'拉丝铬',.0,.146,.31,.86)
    power(mat0,(1584,.0),(1587,.0),(1588,.19 if j<3 else .05),(1590,.116 if j==0 else .02),(1593,.049),(1595,.067),(1601,.028),(1605,0.))
    metal(mesh(prefix+'曲面',a+b,[(i-1,i,i+78,i+77) for i in range(1,78)],mat0,p=arm,smooth=True))
    for z in (0,1):
        x=-11.-11.3*z
        metal(rod(prefix+'遮片 %d'%z,pt(x,-4,6),pt(x-5.,29,7),.011,BLACK,10,arm))
    for i in range(4):
        y=23.3+i*6.81
        metal(rod(prefix+'调角横片 %d'%i,pt(-33.+i*2,y,8),pt(3.-i,y+1.2,4),.0094,IRON,10,arm))
    metal(rod(prefix+'背架',pt(-24.,17.,-16.),pt(-55.,68.,-46.),.047,IRON,14,arm))
    # Segmented edge return. Four previous exposures survive in the emulsion,
    # so the lit part piles up only when it moves across the gate.
    energy=[
      (1.055,.963,.902,.697,.45),
      (.961,.747,.667,.412,.134),
      (1.079,.286,.315,.28,.17),
      (1.068,.168,.162,.159,.067),
      (1.014,.146,.143,.126,.046),
      (.737,.12,.115,.066,.037)]
    keys=[(1587.48+.045*j,0.)]+[(1588+q,energy[q][j]) for q in range(6)]+[
        (1594,(.967,.21,.125,.104,.082)[j]),(1596,(1.14,.58,.18,.085,.053)[j]),
        (1599,(.771,.62,.124,.064,.0)[j]),(1601,(.38,.26,.0,.0,.0)[j]),(1604,0.)]
    def strip(x,y):return a[x:y]+b[x:y][::-1]
    pen(prefix+'上唇',arm,[strip(0,9),strip(11,16),strip(18,77)],keys,
        fill=True,style='glint',channel='scoop',memory=4,fade=(.649 if not j else .388),loss=(.811 if not j else .57),falloff=1.09)
    pen(prefix+'杯底',arm,[strip(28,77)],[(t,g*.432) for t,g in keys],fill=True,
        style='glint',channel='scoop',memory=3,fade=.51,loss=.79,falloff=.932)
    pen(prefix+'叶片',arm,[[pt(-40.,23.+i*8.,11),pt(-20.+3.9*i,19.+i*8.,8)]
                      for i in (1,2,3)]+[[pt(25.,15.,0.),pt(47.,11.,-8.)]],
        [(t,g*.156)for t,g in keys],1.19,style='glint',memory=2,fade=.341)
    # Small gaps between neighbouring louvers prevent a continuous band
    # when several consecutive reflections overlap on the glass.
    holes=[]
    for k in range(3):
        x=-26+k*6.47
        holes.append([pt(x,16+5*k,11),pt(x-2.,36+k*3.9,9),pt(x+1.2,33.+k*4.,7)])
    pen(prefix+'偏转片',arm,holes,[(t,g*.643) for t,g in keys],fill=True,style='glint',memory=3,fade=.638,loss=.798)
    if j<2:
        # An offset sliver becomes visible past the closing shutter at the cut.
        pen(prefix+'副窗',arm,[[pt(-7,125,9),pt(19,119,16),pt(21,128,15),pt(-5,131,7)],[pt(34,121,16),pt(40,120,18),pt(46,127,24),pt(47,145,22),pt(42,161,26),pt(31,137,23)]],
            [(1591,.0),(1592,.01),(1593,.94 if not j else .31),(1594,1. if not j else .6),(1596,.38),(1599,.0)],fill=True,
            style='glint',channel='scoop',memory=1,fade=.439,falloff=.814)
def new_heads():
    section('53    ·    反光杯与百叶    /    Shutters')
    for j in range(5):scoop(j)
    teeth()

def teeth():
    """The rolled rim passes over a comb. Each blade has its own catch."""
    from scribe import pin
    hub=bpy.data.objects['弧框支座 · south-east tangent']
    stop=group('折返栅 · 钢衬',p=hub)
    register=pin(stop,1592)
    rng=random.Random(243)
    for i in range(10):
        x=524.6-7.27*i+rng.random()*6.;y=10.6*i-6+rng.random()*9.
        r=10.+rng.random()*15.
        bars=register([[(x-r,y-1,.7),(x+6,y+6,.74)],[(x,y-3,.81),(x-1,y+9,.802)]])
        for k,(v,w) in enumerate(bars):
            bar=rod('折返栅 · 齿 %02d / %d'%(i,k),v,w,.012 if not k else .009,STEEL,8,stop)
            bar.visible_shadow=False;bar.visible_glossy=False
        teeth=register([[(x-1.,y+.6,.696),(x-2.91,y+7.2,.69),(x-1.72,y+8.6,.68),(x+1.73,y+3.19,.695)],
           [(x-r,y+2.,.698),(x-r*.44,y+4.,.691),(x-r*.52,y+2.49,.72)]])
        power=.64+rng.random()*.53
        pen('冲压钢片 · %02d'%i,stop,teeth,[(f,g*power*(1.-.078*i))for f,g in [
             (1585,0.),(1587,.16),(1588,.369),(1589,.135),(1591,.547),(1592,.68),(1593,.51),(1594,0.)]],
            fill=True,style='glint',memory=3,fade=.316,loss=.79)
    for j in range(4):
        pts=register([[(x-j*9-2*k, y-j*5+k*11,.85+.006*k)for k,(x,y) in
         enumerate([(486,-38),(462,6),(422,68),(399,87)])]])
        pen('反光衬 · %02d'%j,stop,pts,[(1585,0.),(1588,.089),(1590,.189),(1593,.308/(j+1)),(1594,0.)],1.681+j*.317,memory=1,fade=.281)
