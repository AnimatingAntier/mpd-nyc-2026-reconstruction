"""The uprights carry integral taper, mounting shoes, two pivoting
enameled plates and a hinged signal box, in separate object hierarchies.
"""
from street_forge import *
import spindle_metal as metalwork
import spindle_path as path
import street_silver as silver
from spindle_metal import assign,frames,BAR,EDGE0,TIP,GRIP,CAST,VANE,PAPER,FILM,SHADE

def shaft(p,n):
    # Height through the bayonet is 4 m before applying the deployment stroke.
    flare=.111
    tube=lathe('轧制锥形灯杆',(0.,0.,0.),[(flare,.001),(flare,.359),(.113,.386),(.109,.431),(.085,2.073),(.076,3.047),(.065,3.776),(.062,3.966),(.051,4.)],BAR,12,p,smooth=False)
    tube.scale.x=1.104+.0365*math.cos(n*2.231)
    tube.scale.y=1.073
    metalwork.pole_returns(tube,n)
    sa=box('方形卡座',(0.,0.,.061),(.328,.326,.471),CAST,.017,p)
    assign(sa,n,CAST,.731)
    w=box('顶板 / 冲压',(.0,.0,.317),(.311,.331,.069),EDGE0,.012,p)
    assign(w,n,EDGE0,.531)
    if n>-24:
        plate0=box('压铸亮面',(-.088,-.164,.229),(.157,.015,.272),BAR,.011,p)
        assign(plate0,n,EDGE0,.791)
        arr=box('凹槽',(-.146,-.18,.212),(.011,.021,.269),FILM,.002,p)
        assign(arr,n,FILM)
    box('内衬',(0.,0.,.077),(.312,.301,.247),LUG,.011,p)
    a=box('基板',(0.,0.,.307),(.361,.337,.056),GRIP,.007,p)
    assign(a,n,GRIP,.76)
    if n>-16:
        for j in [-1,1]:
            cyl('底板螺母',(.13*j,-.126,.277),.015,.024,EDGE,6,p)
            cyl('底板穿销',(.13*j,.126,.277),.017,.024,STEEL,8,p)
        for j in [0,1]:
            a=rad(-41.+41.*j)
            line=rod('金属拉线',(.117*sin(a),-.117*cos(a),.427),(.074*sin(a),-.074*cos(a),3.134),.00181,EDGE0,6,p)
            assign(line,n,EDGE0,.113 if j==1 else .487)
        wnd=group('铭牌',(0.,-.087,1.786),(0.,7.3,0.),p,sz=.039)
        box('窄贴纸',(0.,-.006,.0),(.079,.007,.121),'Sticker',.003,wnd)
        type3('批号','NYC',(.0,-.014,.019),.041,MASK,'FiraMono-Bold',wnd,depth=.0005)
        for j in range(4):box('条纹',(-.023+.0143*j,-.013,-.024),(.0043,.003,.041),MASK,.00081,wnd)
    for z,r in [(.411,.117),(.481,.116),(2.271,.091),(2.497,.083),(2.581,.082),(3.531,.072),(3.634,.073),(3.953,.069)]:
        q=cyl('压印环',(0.,0.,z),r,.021 if z<3. else .018,GRIP,12,p,b=.0033)
        assign(q,n,GRIP,.497+.191*sin(z*9.21))
def blades(rack,n):
    main=group('牌轴 / 单行道',p=rack,sz=.116)
    side=group('牌轴 / 街名',p=rack,sz=.082)
    detail=n>=-14
    primary=sign('单行纸釉',(.0,.114,.0),1.026,.209,'ONE WAY',main,0.,face=MASK,mode='oneway',tag=False)
    secondary=sign('街名牌',(.0,.12,.0),1.096,.191,'GREENE ST',side,0.,mode='street',tag=False)
    for i,q in enumerate((primary,secondary)):
        for o in q.children:
            if o.name.startswith(('Street name','Lip','Direction')):
                assign(o,n,PAPER,.487 if i else (1.31 if o.name.startswith('Lip') else .726))
            elif o.name.startswith(('Enamel','Label')):assign(o,n,FILM)
            elif o.name.startswith('Back'):assign(o,n,CAST,.31)
        for j in (-1.,1.):
            cyl('铆钉',(.489*j,-.032,.0),.008,.023,STEEL,8,q,(90,0,0))
    if n>=-15:
        right=group('交通符号 / 支点',(.061,.173,-.026),p=main,sz=.077)
        plaque=plate('接缝护板',[(-.242,-.137),(.0,-.217),(.214,-.127),(.237,.03),(-.113,.131)],.017,CASE,right,pos=(0.,.0,.0),b=.004)
        assign(plaque,n,CAST,1.113)
        torus('销口',(0.,-.017,.018),.029,.008,EDGE,12,right,(90,0,0),s=4)
    return main,side

def street_panel(p,n):
    # Recessed pedestrian direction sign above the fork.
    holder=group('行人牌支架',p=p,sz=.061)
    board0=box('告示牌',(.0,.0,.0),(.338,.028,.373),FILM,.011,holder)
    assign(board0,n,FILM)
    rim('搪瓷亮边',(0.,-.018,.0),.311,.345,.008,.009,EDGE0,holder)
    label=type3('信号标字','CROSS\nAT\nSIGNAL',(.0,-.022,.0),.092,PAPER,'FiraSans-Bold',holder,stretch=.921,depth=.00067,lead=.91)
    assign(label,n,PAPER,.57)
    assign(next(o for o in holder.children if o.name.startswith('搪瓷亮边')),n,PAPER,.74)
    return holder

def beak(p):
    """Rolled, arched signal visor. The underside turns under the rim."""
    pts=[];faces=[]
    for j in range(35):
        q=rad(-141.+282.*j/34.)
        x,z=.089*sin(q),.089*cos(q)
        reach=.239*(.496+.551*smooth(-.716,.076,cos(q)))
        for t,g in ((.0,1.),(-reach*.937,1.012),(-reach,1.014),(-reach+.007,.914),(-.005,.924)):
            pts.append((x*g,t,z*g))
        if j:
            for i in range(4):
                u=5*j+i;faces.append((u-5,u-4,u+1,u))
    return mesh('卷边罩檐',pts,faces,VANE,p,(.0,-.079,.0),smooth=True)
def signal(p,n):
    # Signal body centres and the two spaced suspension rods share one hinge.
    m=group('三位信号组',p=p,sz=.139)
    h=group('信号灯 / 摇臂',p=m,sz=.061)
    shell=box('控制器',(.0,.033,0.),(.133,.109,.587),CAST,.041,h,seg=3)
    assign(shell,n,CAST,.616)
    lid=box('侧向折边',(.0,-.029,.0),(.177,.061,.577),EDGE0,.014,h)
    assign(lid,n,EDGE0,.763)
    rim0=box('侧板',(.0,.013,.0),(.18,.085,.513),GRIP,.007,h)
    assign(rim0,n,GRIP,.741)
    if n>=7:
        # Folded rear door on the outermost rank. It traverses the field of the
        # inner lamps for a few frames at the centre of the rotation.
        xx=-.116 if n<=8 else .116
        length=val([(7.,.099),(8.,.254),(9.,.321),(10.,.424),(11.,.454),(12.,.46)],n)
        z=.663 if n<=9 else .713
        flag=box('背面防眩片',(xx,-.121,.0),(.023,length,z),FILM,.0067,h)
        assign(flag,n,FILM,.614)
        flag0=box('检修盖铸铁',(.128 if xx>0 else -.128,-.114,-.031),(.012,length*.873,z*.75),CAST,.003,h)
        assign(flag0,n,CAST,.465)
        for j in (-1,1):
            edge=rod('防眩片折边',(xx,-.121-length*.5,j*.5*z),(xx,-.121+length*.5,j*.5*z),.0081,EDGE0,6,h)
            assign(edge,n,EDGE0,.236)
        if n>=8:
            dull=box('接线盖',(.118,-.131,.173),(.024,.141,.073),CAST,.009,h)
            assign(dull,n,CAST,.446)
            corner=box('固定插销',(.136,-.151,.173),(.025,.067,.043),EDGE0,.004,h)
            silver.response(corner,[(f,.031+6.43*smooth(1147.,1157.,path.clock(f)))for f in frames()])
            for k in range(3):
                fastener=box('搭扣',(.144,-.227+.093*k,-.26),(.017,.041,.063),GRIP,.005,h)
                silver.response(fastener,[(f,.029+.287*max(0.,cos(k*2.74+n*3.49-.13*(path.clock(f)-1144.)))**4) for f in frames()])
            for k in range(2):
                rib=rod('面板竖筋',(.14,-.214+.148*k,-.183),(.14,-.214+.148*k,.257),.0034,GRIP,5,h)
                assign(rib,n,GRIP,.574)
    for axis in (-1.,1.):
        strip=rod('折边',(axis*.059,-.059,-.292),(axis*.059,-.059,.292),.0093,EDGE0,7,h)
        assign(strip,n,EDGE0,.723)
    for j in (-1,0,1):
        z=.191*j
        a=group('信号 / %d'%(2-j),(.0,-.037,z),p=h,sz=.041)
        plate0=box('边框',(0.,-.036,.0),(.181,.059,.189),CAST,.014,a,seg=3)
        assign(plate0,n,CAST,.437)
        cyl('深色透镜',(0.,-.068,.0),.078,.024,GLASS,28,a,(90,0,0),.006)
        ring=torus('镍环',(.0,-.081,.0),.081,.0054,EDGE0,26,a,(90,0,0),s=5)
        assign(ring,n,EDGE0,.617)
        vis=beak(a)
        assign(vis,n,VANE,1.041+.138*j)
        lip=rod('外缘镀铬',(.091,-.066,-.091),(.091,-.066,.091),.0062,EDGE0,6,a)
        assign(lip,n,EDGE0,.514)
        if n>-9:
            insert=cyl('布光罩',(.0,-.084,0.),.063,.014,'Insulator',20,a,(90.,0.,0.),.003)
            for k in (-1,1):cyl('角销',(.088*k,-.064,.081),.006,.021,EDGE,6,a,(90,0,0))
    beams=[]
    visors=[a for a in h.children if a.name.startswith('信号 / ')]
    for j in (-1,1):
        lug=cyl('封头',(.0,.037,.313*j),.058,.034,GRIP,12,h)
        assign(lug,n,GRIP)
        bars=alloy_beam('信号灯横撑',m,EDGE0,N=9)
        assign(bars,n,EDGE0,.668)
        beams.append(bars)
        a=cyl('抱带',(.0,.0,.291*j),.097,.027,GRIP,14,m,b=.003)
        assign(a,n,GRIP,.417)
    import spindle_clamps
    spindle_clamps.hinge(h,n)
    return m,h,beams,visors
def service(p,n):
    shaft(p,n)
    return blades(p,n),signal(p,n),street_panel(p,n) if n in (-17,-15,-12,-11,-9,-5,-2,-1,2,4,6,9,10,11) else None
def pose(hardware,f,n,length,width,rise,reach,extent):
    (main,side),(housing,basket,beams,visors),notice=hardware
    t=path.clock(f);u=path.travel(n,t)
    rel=rise/length*4.
    q=.711+.026*cos(n*.718)
    if n==7:q=.701
    if n==-3:q=.678
    if n>=8:q-=.149+.0175*sin(.71*n)
    pos=rel*q
    # Plate pivots rotate in opposite directions as they unnest.
    yaw0=val([(1144,53.),(1149,48.),(1156,33.),(1164,29.),(1185,23.)],t)+11.4*sin(n*.54)
    tilt=val([(1144,10.7),(1149,7.2),(1156,5.1),(1164,4.9),(1185,1.21)],t)+5.1*math.sin(n*.567)
    yaw1=val([(1144,125.),(1148,124.),(1152,106.),(1157,95.),(1164,84.),(1181,63.)],t)+13.67*sin(n*.683)
    if sin(n*.79-.3)>.19:yaw1+=22.6
    tilt1=val([(1144,27.),(1151,19.),(1159,.1),(1167,-1.1),(1181,-2.9)],t)
    for j,(o,yaw,ar) in enumerate(((main,yaw0,tilt),(side,yaw1,tilt1))):
        loc(o,(f,(.0,-.268*j,pos+.233*j)))
        size=(.748 if j else .889)*extent
        scale(o,(f,(size/width,size/width,size/(length/4.))))
        rotate(o,(f,(4.91+3.72*j,ar+1.21*sin(.624*n),yaw)))
    loc(housing,(f,(.0,.0,rel)))
    scale(housing,(f,(extent/width,extent/width,extent/(length/4.))))
    phi=val([(1144,-107.),(1152,-101.),(1162,-94.),(1181,-85.)],t)-7.36*sin(n*.813)
    # The signal clears the clamp along a raked, double-link suspension.
    side0=max(.244,min(.436,reach/extent-.146))
    if n>=9:side0+=val([(9,.039),(10,.092),(11,.116),(12,.126)],n)
    deep=-.037*sin(n*.141)-(1.-u)*.241
    axial=.006+.044*(1.-u)
    loc(basket,(f,(-side0,deep,axial)))
    pitch=val([(1144,-28.),(1151,-22.),(1157,-13.7),(1167,-8.97),(1181,-2.14)],t)
    rotate(basket,(f,(-.57,1.7*(1.-u),phi)))
    for visor in visors:rotate(visor,(f,(pitch,.0,.0)))
    for j,b in zip((-1,1),beams):
        start=V((0.,.0,j*.291))
        end=V((-side0+.023,deep+.011,j*.309+axial))
        curve_pose(b,start,end,f,.0113)
    if notice:
        loc(notice,(f,(.0,-.121,rel+.254)))
        width0=.936*extent
        scale(notice,(f,(width0/width,width0/width,width0/(length/4.))))
        rotate(notice,(f,(9.416,13.*(1.-u),-41.-54.51*u+4.13*sin(n*1.783))))
