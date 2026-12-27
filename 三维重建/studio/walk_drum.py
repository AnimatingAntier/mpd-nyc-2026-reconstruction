"""02 • The crossing signal gallery. Independent channels for the orbit camera,
the individual pendulums, the secondary return bank, the bridgework, the two
LED circuits on each unit and the pickup / interference timing. Frame numbers
are zero-based, relative to the main programme before the prologue.
"""
from rig import *
import numpy as np
import walk_motif as motif
from walk_signal import schedule
from walk_graze import enamel, flash
from walk_capstan import rake, axis, joint, track, pin_finish, dolly
from walk_ferry import line as return_bank
def inks():
    lamp('Rim return',.31,[(72,.061),(78,.098),(85,.212),(94,.396),(103,.466),(110,.332)])
    lamp('Rim glint',.11,[(72,.311),(78,.521),(85,.417),(94,.398),(103,.417),(110,.427)])
    mat('Pencil enamel',.022,.481,.328,.033,71,grain=.467)
    mat('Machine black',.0081,.408,.332,.016,39,grain=.573)
    mat('Glass insert',.0091,.444,.289,.031,174,grain=.374)
    mat('Sleeve gloss',.023,.71,.219,.023,81,grain=.36)
    mat('Hat brim',.103,.523,.194,.044,91,grain=.581)
    mat('Backing sheet',.223,.394,.271,.061,71,grain=.474)
    mat('Mast collar',.162,.703,.227,.067,41,grain=.616)
    mat('Unlit cell',.014,.761,.204,.041,163,grain=.619)
    mat('Walk pin',.118,.75,.179,.039,44,grain=.487)
    mat('End stop',.23,.763,.297,.066,89,grain=.406)
    mat('Curtain black',.00123,.0,.943,spec=.003)
    # A narrow sky panel picked up only by the top of the spun visor.
    # Its angular cutoff is attached to the material, so it follows the turn.
    for panel,gain in [('Hat brim',.137),('Sleeve gloss',.146)]:
        m=material(panel);a=bsdf(m);tr=m.node_tree
        n=tr.nodes.new('ShaderNodeNewGeometry');n.location=(-1170,-637)
        v=tr.nodes.new('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';v.location=(-913,-685)
        tr.links.new(n.outputs['Normal'],v.inputs[0]);v.inputs[1].default_value=(.216,-.227,.919)
        k=tr.nodes.new('ShaderNodeMapRange');k.location=(-697,-697)
        k.inputs['From Min'].default_value=.62;k.inputs['From Max'].default_value=.991
        k.inputs['To Max'].default_value=gain
        tr.links.new(v.outputs['Value'],k.inputs['Value']);tr.links.new(k.outputs[0],a.inputs['Emission Color'])
        power(m,(72,.009),(78,.113),(81,.461),(85,1.267),(88,1.641),(91,.19),(94,.241),(98,.556),(104,.473),(110,.442))
def lamp(n,watts,keys=None):
    a=emit(n,watts,.009,.311,.26)
    if hasattr(a.cycles,'emission_sampling'):a.cycles.emission_sampling='NONE'
    if keys:power(a,*keys)
    return a
from walk_metal import foot, shade
def shell(home,simple=False,lane=None):
    # A die-cast shell wraps the two windows. Inside and outside corners have
    # different radii and the hinged face can be adjusted as a complete object.
    plate('Rear shell',rounded(.553,1.053,.092,9),.248,'Pencil enamel',home,b=.022)
    plate('Rear lid',rounded(.472,.979,.077,7),.089,'Machine black',home,(0,.144,0),b=.0194)
    rim('Rear seam',(0,.113,0),.542,1.037,.094,.0091,'Sleeve gloss',home)
    rim('Front lip',(0,-.121,0),.557,1.056,.094,.0141,'Walk pin',home,N=9)
    rim('Front groove',(0,-.139,0),.523,1.024,.081,.0097,'Machine black',home,N=8)
    for z in (-.252,.252):
        plate('Glass',rounded(.487,.47,.064,9),.049,'Glass insert',home,(0,-.142,z),b=.0063)
        rim('Gasket',(0,-.168,z),.476,.461,.061,.0089,RUBBER,home)
        rim('Spring',(0,-.143,z),.503,.492,.076,.0041,'Mast collar',home)
    box('Middle lip',(0,-.139,.0),(.541,.026,.032),'Pencil enamel',.009,home)
    if not simple:
        for k in (-1,1):
            for z in (-.37,.37):
                cyl('Leaf hinge',(k*.277,-.077,z),.023,.123,'Mast collar',18,home,b=.0036)
                for u in (-.069,.069):
                    cyl('Pin',(k*.277,-.077,z+u),.016,.014,'Walk pin',12,home)
            rod('Backing rib',(k*.207,.2,-.397),(k*.207,.2,.393),.007,ALLOY,10,home)
            for z in (-.483,.485):
                cyl('Screw',(k*.219,-.149,z),.012,.019,'Walk pin',8,home,(90,0,0))
    foot(home,lane)
    return home
def bearing(p,j):
    a,body=joint(p,j)
    first,pulse,dash,stop=schedule(j)
    a['first_box']=first;a['first_crown']=pulse;a['first_cross']=dash;a['stand']=stop
    dots=j in (-3,0,2) or (j< -5 and j%2==0)
    a['matrix_flavor']='LED' if dots else 'outline'
    a['rail_index']=j
    shell(body,lane=j)
    flash(a,body,j)
    for i,(which,z) in enumerate([('top',.252),('walk',-.252)]):
        m=lamp(('Lower' if i else 'Upper')+' %02d'%int(j+13),6.11)
        # Independent drivers for the two halves of the cabinet.
        reach=1. if -4<=j<=4 else .0
        if j==-5:reach=.887
        if j==-6:reach=.727
        if j==4:reach=.371
        if not i:
            timing=[(72,.0),(74,.921),(79,1.302),(82,2.09),(86,2.717),(91,2.773),
                    (94,3.197),(98,3.033),(103,3.007),(107,2.945),(110,2.885)]
        else:
            timing=[(72,.0),(80,.113),(84,1.114),(88,2.918),(94,3.583),
                    (98,3.617),(103,3.743),(106,3.934),(110,3.511)]
        power(m,*[(f,v*reach*(1.367 if dots else 1.)*(1.379 if j< -2 else 1.)*
            (1.-.947*smooth(93.,99.,f) if j==4 and not i else 1.))for f,v in timing])
        nd=group(('Lower' if i else 'Upper')+' display',(0.,-.176,z),p=body)
        hood=shade(nd,.381 if not i else .431,fall=.117 if not i else .091)
        if -4<=j<=4:hood.data.materials[0]=enamel(j,i)
        if dots:motif.reflector(nd,15,.467,'Unlit cell')
        art=motif.draw(nd,which,j,m,dots,n=15,diam=.369 if dots else .36,w=.47)
        if i and j in (-3,0,2):
            edge=lamp('Matrix test   /   边界 • %+.2d'%j,.473,
                [(72,.0),(86,.0),(89,.041),(93,.079),(95,3.04 if j==-3 else .187),
                 (99,3.041 if j==-3 else .11),(104,.22),(108,.289 if j==2 else .091),(110,.47 if j==2 else .061)])
            motif.probe(nd,j,edge)
        if i and -2<=j<=1:
            bar=lamp('Narrow rule / %+.2d'%j,.064,[(72,.0),(91,.0),(94,.18),(98,.09),(101,.0),(105,.49),(110,.043)])
            rod('Pilot rule',(-.183,-.009,-.177),(.176,-.009,-.177),.0017,bar,10,nd)
        if (i,j) in [(1,0),(0,2),(0,-3)]:
            if j==0:fade=[(96,.0),(97,.093),(98,.179),(99,.391),(100,.664),(101,.733),(102,.507),(103,.785),(104,.883),(106,.762),(108,.748),(110,.747)]
            elif j==2:fade=[(102,.0),(104,.097),(106,.543),(108,.604),(110,.427)]
            else:fade=[(104,.0),(105,.36),(107,.865),(109,1.187),(110,1.181)]
            fx('Flyback %d'%j,'lamp_drags',(0.,-.037,.0),nd,w=.419,h=.393,seed=317+j,lane=j,amount=fade,direction=1. if j!=0 else -1.,pitch=.043)
    return body
def rigging(root):
    section('10    ·    双轨、立杆与吊臂  /  HINGES')
    p=group('Fixed arc   /   主弧轨',p=root)
    strip=lamp('Enamel • rod',1.21,[(72,.748),(78,1.331),(85,2.191),(95,3.352),(103,3.167),(110,3.472)])
    pin_finish()
    holders={j:track(p,j,strip) for j in range(-11,8)}
    for j in range(-11,8):
        for d,m in [(.946,'Machine black'),(1.076,'Machine black')]:
            def point(k):
                yaw=rad(rake(k))
                return V(axis(k))+V((-1.03*sin(yaw),1.03*cos(yaw),d))
            a=point(j);b=point(j+1)
            beam('Suspension rail',a,b,.036,.041,m,.004,p)
            rod('Seat',a,a-V((0.,0.,d-.043)),.017,'Machine black',14,p)
    section('20    ·    前排摆灯  /  FRONT')
    for j in range(-11,8):bearing(holders[j],j)
    section('30    ·    回程信号、折板、套杆  /  RETURNS')
    q=group('Parallel return   /   回程轨',p=root)
    lit=lamp('Walk • return',8.34,[(72,5.98),(83,5.51),(92,4.7),(99,4.63),(110,4.67)])
    lamp('Chrome underarm',.81,[(72,.51),(84,.841),(94,1.718),(101,1.67),(110,1.236)])
    lamp('Return rails',.27,[(72,.373),(83,.684),(94,2.473),(103,2.261),(110,2.286)])
    lamp('Side return',.14,[(72,.065),(80,.17),(86,.436),(92,1.573),(99,1.71),(106,1.51),(110,1.01)])
    return_bank(q,lit,shell,shade)
    section('40    ·    远端天井和挡墙 / WELLS')
    # Small defocused lamps in the far ceiling, seen through the open end.
    skybar=lamp('Ceiling wells',.19,[(72,.018),(85,.05),(93,.064),(110,.043)])
    for i in range(9):
        for j in range(7):
            ball('Walkway cup',(-9.371+i*.449,2.127+j*.23,-.031+.156*i+.031*sin(i*5+j)),.033,skybar,8,p)
    for i in range(20):
        x=-11.2+i*.573
        plate('Ground blind',rounded(.61,2.46,.021,3),.26,'Curtain black',root,(x,4.167,-2.92))

    for i in range(31):
        box('Rear blind',(-14.82+i*.74,5.823,-.86),(.448,.383,5.14),'Curtain black', .031,root)
    bar=lamp('Distant practical',.19,[(72,.037),(85,.121),(93,.183),(110,.244)])
    for i in range(18):
        for j in range(8):
            ball('Bokeh',(-10.539,2.71+.371*i,-.487+.253*j),.051,bar,10,root)
    # A bank of sockets in a much deeper field. Low-power practicals are
    # interrupted by unlit bays and by the fluted duct above the gantry.
    rnd=random.Random(1973)
    for i in range(17):
        for j in range(8):
            if rnd.random()<.163:continue
            v=3.469+.113*i+.164*j
            pos=(-12.967+.265*i,v,.178-.201*j+.122*i)
            ball('Stamped ceiling cup',pos,rnd.uniform(.012,.054),skybar,9,root)
    for i in range(17):
        p=(-10.761+i*.383,2.814+.11*i,-.615+.119*i)
        q=V(p)+V((.514,-.226,1.356))
        rod('Fluted duct',p,q,.041,'Galvanised ridge',16,root)
def lighting():
    # Grazing the bottom of the hoods makes them light up sequentially.
    def edge(n,pos,target,sz,sy,values):
        l=area(n,pos,target,values[0][1],sz,sy)
        power(l,*[(f,q*{'Backlight':.508,'Open end':.497,'Arc below':.443,'Top grazes':.478,
            'Vanishing point':.614,'Centre reflection':.66,'Bevel strip':.479,
            'Return beam':.447,'Backs • lift strip':.615,'Reflected arm':.62,'Clamp polish':.47}.get(n,.91)) for f,q in values]);return l
    edge('Arc below',(-1.111,.24,-1.854),(-1.37,.01,-.471),6.19,.424,
        [(72,2.01),(80,16.6),(86,84.3),(93,159.4),(99,162.7),(104,156.4),(110,137.1)])
    edge('West strip',(-4.63,-.63,-2.817),(-3.47,.547,-.214),3.74,.483,
        [(72,4.37),(85,37.6),(94,112.16),(103,127.16),(110,66.1)])
    edge('Backlight',(-4.43,1.44,-2.046),(-2.341,2.571,.071),5.946,.281,
         [(72,1.33),(85,18.9),(94,62.4),(102,93.12),(110,56.7)])
    edge('Strip over hinges',(-2.156,.197,.831),(-1.414,.0,-.73),8.7,.118,
        [(72,.393),(82,3.74),(87,5.45),(94,9.63),(104,13.6),(110,7.63)])
    edge('Reflected arm',(-.716,-1.591,.278),(-.731,.232,-.716),3.144,.211,
        [(72,.0),(85,.684),(94,2.63),(102,7.47),(110,3.61)])
    edge('Open end',(-7.117,2.128,-1.831),(-3.476,1.247,-.748),3.24,.637,
        [(72,5.41),(85,38.94),(94,119.7),(102,161.3),(110,87.4)])
    edge('Vanishing point',(-3.549,-.337,.19),(-2.23,-.126,-.25),3.09,.146,
        [(72,.15),(82,1.23),(87,4.74),(94,6.83),(104,8.13),(110,9.29)])
    edge('Centre reflection',(-2.22,.637,-1.764),(-1.096,.681,-.821),4.51,.076,
        [(72,.41),(82,2.83),(87,16.74),(94,41.83),(104,57.13),(110,57.29)])
    edge('Return uplight',(-4.41,.789,-1.759),(-4.39,2.153,-1.119),3.48,.136,
        [(72,.37),(82,2.31),(87,7.76),(94,23.83),(104,23.31),(110,34.9)])
    edge('Bevel strip',(-.234,-.188,-1.648),(.357,.481,-.631),4.43,.076,
        [(72,.61),(82,4.83),(87,22.74),(94,43.83),(104,47.13),(110,59.29)])
    edge('Clamp polish',(-1.4,.279,-1.96),(-.45,.651,-.888),4.86,.117,
        [(72,.17),(82,3.13),(87,9.71),(94,48.13),(104,54.73),(110,56.51)])
    edge('Backs • lift strip',(-.311,1.777,-1.625),(-1.438,2.668,-.534),4.611,.409,
        [(72,.087),(80,1.399),(85,26.34),(91,77.33),(96,105.57),(104,126.91),(110,131.3)])
    edge('Return beam',(-2.677,1.044,-1.777),(-2.94,2.329,-.817),4.261,.191,
        [(72,.162),(80,5.75),(86,38.83),(94,95.44),(103,112.35),(110,138.51)])
    edge('West flood',(-5.886,.141,-1.637),(-5.616,2.519,-1.042),3.641,.413,
        [(72,1.83),(78,6.11),(85,24.51),(90,82.4),(94,138.81),(100,139.79),(105,146.1),(110,138.16)])
    edge('Reflected roof',(.316,.031,.776),(.0,-.576,-.761),5.58,.073,
        [(72,.0),(81,.077),(85,.631),(88,.431),(94,2.173),(100,4.36),(105,3.11),(110,.66)])
    edge('Pocket rim',(2.731,.643,-.012),(1.918,1.432,-.424),3.11,.062,
        [(72,.1),(78,.171),(85,.433),(93,.863),(101,2.92),(105,2.03),(110,.77)])
    edge('Rear nib',(3.14,1.829,-1.439),(2.125,2.653,-.671),3.613,.148,
        [(72,.09),(80,.39),(86,4.274),(94,12.43),(102,9.316),(110,12.29)])
    edge('Far light',(-9.6,1.377,-.317),(-10.216,2.839,.147),3.13,.311,
        [(72,2.14),(78,5.61),(85,18.51),(95,14.78),(104,8.84),(110,8.31)])
    edge('Rollers • retorno',(-2.416,.681,-1.756),(-2.44,1.711,-.816),4.612,.051,
        [(72,11.61),(78,13.68),(82,10.86),(85,8.83),(90,2.11),(94,.19),(110,.0)])
    edge('Top grazes',(-.81,.061,.013),(-.354,-.347,-.571),5.77,.143,
        [(72,.31),(82,2.67),(88,4.34),(94,8.61),(104,11.13),(110,9.21)])
def walk_array():
    s=rig('02  •  行人信号阵列',72,110,112,.00191)
    s['glare']=.91;s['vignette']=.276;s['contrast']=1.384;s['grain']=.817
    s.render.motion_blur_shutter=.093;s.render.filter_size=1.09
    s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.029
    for f,t in [(72,'Return'),(79,'Outline'),(86,'Crown'),(91,'Drop'),(94,'Cross'),(100,'Flyback'),(106,'Stand')]:
        mark(f,t)
    inks()
    root=group('Crossing   /   总控')
    rigging(root);lighting();dolly()
    board('Relay cabinet','walk_lens',.5,.5,hot=.761,feather=.0034,soft=.316,seed=739,
        amount=[(72,.219),(85,.459),(94,.913),(101,1.051),(110,.81)])
    finish(frame=94)
