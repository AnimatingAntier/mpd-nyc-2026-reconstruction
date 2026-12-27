"""Bicycle assembly above the intersection. The frame of reference of all
mounting hardware is the moving shaft. Bars and small custom fittings are
assembled in that space then attached to the relevant steering heads.
"""
from rig import *
from mathutils import Matrix,Euler
import numpy as np
import pedal as pd
import cycle_iron as alloy
import cycle_passes as fog
import cycle_signal_pose as M
from cycle_crest import remove_group,saddle_springs

BURN='Stove enamel'
NICKEL='Silver wire'
COLD='Black-stained steel'
BRIGHT='Handle flash'

def palette():
    pd.palette_cycle();alloy.metal_set()
    mat(BURN,.043,.625,.204,.021,84.,grain=.392)
    mat(COLD,.019,.518,.307,.016,99.,grain=.306)
    mat('Baked enamel',.081,.751,.224,.019,98.,grain=.217)
    mat('Clamp enamel',.066,.758,.372,.034,113.,grain=.274)
    mat('Ribbed grip',.011,.021,.557,.132,89.,grain=.506)
    mat('Clamp nickel',.24,.821,.214,.029,85.,grain=.311)
    mat('Waxed canvas',.028,.04,.52,.116,124.,grain=.449)
    mat('Vulcanite',.007,.042,.478,.123,91.,grain=.368)
    mat('Cargo crate',.071,.381,.327,.031,77.,grain=.393)
    for name,strength,albedo,rough,metal,level,hi,floor in [
            (NICKEL,5.27,.421,.227,.81,.621,.861,.024),
            (BRIGHT,8.53,.502,.164,.86,.582,.834,.059),
            ('Knife edge',11.14,.601,.249,.721,.542,.827,.181),
            ('Dark rim',.614,.188,.247,.872,.732,.84,.0017),
            ('Pearlescent',2.619,.446,.251,.691,.519,.791,.054),
            ('Aluminium wire',2.83,.552,.227,.91,.593,.794,.027)]:
        m=alloy.gleam(name,strength,albedo,rough,metal)
        alloy.returned_light(m,None,(-.466,.243,.846),floor,.0+hi,level,.538,2.47,.71)
    for name,power0 in [(pd.RIM,2.46),('Polished spokes',3.41),('Bicycle hub',1.63),
          (pd.BIKE,.191),('Commuter',.589),('Burnished paint',1.743),(pd.SILK,.973),
          ('Grip',.093),('Carrier',1.27),('Guard enamel',.336),('Amber reflector',1.53),
          (STEEL,1.31),(ALLOY,1.723),(ALU,1.58),(CHROME,2.384),('Saddle',.291),(BURN,.411),(COLD,.066),('Cargo crate',.662)]:
        alloy.returned_light(name,power0,(-.548,.338,.762),.0,.893,.714,.48,2.81,1.224)
    return True

def pin_pos(tag,target,assembly):
    v=M.PINS[tag] if isinstance(tag,str) else tag
    return target.matrix_world.inverted()@assembly.matrix_world@V(v)
def mount(anchor,bike,base):
    """Change parent without changing world attitude."""
    anchor.parent=bike
    anchor.matrix_parent_inverse=bike.matrix_world.inverted()@base.matrix_world
def newbike(tag,name,root,kind,sp):
    t=M.MOUNTS[tag]
    pack=pd.bike(name,t[:3],t[3:6],root,idx=kind,fancy=True,speed=sp)
    g,h,f,r,c=pack;g['slot_id']=tag
    g.scale=(t[6],)*3;h.rotation_euler.z=rad({'top':53.7,'left':-58.4}.get(tag,t[7]))
    for wheel,scale0,word in [(f,t[9],'Front fender'),(r,t[8],'Rear fender')]:
        wheel.scale=(scale0,)*3
        for obj in wheel.parent.children:
            if obj.name.startswith(word):obj.scale=(scale0,)*3
        remove_group(wheel,('Spoke reflector',))
    return pack

def crate(name,p,co,rot,ext,skin='Cargo crate',n=11):
    """Thick moulded lip with an open rectangular lattice and radiused posts."""
    a=group(name,co,rot,p,sz=.114)
    w,d,h=ext
    for j in [0,1]:
        rim('Box edge',(.0,.0,h*j),w*(.94+.06*j),d*(.94+.06*j),.027,.0085,skin,a,(90,0,0))
    for k in [-1.,1.]:
        for z in (h-.011,h-.028,.036,.083):
            beam('Girth',(-w*.477,k*d*.48,z),(w*.477,k*d*.48,z),.012,.009,skin,.002,a)
            beam('Girth',(k*w*.483,-d*.479,z),(k*w*.483,d*.479,z),.013,.009,skin,.002,a)
        for x in np.linspace(-.437,.437,n):
            beam('Long slat',(w*x*.94,d*.465*k,.0),(w*x,d*.492*k,h-.021),.009,.012,skin,.0018,a)
            beam('Cross slat',(w*.465*k,d*x*.94,.0),(w*.492*k,d*x,h-.019),.011,.01,skin,.0017,a)
        for j in [-1.,1.]:
            beam('Socket',(w*k*.456,d*j*.456,.0),(w*k*.481,d*j*.481,h),.023,.021,skin,.005,a)
        box('Handhold',(.0,.484*d*k,h-.049),(.109,.014,.047),skin,.008,a)
    box('Pan',(.0,.0,.0),(w*.934,d*.934,.017),skin,.009,a)
    return a

def raised(pack,root,name,centre,end_a,end_b,width=.0135,shape=.048,finish=BURN):
    """Independent double sweep, cable ferrules, bell and flip levers."""
    fork=pack[2].parent
    remove_group(fork,('Raised bar','Horizontal','Drops','Grip','Clamp','Lever','Knarled','Brake lever wire','Bell','Stem neck','Head stem'))
    c=V(M.PINS[centre] if isinstance(centre,str) else centre)
    bar=group(name,c,p=root,sz=.073)
    stem=pin_pos(c,fork,root)
    rod('Collared stem',(.394,.0,.551),stem,.0192,finish,18,fork,.001)
    pd.spin_parts('Hinge','y',(.0,.0,.0),width*1.87,.087,finish,bar,24)
    for j,a in enumerate([end_a,end_b]):
        b=V(M.PINS[a] if isinstance(a,str) else a)
        s=1. if j else -1.
        delta=b-c
        def h(t,dx=0.,dy=0.,dz=0.):return t*delta+V((dx,dy,dz))
        hh=h(.644,.018,-.01,shape*.53)
        curve('Bent riser',[(0,0,0),h(.159,.01,.017,-.012),h(.233,.0,.026,.001),h(.332,-.012,.012,shape),
              h(.416,-.021,.004,shape*1.237),hh,h(.801,.006,-.006,shape*.163),h(1.)],width,finish,bar,soft=True,res=3)
        rod('Grip',hh,h(1.015),width*1.52,'Vulcanite',20,bar,.003)
        rod('Lock ring',h(.611,.013,-.01,shape*.623),h(.658,.017,-.008,shape*.54),width*1.729,STEEL,20,bar)
        for u in [.71,.78,.81,.91,.933,.952,.983]:
            rod('Rib',hh.lerp(h(1.),u),hh.lerp(h(1.),u+.018),width*1.563,'Vulcanite',18,bar)
        rod('End cap',h(.988),h(1.027),width*1.437,finish,16,bar,.003)
        ball('Boss',hh+V((.007,-.024,-.012)),.021,'Clamp nickel',14,bar)
        curve('Brake lever',[hh,h(.693,.0,-.04,-.012),h(.751,.0,-.054,-.036),h(.889,.008,-.06,-.044),
              h(.968,.013,-.071,-.072)],.0079,STEEL,bar,res=3,soft=True)
        target=(root.matrix_world.inverted()@fork.matrix_world@V((.491,s*.031,.319)))-c
        curve('Brake housing',[hh,h(.571,.061,-.032,-.031),h(.224,.147,-.061,-.097),
                target+V((.134,.031,.239)),target+V((.078,.052,.189)),target],.0031,'Grip',bar,res=1,soft=True)
    mount(bar,fork,root)
    return bar

def new_seat(pack,root,at,tilt=0.,scale=1.):
    parent=pack[0]
    seat=next(o for o in parent.children if o.name.startswith('Saddle /'))
    seat.location=pin_pos(at,parent,root)-V((.0,.0,.061))
    seat.scale=(scale,scale,scale)
    seat.rotation_euler.y=rad(tilt)
    rod('Adjustable seat post',(-.211,.0,.538),seat.location,.0141,'Clamp nickel',20,parent)
    return seat

def topcoat(pack,root):
    b,t,w,r,drive=pack
    remove_group(b,('Rear rack','Cable'))
    saddle_springs(b)
    g=next(o for o in b.children if o.name.startswith('Saddle /'))
    g.rotation_euler.y=rad(-11.6)
    g.scale=(1.27,1.27,1.29)
    g.location.z-=.016
    raised(pack,root,'上排弯把   /   Left hood',(-.019,.618,1.013),(-.419,.568,.897),(.146,.927,1.013),.0121,.021,COLD)
    # A bent rear stand and the open slot in the steel tensioner.
    hoop=alloy.twin_leg(b,'Aluminium wire');hoop.location=(-.535,.0,0)
    hoop.rotation_euler.y=rad(118.9)
    hoop.scale=(.891,.692,.927)
    for ob in r.children:
        if ob.name.startswith(('32 × crossed spokes','Rim seam','Reflective bead')):alloy.assign(ob,NICKEL)
    for ob in b.children:
        if ob.name.startswith(('Seat stay','Step-through','Main rail','Seat clamp')):alloy.assign(ob,BURN)
    for ob in b.children:
        if ob.name.startswith('Rear fender'):
            ob.scale.x=ob.scale.z=.989
            for child in ob.children:
                if child.name.startswith('Rear fender'):alloy.assign(child,COLD)
            for side in [-1,1]:
                curve('Brake pipe',[(.372*cos(rad(t)),.022*side,.372*sin(rad(t)))for t in np.linspace(62.,188.,51)],.0039,'Aluminium wire',ob)
    remove_group(w.parent,('Basket /',))
    alloy.split_rim(w,'Dark rim','Clamp nickel')
    remove_group(b,('Step-through','Main rail','Chain cover'))
    curve('Primary swan neck',[(-.088,0.,-.038),(.086,0.,.007),(.242,.0,.116),(.364,.0,.207),(.423,.0,.45)],
        .024,COLD,b,soft=True,res=4)
    curve('Inner swan neck',[(-.116,0.,.111),(.059,.0,.146),(.243,.0,.233),(.416,.0,.49)],.012,BURN,b,soft=True)
    livery(b,[(('Head tube','Seat tube','Seat stay','Chain stay','Bearing'),BURN)])
    livery(w.parent,[(('Front fender','Blade','Fork socket','Collared stem'),COLD)],True)
    curve('Back brake line',[(-.483,-.083,.032),(-.306,-.102,.251),(-.115,-.071,.521),
           (.187,-.047,.579),(.402,-.063,.568),(.484,-.073,.621),(.411,-.052,.841)],.0043,NICKEL,b,soft=True)
    for k in [-1.,1.]:
        curve('Seat line',[(-.103,.047*k,.069),(-.054,.039*k,.087),(-.009,.027*k,.087),
              (.04,.018*k,.091),(.076,.011*k,.102)],.0063,NICKEL,g,soft=True)
    curve('Seat cap',[(-.078,-.084,.061),(-.057,-.024,.092),(-.046,.014,.092),(-.028,.059,.081)],.0151,BRIGHT,g,soft=True)
    fog.pair(b,.119,.621);fog.pair(w.parent,.33,.587);fog.pair(r,.066,.61)
    fog.slash(w.parent,1.982);fog.slash(r,.672)
    livery(r,[(('Cassette','Hub core','Rotor','Axle nut'),'Ribbed grip'),('32 × crossed spokes','Clamp nickel')])
    livery(b,[(('Head tube','Seat tube','Seat stay','Chain stay','Primary swan','Inner swan'),'Clamp enamel')])
    for x in [-.003,.011]:
        curve('Fork insert',[(-.346+x,.383,.226),(-.139+x,.411,.291),(-.063+x,.439,.394),(-.043+x,.449,.511),
              (-.029+x,.454,.596),(.046+x,.467,.701)],.0213,COLD,root,soft=True)
    curve('Head splint',[(-.122,.325,.426),(-.073,.371,.532),(-.021,.403,.664),(.077,.471,.804),(.197,.541,.942)],
          .0249,COLD,root,soft=True)
    v=group('上架灯  /  Axle lamp',(-.148,.247,.594),(-6.,-11.,-17.),root)
    pd.spin_parts('Lamp','x',(0.,0.,0.),.028,.171,BURN,v,24)
    rod('Flange',(-.071,-.026,.016),(.067,-.026,.018),.0062,NICKEL,16,v)
    return pack

def top_rack(pack,root):
    b,t,w,r,drive=pack
    remove_group(b,('Rear rack','Saddle /','Seat clamp','Cable'))
    remove_group(w.parent,('Basket /','Bell','Knarled','Grip','Lever','Brake lever wire','Stem neck','Raised bar','Head stem'))
    a=group('三道银色货架  /  Portage',(-.497,0,.416),(12.7,-4.62,-14.23),b,sz=.087)
    for k in [-1.,1.]:
        rod('Fork stay',(.028,.056*k,-.391),(-.187,.09*k,0),.0062,BRIGHT,12,a)
        rod('Front stay',(.027,.057*k,-.391),(.143,.091*k,0),.0074,NICKEL,12,a)
        rod('Brace',(.143,.094*k,.0),(.323,.014*k,.129),.0057,NICKEL,12,a)
        rod('Carrier rail',(-.19,k*.098,.004),(.184,k*.098,.004),.0083,BRIGHT,16,a)
        curve('Upper lip',[(-.191,.089*k,.0),(-.223,.087*k,.041),(-.214,.087*k,.071),(-.178,.085*k,.085),
              (.184,.091*k,.085),(.188,.091*k,.031),(.181,.091*k,.009)],.0069,BRIGHT,a,soft=True)
    rim('Main edge',(0,0,.0),.419,.219,.05,.0073,NICKEL,a,(90,0,0))
    for y in (-.063,.0,.063):rod('Welded wire',(-.192,y,.006),(.17,y,.006),.0057,BRIGHT,14,a)
    for x in (-.137,.03,.14):rod('Tie',(x,-.094,.001),(x,.094,.001),.0064,NICKEL,12,a)
    curve('Spring handle',[(-.164,-.097,.031),(-.197,-.099,.118),(-.189,-.092,.173),(-.127,.0,.179),
          (-.189,.093,.173),(-.197,.099,.118),(-.164,.097,.031)],.0071,NICKEL,a,soft=True)
    for k in [-1.,1.]:
        curve('Head bracket',[(-.543,.075*k,.0),(-.504,.104*k,.034),(-.231,.101*k,.191),(-.183,.039*k,.259)],.0141,STEEL,b,soft=True)
    alloy.split_rim(r,BRIGHT,NICKEL,'Bicycle hub')
    for ob in b.children:
        if ob.name.startswith('Rear fender'):ob.scale=(.899,)*3
    livery(a,[(('Spring handle','Carrier rail','Upper lip','Welded wire'),'Aluminium wire')],True)
    fog.pair(b,.221,.651);fog.pair(a,.066,.457);fog.pair(r,.089,.526)
    for child in b.children:
        if child.name.startswith('Head bracket'):alloy.assign(child,NICKEL)
    return pack

def livery(body,pairs,deep=False):
    for o in (body.children_recursive if deep else body.children):
        for tokens,m in pairs:
            if o.name.startswith(tokens):
                alloy.assign(o,m);break

def central(w,root):
    b,t,f,r,c=w
    remove_group(b,('Rear rack','Cable'))
    remove_group(f.parent,('Dynamo lamp','Lens'))
    new_seat(w,root,'midS',-7.31,1.183)
    saddle_springs(b)
    raised(w,root,'中央弯把  /  Rocker','bigStem',(-.471,-.218,.097),(-.115,-.213,.121),.0114,.027,BURN)
    livery(b,[(('Top tube','Down tube','Head tube','Seat stay','Seat tube','Chain stay','Paint stripes'),COLD)])
    livery(f.parent,[(('Blade','Fork socket','Fork crown','Front fender','Collared stem'),COLD)],True)
    for obj in b.children:
        if obj.name.startswith('Rear fender'):
            for a in obj.children:alloy.assign(a,COLD)
    alloy.split_rim(f,'Dark rim','Aluminium wire','Clamp nickel')
    alloy.split_rim(r,'Dark rim','Clamp nickel')
    for a in f.children:
        if a.name.startswith(('Reflective bead','Rim seam')):alloy.assign(a,NICKEL)
    torus('Lower flange',(0,-.019,0),.307,.0027,'Aluminium wire',120,f,(90,0,0),s=7)
    for k in [-1.,1.]:
        rod('Control wire',(-.217,-.02*k,.54),(.389,-.024*k,.555),.0017,CHROME,9,b)
        rod('Headset sleeve',(.418,.0,.459),(.413,.0,.478),.0271,STEEL,16,b)
        curve('Seat lug',[(-.233,.017*k,.553),(-.224,.021*k,.568),(-.186,.018*k,.557)],.0056,STEEL,b,soft=True)
    box('Slim dynamo',(.484,.061,.322),(.046,.039,.093),BURN,.015,f.parent,(0,-9,0))
    livery(f,[(('Rotor','Cassette','Hub core','32 × crossed spokes','Rim seam','Double walled rim'),'Clamp enamel')])
    livery(r,[(('Rotor','Cassette','Hub core','32 × crossed spokes','Rim seam','Double walled rim'),'Clamp enamel')])
    for z in (-.013,.013):
        curve('Wheel accent',[(.312*cos(rad(t)),z,.312*sin(rad(t)))for t in np.linspace(199.,336.,48)],
              .0038,'Pearlescent',f)
    fog.pair(b,.049,.894);fog.pair(f,.034,.641)
    return w

def urban(w,root):
    b,t,f,r,c=w
    remove_group(b,('Saddle /','Seat clamp','Rear rack','Cable'))
    remove_group(f.parent,('Basket /',))
    handle=raised(w,root,'街车前把  /  Swallow','midStem','leftRack','midBar',.0134,.045,STEEL)
    alloy.split_rim(f,'Aluminium wire',NICKEL)
    livery(b,[(('Main rail','Step-through','Seat stay','Seat tube','Chain cover'),BURN)])
    alloy.split_rim(r,'Dark rim','Clamp enamel')
    for ob in f.children:
        if ob.name.startswith('Reflective bead'):alloy.assign(ob,BRIGHT)
    cap=group('小件货箱支架  /  Carrier',(-1.019,-.3113,-.563),(-12.347,-22.486,-22.806),root)
    lower=crate('黑色镂空箱  /  Market crate',cap,(.0,.0,-.079),(0.,0.,0.),(.423,.472,.1586),COLD,n=12)
    rim('Top highlight',(.0,.0,.158),.423,.472,.029,.0034,'Aluminium wire',lower,(90,0,0))
    for k in [-1.,1.]:
        curve('Basket leg',[(-.171,k*.105,-.059),(-.029,k*.096,-.095),(.13,k*.089,-.184),
              (.208,k*.056,-.277),(.273,k*.037,-.327)],.0079,STEEL,cap,soft=True)
        rod('Crosspiece',(-.192,k*.083,-.065),(.19,k*.083,-.065),.0081,STEEL,16,cap)
    livery(lower,[(('Cross slat','Long slat','Girth'),'Clamp enamel')],True)
    # Connecting bar near the delivery head, a loop and two retainer clips.
    for j in [-1.,1.]:
        rod('Centre rail',(-1.599,-.291+.103*j,-.555),(-1.121,-.405+.113*j,-.819),.0191,'Pearlescent',18,root)
        rod('Lower rail',(-1.613,-.319+.103*j,-.609),(-1.183,-.409+.113*j,-.904),.0089,NICKEL,18,root)
        rod('Clip',(-1.367,-.381+.116*j,-.702),(-1.329,-.335+.116*j,-.421),.0093,STEEL,12,root)
    curve('Delivery bent brace',[(-1.771,.232,-.032),(-1.621,.063,-.074),(-1.638,.018,-.26),
          (-1.58,-.133,-.338),(-1.593,-.259,-.414)],.012,NICKEL,root,soft=True)
    # A second shallower box above an angled three-rail carrier.
    up=group('快递滑槽  /  Courier tray',(-1.19173,-.12926,-.20287),(-29.412,-17.095,-28.162),root,sz=.067)
    high=crate('把立前筐  /  Mail basket',up,(.0,.0,-.095),(.0,0,.0),(.207,.395,.19),COLD,8)
    livery(high,[(('Girth','Cross slat','Box edge'),'Baked enamel'),(('Long slat','Socket'),'Pearlescent')],True)
    box('Cargo label',(.104,.083,-.003),(.012,.173,.158),'Pearlescent',.003,up)
    for k in (-1.,1.):
        rod('Cargo handle',(-.112,.157*k,-.055),(.101,.157*k,-.055),.0078,NICKEL,14,up)
    for k in [-1,1]:
        rod('Skid',(-.103,k*.076,-.116),(.234,k*.076,-.116),.01,NICKEL,16,up)
        rod('Retainer',(-.028,k*.076,-.11),(-.037,k*.06,-.328),.0091,STEEL,16,up)
    box('Satchel',(.0,-.039,-.124),(.189,.278,.063),'Clamp nickel',.015,up)
    rim('Retainer',(0,.0,-.199),.211,.338,.028,.0064,BRIGHT,up,(90,0,0))
    rim('Rack',(-.238,-.046,-.203),.307,.224,.046,.0081,'Aluminium wire',up,(90,0,0))
    for i in range(4):
        rod('Rack',(-.37,-.105+i*.041,-.207),(-.097,-.105+i*.041,-.207),.0058,NICKEL,12,up)
    back=crate('乳白储物筐  /  Perforated tray',root,(-.473,.295,-.532),(-11.,7.12,-18.),(.391,.246,.162),'Pearlescent',10)
    for k in [-1,1]:
        beam('Bracket',(-.67,k*.083+.295,-.49),(-.589,k*.061+.331,-.893),.018,.016,STEEL,.002,root)
    for k in (-1.,1.):
        pin=V((-1.233+.031*k,-.133+.063*k,-.098))
        curve('Angled aluminium mount',[(-1.146,-.301+.1*k,-.407),(-1.182,-.204+.075*k,-.24),pin],.0171,STEEL,root,soft=True)
        curve('Back of tray',[(-1.575,-.243+.086*k,-.479),(-1.55,-.163+.079*k,-.38),
              (-1.448,-.181+.094*k,-.354),(-1.174,-.231+.086*k,-.284)],.0119,NICKEL,root,soft=True)
    mount(cap,b,root);mount(up,b,root);mount(back,b,root)
    livery(back,[(('Box edge','Girth','Socket'),'Knife edge')],True)
    fog.pair(b,.039,.613);fog.pair(up,.139,.516);fog.pair(back,.431,.072)
    fog.pair(handle,.153,.591)
    return w

def city_high(w,root):
    """This rack is sprung at the head. The front wheel is canted independently
    of the rear, around its own axle support. The whole front still steers."""
    b,t,f,r,c=w
    remove_group(b,('Rear rack','Cable'))
    new_seat(w,root,'endS',9.6,1.093)
    first=f.parent
    remove_group(first,('Blade','Fork socket','Dynamo lamp','Lens','Front fender'))
    bar=raised(w,root,'外沿亮把  /  Halo','barR','barL','barEnd',.012,.017,BRIGHT)
    rx,rz,s,*co=M.FORK_ROLL
    mounting=group('折叠前叉   /   Fork cant',co,(rx,0.,rz),root,sz=.062)
    mounting['setup']='前叉倾角与轮圈偏摆分别调整'
    f.parent=mounting;f.location=(0.,0.,0.);f.scale=(s,)*3
    guard=pd.arcguard('弧形挡泥板',(0,0,0),3.74,138.4,'Pearlescent',mounting,True);guard.scale=(s,)*3
    bpy.context.view_layer.update()
    for k in [-1.,1.]:
        end=mounting.matrix_world.inverted()@first.matrix_world@V((.437,.032*k,.375))
        curve('Blade',[(.0,k*.054,.0),(.038,k*.051,.041),end+V((.018,.023*k,-.09)),end+V((.0,.014*k,-.03)),end],
              .0127,'Pearlescent',mounting,soft=True)
        rod('Socket',end+V((.004,.021*k,-.061)),end,.0149,BRIGHT,18,mounting)
        curve('White guard trim',[(.368*cos(rad(a)),k*.022,.368*sin(rad(a)))for a in np.linspace(11.,137.,76)],
              .0056,NICKEL,guard)
    mount(mounting,first,root)
    alloy.split_rim(f,NICKEL,BRIGHT,NICKEL)
    alloy.split_rim(r,'Aluminium wire',BRIGHT)
    livery(b,[(('Seat stay','Chain stay','Top tube','Seat tube','Down tube'),'Pearlescent')])
    for ob in b.children:
        if ob.name.startswith('Rear fender'):
            livery(ob,[('Rear fender','Pearlescent')])
            for k in [-1.,1.]:
                curve('Trim',[(.37*cos(rad(a)),.022*k,.37*sin(rad(a)))for a in np.linspace(27.,182.,60)],.0042,NICKEL,ob)
    # Folded double stand extending above the rear tyre
    stand=alloy.twin_leg(b,'Aluminium wire');stand.location=(-.535,0.,0.)
    stand.rotation_euler.y=rad(158.4)
    stand.scale=(.631,.693,.728)
    fog.pair(b,.061,.498);fog.pair(first,.139,.428);fog.pair(bar,.113,.183)
    fog.pair(guard,.19,.499);fog.slash(mounting,.431)
    swingarm(w,root,M.RETURN_HIGH)
    return w

def city_low(pack,root):
    b,t,f,r,c=pack
    remove_group(b,('Cable',))
    remove_group(f.parent,('Lens','Dynamo lamp'))
    new_seat(pack,root,'lowS',-3.2,1.367)
    saddle_springs(b)
    raised(pack,root,'斜梁前把  /  Cruiser','lowHandle',(1.11,-.08,-.442),(1.457,.247,-.493),.0141,.032,NICKEL)
    alloy.split_rim(r,'Aluminium wire',BRIGHT)
    alloy.split_rim(f,'Dark rim','Clamp nickel')
    livery(b,[(('Step-through','Main rail'),'Pearlescent'),(('Chain cover','Seat tube','Chain stay'),COLD)])
    rack=next(o for o in b.children if o.name.startswith('Rear rack'))
    for k in [-1.,1.]:
        rod('Overhang',(-.193,.081*k,.026),(.187,.081*k,.026),.0081,NICKEL,12,rack)
        curve('Clip',[(-.193,.081*k,.031),(-.167,.081*k,.069),(-.027,.081*k,.066),
          (.131,.081*k,.054),(.191,.081*k,.027)],.0071,BRIGHT,rack,soft=True)
        box('Rack boot',(-.021,k*.058,.005),(.323,.023,.036),BURN,.004,rack)
    rim('Top rail',(0,0,.058),.419,.182,.035,.0081,NICKEL,rack,(90,0,0))
    for ring in b.children:
        if ring.name.startswith('Step-through'):alloy.assign(ring,'Aluminium wire')
    for k in [-1.,1.]:
        curve('Cruiser secondary rail',[(-.167,.023*k,.241),(.079,.012*k,.213),(.303,.0,.267),(.403,.0,.411)],
              .0094,'Aluminium wire',b,soft=True)
        curve('Saddle welt',[(-.143,.043*k,.061),(-.099,.077*k,.089),(-.031,.051*k,.084),
               (.083,.013*k,.098)],.0053,NICKEL,next(o for o in b.children if o.name.startswith('Saddle /')),soft=True)
    fog.pair(b,.036,.666);fog.pair(f.parent,.154,.711)
    swingarm(pack,root,M.RETURN_LOW,True)
    return pack

def dropout(w,root):
    b,t,f,r,c=w
    saddle_springs(b)
    new_seat(w,root,'farS',-7.3,1.141)
    hoop=alloy.twin_leg(b,NICKEL);hoop.location=(-.535,0.,.0)
    hoop.rotation_euler.y=rad(3.5);hoop.scale=(.879,)*3
    remove_group(f.parent,('Grip','Bell','Raised bar','Lever','Brake lever wire','Knarled','Clamp','Stem neck'))
    alloy.split_rim(r,'Aluminium wire',NICKEL)
    alloy.split_rim(f,'Dark rim','Clamp nickel')
    fog.pair(b,.104,.677)
    livery(r,[(('Hub core','Cassette','Rotor','Nipples'),'Clamp enamel')])
    return w

def forebasket(root):
    # A front-mounted sealed box. Two U brackets straddle its steering tube.
    main=pd.bike('竖装载货车    /    Freight',(.358,.517,-.136),(7.6,-9.3,-100.7),root,idx=9,fancy=True,speed=.917)
    b,t,f,r,c=main
    remove_group(f.parent,('Lens','Dynamo lamp','Raised bar','Grip','Clamp','Knarled','Bell','Brake lever wire','Lever','Head stem','Stem neck'))
    remove_group(b,('Rear rack','Cable','Saddle /'))
    t.rotation_euler.z=rad(24.7)
    bpy.context.view_layer.update()
    raised(main,root,'直立把  /  Sweep',(-.261,.172,.614),(-.479,.013,.493),M.PINS['forkGrip'],.0117,.037,NICKEL)
    a=group('黑色上箱    /    Box posts',(.285,-.137,.451),(-7.81,-6.74,13.54),root,sz=.061)
    box('Canvas cargo',(.0,.0,.094),(.183,.271,.177),'Waxed canvas',.013,a)
    box('Lid',(.0,.0,.169),(.197,.285,.071),COLD,.012,a)
    rim('Rolled seam',(0.,0.,.207),.193,.273,.018,.0043,STEEL,a,(90,0,0))
    rim('Binding',(0.,0.,.154),.196,.287,.016,.0042,BURN,a,(90,0,0))
    for k in [-1.,1.]:
        beam('Load strap',(.042*k,-.141,.0),(.042*k,-.141,.198),.0081,.012,'Ribbed grip',.001,a)
        rod('Wire riser',(-.073*k,-.102,-.277),(-.084*k,-.124,.087),.0068,STEEL,12,a)
        rod('Fork strut',(-.073*k,-.102,-.277),(-.081*k,.095,-.016),.0093,'Clamp nickel',12,a)
        curve('Lock',[(.069*k,.099,-.008),(.089*k,.149,-.051),(.091*k,.131,-.114),
              (.086*k,-.104,-.114),(.086*k,-.139,-.069),(.069*k,-.135,.039)],.0071,STEEL,a,soft=True)
    for z in (-.034,.011,.126):
        rim('Cradle',(.0,0,z),.205,.312,.034,.0081,COLD,a,(90,0,0))
    mount(a,f.parent,root)
    livery(b,[(('Seat stay','Seat tube','Head tube','Chain stay','Step-through'),BURN)])
    for dx in [-.018,.018]:
        curve('Handle stay',[(.25+dx,-.22,.439),(.125+dx,-.13,.531),(-.034+dx,-.121,.604),
            (-.273+dx,.211,.571),(-.398+dx,.228,.469)],.0071,NICKEL,root,soft=True)
    alloy.split_rim(f,'Dark rim','Clamp nickel')
    alloy.split_rim(r,NICKEL,'Aluminium wire')
    fog.pair(b,.244,.429);fog.pair(f.parent,.187,.723);fog.pair(a,.056,1.15)
    fog.slash(a,1.431);fog.slash(f,.54)
    # A second wheel and a saddle at the trailing edge of the carrier.
    other=pd.bike('反向平衡    /    Counterweight',(.646,-.113,-.407),(-7.78,35.21,84.),root,idx=6,fancy=True,speed=-1.174)
    o,t,f,r,c=other
    t.rotation_euler.z=rad(31)
    remove_group(o,('Rear rack','Cable'))
    remove_group(f.parent,('Bell','Knarled','Grip','Lever','Brake lever wire','Raised bar','Clamp','Stem neck'))
    bpy.context.view_layer.update()
    new_seat(other,root,(.534,-.18,.328),-23.,1.167)
    saddle_springs(o)
    alloy.split_rim(r,'Pearlescent',NICKEL)
    bumper=pd.arcguard('Double fender',(-.535,0.,.0),16.,129.1,NICKEL,o,False)
    bumper.scale=(1.023,)*3
    fog.pair(o,.182,.44);fog.pair(r,.233,.611)

def shading(root):
    # Additional rigid bikes behind the visible seven. Depth and lean vary at each
    # mount, giving a lattice in parallax between the two vertical forks.
    layout=[
       # x y z rx ry rz size variant steer
      (.326,.761,-.432,-34.,31.,16.,.989,5,27.),
      (.604,.847,-.223,14.,-15.,109.,1.084,1,-19.),
      (.776,.385,-.693,19.,-64.,68.,1.027,4,23.),
      (.441,.111,-.889,21.,-14.,-63.,1.096,3,28.),
      (.213,.021,-1.211,-19.,25.,31.,.946,5,24.),
      (.786,.199,-1.316,5.,-8.,262.,1.093,9,21.),
      (1.406,.123,-1.38,11.,13.,35.,.987,3,12.),
      (-.197,.624,-1.648,13.,18.,61.,1.041,1,27.),
      (-.376,-.344,-1.625,-16.,-24.,-6.,1.168,0,43.),
      (-.862,-.411,-1.838,5.,-24.,-139.,.911,6,-17.),
      (-.521,-.71,-1.863,-15.,9.,126.,.933,4,19.),
      (.363,-.492,-1.861,-15.,-9.,-48.,1.239,2,-23.),
      (.451,.75,-1.31,17.,78.,68.,.986,3,46.),
      (.887,.075,-1.827,39.,131.,166.,1.06,9,15.),
      (1.441,-.484,-1.341,-27.,-149.,-171.,1.19,1,-14.),
      (-.148,.264,-1.773,46.,96.,-61.,1.131,4,-8.)]
    for j,(x,y,z,rx,ry,rz,s,k,rz2) in enumerate(layout):
        b,t,f,r,c=pd.bike('背景车   /  Lower hub %02d'%(j+1),(x,y,z),(rx,ry,rz),root,idx=k,speed=1.618*cos(j*1.15))
        b.scale=(s,)*3;t.rotation_euler.z=rad(rz2)
        if j in (0,1,2,3,6,9,11,13,14):
            remove_group(f.parent,('Basket /','Grip','Lever','Brake lever wire','Raised bar','Knarled','Bell','Clamp'))
            remove_group(b,('Rear rack','Saddle /','Cable'))
        for wheel in (f,r):
            remove_group(wheel,('Spoke reflector',))
            alloy.split_rim(wheel,'Dark rim','Clamp nickel' if j>=6 else 'Aluminium wire')
        livery(b,[(('Seat stay','Step-through','Main rail','Down tube','Top tube','Head tube','Seat tube','Chain stay','Rear fender','Front fender','Blade'),COLD),
                  (('Rack','Upright','Mudguard stay','Axle nut','Hub core','Grip','Cassette','Rim seam'),BURN)],True)
        fog.pair(b,[.432,.491,.221,.101,.164,.127,.119][j] if j<7 else .057,.42)
    # Nested U-racks near the cranks
    q=group('下层折叠架  /   Under rack',(.468,-.917,-.932),(6.,-13.,-17.),root)
    for side in (-1,1):
        for z in (.0,.072):
            rim('Lower rim',(.0,.0,z),.421,.182,.031,.0078,'Clamp nickel',q,(90,0,0))
        for x in [-.182,.016,.152]:
            rod('Stanchion',(x,.082*side,.003),(x,.082*side,.069),.0062,STEEL,12,q)
        rod('Stay',(-.182,.082*side,.002),(.054,.046*side,-.337),.0087,STEEL,12,q)
    for y in [-.062,.017,.063]:
        rod('Coil',(-.163,y,.041),(.184,y,.041),.0068,'Aluminium wire',12,q)

def build(root):
    main=collection('10    ·    主车阵   /   Seven bikes')
    for tag,name,kind,speed,details in [
       ('top','01  ·  左上通勤车',9,.826,topcoat),
       ('small','02  ·  银色后货架',6,-.912,top_rack),
       ('central','03  ·  中央黑色公路车',6,.817,central),
       ('urban','04  ·  双层货箱',5,-1.347,urban),
       ('bright','05  ·  逆光折叠车',6,-.822,city_high),
       ('edge','06  ·  右侧银色挂架',9,1.114,city_low),
       ('left','07  ·  左侧车尾',6,.382,dropout)]:
        section(name,main)
        b=newbike(tag,name,root,kind,speed)
        bpy.context.view_layer.update()
        details(b,root)
    section('11   ·   中轴    /   Uprights')
    forebasket(root)
    section('12   ·   底部车架    /   Parallax')
    shading(root);fillers(root)

def swingarm(w,root,angles0,bottom=False):
    """Rear wheel, support and stays form an adjustable cambered unit."""
    chassis,turn,f,r,crank=w
    remove_group(chassis,('Rear fender','Chain stay','Seat stay','Dropout','双脚撑'))
    rx,rz,size,*ax=angles0
    a=group('后叉独立摆角  /  Swing arm',ax,(rx,.0,rz),root,sz=.077)
    r.parent=a;r.location=(0.,0.,0.);r.scale=(size,)*3
    guard=pd.arcguard('后轮护板',(0.,0.,0.),-16,156.,COLD,a,True)
    guard.scale=(size,)*3
    bpy.context.view_layer.update()
    for k in [-1.,1.]:
        p=a.matrix_world.inverted()@chassis.matrix_world@V((-.213,k*.015,.546))
        v=a.matrix_world.inverted()@chassis.matrix_world@V((-.088,k*.031,-.038))
        tip=V((0.,k*.061,.0))
        rod('Seat stay',tip,p,.0098,BURN,14,a)
        rod('Chain stay',tip,v,.0128,BURN,16,a)
        rod('Seat stay cap',p.lerp(tip,.74),p.lerp(tip,.93),.0111,STEEL,14,a)
        pd.spin_parts('Dropout','y',tip,.0191,.0093,STEEL,a,12)
        curve('Rear trim',[(.363*cos(rad(t)),k*.023,.363*sin(rad(t)))for t in np.linspace(17.,156.,64)],
              .0031,NICKEL,guard)
        if bottom:
            rack=next(o for o in chassis.children if o.name.startswith('Rear rack'))
            mid=a.matrix_world.inverted()@rack.matrix_world@V((-.127,.068*k,.0))
            rod('Over axle',tip,mid,.006,STEEL,12,a)
    alloy.split_rim(r,'Dark rim','Aluminium wire' if bottom else 'Polished spokes','Clamp enamel')
    for ob in r.children:
        if ob.name.startswith('Reflective bead'):alloy.assign(ob,NICKEL if bottom else 'Aluminium wire')
    curve('Silver tail',[(.317*cos(rad(t)),-.016,.317*sin(rad(t)))for t in np.linspace(-110.,12.,65)],.0039,BRIGHT,guard)
    if not bottom:
        livery(r,[(('Hub core','Cassette','Rotor','Nipples','Axle nut'),'Ribbed grip')])
        stand=alloy.twin_leg(a,NICKEL)
        stand.rotation_euler.y=rad(233.)
        stand.scale=(.694,)*3
        rod('Leg pin',(.056,-.057,.041),(.174,-.064,.157),.0057,BRIGHT,12,a)
        livery(chassis,[(('Seat tube','Top tube','Down tube'),'Clamp enamel')])
        saddle=next(o for o in chassis.children if o.name.startswith('Saddle /'))
        for k in [-1.,1.]:
            curve('Seat welt',[(-.12,.059*k,.074),(-.081,.076*k,.088),(-.026,.061*k,.082),
                (.035,.027*k,.092),(.083,.012*k,.099)],.0047,NICKEL,saddle,soft=True)
    else:
        remove_group(rack,('Rack legs','Rack tie'))
        for k in [-1.,1.]:
            curve('Latch',[(.0,.05*k,.0),(-.088,.071*k,-.26),(-.096,.036*k,-.337),
                (.018,.021*k,-.366),(.112,.07*k,-.29),(.126,.048*k,-.223)],
                .0073,NICKEL,a,soft=True)
    mount(a,chassis,root)
    fog.pair(a,.049 if bottom else .027,.361)

def fillers(root):
    """Rear half of the cluster, thin flared chrome from between dark frame tubes."""
    section('13  ·  背面及边缘   /  Edge returns')
    # Foreshortened upright with curved fenders. Its near wheel overlaps the
    # central basket, its far fork completes the triangle below the bright hub.
    for j,(p,rot,amt,sz,idx,steer0) in enumerate([
       ((.574,.343,-.283),(7.7,31.8,61.),.31,1.053,6,21.45),
       ((.666,-.319,-.547),(18.,62.,117.4),.22,.87,1,-12.3),
       ((.776,.211,-.265),(5.,-19.3,77.6),.32,.883,6,-13.2),
       ((1.459,.466,-1.102),(11.7,18.,-22.7),.174,.917,9,18.4),
       ((-1.086,-.016,-1.048),(7.7,19.,21.),.088,.917,6,-13.),
       ((1.004,-.111,-1.539),(22.,-12.,-168.),.156,1.011,9,26.3),
       ((-.692,-.773,-1.854),(-15.,11.,154.8),.036,1.137,1,-26.8)]):
        pack=pd.bike('夹层车   /   Insert %d'%(j+1),p,rot,root,idx=idx,fancy=j in (0,1,4),speed=1.373*cos(j+.23))
        b,t,f,r,c=pack
        b.scale=(sz,)*3;t.rotation_euler.z=rad(steer0)
        remove_group(b,('Saddle /','Rear rack','Cable'))
        remove_group(f.parent,('Lens','Dynamo lamp','Bell','Knarled','Grip','Lever','Brake lever wire','Raised bar','Clamp','Stem neck','Head stem'))
        livery(b,[(('Seat stay','Seat tube','Chain stay','Head tube','Front fender','Rear fender','Blade','Top tube','Down tube'),COLD)],True)
        for wheel in [r,f]:
            remove_group(wheel,('Spoke reflector',))
            alloy.split_rim(wheel,'Dark rim' if j>2 else 'Aluminium wire','Aluminium wire' if j!=2 else NICKEL)
        if j<=2:
            for ob in b.children_recursive:
                if ob.name.startswith(('Rear fender •','Front fender •','Rotor spokes','Fork socket')):alloy.assign(ob,'Clamp nickel')
        fog.pair(b,amt,.344)
    # Hanging pump and its steel straps, immediately in front of the lower wheels.
    p=group('手泵及前支架  /  Pump',(-.69,-.972,-1.309),(-11.42,-16.34,-14.),root,sz=.17)
    for k in (-1.,1.):
        curve('管夹',[(k*.44,-.013,-.178),(k*.427,-.011,.017),(k*.292,.0,.128),
              (k*.18,.067,.143),(k*.061,.012,.077),(.0,.0,.031)],.026,COLD,p,soft=True)
        rod('Stay',(.412*k,-.018,-.129),(.369*k,.187,-.293),.0243,STEEL,15,p)
        rod('Shoulder',(.39*k,-.014,-.183),(.36*k,-.017,-.43),.0333,BURN,17,p)
        rod('Brace',(.056*k,.0,.034),(.229*k,.067,.127),.0197,STEEL,14,p)
        ball('Chrome cap',(.344*k,.019,.121),(.044,.036,.039),STEEL,16,p)
    box('Case',(.0,.0,-.117),(.739,.167,.287),'Stove enamel',.074,p,seg=6)
    rim('Piping',(.0,-.086,-.114),.689,.227,.073,.0071,'Clamp enamel',p)
    for i in range(3):rim('Side moulding',(.0,-.088,-.126+i*.016),.613,.136,.049,.0034,BURN,p)
    fog.pair(p,.021,.83)
