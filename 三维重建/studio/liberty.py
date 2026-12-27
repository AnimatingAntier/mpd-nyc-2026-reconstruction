"""41 + 45. One sculpt, two camera setups. World origin lies directly
below the head in the pavement. The arm, lantern, hoarding and cables
are re-usable in both shots. No source image forms part of this scene.
"""
from liberty_crown import *
from corona import LUG
from liberty_arm import arm,cast_lighting,LANTERN
from torch import LABELS,inks,kiosk,receptacle,card,tag
from shelter import uvmesh
from pedal import catchlight,bike,palette_cycle
from street import building,roadblock,pavement,asphalt,cone
from actuators import rubble,stone,chips
K_HEAD=(0.,0.,2.416)
HEAD_ROT=(13.719,-5.761,-37.617)
def decal(p,skin,idx,x0,z0,w,h,turn,layer):
    # Place a UV net on the analytical cheek, then let Shrinkwrap follow shape key edits.
    q,t=np.mgrid[-1:1:23j,-1:1:23j]
    if idx in [0,1,6]:
        u=t*np.sqrt(1.-.5*q*q);v=q*np.sqrt(1.-.5*t*t)
    else:u=t;v=q
    if G.lo==1434:
        from liberty_print import diecut,transfer
        u,v,use=diecut(t,q,u,v,idx,layer)
    a=rad(turn)
    x=x0+.5*(w*u*cos(a)-h*v*sin(a));z=z0+.5*(w*u*sin(a)+h*v*cos(a))
    y=-front(x,z)-.011-.002*layer
    vs=np.stack([x,y,z],axis=-1).reshape((-1,3))
    uv=np.stack([.5+.499*u,.5-.499*v],axis=-1).reshape((-1,2))
    j,k=np.mgrid[:22,:22];i=j*23+k;faces=np.stack([i,i+1,i+24,i+23],axis=-1).reshape((-1,4))
    if G.lo==1434:faces=faces[use]
    o=uvmesh('Cheek • '+LABELS[idx],vs.tolist(),faces.tolist(),uv,LABELS[idx],p,smooth=True)
    if G.lo==1434:transfer(o,idx,layer)
    q=o.modifiers.new('Conform to bronze','SHRINKWRAP')
    q.target=skin;q.wrap_method='NEAREST_SURFACEPOINT';q.offset=.0047+.0019*layer
    q.wrap_mode='ABOVE_SURFACE'
    if G.lo==1434:
        # Tiny folds along the cut edge sit above the copper after shrinkwrap.
        edge=o.vertex_groups.new(name='Deckle  /  破边')
        d0=np.maximum(abs(u),abs(v))
        for ix,wgt in enumerate(np.clip((d0.ravel()-.543)/.398,0.,1.)**2):
            if wgt>.001:edge.add([ix],float(wgt),'REPLACE')
        forge(o,.012,.031,2)
        o.modifiers[-1].vertex_group=edge.name
        solid=o.modifiers.new('Paper stock','SOLIDIFY')
        solid.thickness=.00169;solid.offset=-1.
    return o
def cheek_print(head,skin):
    section('28    ·    曲面贴纸与丝网印刷')
    p=group('Stickers  /  贴纸组',p=head)
    for i,data in enumerate([(6,.518,-.557,.186,.221,32),(3,.761,-.458,.306,.216,27),
        (2,.659,-.697,.213,.153,-20),(4,1.027,-.427,.267,.139,0),(5,.853,-.334,.311,.104,28),(0,.818,-.691,.223,.23,-19),
        (7,.867,-.529,.189,.19,15),(1,.792,-.924,.291,.158,4),(5,.997,-.81,.172,.062,42),(0,.959,-.235,.092,.12,-9),
        (3,.637,-.329,.117,.046,45)]):
        idx,x,z,w,h,rot=data
        if G.lo==1434:
            from liberty_print import size
            x,z,w,h,rot=size(idx,i,x,z,w,h,rot)
        # Small screenprints sit high on the cheekbone.
        decal(p,skin,idx,x+(.067 if G.lo==1434 else .394),z+(.106 if G.lo==1434 else -.121),w*(.963 if G.lo==1434 else .764),h*(1.017 if G.lo==1434 else .811),rot+2.44,i)
    return p
def complexion(head):
    # Cast-in seams and little sutures on the polished side of the mask.
    p=group('Copper seams',p=head)
    for j,(az0,az1,z0,z1) in enumerate([(.856,1.507,-1.363,-1.237),(.89,1.476,-1.346,-1.222),(1.34,1.328,-1.097,.247),(-1.319,-1.273,-.515,.426)]):
        n=61;z=np.linspace(z0,z1,n);x=np.linspace(az0,az1,n)
        rx=profiles(PROFILE,z)[0];x=np.clip(x,-rx*.985,rx*.985)
        y=-front(x,z)-.001
        curve('Rolled seam',np.stack([x,y,z],-1),.0039,COLD if j!=1 else DULL,p,res=1)
    # Subtle manually grouped corrosion islands. Each dent has an irregular lip.
    rng=np.random.default_rng(67);sample=[]
    for x,z,w,h,num in [(-.21,.907,.328,.17,45),(.54,.891,.219,.15,33),
           (.877,-.126,.28,.186,117),(.287,1.102,.431,.223,55),(.537,.594,.376,.084,39),(-.115,-.691,.094,.24,44),(.437,-1.973,.247,.136,61),(.205,-1.945,.271,.157,108),(-.45,-1.841,.167,.121,48),
           (.011,-.258,.082,.237,23),(-1.031,-.416,.157,.144,27),(-.657,.827,.18,.119,29)]:
        for j in range(num):
            rx=rng.normal(x,w*.66);rz=rng.normal(z,h*.76)
            if (abs(rx)-.691)**2+(rz-.27)**2<.089 or rz<-2.08 or abs(rx)>1.241 or abs(rx)>.721 and rz<-1.5:continue
            sample.append([rx,rz,rng.uniform(.0019,.0133)])
    if G.lo==1434:
        for x,z,w,h,n in [(-.182,.541,.224,.116,33),(.366,.943,.284,.483,46),(.611,-.071,.277,.391,39),(-.917,.013,.126,.366,31),(-.091,-1.61,.586,.293,77)]:
            for j in range(n):
                sample.append([rng.normal(x,w*.59),rng.normal(z,h*.519),rng.uniform(.0021,.0167)])
    x,z,r=np.array(sample).T
    u=np.arange(9)[None,:]*TAU/9
    r=r[:,None]*(.791+rng.random((len(r),9))*.661)
    def metal_patch(factor,offset):
        xx=x[:,None]+r*np.cos(u)*factor;zz=z[:,None]+r*np.sin(u)*factor*.761
        q=np.stack([xx,-front(xx,zz)-offset,zz],axis=-1)
        if G.lo==1511:
            from liberty_face import return_plane,street_plates
            q+=street_plates(xx,zz)
            q+=return_plane(xx,zz)[:,:,None]*np.array([.176,.209,.034])
        elif G.lo==1434:
            from liberty_intaglio import coining
            q+=sum(coining(q))
        return q
    vs=np.stack([metal_patch(1.,-.003),metal_patch(.857,.0074),metal_patch(.654,.0068),metal_patch(.021,.0012)],axis=1)
    fs=[];ids=[]
    for j in range(len(x)):
        for k in range(3):
            for i in range(9):
                a=j*36+k*9+i;b=j*36+k*9+(i+1)%9
                fs.append((a,b,b+9,a+9));ids.append((1 if k==1 and j%3 else 0) if k<2 else 2)
    o=mesh('Raised corrosion pits',vs.reshape((-1,3)).tolist(),fs,COPPER,p)
    o.data.materials.append(material(DULL));o.data.materials.append(material(COLD))
    for face,k in zip(o.data.polygons,ids):face.material_index=k
def sculpture(lo,hi):
    section('21    ·    自由女神  /  LIBERTY')
    root=group('Lady Liberty   /   总控')
    head=group('Portrait   /   头部转向',K_HEAD,HEAD_ROT,root)
    head.scale=(1.026,1.011,1.027) if lo==1434 else (1.013,1.037,1.023)
    if lo==1511:head.location.z=2.366;head.location.x=.048;head.rotation_euler=angles((11.66,-6.571,-35.482))
    else:head.rotation_euler=angles((11.976,-6.791,-36.163));head.scale.x=1.052;head.location.z-=.09;head.location.x=-.039
    skin,eyes=headmodel(head,-12.441 if lo==1434 else -18.13,-5.84 if lo==1434 else -2.91)
    diadem,rays=crown(head,lo,hi)
    complexion(head)
    stickers=cheek_print(head,skin)
    if lo==1511:
        # Set the mask back into the frame between the temple rolls and
        # keep the crest and all seven ray mounts in their own register.
        for o in list(head.children):
            if o not in rays+[diadem] and not o.name.startswith('Coiffure'):
                o.location+=V((-.086,-.027,-.071))
        head.location.z+=.012
    return root,head,diadem,rays
def portrait_lights(near):
    # High left backlight, two narrow reflectors and a very low fill.
    return [
       area('Rain rim',(-3.316,2.711,6.241),(-.89,-.264,3.624),2436.,1.139,1.231),
       area('Storm light',(-4.971,.714,4.817),(-.274,-1.263,3.),157.,.716,.871),
       area('Face rake',(-3.611,-1.931,4.527),(-.884,-1.163,2.956),41.,.48,.617),
       area('Cheek',(.461,-4.06,3.061),(.627,-1.053,2.06),1.71,.163,.311),
       area('High silver',(-1.583,-1.881,8.674),(0,-1.34,2.194),32.,.471,1.41),
       area('Ground reflection',(-1.89,-2.913,.716),(-.814,-1.056,1.647),9.13,.316,.29),
       area('Eastern rim',(4.367,.771,4.157),(1.01,-.976,2.99),17.,.391,1.621),
       spot('Reflection on print',(-.095,-4.267,2.22),(.024,-1.369,1.727),5.7,15.,.163,.47),
       spot('Temple light',(-2.651,-4.861,3.816),(-.763,-1.39,3.26),41.,18.,.137,.54)]
def eye_line(near,lo,hi):
    if near:
        mark(1434,'Through the concrete');mark(1442,'Locator');mark(1454,'Searchlight')
        from liberty_dolly import CLOSE_TRACK
        views=CLOSE_TRACK
    else:
        mark(1511,'Liberty');mark(1516,'Danae Gosset');mark(1536,'Contact');mark(1557,'Crossbar');mark(1570,'Cut power')
        from liberty_dolly import WIDE_TRACK
        views=WIDE_TRACK
    for f,ya,e,w,u,v,d,*roll in views:
        cam=camera(ya,e,w,u,v,K_HEAD,roll=roll[0] if roll else 0.,dist=d,frame=f,aperture=10.87 if near else .691)
        cam.data.dof.focus_distance=d-(1.477 if near else 1.184)
        cam.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
def build(near):
    lo,hi,label=(1434,1459,'41  •  自由女神局部') if near else (1511,1575,'45  •  自由女神全景')
    s=rig(label,lo,hi,112 if near else 108,.0021)
    s['glare']=.834 if near else .807;s['vignette']=.272;s['exposure']=-.06 if near else -.189;s['contrast']=1.343 if near else 1.246;s['grain']=1.048 if near else .623
    s.cycles.adaptive_min_samples=23;s.cycles.adaptive_threshold=.031
    s.render.motion_blur_shutter=.297 if near else .227
    s.render.filter_size=1.076 if near else .907
    copper();inks();chips()
    root,head,diadem,rays=sculpture(lo,hi)
    sleeve,lantern,fire=arm(root)
    lights=portrait_lights(near)+cast_lighting()
    section('40    ·    路口')
    crossing=group('Intersection   /   城市场景')
    scaffold=platform(crossing)
    if not near:
        scaffold.location.x-=.167
        scaffold.location.z-=.063
        scaffold.rotation_euler.z=rad(2.13)
        scaffold.scale=(.993,.921,.971)
    else:scaffold.location.x+=.144;scaffold.location.z-=.096
    area('Frontal edge',(-3.489,-7.947,.758),(-1.474,-8.52,.443),98.,1.334,.121).visible_glossy=False
    curb,grille=trench(crossing)
    if near:
        curb.location=(-1.572,-8.722,.0);curb.rotation_euler.z=rad(-.461)
        grille.scale=(.86,.87,.61)
        grille.location.y=.59
        grille.location.x+=.311
        area('Drainage rake',(-3.741,-7.71,1.161),(-2.914,-8.417,.436),193.,.211,.247)
        area('Front apron',(-3.846,-8.497,.986),(-2.916,-9.611,.031),449.,.781,.099)
        area('Rain bounce',(-4.696,-2.783,1.661),(-4.157,-3.087,.117),21.,.361,.127)
        area('Edge relief',(-2.941,-8.196,.981),(-2.847,-8.619,.459),18.,.14,.057)
    surfaces(crossing,near)
    rigging=cables(crossing,head,lantern)
    meter=fence(crossing)
    section('46    ·    天际线')
    if near:
        # The far windows are separate fixtures at different distances.
        for x,y,z,w,h in [
          (-6.40,8.14,5.76,.037,.055),(-5.711,8.17,5.171,.108,.142),(-5.613,8.17,5.121,.079,.13),
          (-5.26,8.19,4.79,.037,.076),(-4.973,8.19,4.73,.033,.058),(-4.726,8.23,3.91,.136,.237),
          (-4.15,8.2,4.533,.094,.124),(-4.416,8.17,4.693,.039,.071),(-7.33,8.13,5.897,.133,.257),
          (-7.19,8.14,5.954,.087,.136),(-5.94,8.14,5.829,.061,.113),(-5.83,8.14,6.14,.046,.103),
          (-4.91,8.3,2.523,.067,.121),(-5.09,8.3,2.69,.067,.047),(-4.28,8.3,2.596,.066,.077)]:
            box('Wet skyline',(x,y,z),(w,.117,h),'White',.006,crossing)
        building((-8.791,16.351,-5.231),8.911,5.11,17.217,crossing,615,-11,.049,.226)
        building((-1.535,21.634,-4.713),6.4,4.38,20.41,crossing,414,5,.062,.251)
        for j in range(7):
            box('Back windows',(-9.44+j*1.394,13.107,1.061),(.861,.171,1.891),'Dull' if j%3!=1 else BLACK,.031,crossing)
        area('Right construction glow',(-8.128,3.421,1.181),(-5.31,.15,.12),364.,1.613,.441)
    else:
        for i,(x,y,w,h) in enumerate([(-26.773,12.,4.613,18.34),(-33.617,21.34,7.816,17.343),(-36.717,34.67,7.861,12.187),
              (15.527,23.47,6.114,13.491),(12.761,18.437,4.623,12.131),(19.367,33.743,5.711,14.534)]):
            building((x,y,-3.86 if i<3 else -1.324),w,5.13,h,crossing,34+i,(-1)**i*12.,.039 if i<3 else .047,.227 if i<3 else .311)
        building((-30.416,16.761,-3.71),4.673,4.116,17.571,crossing,765,12.,.067,.282)
        building((-23.011,12.314,-3.331),3.39,4.724,8.711,crossing,267,-13.,.043,.293)
        cone((-.107,-5.34,0.),.587,crossing)
        from liberty_street import avenue
        props=avenue(crossing)
    sculpture_link(root,head,sleeve,lantern,lights)
    vapor_system(crossing,near)
    detail_lights(head,sleeve,near)
    if not near:
        wide_lighting(head,sleeve,lantern,diadem,rays,crossing,props,scaffold)
        from liberty_block import dress
        dress(crossing,scaffold,props,meter,head,lantern,sleeve)
    else:close_lighting(head,sleeve,scaffold,curb)
    if near:
        fx('Portrait • windward haze','vapor',(-5.586,-.991,1.717),w=1.493,h=3.493,amount=.083,seed=791,occlusion=.916,spread=.261,white=.694,speed=.181)
        fx('Portrait • left banking','vapor',(-2.849,-2.871,.277),w=2.307,h=.763,amount=[(1434,.023),(1446,.169),(1459,.197)],seed=796,occlusion=.979,spread=.623,white=.611,speed=.61)
        fx('Spindrift over road','vapor',(-1.381,-3.011,.26),w=1.314,h=.741,spread=.654,
            amount=[(1434,.037),(1443,.231),(1453,.38),(1459,.397)],seed=4715,white=.637,speed=.593)
        fx('Left street mist','vapor',(-5.617,-3.523,.391),w=1.24,h=1.116,spread=.416,
            amount=[(1434,.43),(1448,.632),(1459,.811)],seed=1786,white=.827,speed=.461)
        fx('Low ground cloud','vapor',(-2.197,-3.364,.179),w=1.571,h=.56,amount=[(1434,.047),(1444,.176),(1459,.236)],seed=1937,white=.747,spread=.442,speed=.76)
        fx('Pavement • back scattering','halation',(-5.796,-3.927,.219),width=.083,amount=.247)
        fx('Crown • bloom','halation',(.617,-2.49,3.91),width=.056,amount=.196)
        close_locator(scaffold,meter,grille)
    else:
        panorama(scaffold,lantern,props)
        # A couple of pale reflected bands on the lower left.
        fx('Distant road glare','halation',(-14.69,-9.477,.059),width=.081,amount=[(1511,.166),(1538,.107),(1564,.071),(1570,.057),(1574,.0)])
        fx('Torch rim flare','halation',(-6.386,-1.841,7.729),width=.026,amount=[(1511,.113),(1565,.106),(1573,.0)])
        # Two widely spaced banks of moving cloud beyond the edge of the skyline.
        fx('Sky above flame','vapor',(-8.411,5.714,12.731),w=11.746,h=5.411,amount=[(1511,.113),(1531,.099),(1563,.083),(1569,.041),(1574,.0)],seed=287,white=.88,spread=.211,speed=.193)
        fx('Light sheet to the east','vapor',(7.148,2.316,7.241),w=6.849,h=6.226,amount=[(1511,.153),(1541,.147),(1563,.142),(1573,.0)],seed=2714,white=.459,spread=.361,speed=.214)
    eye_line(near,lo,hi)
    from liberty_atelier import tune
    tune(head,sleeve,lantern,diadem,rays,near)
    from liberty_foundry import cast_props
    cast_props(near,root,crossing,curb,scaffold,rigging,sleeve,head)
    from liberty_light import flag
    flag(near)
    if near:
        from liberty_dolly import depth_stage
        depth_stage(sleeve,lantern,meter)
        from liberty_wings import close_set
        close_set(crossing,scaffold)
        board('Night','sky',.111,.429,near=19.146,fall=7.537,hot=.786,cold=.041,w=.336,h=.991,spread=.247,speed=.278,seed=311,bokeh=.000758,use_coverage=1,edge=.000217)
    else:
        blackout(s)
        board('Night','sky',.464,-.013,near=49.17,fall=21.19,hot=.655,cold=.061,w=.21,h=.263,spread=.428,speed=.196,seed=74,\
              cloud2=.273,u2=.734,v2=.167,w2=.148,h2=.422,cloud3=.33,u3=.608,v3=.569,w3=.186,h3=.343,bokeh=.000287,use_coverage=1,edge=.00027,amount=[(1511,1.026),(1548,.906),(1562,.884),(1567,.649),(1569,.31),(1570,.239),(1571,.187),(1572,.142),(1574,.0)])
    if not near:
        board('Street • falloff','crossing_lens',.5,.5,amount=1.,front_blur=1.74,road_blur=2.11,window_blur=.93,falloff=.097,
              sweep=[(1511,2.86),(1541,2.11),(1565,1.231),(1571,2.74),(1573,3.713),(1575,7.93)],lamp_return=.664)
    board('Copper  /  反光微粒与层次','chased_alloy',.5,.5,grain_metal=.473 if near else .523,tonal=.351 if near else .547,
        grind=.367 if near else .467,grain_air=.413 if near else .256,amount=1.,
        radial=.0 if near else [(1571,.0),(1572,.00119),(1573,.00323),(1574,.00813),(1575,.0216)])
    finish(frame=1451 if near else 1542)
def close():build(True)
def full():build(False)

def platform(p):
    section('41    ·    检修架、钢梯与围挡')
    a=group('Maintenance   /   脚手架',(.141,-2.437,.0),(0,0,-4.8),p)
    mat('Galvanised tube',.372,.863,.204,.075,37.,grain=.371)
    mat('Plank ends',.148,.181,.474,.191,33.,grain=.816)
    mat('Safety net',.038,.339,.493,.063,21.,grain=.756)
    pipe='Galvanised tube'
    bays=[(0.,2.141),(1.551,3.137),(3.746,3.137)]
    for j,(x,z) in enumerate(bays):
        v=group('Frame %d'%(j+1),(x,0.,0.),p=a)
        r=.014 if G.lo==1434 else .0117
        for y in [-.308,.329]:
            for dx in [0.,.271]:
                rod('Standard',(dx,y,.007),(dx,y,z),r,pipe,14,v)
                box('Foot',(dx,y,.018),(.11,.121,.031),ALLOY,.004,v)
                for t in np.arange(.156,z,.491):
                    cyl('Coupling',(dx,y,t),.018,.071,CASE,12,v,b=.0016)
                    cyl('Wing bolt',(dx,y-.022,t),.007,.021,EDGE,6,v,(90,0,0))
            for t in (np.array([.124,.615,1.202,1.591,2.136,2.595,3.118]) if G.lo==1434 else np.r_[.124,.631,1.179,1.513,2.118,2.621,3.109]):
                if t>z:continue
                rod('Ladder tread',(0,y,t),(.274,y,t),.0117,pipe,12,v)
            for t in ([1.114] if j==0 and G.lo==1434 else [1.056,2.126]):
                if t>z:continue
                for dx in [.0,.271]:rod('Reinforcement',(dx,y,t-.193),(.132,y,t+.058),.0081,pipe,9,v)
        for dx in [0.,.271]:
            for t in [.174,1.241,2.093,2.883]:
                if t>z:continue
                rod('Depth beam',(dx,-.306,t),(dx,.342,t),.018,CASE,12,v)
        if j>0:
            ox=x-bays[j-1][0];h=1.228 if j==1 else 2.217
            for u in [h,h-1.012]:
                if G.lo==1434 and j==1 and u<.5:continue
                for k in range(4):
                    box('Deck plank',(-ox*.5+.166,-.285+.179*k,u),(ox+.236,.171,.068),'Plank ends',.0047,v)
                for k in [0,1]:
                    y=-.32+k*.65
                    box('I beam',(-ox*.5+.14,y,u-.062),(ox+.273,.057,.094),IRON,.007,v)
                    for hh in ([u+.857] if G.lo==1434 else [u+.171,u+.471,u+.857]):
                        rod('Guard rail',(-ox+.272,y,hh),(0,y,hh),.0127,CASE,12,v)
                    for ix in np.arange(-ox+.369,0.,.139):
                        rod('Baluster',(ix,y,u+.211),(ix,y,u+.852),.0061,ALLOY,8,v)
            if j==2:
                rod('Diagonal brace',(-ox+.274,-.387,.131),(.023,-.387,1.987),.0163,LUG,12,v)
                rod('Diagonal brace',(-ox+.292,.379,.212),(.027,.379,1.914),.0146,ALLOY,12,v)
        box('Tread end',(.134,-.333,1.218),(.267,.041,.083),REF,.004,v)
    # Side ladder and a covered pallet with its small wheels.
    for k in range(2):
        rod('Long ladder',(2.616+.36*k,-1.096,.018),(3.193+.36*k,-.089,2.896),.0196,pipe,12,a)
    for i in range(11):
        t=(i+1)/12
        x,y,z=2.616+.577*t,-1.096+1.007*t,.018+2.878*t
        rod('Rung',(x,y,z),(x+.36,y,z),.0138,ALLOY,10,a)
    for x in [.361,1.253,2.384]:
        v=group('Supply cart',(x,-.61,.0),p=a)
        box('Equipment',(0,0,.327),(.467,.573,.427),BLACK,.032,v)
        box('Lid',(0,0,.532),(.483,.591,.041),IRON,.009,v)
        for s in [-1,1]:
            box('Strap',(.156*s,0,.346),(.021,.581,.427),ALLOY,.003,v)
            for t in [-1,1]:
                cyl('Wheel',(s*.189,.206*t,.072),.071,.038,RUBBER,20,v,(0,90,0),.006)
    reel=group('Cable drums',(2.764,-1.102,.36),(0,0,-23),a)
    cyl('Core',(0,0,0),.197,.629,IRON,32,reel,(0,90,0))
    for j in range(9):torus('Reel',(-.276+j*.071,0,0),.213,.038,CABLE,32,reel,(0,90,0))
    for side in [-1,1]:cyl('Timber drum',(.33*side,0,0),.381,.074,'Plank ends',36,reel,(0,90,0),.011)
    area('Scaffold edge', (-1.336,-2.472,2.257),(.337,-2.739,1.336),28.,.098,1.456)
    area('West standard wash',(-.772,-3.637,1.147),(.125,-2.644,1.427),3.71,.049,1.371)
    if G.lo==1434:
        for o in a.children_recursive:
            if o.name.startswith('Baluster') and (o.location.y>.0 or o.parent.location.x>2.):
                o.hide_render=True
    return a
def trench(p):
    section('43    ·    路面断块与排气口')
    # This obstacle is near the lens. It drops below frame on the upward move.
    curb=group('Chipped curb',(-1.851,-8.619,-.129),(0,0,1.27),p)
    mat('Wet cast stone',.176,.441,.294,.541,33.,grain=.971)
    if G.lo!=1434:
        for j,(x,w,h) in enumerate([(-1.57,.921,.376),(-.694,.807,.537),(-.092,.39,.351),(.531,.854,.472),(1.282,.635,.511),(1.831,.456,.392)]):
            box('Concrete erosion',(x,.004,h*.43),(w-.007,.672,h),'Wet cast stone',.018,curb,(.8,2.76*cos(j),.46*j))
            rubble('Spalling',x,0,w-.036,.531,8,.102,curb,170+j,z0=h*.861)
        torus('Tie loop',(-.298,-.198,.444),.083,.012,ALLOY,29,curb,(90,0,0))
        rubble('Gravel',.0,.0,4.714,1.02,86,.119,curb,348)
        box('Sill',(0,0,.071),(3.448,.716,.163),'Wet cast stone',.017,curb)
    grille=group('Subway vent',(-4.233,-3.112,0),p=p)
    box('Rim',(0,.0,.044),(2.07,.734,.121),IRON,.016,grille)
    for j in range(41):
        box('Fin',(-.961+.048*j,0,.103),(.018,.682,.061),ALLOY,.004,grille)
        if j%2:torus('Eye',(-.969+.048*j,0,.141),.061,.007,STEEL,20,grille,(90,0,0),6)
    for j in [0,1]:
        x=-2.861+1.221*j;y=-1.94-.226*j
        box('Hatch',(x,y,.038),(.383,.545,.092),IRON,.021,p)
        cyl('Nipple',(x+.089,y-.164,.13),.041,.123,CASE,16,p,b=.003)
        for t in [-1,1]:box('Clip',(x+.18*t,y+.136,.16),(.052,.051,.166),ALLOY,.006,p)
    for j in range(3 if G.lo!=1434 else 0):
        rubble('Broken granite',-.097+j*.841,-.074,.797,.459,17,.12,curb,786+j,z0=.407)
    return curb,grille
def surfaces(p,near):
    section('42    ·    积水与柏油街面')
    mat('Reflective asphalt',.039,.519,.234,.241,103.,grain=.914) if near else mat('Reflective asphalt',.057,.697,.381,.673,74.,grain=.882)
    mat('Pooled water',.023,.691,.129,.087,11.73,grain=.923) if near else mat('Pooled water',.036,.681,.228,.166,14.,grain=.873)
    mat('Drain edge',.032,.414,.279,.221,23.,grain=.835)
    from city import puddle
    box('Road surface',(0,-7.061,-.176),(72.,54.,.331),'Reflective asphalt',.001,p)
    rng=random.Random(948)
    for j in range(127):
        x=rng.uniform(-22.,10.);y=rng.uniform(-18.416,3.161)
        o=puddle((x,y,-.00937+rng.random()*.0018),rng.uniform(.241,3.581 if near else 2.374),rng.uniform(.141,.872 if near else .733),p,71+j)
        o.data.materials[0]=material('Pooled water')
    if not near:
        from liberty_pools import pools
        pools(p)
        for i in range(23):
            x=rng.uniform(-14.941,3.341);y=rng.uniform(-13.711,-4.391)
            q=puddle((x,y,-.0061+rng.random()*.0017),rng.uniform(.71,1.893),rng.uniform(.141,.727),p,197+i)
            q.data.materials[0]=material('Pooled water')
    for j in range(4):
        v=group('Expansion joint',(-3.3,-5.117+j*4.7,-.009),rot=(0,0,3.14*j+1.),p=p)
        for i in range(23):
            box('Joint',(-20.67+i*1.738,0,0),(1.72,.017,.006),BLACK,0,v)
    rubble('Road chips',-6.799,-1.536,20.1,5.07,185,.047,p,543,z0=.0)
    for j in [-1.,1.]:
        box('Traffic island',(-8.5+15.476*j,6.381,.003),(7.6,3.427,.217),'Wet cast stone' if 'Wet cast stone' in G.m else 'Damp',.035,p)
    # Irregular speculars remain in-camera and can be reshaped in Blender.
    catchlight('Reflected mist',(-9.193,4.031,1.466),(-9.728,-8.691,0.),14.81,.412,.179)
    catchlight('Slit one',(-12.35,4.913,1.671),(-14.6,-9.527,0.),11.38,.184,.573)
    catchlight('Slit two',(-3.716,5.623,1.016),(-5.01,-5.12,0.),3.106,.161,.218)
    area('Backlit street',(-15.612,4.726,1.891),(-12.473,-3.173,0.),147.,3.411,.147)
def cables(p,head,lantern):
    section('44    ·    横跨雕像的缆线、索具')
    qi=lantern.rotation_euler.to_matrix()
    M=head.rotation_euler.to_matrix();h=V(head.location)
    def pt(v):return V(lantern.location)+qi@V(v)
    def face(v):return h+M@V(v)
    a=group('Crossed cables',p=p)
    if G.lo==1511:
        wire=emit('Shoulder wire',.233,.081,.214,.631)
        if hasattr(wire.cycles,'emission_sampling'):wire.cycles.emission_sampling='NONE'
        power(wire,(1563,.47),(1567,.291),(1571,.317),(1574,.0))
        # The four hanging leads terminate in a small metal cleat turned
        # back under the temple. Its axle is fixed to the head.
        from liberty_inlay import enamel
        grip=group('Terminal • 颞侧卡扣',(-1.302,-.899,.251),(9,17,-19),head,sz=.087)
        finish=enamel('Cleat • hammered',.441)
        silver=enamel('Cleat • glint',2.74)
        box('Copper backplate',(.047,.057,.039),(.176,.209,.346),COLD,.038,grip,(8,-18,-13))
        for j in range(3):
            stud=(-.034,-.048,-.066+.041*j)
            ball('Raised stud',stud,(.033,.029,.037),finish if j!=1 else silver,14,grip)
        torus('Sling',(-.054,-.037,-.018),.071,.009,COPPER,28,grip,(91,17,-9))
        for j in range(5):
            a0=j*.507
            ball('Drops',(-.071+.032*cos(a0),-.059,.027+.047*sin(a0)),.0074+.0041*(j%2),silver,8,grip)
    if G.lo==1434:
        stud=group('Terminal • 镀镍卡扣',(-1.258,-1.187,.489),(14,-19,11),head,sz=.084)
        old=emit('Wet lead • glint',.369,.117,.227,.751)
        if hasattr(old.cycles,'emission_sampling'):old.cycles.emission_sampling='NONE'
        box('Socket',(.0,.017,.024),(.13,.121,.231),COLD,.024,stud)
        for j in range(9):
            p0=(-.066+.013*cos(1.776*j),-.044+.037*sin(j),-.071+j*.018)
            ball('Stud • rain',p0,(.007,.013+.014*(j%3),.011),DULL if j%4==2 else 'Wet lead • glint',8,stud)
        torus('Coupling',(-.037,-.071,.016),.041,.0071,COPPER,32,stud,(82,11,-14))
    for j in range(0 if G.lo==1434 else 4):
        b=pt((-.097,-.071,-3.216-.299*j))
        d=face((-1.324-.041*j,-.917,.267+.091*j))
        dip=1.283+.068*j
        cord('Arc over shoulder',b,d,dip,.0065+.0013*(j%2),CABLE if j in (0,2) else 'Shoulder wire',a,off=-1.886-.103*j,N=78)
    for j in range(0 if G.lo==1434 else 4):
        q=face((-2.124-.038*j,-.961+.076*j,1.057+.183*j))
        x,y,z=q
        d=(x-.317+.186*j,y-.471+.081*j,-.019+.011*j)
        cord('Vertical drop',q,d,.493+.357*j,.0047 if j%3 else .006,BLACK,a,off=.149*(j-3),N=51)
    for j in range(0 if G.lo==1434 else 1):
        u=(-2.583+j*.147,-1.524-.131*j,4.638+.35*j)
        w=(-2.457+j*.131,-1.83-.188*j,.074+.013*j)
        cord('Free line',u,w,.681+.29*j,.0071,CABLE,a,off=.134*j,N=56)
    if G.lo==1511:
        cord('Slack to the shoulder',pt((.017,-.077,-4.997)),(-3.586,-1.171,1.608),.567,.009,CABLE,a,off=-.963,N=59)
    return a
def fence(p):
    section('45    ·    街灯、围栏与计时器')
    a=group('Chain link',(-3.634,1.714,0),p=p)
    if G.lo==1434:a.location.z+=.123;a.location.x+=.11;a.scale.x=1.039
    else:a.location.z-=1.207
    for x in [-2.689,.068,2.814]:
        cyl('Fence post',(x,0,.979),.028,1.976,CASE,14,a)
        ball('Post cap',(x,0,1.976),.043,ALLOY,12,a)
    for z in [.116,1.871]:rod('Strut',(-2.681,0,z),(2.814,0,z),.0071,LUG,12,a)
    for side in [-1,1]:
        for j in range(-38,59):
            x=j*.104
            x0=max(-2.672,x-1.034);x1=min(2.794,x+1.034)
            if x1<=x0:continue
            rod('Mesh strand',(x0,0,.994+side*(x0-x)*.849),(x1,0,.994+side*(x1-x)*.849),.00216,CABLE,6,a)
    meter=kiosk((-5.441,-1.791,.0),p)
    if G.lo==1511:
        meter.location.x-=1.401
        meter.location.y-=.937
    if G.lo==1434:meter.location.x+=.261;meter.location.y-=.201
    meter.scale=(1.029 if G.lo==1434 else 1.49,.97,.56 if G.lo==1434 else .866)
    if G.lo==1511:meter.location.z-=.087
    cyl('Meter mast',(-5.031 if G.lo!=1511 else -5.832,-1.763,.481),.019,.986,BLACK,16,p)
    ball('Meter head',(-5.031 if G.lo!=1511 else -5.832,-1.763,1.017),(.079,.083,.11),LUG,16,p)
    spot('Machine wash',(-6.263,-2.83,.599),(-5.213 if G.lo!=1511 else -6.471,-1.694,.9),9.,26.,.08,.43)
    return meter

def sculpture_link(root,head,sleeve,lantern,lights):
    """Shape rim light like flags on a photo stage. The operator can change
    the receivers in Blender's Light Linking panel or remove a link entirely."""
    def link(name,nodes,units):
        members=bpy.data.collections.new(name)
        for n in nodes:
            for q in [n]+list(n.children_recursive):
                if q.type in ['MESH','CURVE','FONT']:members.objects.link(q)
        for l in units:l.light_linking.receiver_collection=members
    link('Light link • portrait',[head],lights[0:9])
    link('Light link • hand and drapery',[sleeve,lantern],lights[9:])
    pin=area('Needle • rain',(-3.891,.694,3.929),(-4.044,-.814,2.616),61.,.121,.077)
    pin2=area('Rim needle',(-1.772,.326,2.386),(-2.196,-.551,1.119),102.,.074,.32)
    link('Light link • water',[sleeve],[pin,pin2])
    mask=[o for o in G.lights.objects if o.name.startswith(('Scaffold edge','West standard wash'))]
    scaffold_nodes=[o for o in G.scene.objects if o.name.startswith('Maintenance   /')]
    if scaffold_nodes:link('Light link • scaffold',scaffold_nodes,mask)
    for o in mask:o.data.energy*=6.147
    a=spot('Sticker specular',(.128,-4.237,2.862),(.047,-1.371,1.596),18.,13.,.133,.613)
    b=area('Watch light',(-4.381,-2.127,2.471),(-1.174,-1.641,2.671),14.,.127,.919)
    link('Light link • print',[head],[a,b])
    # Shape the forehead reflection and the oblique edge of the raised right arm.
    # The small eye light has its own reflector and only illuminates the head.
    def at(x,z,y=None):
        return head.location+head.rotation_euler.to_matrix() @ V((x*head.scale.x,(-front(x,z) if y is None else y)*head.scale.y,z*head.scale.z))
    fore=spot('Head • forehead wash',(-2.388,-4.617,4.881),at(.147,.897),103.,19.31,.211,.53)
    eye=spot('Head • eye',(-1.317,-3.991,2.284),at(.641,.253,-1.214),32.,11.31,.177,.611)
    chin=spot('Head • chin',(-2.741,-1.971,.131),at(.081,-1.841),137.,24.7,.133,.491)
    curl=area('Head • hair quarter',(-3.141,-1.961,4.217),at(.14,1.666,-1.574),94.,.271,.471)
    edge=area('Head • contour',(-3.431,-.247,4.611),at(-.747,1.061,-1.407),1193.,.141,.317)
    front0=spot('Head • nose strip',(-3.711,-2.419,2.391),at(.0,-.167),137.,16.71,.104,.461)
    link('Light link • portrait contour',[head],[fore,eye,chin,curl,edge,front0])
    fold=area('Bronze edge',(-3.191,.041,3.396),(-3.716,-.691,2.546),56.,.061,.117)
    crease=area('Sleeve • windward',(-5.817,-1.974,1.173),(-3.991,-1.441,.616),196.,.093,.827)
    flash=area('Sleeve • silver',(-2.417,-.237,1.573),(-1.744,-.541,1.14),17.,.128,.064)
    cloth=next(o for o in sleeve.children if 'drapery edge' in o.name)
    link('Light link • rain glints',[sleeve],[fold,flash])
    broad=area('Rain bounce on folds',(-5.146,-2.416,.913),(-3.857,-1.766,.711),51.,.671,.817)
    brim=area('Thread of light',(-2.441,-.641,2.73),(-3.174,-1.491,2.34),151.,.137,.071)
    link('Light link • folds',[cloth],[crease,broad,brim])
    # The far eye is in shadow from the bridge. A small bounce is restricted to ceramic.
    pupils=[o for o in head.children if o.name.startswith('Gaze ')]
    eye2=area('Eye reflector',(-1.316,-3.591,1.736),at(.133,.247,-1.316),11.4,.591,.43)
    link('Light link • eyes',pupils,[eye2])
def vapor_system(p,near):
    # The street-level air is solved in world coordinates, including a pre-roll before the cut.
    sx=1434 if near else 1511
    if near:
        fx('Street mist 41','steam_settings',density=1.281,detail=.631,advect=.981,light=.797,dissipation=1.193,
           amount=[(1434,.043),(1439,.237),(1445,.337),(1450,.556),(1459,.639)])
        jets=[(-6.787,-1.473,.414,.846,1.572),(-6.171,-1.363,.297,.91,1.221),
            (-5.667,-1.351,.147,.46,.521),(-4.789,-2.783,.11,.439,.367),(-4.153,-2.123,.177,.413,.613),
            (-3.613,-2.068,.178,.644,1.143),(-2.921,-1.861,.211,.637,1.26),(-2.415,-2.372,.267,.753,1.471),
            (-1.993,-1.682,.183,.461,.784),(-1.682,-1.114,.174,.666,1.112),(-1.177,-1.619,.187,.89,1.013),
            (-3.7,-2.881,.151,.327,.581),(-4.911,-3.149,.113,.312,.771),(.417,-2.794,.088,.416,.281),
            (-1.047,-2.681,.181,.817,1.417),(-1.697,-2.73,.189,.73,1.317),(-2.461,-3.111,.174,.797,.949),
            (-5.861,-2.179,.212,.706,1.116),(-2.686,-2.271,.177,.823,.873)]
    else:
        # Three flows: brief puffs on the left, a continuous backlit bank
        # rising behind the clock and a low, more opaque burst at the meter.
        fx('Street mist 45','steam_settings',density=2.794,detail=.441,advect=.389,light=[(1511,.739),(1541,.749),(1564,.664),(1568,.378),(1570,.514),(1571,.581),(1573,.321),(1575,.106)],dissipation=.913,street_backlight=1.,curb_drag=.867,street_settle=.507,
             amount=[(1511,.89),(1536,.973),(1553,.942),(1565,.811),(1568,.411),(1569,.378),(1571,.504),(1573,.097),(1575,.0)])
        jets=[(-20.19,-2.33,.417,.643,.894),(-18.113,-2.747,.719,.633,1.37),(-17.683,-3.571,.536,.863,1.611),
            (-15.76,-1.714,.224,.416,.783),(-15.274,-6.831,.273,.683,1.282),(-14.639,-8.641,.297,.687,1.427),
            (-13.711,-8.493,.267,.807,1.471),(-13.481,-3.607,.43,.77,.911),(-12.636,-2.317,.473,1.371,1.416),
            (-12.107,-2.742,.717,.839,1.474),(-11.503,-1.976,.621,1.161,1.53),(-11.041,-1.342,.581,.834,1.249),
            (-10.421,-2.936,.593,.97,1.513),(-9.773,-2.49,.541,1.141,1.379),(-9.061,-1.927,.399,1.361,.987),
            (-8.714,-1.193,.219,.643,.49),(-7.617,-8.131,.287,.536,.987),(-7.463,-8.361,.446,.703,1.481),
            (-7.126,-8.78,.524,.771,1.854),(-6.819,-8.537,.368,.583,1.133),(-6.324,-8.631,.291,.417,1.047),
            (-5.747,-8.461,.224,.447,1.744),(-5.917,-1.761,.414,.711,.923),(-4.37,-2.364,.156,.619,.391),
            (-3.124,-1.963,.197,.437,.503),(-2.113,-1.491,.169,.507,.376),(-1.725,-1.483,.154,.551,.459),
            (-.76,-2.721,.113,.327,.294),(-14.383,-7.31,.263,.39,.917),(-10.913,-8.447,.256,.647,1.664),
            (-10.411,-8.562,.213,.554,1.391),(-6.916,-8.412,.294,.626,1.536)]
    for i,(x,y,r,v,t) in enumerate(jets):
        base=.31+.31*sin(i*2.657)
        if near:vals=[(sx,t),(sx+9,t*(.873+.43*cos(1.61*i))),(sx+18,t*(1.+.51*sin(1.42*i))),(sx+25,t*.761)]
        elif 7<=i<=14:vals=[(sx,t*.84),(sx+17,t*(.756+.56*base)),(sx+34,t*(1.217-.44*base)),(sx+51,t*.977),(sx+64,t*.713)]
        elif 16<=i<=20:vals=[(sx,t*1.213),(sx+23,t),(sx+39,t*.817),(sx+53,t*1.136),(sx+64,t*.553)]
        else:vals=[(sx,t),(sx+17,t*(.33+base)),(sx+35,t*(1.217-base)),(sx+51,t*(.421+base)),(sx+64,t*.73)]
        lift=0. if near else (.224 if 8<=i<=14 else .164 if i in (1,2,22) else .059)
        chaos=.473 if i in (16,17,18,19,20,21,31) else .569 if 7<=i<=14 else .681
        fx('Steam  %02d'%i,'steam',(x,y,.049+.027*(i%3)+lift),p,radius=r,vx=(.31 if near else .147)+.545*base,vy=.237*sin(i*3.29),
              vz=v*(.381 if near else .611),chaos=1.067 if near else chaos,amount=vals)
    if near:
        fx('Crossing gust','vapor',(-2.354,-2.814,.134),w=1.911,h=.52,amount=[(1434,.024),(1443,.104),(1459,.226)],spread=.497,seed=616,speed=.42,white=.671)
        fx('Haze near ground','vapor',(-5.862,-.79,.418),w=3.11,h=1.25,spread=.276,amount=.261,seed=169,speed=.39,white=.906)
    else:
        fx('West bank • steam under the light','vapor',(-12.011,-2.743,.901),w=2.616,h=.86,amount=[(1511,.091),(1542,.149),(1567,.11),(1572,.0)],white=.639,spread=.393,seed=1316,speed=.759)
        fx('Dust over curb','vapor',(-2.056,-2.717,.171),w=4.401,h=.693,amount=[(1511,.317),(1537,.367),(1563,.176),(1573,.0)],white=.594,spread=.437,seed=6317,speed=.516)
        fx('Cloud between lens and curb','vapor',(1.634,-16.716,.109),w=2.731,h=1.387,spread=.473,white=.509,amount=[(1511,.303),(1541,.579),(1563,.474),(1568,.102),(1571,.197),(1573,.017)],seed=168,speed=.527)
        for i in range(7):
            fx('Steam at far right','vapor',(4.337+.816*i,-3.817-.21*i,.291),w=1.314,h=.731,spread=.613,
                amount=[(1511,.017),(1537,.061),(1563,.307),(1574,.0)],white=.39,seed=42+i,speed=.39)

def window(n,pos,w,t,mode,ink=1,p=None,duration=4,peak=.776,out=None,**kw):
    seq=[(t,0.),(t+duration,peak)]
    if out:seq.extend([(out,peak),(out+3,0.)])
    return fx(n,'survey',pos,p,width=w,mode=mode,ink=ink,amount=seq,**kw)
def connect(n,a,b,t,duration=6,out=None,tint=2,arrow=1,pip=0):
    seq=[(t,0.),(t+3,.921)]
    if out:seq.extend([(out,.927),(out+3,0.)])
    r=fx(n,'route',(.0,.0,.0),a,b_x=.0,b_y=.0,b_z=.0,travel=[(t,.0),(t+duration,1.)],pip=pip,
          ink=tint,arrow=arrow,amount=seq,gain=1.187)
    r['link_to']=b
    return r
def close_locator(scaffold,meter,grille):
    # A set of linked surveying reticles. The knuckle swings through
    # the scene on its own keys, independently of both ends of the trace.
    a=window('Meter node',(-4.737,-3.322,.61),.026,1438,14,0,duration=2,peak=1.,cue=1438,weight=.956)
    loc(a,(1439,(-4.737,-3.322,.61)),(1445,(-4.723,-3.37,.594)),(1459,(-4.697,-3.545,.535)))
    b=window('Intake',(-3.198,-2.852,.837),.013,1436,15,1,peak=.926,duration=2,cue=1438,
             extend=[(1437,.0),(1439,.0),(1442,.094),(1446,.094),(1447,.329),(1448,.997),(1449,1.)],
             reach=[(1437,.0),(1439,.391),(1442,.763),(1444,.943),(1446,.949),(1452,1.),(1459,1.)])
    loc(b,(1438,(-3.198,-2.852,.837)),(1445,(-3.378,-2.872,.587)),(1451,(-3.573,-2.913,.344)),(1459,(-3.837,-3.011,.029)))
    pin=window('Call point',(-4.313,-3.525,.675),.011,1436,16,2,peak=.913,cue=1438)
    loc(pin,(1438,(-4.313,-3.525,.675)),(1445,(-4.241,-3.571,.594)),(1451,(-4.217,-3.634,.641)),(1459,(-4.309,-3.732,.599)))
    c=window('Liberty',(.126,-.314,2.154),.038,1436,6,1,scaffold,duration=1,peak=.89,cue=1437,label='LIBERTY\nSTATUE.',aux='STRCT\nLIBR_')
    window('Cable detail',(-3.669,-2.431,1.993),.012,1442,8,1)
    window('Lift position',(.107,-.291,.378),.02,1443,9,1,scaffold,label='',font_px=9.1)
    window('Survey marks',(1.632,-.351,1.972),.113,1443,7,0,scaffold,duration=2,cue=1444,label='LO',aux='LOCL.\nSTRS.33/')
    window('Footing',(1.603,-.34,1.079),.032,1450,0,2,scaffold,flash=[(1452,.0),(1458,.282),(1459,.237)])
    window('Equipment',(1.863,-.414,.875),.019,1451,1,2,scaffold,triangle=1)
    window('Post',(.131,-.329,.399),.0081,1453,4,1,scaffold)
    window('Trace stop',(-2.989,-3.094,.809),.014,1440,17,0,peak=.881,duration=1,cue=1441)
def detail_lights(head,sleeve,near):
    for j,(n,units) in enumerate([('Head',[head]),('Cuff',[sleeve])]):
        m=bpy.data.collections.new('Light link • '+n)
        for root in units:
            for ob in root.children_recursive:
                if ob.type in ('MESH','CURVE'):m.objects.link(ob)
        if j==0:
            lights=[area('Highlight the lip',(-2.344,-1.881,.137),(-.881,-1.331,.63),7.11,.171,.307),
                area('Key sliver',(-3.151,-1.614,2.957),(-1.217,-1.131,2.483),21.,.143,.78),
                area('Upper rim',(-2.826,-.376,4.463),(-1.384,-.877,3.581),188.,.336,.431),
                spot('Lip light',(-2.681,-4.326,.481),(-.771,-1.107,.868),34.,12.,.163,.46),
                area('Hairline',(-2.151,.751,3.96),(-1.73,-1.37,3.29),511,.067,.287)]
            if near:power(lights[2],(1434,57.),(1446,106.),(1459,192.))
        else:
            lights=[area('Wet crease',(-3.247,.159,3.541),(-3.341,-.73,2.411),164.,.117,.058),
                area('Dew glints',(-2.971,.518,1.917),(-3.264,-.627,1.828),168.,.117,.051),
                area('Top of fabric',(-4.215,.417,4.123),(-3.675,-.612,2.971),95.,.036,.124)]
        for light in lights:light.light_linking.receiver_collection=m

def blackout(scene):
    # A lighting cue instead of an editorial dissolve. The LED display and office windows remain on.
    for j,o in enumerate(G.lights.objects):
        if o.type!='LIGHT' or o.name=='Signal glow':continue
        w=o.data.energy
        if o.name.startswith(('Hood glimmer','Basket','Grille','Lantern •','Flutes •','Upper grip','Fine edge at palm','Ferrule •','Cap glint','Rim of hood','Stem •')):
            vals=[(1561,1.),(1565,.804),(1567,.597),(1569,.457),(1571,.284),(1572,.147),(1573,.014),(1574,.0001)]
        elif o.name.startswith(('Upper arm contour','Basket silver','Shoulder light','Arm edge east','Sleeve at wrist',
                              'Sleeve contour','Cuff uplight','Thumb return','Stem •','Fingertip edge','Head • contour',
                              'Ray •','Hood glimmer','Basket floor','Crest • parting','Crown side light','Lantern •')):
            vals=[(1563,1.),(1566,.831),(1568,.661),(1570,.847),(1571,.921),(1572,.677),(1573,.104),(1574,.007),(1575,.0)]
        elif o.name.startswith(('Face rake','Head • nose','Lid','Cheek','Rake the mouth','Head • chin','Head • forehead','On the brow','Eye reflector','Head • eye','High silver','Bronze at eye')):
            vals=[(1554,1.),(1561,.751),(1566,.397),(1568,.173),(1570,.483),(1571,.455),(1572,.309),(1573,.033),(1574,.00019)]
        elif o.name.startswith(('Crossing','Wet bin','A-frame','Pave','Backlit','Side of clock','Display','Bicycle')):
            vals=[(1562,1.),(1567,.304),(1568,.127),(1570,.351),(1571,.28),(1572,.198),(1573,.0143),(1575,.00031)]
        else:vals=[(1562+j%4,1.),(1566+j%2,.41),(1568,.201),(1571,.257),(1572,.166),(1573,.016),(1574,.00053)]
        power(o,*[(f,w*k) for f,k in vals])
    for n,m in G.m.items():
        if n.startswith('Reflection') or n in ['White','Dull','Side burn','Weak type','Line silver','Moonlit wire','Dark loop']:
            w=bsdf(m).inputs['Emission Strength'].default_value
            if n=='Line silver':power(m,(1564,w),(1569,.263*w),(1572,.084*w),(1575,.00017*w))
            elif n=='Side burn':power(m,(1564,w),(1569,.783*w),(1572,.567*w),(1575,.126*w))
            else:power(m,(1564,w),(1569,.39*w),(1572,.081*w),(1575,.007*w))
    power(material('Walk signal'),(1564,12.1),(1571,8.46),(1574,6.84),(1575,3.61))
    key(G.world,'default_value',[(1564,.0021),(1572,.000039),(1575,.000001)])
    custom(scene,'exposure',(1559,-.196),(1566,-.217),(1568,-.397),(1570,-.303),(1571,-.246),(1572,-.333),(1573,-.799),(1574,-1.093),(1575,-1.169))
    custom(scene,'glare',(1562,.823),(1568,.706),(1571,.911),(1575,.372))

def panorama(scaffold,lantern,props):
    tower,display,left,right,walk,junction,pole=props
    # Typography in world space, on the same optical plane as the display mast.
    f=fx('Danae Gosset','credit',(-14.413,0.,7.514),name_a='DANAE',name_b='GOSSET',
        font_h=[(1512,.0191),(1535,.0189),(1563,.01794),(1574,.01661),(1575,.01587)],
        aspect=.591,tracking=.126,gap_gain=1.34,glitch=[(1512,1.117),(1517,.596),(1520,.07),(1521,.323),(1524,.0),
            (1571,.0),(1574,.127),(1575,.197)],amount=[(1512,.0),(1515,.779),(1523,.896),(1573,.861),(1575,.711)])
    line=window('Credit underline',(-13.711,-.034,7.024),.061,1523,11,2,peak=.94,out=1572)
    pivot=window('Joint',(-12.381,-.03,7.027),.004,1525,8,2,out=1573)
    anchor=window('Lantern node',(-1.276,-.283,.011),.005,1540,8,2,lantern,out=1573)
    point0=window('Pull ring',(.0,.0,-4.991),.0368,1520,5,1,lantern,peak=.863,out=1570)
    building=window('Meter tracking',(-6.997,-1.869,.966),.034,1516,0,2,label='BUILDING.0X',triangle=1,out=1571,track=0,font_px=9.3)
    window('Meter tracking high',(-6.826,-1.791,1.918),.029,1527,0,2,out=1573)
    screen=window('Display',(-.637,-.19,1.512),.004,1534,8,2,display,out=1573)
    connect('Credit • screen',pivot,screen,1533,8,1573,arrow=0)
    connect('Credit • torch',pivot,anchor,1540,9,1573,arrow=0)
    connect('Display • meter',screen,building,1536,8,1572,arrow=0)
    # The three traffic lights are anchored separately. In particular the west signal has a large parallax.
    west=window('TRFF.LGHS_02',(-.161,-.117,-.048),.0581,1515,3,1,left,label='TRFF.LGHS_02',duration=7,out=1572,font_px=14.1,gap=22)
    window('TRFF.LGHS_01',(.133,-.17,-.023),.0253,1519,3,2,right,label='TRFF.LGHS_01',triangle=1,
         duration=6,out=1572,font_px=9.26,flash=[(1522,.0),(1532,.261),(1558,.0)])
    window('TRFF.LGHS_03',(-.073,-.123,.0),.022,1524,3,1,walk,label='TRFF.LGHS_03',out=1572,font_px=9.7,gap=13)
    window('Walk overlay',(-.169,-.138,-.13),.003,1531,8,0,walk,out=1572)
    sign=window('Road sign',(.0,.0,3.023),.0261,1519,4,1,junction,peak=.786,label='ROAD SIGN.0X',out=1572,font_px=9.)
    connect('Walking path',west,sign,1522,12,1573,arrow=1,tint=2)
    window('Bollard',(.0,.0,2.442),.02,1518,0,2,pole,out=1573,track=1)
    # Bottom right structure and scaffolding
    window('Deck mark',(.21,-.31,1.639),.027,1517,1,1,scaffold,track=1,out=1573,flash=[(1519,.19),(1526,.0)])
    window('Structural centres',(1.289,-.31,1.459),.033,1525,2,1,scaffold,peak=.571,out=1573)
    window('Tower foot',(1.289,-.35,1.459),.034,1516,0,2,scaffold,out=1573)
    window('Level ladder',(.079,-.37,1.116),.039,1529,7,0,scaffold,out=1571)
    window('Upper triangle',(1.329,-.33,2.862),.004,1526,12,1,scaffold,out=1571)
    window('Lower triangle',(3.784,-.421,2.777),.005,1517,12,2,scaffold,out=1571)
    window('Registration',(3.267,-.318,1.527),.032,1515,0,2,scaffold,out=1571,label='STRUCT STR.XX',font_px=9.86)
    window('Truss point',(3.943,-.35,1.681),.026,1526,1,2,scaffold,out=1571,
          flash=[(1524,.0),(1534,.512),(1539,.0)])
    # Contact noise and exposure roll across the glass.
    # Front and wake are independent F-curves in the local space of each
    # appliance, so the streaks stay in register as the camera pulls back.
    fx('Display interference','glass_wake',(0.,-.261,.0),display,seed=93,west=0,width=1.,height=1.,
        front=[(1514,-1.23),(1518,-.647),(1523,.167),(1528,1.164),(1534,2.071),(1541,3.62),(1547,4.993),(1551,5.919)],
        wake=[(1514,-1.67),(1525,-2.137),(1531,-2.031),(1537,-1.174),(1542,-.53),(1546,1.226),(1551,3.681)],
        travel=.066,scale_noise=1.,stand_hold=.91,refraction=.713,chrome=.741,splash=.647,streak=.751,
        amount=[(1514,.0),(1516,.394),(1519,.787),(1523,1.),(1533,1.),(1541,.932),(1546,.735),(1551,.0)])
    fx('Glass at crossing','glass_wake',(.0,-.17,.0),left,seed=879,west=1,width=1.,height=1.,
        front=[(1514,-.146),(1519,.119),(1526,.319),(1530,.639),(1536,1.093),(1543,1.431),(1556,1.833),(1563,2.073)],
        wake=[(1514,-.617),(1524,-.514),(1530,-.349),(1535,.197),(1539,.471),(1551,.826),(1564,1.443)],
        travel=.04,scale_noise=1.,refraction=.689,chrome=.916,splash=.843,streak=.711,prism=.746,
        amount=[(1514,.0),(1518,.753),(1521,.964),(1527,1.),(1537,.926),(1542,.899),(1551,.648),(1565,.0)])
    fx('Screen bloom','halation',(0,-.241,1.023),display,width=.024,amount=[(1511,.193),(1541,.237),(1563,.298),(1571,.47),(1575,.441)])
    fx('West bloom','halation',(0,-.219,0.),left,width=.022,amount=.193)
    fx('Lens flare','halation',(0,-.248,-.307),right,width=.012,amount=.184)
    from liberty_cues import build as registration
    registration()

def wide_lighting(head,sleeve,lantern,diadem,rays,street,props,scaffold):
    section('56    ·    全景分区布光与积水')
    tower,display,left,right,walk,junction,pole=props
    def receivers(n,objects):
        c=bpy.data.collections.new('Wide • '+n)
        for ob in objects:
            for q in [ob]+list(ob.children_recursive):
                if q.type in ('MESH','CURVE','FONT') and q.name not in c.objects:c.objects.link(q)
        return c
    def linked(l,c):
        l.light_linking.receiver_collection=c
        return l
    # Separate the metal star from the lit bays. Keep the brightest strips
    # on the knuckles and the narrow brass rim of the lamp.
    rays0=receivers('Rays',rays)
    cr=receivers('Aureole',[diadem])
    torch0=receivers('Lamp basket',[lantern])
    arm0=receivers('Left sleeve',[sleeve])
    portrait0=receivers('Mask',[ob for ob in head.children if ob not in [diadem]+rays])
    for o in G.lights.objects:
        if o.type!='LIGHT':continue
        if o.name.startswith(('Head •','Rain rim','Storm light','Face rake','Cheek','High silver','Ground reflection','Eastern rim',
            'Reflection on print','Temple light','Upper rim','Hairline','Watch light','Highlight the lip','Key sliver','Lip light','Sticker specular')):
            o.light_linking.receiver_collection=portrait0
            o.data.energy*=.683
            if o.name.startswith(('Watch light','Face rake','Cheek','High silver','Head • forehead','Head • eye','Ground reflection')):o.data.energy*=.473
            if o.name.startswith(('Head • nose','Head • contour','Hairline','Rain rim','Head • hair')):o.data.energy*=.419
            if o.name.startswith('Head • eye'):o.data.energy*=.114
            if o.name.startswith('Head • chin'):o.data.energy*=.587
        if o.name.startswith(('Arm bounce','Nail light','Palm glint')):o.data.energy*=.41
        if o.name.startswith(('Upper arm contour','Arm edge east','Shoulder light')):o.data.energy*=.61
        if o.name.startswith('Eye reflector'):o.data.energy*=.073
        if o.name.startswith(('Scaffold edge','West standard wash')):o.data.energy*=.14
        if o.name.startswith(('Sleeve •','Bronze edge','Thread of light','Rain bounce on folds')):o.data.energy*=.613
        if o.name.startswith(('Pave sheen','Pave split','Pave kicker','Backlit street')):
            o.data.energy*=.249
            o.visible_glossy=False
    linked(area('Crown side light',(-5.911,2.117,8.713),(-.437,-.374,5.211),561.,.964,1.411),cr)
    linked(area('Crown inner arch',(-3.246,-2.513,4.994),(-.947,-1.741,4.891),36.,.107,1.16),cr)
    linked(area('Ray • high silver',(-3.194,2.673,9.724),(-.163,-.311,5.447),831.,1.341,.074),rays0)
    linked(area('Ray • rake',(-3.817,-3.477,7.916),(-.617,-.417,4.491),66.,.46,.14),rays0)
    linked(area('End ray • steel edge',(-1.969,4.63,1.03),(-1.803,3.108,3.607),512.,1.17,2.11),receivers('Trailing star',[rays[0]]))
    linked(area('Ray • edge',(-5.417,1.196,5.611),(-3.179,-.197,5.213),17.,.088,.617),receivers('Edge on left',[rays[1],rays[2]]))
    linked(area('Ray • joint',(-1.608,-2.916,8.116),(.744,-3.399,6.312),77.,.481,2.357),receivers('Central point',[rays[5]]))
    linked(area('East lip', (2.479,-1.025,7.409),(2.998,-2.905,5.13),141.,2.83,.17),receivers('Last prong',[rays[6]]))
    linked(area('Flute on the central spoke',(-3.494,-.568,7.928),(-1.358,-2.452,6.984),29.,.117,2.016),receivers('Centre flute',[rays[4]]))
    linked(area('Jaw • silver line',(-2.467,-2.347,1.066),(-.714,-1.431,1.147),21.,.117,.641),portrait0)
    linked(area('Face • soft lift',(-2.741,-4.416,2.96),(-1.013,-1.561,2.47),7.,.389,.794),portrait0)
    linked(area('Sleeve at wrist',(-3.611,-.447,6.677),(-5.417,-1.173,5.166),319.,.134,1.681),arm0)
    linked(area('Sleeve contour',(-6.917,-.747,1.089),(-5.236,-.781,3.731),57.,.171,1.328),arm0)
    linked(area('Cuff uplight',(-5.496,-1.036,.866),(-5.414,-.411,3.719),33.,.217,.911),arm0)
    linked(area('Basket west',(-9.073,-2.137,7.274),(-8.197,-1.616,8.793),71.,.09,.216),torch0)
    linked(area('Basket floor',(-8.891,-1.547,6.474),(-7.231,-1.526,7.337),48.,.418,.261),torch0)
    linked(area('Basket rim',(-5.016,-2.114,8.487),(-6.831,-1.39,8.217),114.,.133,.446),torch0)
    tube=receivers('Stem',[o for o in lantern.children if o.name.startswith(('Rib ','Pedestal ring','Fluted pedestal','Flute bead','Lower eyelet'))])
    linked(area('Stem • fine vertical strip',(-7.507,-3.937,4.997),(-6.518,-1.846,5.041),26.,.038,2.174),tube)
    linked(area('Stem • east strip',(-5.519,-2.583,4.472),(-6.624,-2.011,4.461),11.,.031,1.892),tube)
    linked(area('Upper grip • ring',(-8.613,-2.81,5.614),(-7.278,-1.776,6.07),19.,.21,1.039),torch0)
    linked(area('Basket • thin rim',(-8.116,-1.68,7.264),(-7.894,-1.74,7.998),3.1,.213,.044),torch0)
    linked(area('Lower wrist return',(-6.931,-1.476,5.173),(-6.263,-1.49,5.896),9.,.146,.741),arm0)
    linked(area('Bronze • rim light',(-3.991,-1.147,3.284),(-1.441,-1.217,3.087),53.1,.179,.463),portrait0)
    linked(area('Bronze • left eye',(-2.132,-2.313,1.987),(-1.618,-.772,1.967),1.68,.047,.259),portrait0)
    linked(area('Dome • silver',(-4.833,-1.261,5.872),(-1.681,-1.3,5.127),136.,1.157,.101),cr)
    linked(area('Temple • arch',(-3.872,.312,4.561),(-2.16,-.477,4.626),53.,.181,.974),cr)
    linked(area('Cheek • reflected street',(-1.713,-3.441,.886),(-1.083,-1.531,1.762),2.9,.312,.786),portrait0)
    lattice=next(o for o in lantern.children_recursive if o.name.startswith('Lantern grille'))
    railing=receivers('Hand wrought grille',[lattice])
    linked(area('Grille left',(-9.239,-3.047,8.411),(-8.117,-2.416,8.223),41.,.037,.417),railing)
    linked(area('Grille right',(-5.937,-2.812,9.197),(-6.171,-2.561,8.971),22.,.061,.214),railing)
    from liberty_inlay import cast
    cast(head,sleeve,lantern,linked,receivers)
    # Vertical highlights under the fence, ripples in puddles, cracks along the expansion joint.
    for i in range(6):
        x=-19.571+i*.827
        rod('Banner stay',(x,.416,.071),(x+.267,.353,1.417),.019,CASE,8,street)
    for j in range(5):
        x=-22.211+j*1.113
        rod('Street brace',(x,-4.191,.041),(x+.247,-4.21,.496),.021,ALLOY,11,street)
        rod('Street brace',(x+.499,-4.211,.041),(x+.249,-4.21,.496),.018,LUG,11,street)
    rod('Street brace',(-22.331,-4.21,.477),(-17.37,-4.213,.481),.048,CASE,11,street)
    # Small aperture stops behind the lit spray; give the street a broken reflection.
    area('Crossing spill',(-18.367,-1.217,.624),(-19.316,-7.351,-.033),267.,1.231,.134)
    area('Under the west signal',(-20.476,.733,1.217),(-18.341,-5.734,.021),116.,.481,.116)
    area('Mixer box',(-10.029,-3.637,1.246),(-9.836,-4.617,.113),47.,.152,.071)
    for j,(x,y,z,w,h,power0) in enumerate([(-17.141,-5.447,.937,1.313,.071,29.),(-11.337,-5.413,1.541,.796,.116,19.),
                   (-7.369,-4.173,1.347,1.293,.183,37.),(-5.641,-5.619,.931,.833,.277,28.)]):
        l=area('Shimmer %02d'%j,(x,y,z),(x+.376,y-4.47,.017),power0,w,h)
        l.visible_glossy=False
    area('Curb left',(-18.491,-6.136,.551),(-16.234,-10.217,.037),72.,.937,.157)
    area('A-frame edge',(-16.357,-3.114,1.817),(-17.368,-6.593,.141),91.,.423,.084)
    area('Hoarding reflection',(-6.711,-1.737,.816),(-6.411,-5.367,.019),37.,.462,.116)
    # Two trestles articulate the foreground and stand against the steam.
    section('57    ·    路障、薄雾与近景水光')
    g=group('Utility trestles',(-15.757,-9.14,.018),p=street)
    g.scale=(.863,.96,1.171)
    for i in range(2):
        x=-.56+1.011*i
        for y in (-.144,.141):
            for u in [-1,1]:
                beam('Sawhorse foot',(x+u*.331,y,.026),(x+u*.039,y,.644),.032,.043,LUG,.0037,g)
            box('Crossing bar',(x,y,.284),(.626,.047,.033),CASE,.007,g)
        rod('Steel hinge',(x,-.239,.611),(x,.239,.611),.032,EDGE,16,g)
    box('Plank • cross street',(-.073,0.,.684),(2.439,.279,.144),'New York sign face',.017,g)
    area('Silhouette • road trestle',(-16.219,-10.337,.517),(-16.146,-12.711,.061),81.,1.183,.145)
    fx('Crossing • road glare','halation',(-14.413,-10.726,.019),width=.084,amount=[(1511,.161),(1533,.086),(1567,.054),(1573,.0)])
    # Articulated spotlight haze behind the copper, and a light sheet over the crown.
    fx('Crown • reflected sky','vapor',(-2.341,-2.714,5.561),w=2.839,h=1.727,amount=[(1511,.083),(1538,.077),(1561,.084),(1566,.071),(1573,.0)],seed=317,white=.646,spread=.527,speed=.183)
    fx('Dew at the hem','vapor',(-2.293,-3.028,.29),w=2.697,h=1.273,amount=[(1511,.36),(1534,.34),(1564,.301),(1571,.057),(1574,.0)],seed=418,white=.644,spread=.553,speed=.317)
    fx('Puff by the meter','vapor',(-7.096,-5.147,.321),w=1.531,h=.617,amount=[(1511,.046),(1524,.061),(1546,.074),(1564,.059),(1572,.0)],seed=3487,white=.797,spread=.731,speed=.726)
    fx('Torch • haze','vapor',(-7.316,-2.197,8.261),w=6.157,h=6.867,amount=[(1511,.053),(1547,.041),(1562,.063),(1572,.0)],seed=67,white=.593,spread=.315,speed=.243)
    fx('West light • haze','vapor',(-17.771,1.471,1.91),w=5.164,h=1.541,amount=[(1511,.067),(1544,.073),(1564,.061),(1573,.0)],seed=916,white=.527,spread=.317,speed=.267)
    fx('Lamp • veil','vapor',(-6.547,-.031,7.973),w=3.061,h=2.273,amount=[(1511,.116),(1542,.091),(1564,.069),(1572,.0)],seed=56,white=.624,spread=.336,speed=.193)
    fx('Crown • reflected air','vapor',(-1.639,-3.131,5.633),w=2.096,h=1.361,amount=[(1511,.044),(1548,.047),(1564,.04),(1572,.009)],seed=514,white=.637,spread=.293,speed=.399)
    fx('Ground fog under feet','vapor',(-11.42,-4.511,.346),w=2.971,h=.731,amount=[(1511,.071),(1523,.086),(1546,.053),(1561,.046),(1572,.0)],seed=329,white=.733,spread=.353,speed=.439)
    fx('Hot mist','vapor',(-6.217,-4.716,.391),w=1.164,h=.531,amount=[(1511,.054),(1527,.044),(1543,.053),(1567,.04),(1572,.017),(1574,.0)],seed=423,white=.774,spread=.51,speed=.566)
    fx('Pooling by road sign','vapor',(-16.781,-4.467,.201),w=5.148,h=.531,amount=[(1511,.273),(1538,.287),(1560,.168),(1572,.0)],seed=1285,white=.638,spread=.551,speed=.473)
    fx('Arch halo','halation',(-1.589,-2.396,4.682),width=.087,amount=[(1511,.181),(1531,.196),(1564,.186),(1572,.011),(1575,.0)])
    fx('Burnt edge on pavement','halation',(-17.197,-10.217,.011),width=.046,amount=[(1511,.196),(1534,.121),(1561,.094),(1567,.157),(1570,.033),(1573,.0)])
    board('Oil spots','street_reflection',.5,.5,top=.864,level=-.0091,pitch=383.,seed=56,distance=52.,glint=[(1511,.531),(1563,.579),(1567,.29),(1569,.208),(1571,.366),(1572,.241),(1574,.0)],glint_u=.324,glint_w=.279,amount=.623)
    board('Rain • contact bloom','diffusion',.5,.5,radius=.00117,soft=.149,threshold=.366,flare=.011,halo=.214)

def close_lighting(head,sleeve,scaffold,curb):
    # Dedicated bounce cards for the oxidised portrait, the wet hem and the handrail.
    section('51    ·    近景反光板')
    def mask(n,objects):
        col=bpy.data.collections.new(n)
        for obj in objects:
            if obj.type in ('MESH','CURVE','FONT') and obj.name not in col.objects:col.objects.link(obj)
        return col
    def aim_light(o,group):
        o.light_linking.receiver_collection=group
        return o
    portrait=mask('Grazing light / portrait',head.children_recursive)
    sclera=mask('Grazing light / eye inlay',[o for o in head.children_recursive if o.name.startswith(('Ring ','Iris','Eye white'))])
    garment=mask('Grazing light / mantle',sleeve.children_recursive)
    rails=mask('Grazing light / west and centre standards',[q for q in scaffold.children_recursive if q.name.startswith(('Standard','Ladder tread','I beam','Wing bolt'))])
    for o in G.lights.objects:
        if o.type!='LIGHT':continue
        if o.name in ('Eye reflector','Head • eye'):o.data.energy*=.449
        if o.name in ('Head • hair quarter','Upper rim','Hairline','Cheek','High silver'):o.data.energy*=.431
        if o.name.startswith(('Rain bounce on folds','Arm bounce','Sleeve • windward','Wet crease','Dew glints')):o.data.energy*=.413
        if o.name.startswith(('Drainage rake','Front apron','Edge relief','Frontal edge')):o.data.energy*=.41
        if o.name=='Head • nose strip':o.data.energy*=1.48
        if o.name.startswith('Head • chin'):o.data.energy*=2.611
        if o.name in ('Head • contour','High silver','Ground reflection','Face rake','Arm edge east','Thread of light','Rain bounce on folds'):o.data.energy*=.617
        if o.name=='Rain rim':o.data.energy*=.777
        if o.name.startswith(('Lip light','Highlight the lip','Head • forehead')):o.data.energy*=1.819
        if o.name.startswith('Sticker specular'):o.data.energy*=1.976
    aim_light(area('Eye inlay',(-2.116,-1.764,2.163),(-.893,-1.274,2.231),2.341,.297,.14),sclera)
    aim_light(area('Iris sparkle',(-1.663,-3.361,1.169),(-.637,-1.244,2.217),1.13,.113,.417),sclera)
    aim_light(area('Forehead crease',(-2.811,-2.79,3.717),(-.761,-1.319,3.19),27.,.317,.538),portrait)
    aim_light(area('Chin • reflected street',(-2.247,-1.897,.173),(-.714,-1.31,.813),93.,.246,.489),portrait)
    aim_light(area('Top lip left',(-2.486,-2.921,1.141),(-.779,-1.193,1.318),9.11,.139,.317),portrait)
    aim_light(area('Left brow',(-2.141,-3.086,3.271),(-.873,-1.114,2.686),9.37,.271,.073),portrait)
    aim_light(area('Edge of fabric',(-4.616,.017,3.416),(-4.181,-1.21,2.271),171.,.097,.236),garment)
    aim_light(area('Diagonal fold',(-5.876,-1.116,1.416),(-4.874,-1.037,1.336),67.,.114,.661),garment)
    aim_light(area('Grazing stripe under sleeve',(-6.261,-2.037,.539),(-4.733,-.971,1.916),92.,.075,1.249),garment)
    aim_light(area('Rail 01',(-.61,-2.821,2.144),(.316,-2.696,1.337),32.,.039,1.273),rails)
    aim_light(area('Rail 02',(1.133,-3.531,1.739),(1.914,-2.876,1.951),61.,.089,2.371),rails)
    sky=mask('Silhouette / curb',curb.children_recursive)
    aim_light(area('Sill cap',(-2.113,-7.317,.617),(-2.117,-8.427,.231),86.,1.918,.091),sky)
    fx('Air across the trench','vapor',(-3.441,-6.21,.157),w=2.729,h=.577,seed=796,amount=[(1434,.021),(1443,.111),(1459,.144)],white=.784,spread=.517,speed=.416)
