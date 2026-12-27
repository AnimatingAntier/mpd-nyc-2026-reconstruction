"""02 / Back plates and lower walking line, on a second travelling rail.
The tube, sleeve, glass, shields, box and specular return are independent.
A right-angle pipe below each housing continues the wave under the lights.
"""
from rig import *
from walk_return import PATH
import walk_motif as motif
import walk_louvre as louvre
import walk_reflect
from walk_capstan import follow

def trim(p,j,h,m):
    # Folded side plate and stamped edge around the small terminal hatch
    q=group('Machine cover  /  折边挡板',(0.,.094,h),p=p)
    plate('Steel shroud',rounded(.322,1.063,.074,10),.15,'Backing sheet',q,b=.019)
    rim('Fold',(.0,-.079,.0),.297,1.038,.069,.009,'Mast collar',q)
    plate('Pressing',rounded(.241,.831,.054,8),.063,'Pencil enamel',q,(.009,-.088,.0),b=.014)
    for z in (-.378,.146):
        box('Access cover',(.012,-.13,z+.073),(.189,.019,.144),'Machine black',.009,q)
        rim('Recess',(.012,-.14,z+.073),.151,.108,.017,.0041,'Galvanised ridge',q)
    for a in (-1,1):
        for z in (-.384,.412):
            cyl('Rivet',(a*.126,-.08,z),.011,.015,'Walk pin',8,q,(90,0,0))
    for i in range(4):
        box('Punched vent',(.011,-.13,-.191+.034*i),(.148,.014,.014),'Press steel',.003,q)
    curve('Turned lower edge',[(-.154,0.,-.384),(-.154,0.,-.473),(-.139,.0,-.524),(-.078,.0,-.543),(.121,.0,-.543)],.013,m,q,res=2,soft=True)

def lift(p,j,glow):
    # The travelling shaft always remains upright; the shaped cover turns.
    t=group('Track follower %02d  /  回程滑车'%(j+6),p=p)
    track=[(f,x,y,z+louvre.shift(j,f)+(.093+.063*(j<0))*(1.-smooth(84.,91.,f))+.078*smooth(104.,110.,f)*(j in (0,1)),yaw)for f,x,y,z,yaw in PATH[j]]
    poses=list(follow(track))
    loc(t,*[(f,(x,y,.0))for f,x,y,z,yaw in poses])
    u=group('Lift %02d /  升降套筒'%(j+6),p=t)
    loc(u,*[(f,(0.,.0,z))for f,x,y,z,yaw in poses])
    swivel=group('Return gimbal %02d  /  回转盘'%(j+6),p=u)
    rotate(swivel,*[(f,(0.,0.,yaw-(17.86 if j<=0 else 13.6 if j<=2 else 4.1 if j<=3 else .0)))for f,x,y,z,yaw in PATH[j]])
    return t,u,swivel

def case(s,j,lit,shell,shade):
    r=group('Return line %02d   /   后排行人'%(16+j),(.0,.172,.243),p=s,sz=.14)
    r.scale=(.944,.737 if j>0 else .946,.99)
    r.location.y=.172*r.scale.y
    shell(r,True)
    for z in (.252,-.252):
        d=group('Static badge',(.0,-.173,z),p=r)
        shade(d,.226 if j<2 else .241,fall=.077)
        sign=motif.draw(d,'return',j,lit,False,n=15,diam=.341,static=True,w=.488)
        sign.location.x=-.021 if j<=-1 else -.004 if j<1 else -.022
        if j<=-2:
            loc(sign,(72,(-.151,.0,.0)),(78,(-.139,.0,.0)),(84,(-.07,.0,.0)),(89,(-.022,.0,.0)),(110,(-.036,.0,.0)))
            scale(sign,(72,(.021,1.,.889)),(78,(.051,1.,.835)),(84,(.491,1.,.946)),(89,(.9,1.,1.046)),(110,(.94,1.,1.047)))
        sign.scale.z=1.067
        sign.scale.x=.919 if j>=0 else .968
        louvre.adjust(j,d,lit,z)
        if j<=-2:
            for sign in [-1,1]:
                rod('Slit',(sign*.163,-.013,-.146),(sign*.163,-.013,.141),.01892,lit,14,d)
    louvre.shoulder(r,j)
    plate('Visor apron',rounded(.112,1.061,.04,8),.104,'Backing sheet',r,(-.26,-.121,.0),b=.021)
    for k in [-1,1]:
        curve('Lower cleat',[(k*.264,-.157,-.466),(k*.256,-.164,-.517),(k*.21,-.164,-.546),(0.,-.164,-.546)],.009,'Rim return',r)
        rod('Guard',(k*.284,-.114,-.46),(k*.284,-.114,.475),.013,'Galvanised ridge',12,r)
        cyl('Catch',(k*.284,-.114,-.41),.024,.071,'Hat brim',16,r)
    if j<=1:
        # Open the end of the lower arc: the aluminium dies catch the large
        # lamp at different positions as the slide tracks back.
        glow='Side return' if j<=-1 else 'Rim • aperture'
        curve('Formed shoe',[(x,-.141,z)for x,z in rounded(.56,1.065,.088,11)[24:]],.0149,glow,r)
        for zz in (-.531,-.572):
            box('Light stop',(.0,-.031,zz),(.436,.223,.039),glow,.018,r)
    # Narrow steel shoulder on the right of the casting.
    plate('Switchgear',rounded(.378,1.092,.094,7),.108,'Backing sheet',r,(0.,.208,-.006),b=.018)
    for z in [-.437,.391]:rod('Cleat',(-.238,.151,z),(.257,.151,z),.022,ALLOY,12,r)
    return r

def column(p,q,j):
    # The two racks pass each other, but their posts stay on different tracks.
    x=.081 if j>3 else -.163
    y=-.313 if j>=4 else .312
    r=.0851 if j>4 else .033 if j>1 else .021
    rod('Guide mast',(x,y,-3.32),(x,y,.247),r,'Machine black' if j>2 else 'Press steel',24,p,.007)
    rod('Drawn corner',(x-.04,y+.097,-3.29),(x-.04,y+.097,.231),.011,'Machine black',12,p)
    for z in (-.28,.019,.768):
        if z<.0 and j>5:continue
        cyl('Running collar',(x,y,z),r*1.119,.061,'Pencil enamel',20,q,b=.007)
        rod('Stud',(x,y,z),(0.,.074,z),.014,'Press steel',14,q)
    if j>=3:
        face='Pencil enamel' if j<=5 else 'Machine black'
        panel=plate('Switch cabinet guard',rounded(.152,1.212,.041,9),.146,'Mask • return' if j==3 else face,q,(-.043,-.203,.147),(0.,0.,54.),b=.019)
        plate('Flange',rounded(.072,1.14,.029,8),.023,'Pencil enamel',panel,(0.,-.079,.011),b=.009)
        rim('Anodised bead',(.0,-.094,.007),.068,1.136,.027,.0042,'Press steel',panel)
        for a0 in [-.466,-.423,.461]:
            cyl('Turn button',(.0,-.104,a0),.016,.011,'End stop',10,panel,(90,0,0))
        box('Guide vane',(x+.022,y+.028,-1.163),(.071,.032,3.129),'Machine black',.01,p)
        curve('Lip',[(x+r,y-.013,.289),(x+r,y-.013,-3.)],.004,'Mast collar',p)
        cord('Feeder',(x+.076,y+.016,.081),(x+.021,y-.018,-2.66),.271,.008,CABLE,p,-.053)
        cyl('Inspection collar',(x,y,-1.952),r+.005,.014,'Mast collar',18,p)
        for z in (-1.551,-1.663):cyl('Lock ring',(x,y,z),r+.006,.023,'Press steel',20,p)
    elif j>=-1:
        rod('Toe stay',(.089,.18,-2.864),(.089,.18,.217),.014,'Mast collar',10,p)
    if 1<=j<=3:
        x=.019;y=-.217+(.011 if j==3 else 0.)
        for y0,rad0 in [(y,.019),(y-.034,.008)]:
            rod('Power rail',(x,y0,-3.292),(x,y0,.161),rad0,'Pencil enamel',18,p)
        for z0 in (-.326,.734):
            rod('Yoke',(x,y,z0),(x,-.072,z0),.014,'Mast collar',14,q)
            cyl('Shoe',(x,y,z0),.038,.067,'Press steel',16,q,b=.004)
        if j>=2:
            plate('Post guard',rounded(.063,1.235,.023,9),.091,'Rim • aperture',q,(x,y+.031,.214),(0.,0.,54.),b=.013)
    if j<4:
        for wid,m in [(.024,'Pencil enamel'),(.0024,'Mast collar')]:
            d=.0 if wid>.02 else -.022
            pts=[(-.131,-.209+d,-.212),(-.131,-.209+d,-.321),(-.075,-.181+d,-.362),(.061,.022+d,-.453),(.193,.323+d,-.531)]
            curve('Knee / 弯头',pts,wid,m,q,res=2,soft=True)
    else:
        # Flat and tubular highlights under the backs form a broken rail.
        for k in [0,1]:
            z=-.341-.116*k+.022*max(0.,j-5.)
            path=[(-.122,-.217,z-.046),(.0,-.097,z-.036),(.154,.038,z-.013)]
            curve('Conduit',path,.034,'Mast collar',q,res=2,soft=True)
            curve('Silver facet',[(a+.022,b-.033,c-.004)for a,b,c in path],.0086,'Return rails',q,res=2,soft=True)
        rod('Elbow',(.137,-.097,-.237),(.1,-.099,-.531),.032,'Press steel',16,q)

def line(p,lit,shell,shade):
    louvre.make_steel()
    walk_reflect.nickel()
    for j in PATH:
        t,u,sw=lift(p,j,lit)
        column(t,u,j)
        walk_reflect.draw(t,u,j)
        if j<=3:
            case(sw,j,lit,shell,shade)
        else:
            trim(sw,j,.259,'Rim return' if j<8 else 'Mast collar')
            cap=group('Folding wing • 对折片',(.06,.151,.243),(0.,0.,-71.),p=sw)
            plate('Folded back',rounded(.413,1.039,.077,9),.148,'Pencil enamel',cap,b=.031)
            plate('Edge flange',rounded(.331,.918,.061,9),.061,'Backing sheet',cap,(0.,-.102,0.),b=.014)
            for z in [-.404,.409]:
                cyl('Slotted screw',(-.154,-.13,z),.013,.011,'Mast collar',12,cap,(90,0,0))
            curve('Return fillet',[(-.221,-.034,-.417),(-.203,-.034,-.511),(-.129,-.034,-.539),(.187,-.034,-.539)],.0091,'Rim return',cap,res=2,soft=True)
