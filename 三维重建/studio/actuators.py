"""Kinematic carriers shared by the three street-level robot shots.
The cylinder sleeve and piston are held to opposite animated pivots. Moving an
end still aims both halves. No dependency on an external Python driver at playback.
"""
from rig import *
import numpy as np
def alloys():
    for n,val,rough,freq in [('Pitted steel',.221,.316,14.),('Black oxidation',.044,.276,26.),('Paint flake',.36,.287,11.),('Chipped black',.024,.341,8.)]:
        m=mat(n,val,.814,rough,.187,freq)
        tree=m.node_tree;L=tree.links.new
        noise=next(a for a in tree.nodes if a.type=='TEX_NOISE')
        ramps=tree.nodes.new('ShaderNodeValToRGB');ramps.location=(-525,421)
        w=ramps.color_ramp
        w.elements[0].position=.321;w.elements[0].color=rgb(.0041)
        w.elements[1].position=.757;w.elements[1].color=rgb(val*1.438)
        for pos,x in [(.421,.012),(.448,val*.846),(.582,val),(.594,val*.169),(.649,val*.88)]:
            w.elements.new(pos).color=rgb(x)
        L(noise.outputs['Fac'],ramps.inputs[0]);L(ramps.outputs[0],bsdf(m).inputs['Base Color'])
    mat('Valve seal',.023,.12,.179,.017,56.,spec=.102)
    mat('Plated rods',.497,.963,.139,.0042,64.,grain=.128)
    mat('Oil hose',.021,.441,.315,.108,83.,grain=.76)
    mat('Rotary disk',.038,.517,.278,.063,63.,grain=.468)
def axis(n,origin,end):
    """Aim the positive Z-axis at an independently keyed controller."""
    g=group(n,p=origin,sz=.063)
    c=g.constraints.new('DAMPED_TRACK');c.name='Follow hinge  /  朝向铰链';c.track_axis='TRACK_Z';c.target=end
    return g
def span(n,origin,end,base=1.):
    g=group(n,p=origin,sz=.062)
    c=g.constraints.new('STRETCH_TO');c.name='Length  /  跟随间距';c.target=end;c.rest_length=base;c.volume='NO_VOLUME';c.keep_axis='SWING_Y'
    return group(n+'  •  datum',rot=(-90,0,0),p=g,sz=.038)
def hub(o,r=.109,depth=.138,plated=True,stud=3,front=-1):
    k=r/.113
    cz='Pitted steel' if plated else 'Black oxidation';dx=depth*.5
    cyl('Cross pin',(0,0,0),r,depth,cz,32,o,(90,0,0),.007*k)
    for d in (-1,1):
        cyl('Locking ring',(0,d*(dx+.004*k),0),r*.811,.01*k,STEEL,32,o,(90,0,0),.002*k)
        cyl('Recess',(0,d*(dx+.009*k),0),r*.762,.009*k,'Rotary disk',32,o,(90,0,0),.002*k)
        torus('Collar',(0,d*dx,0),r*.871,.006*k,'Plated rods',32,o,(90,0,0))
        if stud:
            for i in range(stud):
                x,z=[r*.621*f(TAU*i/stud) for f in [cos,sin]]
                cyl('Socket',(x,d*(dx+.012*k),z),.011*k,.014*k,ALLOY,6,o,(90,0,0),.002*k)
                cyl('Head',(x,d*(dx+.019*k),z),.0053*k,.0038*k,'Ink',6,o,(90,0,0))
        if d==front:
            for rot in (0,90):
                box('Cross engraving',(0,d*(dx+.015*k),0),(.094*k,.0031*k,.021*k),ALLOY,.0013*k,o,(0,rot,0))
    return o
def piston(n,a,b,l=.742,r=.067,tube='Black oxidation',plunger='Plated rods',clamp=True):
    """Housing and piston move against each other. The stroke is the distance between a and b."""
    g=axis(n+' / Barrel',a,b);rodg=axis(n+' / Piston',b,a)
    def shell(pos,rad,h,m=tube,count=28,bevel=.047):
        return cyl('Cylinder',(0,0,pos*l),r*rad,l*h,m,count,g,b=bevel*r)
    barrel=lathe('Anodised jacket',(0,0,0),[(x*r,z*l) for x,z in [(.72,.053),(.738,.099),(1.034,.12),(1.083,.138),(1.033,.145),(1.006,.173),(.958,.189),(.96,.48),(1.013,.496),(1.047,.502),(1.061,.528),(.903,.544),(.836,.552)]],tube,32,g)
    shell(.552,.86,.043,ALLOY)
    shell(.566,.896,.013,'Plated rods')
    shell(.575,.822,.011,RUBBER)
    shell(.595,.676,.041,tube,12)
    for t in [.128,.154,.515,.547]:
        torus('Ferrule',(0,0,t*l),r*1.037,r*.044,STEEL if t>.15 else BLACK,24,g)
    # A slender inner segment covers the remaining stroke on extended poses.
    stem=span(n+' / stroke',a,b,l)
    cyl('Inner plunger',(0,0,l*.657),r*.486,.626*l,plunger,22,stem,b=r*.02)
    cyl('Piston head',(0,0,l*.079),r*.594,l*.104,tube,20,rodg,b=r*.077)
    for i in [.115,.137]:
        cyl('Gland',(0,0,l*i),r*.581,l*.009,ALLOY,24,rodg)
    if clamp:
        box('Timing tab',(0,r*.962,l*.421),(r*.521,r*.35,l*.134),tube,.004,g)
        cyl('Pressure port',(0,r*1.19,l*.443),r*.259,r*.227,'Pitted steel',6,g,(90,0,0),.001)
        for d in [-1,1]:
            cyl('Guide bolt',(r*d*.986,0,.323*l),r*.066,.37*l,STEEL,8,g)
    return g,rodg,stem
def cheek(parent,side,sh=.115,turn=0,m='Paint flake'):
    k=sh/.142
    g=group('Cheek   /   护板',(0,side*.108*k,0),rot=(0,turn,0),p=parent)
    profile=[(-.163,.001),(-.152,.092),(-.077,.201),(.101,.174),(.184,.046),(.173,-.042),(.077,-.105),(-.029,-.087)]
    plate('Stamping',profile,.029,m,g,b=.004)
    plate('Rib',[(x*.886,z*.894+.004) for x,z in profile],.009,'Pitted steel',g,(0,side*.016,0),b=.002)
    for x,z in [(.121,.001),(.042,-.041),(-.123,.039),(-.048,.157)]:
        cyl('Plug',(x,side*.024,z),.018,.009,BLACK,24,g,(90,0,0),.002)
        cyl('Socket',(x,side*.028,z),.011,.008,CHROME,6,g,(90,0,0),.001)
        cyl('Cutout',(x,side*.033,z),.005,.002,IRON,6,g,(90,0,0))
    beam('Folded seam',(-.081,side*.013,.2),(.113,side*.013,.168),.031,.026,ALLOY,.006,g)
    g.scale=v3(k)
    return g
def control(n,position,parent=None,radius=.073):
    g=group(n,position,p=parent,sz=radius);g.empty_display_type='SPHERE';g.show_in_front=True
    return g

def pivot_detail():
    s=rig('18  •  液压连杆',622,665,56,.0131)
    s['glare']=1.267;s['grain']=.584;s['contrast']=1.191;s['exposure']=-.204;s['vignette']=.253
    custom(s,'exposure',(622,-.199),(632,-.171),(645,-.263),(655,-.353),(664,-.671))
    s.cycles.adaptive_threshold=.057;s.render.motion_blur_shutter=.457
    alloys()
    section('01    ·    联动支点与主轴')
    hip=control('01    •    Hip / 车底',(-.554,.181,1.083))
    damper=control('02    •    Damper / 斜撑',(-.627,-.012,1.203))
    knuckle=control('03    •    Bell crank / 弯臂',(-.235,-.037,.533))
    knee=control('04    •    Upper pivot / 肘',(.341,.038,.987))
    ankle=control('05    •    Toe / 远端',(1.122,-.064,.6))
    # Five free pivots drive every moving cylinder.
    for f,hu,kx,ky,kz,ax,ay,az in [(622,1.14,.369,.064,1.043,-.223,.018,.629),(627,1.174,.326,.033,1.134,-.218,-.011,.658),(636,1.21,.212,.046,1.211,-.179,-.031,.697),(643,1.18,.177,.067,1.184,-.191,-.048,.643),(649,1.196,.208,.1,1.179,-.234,-.074,.592),(657,1.13,.237,.174,1.103,-.263,-.148,.478),(665,1.026,.248,.193,1.022,-.211,-.219,.355)]:
        a=smooth(632,650,f);h=smooth(650,665,f)
        hu=hu+.016-.165*a-.139*h
        loc(hip,(f,(-.691-.035*cos(.153*f)+.151*a+.058*h,.201,hu-.154)))
        loc(damper,(f,(-.627-.018*cos(.213*f)+.132*a+.066*h,-.019,hu)))
        kz+=(-.022-.077*a-.092*h)
        loc(knee,(f,(kx-.014,ky,kz)))
        rotate(knee,(f,(-1.34,18.-15.*sin(.081*f),5+16*cos(.063*f))))
        loc(knuckle,(f,(ax+.069-.156*h,ay,az-.081+.041*a+.041*h)))
        rotate(knuckle,(f,(4.+(f-622)*.363,-15.+21.*h,-17+(f-622)*1.78)))
        loc(ankle,(f,(kx+.771-.1*sin(.061*f)-.084*h,ky-.22-.064*h,kz-.398+.095*a)))
    hub(hip,.269,.279,False,6)
    box('Link frame',(-.249,-.028,-.098),(.242,.312,.716),'Black oxidation',.056,hip,(0,13,0))
    box('Weight',(.03,-.008,-.207),(.193,.291,.216),'Valve seal',.051,hip,(0,4,0))
    rotate(hip,(622,(-8,-3,-14)),(648,(2,-39,-18)),(665,(18,-48,-26)))
    for i in range(3):
        cyl('Damper housing',(0,.141+i*.088,0),.293-i*.011,.067,'Chipped black',32,hip,(90,0,0),.009)
    box('Axle shoulder',(-.238,.01,.073),(.381,.584,.584),BLACK,.106,hip)
    ball('Strut mount',(0,0,0),.071,IRON,24,damper)
    apex=control('Trim pin',(-.011,.106,.044),knee)
    arm=span('Torque arm',hip,apex,.89)
    cyl('Rod',(0,0,.46),.0168,.816,STEEL,20,arm)
    for z in [.28,.716]:
        cyl('Shoulder',(0,0,z),.037,.062,BLACK,16,arm,b=.006)
        torus('Retainer',(0,0,z-.033),.037,.004,ALU,24,arm)
    section('02    ·    液压筒与连杆')
    hub(knuckle,.102,.317,False,4)
    for i in [-1,1]:
        x=group('Bush',(0,.151*i,0),p=knuckle)
        cyl('Piston eye',(0,.065*i,0),.088,.131,ALLOY,24,x,(90,0,0),.007)
        torus('Split ring',(0,.097*i,0),.086,.007,CHROME,28,x,(90,0,0))
        cyl('Disc',(0,.134*i,0),.066,.022,STEEL,36,x,(90,0,0),.005)
        ball('Dome',(0,.147*i,0),(.06,.029,.06),BLACK,24,x)
    pin=control('Lower mount',(-.077,-.011,.132),knuckle)
    ball('Ball joint',(0,0,0),.064,'Pitted steel',36,pin)
    piston('Trim',damper,pin,.604,.046,'Black oxidation')
    piston('Main',knuckle,knee,.772,.099,'Black oxidation',plunger='Black paint',clamp=False)
    piston('Lower leg',ankle,knee,.892,.093,'Chipped black')
    strut=span('Lower brace',hip,knuckle,.663)
    rod('Coated tube',(0,0,.05),(0,0,.655),.024,BLACK,24,strut)
    box('Knee block',(0,0,.431),(.059,.099,.151),IRON,.011,strut)
    hub(knee,.128,.214,False,0)
    for a in (0,90):box('Screwdriver slot',(0,-.126,0),(.143,.009,.027),'Pitted steel',.006,knee,(0,a-33,0))
    k1=cheek(knee,-1,.162,17,'Pitted steel');k1.location.x=.091;k1.location.z=.096;k1.location.y=-.157
    cheek(knee,1,.159,11)
    for i in [-1,1]:
        g=group('Fork',(0,i*.072,0),p=knee)
        plate('Dock',[(-.261,-.102),(-.181,.066),(-.114,.129),(.075,.102),(.113,.022),(.064,-.076),(-.144,-.151)],.029,'Black oxidation',g,b=.006)
    hub(ankle,.162,.289)
    for x in [-.167,.167]:
        plate('远端铰链边缘',[(-.187,.007),(-.179,.117),(-.106,.181),(.101,.179),(.155,.09),(.124,-.592),(-.073,-.631),(-.123,-.192)],.041,'Black oxidation',ankle,(0,x,-.034),b=.007)
    box('Remote boot',(.019,.007,-.185),(.316,.243,.402),IRON,.031,ankle,rot=(0,-8,0))
    # Defocused wet background in the same camera and light field.
    section('03    ·    背光与反射')
    mat('Set floor',.079,.415,.245,.218,12.,grain=.899)
    box('Floor',(0,1.724,-.132),(9.83,9.16,.236),'Set floor')
    pane=emit('Horizon',.712,.116,.4)
    power(pane,(622,1.262),(635,.386),(645,.291),(665,.667))
    box('Overpass glow',(0,4.326,1.623),(5.363,.142,2.237),pane)
    rng=random.Random(611)
    for j in range(47):
        x=rng.uniform(-2.916,2.896)
        if j<12:
            box('Mullion',(x,rng.uniform(2.639,4.123),1.549),(.101,.267,2.612),BLACK,.02,rot=(0,rng.uniform(-44,37),0))
        else:
            z=rng.uniform(.09,1.245)
            box('Far traffic',(x,rng.uniform(2.616,4.017),z),(rng.uniform(.093,.389),.189,.026),'Dull' if j%4 else 'White',.009,rot=(0,0,0))
    for f,yaw,elev,w,u,v,co,di,ap in [(622,-7.21,5.21,1.63,.5,.5,(0,.0,.988),2.183,2.288),(632,-3.46,4.14,1.635,.5,.5,(.062,.003,.932),2.159,2.058),(642,-.929,7.412,1.613,.5,.5,(.091,-.011,.929),2.138,1.98),(653,6.51,9.03,1.524,.5,.5,(.076,-.032,.765),2.038,1.139),(665,15.6,10.126,1.388,.5,.5,(.052,-.123,.570),1.973,1.15)]:
        camera(yaw,elev,w,u,v,co,dist=di,frame=f,aperture=ap)
    G.cam.data.dof.aperture_fstop=.611
    for f,di in [(622,2.163),(632,2.169),(642,2.099),(655,1.926),(665,1.743)]:
        G.cam.data.dof.focus_distance=di;G.cam.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
    area('背侧轮廓',(-.59,1.343,2.018),(.019,0,.921),24.14,.637,.089)
    area('Large fill',(-1.829,-1.881,1.43),(-.421,.016,.711),1.576,.597,1.551)
    area('Metal edge',(-.93,-.416,1.852),(.246,-.184,.418),4.23,.581,.056)
    area('Bolt face',(1.091,-1.191,1.946),(.257,-.105,.861),11.91,.857,.474)
    lamp=area('Lower right glint',(.421,-.257,.346),(-.183,-.271,.604),.184,.089,.617)
    power(lamp,(622,.148),(649,.114),(653,8.53),(658,18.26),(665,36.04))
    gl=area('Last beat',(.289,-.679,.487),(-.188,-.242,.467),.013,.191,.37)
    power(gl,(651,.013),(657,2.54),(664,14.923))
    spot('Light on wet ground',(1.67,3.281,2.37),(-.183,1.197,.0),53,40,.27,.61)
    board('Distant atmosphere','sky',.419,.131,near=2.81,fall=1.12,w=.491,h=.734,hot=.987,cold=.079,bokeh=.0269,height=.781,spread=.739,amount=.861)
    board('Camera flare','vapor',-.016,.018,w=.423,h=.407,spread=.133,seed=19,speed=.191,amount=[(622,.697),(627,.261),(632,.025),(643,.018),(662,.048)])
    board('Dust','vapor',.621,.61,w=.691,h=.434,seed=92,speed=.317,amount=.028)
    rim=area('Right rake',(.036,.018,.166),(-.291,-.154,.371),8.,.135,.419)
    power(rim,(644,.011),(654,1.4),(661,10.8),(665,22.7))
    board('Lens • rolled highlights','diffusion',.5,.5,radius=.00233,soft=.473,threshold=.371,flare=.063,halo=.317)
    board('Light through rafters','vapor',.679,.571,w=.461,h=.501,amount=.018,spread=.132,seed=372,speed=.186)
    mark(622,'机械连杆');mark(648,'重心下降');mark(658,'轮廓光');finish(frame=641)

def chips():
    mat('Aggregate',.076,.37,.351,.305,41.,grain=.978)
    mat('Bluestone',.149,.49,.273,.267,31.,grain=.963)
    mat('Basalt',.033,.46,.267,.248,28.,grain=.967)
    mat('Crushed stone',.065,.184,.561,.137,48.,grain=.936)
    mat('Fractured asphalt',.041,.446,.324,.343,37.,grain=.976)
def stone(n,pos,size,rotation,variant,p=None,bevel=False):
    k=('Rock',variant,bevel)
    if k not in G.mesh:
        r=random.Random(629+variant);count=r.randint(4,7)
        pts=[];quads=[];idx=[]
        for j in range(count):
            x=TAU*(j+r.uniform(-.24,.24))/count
            a=r.uniform(.64,1.27);aa=r.uniform(.47,1.08)
            pts.extend([(a*cos(x),a*sin(x),r.uniform(-1.12,-.67)),(aa*cos(x+.111),aa*sin(x+.111),r.uniform(.58,1.158))])
            idx.append(2*j)
        for j in range(count):
            a=2*j;b=(a+2)%(count*2)
            quads.extend([(a,b,b+1),(a,b+1,a+1)])
        for j in range(1,count-1):
            quads.extend([(0,j*2+2,j*2),(1,j*2+1,j*2+3)])
        g=meshdata('Aggregate   /   碎石',pts,quads,r.choice(['Aggregate','Bluestone','Basalt','Crushed stone','Fractured asphalt']),bevel=.018 if bevel else 0.,segs=1)
        G.mesh[k]=g
    o=create(n,G.mesh[k],pos,rotation,p)
    o.scale=v3(size);return o
def rubble(name,cx,cy,w,depth,n,high=.32,p=None,seed=977,hole=None,z0=0,spread=.9):
    r=random.Random(seed);root=group(name,(cx,cy,z0),p=p)
    for j in range(n):
        x=r.uniform(-w*.5,w*.5);y=r.uniform(-depth*.5,depth*.5)
        if hole and (x/hole[0])**2+(y/hole[1])**2<1.:continue
        u=r.random()**3
        ra=high*(.093+u*.937);sz=ra*r.uniform(.217,.857)
        z=sz*r.uniform(.474,.88)
        if spread<.78:z+=high*max(0.,1.-(x/w*1.93)**2-(y/depth*1.94)**2)*(1.-spread)*r.uniform(.0,1.607)
        stone('Chip  %04d'%(j+1),(x,y,z),(ra,ra*r.uniform(.313,1.121),sz),(r.uniform(-25,27),r.uniform(-23,26),r.uniform(-178,178)),j%33,root,j%4==1)
    return root
def cleat(che,j,m):
    # Broad sloping face and two small facets. Independent cleats swivel with the shoe.
    section_pts=[(-.059,.011),(.059,.011),(.061,.077),(.045,.112),(.029,.141),(-.043,.139),(-.061,.082)]
    layers=[(-.171,.74,.077,0),(-.135,1.,.091,.004),(-.082,1.,.117,.011),(.014,1.,.152,.009),(.093,.976,.108,0),(.137,.84,.059,0)]
    verts=[];faces=[];N=len(section_pts)
    for k,(y,s,h,dx) in enumerate(layers):
        for i,(x,z) in enumerate(section_pts):
            shift=(-j*.009 if i in (3,4,5) and k in (1,2) else 0.)
            verts.append((s*x+shift,y+(dx if i==4 else -dx if i==6 else 0),.011+(z-.011)*(h-.011)/.13))
        if k:
            for i in range(N):
                a=(k-1)*N+i;b=(k-1)*N+(i+1)%N
                faces.append((a,a+N,b+N,b))
    faces.append(tuple(range(N)));faces.append(tuple(reversed(range(len(verts)-N,len(verts)))))
    mesh('Cleat  •  双斜面鞋钉',verts,faces,m,p=che,bevel=.0023)
    if j<0:
        # Distinct milled step at the crown of the toe. The dark face is recessed under the lip.
        cut=[(-.057,-.083,.104),(-.05,-.061,.151),(.039,-.058,.151),(.021,-.086,.111),(-.009,-.094,.096)]
        back=[(-.054,.036,.095),(-.049,.016,.161),(.036,.016,.161),(.041,.037,.114),(-.019,.043,.081)]
        jaw=mesh('Socket / recessed seat',cut+back,[(4,3,2,1,0),(5,6,7,8,9)]+[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)],m,p=che)
        jaw.data.materials.append(material('Black oxidation'));jaw.data.polygons[0].material_index=1
        mod=jaw.modifiers.new('Round lip','BEVEL');mod.width=.0019;mod.segments=3
    for y in (-.143,-.109,-.081):
        box('Edge notch',(j*.058,y,.032),(.004,.004,.023),'Rotary disk',.0008,che)
    for y in (.03,.066):
        cyl('Shoulder fastener',(j*.061,y,.073),.009,.004,'Pitted steel',8,che,(0,90,0))
def sole(root,spec='Paint flake',faceted=False):
    chassis=group('Foot • forked sole',(0,0,0),p=root)
    zs=[(-.158,.027),(-.136,.006),(.118,.008),(.154,.031),(.121,.063),(.078,.133),(-.024,.143),(-.121,.103)]
    for j in [-1,1]:
        che=group('Left cleat' if j<0 else 'Right cleat',(j*.066,0,0),p=chassis)
        if faceted:cleat(che,j,spec if j<0 else 'Black oxidation')
        else:plate('Steel toe',zs,.121,spec,che,rot=(0,0,90),b=.008)
        plate('Tread',[(-.148,.003),(.141,.003),(.127,.026),(-.152,.029)],.12,RUBBER,che,rot=(0,0,90),b=.004)
        for y in [-.119,-.063,-.009,.048,.107]:
            box('Sole tack',(0,y,.004),(.129,.018,.009),BLACK,.003,che)
        box('Reinforcing bar',(j*.054,-.032,.077),(.01,.093,.047),ALLOY,.002,che,(14,0,0))
        rod('Transverse pin',(-.068,0,.082),(.068,0,.082),.029,STEEL,20,che)
        cyl('Hex bolt',(j*.072,0,.082),.023,.012,IRON,6,che,(0,90,0))
    plate('Ridge',[(-.083,.032),(.111,.031),(.036,.177),(-.041,.224)],.031,'Black oxidation',chassis,rot=(0,0,90),b=.006)
    ball('Ball',(.0,.016,.158),.052,'Rotary disk',24,chassis)
    rod('Rod',(0,.016,.145),(0,.016,.221),.029,'Plated rods',20,chassis)
    g=group('Swivel / 踝关节',(0.,.016,.172),p=chassis)
    mount=group('Housing / 调整上壳',(0,0,0),p=g)
    plate('Locking jaw',[(-.154,.269),(.154,.269),(.129,.046),(.067,.013),(.034,.011),(.029,.171),(-.031,.171),(-.033,.014),(-.097,.018),(-.117,.063)],.174,'Pitted steel',mount,b=.007)
    for j in [-1,1]:
        box('Jaw friction pads',(j*.033,0,.102),(.011,.148,.116),BLACK,.003,mount)
        for z in [.24,.261]:
            box('Belt',(0,0,z),(.317,.182,.009),BLACK,.002,mount)
        for x in [-.073,.075]:
            box('Slot',(x,j*.093,.25),(.008,.007,.038),BLACK,.001,mount)
        cyl('Bushing',(j*.136,.016,.158),.018,.013,BLACK,20,mount,(0,90,0))
    box('Hinge shoulder',(0,0,.309),(.273,.196,.105),'Black oxidation',.016,mount)
    rod('Visible pivot',(-.148,-.019,.311),(.148,-.019,.311),.046,'Chipped black',24,mount)
    for i in [-1,1]:
        cyl('Sleeve',(i*.145,-.014,.314),.048,.026,STEEL,24,mount,(0,90,0),.003)
        cyl('Lock',(i*.158,-.014,.314),.023,.017,IRON,6,mount,(0,90,0))
    ball('Drain valve',(0,-.101,.254),.027,'Rotary disk',24,mount)
    return g
def impact():
    s=rig('19  •  机械落地',666,693,62,.00137)
    s['grain']=.643;s['contrast']=1.343;s['vignette']=.706;s['glare']=1.407;s['exposure']=-.87
    custom(s,'exposure',(666,-.229),(670,-.807),(676,-.601),(687,-.593),(693,-1.03))
    s.render.motion_blur_shutter=.157;s.cycles.adaptive_threshold=.044
    alloys();chips()
    section('01    ·    下压与滚转')
    foot=control('Landing path / 足底',(.04,0,0))
    mat('Struck edge',.353,.69,.291,.113,41.,grain=.653)
    g=sole(foot,'Struck edge',True)
    cyl('Upper',(0,0,.61),.112,.621,'Black oxidation',24,g,b=.016)
    for d in [-1,1]:rod('Brake rail',(d*.102,-.061,.384),(d*.102,-.061,.79),.012,STEEL,16,g)
    loc(foot,(665,(-.613,-.014,.112)),(667,(-.449,-.043,.077)),(669,(-.144,-.016,.042)),(671,(.002,.007,-.016)),(674,(.014,.011,.004)),(679,(.016,.01,.001)),(687,(.018,.011,0)),(689,(.023,.021,.002)),(692,(.108,.011,.019)),(694,(.191,.012,.093)))
    rotate(foot,(666,(27,11,7)),(669,(-4,2,3)),(671,(4,2,23)),(676,(-.16,-3,32)),(684,(-.6,-1,33)),(690,(-3,1,29)),(694,(-3,5,1)))
    loc(g,(666,(0,.016,.246)),(669,(0,.016,.216)),(671,(0,.016,.113)),(673,(0,.016,.13)),(676,(0,.016,.147)),(689,(0,.016,.149)),(693,(0,.016,.238)))
    rotate(g,(666,(-11,-9,-4)),(670,(-1,-25,-15)),(674,(1,-19,-30)),(681,(2,-9,-29)),(687,(1,5,-24)),(694,(4,21,-4)))
    section('02    ·    沥青与石粒')
    mat('Wet rubble bed',.006,.85,.251,.315,26.6,grain=.931)
    box('Tar',(0,0,-.047),(4.63,4.96,.091),'Wet rubble bed',.031)
    for m in ['Basalt','Bluestone','Aggregate','Crushed stone','Wet rubble bed','Fractured asphalt']:
        b=bsdf(m);b.inputs['Coat Weight'].default_value=.68;b.inputs['Coat Roughness'].default_value=.076
        b.inputs['Metallic'].default_value=.86
        b.inputs['Specular IOR Level'].default_value=.136
        t=material(m).node_tree
        ramp=next(node for node in t.nodes if node.type=='VALTORGB')
        for el in ramp.color_ramp.elements:el.color=rgb(el.color[0]*(.217 if m!='Wet rubble bed' else .617))
        # Let water follow the normal of the underlying rough stone.
        t.links.new(next(node for node in t.nodes if node.type=='BUMP').outputs[0],b.inputs['Coat Normal'])
    ramp=next(node for node in material('Pitted steel').node_tree.nodes if node.type=='VALTORGB')
    for el in ramp.color_ramp.elements:el.color=rgb(el.color[0]*.915)
    rubble('Grit',0,0,1.83,1.11,2024,.044,seed=372,hole=(.131,.132))
    rubble('Break',0,.058,2.42,2.32,218,.057,seed=127,hole=(.207,.212))
    rubble('Mound',-.33,.167,.24,.165,48,.069,seed=561,spread=.206)
    stone('Slab',(-.601,.511,.104),(.257,.159,.099),(-13,11,24),14,bevel=True)
    rubble('Broken masonry',-.532,.486,.481,.211,68,.072,seed=61,z0=.094,spread=.41)
    stone('Fragment',(-.257,.037,.054),(.064,.047,.089),(-13,15,16),22,bevel=True)
    section('03    ·    落地冲量')
    r=random.Random(431)
    for i in range(51):
        phi=r.uniform(.11,TAU);v=r.uniform(.15,1.32);v0=r.uniform(.41,1.746)
        radius=r.uniform(.004,.024);x=.016+.106*cos(phi);y=.087*sin(phi)
        q=stone('Ejecta',(x,y,0),(radius,radius*r.uniform(.47,1.1),.593*radius),(3,0,18),i%17)
        start=669+r.randint(0,2);omega=r.uniform(-1361,1184)
        tHit=2*v0/9.81;V2=v0*.384;nextHit=tHit+2*V2/9.81
        for f in range(start,696):
            t=(f-start)/24
            if t<tHit:
                z=v0*t-4.905*t*t;dt=t
            else:
                d=min(nextHit-tHit,t-tHit);dt=tHit+d*.417
                z=V2*d-4.905*d*d
            loc(q,(f,(x+cos(phi)*v*dt,y+sin(phi)*v*dt,z+radius*.54)))
            rotate(q,(f,(6+dt*omega,12+dt*omega*.639,139+dt*omega*.712)))
    for f,co,di in [(666,(-.041,0,.226),1.866),(671,(-.048,.001,.197),1.797),(674,(-.046,.01,.254),1.839),(683,(.056,.019,.239),1.862),(692,(.123,.017,.294),1.914)]:
        camera(-11+(.491*(f-666)),19.66,di*.749,.5,.5,(co[0],co[1],co[2]-.047),dist=di,frame=f,aperture=.443)
    for f,d in [(666,1.871),(671,1.739),(676,1.748),(680,1.797),(687,1.842),(690,1.911),(692,2.064),(694,2.137)]:
        G.cam.data.dof.focus_distance=d;G.cam.data.dof.keyframe_insert(data_path='focus_distance',frame=local(f))
    p=area('Bounced key',(-.502,-.109,.489),(.02,0,.021),32.5,.063,.244)
    power(p,(666,17.4),(669,9.97),(671,17),(676,12.9),(684,7.46),(690,6.08),(693,2.13))
    p=area('Spec card',(-.218,.866,.431),(-.209,.021,.0),13.1,.188,.061)
    power(p,(666,3.73),(670,14.17),(678,21.81),(689,28.473),(693,13.762))
    a=spot('Shoe key',(-.316,-.316,.329),(-.049,-.053,.049),5.6,32,.031,.46)
    power(a,(666,.021),(670,2.13),(676,7.6),(687,8.148),(693,.419))
    p=area('Cold glint',(-1.231,-.427,1.052),(-.017,.1,0),43.3,.291,.137)
    power(p,(666,104),(671,177),(675,23.1),(679,9.16),(685,7.3),(689,3.93),(692,.71))
    a=area('Raking beam',(-.93,.671,.751),(-.061,.113,.073),6.47,.241,.546)
    power(a,(666,15.6),(671,22.3),(677,8.56),(687,5.7),(693,1.92))
    p=spot('Foot reflection',(-.791,-.442,.264),(.018,-.084,.06),12.7,21,.028,.767)
    power(p,(667,3.91),(673,14.57),(677,17.38),(688,13.71),(692,2.63))
    spot('Distant glint',(-.574,.738,.897),(-.574,.41,.056),7.64,39,.084,.564)
    area('Heel fill',(.929,-.743,.797),(-.121,0,.266),1.34,.17,.057)
    fx('Spray one','vapor',(.402,-.11,.133),w=.476,h=.336,seed=343,amount=[(666,.328),(669,.277),(672,.171),(678,.087),(689,.055)],speed=1.57,angle=31.)
    fx('Spray two','vapor',(-.311,-.203,.116),w=.241,h=.121,seed=8,amount=[(666,.013),(670,.045),(673,.102),(679,.047),(690,.077)],speed=1.109,angle=-41.)
    p=spot('Plate bevel',(-.296,-.514,.34),(-.037,-.078,.073),6.79,18,.011,.62)
    power(p,(666,.431),(669,.45),(671,33.1),(677,74.2),(684,71),(688,53),(692,.423))
    p=area('High edge',(.265,-.383,.411),(.051,.016,.211),5.81,.148,.041)
    power(p,(666,2.311),(671,8.14),(675,4.34),(685,3.4),(692,.781))
    p=spot('Rim • dew',(-.362,.456,.617),(-.451,.422,.171),48,56,.029,.633)
    power(p,(666,28.),(671,49.17),(679,56.1),(687,37.63),(693,2.13))
    p=spot('Entry reflection',(-.325,-.523,.513),(-.568,-.054,.183),86,52,.071,.47)
    power(p,(666,308.6),(668,91.41),(670,.011))
    p=area('Ankle rim',(.141,.49,.097),(.01,.01,.142),9,.088,.219)
    power(p,(666,.035),(673,.68),(680,.85),(689,.14),(692,.27))
    pistonblock=box('Dust gasket',(.0,.051,.118),(.074,.062,.136),'Valve seal',.006,g)
    cyl('Central post',(0,-.013,.106),.019,.164,'Black oxidation',18,g,b=.002)
    p=spot('Lever key',(-.171,-.446,.582),(-.065,-.101,.341),64,36,.021,.514)
    power(p,(666,1.2),(670,56.),(674,38.),(680,13.),(687,9.2),(693,1.79))
    p=spot('Raking facade',(-.602,-.319,.184),(-.141,-.046,.307),13.,23.,.061,.593)
    power(p,(666,.012),(670,11.),(674,21.),(687,24.),(692,1.67))
    p=area('Mirror over tread',(-.17,.183,.254),(-.048,-.041,.069),1.,.069,.021)
    power(p,(666,.66),(674,.92),(687,.39),(692,.018))
    board('Soft negative','diffusion',.5,.5,radius=.0019,soft=.317,threshold=.491,halo=.317,flare=.143)
    mark(670,'触地');mark(688,'第二步');finish(frame=678)
