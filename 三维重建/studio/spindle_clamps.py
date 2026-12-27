"""35 & 36 · The second pair of grips. Each follows the actual post and
receives a different flash from the slot behind the rotating blades.
"""
from street_forge import *
import spindle_path as path
import street_silver as silver
from spindle_metal import EDGE0,CAST,GRIP,FILM,BAR,frames,assign
def contact(n,f,j):
    t=path.clock(f)
    # Relative azimuth, angle to the far source and phase of the cam.
    phase=rad(n*path.PITCH+path.camera_pose(t)[3])
    v=cos(phase-rad(13.))
    z=smooth(-.42,.236,v)
    b=.147+.853*smooth(-31.,-11.,n)
    u=path.travel(n,t)
    phi=n*2.163+.211*(t-1144.)+j*2.497
    a=.087+.914*max(0.,cos(phi))**5
    return (.006+.107*b*(1.-z)+z*(.461+.539*u)*(.463+9.43*b*a))
def yoke(p,n):
    if n< -27:return
    # A lug on the dark face and a short chrome return. The two little
    # back plates give a glint on alternate turns of the rack.
    for j in range(2):
        land=(1.913 if j else 1.114)+.181*sin(n*2.41+j*1.71)
        q=group('压铸翼片 / %+d·%d'%(n,j+1),(.0,.0,land),p=p,sz=.061)
        face=plate('固定舌',[(-.119,-.049),(-.077,.069),(.119,.07),(.213,.017),(.147,-.027)],.016,CAST,q,pos=(0.,-.096,.0),b=.0029)
        rivet=cyl('抽芯销',(.143,-.117,.007),.017,.033,STEEL,8,q,(90.,0.,0.),.002)
        edge=rod('镀铬毛边',(-.061,-.11,.069),(.129,-.11,.069),.0074,EDGE0,7,q)
        tail=plate('掠射耳',[(-.032,.031),(.0,-.062),(.057,.003),(.071,.082)],.011,GRIP,q,pos=(.139,-.117,.003),b=.0021)
        body=rod('回勾',(.016,-.061,.036),(.206,-.011,.077),.019,CAST,9,q)
        glints=[];lip=[]
        for f in frames():
            t=path.clock(f)
            a=contact(n,f,j)
            glints.append((f,.003+.181*a))
            lip.append((f,a))
            yaw=5.71*sin(.24*(t-1144.)+n*1.37)+n*49.3+j*75.1
            rotate(q,(f,(.0,24.*cos(n*1.117+j*71.)-13.1*path.travel(n,t),yaw)))
        assign(body,n,CAST,.336)
        silver.response(face,glints)
        silver.response(edge,lip)
        silver.response(tail,[(f,.89*z)for f,z in lip])
def hinge(p,n):
    if n<-18:return
    shell=group('检修扣组 / %+d'%n,(.0,.0,.0),p=p,sz=.041)
    for j,s in enumerate([-1.,1.]):
        lug=box('前挡',(.091,.011,.183*s),(.023,.144,.049),GRIP,.006,shell)
        lid=rod('前挡插销',(.111,-.066,.144*s),(.111,-.066,.213*s),.0097,EDGE0,7,shell)
        response=[(f,contact(n,f,j+3))for f in frames()]
        silver.response(lug,[(f,g*.357)for f,g in response])
        silver.response(lid,response)
def iris(p):
    # A thin set of seven spring contacts skims the central black shutter.
    disk=group('旋转铜簧',(.0,-1.734,.0),p=p,sz=.103)
    for j in range(7):
        b=group('弧齿 %02d'%j,rot=(.0,51.42857*j,.0),p=disk,sz=.051)
        x=plate('三角压片',[(.136,.114),(.261,.029),(.487,.161),(.344,.154)],.0041,CAST,b,b=.001)
        l=rod('刃口',(.276,-.01,.046),(.486,-.01,.16),.0084,EDGE0,7,b)
        q=[(f,max(.0,cos(rad(51.42857*j+path.camera_pose(f)[3]-86.)))**8)for f in frames()]
        silver.response(x,[(f,.006+.79*h)for f,h in q])
        silver.response(l,[(f,.006+8.111*h)for f,h in q])
    for f in frames():rotate(disk,(f,(0.,7.+23.4*path.travel(0,f),.0)))
