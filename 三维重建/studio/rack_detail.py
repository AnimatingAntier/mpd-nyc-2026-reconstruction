"""46 • field stop, rolled nickel rim, inspection lamps and parallel radius rods."""
from rig import *
from rack_drive import pipe,part,mech,keypose,spline
from scribe import pen
def direct(o):
    o.visible_shadow=False;o.visible_diffuse=False
    o.visible_glossy=False;o.visible_transmission=False
    return o
def shutter():
    section('51    ·    前景反光圈    /    Baffle')
    grip=group('弧框支座 · south-east tangent')
    # Trolley following the rim of the near loudspeaker.
    poses=[]
    for f in range(1574,1607):
        atframe(f);cm=G.cam.matrix_world.copy()
        u,roll,depth=spline([(1574,-475,39.,5.7),(1579,-179,40.,6.5),(1582,114,41.,7.6),
                (1584,222,42.6,8.),(1586,297,44.,8.5),(1589,365,44.8,9.43),
                (1591,393,45.8,10.34),(1594,426,47.1,11.7),(1596,433,49.,12.8),(1598,404,51.,13.21),(1601,267,56.,13.55),(1603,4,61.,14.16),(1606,-490,64.,14.6)],f)
        pos=cm@V(((u*.5-960)*depth/2400,(433.5-u*.5)*depth/2400,-depth))
        rotation=cm.to_quaternion()@Euler((rad(-7.1),rad(3.),rad(-roll))).to_quaternion()
        poses.append((f,pos,rotation,(1,1,1)))
    keypose(grip,poses)
    def vertex(t,r,z):return ((13.+r)*cos(t)-13.,(13.+r)*sin(t),z)
    def rolled(n,profile,ma):
        v=[];faces=[];N=len(profile)
        for i in range(105):
            a=-.335+i*.643/104
            for j,(r,z) in enumerate(profile):
                v.append(vertex(a,r,z))
                if i and j:
                    k=i*N+j;faces.append((k-N-1,k-1,k,k-N))
        return mesh(n,v,faces,ma,p=grip,smooth=True)
    alloy=mat('Laminated zinc',.159,.979,.22,.048,18.,grain=.48)
    rolled('碟缘 · 亚光覆层',[(-2.72,-.53),(-1.5,-.142),(-.78,.074),(-.426,.082),(-.255,.162),
            (-.135,.166),(-.05,.142),(-.008,.101),(0.,.063),(.002,-.044),(-.042,-.089),(-.208,-.175)],alloy)
    rolled('碟缘 · 内衬',[(-.18,-.185),(.05,-.204),(.137,-.415),(.252,-.53),(.335,-.62),(.391,-.72),(.42,-.806),(.447,-.98)],BLACK)
    for j,(r,z,sz) in enumerate([(.0,.079,.012),(-.039,.136,.012),(-.087,.157,.011),
                               (-.132,.165,.014),(-.328,.127,.033),(.32,-.604,.031),(.427,-.754,.042)]):
        prof=[(r+sz*cos(t*pi/6),z+sz*sin(t*pi/6)) for t in range(13)]
        rolled('包边 · %02d'%(j+1),prof,CHROME if j%3==0 else STEEL)
        if j not in (0,1,2,3):continue
        keys=[(1581,0.),(1582,.077),(1583,.44),(1584,.935),(1587,1.24),
              (1590,1.02),(1591,.73),(1592,.47),(1593,.31),(1594,.255),(1596,.177),(1598,.046),(1601,0.)]
        a=-.053+j*.005;b=.134-.004*j
        def points(u,v):
            return [vertex(mix(a,b,i/30.),r+u*v(i/30.)*sz,z+sz*.68) for i in range(31)]
        width=lambda t:.025+min(1.,(t*1.86)**1.93)*.83
        pen('反光唇 · %02d'%j,grip,[points(1,width)+points(-1,width)[::-1]],
            [(f,k*[1.,.286,.135,.083][j]) for f,k in keys],fill=True,style='glint',channel='rim',memory=1,fade=.103)
    fx('反光圈切点','nickel',p=grip,pos=(0,0,.02),light=1.)
def guard(p,lr,j):
    sx=-1 if lr=='W' else 1
    arm=group('传动销 · %s %02d'%(lr,j),p=p)
    offset_y=-.378 if lr=='W' else -.243
    loc(arm,(1574,(0.,offset_y-.02,0.)),(1585,(0.,offset_y,0.)),(1589,(0.,offset_y+.03,0.)),(1594,(0.,offset_y+.077,.0)))
    scale(arm,(1575,(1.,1.,1.)),(1591,(1.,1.,1.)),(1594,(1.,1.,.62)))
    if j==0:arm.hide_render=True
    if j>=1:
        # The lower braces fold behind the upper casings as the rack clears.
        if j==5:
            scale(arm,(1600,(1.,1.,.62)),(1605,(.991,.411,.51)),(1608,(.83,.09,.42)),(1612,(.63,.037,.25)))
            loc(arm,(1599,(0.,offset_y+.077,0.)),(1607,(0.,.28,-.127)),(1613,(0.,.411,-.266)))
    for k,offset in enumerate([0.,.042,.088]):
        end=(sx*2.712,-.952+offset,.263)
        toe=(sx*(.569+.062*k),-.111+offset,.346)
        rod('连杆 · '+lr,toe,end,.018 if k==0 else .012,CHROME if k==0 else IRON,14,arm)
    rod('锁定环',(sx*.56,-.105,.283),(sx*.56,-.105,.401),.061,STEEL,18,arm,.012)
    rod('内六角',(sx*.56,-.105,.397),(sx*.56,-.105,.422),.041,IRON,6,arm)
    rod('连杆耳片',(sx*.561,-.106,.341),(sx*.866,-.221,.331),.043,BLACK,18,arm)
    for d in (-1,1):
        rod('折光筋 '+lr,(sx*.83,d*.252,.19),(sx*2.648,d*.314,.173),.006,STEEL,8,arm)
    if j==0:
        for o in arm.children:o.hide_render=True
    if j>4:return
    # Lamp with a cut back on its reflector and a centre tongue casting a shadow.
    pilot=group('检视灯 · %s %02d'%(lr,j),pos=(sx*(2.893-.044*j),.163,.605),p=p)
    pilot.rotation_euler=Euler(angles((23.-j*1.6,sx*14.,-sx*9.)))
    tr=emit('Inspection slit · %s %02d'%(lr,j),0.,.168,.23,.82)
    level=(.083 if j==0 else .046) if lr=='W' else .012
    tt=1587.326+j*.087
    power(tr,(1586,0.),(tt-.09,.008),(tt+.31,level*.85),(1590.,level*(1.13 if j==0 else .117)),
          (1592.,level*(1.45 if j==0 else .045)),(1593.,level*(.129 if j==0 else .002)),(1594,0.))
    for d in range(2):
        coords=[];faces=[]
        for i in range(65):
            t=i/64.;u=-.973+3.562*t+.044*d
            rr=.198+.041*d
            for z in (-1,1):
                r=rr+z*(.008 if d else .008+.081*sin(t*pi)**1.52)
                coords.append((-sx*r*cos(u),r*sin(u),.014*sin(2*u)+.013*d))
            q=i*2
            if i:faces.append((q-2,q-1,q+1,q))
        direct(mesh('灯罩弧片',coords,faces,tr if not d else BLACK,p=pilot,smooth=True))
    for dr in (-.063,.065):
        rod('遮光片',(dr,-.16,.087),(dr,.246,.097),.016,IRON,10,pilot)
    rod('侧面支柱',(-.192,.057,.067),(.125,.049,.061),.018,IRON,12,pilot)
    cyl('光杯',(0.,0.,-.048),.156,.085,BLACK,36,pilot,b=.018)
    torus('玻璃扣环',(0.,0.,.027),.134,.011,STEEL,32,pilot)
    rod('灯脚支架',(0.,-.152,0.),(0.,-.313,-.236),.048,STEEL,16,pilot)
    # Stow the inspection assembly behind the original mesh by the hand-off.
    loc(pilot,(1581,(sx*(2.89-.025*j),.117,.623)),(1590,(sx*(2.89-.025*j),.117,.623)),(1593,(sx*2.979,.138,.575)),(1595,(sx*3.03,.105,-.26)))
    scale(pilot,(1581,1.),(1591,1.),(1592,.978),(1593,.686),(1595,.026))
def returns(p,lr,j):
    """Traveller behind the flange, visible where backlight finds the slot."""
    sx=-1 if lr=='W' else 1
    carrier=group('回转偏心架 · %s%02d'%(lr,j),p=p)
    amt=1. if j>2 else .34
    depth=-.33-max(0,j-4)*.016
    for t,g in [(1576,.15),(1583,.34),(1586,.68),(1588,1.),(1590,.812),(1593,.164),(1594,0.)]:
        carrier.location=(sx*(.21-amt*g*(.423 if j%2 else .308)),0.,depth-.33*g)
        carrier.keyframe_insert(data_path='location',frame=local(t))
    rotate(carrier,(1574,(-7.,sx*9.,3.)),(1589,(3.,sx*.6,sx*5.4)),(1595,(10.,-sx*6.,sx*2.6)))
    scale(carrier,(1575,1.),(1591,1.),(1595,.047))
    cyl('薄缘 · 回程钢盘',(0.,0.,0.),.655,.062,IRON,36,carrier,(0.,90.,0.),b=.007)
    cyl('回程齿轮 · 接轴',(sx*.193,.04,.07),.218,.384,BLACK,32,carrier,(0.,90.,0.),b=.016)
    beam('回位撑杆',(0.,-.06,.011),(-sx*.038,-1.63,-.226),.098,.12,BLACK,.015,carrier)
    for k in range(3):
        rod('销钉',(sx*.043,.46-.413*k,.28),(sx*.113,.46-.413*k,.28),.035,STEEL,10,carrier)
def machine_trim():
    shutter()
    from rack_blades import new_heads
    new_heads()
    for lr in 'WE':
        section('52    ·    传动与灯具    /    '+lr)
        for j in range(10):
            p=part(j,lr)
            guard(p,lr,j)
            if j<8:polish(j,lr)
            if j>=2:returns(p,lr,j)
            fx('照明基准 · %s%02d'%(lr,j),'spill_way',p=p,rank=j,bank=lr)

def polish(j,lr):
    """Milled section on the moving valve. Envelope is carried by the part,
    occluded by bolts and stays. Cam angle and reflectance remain editable."""
    p=pipe(j,lr)
    n='rolled_band';sign=1. if j==0 else -1.
    m=emit('线切高光 · %s%02d'%(lr,j),0.,.13,.264,.82)
    tree=m.node_tree
    att=tree.nodes.new('ShaderNodeAttribute');att.attribute_name=n
    att.location=(-440,-153);att.label='Fresnel notch'
    tree.links.new(att.outputs['Fac'],bsdf(m).inputs['Emission Color'])
    if lr=='W':
        power(m,(1574,.014),(1577,.131),(1580,.236),(1582,.138),(1585,.024),(1589,.096),(1592,.187),(1594,.0))
    elif j==0:power(m,(1576,.001),(1580,.042),(1585,.13),(1588,.25),(1592,.41),(1594,.0))
    else:power(m,(1576,.047),(1581,.12),(1585,.283),(1587,.379),(1589,.474+j*.048),(1591,.494),(1593,.045),(1594,.01))
    data=[];faces=[];values=[]
    cols=57
    for k in range(43):
        u=k/42;x=.58+u*2.897
        r=.304+.055*(x-.788)/3.342+.005
        for i in range(cols):
            angle=-1.59+2.98*i/(cols-1)
            data.append((x,.045*x+sign*r*sin(angle),-.026*x+r*cos(angle)))
            edge=(-.18 if lr=='E' else .659)+.065*u
            lobe=exp(-((angle-edge)/(.079 if lr=='W' else .131))**2)
            crest=exp(-((angle-.539)/.059)**2)
            tooth=exp(-((angle+.59)/.043)**2)
            v=(.04+.884*lobe+.272*crest+.196*tooth)
            if lr=='E' and j>=2:
                v+=.706*exp(-((angle+.31)/.492)**2)*exp(-((u-.174)/.239)**2)
            values.append(v*(1.-smooth(.224,.924,u))*(.69+.31*smooth(.0,.06,u)))
            if k*i:
                a=k*cols+i;faces.append((a-cols-1,a-cols,a,a-1))
    glint=direct(mesh('反光带 · %s%02d'%(lr,j),data,faces,m,p=p,smooth=True))
    attr=glint.data.attributes.new(n,'FLOAT','POINT')
    attr.data.foreach_set('value',values)
