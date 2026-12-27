"""04 deck and vehicle kit. The separately rigged 03 river view lives in bridge_span."""
from rig import *
from city import cord
def masonry(site,base,extent,p,ang=0,unit=.403,high=.192,rows=54,label='Ashlar',offset=.5):
    g=group(label,base,(0,0,ang),p)
    count=max(1,int(extent/unit));unit=extent/count
    for j in range(rows):
        shift=offset*unit*(j%2)
        z=(j+.5)*high
        x=-extent*.5+unit*.5+shift
        o=box('Course %02d'%j,(x,0,z),(unit-.014,.112,high-.012),site,.013,g,seg=1)
        if count>1:
            a=o.modifiers.new('Masonry pitch','ARRAY');a.use_relative_offset=False;a.use_constant_offset=True
            a.constant_offset_displace=(unit,0,0);a.count=count-int(bool(shift))
        if shift>0:
            for k in [-1,1]:box('Quoin',(k*(extent*.5-shift*.5),0,z),(shift-.012,.112,high-.012),site,.012,g,seg=1)
    return g
def pier(pos,name,detail=True):
    g=group(name,pos)
    mat('Stone blocks',.116,.139,.77,.187,4.2,grain=.86)
    mat('Aged footing',.085,.07,.651,.276,1.65,grain=.93)
    for i,(z,w,h) in enumerate([(-5.8,6.8,.88),(-5.29,7.03,.20),(-4.93,6.65,.55),(-4.4,7.087,.45),(-4.,6.48,.35),(-3.764,6.6,.16),(-3.175,5.87,1.02)]):
        box('Cutwater sill %d'%i,(0,0,z),(w,w*.659,h),'Aged footing',.052,g)
    for x in [-1,1]:
        o=group('Battered pilaster',(x*1.238,0,0),p=g)
        box('Bedding',(0,0,4.233),(2.312,3.15,14.38),'Concrete',.044,o)
        box('Plinth',(0,0,-2.73),(2.646,3.775,2.666),'Aged footing',.061,o)
        box('Stone weathering',(0,0,-1.232),(2.645,3.648,.447),'Stone blocks',.051,o)
        if detail:
            for k in [-1,1]:
                masonry('Stone blocks',(0,k*1.60,-1.017),2.394,o,rows=52)
            masonry('Stone blocks',(x*1.158,0,-1.017),3.13,o,90,rows=52)
        if detail:
            ry=-1.96
            box('Buttress core',(0,ry,4.08),(1.423,.769,10.21),'Concrete',.033,o)
            masonry('Stone blocks',(0,ry-.391,-1.014),1.487,o,rows=53)
            for side in [-1,1]:masonry('Stone blocks',(.734*side,ry,-1.016),.737,o,90,rows=53)
            box('Buttress shoe',(0,ry,-2.627),(1.647,1.12,3.453),'Aged footing',.063,o)
            box('Weather course',(0,ry,-.994),(1.673,1.147,.23),'Stone blocks',.043,o)
        for k in range(6):
            box('Corbel',(0,0,9.13+k*.331),(2.412+k*.12,3.361+.07*k,.353),'Stone blocks',.032,o)
    box('Keystone',(0,0,12.6),(5.65,3.573,3.36),'Stone blocks',.072,g)
    box('Crown',(0,0,14.36),(6.05,3.98,.398),'Aged footing',.044,g)
    return g
def steel_bridge(upper=False):
    rng=random.Random(684)
    section('01    ·    钢梁与桥面   /   DECK')
    deck=group('Deck   /   钢桥总控')
    mat('Blacktop',.052 if upper else .034,.24 if upper else .18,.428 if upper else .65,.178 if upper else .236,12.78 if upper else 5.32,grain=.43 if upper else .63)
    mat('Tar lines',.424,.437,.48,.041,6.1,grain=.43)
    mat('Wet rail',.289,.95,.185,.025,4.71,grain=.39)
    box('Wearing course',(0,0,-.15),(81.,11.24,.3),'Blacktop',.018,deck)
    box('Walkway',(0,0,.483),(81.,1.476,1.022),'Concrete',.021,deck)
    if upper:mat('Oak',.097,.047,.688,.124,9.8,grain=.377)
    for i in range(-81,82):
        box('Plank',(i*.486,0,1.012),(.48,1.514,.063),'Oak' if upper else ALLOY,.007,deck,seg=1)
    for k in (-1,1):
        for y in (.81,5.29):
            box('Kick rail',(0,k*y,.144),(81.,.177,.281),IRON,.022,deck)
            for z in [.37,.48,.728,1.04]:rod('Guard',(-40,k*y,z),(40,k*y,z),.033 if z>.8 else .019,'Wet rail',10,deck)
            for i in range(-37,38):
                x=1.07*i
                box('Safety posts',(x,k*y,.594),(.047,.056,.923),ALLOY,.006,deck,seg=1)
        for cy in (2.916,3.008):box('Centre paint',(0,cy*k,.01),(81,.029 if upper else .043,.02),'Tar lines',0,deck)
        for i in range(-15,16):
            box('Outer lane marking',(2.56*i,4.583*k,.01),(1.87,.048,.015),'Tar lines',0,deck)
    section('02    ·    铆接钢构   /   TRUSS')
    step=1.337
    for k in (-1,1):
        tr=group('South' if k<0 else 'North',(0,k*5.723,0))
        for z in [-1.968,-1.691,-.52,.185,1.32]:
            box('Girder',(0,0,z),(78.5,.224,.138),IRON,.009,tr)
            box('Web flange',(0,0,z+.077),(78.5,.323,.037),'Wet rail',.006,tr)
        for i in range(-26,27):
            x=i*step
            box('Tie',(x,0,-.37),(.134,.283,3.424),ALLOY,.012,tr,seg=1)
            for sign in [-1,1]:
                beam('Lattice',(x,.061*sign,-.542-1.636*sign),(x+step,.061*sign,-.542+1.636*sign),.082,.071,'Wet rail',.005,tr)
            box('Gusset',(x,.167*k,.28),(.281,.037,.328),IRON,.011,tr,seg=1)
            box('Cross sleeper',(x,0,-1.951),(.162,1.525,.189),IRON,.014,tr,seg=1)
            if -12<x<21:
                for d in [-1,1]:rod('Rivet',(x+.086*d,k*.182,.369),(x+.086*d,k*.206,.369),.02,STEEL,8,tr)
    section('03    ·    吊索   /   HANGERS')
    for k in (-1,1):
        g=group('Main catenary',(0,k*5.801,.0))
        if upper and k<0:continue
        points=[]
        for i in range(-69,70):
            x=i*.59;points.append((x,0,4.62+11.33*(1.-abs(x)/39.)**2))
        for y in [-.079,.079]:curve('Main cable',[(a,y+k*(.61 if upper else 0.),b) for a,_,b in points],.047 if upper else .104,ALLOY,g,False,2)
        for i in range(-37,38):
            x=i*.963
            if abs(x)<2.75:continue
            z=4.62+11.33*(1.-abs(x)/39.)**2
            rod('Hanger %02d'%i,(x,0,-.091),(x,0,z),.027,STEEL,12,g)
            for y in [.245,1.203,z-.19]:cyl('Saddle pin',(x,0,y),.051,.212,IRON,12,g)
        for i in range(9):
            for e in [-1,1]:
                if not upper and i%2==1:continue
                rod('Radial stay',(e*1.2,.26*k,12.3+.271*i),(e*((12.125 if upper else 15.59)+1.31*i),.196*k,-.765),.009 if not upper else .016,IRON,10,g)
    section('04    ·    砖石桥墩   /   PIERS')
    pier((0,-7.42,0),'South tower',not upper);pier((0,7.42,0),'North tower',not upper)
    section('05    ·    横向联结   /   CROSS BEAMS')
    for j in range(-10,15):
        x=j*2.058
        if abs(x)<2.4:continue
        for sign in [-1,1]:
            y=sign*3.385
            # Truss cap seen through the cables. In the plan view the road remains visible.
            z=2.578 if upper else 1.181
            box('Cross girder',(x,y,z),(.198 if upper else .157,5.24,.112),ALLOY,.014)
            box('Bearing strap',(x,y,z+.06),(.239,5.33,.033),'Wet rail' if not upper else ALLOY,.009)
            for b in [-1,1]:box('Connection',(x,y+b*2.57,z),(.27,.37,.22),IRON,.016)
            if upper:
                for b in (-1,1):
                    box('Crossbeam tab',(x,y+b*2.46,z+.143),(.342,.211,.096),ALLOY,.015)
                    for dx in [-.095,.095]:cyl('Tab bolt',(x+dx,y+b*2.46,z+.21),.026,.056,STEEL,8)
    return deck
def silver_leaf(name,brightness,stretch=(1.,1.,1.),seed=0):
    """A broken edge highlight in the metal. Clip against an object-space noise field."""
    m=emit(name,brightness,.106,.221,.9)
    t=m.node_tree;bs=bsdf(m);n=t.nodes;link=t.links.new
    pos=n.new('ShaderNodeTexCoord');pos.location=(-1070,80)
    sc=n.new('ShaderNodeVectorMath');sc.operation='MULTIPLY';sc.location=(-875,80);sc.inputs[1].default_value=stretch
    noi=n.new('ShaderNodeTexNoise');noi.location=(-631,75);noi.noise_dimensions='4D'
    noi.inputs['Scale'].default_value=2.379;noi.inputs['Detail'].default_value=4.66
    noi.inputs['Roughness'].default_value=.73;noi.inputs['W'].default_value=float(seed)
    val=n.new('ShaderNodeMapRange');val.location=(-371,83)
    for k,a in {'From Min':.412,'From Max':.61,'To Min':.0195,'To Max':brightness}.items():val.inputs[k].default_value=a
    link(pos.outputs['Object'],sc.inputs[0]);link(sc.outputs[0],noi.inputs['Vector'])
    link(noi.outputs['Fac'],val.inputs['Value']);link(val.outputs[0],bs.inputs['Emission Strength'])
    return m
def bridge():
    # The river view has its own kinetic tower and two separately moving spans.
    from bridge_span import bridge as river_view
    return river_view()

def pass_car(n,y,start,speed,trail,p=None):
    # Forward is local +X. Lamps and trailing phosphor are separate meshes.
    sign=1 if speed>0 else -1
    a=group(n,(start,y,.011),(0,0,0 if speed>0 else 180),p)
    a.scale=(.57,.456,.585)
    box('Chassis',(0,0,.351),(3.711,1.49,.486),BLACK,.172,a,seg=3)
    box('Cab',(-.185,0,.763),(1.84,1.402,.521),GLASS,.162,a,seg=3)
    box('Lacquer roof',(-.294,0,1.018),(1.291,1.303,.098),IRON,.048,a)
    for k in [-1,1]:
        box('Headlamp',(1.816,.53*k,.45),(.14,.267,.163),'Headlights',.042,a)
        box('Tail lamp',(-1.822,.569*k,.407),(.09,.256,.137),'Dull',.035,a)
        for x in [-1.23,1.178]:cyl('Tire',(x,k*.712,.284),.271,.19,RUBBER,20,a,(90,0,0))
        streak=group('Shutter trace',(1.642,k*.438,1.217),p=a)
        bar=box('Long exposure',(-.51*trail,.0,.0),(trail,.137 if speed>0 else .239,.046),'Headlights' if speed<0 else 'North light',.012,streak)
        box('Falloff strip',(-1.22*trail,0,-.003),(.373*trail,.15,.029),'Lamp trail',.009,streak)
        for v in range(2):
            echo=box('Echo %d'%v,((-1.87-v*.986)*trail,.0,-.015),(.944*trail,.159,.027),'Lamp echo',.008,streak)
        sc=[(140,.684),(152,.668),(162,.709),(174,.914),(180,1.04),(186,1.142)]
        scale(streak,*[(f,(x,1.,1.)) for f,x in sc])
    loc(a,(133,(start-speed*7,y,.011)),(140,(start,y,.011)),(163,(start+23*speed,y,.011)),(186,(start+46*speed,y,.011)),(194,(start+54*speed,y,.011)))
    return a
def deck():
    s=rig('04  •  桥面流光',140,186,56,.00061)
    s['glare']=1.164;s['vignette']=.616;s.render.motion_blur_shutter=.478
    s.cycles.adaptive_min_samples=7;s.cycles.adaptive_threshold=.046
    s['contrast']=1.237;s['grain']=.688
    custom(s,'exposure',(140,-.118),(148,-.211),(158,-.195),(169,-.211),(176,-.42),(186,-1.01))
    steel_bridge(True)
    section('06    ·    交通   /   RUNS')
    light_primary=emit('Headlights',5.38,.174)
    power(light_primary,(140,6.12),(151,5.74),(173,5.111),(180,4.61),(183,1.37),(186,.162))
    light_secondary=emit('North light',.847,.153)
    power(light_secondary,(140,.808),(169,.746),(180,.518),(186,.118))
    line_tail=emit('Lamp trail',.964,.031)
    power(line_tail,(140,.964),(175,.912),(180,.768),(186,.121))
    echo=emit('Lamp echo',.027,.003)
    power(echo,(140,.0),(163,.0),(172,.037),(178,.077),(186,.089))
    root=group('Vehicles   /   车队')
    for j,(y,start,speed,trail) in enumerate([
        (-3.393,8.197,-.762,3.53),(-3.557,18.131,-.793,3.771),(-3.363,32.814,-.751,3.711),
        (-3.511,40.629,-.753,3.941),(-3.41,48.16,-.798,4.26),(-3.495,54.117,-.804,4.57),
        (2.718,11.241,.764,2.41),(2.677,-3.391,.703,2.436),(2.653,-14.91,.873,2.72),
        (3.677,-22.051,1.032,2.272),(2.201,-34.07,1.282,2.765)]):
        pass_car('Car %02d'%(j+1),y,start,speed,trail,root)
    section('07    ·    光斑   /   CAUSTIC')
    for j in range(-1,19):
        x=.995*j
        for b in (-1,1):
            beam('Plan brace',(x,-5.812+b*.492,1.866),(x+.985,-5.812-b*.492,1.865),.053,.065,STEEL,.007)
        rod('Suspender • secondary',(x,-6.191,1.73),(x-4.13,-12.94,11.91),.037,ALLOY,12)
    for y in [-5.302,-6.294,-.718]:
        box('Top chord',(8.51,y,1.735),(19.34,.116,.133),STEEL,.012)
        box('Glint',(8.51,y,1.814),(19.34,.012,.008),'Dull',.002)
    spot('Skyline reflection',(5.232,-2.508,6.82),(9.73,-5.847,1.892),281.,48.,.024,.7)
    # Street pool from below the steelwork and a harder travelling sodium reflection above it.
    mat('Steel stripe',.623,.584,.38)
    shine=area('Long moving strip',(9.63,-2.423,1.755),(9.63,-2.423,0),281.,3.87,1.47)
    power(shine,(140,91.),(154,122.),(171,141.),(186,104.))
    tracking(shine,[(140,((7.712,-3.301,2.273),(7.78,-3.26,0))),(163,((9.142,-3.11,2.22),(9.194,-3.034,0))),(186,((10.61,-2.519,2.375),(10.749,-2.417,0)))])
    a=spot('Travel over steel',(9.143,-6.334,6.014),(9.56,-.59,0),1140.,84,.151,.783)
    power(a,(140,197.),(169,321.),(186,317.))
    area('Rail above',(11.41,4.236,6.71),(9.821,0,.471),31.,9.44,.37)
    area('Wire catch',(16.48,-11.52,8.4),(8.016,-5.6,2.61),74.,3.61,.723)
    area('Tower glint',(6.63,-3.11,5.5),(4.21,-7.03,2.54),6.,3.61,1.2)
    for j in range(4):
        x=6.172+j*2.06
        box('Bridge luminaire',(x,-5.772,1.574),(1.836,.107,.035),'Dull',.009)
    # Second steel deck, lit from within the truss. Independent washers and plates
    # on each cross member let the reveal travel without drawing streaks in post.
    glass=silver_leaf('Guard lighting',1.72,(2.,2.,1.7),21)
    leaf=silver_leaf('Flashing fillet',.32,(.8,1.6,1.),6)
    for j in range(5,14):
        box('Row of deck lamps',(j*.995,-5.767,1.557),(.944,.273,.022),glass,.005)
        box('Skirt highlight',(j*.995,-6.316,1.812),(.981,.078,.047),leaf,.008)
        box('Lateral shadows',(j*.995,-4.717,1.462),(.116,1.102,.12),BLACK,.015)
        for a1 in (-1,1):
            beam('Raker',(j*.995,-4.905,1.58),(j*.995+.434*a1,-5.36,1.54),.045,.051,ALLOY,.008)
        for q in (-1,1):rod('Rail stay',(j*.995,.811*q,1.009),(j*.995,.811*q,1.68),.023,STEEL,10)
    for sign in (-1,1):
        for zz in (1.341,1.626):rod('Walkway tube',(-24,.811*sign,zz),(34,.811*sign,zz),.021,ALU,10)
        for m in range(4):
            y=sign*(1.671+.828*m)
            for j in range(12):
                box('Paint fleck',(j*2.173,y,.019),(1.944,.022,.012),'Tar lines',.003)
    mask=area('Overhead rail projector',(9.12,1.282,4.134),(9.123,-1.491,.354),219.,.293,.481)
    mask.data.spread=rad(98)
    power(mask,(140,21.),(155,48.),(171,47.),(186,44.))
    spot('X-braces',(9.241,-7.27,5.74),(9.817,-5.83,1.808),519.,93,.48,.71)
    rain_key=area('Along the rain line',(9.31,-4.316,2.153),(9.48,-3.413,.093),68.,5.546,.421)
    power(rain_key,(140,56.),(155,121.),(171,139.),(186,107.))
    for j in range(4,13):
        x=j*.977
        for d in (-1,1):
            rod('Thread over lens',(x,-6.334+.041*d,1.94),(x-4.23+.021*d,-12.45+.048*d,10.046),.011,'Wet rail',10)
    over=area('Longitudinal reflection',(9.621,.447,2.63),(9.57,-.14,.981),153.,6.331,1.04)
    power(over,(140,27.),(154,39.),(168,41.),(180,37.),(186,39.))
    for j in range(3,21):
        x=.84*j
        box('Anti-slip riser',(x,0,1.154),(.037,1.518,.074),BLACK,.004)
        box('Offside steel lip',(x, .863,1.31),(.813,.071,.134),IRON,.009)
        box('Walkway kerb',(x, .869,1.381),(.815,.088,.039),STEEL,.006)
    for j in range(4,14):
        x=j*.995
        for side in (-1,1):
            rod('Tie rods',(x,-5.812+.492*side,1.95),(x+.985,-5.812-.492*side,1.95),.018,leaf,10)
    line=area('Long flange',(8.628,-7.14,2.7),(9.14,-5.134,2.18),76.,5.2,.135)
    power(line,(140,64.),(155,155.),(167,142.),(186,184.))
    returns=silver_leaf('Crossbeam scallops',.62,(9.,1.,8.),71)
    skirt=silver_leaf('Corrugated trim',1.42,(1.22,2.9,4.6),17)
    for j in range(3,7):
        x=2.058*j
        tab=box('Sill plate',(x,-5.667,2.782),(.235,.73,.048),returns,.006)
        for k in range(4):
            yy=-5.174+k*.297
            box('Scallop',(x-.077,yy,2.695),(.055,.308,.032),returns,.004)
        for y in (-6.07,-.773):
            box('Key',(x,y,2.80),(.276,.204,.061),leaf,.006)
        for i in (-1,1):
            tube=(x,-6.11,2.802)
            end=(x-3.91+i*.07,-13.51,12.65)
            rod('Guide wire',tube,end,.012,ALLOY,9)
    box('Outer drip rail',(9.074,-6.446,1.842),(9.119,.107,.145),ALLOY,.014)
    box('Reflected strip',(9.071,-6.446,1.918),(9.101,.064,.016),skirt,.005)
    for k in range(14):
        x=k*.625+5.182
        box('Lower bars',(x,-5.872,1.576),(.491,.211,.26),BLACK,.011)
        box('Guard gap emitter',(x,-5.67,1.599),(.483,.074,.029),'Dull',.004)
    box('North buffer',(8.742,1.104,1.473),(9.177,.052,.115),ALU,.014)
    for j in range(4,16):
        x=j*.923
        box('Upper shadow rib',(x,.18,1.581),(.048,1.835,.048),BLACK,.005)
    upper_enrichment()
    fx('Headlight haze','vapor',(10.26,-2.41,1.491),w=4.947,h=2.31,seed=702,amount=[(140,.061),(151,.107),(173,.164),(186,.217)],speed=.37,spread=.237,occlusion=.85)
    fx('Mist over the Brooklyn tower','vapor',(6.018,-5.941,4.037),w=3.2,h=3.2,seed=215,amount=.038,spread=.411)
    for f,elev,span,angle,dist,x,y,v in [
        (140,66.13,29.2,32.01,32.91,6.197,-2.311,.481),(150,71.5,26.72,27.21,30.64,7.741,-2.374,.461),
        (163,77.31,24.41,21.06,28.68,9.431,-2.211,.476),(176,81.2,23.586,13.94,27.004,10.961,-2.419,.489),
        (186,84.11,19.34,12.606,24.13,12.316,-2.641,.482)]:
        camera(.001,elev,span,.5,v,(x,y,0.),roll=angle,dist=dist,frame=f,aperture=1.073)
    key(s.render,'motion_blur_shutter',[(140,.542),(157,.502),(166,.424),(177,.573),(182,.869),(186,1.17)])
    mark(140,'Pitch');mark(163,'Crossing');mark(184,'Push')
    finish(frame=163)

def upper_enrichment():
    # Balcony shadows and low reflector lamps are separate from road exposure.
    section('08    ·    引桥上层与高架投影')
    zinc=silver_leaf('Cold rim',.363,(1.73,4.047,3.16),53)
    pearl=silver_leaf('Underlight',1.997,(1.143,7.133,5.169),345)
    cable=silver_leaf('Suspended glint',.269,(.764,.814,.459),389)
    blade=next(n for n in cable.node_tree.nodes if n.type=='MAP_RANGE')
    key(blade.inputs['To Max'],'default_value',[(140,.033),(147,.084),(162,.113),(181,.076),(186,.037)])
    # Lit line along the low catwalk, single crossbeams, bolts and folded plates.
    for j in range(3,8):
        x=j*2.058
        box('Splice',(x,-.881,2.695),(.274,.711,.169),ALLOY,.017)
        for a in (-1,1):
            box('Fastener', (x+.084*a,-.852,2.802),(.037,.091,.023),STEEL,.005)
            box('Joint ledge',(x+.091*a,-4.714,2.706),(.041,1.913,.023),zinc,.0037)
            box('North return',(x+.089*a,2.794,2.7),(.04,2.961,.021),zinc,.007)
        for k in range(7):
            y=-4.433-.2081*k
            box('Plate',(x,y,2.726),(.176,.201,.041),zinc,.003)
        box('Cross member',(x,-5.106,2.714),(.146,2.146,.081),ALLOY,.007)
        for k in range(3):
            x0=x+.671*k
            rod('Cable to south',(x0,-6.237,2.283),(x0-4.161,-14.133,11.714),.032,cable,11)
    for j in range(8,29):
        x=j*.511
        # An actual barrier above the deck throws a ribbon of shadow on the timber walkway.
        shade=box('Shadow blade',(x,.01,1.847),(.123,1.627,.037),IRON,.003)
        shade.visible_camera=False
        box('Web under shadow',(x,.061,1.131),(.039,1.567,.031),BLACK,.003)
        box('Inner underpass strip', (x,-5.113,1.657),(.48,.182,.057),pearl,.007)
        box('Strip breaker',(x-.251,-5.117,1.671),(.032,.191,.08),BLACK,.004)
        box('Damp drip rail',(x,-6.312,2.131),(.502,.098,.034),zinc,.008)
        box('Ballast',(x,.839,1.817),(.438,.146,.097),ALLOY,.012)
        box('Rivet head',(x,.847,1.893),(.051,.144,.031),zinc,.006)
    for k in [-1,1]:
        for j in range(3):
            y=k*(.507+j*.529)
            rod('Overhead shadow',(1.,y,1.877),(19.8,y,1.877),.074 if j!=1 else .023,IRON,10).visible_camera=False
    for i in range(3):
        x=4.71+i*3.7
        beam('Rigging top',(x,4.571,2.732),(x+3.34,6.371,3.29),.061,.103,ALLOY,.011)
        beam('Rigging top',(x,6.371,3.29),(x+3.34,4.571,2.732),.061,.103,IRON,.011)
    keylight=spot('Upper rail projector',(9.007,-1.991,6.041),(9.617,.01,1.143),663.,71.,.11,.651)
    power(keylight,(140,131.),(152,293.),(171,317.),(186,271.))
    for j in range(2,8):
        x=j*2.058
        for k in range(3):
            y=-6.214+k*.393
            block=box('Sill shadow',(x-.747,y,2.219),(1.336,.126,.041),BLACK,.004)
            block.visible_camera=False
    for j in (4,5,6,7):
        x=j*2.058
        area('Flange wash',(x-.133,-6.317,3.738),(x,-4.773,2.644),12.61,.087,1.116)
    area('Open railing',(8.741,-9.161,5.511),(9.641,-5.414,2.133),201.,4.131,.391)
    area('Cast light along north lane',(8.268,3.194,7.934),(9.419,2.617,2.471),71.,4.981,.253)
    key2=area('Tungsten under deck',(9.231,-4.726,1.076),(9.473,-3.99,.0),26.,3.976,.184)
    power(key2,(140,13.),(153,27.),(164,36.),(186,12.))
    # The fast pan has a slightly milky shutter echo concentrated on headlamps.
    board('Long shutter','diffusion',.5,.5,radius=.00149,soft=.469,threshold=.409,halo=.137,flare=.071,
        amount=[(140,.831),(158,.683),(173,.731),(182,.941),(186,1.179)])
