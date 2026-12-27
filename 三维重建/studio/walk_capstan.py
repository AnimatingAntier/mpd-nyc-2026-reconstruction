"""02 · Adjustable linear bearings and a two-axis swinging yoke.
The cap of each rail is stationary in the ceiling. The moving shoe cuts
the strip in two. A short telescopic counterweight follows the shoe and
the two display windows are rigidly attached to the same swivel.
"""
from rig import *
from walk_orbit import PITCH, BEND, RISE, TOE, START, ORBIT, RUNS

def axis(j):
    # Straight, hidden continuation past the last visible arc station.
    t=max(j,-3.2)
    u=PITCH*sin(BEND*t)/BEND
    v=PITCH*(1.-cos(BEND*t))/BEND
    if j<t:
        u+=PITCH*(j-t);v+=.025*(j-t)
    if j==-4:v+=.185
    if j<-4:v+=.324+.271*(-5-j)
    return (u,v,RISE*j)
def rake(j):
    return (START+TOE*bound(j,-3.6,4.15))*180/pi

def path(j):
    seq=RUNS[min(5,max(-4,j))]
    if -4<=j<=5:
        out=[]
        for f,y,b,t,pan,g,d in seq:
            # Each capstan reaches its near stop at a different time.
            q=1.-smooth(78.,92.,f)
            if j==-4:y+=.341*q-.109*smooth(83.,93.,f)+.121*smooth(97.,106.,f)
            if j==-3:y+=.123*q+.039*smooth(86.,94.,f)-.053*smooth(99.,106.,f)
            if j==-2:y-=.009*(1.-smooth(86.,91.,f))+.003*smooth(91.,95.,f)
            if j==2:y+=.005*q-.014*smooth(84.,98.,f)
            if j==3:y+=.008*q-.018*smooth(84.,98.,f)
            if j==-1:y-=.009*smooth(85.,95.,f)
            if j==0:y-=.004+.009*smooth(81.,94.,f)
            if j==1:y-=.006+.004*smooth(91.,105.,f)
            if j==4:y+=.097*(1.-smooth(83.,102.,f))
            gain=[4.,4.,.3,5.,9.,6.,5.,6.,-1.,.0][j+4]
            g+=gain*(.396+.604*smooth(87.,95.,f))+.674*gain*smooth(98.,107.,f)
            if j==-4:
                g+=5.7*smooth(86.,94.,f)-7.3*smooth(103.,110.,f)
                y+=.149*(1.-smooth(79.,89.,f))-.038*smooth(104.,110.,f)
            if j==-3:
                g+=5.71*smooth(94.,110.,f)
                y+=.056*(1.-smooth(81.,89.,f))
            if j==-2:
                g+=.64+21.03*smooth(103.,110.,f)
                y-=.017*smooth(103.,110.,f)
            if j==-1:
                g+=8.33*smooth(105.,110.,f)
                y-=.009*smooth(105.,110.,f)
            if j==0:g-=5.7*smooth(103.,110.,f)
            if j==-1:g+=2.*smooth(99.,105.,f)
            if j==2:g+=3.72+1.92*smooth(96.,106.,f)
            if j==3:g-=3.133*smooth(91.,103.,f)
            if j==1:g-=1.73*smooth(88.,94.,f)
            out.append((f,y,b,t,pan,g,d))
        return out
    if j<-4:
        # Past the visible tip the rack returns onto the upper track.
        # The far units lift clear of the lower return until the backlight.
        a=min(4.,-j-5.)
        return [(f,.113+.021*a+.55*(1.-smooth(84.,93.,f))+.081*smooth(99.,108.,f),
             b+2.+89.*(1.-smooth(83.,88.9,f)),t*.84+min(4.,a)*.741,pan,g*.574+3.2+9.31*smooth(88.,98.,f),d+.008)for f,y,b,t,pan,g,d in seq]
    delay=abs(j-bound(j,-4,5))*1.56
    return [(f+delay,max(.097,y-min(.31,.066*delay)),b,t,pan,
        g+bound(j+4,-3,0)*4.96+max(0,j-5)*6.77,d) for f,y,b,t,pan,g,d in seq]

def pin_finish():
    m=emit('Axle highlights',.91,.075,.534,.211)
    power(m,(72,.09),(78,.59),(86,.81),(94,1.641),(104,1.716),(110,1.45))
    m=emit('Roller washer',.376,.123,.584,.219)
    power(m,(72,.024),(78,.131),(86,.174),(94,.261),(104,.416),(110,.243))
    mat('Press steel',.138,.61,.221,.031,64,grain=.531)
    mat('Galvanised ridge',.282,.776,.247,.031,49,grain=.41)

def track(p,j,strip):
    n=j+13
    u=group('Gantry  %02d  /  固定悬轨'%n,axis(j),(0.,0.,rake(j)),p)
    # The light extends from a fixed black nose to the movable shoe.
    data=path(j)
    full=max(row[1] for row in data)+.892
    light=group('Luminous bar %02d'%n,p=u)
    # underside and edge of an aluminium extrusion
    box('Guide spine',(0.,full*.5,.058),(.053,full,.029),'Machine black',.006,u)
    for end in (0.,full-.018):
        box('Terminal',(0.,end,.036),(.054,.025,.067),'Press steel',.004,u)
        cyl('Steel stop',(.031,end,.036),.011,.014,'End stop',12,u,(0,90,0))
    carriage=group('Carriage %02d  /  滑座'%n,p=u)
    loc(carriage,*[(f,(0.,y,0.))for f,y,*_ in data])
    nose=group('Open run %02d  /  外伸段'%n,p=light,sz=.036)
    follow=group('Return run %02d  /  内收段'%n,(0.,.071,0.),p=carriage,sz=.036)
    scale(nose,*[(f,(1.,max(.003,d-.073),1.))for f,d,*_ in data])
    d0=.816 if j<=0 else .662
    keys=[(72,d0),(80,d0*.86),(87,.722),(92,.658),(95,.518),(99,.229),(101,.244),(106,.399),(110,.577)]
    scale(follow,*[(f+bound(j,-2.,2.)*1.3,(1.,q,1.))for f,q in keys])
    if j< -2:
        m=emit('Strip return %02d'%n,.05,.007,.361,.33)
        k=.561 if j==-3 else .164 if j==-4 else .073 if j==-5 else .014
        power(m,(72,.411*k),(78,.771*k),(85,1.361*k),(93,2.113*k),(101,1.81*k),(110,1.94*k))
        strip=m.name
    for h in [nose,follow]:
        box('Extrusion',(.0,.5,.022),(.053,1.,.059),'Pencil enamel',.0038,h)
        box('Strip',(.019,.5,-.004),(.022,.997,.013),strip,.003,h)
        cyl('Grazing edge',(.029,.5,-.004),.004,.982,strip,12,h,(90,0,0))
    # Slotted carriage has dark turned flanges either side of a split hub.
    box('Truck',(.0,.0,.021),(.109,.154,.091),'Machine black',.009,carriage)
    for sign in [-1,1]:
        v=.041*sign
        cyl('Wheel',(.021,v,-.016),.034,.056,'Press steel',28,carriage,(0,90,0),.004)
        cyl('Bright roller',(.0,v,-.03),.022,.061,'Roller washer',20,carriage,(0,90,0),.003)
        cyl('Reflector',(.033,v,-.039),.019,.005,'Axle highlights',20,carriage,(0,90,0),.001)
        cyl('Square boss',(.05,v,-.017),.011,.013,'End stop',8,carriage,(0,90,0),.001)
        box('Roller seat',(.044,v,-.031),(.056,.048,.012),'Roller washer',.002,carriage)
    for k in [-1,1]:
        box('Jaw',(.064*k,0.,-.014),(.014,.128,.092),'Machine black',.006,carriage)
        rod('Tang',(k*.044,0.,-.051),(k*.049,0.,-.119),.014,'Galvanised ridge',14,carriage)
        cyl('Hex socket',(k*.056,0.,-.096),.02,.023,'Machine black',8,carriage,(0,90,0))
    cyl('Retainer',(0.,.0,-.104),.061,.027,'Press steel',32,carriage,b=.006)
    cyl('Polished joint',(0.,.0,-.119),.054,.009,'Galvanised ridge',32,carriage,b=.003)
    for side in (-1,1):
        curve('Catch light',[(side*.059,-.037,-.1),(side*.056,-.069,-.1),(.03*side,-.077,-.106)],.0027,'Axle highlights',carriage)
    return carriage

def joint(p,j):
    data=path(j)
    # A tilted fork rotates independently from the case. The outer ring only
    # turns in plan. Each column of the take is a separate animation curve.
    pan=group('Outer race %02d  /  摆动平面'%(j+13),(0.,0.,-.041),p=p,sz=.083)
    rotate(pan,*[(f,(0.,0.,az-rake(j)))for f,y,b,t,az,g,d in data])
    a=group('Swing %02d  /  独立钟摆 • %+.2d'%(j+13,j),p=pan,sz=.111)
    rotate(a,*[(f,(b,t,0.))for f,y,b,t,az,g,d in data])
    cyl('Trunnion',(0.,.0,-.081),.023,.168,'Mast collar',20,a,b=.004)
    cyl('Lock ring',(0.,.0,-.099),.051,.041,'Walk pin',24,a,b=.006)
    fork=group('Swivel %02d   /   转台'%(j+13),p=a,sz=.062)
    rotate(fork,*[(f,(0.,0.,g))for f,y,b,t,az,g,d in data])
    body=group('Cabinet %02d / 双窗'%(j+13),p=fork)
    loc(body,*[(f,(0.,0.,-d))for f,y,b,t,az,g,d in data])
    body.scale=(.889 if j<=0 else .904,.887,.956 if j<=2 else .942 if j==3 else .899)
    cyl('Casing sleeve',(0.,0.,.566),.034,.102,'Press steel',28,body,b=.007)
    cyl('Lock nut',(0.,0.,.562),.049,.022,'Machine black',8,body,b=.003)
    return a,body

def follow(points):
    # Interpolate optical parameters before composing the world matrix.
    # Interpolating the camera and its 300 mm lens separately can introduce
    # a small but visible bounce between stations.
    for j,(a,b) in enumerate(zip(points,points[1:])):
        p=points[max(j-1,0)];q=points[min(j+2,len(points)-1)]
        h=b[0]-a[0]
        for f in range(a[0],b[0]):
            t=(f-a[0])/h;r=1.-t
            def v(i):
                da=(b[i]-p[i])/(b[0]-p[0]);db=(q[i]-a[i])/(q[0]-a[0])
                return a[i]*r*r*(1.+2.*t)+b[i]*t*t*(1.+2.*r)+h*r*t*(r*da-t*db)
            yield (f,*(v(i) for i in range(1,len(a))))
    yield points[-1]

def dolly():
    for f,u,v,k,d,yaw,pitch,roll in follow(ORBIT):
        cam=camera(yaw,pitch,1920./k,u/1920.,v/867.,focus=(0.,0.,0.),roll=roll,dist=d,frame=f,aperture=1.237)
        cam.data.dof.focus_distance=d+.23-.419*smooth(92.,110.,f)
        cam.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
