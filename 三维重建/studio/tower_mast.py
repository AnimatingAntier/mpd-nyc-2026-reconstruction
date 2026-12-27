"""37 / Helical racks, independent traffic signal hoods and geared street lamps."""
from corona import *
from tower_motion import *
from signals import shade
from math import pi
def collar(o,r=.126,m=CASE):
    cyl('滚轴套',(0,0,0),r,.187,m,24,o,b=.007)
    for side in [-1,1]:
        cyl('限位圈',(0,0,.092*side),1.034*r,.015,EDGE,24,o,b=.002)
        box('回转耳片',(0,side*r,0),(.117,.071,.115),ZINC,.009,o)
        cyl('调节销',(0,side*r,0),.022,.143,STEEL,6,o,(0,90,0))
def rail(mast):
    section('10    ·    升降主柱与回旋缆线')
    cyl('钢柱',(0,0,0),.106,7.822,ZINC,32,mast,b=.007)
    for j in range(-4,6):
        k=group('塔段 '+str(j),(.003,-.007,j*.626),p=mast)
        collar(k,.12,LUG)
        box('方架',(.154,.068,.252),(.243,.248,.428),ALLOY,.018,k)
        box('配电箱盖',(.154,-.061,.252),(.221,.017,.41),CASE,.007,k)
        for b in [-1,1]:
            for z in [.082,.413]:cyl('门扣',(.154+b*.086,-.078,z),.012,.022,EDGE,6,k,(90,0,0))
        o=group('铰座',(0,0,.311),p=k,rot=(0,0,24.*j))
        curve('回线',[(.13,.047,.118),(.176,0,.132),(.263,-.1,.067),(.281,-.14,-.134),(.158,-.062,-.157),(.118,-.017,-.12)],.009,BLACK,o,soft=True)
    for j in range(6):
        a=group('走线',p=mast,rot=(0,0,60.*j))
        cyl('竖线',(.149,0,0),.0091,6.83,BLACK,10,a)
        for z in range(-2,4):box('束环',(.124,0,z+.27),(.083,.027,.03),EDGE,.001,a)
    for j in [-1.,1.]:
        x=.104+j*.195
        cyl('升降导杆',(x,.026,0.),.028,6.83,EDGE,14,mast)
        for i in range(8):
            z=.7*i-2.07
            rod('铰座',(x,0,z),(0,-.041,z-.189),.023,ALLOY,13,mast)
def helix_leds(p,m):
    key0=('Honeycomb',m)
    if key0 not in G.mesh:
        vs=[];fs=[]
        step=.0269
        for i in range(-6,7):
            for j in range(-6,7):
                x=step*(i+(j%2)*.5);z=step*j*.8660254
                if x*x+z*z>.13**2:continue
                base=len(vs);r=step*(.347+.052*cos(i*54.7+j*.195))
                for ring in range(2):
                    for h in range(10):
                        ang=math.tau*h/10
                        vs.append((x+r*(1.-.246*ring)*cos(ang),-.004*ring,z+r*(1.-.246*ring)*sin(ang)))
                for h in range(10):fs.append((base+h,base+(h+1)%10,base+10+(h+1)%10,base+10+h))
                fs.append(tuple(range(base+10,base+20)))
        G.mesh[key0]=meshdata('独立光珠',vs,fs,m,smooth=False)
    return create('蜂窝发光点',G.mesh[key0],(0,-.004,0),p=p)
def cowl(p):
    """Extruded visor, with a shallow lower jaw instead of a flat cut-off."""
    vs=[];fs=[];n=64
    for j in range(n):
        a=math.tau*j/n
        x,z=cos(a),sin(a)
        dist=.273*min(1.,max(.26,.66+.68*z+.15*x*x))
        for r,y in [(.15,0),(.154,-dist+.009),(.154,-dist),(.148,-dist),(.145,-dist+.009),(.144,0)]:
            vs.append((x*r,y,z*r))
    for j in range(n):
        jj=(j+1)%n
        for k in range(5):fs.append((6*j+k,6*jj+k,6*jj+k+1,6*j+k+1))
    return mesh('弧口遮光筒',vs,fs,'黑色遮光罩',p,(0,-.007,0),smooth=True)
def louvers(p,index):
    """A pair of adjustable elliptical leaves couple to the relay spindle.
    Vertex motion stays within the circular channel, clear of the LED heads.
    """
    for side in [-1,1]:
        n=48
        vs=[];faces=[];bow=[]
        for j in range(n+1):
            a=math.radians(-90.+j*180./n)
            v=.136*sin(a)
            edge=math.sqrt(max(0.,.136**2-v*v))
            inner=-.059+1.174*abs(v+.031)+.082*max(0.,(-v-.032)/.074)
            if index in (-1,0):inner-=.034*math.exp(-((v-.049)/.066)**2)
            for k in range(2):
                start=.992*edge if k==0 else edge
                vs.append((side*start,-.015-.001*side,v))
                bow.append((side*(min(edge,max(-edge,inner)) if k==0 else edge),-.015-.001*side,v))
            if j:faces.append((2*j-2,2*j-1,2*j+1,2*j))
        a=mesh('联动遮光叶  /  '+('左' if side<0 else '右'),vs,faces,'内遮光叶',p)
        a.shape_key_add(name='全开');b=a.shape_key_add(name='遮光行程')
        for j,pos in enumerate(bow):b.data[j].co=pos
        path=[(1186+q,val(RELAY,1186+q)+37.12*index) for q in range(39)]
        # A moving V in the visor cuts into the LED disc. The contact
        # interval has a slightly different preload on each relay.
        bias={-1:.097,0:.139,1:.156,2:.141}.get(index,0.)
        power=[(f,min(1.,bias+val([(-5.,0.),(1.,.009),(10.,.164),(18.,.39),(29.,.617),(43.,.863),(58.,.991),(95.,1.)],-side*yaw))) for f,yaw in path]
        if side>0 and index in (-1,0):
            power=[(f,min(1.,v+val([(1186,.041),(1192,.086),(1198,.021),(1205,.132),(1213,.014),(1225,0.)],f))) for f,v in power]
        key(b,'value',power)
def tricolor(o,lit=2,m='Silk dot',full=True,index=None,visor=1.):
    box('铸铝灯箱',(0,.192,-.332),(.353,.251,.992),CASE,.052,o,seg=4)
    box('后盖',(0,.314,-.332),(.314,.048,.923),IRON,.032,o)
    for i in range(3):
        z=(i-2)*.332;u=group('灯罩与发光面 '+str(i),(0,0,z),p=o,sz=.067)
        if index is not None and i!=lit:
            u.rotation_euler.z=rad(-41.-11.1*(index+1))
            u.location.x=-.029-(1-i)*.024
            u.location.y=-.024
        box('分段面框',(0,.071,0),(.357,.089,.336),LUG,.037,u,seg=4)
        cyl('蜂窝背衬',(0,.023,0),.145,.042,'Insulator',38,u,(90,0,0),b=.004)
        torus('电木压条',(0,.003,0),.141,.008,BLACK,36,u,(90,0,0),s=5)
        sleeve=cowl(u);sleeve.scale.y=visor
        if index is not None and i!=lit:
            shell=sleeve.data;shell.materials.append(material('铁筒磨砂'))
            for j0,poly in enumerate(shell.polygons):
                if j0%5 in (0,1) and (j0//5<=14 or j0//5>=52):poly.material_index=1
        if i==lit:
            helix_leds(u,m)
            if index is not None:louvers(u,index)
        elif full:helix_leds(u,GLASS)
        for j in [-1,1]:
            cyl('十字帽钉',(.151*j,.024,.119),.0072,.019,EDGE,9,u,(90,0,0))
            box('箱沿锁扣',(.176*j,.063,-.017),(.018,.084,.089),STEEL,.003,u)
    for j in [-1,1]:
        z=.537*j-.332
        cyl('行程销',(0,.167,z),.041,.143,ZINC,12,o)
        rod('连接弯头',(0,.173,z),(0,.415,z),.029,ALLOY,12,o)
    rod('串联排架',(0,.403,-.91),(0,.403,.251),.033,IRON,14,o)
def signals(mast):
    section('11    ·    信号灯螺旋滑架')
    mat('黑色遮光罩',.038,.53,.424,.033,31.,grain=.53)
    lip=emit('铁筒磨砂',.013,.181,.399,.614)
    power(lip,(1186,.016),(1194,.024),(1203,.067),(1214,.051),(1225,.012),(1253,.011))
    if hasattr(lip.cycles,'emission_sampling'):lip.cycles.emission_sampling='NONE'
    mat('内遮光叶',.009,.22,.508,.015,52.,grain=.37)
    spindle=group('信号灯  /  螺旋总座',(-.037,-.178,0),p=mast,sz=.204)
    for f,angle,z in RELAY:
        loc(spindle,(f,(-.037,-.178,z/PX)))
        rotate(spindle,(f,(0,0,angle)))
    for i in [-2,-1,0,1,2]:
        u=group('信号灯站  /  %02d'%(i+3),(0,0,-.271*i),(0,0,i*37.12),spindle)
        collar(u,.114,CASE)
        rod('悬臂',(0,-.034,0),(0,-.367,0),.032,ALLOY,14,u)
        beam('夹座',(0,-.207,.11),(0,-.207,-.431),.069,.044,LUG,.005,u)
        a=group('透镜朝向 %02d'%(i+3),(0,-.547,0),(2.,0,0),u)
        for f,angle,z in RELAY:
            yaw=angle+i*37.12
            shift=val([(1186,22.),(1194,13.),(1205,2.),(1215,-6.),(1226,-11.)],f)
            dx=(shift-8. if i==-1 else shift-1. if i==0 else 5.6 if i==1 else -4.72)/PX
            t=rad(yaw)
            dz=val([(1186,23.),(1196,-3.),(1209,1.),(1226,-5.)],f) if i==0 else (8 if i==1 else -6 if i<0 else 0)
            dz+=val([(1186,-5),(1191,-5),(1198,6),(1205,8),(1217,3)],f) if i>=0 else val([(1197,13),(1204,24),(1218,12)],f)
            loc(a,(f,(dx*cos(t),-.547-dx*sin(t),-dz/PX)))
            rotate(a,(f,(10.9,0,-yaw*.581+2.7)))
        m=emit('继电器   /   %02d'%(i+3),4.13,.33,.491,.21)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        if i==-1:power(m,(1186,.002),(1195,.002),(1197,2.88),(1200,4.146),(1217,5.01))
        elif i==2:power(m,(1186,2.97),(1197,3.09),(1199,.89),(1201,.012),(1203,.002),(1253,.001))
        else:power(m,(1186,4.27),(1190,5.28),(1196,4.97),(1209,4.93),(1226,4.771))
        tricolor(a,2 if i!=-2 else -1,m,index=i,visor=.842 if i!=-2 else .49)
    return spindle
def opposite(mast):
    section('12    ·    侧向灯罩和电缆')
    back=group('背光侧排架',(.294,.16,0),p=mast,sz=.167)
    for i in range(4):
        body=group('横置灯罩 '+str(i+1),(.187,0,-.934+1.026*i),(0,-.32*i,97.+(i-2)*10.3),back)
        rod('臂柱',(-.221,0,0),(.332,0,0),.042,ZINC,17,body)
        tricolor(body,2 if i==3 else -1,'Dot',False,visor=.627)
    for f,k,z in [(1186,-21.,-.47),(1204,-14.,-.376),(1229,-5.8,-1.07),(1253,3.1,-1.53)]:
        loc(back,(f,(.254,.113,z)));rotate(back,(f,(0,0,k)))
    # The lateral signal bank moves on a second rack. Its lit rear caps stair-step
    # upwards behind the route arrows. Every cap and shade can be repositioned.
    gauge=group('侧盒  /  传感器',(-.619,-.279,.01),p=mast,sz=.14)
    left=[(1186,838,214,-3.6),(1191,834,272,-3.),(1196,836,337,-2.8),(1204,840,434,-1.6),(1211,841,526,-1.),
          (1217,843,584,.6),(1223,841,628,2.7),(1236,845,698,6.2),(1253,852,761,8.4)]
    for f,x,y,k in left:
        loc(gauge,(f,stroke(x-1047.,-67.,y-val(AIM,f)-8.)));rotate(gauge,(f,(0,0,k)))
    mat('侧灯箱  /  铸铁',.089,.637,.497,.048,49.,grain=.65)
    alloy=emit('侧灯箱  /  磨砂',.113,.126,.531,.451)
    power(alloy,(1186,.031),(1195,.028),(1200,.047),(1209,.091),(1216,.051),(1234,.022),(1246,.018))
    pearl=emit('回光面  /  电镀',.207,.657,.452,.519)
    power(pearl,(1186,.019),(1195,.026),(1199,.035),(1205,.097),(1212,.164),(1219,.177),(1225,.173),(1232,.266),(1249,.423))
    if hasattr(pearl.cycles,'emission_sampling'):pearl.cycles.emission_sampling='NONE'
    mat('侧罩  /  短筒',.051,.61,.413,.068,58.,grain=.497)
    for i in range(3):
        o=group('横向回光灯  /  '+str(i+1),(.166*i,.172*i,.164*i),p=gauge,sz=.111)
        box('气密锁座',(.201,.0,-.429),(.154,.316,1.21),alloy,.043,o,seg=4)
        for j in range(4):
            z=-.31*j
            m=pearl if not j else alloy
            box('回光室',(.037,.0,z),(.261,.241,.273),m,.046,o,seg=6)
            if j==0:
                cyl('横置灯柱',(-.073,.017,z),.125,.181,pearl,32,o,(0,90,0),.014)
                for t in range(8):
                    rod('光栅',(-.092,-.132,z+(t-4)*.029),(.126,-.132,z+(t-4)*.029),.0013,CASE,5,o)
            else:
                h=group('阴影筒',(.076,-.054,z),(0.,0.,-84.-7.9*i),o)
                shade0=cyl('遮光檐',(0,-.105,0),.133,.238,'侧罩  /  短筒',32,h,(90,0,0),.011)
                cyl('暗面',(0,-.226,0),.125,.006,BLACK,30,h,(90,0,0))
                torus('喇叭口',(0,-.226,0),.128,.004,EDGE,32,h,(90,0,0),s=5)
                for d in [-1,1]:cyl('紧固键',(d*.143,-.101,0),.013,.044,ZINC,8,h,(0,90,0))
        rod('托架',(.071,.14,-.01),(.313,.451,-.401),.047,ZINC,14,o)
    rod('横置桥架',(-.081,.117,-.161),(.77,.397,-.161),.043,IRON,14,gauge)
    return gauge
def lamps(mast):
    section('13    ·    三臂路灯与滑环')
    sockets=[]
    for j in range(3):
        n='%02d'%(j+1)
        axis=group('路灯 '+n+'  /  旋进轴',p=mast,sz=.196)
        collar(axis,.16)
        for f,_ in LAMP:
            yaw,z=lamp_pose(j,f)
            loc(axis,(f,(0,0,z/PX+.058)))
            rotate(axis,(f,(0,0,yaw)))
        # The pivot, elbow and head share a fixed radial throw.
        R=ARM_REACH/PX
        arm=group('长臂 '+n,p=axis)
        x1=R-.434
        curve('弧光杆 '+n,[(.105+t*(x1-.105),0,.066*sin(pi*t)-.118*(1.-t)**2)for t in np.linspace(0.,1.,17)],.026,CASE,arm,soft=True)
        curve('内衬铜线 '+n,[(.105+t*(x1-.105),.012,.066*sin(pi*t)-.118*(1.-t)**2-.029)for t in np.linspace(0.,1.,17)],.006,BLACK,arm,soft=True)
        box('臂托',(.219,0,-.053),(.293,.113,.262),LUG,.014,arm)
        for j0 in [-1,1]:cyl('臂夹',(.243,0,.021+j0*.058),.019,.147,EDGE,6,arm,(90,0,0))
        beam('三角撑',(.147,0,-.251),(.717,0,.004),.034,.026,STEEL,.002,arm)
        for d in [-.04,.016]:cyl('灯头螺扣',(x1+d,0,0),.041,.061,ZINC,22,arm,(0,90,0),.002)
        glass=lens_material('棱镜光源  /  '+n,.086)
        a=1205+10*j
        power(glass,(a,.144),(a+2,.937),(a+4,12.726),(a+8,13.611),(a+15,17.92),(1253,13.081))
        import tower_cobra
        lam=tower_cobra.fixture(n,j,arm,(R-.129,0,.063),glass,a)
        sockets.append(lam)
    return sockets
