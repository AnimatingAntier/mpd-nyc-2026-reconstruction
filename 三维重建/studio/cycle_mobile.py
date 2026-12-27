"""The hanging street sculpture, scenes 26 / 27 / 28.

The lowest metal foot contacts the landing. Separate mechanical joints allow
the upper display to precess about it. The moving mounts are expressed in the
assembly's local metres. All other dimensions are native to the commuter kit.
"""
from rig import *
import pedal as pd
import cycle_iron as iron
import cycle_passes as volumes
import cycle_mounts as table
import cycle_street_pose as M
from cycle_lens import interpolation
from cycle_crest import remove_group,saddle_springs
from cycle_stack import crate,livery

INK='Cold tubing'
SILVER='Hot strip'
DARK='Fender black'
MID='Cast nickel'
WIRE='Plated wire'
SPARK='Cut edge'
PANEL='Anodised black'
ENAMEL='Cloud blue'
TWIST='Wound steel'
WHITE='Pulled strip'
SPOKE='Thin spoke'

def finish_set():
    pd.palette_cycle();iron.metal_set()
    mat('Ribbed grip',.011,.021,.557,.134,89.,grain=.449)
    mat('Baked enamel',.063,.762,.223,.018,71.,grain=.217)
    mat('Clamp enamel',.051,.671,.317,.016,79.,grain=.196)
    mat('Cargo crate',.134,.533,.364,.021,121.,grain=.409)
    mat('Saddle leather',.012,.039,.514,.133,109.,grain=.287)
    mat(PANEL,.019,.684,.219,.019,44.,grain=.359)
    mat(INK,.038,.562,.212,.017,72.,grain=.324)
    mat(DARK,.014,.378,.246,.019,97.,grain=.214)
    mat(ENAMEL,.158,.68,.269,.036,43.,grain=.374)
    for name,value,albedo,rough,metal,gate,hi,low,vector in [
        (SILVER,7.17,.44,.183,.907,.684,.879,.009,(-.731,-.376,.598)),
        (SPARK,11.14,.549,.193,.879,.575,.822,.016,(-.721,.147,.728)),
        (WIRE,3.223,.342,.242,.862,.683,.811,.021,(-.477,-.18,.849)),
        (SPOKE,.36,.179,.243,.814,.734,.88,.001,(-.731,.365,.582)),
        (MID,1.39,.239,.232,.857,.659,.831,.002,(-.782,.233,.586)),
        (TWIST,4.174,.392,.201,.889,.65,.891,.036,(-.673,.33,.679)),
        (WHITE,9.041,.531,.184,.897,.567,.783,.173,(-.657,-.126,.792))]:
        m=iron.gleam(name,value,albedo,rough,metal)
        iron.returned_light(m,None,vector,low,hi,gate,.547,-.1,.521)
    for name,hot in [(pd.RIM,.964),('Polished spokes',1.246),('Bicycle hub',.82),
        (pd.BIKE,.174),('Commuter',.419),('Burnished paint',.957),(pd.SILK,.792),('Grip',.057),
        ('Carrier',1.17),('Guard enamel',.235),('Amber reflector',.823),
        (STEEL,.966),(ALLOY,.738),(ALU,1.411),(CHROME,1.73),('Saddle',.186),
        (PANEL,.114),(INK,.119),(DARK,.031),(ENAMEL,1.321),('Cargo crate',.531)]:
        iron.returned_light(name,hot,(-.659,-.169,.734),.0,.871,.689,.536,.621,2.62)

def tension(n,parent,start,target,r,m,length=.38):
    """Telescopic strut follows both endpoints, even after a new mount pose."""
    obj=lathe(n,start,[(r,.0),(r,length)],m,14,parent)
    rigging=obj.constraints.new('STRETCH_TO')
    rigging.target=target;rigging.volume='NO_VOLUME';rigging.rest_length=length
    rigging.keep_axis='PLANE_Z'
    # Stretch To uses local Y, the section was originally spun on local Z.
    # lathe() caches its first mesh even when there is currently one user.
    # Rotate a private cross-section every time, keeping the prototype intact.
    obj.data=obj.data.copy()
    obj.data.transform(Matrix.Rotation(-pi/2.,4,'X'))
    obj['constraint_info']='移动父架或目标会相应改变杆长。'
    return obj

def saddle(tag,parent,s=1.):
    g=next(o for o in parent.children if o.name.startswith('Saddle /'))
    remove_group(g,('Post',))
    for k,v in table.POSTS[tag].items():loc(g,(k,v))
    g.scale=(s,)*3;interpolation(g,'LINEAR')
    tension('伸缩座管   /   Seat post',parent,(-.215,.0,.542),g,.0148,INK,.173)
    saddle_springs(parent)
    for j in [-1.,1.]:
        curve('Leather edge',[(-.141,.021*j,.073),(-.111,.073*j,.086),(-.071,.083*j,.088),(-.029,.042*j,.081),
             (.03,.021*j,.087),(.085,.011*j,.097)],.0041,MID if tag not in ['port','foot'] else WIRE,g,soft=True)
        ball('Pin',(-.121,.071*j,.047),.009,MID,13,g)
    return g

def accent(w,a,b,metal,sign=1.,r=.31,d=.0024):
    import numpy as np
    curve('Reflective channel',[(r*cos(rad(t)),sign*.014,r*sin(rad(t)))for t in np.linspace(a,b,67)],
              d,metal,w,res=2)

def repack(tag,pack):
    b,t,f,r,c=pack
    for w,sc,wd in ((r,table.SIZES[tag][1],'Rear fender'),(f,table.SIZES[tag][2],'Front fender')):
        w.scale=(sc,)*3
        remove_group(w,('Spoke reflector',))
        for q in list(w.parent.children):
            if q.name.startswith(wd):q.scale=(sc,)*3
    for k,v in table.SLOTS[tag].items():
        loc(b,(k,v[:3]));rotate(b,(k,v[3:6]));rotate(t,(k,(0.,0.,v[6])))
    interpolation(b,'LINEAR');interpolation(t,'LINEAR')
    b.scale=(table.SIZES[tag][0],)*3
    b['assembly_slot']=tag
    b['edit']='局部位置及欧拉角控制安装位置。Handle angle 按转向轴旋转。'
    for obj,factor in ((f,1.),(r,.951),(c,.27)):
        obj.animation_data_clear()
        rate=b['angular_speed']*factor
        rotate(obj,(890,(.0,37.+rate*(890.-942.),.0)),(975,(.0,37.+rate*(975.-942.),.0)))
        interpolation(obj,'LINEAR')

def bare(kit,rear=True,front=False,seat=False,wire=True):
    b,t,f,r,c=kit
    if rear:remove_group(b,('Rear rack',))
    if seat:remove_group(b,('Saddle /','Seat clamp'))
    if wire:remove_group(b,('Cable',))
    if front:
        remove_group(f.parent,('Dynamo lamp','Lens','Basket /','Bell','Grip','Knarled','Clamp','Lever','Brake lever wire',
                       'Head stem','Stem neck','Raised bar','Horizontal','Drops'))

def black(pack,base=INK,metal=MID,spokes=SPOKE):
    b,t,f,r,c=pack
    livery(b,[(('Rear fender','Front fender','Blade','Down tube','Chain stay','Seat stay','Step-through','Main rail','Top tube',
                  'Chain cover','Seat tube','Head tube','Head stem','Fork socket','Fork crown','Dynamo lamp','Seat clamp'),base),
         (('Hub core','Rotor','Cassette','Axle nut','End bolt','Gear','Sprocket','Grip','Bearing','Lock','Paint stripes'),PANEL),
         (('Rim seam','Valve stem','Rack','Lever','Mudguard stay','Nipples','Stem neck','Pedal'),metal)],True)
    iron.split_rim(f,metal,spokes);iron.split_rim(r,metal,spokes)

def support(w,ground):
    b,t,f,r,c=w
    bare(w,True,False,False,True);black(w,INK,MID,TWIST)
    remove_group(f.parent,('Basket /','Bell'))
    a=saddle('foot',b,1.083)
    a.rotation_euler=angles((-17.1,-16.8,-20.64))
    ball('Worn edge',(-.114,-.059,.069),(.033,.017,.009),SILVER,16,a)
    curve('Saddle seam',[(-.104,-.081,.084),(-.058,-.052,.082),(.017,-.037,.09),(.084,-.011,.099)],.0043,SILVER,a,soft=True)
    ball('Toe reflector',(-.112,-.055,.068),(.018,.009,.007),WHITE,14,a)
    # Bent rear rack and straight chrome stays, all dimensioned at the rear axle.
    q=group('行李架   /   Leaning carrier',(-.552,.0,.383),(-1.81,-12.74,-14.14),b,sz=.093)
    q.scale=(.879,.681,1.)
    rim('Luggage rim',(0.,0.,0.),.458,.179,.063,.0077,INK,q,(90,0,0))
    rim('Boot',(0.,0.,.029),.417,.128,.038,.0051,INK,q,(90,0,0))
    for j in [-1.,1.]:
        rod('Braze',(-.202,.074*j,.003),(.026,.053*j,-.382),.0068,MID,12,q)
        rod('Front leg',(.16,.078*j,.003),(.026,.053*j,-.382),.0069,INK,12,q)
        rod('Bent brace',(.146,.071*j,.0),(.332,.014*j,.099),.0058,MID,12,q)
        rod('Rail',(-.158,.021*j,.013),(.193,.021*j,.013),.0038,INK,12,q)
    curve('Carrier edge',[(-.223,.067,.007),(-.235,.013,.004),(-.211,-.084,.006),(-.043,-.086,.006)],.0062,SILVER,q,soft=True)
    for ob in b.children:
        if ob.name.startswith('Rear fender'):
            accent(ob,54.,182.,SILVER,-1.,.371,.0044)
            accent(ob,11.,153.,WIRE,1.,.366,.0046)
    for ob in f.parent.children:
        if ob.name.startswith('Front fender'):accent(ob,53.,153.,SILVER,-1.,.367,.0046)
    iron.split_rim(f,MID,SPOKE);iron.split_rim(r,MID,WIRE)
    for wheel in (f,r):
        accent(wheel,11.,133.,WIRE,-1.,.313,.0027)
        accent(wheel,216.,343.,SILVER,1.,.306,.0031)
    for j,wheel in enumerate((f,r)):
        for i in ([.101,.207,.297,.417,.493,.573,.647] if j==0 else [.275,.293,.328,.365,.436,.69]):
            a=(i+(.016 if j else .106))*TAU
            rod('Catching spoke',(.038*cos(a+.431),-.047,.038*sin(a+.431)),
                (.304*cos(a),-.004,.304*sin(a)),.00188,WIRE if j==0 else TWIST,8,wheel)
    livery(b,[(('Chain cover','Main rail','Step-through','Seat tube','Head tube'),PANEL)])
    # Only the bent foot is stationary. Driven legs link it to both axle ends.
    q=group('固定脚   /   Floor contact',(.0,.0,.012),(.0,.0,.0),ground,sz=.133)
    q['edit']='承重脚与地面接触，折叠支杆通过约束跟随后轮。'
    curve('U-stand',[(.032,.117,.163),(.071,.149,.089),(.092,.172,.042),(.086,.166,.021),
          (.078,.141,.009),(.028,.101,.003),(-.029,.041,.0),(-.068,.0,.0),(-.086,-.006,.015),
          (-.121,-.017,.073),(-.134,-.026,.139)],.0091,INK,q,soft=True,res=4)
    for sign,pt in [(-1.,(-.134,-.026,.139)),(1.,(.032,.117,.163))]:
        anchor=group('Foot pin',pt,p=q,sz=.037)
        tension('折叠支架    /   Stand link',b,(-.535,sign*.078,.0),anchor,.0094,INK)
        pd.spin_parts('Pin','y',(-.535,sign*.075,0.),.023,.021,STEEL,b,12)
    ball('Contact pad',(-.039,.037,-.001),(.052,.012,.011),'Cut rubber',16,q,(0,0,41.))
    volumes.pair(q,.96,.98)

def blade(w):
    b,t,f,r,c=w
    bare(w,True,True);black(w,DARK,MID,SPOKE);a=saddle('blade',b,.864)
    a.rotation_euler.y=rad(17.2)
    loop=group('倾斜前撑  /  Stand',(-.535,.0,.0),p=b,sz=.11)
    curve('Bent hoop',[(0.,-.073,.0),(-.114,-.147,.042),(-.225,-.198,.057),
        (-.383,-.239,.004),(-.462,-.241,-.047),(-.471,-.222,-.085),
        (-.392,-.018,-.207),(-.374,.01,-.212),(-.287,.038,-.172),
        (-.055,.037,-.092),(.0,.071,.0)],.0087,INK,loop,soft=True)
    curve('Edge flash',[(-.225,-.209,.055),(-.383,-.25,.005),(-.455,-.252,-.044)],.0036,SILVER,loop,soft=True)
    curve('Outer edge',[(-.395,-.012,-.211),(-.375,.017,-.219),(-.282,.047,-.171)],.0038,WIRE,loop,soft=True)
    rod('Steering pillar',(-.108,-.068,.153),(-.534,-.069,.032),.0327,INK,18,b)
    rod('Vertical trim',(-.111,-.098,.151),(-.488,-.097,.039),.0063,WIRE,15,b)
    accent(r,56,209,SPARK,1.,.317,.0033)
    for ob in b.children:
        if ob.name.startswith('Rear fender'):accent(ob,66.,179.,SILVER,-1.,.368,.0059)
    for j in [-1.,1.]:
        rod('Shank',(-.549,.064*j,-.012),(-.181,.017*j,.586),.0096,MID,12,b)
    rod('Shadow mast',(-.477,.041,.022),(-.059,.041,.761),.017,MID,18,b)
    for i in [0,1,2,3]:
        pd.spin_parts('Collar','z',(-.131+i*.012,.05,.612+i*.022),.0197,.0062,WIRE,b,13)

def port(w):
    b,t,f,r,c=w
    bare(w);black(w,INK,MID,SPOKE)
    a=saddle('port',b,1.093);a.rotation_euler=angles((9.232,-16.549,2.343))
    loop=iron.twin_leg(b,WIRE);loop.location=(-.535,.0,.0);loop.scale=(1.044,.761,1.139)
    loop.rotation_euler.y=rad(68.)
    curve('Seat catch',[(-.294,-.043,.428),(-.273,-.092,.494),(-.298,-.124,.558)],.019,INK,b)
    rod('Brace bar',(-.332,-.05,.413),(-.091,-.043,-.028),.0184,INK,16,b)
    for ob in b.children:
        if ob.name.startswith('Rear fender'):accent(ob,72.,166.,SILVER,1.,.37,.0041)
    for k in (-1,1):
        rod('Spine',(-.541,.068*k,.0),(-.232,.021*k,.544),.0127,INK,16,b)
    # Internal pump on the near side of the diamond.
    rod('Pump body',(-.218,-.026,.52),(.393,-.026,.54),.0106,ENAMEL,17,b)
    rod('Bridge',(-.12,-.016,-.026),(.443,-.016,.385),.0143,MID,16,b)
    for o in f.parent.children:
        if o.name.startswith(('Raised bar','Head stem','Stem neck')):iron.assign(o,SILVER)
    accent(f,13.,106.,WIRE,1.,.322,.0039)
    accent(r,115.,178.,SILVER,-1.,.321,.0036)
    iron.split_rim(r,INK,INK)
    for side in [-1.,1.]:
        rod('Seat seatstay',(-.545,.057*side,.0),(-.276,.026*side,.484),.0147,INK,16,b)
        rod('Rear hinge',(-.565,.061*side,.013),(-.448,.053*side,-.129),.0121,ENAMEL,16,b)
    livery(b,[(('Pump body','Head tube'),WIRE),('Bridge',INK)])

def lower(w):
    b,t,f,r,c=w
    bare(w,True,True,True);black(w,INK,MID,SPOKE)
    remove_group(b,('Seat tube','Seat clamp','Seat stay','Rear fender'))
    pivot=(-.191,.0,.546)
    for j in [-1.,1.]:
        rod('Lower fork',(-.535,.057*j,.0),(-.361,.036*j,.246),.0163,INK,16,b)
        rod('Upper bushing',(-.361,.036*j,.246),pivot,.0129,MID,16,b)
    curve('Boss',[(-.082,.0,-.013),(-.107,.0,.179),pivot],.0184,PANEL,b)
    accent(r,251.,326.,WIRE,-1.,.317,.0036)
    accent(r,-14.,52.,TWIST,1.,.313,.0036)
    remove_group(b,('Chain cover','Lower fork','Upper bushing'))
    livery(b,[(('Step-through','Main rail'),DARK)])
    for j in [-1.,1.]:
        curve('Twin tube',[(-.121,.046*j,.084),(-.022,.049*j,.091),(.163,.032*j,.118),
             (.263,.016*j,.168),(.381,.0,.309)],.0078,WIRE,b,soft=True)
    for child in r.children:
        if child.name.startswith('32 ×'):iron.assign(child,SPOKE)
    # Double bend pressed fork. Pressed end plates close off each hollow tube.
    for j in [-1.,1.]:
        curve('Twin bridge',[(-.535,.051*j,.0),(-.539,.06*j,.069),(-.474,.068*j,.267),
            (-.431,.058*j,.477),(-.286,.033*j,.558),(-.191,.0,.546)],.0084,INK,b,soft=True)
        curve('Folding frame',[(-.391,.053*j,.122),(-.29,.021*j,.358),(-.095,.062*j,.464),
              (.173,.036*j,.451),(.422,.0,.417)],.0123,INK,b,soft=True)
        rod('Upright',(-.087,.036*j,.218),(-.014,.037*j,.113),.0119,WIRE,13,b)
        pd.spin_parts('Oval nut','y',(-.095,.074*j,.464),.021,.013,WIRE,b,8)
    rod('Lug',(-.419,-.079,.463),(-.091,-.075,.217),.0114,MID,13,b)
    rod('Chain rail',(-.409,-.098,.083),(-.084,-.086,.114),.0094,TWIST,13,b)
    iron.split_rim(r,INK,SPOKE)
    accent(r,184.,269.,SILVER,-1.,.325,.0046)
    accent(r,82.,139.,WIRE,-1.,.315,.0041)

def flare(w):
    b,t,f,r,c=w
    bare(w,True,True,True);black(w,INK,MID,SPOKE)
    iron.split_rim(r,TWIST,TWIST,'Clamp enamel')
    remove_group(b,('Chain cover','Seat stay'))
    accent(r,189.,345.,SPARK,-1.,.309,.0068)
    accent(r,197.,346.,SILVER,1.,.329,.0047)
    accent(r,66.,201.,WIRE,1.,.321,.0042)
    livery(b,[(('Main rail','Step-through'),ENAMEL),('Seat tube',INK)])
    remove_group(b,('Rear fender',))
    for j in [-1.,1.]:
        curve('Brake cover',[(-.548,.016*j,.021),(-.538,.025*j,.159),(-.419,.025*j,.337),
            (-.388,.0,.354),(-.322,.0,.343)],.006,MID,b,soft=True)

def open_road(w):
    b,t,f,r,c=w
    bare(w,True,True,True);black(w,INK,MID,SPOKE)
    remove_group(f.parent,('Front fender','Blade','Fork crown','Fork socket'))
    remove_group(b,('Rear fender','Top tube','Down tube','Head tube','Seat tube','Bearing','Paint stripes','Seat stay'))
    # Short, sloping cap on an open-through commuter bike. Its narrow headstock
    # always meets the local fork axis at the centre of the bearing.
    for d in list(f.children):
        if d.name.startswith(('Rotor','Cassette','32 ×','Nipples','Directional tread','Reflective bead','Rim seam')):iron.assign(d,DARK)
    for side in (-1.,1.):
        rod('Brace',(-.535,.059*side,.0),(-.177,.022*side,.261),.0121,INK,16,b)
        curve('Double rail',[(-.19,.022*side,.239),(-.086,.028*side,.194),(.022,.024*side,.161),(.202,.013*side,.258),
                    (.374,.007*side,.451)],.0174,INK,b,soft=True,res=4)
    rod('Short seat tube',(-.087,.0,-.038),(-.193,.0,.269),.0226,PANEL,18,b)
    rod('Low collar',(-.19,.0,.244),(-.209,.0,.298),.0263,MID,18,b,.004)
    ball('Seat stop',(-.212,.0,.299),(.042,.035,.017),PANEL,18,b)
    curve('Down tube',[(-.088,.0,-.038),(.017,.0,.014),(.086,.0,.098),(.143,.0,.117),(.42,.0,.386)],.0232,INK,b,soft=True)
    rod('Head tube',(.445,.0,.371),(.406,.0,.511),.0277,INK,20,b)
    for i in (.376,.424,.506):
        pd.spin_parts('Bearing','z',(.444-.27*(i-.371),.0,i),.031,.011,MID,b,19)
    parent=f.parent
    rod('Sliding stem',(.415,.0,.494),(.345,.0,.694),.0148,INK,16,parent)
    rod('Ahead clamp',(.349,.0,.679),(.314,-.034,.687),.0182,PANEL,16,parent,.007)
    curve('Square yoke',[(.297,-.283,.756),(.354,-.192,.739),(.348,-.131,.716),(.317,-.036,.687),
          (.301,.043,.707),(.294,.085,.741),(.26,.091,.779),(.217,.073,.787)],.0122,INK,parent,soft=True)
    rod('End grip',(.275,-.307,.762),(.357,-.191,.738),.0199,'Ribbed grip',16,parent,.004)
    rod('End grip',(.208,.075,.79),(.26,.091,.779),.0181,'Ribbed grip',16,parent,.005)
    rod('Grip sleeve',(.241,.085,.782),(.257,.087,.778),.0172,MID,16,parent)
    curve('Lever',[(.31,.081,.717),(.293,.105,.757),(.263,.108,.782),(.222,.09,.805)],.0056,SILVER,parent,soft=True)
    curve('Cable',[(.338,-.202,.743),(.395,-.164,.627),(.477,-.091,.435),(.447,-.041,.303)],.0037,PANEL,parent,soft=True)
    for k in [-1.,1.]:
        accent(f,-49.,14.,SILVER,k,.314,.0034)
        curve('Fork leg',[(.434,.0,.375),(.432,.037*k,.353),(.451,.046*k,.249),
             (.48,.058*k,.132),(.551,.056*k,.0)],.0126,INK,parent,soft=True)
        rod('Sleeve',(.429,.036*k,.341),(.443,.051*k,.307),.0168,PANEL,14,parent)
    rod('Bright edge',(.022,-.028,.162),(.359,-.017,.441),.0094,TWIST,15,b)
    rod('Brake line',(.084,-.023,.106),(.412,-.016,.393),.0059,TWIST,15,b)
    curve('Axle keeper',[(.554,-.073,.0),(.475,-.073,.061),(.284,-.076,.047),(.113,-.076,.039)],.0038,ENAMEL,parent,soft=True)

def parcel(w):
    b,t,f,r,c=w
    bare(w,False,True);black(w,INK,MID,SPOKE)
    a=saddle('parcel',b,1.234);a.rotation_euler.y=rad(-8.51)
    loop=iron.twin_leg(b,MID);loop.location=(-.535,.0,.0)
    loop.rotation_euler.y=rad(40.9);loop.scale=(.943,.639,.856)
    for g in b.children:
        if g.name.startswith('Rear rack'):
            g.location.z=.351
            livery(g,[(('Rack','Bar','Upright'),MID)],True)
            rim('Shoulder wire',(0.,.002,.069),.379,.147,.037,.0064,WIRE,g,(90,0,0))
            for j in [-1.,1.]:
                rod('Tie',(-.184,j*.06,.0),(-.184,j*.06,.063),.0043,MID,10,g)
    accent(r,10.,117.,TWIST,1.,.315,.0038)
    livery(b,[(('Step-through','Main rail'),ENAMEL)])

def tilted(w):
    b,t,f,r,c=w
    bare(w,True,True,True);black(w,INK,MID,SPOKE)
    for child in b.children:
        if child.name.startswith('Rear fender'):accent(child,43.,192.,TWIST,1.,.364,.0041)
    accent(r,243.,350.,WIRE,1.,.308,.0031)
    # Sloping delivery tray glimpsed through two seat tubes.
    g=group('折叠货篮   /   Folding tray',(.394,-.153,.237),(-122.11,34.69,-126.277),b,sz=.072)
    crate('Shallow tray',g,(.0,.0,.0),(.0,.0,.0),(.159,.172,.087),INK,5)
    rim('Pipe',(.0,.0,.091),.172,.181,.021,.0063,MID,g,(90.,0.,0.))
    for u in range(6):
        rod('Tray crosswire',(-.076,-.071+.028*u,.013),(.076,-.071+.028*u,.013),.0041,ENAMEL,10,g)
    rod('Bracket',(.414,-.138,.234),(.377,-.015,.437),.013,MID,14,b)
    for i in [-1.,1.]:
        shift=V((.012*i,.04*i,.023*i))
        curve('Upper rack rail',[V(z)+shift for z in [(.398,-.116,.241),(.246,-.058,.266),
          (.228,-.14,.203),(.164,-.213,.106),(.112,-.488,-.045),(-.131,-.607,-.205),
          (-.272,-.552,-.278)]],.0103,MID if i>0 else INK,b,soft=True,res=3)
        rod('Carrier',(-.535,i*.061,.0),(-.272+i*.012,-.552+i*.04,-.278+i*.023),.0087,INK,14,b)
    curve('Silver rim',[(.245,-.096,.233),(.216,-.18,.18),(.152,-.254,.083),
        (.117,-.453,-.017)],.0046,TWIST,b,soft=True,res=2)
    rod('Bowed stay',(-.535,.086,.0),(-.207,.049,.51),.0099,WIRE,14,b)

def on_wall(w):
    b,t,f,r,c=w
    bare(w,False,True);black(w,INK,MID,SPOKE)
    a=saddle('wall',b,.983)
    a.rotation_euler.y=rad(-2.35)
    remove_group(b,('Seat tube',))
    tension('Upper mast',b,(-.087,.0,-.022),a,.0197,INK,.689)
    livery(b,[(('Chain cover','Head tube','Chain stay','Seat stay'),PANEL)])
    for g in b.children:
        if g.name.startswith('Rear rack'):
            g.location=(-.552,.0,.371);g.rotation_euler.y=rad(-4.2)
    foot=group('横梁后开口    /    Transport case',(.9284,.18,.448),(-8.18,-25.83,134.67),f.parent,sz=.07)
    box('Handlebar box',(.0,.0,.0),(.452,.278,.223),DARK,.021,foot)
    rim('Lid flange',(.0,.0,.104),.457,.293,.021,.0064,TWIST,foot,(90,0,0))
    for y in [-.119,.119]:rod('Support',(.047,y,-.09),(-.141,y*.34,-.219),.0081,MID,12,foot)
    for j in [-1,1]:
        accent(r,139.,262.,MID,j,.312,.0037)
        rod('Box support',(.551,.054*j,.0),(.897,.153+.064*j,.39),.0081,MID,14,f.parent)
    rim('Snap rail',(.0,.0,-.044),.457,.292,.016,.0073,SILVER,foot,(90,0,0))
    remove_group(b,('Rear rack',))
    rod('Upper seat stay',(-.535,-.068,.0),(-.255,-.041,.452),.0163,INK,16,b)

def upper(tag,w):
    b,t,f,r,c=w
    if tag=='high':
        bare(w,True,False,True)
        remove_group(f.parent,('Basket /','Bell','Front fender'))
        black(w,INK,MID,WIRE)
        livery(f.parent,[(('Blade','Fork socket','Fork crown'),SILVER),(('Front fender','Mudguard'),INK)],True)
        accent(f,148.,304.,MID,-1.,.316,.0037)
        iron.split_rim(f,MID,SPOKE)
        for k in (-1.,1.):
            rod('Drop',(.551,k*.063,.0),(.454,k*.039,.357),.0087,SILVER,16,f.parent)
        lamp=group('Fork lamp',(.445,.0,.46),p=f.parent)
        pd.spin_parts('Glass','x',(.079,.0,.0),.0247,.008,WHITE,lamp,24)
        pd.spin_parts('Body','x',(.046,.0,.0),.0311,.066,MID,lamp,24)
    elif tag=='roof':
        bare(w,True,True,True);black(w,ENAMEL,WIRE,TWIST)
        # Only the front wheel is still on this partly stripped frame.
        remove_group(b,('Rear wheel','Rear fender','Chain','Dropout','Seat stay','Top tube'))
        for sign in [-1.,1.]:
            rod('Stay',(-.253,sign*.081,.21),(-.206,sign*.023,.536),.0118,ENAMEL,12,b)
            rod('Fork tip',(-.253,sign*.081,.21),(-.088,sign*.035,-.038),.0129,INK,12,b)
        accent(f,89.,271.,SPARK,-1.,.319,.0061)
        accent(f,91.,288.,TWIST,1.,.317,.0051)
    elif tag=='crankhigh':
        bare(w,True,True,True);black(w,PANEL,MID,SPOKE)
        iron.split_rim(f,PANEL,SPOKE);accent(f,177.,341.,SILVER,1.,.314,.0041)
        livery(b,[('Seat tube',ENAMEL)])
        g=group('小货筐   /   Side basket',(-.45,-.449,.238),(15.807,9.062,-46.894),b,sz=.067)
        crate('Mail tray',g,(.0,.0,.0),(.0,.0,.0),(.233,.214,.116),INK,8)
        for j in [-1.,1.]:
            rod('Cradle',(-.536,.062*j,.0),(-.41,-.449,.29+j*.035),.0123,INK,15,b)
            rod('Frame lug',(-.224,.036*j,.533),(-.139,-.439,.499+j*.026),.0117,INK,14,b)
        rod('Kicker',(-.1386,-.4398,.499),(-.3912,-.4492,.2671),.0117,SILVER,15,b)
        rod('Kicker',(-.0781,-.4707,.4309),(-.3104,-.5431,.1507),.0099,TWIST,15,b)
        rod('Tube link',(-.168,-.425,.501),(-.066,-.479,.417),.0136,MID,15,b)
    elif tag=='inner':
        bare(w,True,True,True);black(w,DARK,MID,SPOKE)
        accent(r,21.,116.,SILVER,-1.,.311,.0059)
        rim('Ledge',(-.517,.0,.402),.397,.201,.043,.008,INK,b,(90.,0.,0.))
        for j in [-1.,1.]:
            rod('Carrier',(-.535,.06*j,.0),(-.737,.071*j,.401),.0071,INK,13,b)
    elif tag=='baskets':
        bare(w,True,True,True);black(w,INK,MID,WIRE)
        bag=group('货箱与灯线    /   Racks',(.494,.1197,.7038),(.349,-25.54,140.31),f.parent,sz=.089)
        crate('Small tray',bag,(.0,.0,.0),(0.,0.,0.),(.294,.194,.093),'Cargo crate',11)
        rim('Heavy hoop',(0.,.0,.091),.303,.201,.019,.0047,MID,bag,(90,0,0))
        for i in [-1.,1.]:
            rod('Pedestal',(.393,.0,.575),(.478,.127+.081*i,.73),.0117,ENAMEL,15,f.parent)
            rod('Inner stay',(.566,.057*i,.0),(.493,.123*i,.637),.0093,MID,15,f.parent)
        rack=group('前筐  /  Parcel rack',(-.2559,.0931,.4862),(11.096,-6.54,-106.738),b,sz=.087)
        crate('Open steel basket',rack,(0.,0.,0.),(.0,.0,.0),(.219,.254,.102),'Cargo crate',9)
        rim('Outer rim',(0.,.0,.101),.229,.264,.022,.0042,ENAMEL,rack,(90,0,0))
        for j in (-1.,1.):
            rod('Clamp',(-.253,.124,.471),(-.535,.072*j,.0),.011,INK,16,b)
            rod('Brace',(-.293,.126,.483),(-.223,.016*j,.511),.0074,WIRE,15,b)
        # Bent handlebar protrudes from the left of the small forward tray.
        rack=group('侧架  /  Newspaper carrier',(.827,-.156,.426),(-57.143,5.71,154.94),f.parent,sz=.078)
        for j in [0.,.104]:
            rim('Rolled tube',(.0,.0,j),.233,.211,.026,.0079,TWIST,rack,(90.,0.,0.))
        for j in [-1.,1.]:
            for i in [-1.,1.]:
                rod('Vertical',(.107*j,.094*i,.0),(.107*j,.094*i,.106),.006,ENAMEL,13,rack)
            rod('Basket stay',(.549,.057*j,.0),(.784,-.14+.042*j,.443),.0077,WIRE,16,f.parent)
        curve('Gooseneck',[(.619,-.031,.305),(.677,-.056,.463),(.578,-.112,.647),
              (.78,-.055,.893),(.898,-.036,.985),(.989,-.039,1.044),(1.076,-.049,1.057),
              (1.177,-.097,1.034)],.0098,MID,f.parent,soft=True,res=3)
        rod('Grip',(1.113,-.07,1.048),(1.228,-.122,1.015),.018,'Ribbed grip',16,f.parent,.003)
        curve('Brake lever',[(1.107,-.056,1.039),(1.186,-.058,.996),(1.229,-.075,.971)],.0057,MID,f.parent,soft=True)
        rod('Edge rail',(.437,-.031,.473),(.767,-.038,.682),.0114,MID,14,f.parent)
        rod('Downstay',(.836,-.144,.421),(.543,-.061,.628),.0122,INK,14,f.parent)
    else:
        bare(w,True,True,True);black(w,PANEL,MID,SPOKE)
        loop=iron.twin_leg(b,ENAMEL)
        loop.location=(-.535,.0,.0);loop.rotation_euler.y=rad(118.)
        loop.scale=(.879,.906,.879)

def interior(root):
    # Darker side of the mobile. The moving mounts above remain readable through
    # the open-spoked secondary wheels and the wirework of the panniers.
    layout=[
      (.733,.961,2.006,-14.,-30.,-19.,.822,3,33.),
      (.628,.714,2.098,37.,-124.,-38.,.834,6,31.),
      (.556,.397,2.241,-41.,-51.,31.,.916,1,18.),
      (.219,-.349,2.626,-9.,68.,139.,.984,2,36.),
      (.026,.427,2.891,44.,121.,73.,.939,3,37.),
      (.411,-.222,2.836,9.,-131.,103.,1.116,0,-11.),
      (-.352,.871,3.162,-8.,-69.,48.,.927,9,37.),
      (-.761,.703,3.463,-43.,-39.,-94.,.973,1,-31.),
      (-.442,.251,3.429,49.,23.,31.,1.063,2,-21.),
      (.293,-.446,3.62,-5.,41.,92.,.921,2,23.),
      (-.346,-.218,3.78,52.,-49.,13.,.981,9,-41.),
      (-.733,.791,4.054,8.,18.,49.,1.036,4,17.),
      (-.32,.27,4.432,-41.,-171.,43.,.81,0,-18.),
      (-.151,.698,4.846,-23.,-61.,159.,.907,6,-36.),
      (-.59,.262,4.551,-14.,-43.,62.,.94,3,19.),
      (-.422,1.377,4.121,14.,-151.,-117.,.961,6,36.)]
    section('12    ·    内圈   /   Return side')
    for j,(x,y,z,rx,ry,rz,sc,style,st) in enumerate(layout):
        v=pd.bike('背侧  /  %02d'%(j+1),(x,y,z),(rx,ry,rz),root,idx=style,speed=sin(j+3.)*.911)
        b,t,f,r,c=v
        b.scale=(sc,)*3
        t.rotation_euler.z=rad(st)
        bare(v,j%5!=1,j in [0,1,3,4,5,6,9,10,12,13,14],j%4!=3)
        black(v,DARK if j<8 else INK,MID if j%3 else PANEL,SPOKE)
        if j<3:livery(b,[(('Rack','Rim','Clip','Grip','Bell','Spring','Paint stripes'),PANEL)],True)
        if j in (0,2):
            iron.split_rim(r,INK,INK)
            livery(r,[(('Rim seam','Spoke','Nipples','Hub','Reflective'),DARK)],True)
        if j==13:
            remove_group(f.parent,('Front wheel','Front fender'))
        if j in [4,9,11,14]:
            iron.split_rim(r,WIRE,WIRE,MID)
            accent(f,107.,311.,SILVER,-1.,.312,.0044)
        volumes.pair(b,1.,.737 if j>=3 else .412)

def build(root,street):
    finish_set()
    outer=collection('10    ·    外圈   /   Fifteen units')
    units={}
    for index,(tag,name,kind,speed) in enumerate([
       ('foot','承重轮与桁撑',5,.146),
       ('blade','立轴窄轮',1,-.469),
       ('port','左缘菱形架',6,-.541),
       ('under','下层斜梁',9,.671),
       ('flare','斜光轮缘',9,.874),
       ('road','右侧公路车',1,-.313),
       ('parcel','右侧带架车',9,-.148),
       ('slash','前排斜车',6,.719),
       ('wall','远侧行李车',9,.324),
       ('high','顶排前叉',6,.17),
       ('roof','偏斜前轮',1,-.361),
       ('crankhigh','上舷后挡泥板',6,-.883),
       ('inner','内层右轮',5,.312),
       ('baskets','前筐与行李架',4,-.451),
       ('flareback','左侧脚撑',9,-.677)]):
        label='%02d   /   %s'%(index+1,name);section(label,outer)
        w=pd.bike(label,p=root,idx=kind,fancy=tag not in ('flareback','inner','blade'),speed=speed)
        repack(tag,w);units[tag]=w
        if tag=='foot':support(w,street)
        elif tag=='blade':blade(w)
        elif tag=='port':port(w)
        elif tag=='under':lower(w)
        elif tag=='flare':flare(w)
        elif tag=='road':open_road(w)
        elif tag=='parcel':parcel(w)
        elif tag=='slash':tilted(w)
        elif tag=='wall':on_wall(w)
        else:upper(tag,w)
        import cycle_fittings
        cycle_fittings.finish(tag,w)
        volumes.pair(w[0],1.,1. if tag not in ['wall','parcel','road'] else .513)
    interior(root)
    cycle_fittings.inserts(root)
    return units
