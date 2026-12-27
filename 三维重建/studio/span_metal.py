"""Crossing 03 • physical steel sections, trims and directional highlights.
Wet rolled plate reflects a row of slit lights. A separate brushed coat is
evaluated in the local frame of the part. It cannot illuminate other parts.
"""
from span_motion import *
from span_lights import receiver,sunlight
PITCH_W=2.0205
PITCH_E=1.9728
CLOSE=0.;PATH=3.8997;INNER=5.9379;AWAY=9.706
WEB='Iron | web';EDGE='Iron | rolled edge';BLACKENED='Iron | scale'
COLD='Iron | sheet';BOLT='Iron | countersunk head'
WIRE='Cable | blackened strand'
DULL='Cable | dark satin'

def glint(label,val,lo=.05,stretch=(1.4,1.,1.),seed=4,cut=(.29,.65),top=True,rough=.198,v=.16,metal=.94):
    """A specular catch bound to the face of an actual flange or cap.
    Each face can be reassigned or muted in the material editor.
    """
    m=mat(label,v,metal,rough,.009,37.61,grain=.28);m.cycles.emission_sampling='NONE'
    tree=m.node_tree;n=tree.nodes;link=tree.links.new
    b=bsdf(m);b.inputs['Emission Color'].default_value=rgb(1.)
    b.location=(952,177)
    next(a for a in n if a.type=='OUTPUT_MATERIAL').location=(1334,179)
    def factor(a,b,x,y):
        u=n.new('ShaderNodeMath');u.operation='MULTIPLY';u.location=(x,y)
        link(a,u.inputs[0]);link(b,u.inputs[1]);return u.outputs[0]
    tex=n.new('ShaderNodeTexCoord');tex.location=(-1067,-447)
    size=n.new('ShaderNodeVectorMath');size.operation='MULTIPLY';size.location=(-872,-446)
    size.inputs[1].default_value=stretch;link(tex.outputs['Object'],size.inputs[0])
    roughness=n.new('ShaderNodeTexNoise');roughness.location=(-663,-447)
    roughness.noise_dimensions='4D'
    salt=n.new('ShaderNodeObjectInfo');salt.location=(-1390,-715)
    rand=n.new('ShaderNodeMath');rand.operation='MULTIPLY_ADD';rand.location=(-1116,-826)
    rand.inputs[1].default_value=26.73;rand.inputs[2].default_value=seed
    link(salt.outputs['Random'],rand.inputs[0]);link(rand.outputs[0],roughness.inputs['W'])
    roughness.inputs['Scale'].default_value=2.211
    roughness.inputs['Roughness'].default_value=.649;roughness.inputs['Detail'].default_value=4.681
    roughness.inputs['Distortion'].default_value=.111
    link(size.outputs[0],roughness.inputs[0])
    rng=n.new('ShaderNodeMapRange');rng.location=(-381,-441);rng.label='Broken grain'
    rng.inputs['From Min'].default_value=cut[0];rng.inputs['From Max'].default_value=cut[1]
    rng.inputs['To Min'].default_value=lo;rng.inputs['To Max'].default_value=1.
    link(roughness.outputs['Fac'],rng.inputs[0])
    light=n.new('ShaderNodeLightPath');light.location=(-273,1)
    edge=factor(light.outputs['Is Camera Ray'],rng.outputs[0],-37,-371)
    if top:
        geo=n.new('ShaderNodeNewGeometry');geo.location=(-282,-816)
        norm=n.new('ShaderNodeVectorMath');norm.location=(-59,-817);norm.operation='DOT_PRODUCT'
        norm.inputs[1].default_value=(0.,0.,1.);link(geo.outputs['Normal'],norm.inputs[0])
        slope=n.new('ShaderNodeMapRange');slope.location=(158,-743);slope.label='Polished face'
        slope.inputs[1].default_value=.34;slope.inputs[2].default_value=.986
        slope.inputs[3].default_value=.0005;slope.inputs[4].default_value=1.
        link(norm.outputs['Value'],slope.inputs[0]);edge=factor(edge,slope.outputs[0],362,-343)
    strength=n.new('ShaderNodeValue');strength.location=(362,38);strength.label='Strip light | gain';strength.name='Reflection'
    if isinstance(val,list):key(strength.outputs[0],'default_value',val)
    else:strength.outputs[0].default_value=val
    edge=factor(edge,strength.outputs[0],597,-221);link(edge,b.inputs['Emission Strength'])
    return m


def trim_reflections():
    """Art-directed specular flags. These are physical object-space controls.
    Each locator can be keyed, offset and rotated from the scene outliner.
    """
    section('11    ·    反光灯闸   /   MIRRORS')
    def flag(name,keys):
        o=group(name,sz=.45)
        o.empty_display_type='ARROWS'
        loc(o,*[(t,(x,0.,0.))for t,x in keys])
        return o
    def gate(label,profile):
        m=G.m[label];t=m.node_tree;n=t.nodes;link=t.links.new
        target=bsdf(m).inputs['Emission Strength']
        head=target.links[0].from_socket
        bsdf(m).location=(1356,83)
        next(o for o in n if o.type=='OUTPUT_MATERIAL').location=(1751,83)
        for i,(ref,axis,a,b,k) in enumerate(profile):
            line=-789-i*408
            uv=n.new('ShaderNodeTexCoord');uv.object=ref;uv.location=(-168,line)
            x=n.new('ShaderNodeSeparateXYZ');x.location=(62,line)
            link(uv.outputs['Object'],x.inputs[0])
            u=n.new('ShaderNodeMapRange');u.location=(282,line)
            u.label=ref.name.split('  ')[0] if ref is not None else 'Feather on local axis'
            u.interpolation_type='SMOOTHERSTEP'
            u.inputs[1].default_value=a;u.inputs[2].default_value=b
            u.inputs[3].default_value=k;u.inputs[4].default_value=1.
            link(x.outputs[axis],u.inputs[0])
            mix=n.new('ShaderNodeMath');mix.operation='MULTIPLY';mix.location=(865+i*41,-476-i*227)
            link(head,mix.inputs[0]);link(u.outputs[0],mix.inputs[1]);head=mix.outputs[0]
        link(head,target)
    top=flag('Top   ·   西弦掠光',[(111,6.83),(116,5.16),(121,4.41),(124,3.57),(126,2.98),(131,1.42),(135,.04),(139,-1.37)])
    end=flag('Cut   ·   西弦熄光',[(111,6.75),(121,6.68),(131,6.187),(135,5.631),(137,5.014),(139,4.551)])
    walk=flag('West gate   ·   甬道西端',[(r[0],r[MIDDLE]+.173)for r in MOVE])
    wing=flag('Wing   ·   前横梁收光',[(111,4.46),(116,2.972),(121,2.027),(126,1.741),(131,1.791),(135,1.736),(136,1.702),(137,1.719),(138,1.872),(139,.691)])
    cut=flag('East gate   ·   甬道东端',[(111,10.475),(113,9.674),(116,7.791),(121,6.073),(126,6.19),(131,5.67),(136,5.72),(139,5.689)])
    high=flag('Background   ·   后跨灯闸',[(111,8.157),(113,8.99),(116,9.51),(121,10.233),(126,10.881),(131,11.546),(135,12.303),(139,13.12)])
    left=flag('Front   ·   前跨掠光',[(111,19.11),(113,15.81),(116,12.81),(121,9.06),(124,8.613),(126,8.904),(131,9.216),(135,9.55),(139,10.76)])
    right=flag('Front   ·   前跨收光',[(111,21.48),(116,18.982),(121,18.184),(126,17.373),(131,16.78),(139,16.51)])
    limit=flag('Rim   ·   步道收光',[(111,9.17),(113,9.518),(116,9.447),(121,10.08),(126,10.93),(131,10.977),(135,10.545),(139,9.165)])
    fade=flag('Inlet   ·   远岸反光',[(111,11.417),(113,11.973),(116,12.799),(121,13.96),(126,14.115),(133,12.87),(139,9.97)])
    rear=flag('Roof   ·   后梁收尾',[(r[0],r[FAR]-.064 - max(0.,r[0]-134)*.847 - max(0.,1.-abs(r[0]-121)*.312)*.346) for r in MOVE])
    return_cut=flag('Flank   ·   近跨余光',[(111,6.014),(126,7.698),(131,7.355),(135,7.053),(137,6.512),(139,6.317)])
    glancing=flag('Aisle   ·   缝隙掠光',[(111,5.45),(116,8.647),(121,7.057),(126,7.113),(131,7.243),(139,7.92)])
    for m in ('East | foot edge','East | portal'):
        gate(m,[(return_cut,'X',.377,3.386,.0021)])
    for m in ('Pier | sharp line','Avenue | mid light','Avenue | joint marks','Pier | window'):
        gate(m,[(glancing,'X',-1.728,-.392,.005),(glancing,'X',2.396,.034,.007)])
    approach=flag('Far   ·   远梁挡光',[(111,3.624),(116,3.18),(124,2.893),(131,2.349),(139,2.113)])
    gate('West | rear kicker',[(approach,'X',.638,-.674,.011)])
    for m in ('West | rear crown','West | rear kicker','West | broken cap','Centre | white'):
        gate(m,[(rear,'X',.085,-.119,.0007)])
    for m in ('Pier | rolling','Pier | offshore','Pier | offshore strap'):
        gate(m,[(fade,'X',-.286,2.974,.001)])
    gate('Pier | glinting joint',[(walk,'X',.283,-.073,.00001)])
    gate('West | wind baffle',[(walk,'X',.47,-1.367,.017)])
    gate('West | broken sill',[(walk,'X',-.173,-1.467,.014)])
    for m in ('West | inner rim','West | upper portal','West | upper rim','West | silver lap','West | long portal','Pier | nickel','West | far shoe','West | bed joint','West | stud end','West | rolled strap'):
        p=[(wing if m=='West | upper portal' else walk,'X',.032,-.127,.00037)]
        if m=='West | upper portal':p.append((None,'Y',-.964,.623,.000017))
        if m=='West | long portal':p.append((None,'Y',-1.396,-.131,.00012))
        gate(m,p)
    for m in ('Pier | mid splice','West | under rail'):
        gate(m,[(top,'X',-.17,.031,.0009),(end,'X',.146,-1.344,.0007)])
    for m in ('East | handrail','East | lower line'):
        gate(m,[(left,'X',-.037 if m.endswith('handrail') else .249,.936,.0001),
                (right,'X',1.387,-3.719,.0276)])
    for m in ('East | distant line','East | return'):
        gate(m,[(high,'X',-.15,.81,.0002)])
    gate('Pier | millwork',[(cut,'X',-.20,.516,.0004),(limit,'X',.516,-1.663,.00461)])
    shoulder=flag('Under   ·   梁腹掠光',[(111,18.292),(116,14.386),(121,12.417),(126,12.449),(131,11.946),(135,11.727),(139,11.938)])
    for m in ('East | rake','East | brushed lip','East | brace rim','Haunch | stranded'):
        gate(m,[(shoulder,'X',-2.017,1.407,.021),(right,'X',1.241,-2.726,.147)])
    gate('West | cap lamps',[(end,'X',.19,-.41,.007)])
    gate('West | glimpses',[(walk,'X',1.464,-2.686,.0)])
    gate('West | glancing rail',[(walk,'X',1.063,-3.726,.0)])

def alloy():
    mat(WEB,.071,.865,.403,.039,17.,grain=.46)
    mat(EDGE,.226,.94,.24,.034,31.,grain=.38)
    mat(BLACKENED,.019,.69,.389,.047,19.,grain=.67)
    mat(COLD,.116,.574,.569,.0241,21.,grain=.416)
    mat(BOLT,.229,.881,.189,.052,17.,grain=.37)
    mat(WIRE,.021,.658,.24,.026,61.,grain=.396)
    mat(DULL,.139,.858,.37,.038,51.,grain=.398)
    glint('West | rolled strap',4.114,.064,(5.291,2.71,1.),523,(.43,.651))
    glint('West | stud end',2.126,.037,(2.679,3.748,1.),71,(.414,.596))
    glint('West | bed joint',[(111,.06),(116,1.08),(124,1.277),(130,1.074),(136,.875),(139,1.593)],.002,(3.31,6.246,1.),141,(.467,.607))
    glint('West | narrow blade',[(111,.0),(124,.005),(131,.317),(135,.349),(137,.684),(139,1.679)],.168,(4.111,.632,1.),171,(.423,.628))
    glint('West | broken cap',[(111,.494),(116,2.37),(121,2.981),(126,1.483),(131,.962),(139,.332)],.17,(1.47,2.673,1.),633,(.412,.558))
    glint('West | rear crown',[(111,5.226),(116,6.278),(121,4.123),(126,3.064),(131,2.352),(139,1.103)],.214,(2.671,7.45,4.),813,(.397,.594))
    glint('West | riveted edge',.131,.0004,(2.64,7.65,4.),142,(.52,.627),False)
    glint('West | glimpses',.319,.002,(4.916,4.741,3.465),453,(.493,.613))
    glint('West | receding light',.107,.001,(4.,2.,1.424),521,(.536,.669),False)
    glint('East | rake',[(111,.114),(116,.087),(121,.078),(126,.169),(131,.152),(139,.013)],.114,(2.66,2.,1.),341,(.489,.626),False)
    glint('Avenue | mid light',[(111,.058),(116,.037),(121,.156),(126,.166),(131,.119),(135,.029),(139,.009)],.418,(.794,2.,1.817),379,(.431,.619),False)
    glint('Avenue | joint marks',[(111,.012),(116,.097),(121,1.142),(126,.967),(131,.379),(139,.008)],.0,(4.484,1.433,1.649),153,(.488,.619))
    glint('Pier | slot',[(111,.0),(115,.002),(118,.384),(121,.741),(126,1.482),(129,2.067),(134,1.768),(139,.97)],.121,(4.031,2.129,1.163),678,(.417,.676))
    glint('Pier | window',[(111,.013),(116,.0),(121,.113),(123,.112),(126,.069),(131,.011),(139,.0)],.516,(1.,.335,.671),176,(.432,.638),False)
    glint('West | wind baffle',[(111,.002),(116,.014),(121,.029),(126,.021),(131,.028),(135,.038),(139,.047)],.278,(.613,1.14,.753),217,(.331,.64),False,.546,.044,.53)
    glint('West | broken sill',[(111,.119),(116,.918),(121,1.757),(126,1.588),(131,1.267),(139,1.461)],.014,(6.747,1.,1.),314,(.475,.603))
    glint('West | tie highlight',[(111,.0),(118,.0),(122,.987),(126,1.462),(131,2.017),(135,.872),(137,.327),(139,.003)],.137,(3.154,.49,1.),476,(.417,.595))
    glint('West | return pair',[(111,.029),(116,.05),(122,.276),(125,.873),(127,1.338),(131,1.646),(135,.622),(137,.172),(139,.002)],.091,(2.156,2.89,1.),376,(.462,.628))
    glint('West | cut',[(111,.016),(116,.006),(120,.0),(123,.0),(125,.961),(127,.762),(130,.017),(131,.0)],.037,(2.,1.,1.),711,(.464,.591))
    glint('West | keeper',[(111,.17),(116,.12),(121,.146),(126,.263),(131,.316),(139,.517)],.001,(.878,1.216,2.194),139,(.544,.611),False)
    glint('West | rear kicker',[(111,1.481),(116,1.701),(121,1.182),(131,1.156),(139,.594)],.32,(.92,2.,4.),124)
    glint('West | upper portal',[(111,11.432),(116,13.783),(121,13.085),(126,16.447),(131,12.282),(135,11.868),(139,8.348)],.001,(3.937,1.438,2.),228,(.461,.582))
    glint('West | long portal',[(111,6.217),(116,7.704),(121,7.568),(126,7.217),(131,5.423),(135,5.162),(139,4.783)],.002,(3.518,1.187,1.),227,(.465,.589))
    glint('West | far shoe',4.153,.032,(3.31,1.314,4.),37,(.448,.589))
    glint('West | upper rim',9.082,.212,(3.886,7.57,1.),441,(.489,.607))
    glint('West | inner rim',[(111,.449),(116,1.876),(121,4.157),(126,6.13),(139,5.077)],.009,(2.181,4.104,1.),451,(.468,.573))
    glint('West | cap lamps',9.874,.412,(3.121,4.114,1.),596)
    glint('West | silver lap',[(111,1.807),(114,5.682),(116,8.113),(121,3.413),(126,1.416),(131,1.286),(135,.931),(139,.582)],.114,(1.449,2.472,.924),466,(.396,.584))
    glint('East | fence rim',[(111,.002),(116,.005),(121,.004),(125,.006),(129,.019),(133,.061),(136,.083),(139,.061)],.254,(.754,2.12,1.086),216,(.398,.677),False,.34,.063,.73)
    glint('West | glancing rail',3.541,.067,(1.4,1.,1.),114,(.394,.614),False)
    glint('West | under rail',2.367,.271,(2.898,1.,.64),238,(.339,.625))
    glint('West | side flash',.596,.0,(5.,1.,.74),717,(.576,.678))
    glint('West | black chrome',.017,.012,(.91,1.,2.),52,(.48,.69),False)
    glint('West | coupling',3.552,.186,(5.871,2.,1.),18,(.47,.541))
    glint('East | handrail',[(111,.001),(113,1.116),(115,2.113),(118,2.817),(125,4.163),(133,4.256),(139,3.719)],.098,(3.383,3.981,.801),313,(.468,.589))
    glint('East | lower line',[(111,.001),(116,.416),(122,.873),(130,1.349),(139,.453)],.179,(1.124,4.,1.4),411)
    glint('East | distant line',[(111,6.611),(116,5.026),(121,3.793),(126,1.649),(131,.946),(135,.854),(139,.368)],.031,(2.719,1.012,3.43),94,(.436,.576))
    glint('East | portal',[(111,.0),(116,.0004),(121,.0013),(126,.008),(130,.021),(135,.03),(139,.028)],.491,(1.,1.55,2.),671)
    glint('East | return',[(111,5.551),(116,3.924),(121,2.544),(126,1.043),(131,.714),(139,.171)],.002,(3.98,2.28,2.),713,(.484,.606))
    glint('East | brushed lip',[(111,.002),(116,.006),(121,.017),(126,.023),(131,.028),(135,.032),(139,.004)],.018,(1.,1.137,.653),28,(.424,.636),False)
    glint('East | thin plate',.036,.128,(2.19,.616,1.),124)
    glint('Pier | rails',.189,.001,(2.418,.616,1.),461,(.449,.681))
    glint('Pier | mid splice',3.415,.318,(1.42,3.2,2.),502)
    glint('Pier | millwork',[(111,.016),(113,1.011),(116,4.497),(121,5.632),(126,5.191),(135,4.292),(139,2.758)],.217,(3.641,4.32,1.),62,(.433,.58))
    glint('Pier | rolling',[(111,1.739),(113,1.264),(116,.974),(121,.11),(126,.061),(131,.017),(136,.084),(139,.135)],.057,(2.17,3.2,1.),612,(.379,.623))
    glint('Pier | offshore',[(111,8.711),(113,6.89),(116,6.138),(121,1.297),(126,.441),(131,.126),(136,.357),(139,.38)],.067,(3.487,3.2,1.),772,(.448,.617))
    glint('Pier | offshore strap',[(111,3.481),(113,2.492),(116,1.986),(121,.158),(126,.104),(131,.092),(136,.152),(139,.138)],.026,(1.987,2.2,1.),532,(.459,.619))
    glint('Pier | glinting joint',[(111,4.526),(114,3.62),(116,2.506),(121,.72),(127,.104),(131,.056),(139,.042)],.106,(4.821,.637,2.),918,(.428,.571))
    glint('East | foot edge',[(111,.0084),(116,.0056),(121,.009),(126,.029),(131,.082),(135,.133),(139,.143)],.567,(2.,2.,1.),671,(.36,.6),False)
    glint('Pier | nickel',1.922,.001,(2.61,1.8,1.),733,(.452,.635))
    glint('Centre | white',[(111,4.119),(116,3.011),(120,.011),(126,.01),(139,.024)],.118,(2.,1.,1.),83)
    glint('Haunch | stranded',[(111,.003),(116,.037),(121,.103),(126,.163),(131,.224),(135,.13),(139,.041)],.001,(4.171,1.614,1.),183,(.456,.626),False)
    glint('East | brace rim',[(111,.0),(113,.041),(116,.123),(121,.109),(126,.145),(131,.141),(135,.127),(139,.014)],.036,(4.,1.,1.713),947,(.452,.647),False)
    glint('Pier | sharp line',[(111,.031),(116,.073),(121,.354),(126,.26),(131,.114),(139,.017)],.226,(1.,1.1,1.),946,(.437,.569),False)
    glint('West | near bolt',[(111,.071),(116,.035),(121,.039),(126,.088),(131,.163),(139,.067)],.00,(.834,1.982,.314),317,(.511,.651),False)

def slab(n,p,x0,x1,y,z,d,h,m=WEB,b=.003,slope=0.,ref=0.):
    mid=.5*(x0+x1)
    return box(n,(mid,y,z+slope*(mid-ref)),(x1-x0,d,h),m,b,p,(0.,-math.degrees(math.atan(slope)),0.),1)

def girder(p,n,x0,x1,y,z,flange=.172,th=.094,metal=WEB,slope=0.,shine=None,shine_w=None):
    slab(n+'   ·   腹板',p,x0,x1,y,z-th*.511,flange*.271,th,metal,.0038,slope)
    slab(n+'   ·   上翼缘',p,x0,x1,y,z-.017,flange,.03,EDGE,.0041,slope)
    slab(n+'   ·   下翼缘',p,x0,x1,y,z-th,flange*.851,.017,metal,.0028,slope)
    if shine:slab(n+'   ·   抛光肩',p,x0,x1,y,z+.002,shine_w or flange*.81,.009,shine,.0016,slope)

# Bearing offsets for the upper and lower beams. A shallow skew changes at
# each sliding saddle. The pin remains in the channel of the main girder.
# source frame, head travel, change in pitch, heel-to-toe offset
FOLD_W=((111,-.487,.156,.291),(112,-.262,.147,.293),
        (115,-.199,.13,.279),(116,-.199,.13,.279),(119,-.172,.132,.251),
        (122,-.114,.127,.227),(125,-.075,.122,.189),(128,-.075,.12,.176),
        (131,-.09,.115,.154),(134,-.134,.109,.129),(135,-.146,.11,.12),
        (137,-.122,.101,.094),(138,-.074,.105,.113),(139,-.028,.108,.116))
FOLD_B=((111,.137,-.088,.485),(112,.181,-.094,.461),
        (115,.158,-.073,.401),(116,.152,-.074,.401),(118,.092,-.067,.356),
        (121,.085,-.058,.314),(125,.052,-.056,.261),(127,.051,-.051,.252),
        (131,-.016,-.051,.222),(135,-.102,-.053,.248),
        (137,-.09,-.045,.19),(139,-.052,-.05,.187))
# The far girder advances at a different rate from the broadside.
RETURN_E=((111,14.781,1.949),(113,14.615,1.944),(115,14.492,1.94),
          (116,14.492,1.94),(118,14.42,1.923),(121,14.344,1.919),
          (126,14.274,1.916),(131,14.241,1.91),(135,14.19,1.905),
          (137,14.157,1.9),(139,14.061,1.896))

def skew(o,bank,j,d):
    x,y,z=o.location
    data=FOLD_B if bank else FOLD_W
    pos=[];angles_=[]
    for t,b,h,off in data:
        if not bank and j>=1:
            h=(h if t<121 else max(.007,h-.025*max(0,t-127))) if j==1 else .002
        pos.append((t,(x+b+h*j-.64*off,y,z)))
        angles_.append((t,(0.,0.,-math.degrees(math.atan2(off,d)))))
    loc(o,*[(t,(x+(-.017 if t>113 else .0) if bank else x-.022,y,z))for t,(x,y,z) in pos])
    key(o,'rotation_euler',angles_)
    return o

def bevel_skin(k,d,width,coat):
    # A milled land on the folded sheet catches a wider strip as the plate
    # rises towards the other side. The small unpolished shoulder stays dark.
    back=coat=='West | long portal'
    forms=([(.064,.031),(.292,.146),(.468,.763),(.704,1.031),(.979,.824)]
           if back else [(.104,.013),(.354,.05),(.517,.411),(.711,.99),(.966,.956)])
    halfd=d*.5
    pts=[]
    for s,w in forms:
        # Offset the polished face slightly on the folded edge.
        u=width*(.338-.334*w)
        for h in [-.0019,.0029]:
            for side in [-1.,1.]:
                pts.append((u+.483*side*w*width,s*d-halfd,h))
    faces=[(0,1,3,2)]
    for j in range(len(forms)-1):
        m=j*4
        faces.extend([(m,m+4,m+5,m+1),(m+2,m+3,m+7,m+6),
                      (m,m+2,m+6,m+4),(m+1,m+5,m+7,m+3)])
    m=len(pts)-4
    faces.append((m,m+2,m+3,m+1))
    data=meshdata('Milled face',pts,faces,coat,False,.00086,1)
    create('Milled arris   ·   收尖镀层',data,(0,halfd,.0041),p=k)

def transom(p,n,x,y0,y1,z,width=.167,web=.14,coat=None):
    k=group(n,(x,y0,z),p=p)
    d=y1-y0
    box('Web   ·   横腹梁',(0,d*.5,-web*.52),(width*.326,d,web),WEB,.0041,k)
    box('Soffit   ·   下弦板',(0,d*.5,-web),(width*.941,d,.022),BLACKENED,.004,k)
    box('Upper fold   ·   盖板',(0,d*.5,-.014),(width,d,.026),EDGE,.0036,k)
    if coat in ('West | upper portal','West | long portal'):bevel_skin(k,d,width,coat)
    elif coat:box('Gleaming arris   ·   镀层',(0,d*.5,.003),(width*.931,d,.009),coat,.0017,k)
    return k

def crest(p,x,y,z,m,w=.225,bright=True):
    a=group('Bearing cap   ·   支承鞍',(x,y,z),p=p)
    box('Cap block',(0,0,-.024),(w,.208,.132),WEB,.012,a)
    box('Bearing upper',(0,0,.038),(w+.058,.238,.021),EDGE,.007,a)
    box('Foot plate',(0,0,-.101),(w+.041,.228,.021),EDGE,.003,a)
    if m=='West | cap lamps':
        # The cap is ahead of the hanger clevis. A short chamfer lights one face.
        shoe=box('Saddle nose',(0,.149,.119),(.308,.134,.088),WEB,.016,a)
        box('Saddle drip',(0,.08,.132),(.32,.022,.021),EDGE,.004,a)
        if bright:
            for sign in [-1,1]:
                box('Face of saddle',(.072*sign,.134,.172),(.154,.136,.014),m,.003,a,(0.,sign*14.,0),2)
                cyl('End of cotter',(.084*sign,.006,-.018),.021,.056,'West | riveted edge',12,a,(90,0,0))
    elif bright:
        # Paired chamfers on the shoe catch different bands of light.
        for sign in (-1,1):
            box('Glancing edge',(.25*w*sign,0,.058),(.532*w,.177,.014),m,.002,a,(0,sign*15.,0),1)
    for sign in (-1,1):cyl('Pin',(w*.357*sign,0,.067),.021,.048,BOLT,10,a,b=.002)
    return a

def lattice(p,j,x,step,west,depth=0.):
    # Two tension bars cross in different planes just inside the plate.
    side=group(('Bay W ' if west else 'Bay E ')+('%+03d'%j),(x,depth,0),p=p)
    dark=BLACKENED if west else WEB
    edge=WEB if west else COLD
    iron=EDGE if not west else WEB
    box('Post web',(0,-.006,-1.087),(.087,.128,2.165),dark,.004,side,seg=1)
    for i in (-1,1):
        box('Rolled edge',(i*.046,-.013,-1.089),(.017,.154,2.153),iron,.003,side,seg=1)
    for z,h in [(-.096,.187),(-.836,.122),(-1.32,.221),(-2.044,.163)]:
        box('Splice plate',(0,-.093,z),(.147,.027,h),dark,.005,side,seg=1)
        for sx in [-1,1]:
            cyl('Snap rivet',(sx*.044,-.115,z+.035),.0166,.016,BOLT,9,side,(90,0,0))
    high=-.062 if not west else -.084
    low=-1.439 if west else -1.288
    for i in (0,1):
        a=(i*step,-.023+i*.053,high)
        b=((1-i)*step,-.023+i*.053,low)
        beam('Main diagonal',a,b,.067 if west else .044,.036,dark if i else edge,.0038,side)
        # Independent narrow flange on the tension flat.
        u=V(a);v=V(b);m=(v-u).normalized()
        delta=V((m.z,-.02,-m.x))*.027
        beam('Diagonal bead',u+delta,v+delta,.017,.022,iron,.0026,side)
        beam('Lower X',(step*i,.025+.026*i,-1.395),((1-i)*step,.025+.026*i,-2.116),.038,.026,edge,.002,side)
    for z in (-.72,-1.789):
        cyl('Diagonal knuckle',(step*.5,-.069,z),.04,.067,EDGE,14,side,(90,0,0),.0031)
    # Exposed end of every other transversal beneath the road.
    transom(side,'Toe beam   ·   外挑横梁',0.,(-.816 if west else -.374),1.119,-2.128,.129,.122)
    box('Open end',(0,-.814 if west else -.372,-2.179),(.114,.018,.126),dark,.0061,side)
    if west:
        for sign in (-1,1):
            beam('Splayed foot',(sign*.072,-.702,-2.139),(sign*.072,-.162,-1.893),.039,.046,WEB,.003,side)
            cyl('Heel head',(sign*.033,-.827,-2.17),.017,.028,BOLT,9,side,(90,0,0))
            box('Land',(sign*.046,-.727,-2.077),(.039,.194,.023),BLACKENED,.003,side)
        for sign in (-1,1):
            beam('Lower lattice return',(.0,-.374,-2.064),(.279*sign,-.097,-1.734),.066,.033,WEB,.003,side)
            box('Toe cap',(sign*.08,-.781,-2.193),(.032,.087,.108),WEB,.003,side)
        box('Brace pedestal',(0,-.165,-2.091),(.146,.546,.063),WEB,.006,side)
        beam('Toe diagonal',(0,-.499,-2.073),(step*.381,-.013,-1.687),.057,.042,BLACKENED,.004,side)
        beam('Tie',(0,-.406,-2.076),(-step*.224,.049,-1.726),.047,.043,EDGE,.003,side)
        for k in (0,1):
            beam('Turned edge',(k*step,-.059,-.133),((1-k)*step,-.031,-1.361),.011,.013,'West | receding light',.002,side)
            cyl('Rivet light',(.031*(1-2*k),-.124,-.72),.012,.034,'West | riveted edge',12,side,(90,0,0),.002)
    else:
        for k in (0,1):
            beam('Worn band',(step*k,-.066,-.146),((1-k)*step,-.058,-1.211),.022,.013,'East | rake',.002,side)
            beam('Laced return',(step*k,-.096,-1.452),((1-k)*step,-.087,-2.113),.023,.021,'East | rake',.002,side)
    if west:
        beam('Grazing bead',(.001,-.084,-.137),(step*.54,-.081,-.838),.013,.011,'West | keeper',.0016,side)
        box('Roughened flank',(.058,-.062,-.748),(.008,.046,1.025),'West | near bolt',.0013,side)
        for z in [-.117,-.83,-1.309]:
            cyl('Flashing rivet',(.006,-.132,z),.0182,.021,'West | keeper',9,side,(90,0,0))
    else:
        # Short bright bevels below the girder alternate with dark full-depth bars.
        box('Reflected edge',(.014,-.094,-.408),(.033,.014,.382),'East | brace rim',.003,side)
        box('Steel arris',(-.034,-.092,-1.733),(.029,.023,.572),'East | brace rim',.002,side)
        for k in (0,1):
            beam('Milled diagonal',(step*(.927*k+.036),-.081,-.198),((.343+.314*k)*step,-.083,-.604),.023,.024,'East | brace rim',.0018,side)
            beam('Foot diagonal',(step*k,-.091,-1.437),((.458+.084*k)*step,-.109,-1.811),.022,.018,'East | brace rim',.002,side)
            cyl('Sleeve pin',(.043-.086*k,-.141,-1.277),.019,.018,'Haunch | stranded',9,side,(90,0,0))
    if west:
        box('Clevis',(0,-.103,-.036),(.174,.064,.098),WEB,.009,side)
        box('Bright seat',(0,-.104,.011),(.141,.063,.016),'West | coupling',.003,side)
        box('Shoe',(0,-.092,-1.674),(.212,.198,.132),WEB,.007,side)
        box('Inside bearing',(0,.059,-1.497),(.181,.215,.134),dark,.011,side)
    else:
        for sign in [-1,1]:
            beam('Half brace',(step*.5,.076,-.838),(step*.5+step*.5*sign,.076,-1.288),.031,.022,edge,.003,side)
        box('Socket',(0,-.06,-1.266),(.16,.146,.237),WEB,.013,side)
        box('Worn tab',(0,-.143,-1.162),(.129,.049,.018),'East | thin plate',.004,side)
    return side


def uprights(p,a,b,step,y,z0,z1,small=False,scale=1.,metal=WEB):
    for j in range(a,b):
        u=j*step;v=u+step
        r=.027*scale if small else .055*scale
        box('Pin post',(u,y,(z0+z1)*.5),(r,.066,abs(z0-z1)),metal,.004,p,seg=1)
        for s in (0,1):
            beam('Counterbrace',(u+s*step,y+.026*s,z0),(v-s*step,y+.026*s,z1),r*.76,.031,metal,.0034,p)

def west_steel(parent):
    # The far side pitches upward gently. Each side is a continuous, separate build.
    w=truck('West motion   ·   左跨',WEST)
    step=PITCH_W;ps=step*.5
    tr=group('Truss W   ·   左跨外桁架',p=w)
    # Wind plate behind the crossed flats. The lower section has a second
    # separate backing rail and a line of tapered gussets over the road ties.
    slab('Inner web   ·   内护板',tr,-13.,7.28,.404,-.909,.077,1.409,COLD,.006)
    slab('Wind brace   ·   挡风板',tr,-13.,7.28,.326,-1.638,.158,.304,BLACKENED,.009)
    for j in range(-12,8):
        x=j*ps
        box('Toe stay',(x,.192,-1.902),(.148,.389,.523),WEB,.007,tr)
        beam('Gusset',(x,-.269,-2.078),(x,.097,-1.696),.183,.054,WEB,.003,tr)
        for sign in (-1,1):
            box('Tie cheek',(x+sign*.071,-.046,-2.117),(.026,.63,.256),WEB,.003,tr)
            cyl('Toe rivet',(x+sign*.053,-.357,-2.073),.017,.024,BOLT,8,tr,(90,0,0))
    girder(tr,'Toe band',-14,7.33,-.083,-1.77,.082,.096,BLACKENED)
    slab('Wear below shoe',tr,-14.,7.11,-.102,-1.64,.052,.014,'West | riveted edge',.002)
    slab('Worn rib',tr,-15.,7.45,-.017,-.195,.128,.014,'West | glimpses',.002)
    for x in (3.718,4.109,4.652):
        slab('Foot stop',tr,x,x+.194,-.157,-1.681,.128,.017,'West | cut',.002)
    for j in range(-12,8):lattice(tr,j,j*ps,ps,True)
    girder(tr,'Lower girder',-12,7.17,0.,-2.056,.147,.082,BLACKENED)
    girder(tr,'Stiffener',-13,7.,-.064,-1.541,.119,.107,WEB)
    girder(tr,'Rub rail',-14,7.6,-.039,-1.221,.127,.117,EDGE,shine='West | under rail',shine_w=.109)
    girder(tr,'Port chord',-14,7.93,.005,-.021,.136,.115,WEB)
    # Only very thin upper edge returns are silver against the port lights.
    for j in range(-10,2):
        x=j*step+.13
        slab('Intermittent side glint',tr,x,x+step-.29,-.062,-.011,.061,.013,'West | side flash',.002)
    slab('Overhead wire',tr,-16.,7.441,-.161,.287,.024,.021,WIRE,.004,-.0248)
    stroke=rod('Catch wire',(-14.2,-.171,.648),(7.49,-.171,.099),.0064,'West | glancing rail',10,tr)
    base=stroke.location.copy()
    loc(stroke,*[(t,base+V((0.,0.,d)))for t,d in [(111,.079),(116,.049),(121,.033),(126,.014),(131,.007),(139,-.014)]])
    for j in range(-9,7):
        x=j*ps
        rod('Keeper',(x,-.142,.025),(x,-.147,.297-.0248*x),.011,WIRE,8,tr)
    girder(tr,'Aisle chord',-14.,6.8,PATH,.013,.179,.163,EDGE,shine='West | inner rim',shine_w=.157)
    girder(tr,'Aisle underside',-15.,8.8,PATH,-1.127,.088,.062,WEB)
    uprights(tr,-13,7,ps,PATH+.043,-1.394,-.135,True,1.261)
    slab('Back of main girder',tr,-14.,6.423,PATH+.273,-.786,.163,1.269,BLACKENED,.006)
    # Recessed wind screen and its separate diagonal seats, visible between top flanges.
    deep=group('Slots W   ·   近梁腹腔',p=w)
    slab('Inner baffle',deep,-11.535,5.839,PATH+.133,-.724,.052,1.144,'West | wind baffle',.006)
    for j in range(-11,6):
        x=j*ps
        box('Wind rib',(x,PATH-.014,-.622),(.08,.067,.981),BLACKENED,.006,deep)
        for sign in [-1,1]:
            beam('Chevron',(x,PATH-.075,-.863),(x+sign*ps*.509,PATH-.067,-.165),.056,.042,WEB,.005,deep)
            box('Folded seat',(x+sign*.071,PATH-.069,-.161),(.132,.091,.183),WEB,.008,deep)
            slab('Fragment of glint',deep,x+.25*sign-.113,x+.25*sign+.124,PATH-.172,-.612,.101,.018,'West | broken sill',.003)
    girder(deep,'Low rib',-11.,6.069,PATH-.156,-.62,.119,.081,WEB)
    for j in range(-12,7):
        x=(j+.173)*ps
        slab('Cap break',tr,x+.047,x+.346,PATH-.044,.038,.117,.022,'West | rolled strap',.004)
        slab('Cap joint',tr,x+.479,x+.88,PATH-.067,.028,.097,.018,'West | stud end',.002)
        box('Inner keeper',(x,PATH-.052,-.344),(.123,.142,.721),WEB,.01,tr)
        beam('Inner rake',(x,PATH-.081,-.075),(x+.451,PATH-.051,-.486),.05,.043,WEB,.004,tr)
        for k in range(2):
            y=.016+.239*k
            box('Projection',(x+.184*k,y,-.071),(.093,.061,.181),WEB,.006,tr)
            cyl('Crown screw',(x+.184*k,y,.03),.021,.013,'West | stud end',9,tr)
    # Two physically separate rows of crossbeams. A cap and attachment shoes break the highlights.
    front=group('Transoms W1   ·   前横梁',p=w)
    for j in range(-7,4):
        x=j*step
        k=transom(front,'West head %02d'%j,x,.014,PATH,-.001,.233,.174,'West | upper portal')
        skew(k,0,j,PATH-.014)
        # Narrow collars and recessed rivets interrupt the highlight. Their
        # offset follows the tilt of each transverse beam.
        h=1.257+.156*((j*11)%4)
        box('Web clamp',(-.009,h,.004),(.209,.073,.016),EDGE,.003,k)
        for side in (-1,1):
            cyl('Clamp screw',(.057*side,h,.034),.014,.052,BOLT,10,k)
        if j in (0,1):
            box('Mill seam',(-.054,2.319,.011),(.087,.089,.012),WEB,.0021,k)
        box('Near undercut',(0,.296,.014),(.239,.589,.067),WEB,.009,k)
        box('Polished return',(.093,2.135,.006),(.0068,2.583,.011),'West | far shoe',.0026,k)
        crest(front,x,-.091,.003,'West | cap lamps',.319,j<3)
        crest(k,0.,PATH-.021,.0,'West | far shoe',.205,True)
        if j==1:
            box('Oblique cutting edge',(.079,1.538,.012),(.017,1.995,.009),'West | narrow blade',.0021,k)
            box('Port rake',(.053,2.061,.01),(.063,.813,.011),'West | narrow blade',.002,k)
        if j==2:
            box('Short polished edge',(.079,1.39,.012),(.0093,1.518,.011),'West | tie highlight',.002,k)
            box('Short polished face',(.046,1.716,.01),(.052,.718,.011),'West | tie highlight',.002,k)
        # Diagonal knees below the girders.
        for k in (0,1):
            y0=PATH if k else 0.;delta=1-2*k
            beam('Knee',(x,y0,-.818),(x,y0+delta*.64,-.147),.059,.08,WEB,.0041,front)
            box('Bearing',(x,y0+delta*.14,-.169),(.162,.18,.261),BLACKENED,.012,front)
        for t in (-.069,.069):
            cyl('Head rivet',(x+t,PATH-.208,.014),.023,.036,BOLT,12,front)
    section('06    ·    逆光后跨   /   BACKLIT')
    far=group('Transoms W2   ·   后横梁',p=w)
    # Pitch the entire lattice behind the promenade. Every child retains a useful local frame.
    loc(far,*[(t,(.145,0.,h))for t,h in [(111,.142),(116,.128),(121,.111),(126,.097),(131,.082),(135,.075),(139,.066)]])
    far.rotation_euler.y=rad(1.914)
    girder(far,'Far chord',-21.,8.54,AWAY,.016,.213,.156,EDGE,shine='West | rear crown',shine_w=.323)
    girder(far,'Far guard strip',-21.,7.515,AWAY+.03,.127,.164,.063,EDGE,shine='West | rear kicker',shine_w=.183)
    slab('Back of guard strip',far,3.011,9.482,AWAY+.043,.142,.165,.021,'Centre | white',.003)
    girder(far,'Footway rail',-21.,7.133,INNER,-.008,.247,.146,EDGE,shine='West | upper rim',shine_w=.218)
    girder(far,'Footway sill',-21.,7.133,INNER,-1.117,.126,.092,WEB)
    uprights(far,-20,7,ps,INNER+.021,-1.424,-.135,False)
    uprights(far,-19,6,ps,AWAY,-1.527,-.081,True)
    # Each bolted flat is rolled over the upstand. Its narrower return
    # flashes above the footway, interrupted at the expansion lugs.
    strip=group('Lapped curb   ·   步道压条',p=far)
    rng=random.Random(777)
    for j in range(-13,5):
        x=j*ps
        y=INNER+.029
        a=x+rng.uniform(.042,.156);b=x+rng.uniform(.536,.765)
        h=rng.uniform(.103,.127)
        slab('Curb upstand',strip,a,b,y,.048,.059,.088,BLACKENED,.004)
        slab('Folded lip',strip,a,b,y,h,.162,.027,'West | silver lap',.003)
        box('Curb bolt',(a+.036,y-.063,h-.023),(.041,.068,.043),BOLT,.002,strip)
    rng=random.Random(613)
    for j in range(-12,5):
        u=j*ps
        # Loose lengths of strap steel on the continuously folded chord.
        v=u+rng.uniform(.097,.367)
        slab('Upturned tab',far,v,v+rng.uniform(.296,.544),INNER-.061,.054,.093,.018,'West | rolled strap',.004)
        slab('Inlaid tongue',far,u+.03,u+.817,INNER+.011,-.364,.083,.082,BLACKENED,.003)
        for r in range(2):
            t=u+.071+.451*r
            slab('Polished joint',far,t,t+.278,INNER-.017,-.302,.169,.018,'West | stud end',.002)
            box('Fork bolt',(t+.03,INNER+.043,-.271),(.043,.029,.049),BOLT,.004,far)
        m=u+rng.uniform(.023,.431)
        slab('Bow catch',far,m,m+rng.uniform(.104,.31),AWAY-.031,.151,.151,.019,'West | broken cap',.006)
        for sign in (-1,1):
            beam('Cross clamp',(u,INNER-.062,-.014),(u+sign*.386,INNER-.063,-.512),.049,.038,WEB,.003,far)
        if j%2:
            box('Clamp plate',(u,INNER,-.193),(.147,.198,.296),WEB,.006,far)
        if j%2==0:
            box('Strap',(u,AWAY-.081,.054),(.207,.141,.149),WEB,.008,far)
    for j in range(-10,4):
        x=j*step
        a=transom(far,'West window %02d'%j,x,INNER,AWAY,.004,.235,.155,'West | long portal')
        skew(a,1,j,AWAY-INNER)
        h=1.741+((j*14+1)%5)*.239
        box('Far splice',(.018,h,.012),(.214,.067,.017),EDGE,.002,a)
        for side in (-1,1):
            cyl('Foot bolt',(.061*side,h,.031),.017,.033,BOLT,9,a)
        box('Under flange',(0,.207,.002),(.227,.439,.049),WEB,.005,a)
        box('Reflection on far shoe',(.014,AWAY-INNER-.319,.009),(.097,.576,.01),'West | far shoe',.003,a)
        crest(a,0.,0.,.002,'West | upper rim',.217)
        if j%3==1 or j in (-2,0):
            crest(a,0.,AWAY-INNER,.072,'West | rear crown',.259)
        if j in (-4,-2,-1):
            box('Wet far washer',(.018,AWAY-INNER+.041,.165),(.219,.141,.029),'West | rear crown',.005,a)
            cyl('Upper fastener',(-.041,AWAY-INNER+.026,.18),.039,.054,'West | rear kicker',12,a)
        for s in [-1,1]:
            beam('Seat diagonal',(x,INNER+.113,-.153),(x+s*.569,INNER+.131,-.671),.051,.039,WEB,.007,far)
    return w,far

def east_steel():
    e=truck('East motion   ·   右跨',EAST)
    step=PITCH_E;ps=step*.5
    tr=group('East side   ·   下行桁架',p=e)
    for j in range(-7,10):lattice(tr,j,j*ps,ps,False)
    girder(tr,'East side chord',-7.09,11.,.005,-.01,.195,.128,WEB,shine='East | handrail',shine_w=.128)
    girder(tr,'East sill',-7.09,11.,.044,-1.236,.176,.115,WEB,shine='East | lower line',shine_w=.084)
    girder(tr,'Lower member',-7.19,11.,.016,-2.087,.135,.129,BLACKENED)
    slab('Bus edge',tr,-7.09,11.,-.068,-1.541,.051,.012,'East | rake',.002)
    girder(tr,'Counter web',-7.19,11.,.255,-1.641,.072,.071,WEB,shine='East | thin plate')
    girder(tr,'Railing return',-7.19,11.,PATH,-.069,.13,.091,WEB)
    girder(tr,'Lateral stringer',-7.1,10.65,.134,-1.481,.109,.083,WEB,shine='Haunch | stranded',shine_w=.079)
    # A second row of fittings and angle irons under the promenade.
    girder(tr,'High tie',-7.19,11.,PATH-.061,-.804,.092,.077,WEB,shine='East | brushed lip')
    for j in range(-7,8):
        x=ps*j
        box('Recessed pillar',(x,PATH-.079,-.742),(.074,.096,1.23),'East | brushed lip',.005,tr)
        for sign in (-1,1):
            beam('Side diagonal',(x,PATH-.096,-.138),(x+sign*.507,PATH-.083,-.641),.057,.034,'East | brushed lip',.0041,tr)
    slab('Burnished end',tr,-3.084,8.273,PATH-.183,-.033,.054,.019,'Haunch | stranded',.003)
    uprights(tr,-8,9,ps,PATH,-1.51,-.16,True,1.29)
    # Soft lamp rake is visible between tension rods, behind the X braces.
    slab('Plate girder web',tr,-7.1,11.,.346,-.746,.136,1.22,COLD,.012)
    for j in range(-7,9):
        x=ps*j
        box('Shadow rib',(x,.247,-.761),(.049,.106,1.182),WEB,.004,tr)
        for sign in (-1,1):box('Lower cheek',(x+.091*sign,.227,-1.39),(.067,.099,.497),EDGE,.003,tr)
    for j in range(-4,5):
        x=step*j
        tr1=transom(tr,'East portal %02d'%j,x,CLOSE,PATH,.017,.203,.124,'East | portal')
        box('Bevel trace',(.081,1.944,.026),(.012,3.722,.016),'East | foot edge',.002,tr1)
        box('Shadow at shoulder',(0,.072,.013),(.268,.229,.073),WEB,.009,tr1)
        box('Seat',(0,PATH-.18,.013),(.256,.422,.048),WEB,.009,tr1)
        rear=transom(tr,'East return %02d'%j,x,INNER,AWAY,-.008,.158,.131,None)
        loc(rear,*[(f,(r+j*interval-MOVE[f-111][EAST],INNER,-.008))for f,r,interval in RETURN_E])
        box('Wet band',(.012,2.714,.007),(.117,2.019,.011),'East | return',.003,rear)
        if j==-4:
            box('Bright slot through pier',(-.028,1.676,.009),(.078,1.046,.014),'Pier | slot',.0022,rear)
            box('Farward bevel',(-.069,1.447,.021),(.027,.717,.014),'Pier | sharp line',.002,rear)
            for sx in (-1,1):
                cyl('Strip pin',(sx*.055,1.129,.027),.017,.024,'Avenue | joint marks',11,rear)
        box('Outer fold',(.078,2.619,.008),(.011,2.174,.009),'East | distant line',.0014,rear)
        for near in [0,1]:
            y=(AWAY-.013 if near else INNER+.053)
            box('Heel',(0,y-INNER,-.024),(.209,.228,.091),WEB,.011,rear)
    girder(tr,'Distant head rail',-12.,12.,AWAY,-.008,.149,.147,EDGE,shine='East | distant line',shine_w=.133)
    girder(tr,'Distant footway',-12.,12.,INNER,-.008,.149,.147,EDGE)
    uprights(tr,-10,8,ps,INNER,-1.342,-.143,True,1.55,WEB)
    return e

def promenade():
    k=group('Promenade   ·   中央步道')
    box('Walkway deck',(6.87,4.919,-.793),(54.,1.95,.197),BLACKENED,.018,k)
    # Narrow openings at the expansion joints remain visible under the offside steel.
    for j in range(-32,54):
        x=j*.575
        box('Tread',(x,4.918,-.631),(.549,1.877,.127),WEB,.004,k,seg=1)
    for y in [4.028,5.785]:
        girder(k,'Spine',-16.,30.,y,-.473,.09,.222,WEB)
        for j in range(-12,27):
            box('Promenade post',(j*.982,y,-.184),(.043,.041,.89),IRON,.003,k,seg=1)
            if j%2==0:
                if j>=4 and y<5:box('Edge of aisle post',(j*.982-.008,y-.023,-.168),(.033,.009,.791),'East | fence rim',.001,k)
                box('Aisle strap',(j*.982,y,.159),(.082,.064,.152),EDGE,.007,k,seg=1)
        for idx,z in enumerate([-.311,-.163,-.019,.097,.235]):
            rod('Rolled tube',(-18.,y,z),(33.,y,z),.029 if idx==4 else .0181,IRON,10,k)
            if y<5:
                box('Wet facing ridge',(13.083,y-.017,z),(18.631,.009,.019),'East | fence rim',.002,k)
                m='Pier | rails' if idx%2==0 else 'East | thin plate'
                slab('Wet tube ridge',k,2.78,31.,y,z+.018,.024,.01,m,.002)
                if idx in (2,4):slab('Fore rail joint',k,4.08,13.91,y,z+.018,.036,.009,m,.0014)
            if idx in (0,3):
                for i in range(-9,3):
                    x=i*.94
                    slab('West step light',k,x+.016,x+(.621 if i%2 else .517),y,z+.026,.123,.017,'Pier | nickel',.002)
    for j in range(-6,10):
        x=j*1.9728+.156
        box('Portal tie',(x,4.891,-.084),(.138,1.971,.108),WEB,.011,k)
        if j<0 or j>4:
            box('Wet tie',(x-.042,4.891,-.022),(.026,1.897,.011),'Pier | rails',.002,k)
    for j in range(-9,4):
        x=j*1.046
        for pair in ((-1,1) if j%3==1 else (1,)):
            v=x+pair*.056
            box('Crosspiece',(v,4.864,-.047),(.057,1.821,.117),WEB,.006,k)
            box('Polished land',(v,4.532+.126*(j%3),.021),(.032,1.154+.181*(j%3),.023),'West | bed joint',.002,k)
    # Two rails catch the travelling reflection on the eastern span.
    for y in (PATH,INNER):
        girder(k,'Joint between spans',3.86,12.37,y,-.031,.132,.107,WEB)
        slab('East approach wash',k,5.12,12.754,y,.016,.129,.012,'Pier | millwork',.003)
        offshore='Pier | offshore' if y>5 else 'Pier | rolling'
        slab('Bleed from strip',k,11.71,22.21,y,.004,.123,.014,offshore,.002)
        if y>5:
            slab('Wet shoulder',k,10.82,22.21,y-.077,.141,.084,.023,'Pier | offshore strap',.003)
        for j,h in enumerate([.093,-.036,-.192,-.364,-.511,-.862]):
            thickness=[.032,.02,.031,.026,.024,.104][j]
            slab('Fretted step',k,1.382,3.992,y-.084,h,thickness,.022,'Pier | glinting joint',.003)
        for i in range(18):
            slab('Walkway knee',k,i+.04,i+.112,y-.018,-.381,.092,.406,WEB,.002)
    for j in range(12,22):
        for pos in (0.,.098):
            box('Gritted step',(j+.361+pos,4.785,.032),(.038,1.79,.022),'Pier | offshore strap',.003,k)
    for y in (4.001,5.815):
        for z in (.284,.391,.487):
            rod('Handhold',(8.316,y,z),(21.938,y,z),.0117,'West | black chrome',10,k)
        for j in range(8,23):
            box('Wet post',(j+.348,y,-.011),(.039,.058,.987),EDGE,.004,k)
        slab('Edge of step',k,11.988,21.227,y,-.287,.098,.014,'Pier | offshore strap',.003)
    # Short runs seen through the masonry gap. Heights are independent of the two main chords.
    shutter=group('Slot   ·   墩间窄架',p=k)
    for j,z in enumerate((.441,.288,.155)):
        rod('Gap handhold',(4.273,5.773,z),(10.582,5.773,z),.028 if not j else .017,'Pier | sharp line',12,shutter)
        slab('Grip edge',shutter,4.502,10.109,5.757,z+.023,.026,.011,'Avenue | joint marks',.002)
    for j in range(11):
        x=4.18+j*.556
        box('Slot post',(x,5.816,.133),(.037,.053,.647),EDGE,.003,shutter)
        box('Half catch',(x+.067,5.77,.357),(.134,.098,.021),'Avenue | joint marks',.004,shutter)
    slab('Gap return',shutter,5.218,10.416,PATH-.034,-.841,.087,.027,'Avenue | joint marks',.003)
    slab('Gap bearing',shutter,5.123,10.793,PATH-.029,-.289,.065,.051,'Avenue | mid light',.003)
    slab('Plate in shadow',shutter,6.777,7.89,4.734,-.918,.054,.637,'Pier | window',.004)
    for j in range(8):
        x=5.687+j*.617
        box('Backlit mullion',(x,4.497,-.926),(.052,.056,1.059),WEB,.005,shutter)
        for sign in [-1,1]:
            beam('Slot diagonal',(x,4.409,-.602),(x+.346*sign,4.399,-.938),.047,.067,WEB,.0023,shutter)
    # The lower flange catches light in the gap before the central pier closes it.
    for slot,z in enumerate((-.177,-.317)):
        span=(1.771,2.314) if not slot else (1.539,2.737)
        slab('Paired joint',k,span[0],span[1],PATH-.232,z,.076,.012,'West | return pair',.0017)
        slab('Under paired joint',k,span[0],span[1],PATH-.236,z-.047,.043,.006,'West | return pair',.002)
    slab('Near longitudinal splice',k,1.42,10.461,.0,-.071,.198,.132,WEB,.007)
    slab('Wear on near chord',k,-6.29,10.467,0.,.007,.122,.016,'Pier | mid splice',.002)
    # Lighting picks up irregular fasteners under the main beam.
    for j in range(-9,15):
        x=j*.979
        for d in (-.046,.046):
            cyl('Deck rivet',(x+d,3.838,.046),.0288,.099,EDGE,10,k,b=.004)
    # A dark road plane set well below the holes in the exposed head frame.
    for y in (1.948,7.834):
        box('Road beneath',(.0,y,-1.389),(57.,3.739,.104),BLACKENED,.013,k)
        for lane in range(3):
            box('Road stringer',(2.,y+1.164*(lane-1),-1.49),(49.,.116,.274),WEB,.017,k)
        for j in range(-18,30):
            x=j*1.082
            box('Road cross tie',(x,y,-1.628),(.114,3.718,.17),WEB,.008,k,seg=1)
    return k

def ironwork():
    alloy();trim_reflections()
    parent=section('05    ·    近侧桁架   /   WEST')
    w,bk=west_steel(parent)
    back=G.collection
    right=section('07    ·    东岸钢构   /   EAST')
    e=east_steel()
    middle=section('08    ·    步道与桥面   /   PROMENADE')
    pm=promenade()
    # No diffuse spill onto the piers from the transverse strip lights.
    key0=area('Steel W   ·   反光条',(-2.667,7.67,3.286),(-1.412,.061,-.619),176.,8.34,.483)
    receiver(key0,parent)
    key1=area('Steel W   ·   逆光',(-5.077,13.64,3.716),(-2.972,7.91,.715),32.,7.11,1.74)
    receiver(key1,back)
    key2=area('Steel E   ·   切边光',(13.848,-2.336,1.981),(13.181,.224,-1.068),61.,4.145,.834)
    receiver(key2,right)
    power(key2,(111,4.1),(113,14.),(116,35.),(121,44.),(126,47.5),(131,42.),(136,16.),(139,2.8))
    tracking(key2,[(111,((16.687,-1.824,-1.048),(16.677,.015,-1.342))),(116,((17.193,-2.184,.181),(17.122,.018,-.901))),
      (121,((15.517,-2.108,-.024),(15.143,.026,-.687))),(126,((15.181,-2.313,.361),(15.071,.017,-.776))),
      (131,((13.827,-2.217,.468),(13.494,.076,-.683))),(135,((12.542,-2.438,.246),(12.415,.02,-.597))),
      (139,((11.668,-2.681,-.254),(11.613,.056,-.749)))])
    key3=area('Steel C   ·   走廊边缘',(10.039,1.227,3.46),(9.63,4.41,-.29),47.,6.323,1.984)
    receiver(key3,middle)
    crosslight=area('Window W   ·   腹板投光',(-4.643,-2.157,-.238),(-4.054,.038,-.662),68.,5.714,1.372)
    receiver(crosslight,parent)
    power(crosslight,(111,.2),(116,3.61),(121,14.1),(126,31.),(131,52.),(139,69.))
    return w,bk,e,pm
