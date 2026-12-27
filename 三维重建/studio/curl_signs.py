"""Two winding runs of enameled blades, sliding sign hardware and the return throat."""
from curl_cast import path
from street_forge import *
import street_silver as silver
from curl_layout import *
def facepaint():
    for k,v in [('白边',.247),('箭头',.31),('旧字',.247),('冷边',.144),('标尺',.527)]:
        m=mat('弯道  /  '+k,v,.439,.311,.057,119.,grain=.86)
        silver.pearl(m,.911,.936)
def travel(o,grey):
    silver.response(o,grey)
    return o
def flare(i,f,front):
    h=math.exp(-((f-1110.21-.19*(i-8))/.841)**2)
    echo=math.exp(-((f-1111.1-.333*i)/1.971)**2)
    z=smooth(1113.,1118.,f)
    strand=math.exp(-((i-1.27*(f-1112.))*.414)**2)
    if front:
        early=h*math.exp(-((i-8)/8.)**2)*.414
        edge=.116+(2.377+.731*cos(i*.44))*z+1.47*strand+1.91*early+.392*echo
        arrow=.054+.101*z+.143*strand+.44*early+.137*echo+1.247*z*math.exp(-1.273*i*i)
        edge*=(.791+1.176*smooth(1118.,1127.,f))*math.exp(-.0927*max(0.,i-8.));arrow*=math.exp(-.131*max(0.,i-4.))
        return edge*(1.+.427*math.exp(-((i-1.31*(f-1111.))/2.51)**2)),arrow*((.891 if i else 1.087)+.247*cos(i*.64))
    wave=max(.0,math.cos(.456*i-.91*(f-1110.)))**4
    base=.021+.171*wave+.076*echo
    edge=2.334*base+3.671*h+1.71*echo+.819*math.exp(-((i-9.-(f-1112.)*1.019)/3.1)**2)
    ink= .176+h*2.317+.374*echo+(.317+.434*wave)*math.exp(-.113*(f-1110))
    blip=math.exp(-.131*(f-1110.)**2)*math.exp(-.006*(i-9.)**2)
    fog=math.exp(-.283*max(.0,i-14.-.321*(f-1110.)))
    age=val([(1110,1.037),(1113,.641),(1116,1.269),(1119,.761),(1122,.38),(1127,.101)],f)
    return (1.677*edge+3.194*blip)*fog*(.217+.783*age),(1.047*ink+.317*blip)*fog*age
def blade(i,host):
    w=.507;h=.293+.011*cos(.39*i)
    a=group('近牌转轴  /  %02d'%(i+1),p=host,sz=.081)
    q=group('交通箭头  /  %02d'%(i+1),(.367,0.,.0),p=a,sz=.041)
    pc=[(k,*flare(i,k,1))for k in range(1109,1129)]
    edge=[(k,y)for k,y,z in pc];ink=[(k,z)for k,y,z in pc]
    box('镍背板',(0,0,0),(w,.017,h),LUG,.0065,q,seg=3)
    plate('珐琅',rounded(w-.009,h-.009,.014,4),.008,'背光牌面',q,pos=(0,-.011,0.),b=.0019)
    travel(rim('反光边线',(0.,-.017,0.),w-.029,h-.022,.014,.0047,'弯道  /  白边',q,N=5),edge)
    shape=[(-.229,-.081),(.022,-.081),(.022,-.106),(.166,.0),(.022,.106),(.022,.081),(-.229,.081)]
    travel(plate('箭头',shape,.0027,'弯道  /  箭头',q,pos=(0,-.017,.0),b=.0008),ink)
    if i<10:
        patch=group('标牌存根  /  '+str(i),(.037,-.02,.0),(0.,-13.4,0.),q,sz=.039)
        for v in range(9):
            box('剥落的标记',(.0091*v-.061,-.0003,.019*cos(v*1.71)),(.0047+.002*cos(v),.0007,.091+.021*cos(v*2.)),MASK,.00026,patch)
        type3('印章','M',(-.17,-.02,.013),.046,MASK,'FiraSans-Bold',q,depth=.0004)
    for k in [-1,1]:
        rod('压片',(-.376,.038,.061*k),(-.043,.014,.061*k),.017,CASE,10,q)
        cyl('冲孔螺帽',(-.224,-.017,.081*k),.0073,.011,ZINC,8,q,(90.,0.,0.))
    return a
def inside(i,host):
    q=group('街名转轴  /  %02d'%(i+1),p=host,sz=.082)
    a=group('内圈  /  %02d'%(i+1),(.616,.0,0.),p=q,sz=.08)
    w=1.164;h=.303
    pc=[(k,*flare(i,k,0))for k in range(1109,1129)]
    edge=[(k,y)for k,y,z in pc];ink=[(k,z)for k,y,z in pc]
    box('牌托',(.0,.0,.0),(w,.019,h),LUG,.006,a)
    box('底漆',(.0,-.015,.0),(w-.011,.013,h-.009),MASK,.004,a)
    tr=travel(rim('内圈反光边',(.0,-.021,.0),w-.024,h-.019,.017,.0051,'弯道  /  冷边',a,N=3),edge)
    tx=type3('街道标识','GREENE ST',(.011,-.023,-.014),h*1.103,'弯道  /  旧字','FiraSans-Bold',a,stretch=.934,tracking=1.131,depth=.0011)
    travel(tx,ink)
    rail=rod('小支架',(-.891,.039,0.),(-.234,.021,0.),.036,LUG,12,a)
    return q
def rack(lens,host,i):
    front=blade(i,host)
    for f in range(1109,1129):
        a,b,k=path(lens,i,f)
        outer=shoulder(i,f)
        theta=outer[2]+90.
        angle=val([(1110,19.),(1113,21.),(1116,36.),(1119,43.7),(1123,50.),(1127,54.3)],f)
        lag=val([(1110,-17.),(1113,-14.),(1119,-4.),(1127,7.)],f-.66*i)
        bearing=mix(angle,theta+lag+9.,smooth(0.,8.,i))
        yaw=val([(1111,-21.),(1115,-8.),(1119,7.),(1122,15.),(1127,31.)],f-.63*i)+22.*smooth(5,19,i)
        small=smooth(1110.13+.137*i,1112.+.137*i,f)
        off=smooth(.0,7.,i)
        if i:
            b=lens.ray(f,outer[0]+20.+off*8.,outer[1]-4.,min(1.37+.104*i,b.y-.217*off))
        loc(front,(f,b-V((.0,.017,.0))))
        rotate(front,(f,(0.,bearing,yaw)))
        scale(front,(f,(1.021+.133*small-.171*smooth(1121.,1127.,f)-off*.116,1.,1.037+.159*small-off*.307)))
def tunnel(lens,hub):
    section('23    ·    灯廊内圈  /  街名与反光边')
    inner=group('内圈螺旋',p=hub,sz=.116)
    for i in range(31):
        arm=inside(i,inner)
        arm2=inside(i+4,inner) if i<26 else None
        r=alloy_beam('背夹杆',inner,'灯阵暗部',N=10)
        for f in [1109,1111,1113,1115,1117,1119,1121,1123,1125,1127,1129]:
            shift=val([(1110,155.),(1113,68.),(1117,12.),(1119,0.),(1123,-23.),(1127,-44.)],f)
            tilt=val([(1110,-17.),(1113,-8.),(1119,0.),(1127,3.)],f)
            t=rad(226.3-i*4.01+tilt*.297)
            radius=374.+.86*i
            x=1114.+radius*cos(t)+shift-29.*(1.-smooth(1113.,1119.,f))+23.*smooth(1115.,1123.,f)
            y=469.+573.*sin(t)-.377*shift
            theta=math.degrees(t)-180.+tilt*.347
            depth=4.973+.147*i
            p=lens.ray(f,x,y,depth)
            loc(arm,(f,p))
            pitch=24.861+24.137*math.sin(.329*i-.301*(f-1110.))+10.*(1.-smooth(1111.,1116.,f))
            rotate(arm,(f,(8.,theta+.37*tilt+.71*i,pitch)))
            if arm2:
                d=depth+1.438
                loc(arm2,(f,lens.ray(f,x+47.+15.*sin(i*.438-.441*(f-1111.))-i*.631,y+13.,d)))
                rotate(arm2,(f,(21.,theta-.619*tilt,pitch-19.-i*.217)))
                scale(arm2,(f,(1.091,1.,1.017)))
            lower=lens.ray(f,x+313.*sin(t),y-396.*cos(t),depth+1.786)
            curve_pose(r,p+V((0,.189,0)),lower,f,.076)
    section('24    ·    内壁  /  镍边深层')
    for i in range(46):
        v=group('环内反光板  /  %02d'%i,p=hub)
        box('背影',(.413,.0,0.),(.941,.037,.336),'灯阵暗部',.005,v)
        r=rim('金属弧圈',(.413,-.023,.0),.936,.313,.014,.0083,'弯道  /  旧字',v,N=3)
        travel(r,[(1110,3.331),(1114,.287),(1119,.192),(1123,.071),(1127,.043)])
        h=alloy_beam('折返立杆',hub,LUG,N=9)
        for f in [1110,1113,1116,1119,1123,1127]:
            shift=val([(1110,156.),(1113,67.),(1119,.0),(1127,-36.)],f)
            theta=240.-3.721*i+.393*(f-1110.)
            t=rad(theta)
            x=1158.+404.*cos(t)+shift;y=429.+467.*sin(t)
            d=8.041+.0047*i*i
            a=lens.ray(f,x,y,d)
            b=lens.ray(f,x+311.*sin(t),y-462.*cos(t),d+2.283)
            loc(v,(f,a));rotate(v,(f,(24.,theta-180.,23.+i*.931)))
            curve_pose(h,a+V((0,.147,0)),b,f,.081)

def lamellae(lens,hub):
    section('22    ·    拱廊的压边与逆向标')
    for j in range(6):
        s=group('螺旋层  /  %02d'%(j+1),p=hub)
        for i in range(35):
            p=group('螺旋牌  /  %02d'%i,p=s,sz=.033)
            w=.596+.064*j;h=.348
            box('交叠牌背',(.041,.0,0.),(w,.017,h),'背光牌面',.007,p)
            r=rim('卷起的细边',(.041,-.013,.0),w-.017,h-.014,.021,.00427,'弯道  /  白边',p,N=4)
            tr=[]
            for f in range(1109,1130,2):
                shift=val([(1110,160.),(1113,79.),(1117,21.),(1119,.0),(1123,-24.),(1127,-39.)],f)
                a=228.-3.61*i-.31*(1119.-f)
                t=rad(a)
                x=1146.+(388.+12.91*j)*cos(t)+shift+18.*smooth(1112.,1117.,f)-20.*smooth(1119.,1125.,f)
                y=476.+514.*sin(t)-.233*shift
                dep=2.56-.179*j+.046*i
                point=lens.ray(f,x,y,dep)
                loc(p,(f,point))
                rotate(p,(f,(8.,a-180.+.661*j,65.7+i*.294+j*2.46+4.11*sin(i*.231-.26*(f-1110.)))))
            for f in range(1109,1129):
                head=3.317*math.exp(-((f-1110.37-.063*(i-13.))/1.411)**2)
                pulse=math.exp(-((i-11.-(f-1112.)*1.14-1.28*j)/4.1)**2)
                tr.append((f,(.076+head*1.513+1.797*pulse+.241*smooth(1116.,1126.,f))*math.exp(-.277*max(0.,i-17.))))
            travel(r,tr)
    for i in range(8):
        q=group('反向指示牌 %02d'%i,p=hub)
        t=sign('背面街标',(.394,.0,.0),.847,.254,'BROADWAY',q,0.,mode='street',tag=False)
        for tag in ['Lip','Street name']:silver.accent(t,tag,'弯道  /  冷边',[(1110,.004),(1116,.004),(1121,.012),(1127,.018)])
        for f in range(1109,1129,2):
            dx,dy,k=shoulder(i,f)
            x=dx-46.;y=dy-18.
            dep=1.344+.351*i
            loc(q,(f,lens.ray(f,x,y,dep)))
            rotate(q,(f,(12.,k-89.,37.+3.*i-2.*(f-1117.))))
def needles(lens,hub):
    section('25    ·    横过弯道的镍边')
    for i in range(25):
        u=i/24.
        m=group('内层铬条 %d'%i,p=hub,sz=.057)
        w=.79+.21*sin(u*6.76)
        plate=box('招牌边沿',(w*.5,0,0),(w,.007,.074),'灯阵暗部',.003,m)
        a=rod('侧向快门',(0.,-.006,.034),(w,-.006,.034),.0054,'弯道  /  白边',8,m)
        b=rod('边线',(w,-.006,.034),(w,-.006,-.037),.0041,'弯道  /  旧字',8,m)
        sl=[]
        for f in range(1109,1129):
            q=.087*(f-1116.)+u*1.13
            t=rad(217.-u*98.+(f-1119.)*1.261)
            shift=val([(1110,151.),(1113,68.),(1119,.0),(1127,-40.)],f)
            offset=1133.+(357.+7.*sin(24.*u))*cos(t)+shift
            y=476.+478.*sin(t)-shift*.363
            z=3.311+u*.876-2.083*smooth(1116.,1119.,f)
            loc(m,(f,lens.ray(f,offset-16.,y,z)))
            scale(m,(f,(.216+.784*smooth(1116.,1119.,f),1.,1.)))
            phase=math.exp(-((f-1119.-(u-.55)*5.)/1.189)**2)
            early=math.exp(-((f-1110.-u*1.711)/1.437)**2)
            r=math.degrees(t)-180.+9.91+u*2.41+6.*sin(q*11.)
            swipe=math.exp(-((u-.573)/.158)**2)
            rotate(m,(f,(36.,r,smooth(1113.,1127.,f)*28.+62.1-72.*phase*swipe+11.1*cos(u*15.4))))
            sl.append((f,(.041+.121*max(0.,sin(q*7.17))**4+1.621*early+3.147*phase*swipe)*math.exp(-4.731*max(0.,u-.66))))
        travel(a,sl);travel(b,[(f,v*.619)for f,v in sl])
