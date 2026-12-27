"""38   /   Low-angle macro, articulated nickel-plated latches on a steel body.

Jaws deploy in pairs. A sliding bridge rises from the middle and locks. The
camera racks from the front housing to real screws on the extended tongue.
"""
from corona import *
DIE='01  •  Die casting'
PLATE='02  •  Worn plating'
WAX='03  •  Graphite paint'
BRIGHT='04  •  Brushed nickel'
BEAD='05  •  Condensation'
def nickel(n,tone,etch=.376,freq=26.,rough=.264):
    # Two independent scales of pitting. A chipped top coat reveals dark metal.
    m=mat(n,tone,.853,rough,.0351,497.,grain=.314)
    no=m.node_tree.nodes;L=m.node_tree.links.new
    b=bsdf(m)
    coord=next(a for a in no if a.type=='TEX_COORD')
    noise=next(a for a in no if a.type=='TEX_NOISE')
    first=next(a for a in no if a.type=='VALTORGB')
    bump=next(a for a in no if a.type=='BUMP')
    vi=no.new('ShaderNodeTexNoise');vi.location=(-917,819);vi.label='Scale of corrosion'
    vi.inputs['Scale'].default_value=freq;vi.inputs['Detail'].default_value=8.
    vi.inputs['Roughness'].default_value=.751;vi.inputs['Distortion'].default_value=.214
    L(coord.outputs['Object'],vi.inputs[0])
    op=no.new('ShaderNodeValToRGB');op.location=(-631,791);op.label='Paint loss'
    op.color_ramp.elements[0].position=etch;op.color_ramp.elements[0].color=rgb(.013)
    op.color_ramp.elements[1].position=etch+.043;op.color_ramp.elements[1].color=rgb(1.)
    L(vi.outputs['Fac'],op.inputs['Fac'])
    p=no.new('ShaderNodeMixRGB');p.location=(-261,641);p.blend_type='MULTIPLY'
    p.inputs[0].default_value=.976
    L(first.outputs[0],p.inputs[1]);L(op.outputs[0],p.inputs[2]);L(p.outputs[0],b.inputs['Base Color'])
    wear=no.new('ShaderNodeBump');wear.location=(-343,-431);wear.label='Chip depth'
    wear.inputs['Strength'].default_value=.41;wear.inputs['Distance'].default_value=.000211
    L(op.outputs[0],wear.inputs['Height']);L(wear.outputs[0],bump.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=.147
    b.inputs['Coat Roughness'].default_value=.117
    return m
def castings():
    metal()
    nickel('Tarnished',.113,.481,16.3,.24)
    nickel(DIE,.233,.43,23.1,.277)
    nickel(PLATE,.416,.417,27.,.317)
    nickel(WAX,.067,.353,18.1,.381)
    nickel(BRIGHT,.604,.437,31.,.236)
    b=bsdf(mat(BEAD,.29,.613,.073))
    b.inputs['Coat Weight'].default_value=.971;b.inputs['Coat Roughness'].default_value=.053
    b.inputs['IOR'].default_value=1.371;b.inputs['Transmission Weight'].default_value=.287
def screw(p,x,y,z,r=.00351,turn=0):
    cyl('Socket',(x,y,z),r,.0037,CASE,16,p,(90,0,0),b=.0006)
    torus('Rim',(x,y-.0014,z),r*.771,r*.171,BRIGHT,16,p,(90,0,0),s=6)
    cyl('Recess',(x,y-.002,z),r*.511,.0007,BLACK,6,p,(90,turn,0))
def sweat(p,w,h,y,z=0.,count=74,seed=42):
    r=random.Random(seed)
    # Small separate beads run down the plate and catch the long strip light.
    for j in range(count):
        x=r.uniform(-.5,.5)*w;a=z+r.uniform(-.5,.5)*h
        rr=.00023+.00117*r.random()**3
        if j%15==0:rr*=1.671
        o=ball('Dew',(x,y,a),(.001,.000817,.001),BEAD,10,p)
        o.scale=(rr*1000,rr*811,rr*1072*(1.+.487*r.random()))
def chassis(p):
    section('11    ·    压铸外壳与电镀条')
    box('Steel body',(0,.223,-.046),(.322,.444,.164),WAX,.016,p,seg=5)
    box('Cap',(0,.212,.065),(.354,.463,.068),DIE,.0097,p,seg=4)
    box('Lower lip',(0,.213,.027),(.349,.459,.0067),CASE,.002,p)
    box('Seal',(0,.211,.098),(.344,.446,.009),RUBBER,.0031,p)
    # The stepped and sloping lid is a loft of individual pressed sections.
    pts=[(-.163,.098),(-.156,.117),(-.103,.153),(-.071,.163),(.034,.163),(.136,.121),(.162,.098)]
    plate('Hood',pts,.418,WAX,p,(0,.209,0),b=.0041)
    for j in range(4):
        coords=[(x,j*.139-.004,z+.0043) for x,z in pts]
        for a,b in zip(coords,coords[1:]):beam('Corner seam',a,b,.009,.011,DIE,.00147,p)
    for x,z in [(-.086,.162),(-.034,.165),(.021,.165),(.105,.139)]:
        box('Pressed rib',(x,.207,z),(.008,.411,.011),DIE,.002,p)
    for i,x in enumerate([-.091,.086]):
        for dx in [-.017,.0,.017]:
            box('Latch barrel',(x+dx,-.023,.065),(.011,.014,.052),BLACK,.0031,p)
            box('Rib',(x+dx,-.03,.067),(.0071,.0031,.043),LUG,.001,p)
        for z in [.042,.087]:screw(p,x+.029,-.021,z,.0027,32.)
    curve('Silhouette',[(-.281,-.17,.103),(-.237,-.21,.143),(-.111,-.21,.216),(.09,-.209,.227),(.203,-.207,.19),(.317,-.183,.123)],.011,EDGE,p,soft=True)
    for sign in (-1,1):
        for j in range(9):
            y=.053+j*.037
            box('Slot',(sign*.163,y,-.01),(.011,.012,.067),RUBBER,.0041,p)
            box('Edge',(sign*.167,y-.006,-.011),(.0041,.0031,.059),DIE,.001,p)
        box('Runner',(sign*.133,.219,-.126),(.021,.439,.027),WAX,.003,p)
    sweat(p,.323,.046,-.0202,.064,126,382)
def swivel(n,x,z,side,band,frames,p):
    # A pin is parallel to the line of sight. A second pivot provides a few
    # degrees of play away from the face when the pawl releases.
    q=group(n,(x,-.014-band*.027,z),p=p,sz=.019)
    pivot=group('Tilt',p=q,sz=.014)
    r=.014
    cyl('Lock pin',(0,.021,.0),r,.061,CASE,21,pivot,(90,0,0),b=.002)
    r0=group('Finger',(0,0,-.051),p=pivot,sz=.027)
    box('Pressing',(0,0,0),(.071,.031,.124),PLATE,.0053,r0,seg=4)
    box('Folded return',(side*.032,.004,-.007),(.008,.039,.094),DIE,.0017,r0)
    box('Cap',(0,.0,-.054),(.069,.046,.0061),DIE,.0014,r0)
    # These screw heads and the stamp stay attached to the plate at all times.
    for k in [-1,1]:screw(r0,k*.0214,-.0156,.045,.00276,k*13)
    sweat(r0,.064,.093,-.01594,.001,137,126+band*51+int(9*side))
    for f,deg,splay in frames:
        rotate(q,(f,(.0,-side*deg,0.)))
        rotate(pivot,(f,(splay,0.,side*.7)))
    return q
def sliders(p):
    section('12    ·    第一对活动卡扣')
    for j in [-1,1]:
        sliding=group('Plate carrier '+str(j),p=p,sz=.03)
        loc(sliding,(1254,(0.,.00,.0)),(1275,(0.,.00,.0)),(1277,(0.,-.031,0.)),(1280,(-j*.074,-.044,-.029)),(1282,(-j*.077,-.041,-.025)))
        swivel('Outer L' if j==-1 else 'Outer R',j*.129,-.007,j,0,[(1252,.0,.0),(1259,.0,.0),(1262,4.,-3.),(1266,9.1,-7.),(1271,61.1,-4.11),(1275,89.6,-.74),(1277,92.3,-.17),(1280,89.96,0.),(1301,90.,0.)],sliding)
    section('13    ·    滑块与第二对卡扣')
    for j in [-1,1]:
        parent=group('Rail '+str(j),p=p,sz=.061)
        finger=swivel('Inner L' if j==-1 else 'Inner R',j*.073,-.023,j,1,[(1252,.0,.0),(1272,0.,0.),(1274,7.,-6.),(1277,43.,-11.),(1280,91.6,-1.),(1281,90.,.0),(1301,89.7,0.)],parent)
        loc(parent,(1254,(0,.08,.017)),(1261,(0,.064,.0)),(1265,(0,.013,-.021)),(1270,(j*.005,0.,-.036)),(1274,(j*.001,0.,-.043)),(1279,(-j*.003,-.021,-.083)),(1282,(-j*.021,-.023,-.074)))
        brace=group('Side extension',(j*.114,.013,-.031),p=p,sz=.046)
        box('Mating steel',(0,.173,.0),(.121,.337,.062),DIE,.0061,brace,seg=5)
        box('Upper ridge',(0,.173,.031),(.122,.337,.007),CASE,.0021,brace)
        loc(brace,(1254,(j*.094,.04,-.036)),(1267,(j*.119,.04,-.037)),(1274,(j*.134,-.024,-.036)),(1279,(j*.096,-.037,-.017)),(1281,(j*.091,-.041,-.024)))
    section('14    ·    双联锁舌')
    for j in [-1,1]:
        o=group('Lock tongue '+str(j),p=p,sz=.038)
        rod('Draw bar',(0,-.014,-.026),(0,.216,-.026),.013,CASE,17,o,bevel=.0016)
        box('Lug',(0,-.018,-.036),(.041,.021,.093),'Tarnished',.0037,o,seg=4)
        box('Step',(0,-.018,.014),(.041,.024,.0067),PLATE,.001,o)
        box('Strike plate',(0,-.018,-.082),(.041,.024,.013),DIE,.0013,o)
        box('Toe',(0,-.017,-.092),(.041,.021,.009),LUG,.0014,o)
        for k in [-1,1]:screw(o,k*.011,-.0289,.0031,.0034,k*8)
        if j==1:
            # A third polished bridge slides over the join as the tongues meet.
            bridge=group('Bridge plate',(-.02071,-.03081,-.034),p=o,sz=.021)
            box('Cover',(0,0,0),(.078,.005,.084),'Tarnished',.0017,bridge)
            for k in [-.031,-.009,.009,.031]:screw(bridge,k,-.003,.032,.00286,k*27)
            loc(bridge,(1276,(-.02071,.137,-.034)),(1279,(-.02071,.021,-.034)),(1280,(-.02071,-.033,-.034)),(1283,(-.02071,-.03081,-.034)))
            sweat(bridge,.074,.079,-.00251,.0,116,61)
        sweat(o,.039,.081,-.02873,-.028,113,j+21)
        for f,x,y,z in [(1254,.082,.117,-.013),(1259,.081,.051,.0),(1264,.077,-.041,.017),(1269,.083,-.114,.004),(1274,.079,-.126,-.006),(1277,.039,-.127,.006),(1280,.02087,-.141,.001),(1283,.02062,-.133,-.007),(1286,.02062,-.113,-.027),(1289,.02062,-.031,-.003),(1294,.02062,-.021,-.009)]:
            loc(o,(f,(j*x,y,z)))
            rotate(o,(f,(4.1*sin(.16*f),0.,j*.1)))

def housing(p):
    section('15    ·    集光环与悬架')
    for j in [-1,1]:
        q=group('Flank '+str(j),(.31*j,.123,.071),(2,11*j,-21*j),p)
        box('Root',(.0,.211,.071),(.139,.374,.086),WAX,.023,q,seg=4)
        for i in range(4):
            box('Vent',(0,.071*i-.02,-.051),(.129,.029,.013),RUBBER,.004,q)
        beam('Support',(-.348*j,.182,.116),(.016,.176,.029),.06,.038,CASE,.004,q)
        box('Lateral rail',(.171*j,.0,-.014),(.084,.781,.081),DIE,.011,q)
        rod('Focus rail',(.11*j,-.371,.074),(.13*j,.291,.074),.017,STEEL,21,q)
        cord('Black lace',(.071*j,.339,-.047),(-.121*j,.171,-.047),.237,.011,CABLE,q)
        for a in [-.211,-.111,.097,.171]:
            box('Sleeve',(.171*j,a,-.014),(.092,.027,.094),CASE,.003,q)
    ring=group('Outer ring',(0,.141,.179),(0,-1,0),p)
    for i,(r,t) in enumerate([(.337,.017),(.346,.014),(.434,.037),(.477,.011),(.463,.026)]):
        torus('Housing',(0,0,.012*i),r,t,CASE if i%2==0 else ZINC,91,ring,s=10)
    for j in range(9):
        a=group('Yoke',(0,0,.061),(0,0,360*j/9.+13.),ring)
        box('Hook',(.394,.0,-.024),(.118,.076,.047),DIE,.006,a)
        cyl('Boss',(.414,.0,-.061),.021,.031,CASE,9,a,b=.003)
    for j in [-1,1]:
        fore=group('Shallow frame',(j*.309,-.371,-.331),(0,j*26.,0),p)
        box('Strut',(0,0,0),(.129,.061,.471),WAX,.011,fore)
    g=group('Well lamp',(-.054,.257,-.217),(0,9.7,0),p)
    cyl('Window',(0,.0,.0),.039,.041,DIE,31,g,b=.003)
    torus('Retainer',(0,0,-.019),.026,.004,ZINC,24,g)
    cyl('Recess',(0,0,-.021),.025,.003,BLACK,24,g)
    # The beam exits the lower housing. The compositor reads the projected 3D cone.
    end=group('Light target',(0,0,-.71),p=g)
    cone=fx('Search cone','shaft',(0,0,-.024),g,b_x=0.,b_y=0.,b_z=0.,radius=.037,slope=.131,soft=.917,reach=1.377,amount=[(1254,.0),(1269,.03),(1288,.083),(1296,.284),(1301,.317)])
    cone['link_to']=end
def latch():
    s=rig('38  •  锁舌',1254,1300,63,.000071)
    s['glare']=.717;s['contrast']=1.687;s['grain']=.649;s['vignette']=.46
    s.render.motion_blur_shutter=.194;s.cycles.blur_glossy=.096;s.cycles.sample_clamp_indirect=3.61;s.cycles.adaptive_threshold=.032
    castings()
    p=group('Instrument assembly',c=G.ctrl,sz=.114)
    chassis(p);sliders(p);housing(p)
    # Forward travel is tracked in metres. The focus is independently animated.
    stages=[(1254,12.7,-21.1,.997,.521,.521,.86,4.31,-.001),(1263,11.44,-19.7,.972,.537,.571,.859,4.213,-.021),(1272,10.713,-17.761,.941,.544,.594,.851,4.314,-.076),(1280,10.3,-16.7,.936,.54,.538,.847,5.11,-.194),(1286,9.3,-17.31,.976,.513,.361,.851,7.131,-.141),(1290,8.67,-17.89,1.021,.541,.114,.883,10.917,-.051),(1297,7.14,-21.33,1.201,.513,-.279,.998,13.71,.003),(1300,6.51,-23.4,1.257,.49,-.436,1.071,14.417,.073)]
    for f,a,e,w,u,v,d,bias,rack in stages:
        cam=camera(a,e,w,u,v,(0,0,0),roll=bias,dist=d,frame=f,aperture=.391)
        cam.data.dof.focus_distance=d+rack
        cam.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
    rack=cam.data.dof
    for f,z in [(1254,.798),(1261,.811),(1266,.811),(1271,.793),(1277,.773),(1280,.687),(1283,.696),(1284,.717),(1285,.729),(1286,.743),(1287,.764),(1288,.816),(1290,.911),(1294,1.001)]:
        rack.focus_distance=z
        rack.keyframe_insert(data_path='focus_distance',frame=local(f))
    area('Roof seam',(.371,-.071,.441),(.177,-.131,.163),4.611,.149,.031)
    area('Nickel sheen',(.357,-.341,.136),(.217,-.211,.194),.393,.143,.043)
    m=area('Ring rim',(.161,-.231,.396),(-.087,.0,.174),6.61,.48,.047)
    power(m,(1254,1.17),(1265,2.917),(1277,5.317),(1286,5.971))
    a=area('Main gate',(-.309,-.541,.088),(.011,-.037,.003),1.39,.091,.044)
    b=area('Roller',(.189,-.516,.14),(-.081,-.097,.014),2.43,.217,.127)
    c=area('Side light',(.436,-.187,-.014),(.031,-.011,.011),1.61,.063,.043)
    power(a,(1254,.187),(1264,.611),(1273,1.371),(1281,.961),(1289,1.471))
    power(b,(1254,.029),(1265,.233),(1275,.931),(1286,2.916),(1295,3.971))
    power(c,(1254,.057),(1269,.33),(1283,1.087),(1292,1.771))
    # A narrow grazing reflection on the upper ring and an opposing top edge.
    area('Rim · left',(-.337,-.01,.113),(-.216,.0,.167),.637,.071,.044)
    k=area('Rim · right',(.371,-.391,.113),(.161,-.114,.164),1.94,.173,.041)
    power(k,(1254,.057),(1263,.391),(1275,1.791),(1284,1.007),(1291,1.347))
    area('Lid',(.00,-.179,.128),(.016,-.019,.061),.093,.044,.009)
    catchlight('Hood',(.19,.041,.131),(.204,-.031,.156),.413,.086,2.171)
    catchlight('Soft box',(.314,-.773,.371),(.076,0,.0),.264,.074,3.21)
    catchlight('Edge raster',(-.317,.042,-.013),(-.131,.0,.0),.011,.341,1.41)
    # Three staggered mullions are casting objects, flagged off in camera.
    for i in range(3):
        flag=box('Cutter '+str(i+1),(-.311+i*.211,-.308,.023+i*.127),(.056+.011*i,.027,.613),BLACK,.003,rot=(13,40.,-11.))
        flag.visible_camera=False;flag.visible_glossy=False
        if i==0:flag.location.x-=.051
    catchlight('Latch seam',(.291,-.381,.019),(.001,-.143,.026),.051,.181,.55)
    custom(s,'exposure',(1254,-3.689),(1263,-2.881),(1273,-2.433),(1280,-2.151),(1288,-1.721),(1296,-1.171))
    board('Fog','sky',.319,.347,w=.691,h=.71,near=1.031,fall=.817,cold=.013,hot=.074,amount=.771,bokeh=.0131,spread=.097)
    fx('Out of focus','vapor',(.241,-.331,-.211),w=.24,h=.571,spread=.33,amount=.043,seed=411)
    # Raking strip lights tease out the relief of the left-hand latch in sequence.
    a=area('Wet edge / left',(-.337,-.276,.047),(-.127,-.063,-.061),.261,.031,.087)
    power(a,(1254,.379),(1261,.811),(1267,1.117),(1272,1.277),(1282,.737),(1287,.871))
    a=spot('First slider',(-.146,-.267,.177),(-.111,-.051,-.027),.81,21,.019,.577)
    power(a,(1254,.154),(1263,.991),(1267,1.239),(1274,.213),(1281,.137))
    area('Enamel rake',(.071,-.431,.137),(-.027,-.011,.064),.697,.167,.013)
    a=area('Sweeping line',(-.143,-.273,.286),(.163,-.037,.076),.68,.027,.116)
    power(a,(1254,.146),(1266,.881),(1278,1.241),(1286,1.067))
    catchlight('Behind ring',(-.043,.248,.197),(.0,.003,.179),.216,.033,6.91)
    catchlight('Ring front',(.013,-.347,.051),(.011,-.187,.214),.241,.017,11.61)
    catchlight('Shadow side',(-.171,-.299,.073),(-.127,-.041,-.016),.041,.049,5.41)
    b=area('Back rail',(-.311,.16,.071),(-.237,-.111,.121),.461,.017,.137)
    for i in (-1,1):
        seg=curve('Ring piping · south',[(-.319+.56*n/20,-.231,.083+.141*math.sin(.31+2.77*n/20)+i*.013) for n in range(21)],.0087,BRIGHT,p,soft=True,res=3)
    a=area('Short dash',(.137,-.293,.217),(.147,-.172,.171),1.37,.073,.0147)
    power(a,(1254,.669),(1263,1.737),(1273,3.871),(1285,4.39))
    a=spot('Tongue glint',(-.163,-.357,.187),(.0,-.039,.014),.614,19.3,.017,.747)
    power(a,(1254,.053),(1266,1.331),(1275,1.931),(1286,1.317))
    a=area('Pressure mark',(-.177,-.189,.063),(-.164,-.014,-.016),.617,.037,.091)
    power(a,(1254,.077),(1266,.344),(1273,.419),(1286,.349))
    # Laminated viewing port, out of focus between the housing and camera.
    section('16    ·    近景圆窗与弧光')
    port=group('Inspection window / 弧光',p=p)
    def spline(t):return (-.341+.596*t,-.306+.013*cos(6.5*t),.073-.217*(t-.49)**2)
    curve('Rim',[spline(j/27) for j in range(28)],.0087,WAX,port,soft=True,res=4)
    for i,(a,b,r,k) in enumerate([(.029,.077,.0064,.93),(.111,.179,.0084,1.23),(.181,.241,.0051,.164),(.241,.472,.0059,.079),(.534,.763,.0082,1.391),(.773,.814,.0054,.363),(.943,1.,.0113,.711)]):
        m=emit('Rim glint %02d'%i,.17,.117,.29,.721)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        power(m,(1254,9.13*k),(1264,4.71*k),(1273,5.31*k),(1287,6.417*k),(1291,1.737*k))
        curve('Chrome glint',[(x,y-.007,z-.0031) for x,y,z in [spline(a+(b-a)*j/8) for j in range(9)]],r,m,port,soft=True,res=4)
    loc(port,(1254,(-.013,.0,.014)),(1269,(-.03,.0,.0)),(1281,(-.041,.0,-.013)),(1288,(-.041,.0,-.019)))
    a=area('Blade rub',(.049,-.296,.044),(.014,-.154,-.014),.173,.033,.079)
    power(a,(1254,.014),(1266,.061),(1273,.131),(1282,.117),(1289,.147))
    # Two darker foreground covers sit off axis. Their soft shadows follow the dolly.
    for k in [-1,1]:
        o=box('Baffle '+str(k),(.384*k,-.326,-.143),(.211,.064,.557),RUBBER,.037,port,(0,21.*k,0))
        o.visible_shadow=False
    # A short reflection slides across the two exposed corners as they approach.
    c=area('Latch pair',(.081,-.277,.151),(.011,-.173,.004),1.,.077,.017)
    power(c,(1254,.03),(1266,.59),(1276,.583),(1280,1.437),(1285,1.971),(1288,1.37))
    a=spot('Top crest',(.183,-.217,.137),(.016,-.011,.073),3.1,28,.007,.837)
    power(a,(1254,.469),(1263,.716),(1274,1.711),(1287,2.31))
    a=spot('Return glint',(-.047,-.224,-.137),(-.103,-.117,-.044),.37,38,.02,.541)
    power(a,(1254,.09),(1264,.13),(1275,.26),(1286,.13))
    board('Macro glass','diffusion',.5,.51,radius=.00221,soft=.263,threshold=.279,flare=.031,halo=.119)
    mark(1254,'第一对');mark(1268,'外翻');mark(1281,'咬合');mark(1292,'拉出画面');finish(frame=1284)
