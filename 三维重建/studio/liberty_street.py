"""New York • street furniture of the wide shot. Bird on the vertical LED
is built in pitch units. Its wings, body and tail are separate animation layers.
"""
from rig import *
import numpy as np
from corona import stopface,CASE,LUG,EDGE,MASK,REF,ZINC
from signals import shade,leds
from torch import card,kiosk,receptacle
from pedal import bike,palette_cycle
from city import fireplug,bin_,pole,grate
from street import roadblock,cone
from actuators import rubble
from liberty_arm import WIDE_LAMP,WIDE_TILT
def board_mat():
    for m,v in [('Billboard cell',3.117),('Dark pixels',.021),('Side burn',3.31),('Panel glow',3.67),
                ('Walk signal',12.1),('Front light',9.22),('Bicycle',4.14),('Weak type',.237),('Line silver',1.837),('Moonlit wire',.374),('Dark loop',.047)]:
        q=emit(m,v,.051,.361)
        if hasattr(q.cycles,'emission_sampling'):q.cycles.emission_sampling='NONE'
    mat('Screen off',.0091,.319,.347,.033,177.,grain=.381)
    mat('New York sign face',.037,.633,.381,.104,48.,grain=.794)
def led_shape(p,n,shape,m,where=(0,0,0),pitch=.0153):
    out=[];faces=[]
    for ix,iy,k in shape:
        x=ix*pitch;z=iy*pitch
        r=k*pitch
        a=len(out)
        for j in range(8):out.append((x+r*cos(TAU*j/8),.0,z+r*sin(TAU*j/8)))
        faces.append(tuple(range(a,a+8)))
    return mesh(n,out,faces,m,p,where)
from liberty_sign import ticker,flight,carriage,cord_move
def display(p):
    section('51    ·    LED 电子广告牌、飞鸟与时钟')
    q=group('Street display  /  广告屏',(-9.497,-4.726,.0),(0,0,30.7),p)
    box('Traffic island',(0,0,.036),(3.171,1.281,.191),'Damp',.057,q)
    for x in [-.18,.18]:
        cyl('Stanchion',(x,.117,.885),.099,1.941,CASE,24,q,b=.013)
        for y in [-.033,.19]:
            rod('Support girder',(x,y,.104),(x*.561,y+.061,1.868),.048,ALLOY,18,q)
        cyl('Foot',(x,.114,.181),.149,.107,ALLOY,24,q,b=.006)
    a=group('Tall display',(0,0,3.821),p=q)
    carriage(a)
    plate('White cast housing',rounded(1.396,3.67,.119,7),.386,'Galvanised tube',a,(0,.0,0),b=.031)
    plate('Back cover',rounded(1.327,3.489,.114,7),.084,CASE,a,(0,.218,0),b=.014)
    plate('Black glass',rounded(1.389,3.662,.104,7),.046,'Screen off',a,(0,-.214,0),b=.011)
    rim('Seal',(0,-.249,0),1.364,3.633,.102,.022,IRON,a)
    rim('Trim',(0,-.249,0),1.391,3.671,.121,.0097,EDGE,a)
    for i in range(34):
        x=-.649+.039*i
        box('Air slot',(x,.269,1.369),(.02,.021,.367),RUBBER,.002,a)
    for k in [-1,1]:
        box('Edge diffuser',(.699*k,.0,0),(.034,.289,3.379),'Side burn',.015,a)
        box('Access port',(.723*k,.006,-.041),(.026,.103,2.331),IRON,.009,a)
        cyl('Socket',(.73*k,.011,1.381),.148,.027,IRON,24,a,(0,90,0),.008)
        cyl('Port',(.748*k,.011,1.381),.117,.018,REF,24,a,(0,90,0))
    screen=group('Programmable elements',(0,-.239,0),p=a)
    type3('M','M',(-.361,-.003,1.443),.434,'Billboard cell','Montserrat-Black',screen,depth=.0013)
    box('Line diagram',(0,-.006,.998),(1.304,.011,.371),'Panel glow',.003,screen)
    for i,c in enumerate(['1','2','3','M','L','4']):
        x=-.521+.203*i
        if i<=2:cyl('Route',(x,-.016,1.),.078,.012,MASK,24,screen,(90,0,0))
        else:box('Route',(x,-.016,1.),(.169,.012,.183),MASK,.011,screen)
        type3('Route code',c,(x,-.024,1.004),.161,'Billboard cell',p=screen)
    ticker(screen)
    for z in [-.901,-1.015,-1.077]:
        for j in range(16):
            x=-.561+j*.072
            if (j+int(abs(z)*30))%7>3:continue
            box('Ticker stamp',(x,-.011,z),(.034,.021,.029),'Panel glow' if j%4 else MASK,0,screen)
    box('Ticket flap',(.318,-.004,-1.121),(.541,.008,.178),'Panel glow',.006,screen)
    box('Graduation',(.031,-.006,-1.411),(.01,.009,.561),WHITE,0,screen)
    type3('Plus D','+D',(.343,-.009,-1.506),.391,'Panel glow','Montserrat-Black',screen,stretch=.87)
    for x in [-.517,-.361]:box('Pump',(x,-.006,-1.131),(.052,.033,.231),'Billboard cell',.006,screen)
    flight(screen)
    return q,a
def sign(p,x,z,angle,txt='ONE WAY'):
    a=group('ONE WAY',(x,.0,z),(0,angle,13),p)
    box('Blade',(0,.0,0),(1.029,.034,.268),'New York sign face',.021,a)
    rim('Strip',(0,-.018,0),1.019,.247,.01,.0041,REF,a)
    plate('Arrow',[(-.467,0.),(-.287,.111),(-.287,.068),(.454,.068),(.454,-.068),(-.287,-.068),(-.287,-.114)],.009,REF,a,(0,-.025,0))
    type3('Type',txt,(.062,-.031,.0),.158,MASK,'FiraSans-Heavy',a,stretch=.866,depth=.0016)
    return a
def hand_lamp(parent,co,walk,scale0):
    a=group('Walk signal',co,(0,0,14.5 if not walk else 26),parent)
    a.scale=v3(scale0)
    box('Deep chassis',(0,0,0),(.596,.301,.596),CASE,.046,a)
    plate('LED screen',rounded(.562,.551,.043),.021,'Screen off',a,(0,-.149,0))
    shade('Awning',(0,-.14,0),.596,.589,.173,a)
    if walk:
        leds('Pedestrian','walk',.458,'Walk signal',a,(0,-.173,0),resolution=21,ratio=.417)
    else:
        palm=group('Raised hand',(0,-.172,0),p=a)
        palm.location.x+=.066
        palm.scale=(.953,1.,.946)
        plate('Palm',rounded(.201,.206,.058,8),.011,'Walk signal',palm,(0.,.0,-.029))
        for j in range(4):
            x=-.077+.049*j;h=[.118,.149,.163,.121][j]
            plate('Finger',rounded(.044,h,.019),.011,'Walk signal',palm,(x,0,h*.5+.037))
        plate('Thumb',rounded(.069,.171,.032),.011,'Walk signal',palm,(.123,0,-.033),(0,29,0))
        box('Cuff',(0,0,-.144),(.133,.016,.072),'Walk signal',.006,palm)
    rod('Bracket',(-.569,0,.289),(0.,0,.289),.017,ALLOY,14,a)
    rod('Bracket',(-.569,0,-.287),(0.,0,-.287),.017,ALLOY,14,a)
    return a

def west(parent):
    section('52    ·    前景行人信号与路灯柱')
    m=group('West corner',(-10.927,-30.411,.69),p=parent)
    m.scale=v3(.765)
    a=pole('Westbound',(0,0,.0),6.576,.0997,m,'New York sign face')
    lathe('Pedestal',(0,0,0),[(.417,.0),(.417,.43),(.374,.619),(.277,.786),(.224,1.206),(.188,1.253),(.128,1.534)],IRON,12,m,smooth=False)
    postmark=sign(m,.229,5.937,-21)
    postmark.scale=(1.017,1.,1.147)
    postmark.location.y=-.146
    from liberty_block import practical
    fall=[(1511,.811),(1526,1.067),(1542,.741),(1563,.611),(1567,.451),(1571,.357),(1573,.124),(1575,.057)]
    gloss=practical('Signpost • caustic',1.467,fall)
    damp=practical('Signpost • dim side',.167,fall)
    for side in (-1.,1.):
        box('Sign • endcap',(.474*side,-.061,.039),(.051,.029,.141),gloss if side>0 else damp,.016,postmark)
    rod('Sign • returned rim',(-.411,-.061,-.098),(.402,-.061,-.098),.0073,damp,9,postmark)
    for j in range(6):
        x=.052+.016*cos(j*2.31)
        h=2.94+j*.347
        curve('Reflected edge',[(x,-.094,h),(x-.023,-.098,h+.111),(x-.013,-.103,h+.277)],.0094 if j%2 else .0139,damp,m,res=2)
    box('Timer • enamel edge',(.017,-.09,3.189),(.064,.061,.391),damp,.023,m)
    for j in range(3):
        rod('Sweep • clipped wire',(-.079,-.023,4.173-.271*j),(-.674,.247,4.763-.097*j),.0067,damp,8,m)
    for j in range(4):
        rod('Rail • high spot',(-1.462+.287*j,-.138,1.359),(-1.237+.292*j,-.124,1.372),.023,gloss if j==1 else damp,8,m)
    for j in range(3):
        cyl('Wet steel hose clamp',(0,0,3.56+j*.84),.114,.041,EDGE,24,m,b=.007)
    for j in range(4):
        card(m,(.001,-.113,2.908+j*.316),.142,.19,1+j,21-11*j)
    front=hand_lamp(m,(.703,-.003,4.204),False,1.137)
    for z in [3.836,4.604]:rod('Elbow',(0,0,z),(.698,-.039,z),.043,IRON,16,m)
    box('Timer',(-.113,0,2.751),(.243,.329,1.286),BLACK,.036,m)
    bin_((-.627,-.478,.894),m,.376)
    bin_((-1.199,-.341,.479),m,.343)
    for j in range(5):
        rod('Picket',(-1.916+.318*j,.769,.15),(-1.997+.321*j,.691,1.737),.043,IRON,16,m)
    box('Commuting notice',(-.817,.649,1.513),(1.014,.103,.493),'New York sign face',.036,m)
    box('Island',(-.573,-.142,.357),(2.99,1.873,.671),'Damp',.06,m)
    card(m,(.0,-.103,2.159),.099,.092,2,14)
    mat('Stop railing',.081,.651,.298,.14,21.,grain=.796)
    for j in range(4):
        v=group('Sandbag',(-1.372+j*.326,-.894,.318),p=m)
        box('Laying block',(0,0,0),(.337,.267,.106),'Wet cast stone',.021,v,(11,2*j,3))
    for j in range(2):
        box('Backlight',(-.946-.332*j,2.26,2.913+2.204*j),(.293,.187,.144),'Front light' if j else 'Weak type',.033,m,(6,-19,-4))
    light0=area('Foreground rim',(-15.616,-25.361,2.747),(-12.662,-25.711,2.776),65.,.213,2.65)
    area('Kicker plate',(-13.611,-26.137,5.391),(-12.187,-25.581,5.398),93.,.137,3.364)
    area('Wet bin',(-14.833,-26.843,1.116),(-13.194,-25.72,.727),29.,.29,1.74)
    # Only the lamp column and foreground litter reflect these practical lights.
    c=bpy.data.collections.new('Reflector • foreground')
    for ob in m.children_recursive:
        if ob.type in ('MESH','FONT','CURVE'):c.objects.link(ob)
    for l in [area('Index sign',(-12.711,-28.67,6.04),(-11.937,-26.739,6.137),47.,.671,.117),
        area('West column',(-10.61,-26.418,3.831),(-12.051,-26.791,3.611),293.,.193,3.417),
        area('Bin scuff',(-14.677,-27.317,1.956),(-12.961,-26.931,1.31),221.,.371,.577),
        area('Curb rim',(-13.318,-25.226,1.113),(-12.271,-27.331,.314),128.,.159,.316),
        area('Timer highlight',(-13.497,-26.746,3.741),(-12.376,-26.817,3.841),46.,.117,1.236),
        area('Signal shell',(-11.372,-27.563,5.421),(-11.371,-26.731,4.217),67.,.171,.117)]:
        l.light_linking.receiver_collection=c
    oldbase=V((-12.116,-26.853,.243))
    for l in G.lights.objects:
        if l.name.startswith(('Foreground rim','Kicker plate','Wet bin','Index sign','West column','Bin scuff','Curb rim','Timer highlight','Signal shell')):
            l.location=m.location+.765*(l.location-oldbase)
            l.data.energy*=.78
    return m,front
def east(parent):
    section('53    ·    可伸缩悬臂信号')
    o=group('East corner',(6.303,-1.393,.0),p=parent)
    pole('Eastbound',(0,0,0),10.076,.072,o,IRON)
    for f in [2.43,4.827,6.326,7.749,8.877,9.849]:
        cyl('Sleeve',(0,0,f),.12,.117,CASE,20,o,b=.011)
    box('Cable duct',(.037,.084,2.31),(.203,.173,2.013),BLACK,.021,o)
    street_direction=sign(o,.0,8.061,-7)
    street_direction.location.y=-.163
    street_direction.scale.x=.946
    rod('Radio aerial',(0.,0.,9.633),(.714,0,9.931),.035,CASE,14,o)
    m=hand_lamp(o,(.881,0.,6.407),True,1.046)
    for z in [6.232,7.219]:
        rod('Extension',(0,0,z),(1.202,.0,z),.036,LUG,12,o)
    # Telescoping crossbar and separate flexible feed lines. Origin is the hinge collar.
    r=group('Extend   /   信号横臂',(0,0,8.68),p=o)
    for i in range(4):
        curve('Joint section %d'%i,[(-6.967*t,.0,1.797*(1.-(1.-t)**1.937)+.043*t) for t in np.linspace(i*.25,(i+1)*.25,21)],.063-i*.011,CASE,r,res=2)
    for j in range(3):
        cord('Feed',(0,.0,1.113-.269*j),(-6.963,.0,1.84),.129*j,.0093,CABLE,r,N=36)
    m2=group('Traffic signal',(0,0,10.762),p=o)
    from liberty_dolly import cantilever
    cantilever(r,m2)
    rod('Suspension',(0,0,.273),(0,0,-.331),.053,CASE,16,m2)
    box('Upper saddle',(0,0,.195),(.177,.208,.082),EDGE,.014,m2)
    light=stopface('Go',(0.,0.,-.782),m2,(0,0,-13.),mode=0,m='Front light')
    light.scale=v3(1.361)
    side=stopface('Return',(.219,.014,-.781),m2,(0,0,119),mode=0,m='Weak type')
    side.scale=v3(1.185)
    hi=point('Signal glow',(0,-.266,-1.187),1.339,.043,m2)
    o2=group('Junction',(-14.171,1.661,0),p=parent)
    pole('Junction pole',(0,0,0),4.641,.073,o2,IRON)
    for j in range(3):
        a=group('Wayfinding',(.191*cos(j*pi),0,3.114+.281*j),(0,0,j*61),o2)
        box('Sign',(0,0,0),(1.17,.041,.254),MASK,.011,a)
        type3('Street name',('W 4 ST','HUDSON','LAFAYETTE')[j],(0,-.032,.0),.203,ALLOY,p=a,stretch=.887)
    cyl('Service panel',(.071,0,1.491),.126,.871,BLACK,13,o2)
    box('Feeder',(-.161,.027,2.722),(.534,.323,.517),BLACK,.007,o2)
    for j in range(4):box('Panel vent',(-.144,-.142,2.671+j*.081),(.389,.016,.036),CASE,.006,o2)
    return o,light,m,o2
def overhead(parent,display0,west0,east0,junction):
    section('54    ·    屋顶引线与路面家具')
    def world(a,v):
        return V(a.location)+a.rotation_euler.to_matrix()@(a.scale*V(v))
    def lamp(v):return V(WIDE_LAMP)+Euler(angles(WIDE_TILT)).to_matrix()@V(v)
    a=group('Distribution  /   接线',p=parent)
    from liberty_ferrule import droppers
    droppers(a,lamp)
    for j in range(9):
        pins=[(2.74,1.473),(2.431,1.133),(2.657,1.695),(2.319,1.398),(2.431,1.879),(2.137,1.556),(2.163,1.941),(2.194,2.017),(2.09,2.616)]
        z,dip=pins[j]
        start=world(display0,(.72-.009*j,-.199+.031*cos(1.132*j),z))
        end=lamp((-.271+.008*j,-.037,-2.609-.105*j))
        material0='Line silver' if j in (0,2,4,6,8) else 'Moonlit wire' if j%3 else 'Dark loop'
        cord_move('Arc to torch',start,end,dip+[-.122,.186,.174,.291,.189,.36,.369,.394,.188][j],.0063 if j%2 else .0071,material0,a,off=-.288-.037*j,N=76)
    for j in range(4):
        u=world(display0,(-.076+.219*j,-.019,5.579+.017*j))
        end=lamp([(-.522,.337,-.564),(-1.101,.351,-.124),(-.529,.193,-.631),(-.379,.394,-.863)][j])
        cord_move('Upper loom',u,end,.016+.007*j,.0053,'Moonlit wire' if j in (0,1) else 'Line silver',a,N=36)
    for j in range(7):
        # The two light feeders are clipped along the upper brackets,
        # independent of the four lower power returns and the drain wire.
        pin=[(.117,4.737),(.077,4.619),(-.047,4.217),(.079,4.159),(-.34,3.96),(-.337,3.711),(-.357,3.617)][j]
        k=world(west0,(pin[0],-.117,pin[1]))
        l=world(junction,(.0,.029,4.781-.347*j))
        t=world(display0,(-.514,.091,4.846-.237*j))
        cord('West main',k,l,1.051+.023*j,.0038 if j in (0,1,3) else .0033,STEEL if j in [2,4,6] else 'Moonlit wire' if j in (1,3) else 'Weak type',a,off=-.341,N=67)
        cord_move('Drop to display',l,t,.391+.146*j,.0087,'Weak type' if j%3==0 else ALLOY,a,N=41,which=1)
    for j in range(3):
        q=world(east0,(0,.0,2.347-.267*j))
        cord('East feeder',(3.714-.091*j,-2.431,4.24-.267*j),q,.691+.087*j,.014,BLACK,a,off=.031*j,N=52)
        cord('East relay',q,(13.071,1.076,3.511-.159*j),.597+.14*j,.012,BLACK,a,N=39)
        cord('Line to crown',(3.359-.188*j,-.961,5.385-.071*j),(3.584-.189*j,-2.431,3.119),.343+.136*j,.012,BLACK,a,off=.071*j,N=47)
    for j in range(4):
        k=world(display0,(.216*j-.41,.0,2.117))
        cord_move('Tail',k,V((-9.36+.193*j,-5.101,0.)),.281+.061*j,.022,CABLE,a)
    palette_cycle()
    bicycle,*moving=bike('City bike',(-8.991,-5.989,.237),(0,0,15),parent,2,True,.0,True)
    bicycle.scale=v3(.79);bicycle.location.z+=.118;bicycle.location.x+=.021
    hydrant=fireplug((-10.013,-5.067,.147),parent,22)
    hydrant.scale=(.426,.451,.589)
    hydrant.location.x+=.027
    for j in range(2):
        q=roadblock((-18.73+1.057*j,-7.77+.49*j,.024),1.172,parent,4.1+13*j)
        q.scale=(.717,.71,.764)
    for j in range(2):
        rod('Divider',(-18.122+j*1.623,-3.201,0),(-18.122+j*1.623,-3.201,.922),.036,ALLOY,14,parent)
        rod('Rail',(-18.122,-3.201,.867-.749*j),(-16.482,-3.201,.867-.749*j),.036,ALLOY,14,parent)
    for j in range(13):
        x=-18.09+.133*j
        rod('Dividing bar',(x,-3.201,.0),(x,-3.201,.879),.014,IRON,10,parent)
    u=group('Signpost',(-15.847,-4.688,-.244),p=parent)
    cyl('Post',(0,0,1.211),.039,2.481,ALU,20,u)
    box('Backplate',(0,.0,2.417),(.339,.051,.427),IRON,.036,u)
    for j in range(4):
        box('Crate',(7.774+.571*j,-4.686,.313),(.531,.681,.617),BLACK,.024,parent)
        for side in [-1,1]:
            box('Batten',(7.774+.571*j,-5.026,.307+.256*side),(.518,.031,.064),ALLOY,.007,parent)
    bin_((7.39,-2.314,.0),parent)
    cone((-15.211,-1.793,.0),.724,parent)
    area('Cycle skimmer',(-8.776,-3.763,1.651),(-9.243,-5.477,.611),89.,1.21,.187)
    area('Fireplug edge',(-12.637,-5.419,1.814),(-10.173,-5.471,.511),53.,.428,1.223)
    area('Barriers',(-17.983,-1.376,1.981),(-17.33,-5.611,.421),423.,2.169,.447)
    area('Spans',(-9.291,-1.327,4.74),(-8.611,-4.32,3.617),36.,1.478,2.143)
    area('East pole', (4.879,-.417,10.526),(5.944,-1.413,8.441),147.,.771,1.382)
    area('Rear bicycle',(-7.173,1.143,3.91),(-6.283,-2.616,.117),159.,.683,1.158)
    for o in G.lights.objects:
        if o.name.startswith(('Barriers','Cycle skimmer','Fireplug edge','Spans','Rear bicycle')):o.visible_glossy=False
    # A grazing strip at the far curb draws the storefront's reflection through the puddles.
    area('Pave kicker',(-19.97,-.847,1.047),(-15.517,-6.916,.05),84.,.795,.137)
    area('Pave sheen',(-11.381,1.934,1.327),(-9.82,-5.927,.034),24.,1.113,.077)
    area('Pave split',(-5.33,-1.886,1.124),(-6.042,-5.844,.141),29.,2.573,.053)
    area('Bicycle glint',(-8.412,-6.27,.758),(-9.137,-5.57,.459),27.,.143,.129)
    area('Screen kick',(-10.496,-5.832,3.717),(-9.756,-5.074,3.5),53.,.194,2.731).visible_glossy=False
    area('Display backlight',(-8.976,-3.218,1.917),(-9.261,-5.191,1.173),396.,.651,.111).visible_glossy=False
    area('West silhouette',(-11.98,-27.936,3.51),(-11.094,-30.437,2.517),173.,.117,.646).visible_glossy=False
    area('Side of clock',(-11.314,-7.138,4.793),(-9.438,-4.711,4.167),79.,.117,1.617).visible_glossy=False
    area('One way light',(7.439,-2.921,8.237),(6.417,-1.34,8.237),94.,.68,.3)
    return u
def avenue(parent):
    board_mat()
    tower,display0=display(parent)
    west0,l=west(parent)
    east0,r,h,j=east(parent)
    pole0=overhead(parent,tower,west0,east0,j)
    return tower,display0,l,r,h,j,pole0
