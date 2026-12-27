"""Exterior escape, independently lit utility box and a hand-bent neon sign."""
from rig import *
from city import *
def escape(pos,w=3.62,d=1.73,h=1.166,p=None,factor=1.):
    a=group('Catwalk  /  平台',pos,p=p)
    a.scale=v3(factor)
    for i in range(1,28):
        x=w*(i/28-.5)
        box('Slat',(x,-d*.5,-.027),(.069,d,.057),ALLOY,.007,a,seg=1)
    for k in [-1,1]:
        x=k*w*.49
        box('Channel',(x,-d*.51,-.081),(.135,d+.163,.144),IRON,.012,a)
        beam('Diagonal bracket',(x,-.083,-1.356),(x,-d+.241,-.138),.095,.109,ALLOY,.013,a)
        box('Wall shoe',(x,-.103,-.778),(.174,.149,1.472),BLACK,.014,a)
        for j in range(3):cyl('Rivet',(x,-.187,-.215-.557*j),.028,.054,STEEL,6,a,(90,0,0))
        rod('Side rail',(x,-d,h),(x,-.091,h),.033,STEEL,16,a)
        for z in [h*.36,h*.66]:rod('Mid rail',(x,-d,z),(x,-.092,z),.019,ALLOY,14,a)
        for y in [-d,-.521*d,-.06]:rod('Upright',(x,y,0),(x,y,h),.024,ALLOY,12,a)
    for z in [.31*h,.62*h,h]:
        rod('Front rail',(-w*.49,-d,z),(w*.49,-d,z),.036 if z==h else .0185,STEEL,16,a)
    for j in [-1,0,1]:
        x=j*w*.253
        rod('Guard',(x,-d,.012),(x,-d,h),.023,STEEL,16,a)
    for y in [-.074,-d]:
        box('Deck channel',(0,y,-.083),(w+.06,.129,.154),IRON,.007,a)
        box('Lip',(0,y,-.022),(w+.086,.147,.027),ALLOY,.004,a)
    return a
def stairs(pos,direction=1,count=13,p=None):
    a=group('Return stairs   /    楼梯',pos,p=p)
    dx=.232*direction
    for j in range(count):
        x=dx*j;z=.181*j
        box('Tread',(x,0,z),(.251,1.087,.063),ALLOY,.007,a,seg=1)
        box('Safety lip',(x-dx*.47,0,z+.036),(.028,1.074,.031),STEEL,.003,a)
        if j%3==0:rod('Upright',(x,-.48,z),(x,-.48,z+1),.027,ALLOY,12,a)
    for sign in [-1,1]:
        y=.537*sign;end=(count-1)
        beam('Stringer',(0,y,-.067),(dx*end,y,.181*end-.067),.104,.161,IRON,.009,a)
        for z in [.51,.99]:rod('Diagonal rail',(0,y,z),(dx*end,y,.181*end+z),.021,STEEL,12,a)
    return a
def security(pos,angle=0,p=None,phase=0):
    a=group('Street camera  /   机壳',pos,(0,0,angle),p)
    rod('Arm',(0,.038,-.18),(0,-.389,-.11),.044,ALLOY,14,a)
    l=group('Yaw head',(0,-.408,.002),p=a)
    box('Weather housing',(0,-.042,.028),(.262,.516,.224),IRON,.024,l)
    box('Shade',(0,-.124,.164),(.321,.648,.052),ALLOY,.012,l)
    cyl('Optic',(0,-.321,.015),.078,.085,GLASS,20,l,(90,0,0))
    torus('Rim',(0,-.366,.015),.065,.009,STEEL,24,l,(90,0,0))
    ball('Power',(-.093,-.31,-.014),.011,'Dull',12,l)
    rotate(l,(187,(-20,0,27+phase)),(201,(-28,0,9+phase)),(223,(-36,0,39+phase)),(239,(-22,0,33+phase)))
    return l
def electrical(pos):
    a=group('Service box    /    高压柜',pos)
    mat('Peeling enamel',.061,.47,.352,.34,19,grain=.93)
    mat('Soot',.021,.118,.627,.173,13.5,grain=.617)
    mat('Paint transfer',.382,.166,.461,.156,9.72,grain=.942)
    box('Cabinet',(0,0,0),(.61,.254,.902),IRON,.021,a)
    box('Weathered door',(0,-.131,0),(.651,.044,.947),'Peeling enamel',.007,a)
    rim('Door seal',(0,-.159,0),.623,.921,.024,.007,BLACK,a)
    for s in [-1,1]:
        for z in [-.425,.42]:cyl('Nut',(s*.274,-.164,z),.018,.024,STEEL,6,a,(90,0,0))
        cyl('Hinge',(-.326,-.119,.323*s),.021,.134,STEEL,12,a)
        conduit=[(.19*s,0,-.421),(.19*s,-.003,-.693),(.217*s+.106,-.017,-.927),(.139*s-.135,-.037,-1.327),(.139*s-.092,-.031,-2.912)]
        curve('Conduit',conduit,.033,BLACK,a,soft=True)
        cyl('Nut',(.19*s,0,-.539),.048,.11,STEEL,12,a,b=.008)
    rng=random.Random(99)
    for j in range(333):
        x=rng.uniform(-.31,.31);z=rng.uniform(-.464,.464)
        if abs(x)<.193 and abs(z)<.27:continue
        length=rng.uniform(.005,.081)
        curve('Scratch',[(x,-.165,z),(x+length*.52,-.165,z+.005),(x+length,-.165,z+rng.uniform(.001,.017))],rng.uniform(.00065,.0049),rng.choice(['Enamel','Ink',ALLOY,'Paper','Bone']),a,res=0)
    for j in range(96):
        x=rng.uniform(-.27,.26);z=rng.uniform(-.43,.41)
        if abs(x)<.216 and abs(z)<.276:continue
        r=rng.uniform(.004,.056)
        pts=[(-.48*r,.175*r),(.384*r,-.238*r),(.396*r,.144*r),(.76*r,.44*r)]
        plate('Chipped edge',pts,.00082,rng.choice(['Enamel','Paper',BLACK,'Bone']),a,(x,-.166,z),(0,rng.uniform(-16,21),0))
    g=group('Plate   /   可改警告字',(0,-.166,.013),(0,3,0),a)
    box('Foundation',(0,0,0),(.444,.005,.535),'Paint transfer',.002,g)
    rim('Black border',(0,-.006,0),.412,.523,.018,.006,'Ink',g)
    box('Header',(0,-.005,.165),(.401,.005,.159),'Ink',.001,g)
    type3('Header','DANGER',(0,-.01,.17), .12,'Paper','FiraSans-Medium',g,stretch=1.02)
    type3('Subheading','HIGH VOLTAGE',(0,-.012,-.198), .061,'Ink','FiraSans-Bold',g)
    curve('Warning border',[(-.144,-.009,-.113),(.144,-.009,-.113),(0,-.009,.067)],.009,'Ink',g,cyclic=True)
    plate('Flash',[(.008,.046),(-.032,-.036),(.003,-.024),(-.014,-.096),(.047,-.009),(.014,-.016),(.041,.046)],.004,'Ink',g,(0,-.012,0))
    scribble(a)
    return a
def scribble(a):
    # Separate flaking ink, circular sticker remains and strips of old adhesive.
    r=random.Random(32408)
    for x,z,k in [(-.28,.382,.062),(-.219,-.352,.052),(-.291,-.131,.033),(.239,.403,.037),(.259,-.379,.05)]:
        xy=[(x+cos(.314*i)*k,-.171,z+sin(.314*i)*k*.91) for i in range(21)]
        curve('Old campaign sticker',xy,.0035,'Paint transfer',a,res=1)
        for i in range(5):
            line=[(x+.0018*i+.786*k*math.sin(.56*j+.319*i),-.172,z+k*.75*math.cos(.653*j+.613*i)) for j in range(19)]
            curve('Blue pencil',line,r.uniform(.0006,.0021),r.choice(['Paper','Soot','Paint transfer']),a,res=0)
    for i in range(126):
        x=r.uniform(-.307,.302);z=r.uniform(-.464,.458)
        wide=r.uniform(.003,.061)
        h=r.uniform(.006,.074)
        if abs(x)<.198 and abs(z)<.264:h*=.19;wide*=.38
        outline=[(wide*math.cos(t*pi/7)*r.uniform(.22,.8),h*math.sin(t*pi/7)*r.uniform(.24,.89)) for t in range(14)]
        plate('Flaking paint',outline,.00074,r.choice(['Soot','Bone','Paint transfer',IRON]),a,(x,-.183,z),(0,r.uniform(-69,55),0))
    for i in range(27):
        x=r.uniform(-.293,.232);z=r.uniform(-.438,.438)
        if abs(z)<.27 and abs(x)<.232:continue
        tilt=r.uniform(-50.,55.)
        tape=group('Adhesive strip',(x,-.185,z),(0,tilt,0),a)
        for j in range(r.randint(1,3)):
            dx=r.uniform(-.006,.009)
            pts=[(dx-.057,-.001,-.008*j),(dx-.021,-.001,.011-.008*j),(dx+.012,-.001,-.005-.008*j),(dx+.056,-.001,-.008*j)]
            curve('Pencil trace',pts,.0024,r.choice(['Paper','Bone','Soot',STEEL]),tape,res=0)
def neon_hand(pos):
    a=group('ROCK    /    霓虹灯',pos,(0,0,1.3))
    emit('Hand tubing',2.7)
    lines=[[(.0,-.388),(-.239,-.296),(-.282,-.1),(-.476,.061),(-.496,.142),(-.421,.181),(-.239,.078),(-.316,.611),(-.278,.684),(-.227,.682),(-.188,.62),(-.064,.257),(-.061,.035),(-.102,.003),(-.148,.034)],
     [(-.129,.168),(-.03,.276),(.029,.234),(.012,.079),(-.019,.007),(-.056,.002)],
     [(.045,.19),(.124,.223),(.16,.143),(.119,.006),(.066,-.048),(.029,.071)],
     [(.158,.135),(.338,.541),(.384,.565),(.413,.53),(.322,.114),(.24,-.138),(.152,-.252),(.101,-.353)],
     [(-.218,-.39),(.092,-.385),(.107,-.511),(-.194,-.572),(-.227,-.433)],[(-.144,-.421),(-.066,-.416),(-.077,-.49),(-.148,-.483),(-.144,-.421)]]
    for l in lines:
        xy=[(x,-.038,z) for x,z in l]
        curve('White neon',xy,.009,'Hand tubing',a,res=2,soft=True)
        curve('Backing',[(x,0,z) for x,b,z in xy],.021,BLACK,a,res=2,soft=True)
    power('Hand tubing',(187,0.),(198,0.),(199,1.67),(202,.2),(208,4.5),(217,7.81),(220,1.61),(228,4.76),(237,2.91))
    return a

def wall(n,x0,x1,y,z0,z1,w=1.14,h=1.01,seed=33):
    o=group(n,(x0,y,z0));l=x1-x0;ht=z1-z0
    box('Backing',(.5*l,.142,.5*ht),(l,.25,ht),'Concrete',0,o)
    r=random.Random(seed)
    for j in range(math.ceil(ht/h)):
        x=-.25*w*(j%2)
        while x<l:
            a=max(0,x);b=min(l,x+w)
            if b-a>.008:
                box('Hewn stone',((a+b)*.5,.037+r.uniform(-.002,.002),j*h+h*.5),(b-a-.007,.075,h-.011),r.choice(['Grit','Grit','Spalling']),.004,o,seg=1)
            x+=w
    for j in range(29):
        x=r.uniform(.09,l-.08);z=r.uniform(.28,ht)
        length=r.uniform(.26,1.97)
        for t in range(3):
            a=x+r.uniform(-.12,.12);b=length*r.uniform(.21,1.)
            curve('Runoff',[(a,-.004,z),(a+r.uniform(-.01,.01),-.003,z-b*.31),(a+.01,-.003,z-b)],r.uniform(.0017,.0076),'Concrete',o,res=0)
    return o
def fixture(pos):
    p=group('Emergency light  /  灯罩',pos)
    emit('Backup filament',8.,.14)
    box('Base',(0,.024,0),(1.24,.207,.33),BLACK,.022,p)
    for s in [-1,0,1]:
        box('Reflector',(.321*s,-.098,.009),(.313,.113,.26),CHROME,.018,p)
        for j in [-1,1]:
            box('Filament',(.321*s,-.17,.071*j),(.218,.02,.044),'Backup filament',.006,p)
            box('Filament',(.321*s+.109*j,-.17,.002),(.054,.02,.178),'Backup filament',.004,p)
    for j in range(35):rod('Louvre',((j-17)*.034,-.198,-.143),((j-17)*.034,-.198,.145),.004,IRON,9,p)
    box('Visor',(0,-.104,.165),(1.26,.393,.044),ALLOY,.011,p)
    box('Base',(0,-.084,-.167),(1.26,.326,.043),ALLOY,.011,p)
    power('Backup filament',(187,.02),(190,.09),(191,1.11),(192,1.31),(201,53.8),(219,57.6),(236,1.19))
    tube=area('Practical',(0,-.268,-.188),(0,.08,-.84),6.,1.015,.07,p)
    power(tube,(188,1.37),(195,8.),(211,26.),(216,29.),(225,10.7),(239,5.1))
    return p
def stairs_scene():
    s=rig('05  •  消防梯与追踪线',187,239,46,.00114)
    s['grain']=1.193;s['glare']=1.27;s['vignette']=.421;s['contrast']=1.202
    s.cycles.adaptive_threshold=.045;s.cycles.adaptive_min_samples=8
    custom(s,'exposure',(187,-1.536),(193,-.424),(203,-.341),(212,-.272),(220,-.241),(229,-.364),(239,-.536))
    mat('Grit',.19,.182,.634,.47,12,grain=.97)
    mat('Spalling',.148,.158,.591,.62,9.5,grain=.92)
    section('01    ·    旧砖与楼墙')
    r=random.Random(83)
    west=wall('West façade',-14.3,-3.13,2.188,-3.4,16.,1.5,1.21)
    east=wall('East façade',2.91,8.3,-1.197,-3.12,12.3,1.07,1.032,23)
    box('East return',(2.999,4.962,4.5),(.177,12.325,18.4),'Concrete',.015)
    box('West return',(-3.216,9.13,4.6),(.172,13.89,19.6),'Concrete',.012)
    for x,y in [(-9,2.09),(-3.45,2.12),(-3.63,2.08),(5.176,-1.29),(5.39,-1.31),(3.04,-1.33)]:
        h=r.uniform(.037,.092)
        cyl('Riser',(x,y,3.11),h,18.,IRON,20)
        for z in range(-2,15,2):cyl('Clip',(x,y,z),h*1.3,.092,ALLOY,18,b=.005)
    for x,y in [(-7.241,2.14),(-5.04,2.14),(5.406,-1.21)]:
        for i in range(4):
            z=2.14+i*3.78
            box('Shutter',(x,y,z),(1.24,.128,2.36),IRON,.014)
            box('Pane',(x,y-.084,z),(1.091,.042,2.17),GLASS,.013)
            for t in [-1,1]:
                box('Sill',(x,y-.117,z+t*1.23),(1.447,.237,.148),'Concrete',.015)
            for t in range(5):box('Divisions',(x,y-.12,z+(t-2)*.392),(1.092,.053,.029),STEEL,.004)
            box('Mullion',(x,y-.118,z),(.045,.071,2.117),IRON,.007)
    section('02    ·    消防梯   /   钢构件')
    for j in range(-2,3):
        z=6.56+3.62*j
        escape((-6.137,2.129,z),4.91,1.644 if j<1 else .71,1.17)
        if j<0:stairs((-7.623,1.372,z-3.59),1,21)
    for j in range(-2,3):
        z=2.29+3.62*j
        escape((1.99,.772,z),1.97,1.728,1.172)
        stairs((1.329,.422,z+.846),1,13)
        if j>=0:
            for t in [0,1]:
                beam('Tie',(1.041,-.93,z-.151),(2.96,-.741,z-.648-t*.32),.082,.089,STEEL,.011)
    section('03    ·    供电与警告牌')
    cabinet=electrical((3.817,-1.331,1.794));cabinet.scale=(1.027,1.31,1.038)
    fxt=fixture((3.847,-1.292,3.648))
    tag=group('Wall stencil',(3.963,-1.214,2.822),(0,4,0))
    type3('Graffiti','MOTION',(0,-.003,.086),.274,'Concrete','FiraSans-Heavy',tag,stretch=.854,depth=.002)
    type3('Graffiti','PLUS +',(.08,-.004,-.139),.185,'Concrete','FiraSans-Heavy',tag,stretch=1.062)
    for j in range(28):
        x=r.uniform(-.602,.358);z=r.uniform(-.12,.219)
        curve('Paint stroke',[(x,-.011,z),(x+.173,-.009,z-.02),(x+.318,-.013,z+.006)],r.uniform(.002,.01),'Grit',tag,res=0)
    for j in range(5):
        end=(5.32,-1.41,2.9+j*.02)
        cord('Entry cable',(3.91,-1.317,2.282),end,.028+j*.018,.0125,CABLE)
    aerosol=group('Drip tag    /    墙字',(3.994,-1.244,2.883),(0,-7.,0))
    for j in range(19):
        x=r.uniform(-.58,.551)
        z=r.uniform(-.295,-.11)
        h=r.uniform(.026,.27)
        curve('Paint drips',[(x,0,z),(x-.008,0,z-.34*h),(x+.004,0,z-h)],r.uniform(.002,.0106),'Soot',aerosol,res=1)
    for ring in [.31,.258]:
        pts=[(-.21+ring*math.cos(pi*t/18),-.006,ring*.84*math.sin(pi*t/18)+.059*math.sin(pi*t/6)) for t in range(37)]
        curve('Tag underline',pts,.0106,'Concrete',aerosol,res=1)
    for c,x in zip('MPD',(-.236,.031,.301)):
        type3('Tag',c,(x,-.017,.003),.365,'Soot','Montserrat-Bold',aerosol,(90,-14,0),.93,depth=.002)
    for j in range(40):
        x=r.uniform(3.362,4.758)
        z=r.uniform(.35,3.26);d=r.uniform(.01,.531)
        curve('Damp stain',[(x,-1.207,z),(x+r.uniform(-.017,.017),-1.208,z-.293*d),(x+.01,-1.208,z-d)],r.uniform(.002,.014),'Concrete',res=0)
    section('04    ·    监控机头和手势灯')
    cam1=security((-3.17,2.137,8.131),-2)
    cam2=security((.292,-.164,5.93),-24,phase=-13)
    rod('Camera post',(.283,-.15,5.736),(.283,-.15,9.63),.078,BLACK)
    security((-7.607,1.712,7.914),21)
    hand=neon_hand((-6.168,2.025,5.857))
    hand.rotation_euler.z=rad(24);hand.rotation_euler.y=rad(13);hand.scale=(.739,.758,.818)
    point('Neon spill',(-6.511,1.869,5.663),1.7,.32)
    section('05    ·    城市高空线缆')
    for j in range(4):
        a=(-10.43,1.132-j*.037,8.92+j*.054);b=(3.914,-1.489,3.618+j*.02)
        cord('Fibre across alley',a,b,.65+j*.039,.014 if j!=2 else .031,CABLE,off=j*.123)
    for j in range(1):
        cord('Service cable',(-5.95,1.87,4.96+j*.094),(1.014,-.956,2.288+j*.129),.356+j*.083,.013,BLACK)
    keylight=spot('Main sweep',(1.482,-4.33,3.815),(3.826,-1.259,1.852),530,38,.121,.498)
    tracking(keylight,[(187,((1.134,-3.739,3.373),(4.172,-1.32,1.611))),(201,((1.142,-4.672,3.777),(3.923,-1.296,2.019))),(221,((1.708,-4.259,3.01),(3.974,-1.297,2.351))),(239,((1.304,-4.445,3.621),(4.027,-1.298,2.243)))])
    power(keylight,(187,458.),(197,1414.),(209,1398.),(219,1112.),(228,1304.),(239,1338.))
    top=spot('Upper sweep',(-3.237,-1.28,8.033),(-5.596,2.12,8.256),748,51,.162,.648)
    power(top,(187,289.),(195,647.),(212,1024.),(229,1203.),(239,1282.))
    area('Edge from alley',(-.682,1.752,2.66),(1.756,-.75,2.478),27.,2.046,.243)
    area('Right rake',(4.293,-2.527,3.674),(3.954,-1.24,2.854),23.,.821,.232)
    area('Metal glint',(3.84,-2.207,4.869),(2.24,-2.176,2.324),89,1.19,.23)
    area('Filament grazing',(2.31,-1.783,1.493),(2.004,-.851,3.22),44.,1.177,.082)
    area('Balcony rim',(-1.292,-.081,2.121),(.682,-1.162,3.772),22,1.13,.073)
    area('Alley bounce',(-3.75,1.711,3.043),(-4.76,.467,6.472),18.,1.51,.78)
    area('Western glint',(-4.182,-1.773,9.493),(-3.525,1.077,8.246),34.,1.44,.227)
    strip=area('Through the grate',(1.646,.11,2.028),(1.963,-.795,2.238),17.,1.143,.074)
    power(strip,(188,.52),(207,2.34),(222,2.92),(239,1.73))
    area('West wall spill',(-3.648,-.68,7.757),(-4.966,2.104,7.216),27.,1.066,.947)
    spill=area('Filament glow',(3.135,-2.012,3.253),(2.081,-.922,2.631),113.,1.127,.108)
    power(spill,(187,8.7),(194,26.),(204,50.),(214,72.),(224,38.),(239,16.))
    spot('Diagonal streak',(1.675,-3.106,2.118),(4.689,-1.242,1.262),176.,31,.039,.61)
    for f,rot,el,span,focus in [(187,-38.8,-26.9,10.39,(-.217,0,4.037)),(206,-38.25,-27.6,10.008,(.008,0,4.031)),(239,-37.2,-28.76,9.535,(.218,.023,4.043))]:
        camera(rot,el,span,focus=focus,dist=10.9,frame=f)
    marks=[((.949,-.971,3.413),None,'STAIRS.\nHEIGHT\nAPR_55M',1,.031),
        ((.423,-.21,-.521),cabinet,'DNGR\nHIGH_VOLT\nDEATH',2,.033),
        ((-.316,-.23,.371),cabinet,'',2,.021),
        ((-.113,-.298,.009),cam1,'CAM_SURV\n_43_NYC',2,.019),
        ((.249,-.383,.029),cam2,'CAM_SURV\n_44_NYC',2,.026),
        ((-3.801,.471,6.626),None,'',1,.021),
        ((-7.306,-.643,5.556),None,'',1,.019)]
    pins=[]
    for i,(co,p,name,c,w) in enumerate(marks):
        onset=[191,194,199,195,192,197,193][i]
        t=fx('Tracking  /  '+(name.replace('\n',' ') or str(i)),'monitor',co,p,label=name,ink=c,width=w,seed=i+183,fill_state=[(onset,.16),(onset+4,.873),(204,.31),(209,.518),(217,.663),(223,.33),(229,.879),(236,.668)],amount=[(onset-1,0.),(onset,.61),(onset+2,.982)])
        if i==0:
            t['blink_ink']=3;t['blink_start']=204;t['blink_end']=220;t['blink_label']=0
            t['alert']=1
        if i==1:
            t['blink_ink']=0;t['blink_start']=231;t['blink_end']=239
        if i==4:t['above']=0
        pins.append(t)
    for i,j in [(0,1),(0,4),(0,5),(0,6),(1,2)]:
        line=fx('Routed path','route',marks[i][0],marks[i][1],b_x=0.,b_y=0.,b_z=0.,ink=2,gain=1.42,amount=[(192+j,0.),(201+j,.927),(232,.867)],travel=[(191+j,0.),(199+j,1.)])
        line['link_to']=pins[j]
    for i in range(8):
        x=1.141+i*.19
        fx('Readout','micro',(x,-.927,2.094),ink=1,label='+%.2f'%(r.random()*.5),amount=[(193,0.),(197+i,.68),(224,.81),(237,.492)])
    fx('Crosstalk','shred',(-3.018,.042,3.147),w=1.7,h=.724,seed=44,amount=[(196,0.),(205,.51),(211,.71),(223,0.)])
    fx('Signal smear','shred',(3.767,-1.344,2.837),w=.77,h=.22,seed=82,amount=[(198,0.),(208,.47),(219,.74),(231,0.)])
    for f,t in [(187,'Sweep'),(195,'Connect'),(207,'Tube on'),(221,'Breakup')]:mark(f,t)
    finish(frame=212)
