"""Independent bicycle hardware. The stock city frames and their articulated forks
live in pedal.py. The close-ups get pressed stays, reflectors, a twin-leg stand,
engraved braking surfaces, molded tread blocks and riveted mudguards here.
All coordinates are metres. Local +X points to the front hub.
"""
from rig import *
import pedal as pd

def gleam(n,curve0,base=.43,rough=.24,metal=.7):
    """An adjustable photometric response for reflective tape and chrome returns."""
    m=emit(n,0.,base,rough,metal)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    if isinstance(curve0,(list,tuple)):power(m,*curve0)
    else:bsdf(m).inputs['Emission Strength'].default_value=curve0
    return m

def assign(o,m):
    if not o.data or not getattr(o.data,'materials',None):return
    if o.material_slots:
        o.material_slots[0].link='OBJECT';o.material_slots[0].material=material(m)

def split_rim(w,bead,radial=None,polish=None):
    for o in list(w.children):
        if o.name.startswith(('Reflective bead','Double walled rim')):assign(o,bead)
        if o.name.startswith('32 × crossed spokes'):assign(o,radial or bead)
        if polish and o.name.startswith(('Rotor','Hub core','Axle nut','Nipples','End bolt')):assign(o,polish)

def tire_profile(w,r=.341,a=.028):
    # Continuous crown, two bead seats, two small tread grooves. Profile swept in local XZ.
    shape=[]
    for j in range(55):
        t=TAU*j/54
        depth=.00105*exp(-((abs(sin(t))-.426)/.072)**2) if cos(t)>.3 else 0
        shape.append((r+a*cos(t)-depth,a*.947*sin(t)))
    for ch in tuple(w.children):
        if ch.name.startswith(('Tyre','Edge','Directional tread')):
            bpy.data.objects.remove(ch,do_unlink=True)
    lathe('胎冠  /  Sidewall and rain channels',(0,0,0),shape,pd.TYRE,180,w,(90,0,0),seal=False)
    for i in (-1,1):
        torus('Bead seat ridge',(0,.0255*i,0),.343,.00124,'Puncture belt',144,w,(90,0,0),8)
        torus('Vulcanised seam',(0,.0205*i,0),.3247,.00108,pd.TYRE,144,w,(90,0,0),8)
    grooves=[]
    for k in range(148):
        for i in (-1,1):
            pts=[]
            for j in range(7):
                phi=j*.193+.052
                t=TAU*k/148+.037*(1-cos(phi))+(.003 if i>0 else 0)
                c=r+a*cos(phi)
                pts.append((c*cos(t),i*.947*a*sin(phi),c*sin(t)))
            grooves.append(pts)
    pd.wires('模压胎纹  /  Herringbone',('herringbone',r,a),grooves,.00084,'Cut rubber',w,res=1)
    # Real, hollow extruded cross section; the black annuli read between bright strips.
    for d in (-1,1):
        for v in (.3068,.3148):torus('磨痕  /  Brake track',(0,d*.0139,0),v,.00087,IRON,160,w,(90,0,0),6)

def whitewall(hub,reflect):
    """Raised strip on the inner flange. A fine break separates the flange from the brake track."""
    for d in (-1.,1.):
        profile=[(.3185,.014),(.3199,.0173),(.323,.0209),(.331,.0252),(.335,.0259),(.336,.0256),(.33,.022),(.32,.0128),(.3185,.014)]
        lathe('胎侧反光条  /  Sidewall',(.0,.0,.0),[(a,b*d) for a,b in profile],reflect,176,hub,(90,0,0),seal=False)
        torus('Edge of tape',(0,.0218*d,0),.3239,.00052,'Puncture belt',160,hub,(90,0,0),6)
        torus('Wear ridge',(0,.0256*d,0),.333,.00041,ALU,160,hub,(90,0,0),6)
def eyes(p,metal,front=False):
    """Folded pressed-steel slotted axle tabs; the aperture is geometric."""
    same=metal
    shade=gleam('扳片  /  斜面',[(814,.01),(822,.46),(834,1.77),(838,2.914),(842,2.566),(843,.034),(845,.002)],.316,.233,.91) if front else same
    for sign in (-1,1):
        metal=shade if sign<0 else same
        hinge=group('扳片转轴   /   Lug pivot',p=p,sz=.028)
        loc=(-.108,.073,-.094) if sign>0 else (-.107,-.087,-.083)
        tab=group(('里' if sign>0 else '外')+'侧开孔扳片  /  Axle lug',loc,
                  (-1.89,-50.52,-14.43) if sign>0 else (19.94,-48.77,-24.76),hinge,sz=.016)
        if front and sign<0:
            # The outer eye twists on the pivot as the latch crosses the lens.
            rotate(tab,(814,(19.94,-48.77,-24.76)),(835,(17.,-49.4,-20.6)),
                   (838,(6.97,-51.39,-8.)),(841,(-2.92,-51.63,4.78)),
                   (842,(-8.,-51.21,11.24)),(844,(-13.4,-50.46,18.3)),(845,(-6.78,-51.35,9.62)))
        if front and sign>0:
            rotate(hinge,(814,(0,0,0)),(842,(0,0,0)),(843,(0,-4.1,0)),(844,(0,-13.8,0)),(845,(0,-25.4,0)))
        pts=rounded(.0436,.064,.013,6);hole=rounded(.022,.046,.0091,6)
        n=len(pts);verts=[];faces=[]
        for y in (-.0033,.0033):
            for shape in (pts,hole):verts.extend((x,y,z) for x,z in shape)
        for k in range(n):
            j=(k+1)%n
            faces.extend([(k,n+k,n+j,j),(2*n+k,2*n+j,3*n+j,3*n+k),(k,j,2*n+j,2*n+k),
                          (n+k,3*n+k,3*n+j,n+j)])
        mesh('纺锤孔 / Punched tab',verts,faces,metal,p=tab,bevel=.0013)
        plate('Transition',[(.014,.03),(.033,.023),(.049,.021),(.056,.008),(.052,-.019),(.014,-.03)],.0064,metal,tab,b=.0015)
        rod('Pivot',(.025,0,0),(.087,0,.004),.012,ALU,16,tab)
        rod('Bent stay',loc,(0,sign*.062,0),.0094,ALU,12,hinge)
        pd.spin_parts('Axle plate','y',(0,sign*.066,0),.029,.008,metal,p,22)
        pd.spin_parts('Locknut','y',(0,sign*.074,0),.019,.013,IRON,p,6)
        pd.spin_parts('Axle end','y',(0,sign*.084,0),.012,.009,STEEL,p,16)
def twin_leg(p,metal):
    b=group('双脚撑   /   centre stand',(0,0,0),p=p,sz=.13)
    # Independent parent allows the stand to fold about the axle.
    path=[(.0,-.079,.004),(-.006,-.085,-.04),(-.013,-.093,-.058),(.016,-.104,-.093),(.024,-.127,-.157),
          (.082,-.149,-.358),(.091,-.148,-.401),(.092,-.124,-.437),(.091,-.081,-.446),
          (.089,.081,-.446),(.088,.124,-.437),(.085,.148,-.401),(.08,.149,-.358),
          (.023,.127,-.157),(.016,.104,-.093),(-.013,.093,-.058),(-.006,.085,-.04),(.0,.079,.004)]
    curve('U 形钢管  /  Stand hoop',path,.0117,metal,b,res=4,soft=True)
    for j in [-1,1]:
        rod('Foot pad',(.09,-.126*j,-.436),(.089,-.081*j,-.445),.0105,STEEL,16,b)
        pd.spin_parts('Torsion washer','y',(.0,.08*j,0),.026,.008,ALU,b,32)
        p0=V((.002,j*.086,.005));p1=V((.065,j*.125,-.154))
        vv=[]
        for k in range(84):
            u=k/83;t=TAU*11*u
            vv.append(p0.lerp(p1,u)+V((.0052*cos(t),.0052*sin(t),0.)))
        if j>0:curve('回位簧  /  Coil',vv,.00083,IRON,b,res=1)
    return b

def fender(p,metal,prism):
    # A narrow rib runs along the rolled rim of the guard.
    pts=[];faces=[]
    for a in range(77):
        t=rad(22+167*a/76)
        for k in range(13):
            u=1.18*(k/6-1.)
            rr=.355+.033*cos(u)
            pts.append((rr*cos(t),.039*sin(u),rr*sin(t)))
            j=len(pts)-1
            if a*k:faces.append((j-14,j-13,j,j-1))
    mesh('压弯后挡泥板  /  Rolled steel',pts,faces,'Guard enamel',p=p,smooth=True)
    for side in (-1,1):
        curve('Rolled edge',[(.368*cos(rad(22+i*167/76)),side*.036,.368*sin(rad(22+i*167/76)))for i in range(77)],.0026,metal,p)
        rod('Stainless stay',(0,side*.053,.012),(-.366,.034*side,.054),.0021,STEEL,10,p)
    plate0=group('后反光片  /  Reflector',(-.35,0,.18),(0,-34,0),p,sz=.045)
    box('Pressed socket',(0,0,0),(.029,.051,.057),IRON,.006,plate0)
    box('Prism',(-.016,0,0),(.013,.046,.049),prism,.004,plate0)
    for k in range(7):
        rod('Fresnel ridge',(-.023,-.021,.0064*(k-3)),(-.023,.021,.0064*(k-3)),.001,prism,6,plate0)
    rack=group('后货架   /   Luggage carrier',(-.045,0,.407),p=p,sz=.114)
    rim('Carrier hoop',(-.013,0,0),.41,.147,.034,.0059,metal,rack,(90,0,0),9)
    for side in (-1,1):
        rod('Diagonal rack brace',(.045,side*.052,-.407),(-.185,side*.064,0),.0054,metal,12,rack)
        rod('Rack lower tie',(.045,side*.05,-.399),(.161,side*.065,0),.0046,metal,12,rack)
        rod('Compression bar',(-.175,side*.026,.003),(.16,side*.026,.003),.0038,STEEL,12,rack)
        rod('Rack extension',(.192,side*.067,0),(.318,side*.018,.086),.0044,ALLOY,10,rack)
    for k in range(4):
        rod('Rack crossmember',(-.131+k*.086,-.069,0),(-.131+k*.086,.069,0),.0035,ALLOY,10,rack)

def clear_standard(a,w):
    for o in list(a.children):
        if o.name.startswith(('Rear rack','Rear fender')):
            for ob in reversed(list(o.children_recursive)):bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.objects.remove(o,do_unlink=True)
    for o in list(w.children):
        if o.name.startswith(('Rotor','Spoke reflector','Cassette')):bpy.data.objects.remove(o,do_unlink=True)

def closeup(pack,m,tyre=True):
    a,steer,fw,rw,crank=pack
    clear_standard(a,rw)
    o=group('承载轴   /   Rear bearing',(-.535,0,0),p=a,sz=.091)
    if tyre:
        tire_profile(rw)
        whitewall(rw,m['rim'])
    eyes(o,m['tab'],tyre)
    twin_leg(o,m['stand']);fender(o,m['strip'],m['prism'])
    split_rim(rw,m['rim'],m['wire'],m['nut'])
    return o
def pannier(a):
    c=group('硬壳边箱  /  Pannier',(-.53,0,.379),p=a,sz=.09)
    box('Top cover',(0,0,.055),(.442,.297,.103),'Soft case',.043,c)
    box('Locking seam',(0,0,.007),(.441,.299,.022),IRON,.009,c)
    box('Pan',(0,0,-.039),(.418,.272,.092),'Soft case',.026,c)
    for k in range(3):
        rim('Chrome keeper',(0,0,-.084-k*.001),.452-k*.101,.299-k*.077,.043,.0051,STEEL,c,(90,0,0))
    for j in (-1,1):
        box('Catch',(-.219,.079*j,.003),(.012,.049,.043),ALLOY,.003,c)
        rod('Outer rail',(-.206,j*.14,-.078),(.206,j*.14,-.078),.0084,ALLOY,8,c)
def metal_set():
    mat('Guard enamel',.099,.777,.208,.018,86.,grain=.233)
    mat('Cut rubber',.014,.008,.54,.069,99.,grain=.806)
    mat('Soft case',.029,.087,.39,.14,118.,grain=.34)

def returned_light(m,amount=1.,direction=(-.43,.42,.79),floor=.0,hi=.90,level=.63,rim=.47,lower=1.17,band=.71):
    """An adjustable silver reflection gradient driven by the actual shading normal.
    Includes bounced strip light and grazing-angle accents, gated by world height.
    For tape, 'floor' retains the original photometric response in shadow.
    """
    m=material(m)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    nt=m.node_tree;bs=bsdf(m);link=nt.links.new
    def N(k,x,y):
        obj=nt.nodes.new('ShaderNode'+k);obj.location=(x,y);return obj
    def math0(kind,one,two,x,y):
        o=N('Math',x,y);o.operation=kind
        for i,val in enumerate((one,two)):
            if isinstance(val,(float,int)):o.inputs[i].default_value=val
            else:link(val,o.inputs[i])
        return o.outputs[0]
    geo=N('NewGeometry',-1660,1080)
    dot=N('VectorMath',-1390,1210);dot.operation='DOT_PRODUCT'
    link(geo.outputs['Normal'],dot.inputs[0]);dot.inputs[1].default_value=direction
    facing=N('LayerWeight',-1390,841);facing.inputs[0].default_value=.61
    top=math0('MULTIPLY',dot.outputs[1],1.-rim*.65,-1130,1110)
    side=math0('MULTIPLY',facing.outputs['Facing'],rim,-1130,856)
    signal=math0('ADD',top,side,-927,1121)
    cut=N('MapRange',-706,1118);cut.inputs['From Min'].default_value=level
    cut.inputs['From Max'].default_value=hi;cut.clamp=True
    cut.label='反光范围  /  Return'
    link(signal,cut.inputs['Value'])
    height=N('SeparateXYZ',-1230,655);link(geo.outputs['Position'],height.inputs[0])
    fade=N('MapRange',-908,675);link(height.outputs['Z'],fade.inputs[0]);fade.clamp=True
    fade.inputs['From Min'].default_value=lower;fade.inputs['From Max'].default_value=lower+band
    strength=math0('MULTIPLY',cut.outputs[0],fade.outputs[0],-472,927)
    gain=math0('MULTIPLY',strength,1.-floor,-274,903)
    bias=math0('ADD',gain,floor,-83,843)
    link(bias,bs.inputs['Emission Color'])
    if amount is not None:bs.inputs['Emission Strength'].default_value=amount
    return m
def backscatter(gain=1.,height=1.72):
    for name,k in [(pd.RIM,2.26),('Polished spokes',2.87),('Bicycle hub',1.93),
                   (pd.BIKE,.41),('Commuter',.68),('Burnished paint',.86),(pd.SILK,1.44),
                   ('Grip',.16),('Carrier',1.3),('Guard enamel',.173),('Amber reflector',1.21)]:
        returned_light(name,k*gain,lower=height)
    for name,k in [(STEEL,1.15),(ALLOY,1.43),(ALU,1.63),(CHROME,1.81)]:
        returned_light(name,k*gain,rim=.34,hi=.891,level=.685,lower=height+.097)
