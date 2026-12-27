"""Helical arrays of New York street-light assemblies • 33–36.
Positions and orientations are physical. Each shade, swept bracket, lamp, signal
and blade is a separate object. Prototype meshes use linked data for lightness.
"""
from rig import *
from pedal import catchlight,wires
from actuators import alloys
from signals import leds,shade
import math
import numpy as np
ZINC='Zinc coat';CASE='Finned casting';REF='Retroreflective';EDGE='Stainless edge';MASK='Screen ink';LUG='Forged iron'
def metal():
    alloys()
    mat(ZINC,.334,.851,.276,.137,14.,grain=.537)
    mat(CASE,.197,.841,.293,.097,39.,grain=.814)
    mat(REF,.466,.167,.438,.063,72.,grain=.437)
    mat(EDGE,.559,.917,.213,.031,47.,grain=.227)
    mat(LUG,.188,.817,.238,.076,29.,grain=.673)
    mat(MASK,.023,.407,.346,.061,31.,grain=.85)
    mat('Rubbed',.121,.756,.261,.193,23.,grain=.861)
    mat('Black vinyl',.037,.306,.474,.098,37,grain=.741)
    mat('Sticker',.311,.194,.348,.111,21.,grain=.92)
    mat('Film',.103,.917,.173,.211,19.,grain=.571)
    mat('PR',.441,.871,.134,.026,69.)
    m=mat('Insulator',.116,.541,.136,.017,58.)
    bsdf(m).inputs['Coat Weight'].default_value=.36
    for n,a in [('Dot',1.91),('Silk dot',.39),('VFD5',2.3),('Prism detail',.119)]:
        m=emit(n,a,.344,.243,.367)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
def lens_material(n,energy):
    m=emit(n,energy,.257,.181,.392)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    t=m.node_tree;N=t.nodes.new;L=t.links.new
    coord=N('ShaderNodeTexCoord');coord.location=(-1291,711)
    wave=N('ShaderNodeTexWave');wave.location=(-1031,497)
    L(coord.outputs['Object'],wave.inputs['Vector'])
    wave.inputs['Scale'].default_value=37.14;wave.wave_type='RINGS';wave.rings_direction='Z'
    a=N('ShaderNodeMapRange');a.location=(-771,513);a.inputs['To Min'].default_value=.664;a.inputs['To Max'].default_value=1.
    L(wave.outputs[0],a.inputs[0])
    d=N('ShaderNodeLayerWeight');d.location=(-719,771)
    ramp=N('ShaderNodeMapRange');ramp.location=(-499,794)
    ramp.inputs['To Min'].default_value=.966;ramp.inputs['To Max'].default_value=.261
    L(d.outputs[1],ramp.inputs[0])
    op=N('ShaderNodeMath');op.location=(-223,511);op.operation='MULTIPLY'
    L(a.outputs[0],op.inputs[0]);L(ramp.outputs[0],op.inputs[1])
    L(op.outputs[0],bsdf(m).inputs['Emission Color'])
    return m
def enclosure(n,o):
    key='HID casting'
    if key not in G.mesh:
        poly=[(-.416,.062,.051,.016),(-.393,.074,.063,.017),(-.283,.096,.069,.021),(-.169,.148,.076,.023),(-.076,.178,.079,.027),(.016,.201,.087,.033),(.151,.211,.091,.039),(.271,.201,.071,.036),(.331,.161,.061,.036),(.371,.108,.048,.031),(.396,.041,.024,.017),(.401,.003,.005,.01)]
        vs=[];faces=[];N=32
        for j,(x,r,h,z) in enumerate(poly):
            for k in range(N):
                t=TAU*k/N;y=cos(t);q=sin(t)
                vs.append((x,r*math.copysign(abs(y)**.77,y),z+math.copysign(h*abs(q)**.82,q)))
                if j:
                    i=j*N;u=(k+1)%N
                    faces.append((i-N+k,i-N+u,i+u,i+k))
        faces+=[tuple(range(N-1,-1,-1)),tuple(range(len(vs)-N,len(vs)))]
        G.mesh[key]=meshdata(key,vs,faces,CASE,smooth='sides')
    return create(n,G.mesh[key],p=o)
def head(n,pos,p,m,rot=(0,0,0),detail=True):
    o=group(n,pos,rot,p,sz=.142)
    enclosure('Shell',o)
    rod('Neck',(-.463,0,0),(-.337,0,0),.058,LUG,21,o,bevel=.003)
    torus('Shoulder',(-.401,0,0),.06,.008,STEEL,24,o,(0,90,0))
    # Oval clamshell and a two-stage optical assembly with a prismatic bowl.
    back=cyl('Reflector',(.127,0,-.052),.171,.026,'PR',36,o,b=.0061);back.scale.x=1.354
    lip=torus('Retaining lip',(.127,0,-.063),.17,.011,EDGE,42,o,s=7);lip.scale.x=1.361
    bulb=lathe('Lens',(.127,0,-.061),[(.001,-.083),(.043,-.082),(.083,-.074),(.126,-.054),(.149,-.029),(.156,-.017),(.158,-.006),(.155,.011)],m,40,o)
    bulb.scale.x=1.367
    if detail:
        for j in range(3):
            q=torus('Rib',(.127,0,-.083-.014*j),.154-j*.012,.0014,'Prism detail',36,o,s=5)
            q.scale.x=1.367
        for k in [-1,1]:
            box('Latch',(.061,k*.202,.017),(.067,.021,.041),STEEL,.002,o)
            for x in (-.291,-.234):
                rod('Fastener',(x,k*.083,0),(x,k*.107,0),.012,ALLOY,8,o)
        for i in range(5):
            box('Drain',(-.273+.029*i,0,-.049),(.011,.109,.008),IRON,.003,o)
        box('Service lid',(-.219,0,.088),(.184,.153,.011),'Film',.003,o)
        cyl('Photo eye',(.176,0,.133),.043,.051,BLACK,18,o,b=.004)
        cyl('Opal cap',(.176,0,.161),.044,.01,FRAME0,21,o,b=.002)
    return o
FRAME0='Alloy'
def sign(n,pos,w,h,txt,p=None,yaw=0,face=MASK,ink=REF,mode='street',tag=True):
    o=group(n,pos,(0,0,yaw),p,sz=.097)
    box('Back',(0,.006,0),(w,.031,h),EDGE,.0111,o)
    box('Enamel plate',(0,-.012,0),(w-.014,.018,h-.013),face,.007,o)
    rim('Lip',(0,-.023,0),w-.037,h-.031,min(.023,h*.114),.0067,ink,o,N=3)
    if mode=='oneway':
        d=h*.379
        plate('Direction',[(-.427*w,-.253*h),(.236*w,-.253*h),(.236*w,-d),(.456*w,0),(.236*w,d),(.236*w,.253*h),(-.427*w,.253*h)],.004,ink,o,pos=(0,-.025,0),b=.001)
        type3('Label',txt,(-.071*w,-.03,0),h*.604,face,'FiraSans-Heavy',o,stretch=.293*w/h,tracking=.913)
    elif mode=='turn':
        g=plate('Arrow',[(-.16,.071),(-.044,.071),(-.044,-.114),(.051,-.114),(.051,.071),(.162,.071),(.0,.211)],.011,REF,o,(0,-.026,0))
        g.rotation_euler.y=rad(90)
    elif mode=='checker':
        pass
    else:
        t=type3('Street name',txt,(0,-.026,0),h*.94,ink,'FiraSans-Bold',o,stretch=1.843*w/max(.1,len(txt)*h),tracking=1.072)
    for j in [-1,1]:cyl('Carriage bolt',(j*w*.459,-.029,.0),.009,.021,ALLOY,9,o,(90,0,0),.002)
    if tag:
        k=group('Mail sticker',(-.267*w,-.031,.162*h),(0,-17,0),p=o)
        box('Stock',(0,0,0),(.169,.004,.107),'Sticker',.002,k)
        type3('23','023',(0,-.004,0),.057,'Black vinyl','FiraMono-Bold',k)
        for j in range(3):
            box('Stripe',(-.069+.051*j,-.004,-.037),(.046,.003,.011),MASK,.001,k)
    return o
def stopface(n,pos,p,rot=(0,0,0),mode=0,m='Dot',detail=True):
    q=group(n,pos,rot,p,sz=.116)
    box('Controller',(0,.0,0),(.338,.289,.951),IRON,.057,q,seg=4)
    for i in range(3):
        z=(i-1)*.312
        o=group('Lens '+str(i),(0,-.121,z),p=q,sz=.081)
        box('Square chassis',(0,0,0),(.344,.086,.331),CASE,.021,o)
        cyl('Face',(0,-.049,0),.132,.027,GLASS,30,o,(90,0,0),.008)
        torus('Trim',(0,-.063,0),.136,.012,ALLOY,28,o,(90,0,0),s=7)
        shade('Shade',(0,-.063,0),.281,.284,.253,o,True)
        if detail or i==mode:
            leds('Matrix','full',.236,m if i==mode else 'Insulator',o,(0,-.064,0),resolution=13 if detail else 9,roundface=True)
        if detail:
            for s in [-1,1]:
                cyl('Socket',(.152*s,-.053,-.124),.0081,.044,FRAME0,6,o,(90,0,0))
    for side in [-1,1]:
        cyl('Pivot',(0,.061,.493*side),.053,.112,ALLOY,14,q)
        rod('Clevis',(0,.021,.531*side),(0,.293,.531*side),.031,STEEL,11,q)
    return q
def badge(o,z=1.577):
    a=group('工务贴纸',(0,-.104,z),(0,7.3,0),o,sz=.057)
    box('Sticker',(0,0,0),(.138,.009,.137),'Sticker',.001,a)
    torus('Eye',(0,-.007,.017),.046,.005,'Black vinyl',21,a,(90,0,0),s=5)
    for k in (-1,1):cyl('Dot',(.019*k,-.009,.032),.006,.003,BLACK,8,a,(90,0,0))
    curve('Curve',[(-.028,-.009,.004),(-.017,-.009,-.008),(0,-.009,-.011),(.027,-.009,.011)],.003,'Black vinyl',a,soft=True)
    for j in range(3):box('Tick',(-.021+.017*j,-.009,-.047),(.013,.003,.004),MASK,0,a)
    if G.lo==1110:a.scale=(.571,.611,.617)
    return a
def post(p,detail=False):
    lathe('Foot',(0,0,0),[(.221,.0),(.221,.053),(.202,.073),(.18,.129),(.177,.711),(.169,.726),(.164,.817),(.149,.833),(.123,.844)],CASE,8,p)
    lathe('Tapered pole',(0,0,.794),[(.119,.0),(.12,.061),(.111,.097),(.071,3.897),(.073,3.971),(.067,3.987)],ZINC,10,p)
    for z,r in [(.074,.21),(.816,.152),(.894,.122),(3.129,.092),(3.281,.089),(4.641,.077)]:
        cyl('Collar',(0,0,z),r,.029,EDGE,16,p,b=.003)
    if detail:
        box('Lid',(0,-.166,.446),(.126,.019,.354),ZINC,.009,p)
        rim('Line',(0,-.178,.461),.111,.313,.017,.003,FRAME0,p)
        for x in [-.054,.054]:
            for z in [.277,.614]:cyl('Bolt',(x,-.181,z),.009,.013,STEEL,7,p,(90,0,0))
        box('Inspection strip',(0,-.108,1.876),(.091,.005,.157),'Rubbed',.002,p)
        for i in range(7):box('Code',(0,-.112,1.817+.016*i),(.053 if i%3 else .087,.006,.006),MASK,.001,p)
        badge(p)
    return p
def arm(p,m,size=1.,detail=True,run=2.048):
    neck=group('Curved bracket',(0,0,4.74),p=p,sz=.083)
    neck.scale=(size,1.,1.)
    k=run/2.048
    path=[(0,0,-.084),(0,0,.106),(.036*k,0,.428),(.111*k,0,.711),(.244*k,0,1.014),(.539*k,0,1.339),(.931*k,0,1.553),(1.346*k,0,1.694),(1.716*k,0,1.764),(2.036*k,0,1.788)]
    curve('Swan neck',path,.033,EDGE,neck,soft=True,res=2)
    cyl('Joint',(0,0,.057),.054,.291,ALLOY,14,neck,b=.0051)
    cyl('Crimp',(0,0,.211),.046,.043,FRAME0,14,neck,b=.003)
    return head('Cobra  /  灯具',(run+.347,0,1.79),neck,m,(0,-2.371,0),detail)

def sprig(k,i,armature,depth,angle,offset):
    # One mechanical petal. The root rotates the entire array; these pivots can be offset individually.
    phase=math.tau*i/21.+.676*k
    base=group('Gimbal %d.%02d'%(k+1,i+1),(.0,.0,depth),(0,0,angle),armature,sz=.126)
    weight=smooth(-.35,.5,-cos(rad(angle+28.)))
    pitch=53.7+6.817*cos(phase*2.+k)+[4.81,-9.97,14.13][k]-[6.,5.,7.][k]*weight
    rise=group('Pole %d.%02d'%(k+1,i+1),(.301,0,0),(0,pitch,0),base,sz=.113)
    for f,tilt in [(1142,6.4),(1148,3.4),(1157,-1.5),(1168,3.37),(1178,0.),(1184,4.13),(1191,2.17)]:
        twist=(f-1142)*.141
        rotate(base,(f,(0,0,angle+1.81*sin(phase*2.+twist))))
        rotate(rise,(f,(2.4*sin(phase*3.+twist),pitch+tilt*sin(phase*2.+twist*.714),1.83*cos(phase+twist))))
    reach=1.+.074*sin(phase*4.1+i*.681)+-.057*cos(phase*.47+k)-.083*cos(phase*2.77)
    rise.scale=(.913,.917,[1.073,1.079,.774][k]*reach*(1.-[.093,.104,.227][k]*weight))
    post(rise,detail=k==0 and i%3==0)
    # The vertical pole is rotated at its collar, independent of the bent metal arm.
    swivel=group('Swivel',(0,0,0),p=rise,sz=.084)
    for f in (1142,1147,1154,1161,1167,1173,1182,1189):
        a=(f-1145)*.133
        roll=2.141+([7.71,21.1,11.71][k])*cos(phase*3.+a)+offset
        rotate(swivel,(f,(0,0,roll)))
    lamps=group('Bulb pivot',(0,0,0),p=swivel)
    m=lens_material('Petal lamp %d.%02d'%(k+1,i+1),5.03)
    for f in range(1142,1194,3):
        v=.571+.5*cos(.163*f+phase*3.114+1.317*k)
        u=.001 if (f>1181 and (k+i)%3==1) or (k==1 and i in (3,4,5,6,7,8,9,10,11,12)) or (k==2 and weight>.23) else 1.
        val=21.117 if k==0 else 16.87
        if f>=1182 and i in (2,4,6,9,10,14,18):u*=.009
        power(m,(f,(.317+val*smooth(.123,.471,v))*u))
    lamp=arm(lamps,m,[1.,.931,.841][k],detail=(k==0 or i%4==2),run=2.127+.471*cos(phase*1.47))
    lamp.scale=(1.156,1.149,1.221)
    if weight>.63 and k in [1,2] and (i%2 or k==2):
        # Park unused necks behind the display on the left.
        for f in (1140,1159,1176,1187):
            rotate(lamps,(f,(0,-61.+6.71*cos(f*.121+i),0)))
    # The adjacent family retains the same bracket while the reflector tilts back.
    for f in (1142,1151,1167,1182,1190):
        a=(f-1145)*.111
        rotate(lamp,(f,(7.133*sin(phase*3.+a),-13.17+7.97*cos(phase*3.+a),-2.371)))
    # Each unit has different street names, handedness, mounting height and live lamp.
    names=['GREENE ST','W 42 ST','W 24 ST','8 AV','10 AV','W 28 ST']
    pole1=group('Finial',(0,0,[3.191,3.116,2.739][k]+.531*sin(phase*3.679)),(0,0,69+24.773*sin(phase*1.81)),rise,sz=.076)
    if i%3==0 or k==0:sign('Street blade',(0,-.159,-.083),.831,.221,names[(i+k)%len(names)],pole1,yaw=0,tag=False)
    if i%3!=0 and k!=2:sign('One way',(0,-.157,-.447),.81,.227,'ONE WAY',pole1,yaw=-13,mode='oneway',tag=False)
    if k==0 or (k==1 and i%2==0) or (k==2 and weight>.7):
        pole2=group('Bell hanger',(0,0,[4.013,3.814,3.727][k]+.491*cos(phase*5.647)),(0,0,31.31+11.41*sin(phase*4.19)),rise,sz=.074)
        rod('Upright',(0,-.043,.071),(.862,-.041,.071),.039,ALLOY,12,pole2)
        rod('Brace',(0,.014,-.123),(.811,-.031,.017),.021,IRON,9,pole2)
        sig=stopface('Three heads',(.731,-.277,-.139),pole2,(2,0,2 if i%2==0 else -11),mode=(k+i)%3,m='Silk dot',detail=False)
        sig.scale=(1.071,1.233,1.131)
    if k==0 and weight>.17:
        post3=group('Upright blade',(0,0,2.491+.397*cos(i*7.931)),(0,0,68+29.71*sin(i*5.41)),rise)
        sign('Blade',(-.311,-.167,-.127),.93,.214,names[i%6],post3,yaw=12.3,tag=False)
    if k==1 and i in (0,18,19,20,16,17,11,12,13):
        # Short alternate arms along the shaded side.
        pivot=group('Inside post',(0,0,2.673+.213*sin(i*1.331)),(0,0,-12.+33.*sin(i*5.131)),rise)
        rod('Stem',(0,0,0),(.746,0,.88),.027,EDGE,14,pivot)
        h=head('Inner lamp',(.934,.003,1.066),pivot,'Dot',rot=(0,-36.47,0),detail=True)
        h.scale=(.923,.849,.817)
    return base
def bouquet():
    axis0=group('Spindle · 旋转中心',c=G.ctrl,sz=.431)
    for f,t in [(1141,-23),(1144,-14.1),(1152,4.1),(1161,21.6),(1172,41.43),(1181,59.33),(1191,93.5)]:
        rotate(axis0,(f,(2.4*sin(.147*f),2.3*cos(.132*f),t)))
    for k in range(3):
        section('1%d    ·    第 %d 圈   /   individual lamp controls'%(k+1,k+1))
        layer=group('Tier %d'%(k+1),(0,0,[.0,1.141,2.171][k]),p=axis0)
        a0=[1.,.967,.883][k];layer.scale=(a0,a0,a0)
        for i in range(21):
            azimuth=i*360./21.+[0.,8.6,2.7][k]
            sprig(k,i,layer,.11*math.sin(5.27*i),azimuth,[0.,6.,23.][k])
    section('16    ·    轴座')
    cyl('Spindle',(0,0,1.716),.247,3.782,IRON,24,axis0,b=.044)
    cyl('Cap',(0,0,-.123),.336,.253,MASK,27,axis0,b=.039)
    for j in range(7):
        a=j*math.tau/7
        b=group('Lobe',(0,0,-.261),(0,0,j*360./7),axis0)
        box('Shutter',(.204,.039,0),(.339,.12,.027),LUG,.008,b,(12,-23,22))
        cyl('Insert',(.092,-.02,-.066),.018,.026,IRON,6,b)
    return axis0
def radial_stage(neg):
    first,last,tag,name=(1182,1185,'36','灯阵暗房反转') if neg else (1144,1181,'35','向心灯阵')
    s=rig(tag+'  •  '+name,first,last,45,.0024)
    s['glare']=.973;s['exposure']=-.327;s['contrast']=1.334;s['grain']=.987;s['vignette']=.24
    s.render.motion_blur_shutter=.027 if neg else .123;s.cycles.blur_glossy=.141;s.cycles.sample_clamp_indirect=8.77;s.cycles.adaptive_threshold=.051
    metal();o=bouquet()
    for f,yaw,elev,w,u,v,dist in [(1144,0,-86.31,10.116,.469,.55,14.371),(1148,0,-86.861,13.003,.476,.539,15.341),(1155,0,-88.033,16.774,.485,.521,18.274),(1162,0,-88.573,18.11,.487,.503,19.717),(1174,0,-89.291,19.171,.491,.498,20.112),(1181,0,-88.97,19.477,.493,.491,20.417),(1182,0,-88.81,14.821,.481,.510,17.311),(1184,0,-88.81,14.821,.481,.510,17.311),(1185,0,-88.147,9.283,.451,.441,14.631),(1191,0,-87.419,5.471,.386,.351,10.81)]:
        camera(yaw,elev,w,u,v,(0,0,1.813),roll=.571,dist=dist,frame=f)
    area('Left gate',(-3.437,.614,-.717),(-1.861,.37,2.311),1871,1.247,.463)
    area('Backscatter',(-2.073,-4.441,.547),(-2.328,-2.133,1.197),1327,.211,.853)
    area('Upstage',(-.817,-3.841,5.407),(-.617,-1.711,3.811),711,2.166,.537)
    area('Cold rim',(-6.411,-1.86,-.017),(-2.146,-.487,1.641),917,.447,.176)
    area('Upstage chrome',(3.441,-5.511,4.27),(2.381,-4.162,2.533),84,.173,1.451)
    area('Flash seam',(5.861,4.331,5.681),(3.371,2.371,2.641),131,.371,.173)
    area('Rim 01',(-6.616,-1.421,2.671),(-4.174,-.481,1.861),436,.913,.274)
    catchlight('Curved glass',(-5.63,.93,-1.13),(-2.14,-.436,1.26),8.631,.418,11.34)
    catchlight('Outer strip',(4.376,5.948,-.216),(2.911,1.743,1.341),3.839,.086,4.137)
    catchlight('Axis',(-1.947,-1.619,-1.911),(-.403,-.26,1.117),2.144,.111,3.832)
    custom(s,'exposure',(1144,-2.679),(1151,-2.147),(1159,-1.414),(1179,-1.423))
    # A bar from stage left casts a bright enamel kick on the crossarms.
    area('Street blade kicker',(-5.617,.472,-.273),(-3.317,.237,1.176),2137,.229,.746)
    spot('Rake',(-3.889,-1.741,-.113),(-1.731,-.377,1.711),481,61,.113,.417)
    b=bsdf(material(ZINC));b.inputs['Metallic'].default_value=.717
    b=bsdf(material(REF));b.inputs['Metallic'].default_value=.063
    board('Optical spread','diffusion',.5,.5,radius=.00141 if not neg else .00191,soft=.281 if not neg else .431,halo=.136,threshold=.577,flare=.036)
    area('Inside reflector',(4.711,1.837,2.417),(2.191,.537,1.919),334,.177,.431)
    area('Top rim',(3.167,-3.461,3.417),(.314,-1.337,1.571),641,.711,.237)
    spot('Point detail',(1.41,-4.71,1.216),(1.117,-.473,.314),201,47,.33,.387)
    catchlight('Lit pairs',(3.697,.67,4.13),(2.981,.53,1.737),.641,4.471,1.993)
    # A thin row disappears into the far side of the frame.
    section('20    ·    后景线杆')
    bg=group('Rear poles',(7.431,5.91,9.841),(0,69,-101))
    for j in range(3):
        h=group('Remote pole '+str(j),(.0,1.457*j,.0),rot=(.0,j*4.37,j*12.3),p=bg)
        post(h)
        arm(h,'Silk dot',1.,False)
        sign('Street blade',(.0,-.138,3.019),1.19,.23,'W 24 ST',h,yaw=16,tag=False)
    board('Smoke behind','sky',.261,.644,w=.513,h=.941,near=23.7,fall=6.812,cold=.009,hot=.103,spread=.351,amount=.81,bokeh=.0024)
    fx('Falloff','vapor',(-3.741,-1.314,4.841),w=4.833,h=4.446,amount=.043,seed=71,spread=.47)
    # A family of rear traffic controllers and their respective breakaway cables.
    for n in range(3):
        p=group('Rear signal strut %d'%n,(7.113+n*.733,2.911+n*.144,6.187+n*.381),(3.,164.-n*6.,14.1))
        post(p)
        sign('Left',(-.29,-.116,2.711),1.17,.231,'W  24 ST',p,yaw=-16.7,tag=False)
        q=stopface('Unit',(-.367,.167,3.711),p,(0,31,14.),2,'Silk dot',detail=False)
        cord('Rear wire',(0,0,.771),(.671,.033,2.714),.433,.013,CABLE,p)
    if neg:
        custom(s,'negative',(1182,0.),(1183,0.),(1184,.263),(1185,.915))
        custom(s,'lift',(1182,.153),(1184,.175),(1185,.119))
        custom(s,'shutter_flash',(1182,.0),(1183,.0),(1184,.34),(1185,.0))
        custom(s,'exposure',(1182,-2.077),(1184,-2.51),(1185,-6.724))
        s['glare']=.197;s['grain']=.941
    mark(first,'反向冲洗' if neg else '轴向拉远');finish(frame=1185 if neg else 1162)
def radial():radial_stage(False)
def radial_inverse():radial_stage(True)

def basis(x,z):
    z=V(z).normalized()
    y=z.cross(V(x)).normalized()
    x=y.cross(z).normalized()
    return Matrix((x,y,z)).transposed().to_euler()
def fan_unit(p,i,r,top,amount):
    """Complete standard, cantilever bracket and light: a pair of bent, nested helices."""
    j=i+r*.42
    if top:
        j=i*(1. if r==0 else 1.016)+.507*r
        q=rad(46.47+j*4.073+r*1.47-.973*cos(j*.547))
        t=rad(62.84+j*3.169+r*3.4)
        da=-.517+j*.137+r*.891
        ax=1.443-j*.093-.231*r
        anchor=V((ax,da,ax*.893-.531+.261*sin(j*.091)+.244*r))
        omega=rad(42.31+4.773*sin(.237*j)-j*.077)
        phase=rad(11.271+.61*j)
        radius=3.249-.279*r*(1.039+.267*cos(.33*j))+.053*cos(.437*j)+.037*sin(.731*j)-.041*(i%7)+.43*(smooth(18,23,j)-smooth(27,29,j))
        tip=V((.771+radius*cos(q)-.41*(1.-smooth(6,15,j)),da-1.631+.237*r,-.427+(radius+.764)*sin(q)))
        angle=q+rad(2.217-13.271*smooth(18.,28.,j))
        tilt=rad(39.1+8.477*sin(q*1.483)+6.37*r)
    else:
        q=rad(111.7+j*3.137+r*2.91+(j//6)*1.47)
        t=rad(120.13+j*4.715+r*1.861)
        da=-.617+j*.1611+r*1.827
        rx=2.471-.29*r
        rz=1.817-.261*r-.547*smooth(14.,29.,j)
        omega=math.atan2(-rz*cos(t),rx*sin(t))+rad(6.41-2.19*smooth(1.,15.,j))
        phase=rad(6.782+j*.533)
        guide=V((1.243+rx*cos(t)-.097*r,da,-.323+rz*sin(t)+.114*r+.093*smooth(21.,38.,j)))
        tangent=V((cos(omega)*cos(phase),sin(phase),sin(omega)*cos(phase)))
        anchor=guide+1.749*tangent
        radius=3.123-.318*r
        tip=V((1.229+radius*cos(q)-.147*((i+1)//7),da-2.113+r*.261,1.244+(radius+.167)*sin(q)))
        angle=q-rad(12.371)
        tilt=rad(29+11.326*sin(q*1.361))
    upright=V((cos(omega)*cos(phase),sin(phase),sin(omega)*cos(phase))).normalized()
    base=anchor-((4.764 if r<2 else 1.587) if top else (5.589 if not r else 5.973))*upright
    master=group(('A' if r==0 else 'B')+' • %02d'%(i+1),p=p,sz=.118)
    master['order']=i;master['tier']=r+1
    support=group('Octagonal mast',base,p=master,sz=.131)
    support.rotation_euler=basis((sin(omega),0,-cos(omega)),upright)
    support.scale=(.937,.947,1. if r<2 else .333) if top else (2.127-i*.017,2.087-i*.013,1.172 if not r else 1.252)
    post(support,detail=i<16 and r==0)
    if not top and r:
        dark=mat('Cold steel',.037,.443,.481,.073,12.,grain=.261)
        for child in support.children:
            if child.type!='MESH' or not child.material_slots: continue
            if child.name.startswith(('Foot','Collar','Tapered')):
                slot=child.material_slots[0];slot.link='OBJECT';slot.material=dark
    if not top and i<9 and r==0:
        badge(support,2.451-.536*(i%3)).scale=(.631,.914,.594)
        if i%3==0:badge(support,.991+.073*(i%5))
    axis=V((cos(angle)*cos(tilt),-sin(tilt),sin(angle)*cos(tilt)))
    normal=V((cos(angle)*sin(tilt),cos(tilt),sin(angle)*sin(tilt)))
    end=tip-.44*axis
    via=anchor.lerp(end,.467)+upright*(1.021 if top else .723)-axis*(.797 if top else .687)
    if top:
        via+=(V((.047,-.136,-.284))*(1.-smooth(8.,19.,j)))
    curve('Sweep tube',[anchor-.166*upright,anchor,anchor+upright*.411,via,end-axis*.331,end],.0293 if top else .0316,EDGE,master,soft=True,res=2)
    rod('Joint',anchor-upright*.04,anchor+upright*.141,.051,ALLOY,14,master)
    m=lens_material('Lamp %02d:%02d'%(r+1,i+1),1.)
    for f in range(1106 if not top else 1124,1136 if not top else 1149,2):
        v=(f-1114)*.371 if not top else (f-1127)*.51
        wave=.5*(1.+sin((.417 if top else .417)*i+v+.397*r-2.41))
        power(m,(f,amount*((.048+6.37*smooth(.143,.623,.491+.5*sin(.341*i-v*.657+.317*r-.317))) if top else (.493+17.61*smooth(.197,.561,.47+.5*sin(.39*i+v*.691+.471*r-2.36))))*smooth(1113,1118,f)))
    h=head('Streetlamp',tip,master,m,detail=i<23)
    h.rotation_euler=basis(axis,normal)
    h.scale=(.893,.691,.774) if top else (.564,.547,.53)
    # Consecutive signs flip in a wave about the shaft.
    if (not top and (i<=34 if r==0 else i<26)) or (top and i%3==1 and r==0):
        blade=group('Signal blade pivot',(0,0,3.511 if top else 3.167),p=support,sz=.064)
        blade.scale=(.631,.633,.717) if top else ((.354,.311,.481) if not r else (.319,.331,.391))
        if (top and i%4) or r or (not top and i>=14):
            lab=['W  34  ST','W  23  ST','GREENE ST','W  24  ST'][i//2%4]
            sign('Street',(.449,-.084,-.071),1.022,.263,lab,blade,yaw=12.,tag=(i%4==0))
        else:
            sign('Arrow',(.314,-.088,-.137),.507,.428,'',blade,yaw=11.3,mode='turn',tag=False)
        if r==0 and i%5==4 and (top or i>13):sign('Direction',(.58,-.063,-.374),.991,.241,'ONE WAY',blade,yaw=-14,mode='oneway',tag=False)
        for f in range(1109 if not top else 1127,1133 if not top else 1148,4):
            rotate(blade,(f,(0,0,(11.*sin(f*.173-.145*i)-13) if top else 8.*sin(f*.147-.517*i)+9.*smooth(7.,18.,i)+.237*i)))
        if i%6==1 and top:
            case=stopface('Bus signal',(-.441,-.499,3.814),support,(0,0,-103),mode=(i//5)%3,m='Silk dot',detail=False)
            case.scale=(.99,.974,.973)
    return master
def spiral(top=True):
    first,last,tag,n=(1128,1143,'34','光带回旋') if top else (1110,1127,'33','灯廊起势')
    s=rig(tag+'  •  '+n,first,last,47,.00191)
    s['grain']=.816;s['exposure']=-.693;s['contrast']=1.231;s['glare']=1.309;s['vignette']=.319
    s.render.motion_blur_shutter=.221;s.cycles.blur_glossy=.117;s.cycles.sample_clamp_indirect=8.317;s.cycles.adaptive_threshold=.049
    metal()
    pivot=group('灯廊   /    helix',c=G.ctrl,sz=.284)
    for k in range(2):
        section('1%d    ·    第 %d 条光带   /   每组独立控制'%(k+1,k+1))
        ring=group('Stream '+str(k+1),p=pivot,sz=.156)
        for i in range((37 if not k else 35) if top else (43 if not k else 42)):
            fan_unit(ring,i,k,top,1. if k==0 else .861)
    if top:
        section('13    ·    外弧')
        ring=group('Outer helix',p=pivot,sz=.146)
        for i in range(18,35):
            a=fan_unit(ring,i,2,top,.916)
            a.location.x=-1.37+.161*cos(i*.517)
            a.location.z=.544
    section('20    ·    对侧灯杆')
    # The second row turns away in the shadows across the centre gap.
    far=group('Deep helix',(2.831,4.317,-3.244) if top else (2.979,3.816,-1.786),p=pivot)
    for j in range(15):
        t=j*.139
        a=group('Row %02d'%j,(-1.817*cos(t),.169*j,-1.174*sin(t)-.141),(0,(59.+1.641*j+4.317*cos(j*2.771)) if top else 58.+2.141*j,19.33-3.781*j),far)
        post(a)
        sign('One way',(.411,-.094,3.441),1.023,.263,'ONE WAY',a,46,mode='oneway',tag=False)
        sign('Westbound',(.361,.112,3.066),1.14,.213,'W  42  ST',a,-21,tag=False)
        if j%2==0:stopface('Backup',(-.337,-.114,2.403),a,(0,0,-73),mode=1,m='Prism detail',detail=False)
    if top:
        for f,w,u,v,yaw,roll,dx,dist in [(1128,9.431,.581,.491,-3.519,-1.617,.134,16.213),(1136,10.053,.539,.541,-.767,-.61,.137,16.841),(1143,11.219,.498,.634,2.111,2.311,.057,17.71)]:
            camera(yaw,-.16,w,u,v,(dx,0,0),roll,dist,frame=f)
        rotate(pivot,(1128,(1.417,3.31,-1.936)),(1143,(-1.871,-3.731,1.17)))
    else:
        for f,w,u,v,yaw,roll,d in [(1110,5.741,.571,.564,-4.811,-17.91,9.641),(1116,6.241,.541,.55,-1.613,-3.17,10.177),(1123,6.574,.514,.525,.473,.641,10.677),(1127,6.731,.506,.521,1.317,1.336,10.977)]:
            camera(yaw,-.17,w,u,v,(0,0,.0),roll,d,frame=f)
        rotate(pivot,(1110,(.37,-2.317,4.71)),(1127,(-1.711,1.371,-1.671)))
        custom(s,'exposure',(1110,-4.953),(1113,-3.487),(1117,-1.991),(1126,-1.917))
    area('Apron',(-2.131,-4.111,2.477),(-.432,-.657,-.453),96 if top else 37,.537,2.138)
    area('Overhead',(-.041,1.291,3.147),(-.781,-.931,1.343),318,.124,2.417)
    area('Outboard',(2.944,-1.633,1.591),(.781,.171,-.397),101,.311,.961)
    area('Rear',(-3.331,3.843,2.737),(-2.791,2.417,.317),93,.161,1.113)
    area('Far right',(3.477,1.174,-1.113),(2.771,3.441,-.761),19,.067,.214)
    catchlight('Pole veneer',(-1.143,-3.796,.473),(-.316,-.341,-.381),.21,3.73,1.731 if top else 1.331)
    catchlight('Arc',(-2.433,-1.171,3.311),(-.713,-.143,1.617),.084,3.717,7.331)
    catchlight('Backlight',(-.973,4.417,1.637),(.413,.177,1.718),.114,4.717,2.081)
    catchlight('Edge',(3.071,-.391,2.037),(-.617,.171,.743),2.317,.132,4.167)
    board('Dark room','sky',.829,.783,w=.391,h=.861,cold=.009,hot=.077,near=19.81 if top else 15.41,fall=7.489,bokeh=.002,spread=.241,amount=.787)
    fx('Mist','vapor',(-1.68,1.44,.318),w=2.413,h=2.147,spread=.217,amount=.073 if top else .043,seed=141)
    if top:
        area('Short glint',(.711,-2.116,1.137),(.531,-.138,1.091),31,.08,.781)
        catchlight('Lamp arm',(-1.444,-3.021,2.671),(-.767,.611,1.847),.33,3.871,6.451)
        custom(s,'exposure',(1128,-.735),(1135,-.72),(1143,.263))
        s['glare']=1.518
    else:
        lid=area('Ring light',(-.181,-.561,.181),(-1.343,.678,.491),26,.134,1.511)
        power(lid,(1110,18),(1113,11),(1116,4),(1122,.3))
        area('Shell',(.741,2.631,-.344),(-.89,3.711,-1.671),.441,.241,.163)
        spot('Street glints',(-1.817,.843,.011),(-.49,1.241,.241),3,58,.081,.694)
        area('Lit tips',(-.361,1.347,.711),(-.713,2.011,.417),.717,.116,.281)
        area('Mast face',(-1.643,-2.89,-.471),(-1.711,-.631,-.211),93,1.381,.914)
        a=area('First pole highlights',(-.166,-2.441,1.733),(-.137,-.714,1.127),143,.577,.117)
        power(a,(1110,26),(1113,31),(1117,109),(1126,131))
        a=spot('Downstage rim',(3.921,.913,.437),(3.197,4.847,-1.197),91,27,.057,.51)
        power(a,(1110,3),(1114,149),(1118,161),(1127,97))
    spiral_finish(pivot,top)
    spot('Far stall',(4.846,3.277,.861),(4.441,5.437,-.184),64,41,.067,.394)
    area('Rear plate',(4.971,4.233,.274),(4.831,5.411,-.417),18,.069,.18)
    mark(first,'旋臂');mark(last,'掠过');finish(frame=1136 if top else 1120)
def curl():spiral(False)
def scroll():spiral(True)

def spiral_finish(pivot,top):
    section('23    ·   行进的反光带')
    board('Ground glass','diffusion',.5,.5,radius=.00147 if top else .00191,soft=.384 if top else .421,threshold=.397,flare=.017,halo=.129)
    if top:
        # A row of crescent lights in the distant, counter-rotating helix.
        spill=group('Opposing / 远灯',(1.103,2.549,-2.411),p=pivot)
        for i in range(23):
            t=i*.0271
            q=group('Fork %02d'%i,(i*.109+.026*sin(i*1.13),i*.067,.71*math.sin(t*3.41)+.056*cos(i*.41)+.117*(i%3)),(-12+7.6*(i%7),-13.+i*1.451,-21+i*.511),spill)
            hook=group('Hood',(-.326,0,.146),(0,9.,-11.),q)
            m=lens_material('Side %02d'%i,.031 if i%3==1 else .111)
            head('Turn',(.0,.0,.0),hook,m,rot=(119,12,4.),detail=False)
            rod('Stem',(-.129,0,.114),(.427,.049,-1.117),.061,EDGE,16,q)
            if i%13==0:
                sign('Arrow',(.317,-.114,.036),.337,.267,'',q,yaw=56,mode='turn',tag=False)
        a=area('Rear signs fill',(1.61,2.043,-.431),(2.391,3.341,-1.913),31,.094,.347)
        rim=group('Street sign cluster',(2.66,2.901,-1.681),(12,1.,11.),spill.parent)
        for j in range(5):
            b=group('Crossarm',(.119*j,.211*j,.16*sin(3.31*j)),(-3.9*j,-13.+5.11*j,39+22.*j),rim)
            rod('Signpost',(0,0,-1.1),(0,-.17,.51),.054,EDGE,12,b)
            sign('Block ID',(-.1,-.217,.151),.911,.237,'W  52 ST',b,62.,tag=False)
            sign('Arrow',(.183,-.237,.417),.293,.253,'',b,12.,mode='turn',tag=False)
        a=area('Swept line',(.817,-1.431,2.861),(1.021,-1.046,1.746),71,.083,1.611)
        power(a,(1128,11.21),(1132,23.17),(1143,103.1))
        catchlight('Light pipes',(.186,-3.941,2.017),(.431,-1.117,1.843),.227,3.613,7.41)
        a=area('Fork glow',(2.537,1.331,-.13),(2.769,2.777,-1.69),11.87,.083,.167)
        power(a,(1128,1.717),(1135,7.341),(1143,21.14))
        area('Street signals',(-.313,-1.719,-.11),(-.761,-.269,-.379),8,.291,.517)
        area('Street signals rim',(.741,-1.128,1.161),(.391,-.113,-.471),16,.13,.517)
        area('Bent arm',(-1.437,-1.661,3.773),(-.817,-1.717,1.031),61,.086,.416)
        catchlight('Long edge',(1.911,-2.41,1.397),(1.014,-1.617,.967),1.617,.114,7.31)
        custom(bpy.context.scene,'exposure',(1128,-.813),(1136,-.874),(1143,-.519))
    else:
        # Dusty zinc on the close row; tighter specular lobes on the rear row.
        for n in [ZINC,CASE]:
            b=bsdf(material(n));b.inputs['Metallic'].default_value=.339 if n==ZINC else .419
            b.inputs['Specular IOR Level'].default_value=.131
            ramp=next(o for o in material(n).node_tree.nodes if o.type=='MAP_RANGE')
            ramp.inputs['To Min'].default_value=.37;ramp.inputs['To Max'].default_value=.76
            col=next(o for o in material(n).node_tree.nodes if o.type=='VALTORGB')
            col.color_ramp.elements[0].color=rgb(.201);col.color_ramp.elements[1].color=rgb(.427)
        s=area('Key across the turn',(-1.283,-2.461,1.471),(-.297,-.733,-.137),58,.311,.191)
        power(s,(1110,.613),(1114,7.49),(1117,68.414),(1126,69.14))
        z=spot('First sign',(.361,-1.067,.166),(-.58,1.776,.294),411,33,.071,.885)
        power(z,(1110,1463),(1113,94),(1116,23),(1126,11))
        area('Engraving strip',(-.891,-1.317,2.343),(-.84,-.513,.711),81.41,.093,1.71)
        catchlight('Street sign edge',(.637,-1.364,-.344),(-.671,.073,.11),.047,2.841,5.67)
        a=area('Inlaid type',(-.037,1.41,.416),(-.734,1.877,.321),214,.073,1.837)
        power(a,(1110,489),(1113,113),(1117,23),(1126,12))
        a=area('Overlapping spines',(.157,.113,.036),(-1.13,1.83,.366),574,.18,1.14)
        power(a,(1110,431),(1113,81),(1117,22),(1127,14))
        catchlight('Mast wash',(-2.067,-3.187,.733),(-.461,.715,.144),.391,3.63,8.74)
        area('Deep row rim',(2.641,2.714,-.236),(3.417,3.946,-1.511),8.741,.213,.167)
        # Small rivets, straps and cast-on road numbers are independent meshes.
        for i in range(10):
            row=bpy.data.objects['A • %02d'%(i+1)]
            t=next(o for o in row.children if o.name.startswith('Octagonal'))
            if i in [0,3,5,7]:
                b=badge(t,2.01+.246*(i%4));b.rotation_euler.y=rad(-37.1);b.scale=(.657,.691,.733)
            for z0 in [1.801,2.413,2.87,3.541]:
                a=.11-(z0-1.801)*.0091
                cyl('Tie',(0,0,z0),a,.01,STEEL,12,t)
                cyl('Rivet',(0,-a,z0),.005,.016,EDGE,10,t,(90,0,0))
