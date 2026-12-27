"""35 – 36. Successive ranks turn out of one spiral rail. The centre,
sleeve, lamp tip and two tangents each have their own native rig.
"""
from street_forge import *
import spindle_path as path
import spindle_metal as coat
import spindle_hardware as hardware
import street_glass,spindle_clamps
import street_silver as silver
from spindle_metal import assign, frames

def on_axis(z,depth):
    k=(1.+depth/path.DISTANCE)/path.UNITS
    return V((z.real*k,depth,-z.imag*k))
def physical(d):
    return (1.+d/path.DISTANCE)/path.UNITS
def set_camera():
    cam=G.cam;cam.name='相机  /  轴向升降与转盘'
    cam.rotation_mode='QUATERNION'
    for f in frames():
        x,y,zoom,angle=path.camera_pose(f)
        dist=path.DISTANCE
        span=1920./path.UNITS/zoom
        # Physical focal change. A continuous quaternion prevents an Euler flip at the axis.
        q=V((0,1,0)).to_track_quat('-Z','Y')@Quaternion((0,0,1),rad(angle))
        right=q@V((1,0,0));up=q@V((0,1,0))
        loc(cam,(f,right*(.5-x/1920.)*span+up*(y-433.5)*span/1920.+V((0.,-dist,.0))))
        orient(cam,q.to_matrix(),f)
        cam.data.type='PERSP'
        key(cam.data,'lens',[(f,36.*dist/span)])
def hub(orbit):
    section('01    ·    中央闸片与连接座')
    p=group('中心 / 卷筒',p=orbit,sz=.074)
    black=mat('轴芯  /  黑铬',.018,.627,.261,.077,93.,grain=.823)
    lathe('中轴',(.0,-1.589,.0),[(.146,0.),(.187,.031),(.226,.247),(.263,.463),(.261,.961),(.249,4.781),(.247,6.361)],black,9,p,(-90,0,0),smooth=False)
    for j in range(19):
        y=-1.344+j*.241
        o=group('绕轴 %d'%j,(.0,y,.0),(0.,17.3*j,0.),p)
        cyl('棘轮',(.0,.0,.0),.371,.164,CASE,9,o,(-90,0,0),.013)
        if j<8:torus('内环',(.0,-.09,.0),.237,.016,STEEL,22,o,(-90,0,0),s=5)
    collar=group('轮毂  /  压圈',(.0,-1.431,.0),p=p)
    for j in range(12):
        w=group('扇形背板 %02d'%(j+1),rot=(.0,j*30.,.0),p=collar,sz=.061)
        pts=[(-.079,.302),(.077,.302),(.134,.536),(-.133,.536)]
        cl=plate('偏光叶片',pts,.039,coat.GRIP,w,pos=(.0,.0,.0),b=.0043)
        lip=rod('铬边',(-.129,-.023,.527),(.129,-.023,.527),.0093,coat.EDGE0,9,w)
        lug=cyl('螺母',(.0,-.031,.424),.027,.036,STEEL,7,w,(90,0,0))
        def hit(f):
            a=rad(path.camera_pose(f)[3]+30.*j-90.)
            return smooth(.131,.537,cos(a-rad(211.)))
        silver.response(cl,[(f,.004+hit(f)*1.813)for f in frames()])
        silver.response(lip,[(f,.007+hit(f)*5.63)for f in frames()])
    vanes=group('光孔',(.0,-1.629,0.),p=p)
    for j in range(7):
        a=group('暗叶 %d'%j,(.0,.009*j,.0),(0.,j*360./7.,.0),p=vanes,sz=.041)
        points=[(-.09,.099),(.196,.0),(.399,.169),(.257,.374),(.0,.239)]
        blade=plate('切角叶片',points,.017,black,a,pos=(.0,.0,.0),b=.004)
        edge=rod('刃边',(.205,-.01,.007),(.399,-.01,.169),.0111,coat.EDGE0,7,a)
        silver.response(edge,[(f,.006+.891*max(0.,cos(rad(51.4*j+path.camera_pose(f)[3]-308.)))**6)for f in frames()])
    for f in frames():
        u=path.travel(0,f)
        loc(p,(f,on_axis(complex(-12.5*(1-u),-.91-9.71*(1-u)),-.357)))
        rotate(vanes,(f,(.0,12.+17.*u,0.)))
        scale(vanes,(f,.931-.069*u))
        scale(p,(f,(.673,1.,.673)))
    spindle_clamps.iris(p)
    return p
def tip_lamp(n,b):
    iris=[];energy=[];housing=[];tube=[]
    for f in frames():
        A,C,B,D=path.leg(n,f);Z=path.light(n,f)
        depth0,depth,depthT=path.depth(n,f)
        base=on_axis(B,depth);tip=on_axis(Z,depthT)
        # A cantilever leaves the ferrule parallel to the mast. The end tangent
        # follows the separate travelling crown and bends down into the lamp.
        h=(B-A)/abs(B-A)
        t=path.clock(f);u=path.travel(n,t)
        travel=abs(Z-B)
        sweep=min(144.,.414*travel)
        control=on_axis(B+h*sweep,depth-.127*(depth-depthT))
        a=path.tangent(n,f)
        lat=math.degrees(math.atan2(h.imag,h.real))
        angle=lat+(a-lat+180.)%360.-180.
        heading=angle+.116*(angle-lat)+1.69*sin(1.49*n)
        bank=12.71*cos(.413*n)+10.41+11.7*(1.-u)
        recede=val([(1144,-51.),(1149,-39.),(1155,-24.),(1160,-16.),(1171,-11.),(1181,-5.3)],t)+7.11*cos(n*.337)
        em=path.emergence(n,f)
        size=path.outline(n,f)*physical(depthT)/.424*(.123+.877*em**.46)
        b.pose(f,base,control,tip,basis_x(heading,bank,recede),size,.411*travel*physical(depthT),
               width=(.943+.141*smooth(-18.,10.,n))*(.521+.479*u)*(.133+.867*em),height=.973)
        skin=coat.gain(n,f,coat.SHADE)*em
        iris.append((f,(1.234+.073*cos(n*.237+t*.141))*(.276+.724*em**.41)))
        # The inner turn goes through a shutter for two beats.
        gate=1.
        if -28<=n<=-26:
            gate=val([(1147.,1.),(1148.,.651),(1149.,.139),(1150.,.047),(1151.,.581),(1152.,1.)],t)
        energy.append((f,gate*(11.51+1.772*cos(n*3.91))*(.874+.126*u)*em**1.216))
        boost=smooth(1145.,1156.,t)*(1.-smooth(1181.,1185.,f))
        housing.append((f,skin*(1.+1.411*boost)))
        wire=coat.gain(n,f,coat.TIP)*(.061+.939*em)
        wire*=1.+boost*.287
        tube.append((f,wire))
    street_glass.light(b,iris)
    b.lamp(energy)
    silver.response(silver.assign(b.tube,coat.TIP),tube)
    # A slim, polished ferrule catches the strip light, ending before the elbow bend.
    if n>-24:
        trim=alloy_beam('抽拉式镀铬短节',b.host,coat.EDGE0,N=9)
        for f in frames():
            A,C,B,D=path.leg(n,f)
            _,depth,depthT=path.depth(n,f)
            base=on_axis(B,depth)
            metal=on_axis(B+(B-A)/abs(B-A)*(14.41+4.67*cos(n*.847)),depth-.031*(depth-depthT))
            curve_pose(trim,base,metal,f,.0117)
        assign(trim,n,coat.EDGE0,.524)
    silver.accent(b.shade,'Shell',coat.SHADE,housing)
    for part in ('Drain','Latch','Neck','Fastener'):
        silver.accent(b.shade,part,coat.SHADE,[(f,.873*v)for f,v in housing])
    silver.accent(b.shade,'Retaining lip',coat.GRIP,[(f,g*.46)for f,g in housing])
    silver.response(silver.assign(b.coupling,coat.GRIP),housing)
    assign(b.root,n,coat.GRIP)
def sprig(n,p):
    name='%+03d'%n
    anchor=group('螺旋站  /  '+name,p=p,sz=.187)
    anchor['pitch_index']=n
    anchor['bearing_degrees']=float(n*path.PITCH)
    shaft=group('杆体  /  '+name,p=anchor,sz=.091)
    h=hardware.service(shaft,n)
    spindle_clamps.yoke(shaft,n)
    for f in frames():
        start,seat0,end,side=path.leg(n,f)
        d0,d,_=path.depth(n,f)
        A=on_axis(start,d0);B=on_axis(end,d)
        L=(B-A).length
        mid=abs(seat0-start)/abs(end-start)
        depth=d0+mid*(d-d0)
        W=val([(-34.,.43),(-24.,.55),(-13.,.727),(-4.,.853),(6.,1.021),(12.,1.115)],n)
        u=path.travel(n,f)
        ex=W*physical(depth)*100.*(.754+.211*u)
        mount(shaft,A,B,unit(n*path.PITCH+90.),f,(ex,ex,L/4.))
        rise=mid*L
        gap=abs(side-seat0)*physical(depth)
        hardware.pose(h,f,n,L,ex,rise,gap,ex*(1.138-.164*u))
    b=Bracket(name,anchor,r=.0127,detail=n>-21,squeeze=.996)
    tip_lamp(n,b)
def assemble(neg=False):
    low,high,tag,label=(1182,1185,'36','灯阵冲洗')if neg else (1144,1181,'35','螺旋灯阵')
    s=rig(tag+'  •  '+label,low,high,81,.00153)
    coat.coat();set_camera()
    root=group('01    ·    总控  /  螺旋轨道',c=G.ctrl,sz=.671)
    hub(root)
    for j,(lo,hi)in enumerate([(-34,-25),(-24,-15),(-14,-6),(-5,3),(4,12)]):
        section('1%d    ·    灯阵第 %d 带   /   %+d … %+d'%(j+1,j+1,lo,hi))
        land=group('灯架  /  '+chr(65+j),p=root,sz=.115)
        for i in range(lo,hi+1):sprig(i,land)
    import spindle_back
    spindle_back.build(root)
    coat.lamps(s)
    look(s,neg)
    for f,text0 in [(1144,'首转'),(1149,'臂展开'),(1155,'外筒张开'),(1158,'停一拍'),(1163,'停一拍'),(1168,'停一拍'),(1173,'停一拍'),(1181,'伸展到位'),(1182,'短焦跳切'),(1184,'雾面灰'),(1185,'负片')]:
        if low<=f<=high:mark(f,text0)
    finish(frame=1182 if neg else 1166)
def look(s,neg):
    s['glare']=.947 if neg else 1.038;s['grain']=.444;s['exposure']=-.531;s['contrast']=1.706;s['lift']=.016;s['vignette']=.126
    s.render.motion_blur_shutter=.012 if neg else .044
    s.cycles.sample_clamp_indirect=4.48;s.cycles.adaptive_min_samples=8
    s.cycles.blur_glossy=.211;s.cycles.adaptive_threshold=.042
    board('逆光散射','diffusion',.5,.5,radius=.00091,soft=.169,halo=.069,threshold=.527,flare=.014)
    board('街雾','sky',.27,.467,w=.31,h=.867,near=27.2,fall=5.89,cold=.041,hot=.164,spread=.389,bokeh=.00052,amount=.901,use_coverage=1.,seed=45)
    board('外侧暗雾','sky',.941,.453,w=.377,h=.891,cold=.007,hot=.029,near=28.11,fall=6.,spread=.17,bokeh=.00042,amount=.431,use_coverage=1.)
    custom(s,'exposure',(1144,-.551),(1150,-.509),(1155,-.329),(1161,-.211),(1181,-.207))
    fx('左翼漫反射','vapor',(-2.771,2.017,.31),w=3.14,h=3.28,amount=[(1144,.014),(1154,.041),(1163,.069),(1181,.051)],seed=96,spread=.233)
    fx('放射光束  /  遮蔽','turn_light',(0.,0.,0.),drift=.351,threshold=.53,
       spill=[(1144,.033),(1153,.036),(1164,.081),(1172,.103),(1181,.101),(1184,.128),(1185,.041)],
       length=.571,occlusion=.817,return_gain=1.,grain=.316,seed=56)
    if neg:
        board('洗印  /  雾化与银盐','turn_print',.5,.5,
              veil=[(1182,1.),(1183,1.),(1184,.0),(1185,.0)],
              crush=[(1182,.0),(1183,.0),(1184,.0),(1185,1.)],
              fog=[(1182,.0),(1183,.0),(1184,1.),(1185,.0)],
              radius=[(1182,.00051),(1183,.00051),(1184,.00074),(1185,.00163)],
              seed=831)
        custom(s,'grain',(1182,.441),(1183,.441),(1184,.183),(1185,.061))
        custom(s,'negative',(1182,0.),(1183,0.),(1184,.277),(1185,.956))
        custom(s,'lift',(1182,.141),(1183,.141),(1184,.151),(1185,.104))
        custom(s,'shutter_flash',(1182,0.),(1183,0.),(1184,.341),(1185,0.))
        custom(s,'exposure',(1182,-1.096),(1183,-1.096),(1184,-1.427),(1185,-2.53))
def grow():assemble(False)
def reverse():assemble(True)
