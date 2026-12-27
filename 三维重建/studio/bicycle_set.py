"""Wide set for the suspended bicycle assembly. One animated root per cycle.
Every bicycle, sign, lamp, stair, route and scan annotation has a separate transform.
"""
from rig import *
import math
# Local mounts in metres, angles in degrees, length, handlebar steering angle.
# Chassis 0 stays on its original pivot (rear wheel to the pavement).
MOUNTS={
 1:(.526,-1.503,.937,-4,8,-55,1.193,-25),
 2:(.374,.771,1.852,47,-123,43,.887,13),
 3:(.204,.211,1.861,-9,-69,-41,1.047,-27),
 4:(.649,-1.107,1.922,-32,-123,49,.911,-28),
 5:(.633,-1.554,2.069,-22,-33,53,.926,-13),
 6:(-.451,.737,2.559,18,-61,-34,.91,-16),
 7:(1.181,-.223,2.261,-9,9,27,.931,-3),
 8:(-.842,-.86,2.038,37,12,-26,.954,-17),
 9:(-1.064,.089,1.839,-14,6,27,1.076,16),
 10:(1.386,.132,2.771,-9,9,-19,1.071,-3),
 11:(-.14,-1.311,2.551,18,-8,151,1.041,11),
 12:(-.39,.546,2.834,-41,102,-45,.956,13),
 13:(-.891,-1.39,2.582,33,-72,-18,.821,31),
 14:(-1.01,-.433,2.811,-9,-28,111,.943,-11),
 15:(-.116,-.714,3.128,-13,48,31,.974,7),
 16:(.474,.426,3.275,-6,14,-14,1.,-7),
 17:(.764,.682,3.113,-20,-28,171,.928,26),
 18:(-.643,1.017,3.228,13,83,-47,1.094,14),
 19:(-.897,.349,3.381,16,-26,18,.907,16),
 20:(-1.063,-.11,3.647,6,-46,-62,1.108,-9),
 21:(-.332,-.734,3.928,27,21,44,1.061,17),
 22:(.114,-1.257,3.783,-21,-47,-57,1.016,13),
 23:(.651,.171,3.887,-16,16,-53,.867,-26),
 24:(-.61,-.667,3.982,11,-18,62,.913,12),
 25:(-.476,.581,4.168,37,-11,136,.914,-9),
 26:(-.117,-.366,4.198,-53,-18,146,.758,6)}
def reset_wide(axis,bikes,signs,mode):
    axis.animation_data_clear()
    rotate(axis,(887,(-1.31,2.599,-8.81)),(904,(-.154,1.796,-4.671)),(919,(.33,.891,-1.217)),(940,(.21,-.016,1.823)),(971,(-.17,-.911,7.117)),(977,(-.17,-.916,7.119)))
    for i,(x,y,z,rx,ry,rz,k,t) in MOUNTS.items():
        o=bikes[i].chassis;steer=bikes[i].handle
        o.animation_data_clear();steer.animation_data_clear()
        if z>3.22:
            z=3.121+(z-3.22)*.864;k*=.894
            if i in (23,16):z+=.168
            x-=.14*max(0.,z-3.54)
        o.location=(x,y,z);o.scale=(k,k,k)
        if i in (1,4,7,10,20,23):
            for sub in o.children_recursive:
                if sub.name.startswith('Basket /'):
                    for ch in sub.children_recursive:ch.hide_render=True
        for f in (887,901,920,938,957,976):
            m=i*1.117+f*.064;a=.457 if i<4 else .941
            rotate(o,(f,(rx+a*math.sin(m),ry+1.163*a*math.cos(m+1.8),rz+1.349*a*math.cos(m))))
            rotate(steer,(f,(0,0,t+2.1*a*math.sin(m*1.38))))
    section('19    ·    外圈剪影与撑脚')
    a,t,fw,rw,cr=__import__('pedal').bike('28   /   侧翼公路车',(-1.013,-.177,2.162),(16,-11,11),bikes[0].chassis.parent,idx=6,fancy=True,speed=1.49)
    rotate(t,(891,(0,0,-31)),(921,(0,0,-22)),(974,(0,0,-12)))
    a.scale=(1.079,1.079,1.079)
    # The visible diagonal bicycle has its own brake levers, handle and cable.
    b,t,fw,rw,cr=__import__('pedal').bike('29   /   左上侧轮',(-1.096,.531,2.711),(18,-42,174),bikes[0].chassis.parent,idx=8,fancy=True,speed=-1.96)
    rotate(t,(891,(0,0,4)),(923,(0,0,14)),(974,(0,0,3)))
    b.scale=(.996,.996,.996)
    curve('Lower gear prop',[(.017,-.051,.137),(.084,.013,.017),(.25,.041,.016),(.336,.063,.089),(.237,.073,.221)],.0117,ALLOY,axis,res=3,soft=True)
    section('20   ·   街灯与台阶改造')
    for i,s in enumerate(signs):
        sg=i*2-1
        s.parent.location.x=-4.269 if i==0 else 5.124
        s.parent.location.y=-.668
        s.parent.scale=(.921,.956,.947)
        s.location.z=4.243
        s.location.x=-sg*.497
        s.rotation_euler=angles((9,-sg*19,sg*42))
        rod('Cross arm',(.437*sg,.0,.417),(-.279*sg,0,.191),.021,ALLOY,12,s)
        rod('Hook',(-sg*.417,.0,.183),(-sg*.211,.0,.466),.011,STEEL,10,s)
        if not i:
            for ch in s.parent.children:
                if ch.type=='FONT' and ch.data.body=='3':ch.data.body='@';ch.data.size*=.961
            for k in range(3):
                x=.278+.212*(k-1)
                o=group('Travel displays  '+str(k),(x,0,-.292),p=s)
                box('LED bank',(0,0,0),(.217,.271,.231),BLACK,.031,o)
                rim('Edge',(0,-.143,0),.208,.216,.033,.009,STEEL,o)
                m=emit('Lane '+str(k),1.1,.71)
                power(m,(891,.183),(901,.124),(906,7.6),(914,8.27),(920,5.16),(929,1.861),(947,.139),(974,3.171))
                for leg in [-1,1]:
                    for step in range(6):
                        x0=leg*step*.011
                        z0=-.078+step*.013
                        cyl('Lane pixel',(x0,-.148,z0),.007,.013,m,10,o,(90,0,0))
                for step in range(8):cyl('Lane bar',(0,-.152,.064-step*.013),.007,.013,m,10,o,(90,0,0))
        else:
            q=group('Call box',(-.037,-.097,1.861),p=s.parent)
            u=emit('Intercom highlight',1.57,.716)
            box('Lit edge',(-.134,-.226,.017),(.103,.164,.647),u,.003,q)
            for j in range(9):
                for k in range(3):
                    x=(k-1)*.084
                    box('Button rim',(x,-.157,j*.072-.206),(.073,.032,.058),ALLOY,.002,q)
                    box('Recess',(x,-.187,j*.072-.206),(.063,.032,.047),BLACK,.004,q)
    # Preserve the live geometry, only remount the flights on flatter anchors.
    for i,s in enumerate([-1,1]):
        t=bpy.data.objects['左踏步' if i==0 else '右踏步']
        t.scale=(1.116,.864,.826)
        t.location.x=-3.327 if i==0 else 3.017
        t.location.y=-.274
        for child in t.children:
            if child.name.startswith('Baluster') and child.location.x*s<.07:child.location.x-=s*.079
            if child.name.startswith(('Baluster','Secondary','Return rail','Flange')) and child.location.y>0:
                child.hide_render=True
            if child.type=='CURVE':
                if child.data.splines:
                    sp=child.data.splines[0]
                    controls=sp.bezier_points if sp.type=='BEZIER' else sp.points
                    if len(controls)>0 and controls[0].co.y>.25:child.hide_render=True
                if child.name.startswith('Secondary'):child.hide_render=True
            if child.name.startswith('Return rail'):
                child.location.z+=.013
            if child.name.startswith('Plaque') or child.name.startswith('Paste-up'):
                child.location.x+=.31
                child.location.z+=.124
    for obj in list(bpy.data.objects):
        if obj.name.startswith(('Rear wall','Cap.')):
            if obj.location.y>4.518:obj.location.z-=.651
        if obj.name.startswith('Chainlink'):obj.scale.z=.482
        if obj.name.startswith('Rail') and obj.parent is None and obj.type=='CURVE':obj.hide_render=True
        if obj.name.startswith('Far light pole'):
            obj.location.x=-2.614 if obj.location.x<0 else 3.443
            obj.scale.z=.729 if obj.location.x<0 else .871
        if obj.name.startswith('Bike stand'):obj.scale.z=.212
    q=group('Left stop',(-2.261,2.464,.531))
    plate('Stop plate',[(.188*cos(i*TAU/8+TAU/16),.188*sin(i*TAU/8+TAU/16)) for i in range(8)],.024,DARK,q)
    box('Stop bar',(0,-.017,0),(.287,.017,.046),ALLOY,.006,q)
    for i,label in enumerate(['DO  NOT','STOP']):type3('Stencil',label,(0,-.021,.063-.139*i),.044,'Bone','FiraSans-Bold',q)
    section('21    ·    低位反光线')
    edge=emit('Wear strip',.294,.436)
    for i in range(6):
        x=-4.944+i*.198
        for z in [1,-1]:
            beam('Exit marker',(x,-2.191,.223),(x-.131,-2.191,.224+z*.179),.084,.021,edge)
    # Recessed drainage lip and concrete aggregate.
    p=group('后槽',(-.816,2.461,.081))
    box('Grating',(0,0,.063),(3.991,.456,.104),BLACK,.011,p)
    for j in range(66):box('Cast flange',(-1.926+.059*j,0,.137),(.026,.411,.018),IRON,.002,p)
    for j in range(3):box('Drain tie',(0,.203-.197*j,.139),(3.991,.016,.024),ALLOY,.003,p)
    av=group('Right empty pole',(3.881,2.681,0))
    cyl('Post',(0,0,1.401),.022,2.802,STEEL,18,av)
    cyl('Shoe',(0,0,.131),.066,.26,ALLOY,16,av)
    for j in range(8):torus('Clamp',(0,0,.341+.297*j),.023,.005,ALU,18,av)
    q=group('Vent railing',(-1.384,2.683,0))
    for z in [.021,.117,.409,.556]:
        curve('Handrail',[(-1.72,.0,z),(-.724,.0,z+.552),(-.256,.0,z+.552),(-.157,0,.044)],.0112,ALU,q,res=2,soft=False)
    mesh('Behind rails',[(-1.712,.091,0),(-1.712,.091,.161),(-.633,.097,.759),(-.207,.091,.761),(-.14,.091,.024)],[(0,1,2,3,4)],BLACK,q)
    black=mat('Shadow on spokes',.047,.837,.533,.007,87.,grain=.199)
    for i in (2,5,7,10,11,15,17,16,22,23):
        for o in bikes[i].chassis.children_recursive:
            if o.name.startswith(('32 ×','Nipples','Reflective bead','Double walled rim')) and o.type in ('CURVE','MESH'):
                o.data=o.data.copy();o.data.materials[0]=black
    # Small retroreflective fittings catch light on the chassis.
    mm=emit('Lower rim',.144,.171,.31,.417)
    if hasattr(mm.cycles,'emission_sampling'):mm.cycles.emission_sampling='NONE'
    for b in (bikes[1].front,bikes[1].rear,bikes[0].rear):
        for o in b.children:
            if o.name.startswith(('32 × crossed spokes','Double walled rim')):o.data=o.data.copy();o.data.materials[0]=mm
    power(mm,(891,.28),(900,.29),(904,.126),(910,.072),(916,.037),(918,.071),(919,.157),(948,.167),(974,.173))
    for no,b in enumerate(bikes):
        if no%2==1 or no in (6,8,14,20,24):
            c=emit('Catch / %02d'%no,.368,.511,.204,.381)
            amp=1.08 if no>8 else .713
            power(c,(891,.341*amp),(915,.271*amp),(923,.363*amp),(939,.417*amp),(967,.84*amp),(974,.873*amp))
            for sg in [-1,1]:
                box('Flash on grip',(.343,sg*.266,.832),(.027,.03,.026),c,.006,b.chassis)
                ball('Hub stud',(0,.076*sg,0),.012,c,10,b.rear)
    area('Fender chrome',(-1.03,-1.032,.627),(-.572,-.514,.449),10.67,.069,.037)
    area('Silver edge above left',(-1.943,-1.184,3.188),(-1.841,-.713,2.771),7.91,.027,.171)
    diff=emit('Marker on left',.081,.727,.376,.067)
    power(diff,(887,0.),(901,.0),(907,.03),(912,.027),(914,2.741),(918,2.367),(923,.887),(946,1.617),(974,1.988))
    for s in signs[0].parent.children:
        if s.type=='FONT' and s.data.body=='@':
            s.data.materials[0]=diff;s.data.size*=1.047
        if s.type=='FONT' and s.data.body=='10  AV':s.data.materials[0]=IRON if not isinstance(IRON,str) else material(IRON)
    block=group('Lamp chimney',(.463,.071,2.379),p=signs[0].parent)
    if mode!=27:
        for i in range(6):
            box('Lane assembly rim',(.076,-.119,-.264+.119*i),(.052,.083,.02),STEEL,.002,block)
        area('Ramp sunlight',(-3.931,.767,.312),(-2.301,-.122,.026),18.17,1.782,.016)
        area('Landing centre',(.241,.281,.446),(-.296,-.169,.003),17.,3.621,.073)
        area('Floor  /  R',(2.272,-1.151,.514),(.63,-.761,.023),21.,.716,.081)
        area('Posts on the left',(-3.927,-.934,4.091),(-4.261,-.617,3.579),43.,.033,1.177)
        area('Return on the left',(-3.777,-2.217,.71),(-3.327,-1.971,.491),7.6,.027,.583)
        area('Right corner lip',(3.124,-2.456,.611),(3.61,-2.071,.427),31.,.039,.637)
        area('Call box reflection',(4.845,-1.647,.611),(4.238,-2.084,.154),14.,.043,.614)
        spot('Lamp body',(-3.716,-1.41,2.741),(-4.19,-.741,3.241),18.,33,.077,.821)
        cyl('Pole reflection',(-.029,-.029,3.513),.0339,1.463,STEEL,13,signs[0].parent)
    q=emit('Specular on curb',.337,.284,.421,.617)
    for o in bpy.data.objects['右踏步'].children:
        if o.name.startswith('Tread lip'):
            o.data=o.data.copy();o.data.materials[0]=q
        if o.name.startswith('Stair'):
            z=o.dimensions.z
            box('Weather strip',(o.location.x,-2.09,z-.027),(.313,.031,.032),q,.002,o.parent)
    if mode!=27:
        for y in [-1.71,-1.21,-.81]:
            area('Kerb reflection',(-1.19,y,.198),(.073,y+.027,.01),24.21,2.191,.039)
        area('Stair return',(-3.421,-.349,.319),(-3.391,-1.847,.381),5.17,.05,.019)
        for i,sg in enumerate([-1,1]):
            r=bpy.data.objects['左踏步' if i==0 else '右踏步']
            for x,z in [(-.417,.027),(.146,.165),(1.104,.707),(2.671,1.436)]:
                rod('Bannister rim',(x*sg-.019,-1.969,z+.011),(x*sg-.019,-1.969,z+.591),.0035,q,9,r)
    if mode in (26,27):
        # At the first reveal the tall outer flight is closer to the moving lens.
        for i,sg in enumerate([-1,1]):
            r=bpy.data.objects['左踏步' if i==0 else '右踏步']
            sh=tuple(r.scale);lo=tuple(r.location)
            scale(r,(891,(1.049,.829,.847)),(900,(1.071,.84,.832)),(917,sh))
            loc(r,(891,(lo[0]-.221*sg,-.461,.0)),(900,(lo[0]-.147*sg,-.528,.0)),(917,lo))
            g=signs[i].parent
            a=tuple(g.location)
            loc(g,(891,(a[0]-.226*sg,-.188,.0)),(898,(a[0]-.238*sg,-.614,.0)),(908,(a[0]-.55*sg,-.488,-.21)),(914,(a[0]-.561*sg,-.431,-.267)),(919,a))
        if mode==27:
            sp=spot('Last light on steps',(3.791,-3.751,2.11),(3.767,-2.107,.386),893.,45,.031,.79)
            power(sp,(901,719),(902,160),(907,31),(912,.061))
        if mode==26:
            spot('Steps in fog',(3.791,-3.751,2.11),(3.767,-2.106,.386),167.,45,.031,.79)
    return bikes

def stair_shading(mode):
    # Flags are controlled as lamp groups; their values stay editable in light data.
    for lamp in bpy.data.lights:
        n=lamp.name
        if n.startswith(('Left stair','Step light','Steep edge','Right edge','Front silver','Front stripe','Blue bounce','Landing key','Lower landing','Front silver','Turn rail','Dawn landing','Thin horizontal','Left markers','Upper left kicker')):lamp.energy*=.28
        if n.startswith(('Front streak','Wardrobe rim','Fly left','Marker on right')):lamp.energy*=.612
        if n.startswith(('Upper carriage','Strip across handlebars','Rim of rear wheel')):lamp.energy*=1.73
        if mode==27:
            if n.startswith(('Press','Left stair','Step','Lower','Grating','Stair','Tight','Wardrobe','Right stairs','Light pole','Low backlight','Signal head','Traffic rim','Marquee','Marker')):lamp.energy*=.086
    for n in ['Spun alloy','Polished spokes','Graphite','Commuter','Carrier','Burnished paint','Satin paint','Bicycle hub','Saddle']:
        for node in material(n).node_tree.nodes:
            if node.type=='VALUE' and node.label.startswith('Bounce'):node.outputs[0].default_value*=2.218 if mode==27 else 1.409
    m=material('Lower landing');b=bsdf(m)
    b.inputs['Metallic'].default_value=.036
    b.inputs['Roughness'].default_value=.516
    if mode!=27:
        area('Handle key',(-1.846,-1.178,5.131),(-1.086,-.534,3.716),91,.047,.143)
        area('Bell kick',(-1.307,-2.576,3.738),(-.971,-.8,2.97),36,.083,.062)
        c=area('Passing light',(-2.672,-1.713,4.783),(-.636,-.728,3.752),174,.167,.091)
        power(c,(891,112),(919,19),(935,73),(946,291),(967,496),(974,491))
        spot('Wheel glint',(-1.173,-2.037,1.119),(-.38,-.457,.491),113,36,.039,.529)
        area('Right return',(.776,-1.214,.448),(.41,-1.477,1.138),2.89,.056,.183)
        area('Pavement softbox',(1.261,2.317,.837),(.157,-.281,.013),14.9,3.781,.064)
    side=mat('Riservoid',.005,.028,.626,.182,12.,grain=.756)
    for o in bpy.data.objects['左踏步'].children:
        if o.type=='MESH' and o.name.startswith(('Stair','Grip strip')):o.data=o.data.copy();o.data.materials[0]=side

def annotation(bikes,signs,mode):
    # Every route terminus is linked to a projected scene anchor.
    # The HUD switch-off at 974 deliberately leaves the last frame clean.
    section('28   ·   台阶识别')
    def off(seq):return list(seq)+[(973,seq[-1][1]),(974,0.)]
    st=off([(890,.0),(893,.337),(896,.237),(903,.718),(917,.751),(939,.709),(953,.847)])
    lm=off([(891,0.),(895,.117),(900,.444),(909,.743),(918,.791),(927,.616),(940,.758)])
    warn=off([(895,.0),(905,.01),(908,.401),(911,.781),(914,.652),(917,.837),(923,.717),(942,.846)])
    tri=off([(906,.0),(910,.136),(912,.911),(916,.776),(946,.851)])
    for j,(x,name,sgn) in enumerate([(-2.06,'VALLÉE',-1),(2.421,'DUHAMEL',1)]):
        attach=group(name+' / 姓名位置',(x,-.354,1.792),c=G.fx)
        timed=off([(896,.0),(899,.357),(901,.764),(905,.961),(913,.917),(919,.781),(925,.973)]) if not j else off([(918,0.),(919,.576),(921,.957),(924,.898),(944,.981)])
        jit=[(895,.71),(899,1.113),(902,1.112),(905,.716),(908,.061),(910,.002)] if not j else [(918,.934),(920,.723),(925,.327),(931,.134),(934,0.)]
        if not j:
            loc(attach,(891,(-2.352,-.354,1.792)),(900,(-2.327,-.354,1.726)),(906,(-2.27,-.354,1.951)),(918,(-2.13,-.354,1.773)),(949,(-2.041,-.354,1.786)),(974,(-2.017,-.354,1.821)))
        fx(name,'credit',(0,0,0),attach,name_a=name if not j else '',name_b=name if j else '',amount=timed,font_h=[(897,.0241),(905,.0231),(919,.01786),(949,.01811),(974,.01794)],aspect=.728 if j else .673,tracking=.178,glitch=jit,register=0.)
        x0=-.361 if j==0 else -.453
        ref=fx('Stair ident / '+str(j),'plot',((-2.859 if not j else 2.323),-.723,1.019 if j==0 else .439),mode=2,corner=2 if not j else 1,width=69.57 if j else 61.91,ink=2,amount=st,label='STAIRS_00' if j else '',size=11.611,ghost=[(899,.0),(909,.249),(911,.881),(912,.611),(915,0.)],state=[(900,1.),(905,-1.),(915,-1.),(918,1.)] if j==0 else [(905,1.),(910,.61),(914,-1.),(916,1.)])
        loc(ref,(896,((-2.916 if not j else 2.313),-.723,1.041 if not j else .337)),(913,((-2.939 if not j else 2.227),-.723,.99 if not j else .435)),(949,((-2.783 if not j else 2.36),-.723,.946 if not j else .429)))
        a=fx('Cursor  '+name,'plot',(x0,0,-.153),attach,mode=5,ink=2,width=8.771,length=114. if j==0 else 186.,amount=timed)
        line=fx('Travel / '+name,'route',(x0,0,-.153),attach,b_x=0.,b_y=0.,b_z=0.,gain=1.253,ink=2,amount=timed,travel=[(900+j*17,.039),(908+j*14,1.)])
        if j==0:line['link_to']=ref
        else:line['b_x']=2.974;line['b_y']=-1.263;line['b_z']=.593
        # Two independent signal heads. Lighting and depth of field never scale these marks.
        fx('Traffic head '+str(j),'plot',(-sgn*.231,-.017,-.174),signs[j],mode=2,width=84.,corner=6 if not j else 3,ink=2,amount=lm,label='TRFC.LIGHTS.0'+str(j*2),size=10.821,state=[(893,.1),(898,.2),(908,-1. if j else 1.),(919,-1. if j else 1.),(929,.0)])
        x2=(-3.678 if not j else 4.653)
        warn1=off([(915,.0),(920,.0),(933,.024),(938,.874),(944,.863)]) if j else warn
        fx('Prediction fail  %d'%j,'plot',(x2,-.941,2.481 if not j else 2.242),mode=3,ink=1,width=24.399,amount=warn1)
        p=fx('Selection cursor '+str(j),'plot',(-4.008 if j==0 else 4.48,-.294,1.595 if j==0 else 1.633),mode=4,ink=2,width=14.321,count=1,amount=tri)
        custom(p,'count',(908,1.),(912,3.),(923,3.),(931,1.),(947,1.))
        fx('Lower cursor  '+str(j),'plot',(3.78 if j else -3.404,-1.041,1.417 if j else 1.281),mode=4,ink=2,width=7.617,count=1,amount=tri)
    fx('Stairs A','plot',(-3.32,-.821,1.239),mode=2,width=88.3,corner=5,ink=2,amount=st,label='.STAIRS_XX',inside=1,size=11.44)
    fx('Stairs B','plot',(-2.061,-1.029,.301),mode=2,width=69.41,corner=4,ink=1,amount=st,label='STAIRS_02',size=11.571)
    fx('Point A • green','plot',(-2.361,-1.027,.517),mode=3,width=13.13,cross=0,ink=2,amount=tri)
    m=fx('Down cursor','plot',(2.764,-1.407,.937),mode=4,width=13.97,count=3,ink=2,amount=tri)
    custom(m,'count',(912,1.),(921,3.),(936,3.),(951,1.),(974,1.))
    fx('Track down','plot',(2.764,-1.407,.941),mode=2,width=69.817,corner=0,ink=2,amount=off([(910,.0),(919,.0),(934,.49),(944,.866),(949,.551)]))
    if mode==28:return
    section('30   ·   交叉检测')
    # The two quiet micrographic ellipses are cut at their ends, not full bull's-eyes.
    for j,(x,z,r,a,b) in enumerate([(-.87,3.021,417,107,301),(-.679,2.779,263,12,203),(.669,1.967,449,-24,57),(-.459,3.741,354,-44,34)]):
        fx('Sweep %02d'%j,'plot',(x,-1.131,z),mode=1,width=r,start=a,end=b,travel=[(891,.294),(899,.713),(905,.947),(915,1.)],ink=0,amount=[(890,.0),(891,.171),(903,.253),(913,.421),(918,.442)])
    for j,(x,z,sz,cap) in enumerate([(-1.079,2.89,18.6,'UNLIC3NS3D_XX'),(1.087,2.153,16.7,'FX_PASS'),(-.139,1.966,8.01,'UNLIC3NS3D_XX'),(.061,3.354,7.53,'UNLIC3NS3D_XX'),(1.047,1.251,9.161,'FX_PASS')]):
        t=fx('Ribbon  '+str(j),'plot',(x,-1.087,z),mode=0,label=cap,size=sz,aspect=.668 if j%2==0 else .839,spacing=.051 if cap.startswith('U') else .143,amount=[(890,.0),(891,.921),(904,.947),(918,.914)])
        if j<2:
            loc(t,*([(891,(-.764,-1.419,3.036)),(895,(-.941,-1.29,2.974)),(900,(-1.19,-1.131,2.931)),(909,(-1.437,-1.114,3.094)),(918,(-1.466,-1.101,3.013))] if not j else [(891,(1.417,-1.481,2.134)),(895,(1.239,-1.376,2.126)),(900,(1.133,-1.133,2.17)),(909,(1.041,-1.119,2.261)),(918,(.891,-1.119,2.117))]))
        scale(t,(891,1.136),(900,1.038),(914,.951),(918,.913))
    for j,(x,z,kind,w,angle) in enumerate([(-.076,2.458,6,39.2,43),(.747,1.873,8,23.21,0),(-.887,3.469,7,47.,0),(.371,3.211,7,31.,0)]):
        d=fx('Scanner  '+str(j),'plot',(x,-1.114,z),mode=kind,width=w,angle=angle,label='CNS',amount=[(891,.766),(902,.86),(908,.94),(918,.87)])
        if kind==6:custom(d,'angle',(891,0.),(899,7.),(906,44.),(912,46.),(918,51.))
