"""37 / return side of the mast, nickel channels, reflected bars and lamp boxes."""
from tower_mast import *
def lit(n,points,c=.284,r=.236):
    m=emit(n,0.,c,r,.671)
    power(m,*points)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return m
def pillar(mast):
    section('14    ·    旋转滑套的背光面')
    # Bright chamfers occupy a portion of the same revolving channel.
    rail=group('偏心滑套',p=mast,sz=.134)
    for f,x,a in [(1186,44,-34),(1192,59,-32),(1199,76,-21),(1206,92,-15),(1214,102,-3),(1220,121,14),(1226,107,22),(1234,92,38),(1241,81,49),(1253,72,58)]:
        loc(rail,(f,stroke(x,-74.,-344.)))
        rotate(rail,(f,(0,0,a)))
    rim0=lit('冷拉钢板  /  亮边',[(1186,.081),(1193,.238),(1198,.741),(1204,1.441),(1211,1.497),(1222,.548),(1231,2.162),(1244,1.73),(1253,.584)])
    alum=lit('冷拉钢板  /  槽面',[(1186,.029),(1193,.084),(1198,.219),(1204,.448),(1211,.811),(1221,.486),(1236,.847),(1253,.916)])
    mirror=lit('冷拉钢板  /  折面',[(1186,.016),(1195,.031),(1204,.058),(1217,.031),(1221,.23),(1229,.778),(1236,.797),(1253,1.018)])
    box('六角套底座',(0,.061,0),(.212,.14,2.193),CASE,.008,rail)
    box('折光型材',(-.06,-.032,.245),(.043,.071,.389),alum,.002,rail,rot=(0,0,22))
    box('折面',(.001,-.031,.236),(.058,.053,.406),mirror,.001,rail)
    box('镀镍翻边',(-.017,-.069,.245),(.025,.01,.479),rim0,.0021,rail)
    box('截面',(-.007,-.042,-.62),(.156,.061,.082),alum,.004,rail)
    box('下沿',(.013,-.079,-.672),(.178,.011,.014),EDGE,.001,rail)
    for i in range(7):
        z=.901-i*.347
        rod('横销',(-.293,.014,z),(.116,.007,z),.016,CASE,10,rail)
        cyl('螺栓',(-.057,-.082,z),.009,.009,CASE,7,rail,(90,0,0))
        box('机架',(.095,-.007,z),(.061,.174,.057),LUG,.0036,rail)
    # Collar highlights pass behind the crossing blades, allowing real occlusions.
    skew=lit('导条  /  掠光',[(1186,.092),(1193,.293),(1196,.658),(1204,1.165),(1211,1.282),(1221,2.327),(1237,2.196),(1253,2.23)])
    ret=group('反向立轨',p=mast,sz=.096)
    for k,x,phi in [(1186,-22,41),(1198,-42,62),(1207,-63,78),(1215,-68,95),(1222,-63,118),(1233,-38,143),(1253,-20,161)]:
        loc(ret,(k,stroke(x*.581,-15,-31)))
        rotate(ret,(k,(0,0,phi)))
    cyl('立轨',(.038,0,0),.053,4.614,ZINC,12,ret)
    for i in range(8):
        z=1.883-.546*i
        b=group('推杆 '+str(i+1),(0,0,z),p=ret,rot=(0,0,3.*i))
        box('U 型箍',(0,.018,0),(.132,.067,.351),skew,.008,b)
        box('凹面',(0,-.017,.009),(.108,.017,.409),LUG,.004,b)
        rod('斜撑',(-.117,.091,-.239),(.132,-.081,.056),.029,CASE,11,b)
    # Faceted binder below the rotating lamps. Its polished wire is seen
    # through the spaces between the passing vanes.
    foot=lit('检修竖槽',[(1186,.041),(1197,.133),(1204,.34),(1217,.54),(1236,1.624),(1253,1.461)])
    g=group('背牌柱  /  导向锁',p=mast,sz=.069)
    for f,x,y,z in [(1186,-57.,-37.,167.),(1199,-38.,-59.,117.),(1211,-28.,-66.,128.),(1229,-31.,-63.,114.),(1253,-27.,-45.,143.)]:
        loc(g,(f,stroke(x,y,z)))
        rotate(g,(f,(0.,2.5,-33.+(f-1186)*.91)))
    cyl('分接柱',(0,0,0),.052,1.917,foot,9,g)
    box('背夹',(0.,-.054,.004),(.042,.011,1.903),CASE,.001,g)
    for i in range(5):
        z=.876-.434*i
        cyl('束箍',(.0,.002,z),.068,.067,LUG,12,g,b=.004)
        rod('活动梢',(.036,.037,z),(.106,-.07,z+.046),.016,STEEL,11,g)
    # Thin wire edge catches the moving key as the tower revolves.
    hair=lit('立轨锁舌  /  反白',[(1186,.591),(1191,1.974),(1197,2.51),(1204,.491),(1216,.548),(1227,.303),(1247,.716)])
    for j in range(3):
        o=group('档片 '+str(j+1),p=mast,sz=.074)
        for k,x,z in [(1186,141,86),(1192,130,95),(1197,146,103),(1203,124,127),(1216,87,63),(1228,78,21),(1253,92,44)]:
            loc(o,(k,stroke(x+136*j,-141+j*58,z+74*j)))
        box('插座',(-.047,.036,0),(.101,.069,.29),LUG,.009,o)
        box('卡舌',(0.,0.,0.),(.0073-.001*j,.011,.216),hair if j==0 else EDGE,.00051,o)
def return_lights(mast):
    section('15    ·    立轨旁的反向信号灯')
    rack=group('后列信号灯  /  蜗杆',p=mast,sz=.156)
    # First specular reflection on the two housings comes before the rear LEDs.
    for k,x,z,a in [(1186,87,-242,-29),(1193,97,-264,-19),(1201,112,-268,-17),(1209,132,-264,-9),
                    (1216,156,-312,2),(1224,166,-384,5.1),(1238,151,-397,8.2),(1253,139,-406,10.)]:
        loc(rack,(k,stroke(x,-48,z)))
        rotate(rack,(k,(0,0,a)))
    shield=lit('回头灯  /  哑光铁壳',[(1186,.004),(1193,.012),(1199,.021),(1205,.008),(1215,.006),(1225,.009),(1240,.013),(1253,.021)],.071,.546)
    warm=lit('回头灯  /  反光珠',[(1186,.012),(1196,.016),(1208,.014),(1220,.034),(1225,.081),(1231,.438),(1237,.937),(1253,1.811)])
    line=lit('回头灯  /  外缘',[(1186,.228),(1190,1.411),(1196,.35),(1205,.241),(1212,.527),(1216,1.416),(1220,.472),(1223,.17),(1229,.091),(1234,.214),(1240,.109),(1253,.009)])
    apron=lit('回头灯  /  散射层',[(1186,.016),(1213,.021),(1222,.024),(1233,.13),(1240,.223),(1253,.53)])
    mat('回头灯  /  低光边',.104,.703,.491,.056,47.,grain=.771)
    top=lit('斜上方的信号灯',[(1186,.001),(1206,.003),(1215,.039),(1220,.354),(1233,.636),(1253,.869)])
    rod('立管',(-.1,.14,-.98),(-.1,.14,.74),.032,CASE,16,rack)
    for i in range(4):
        z=-i*.298
        box('方灯盒',(-.014,.039,z),(.227,.339,.291),shield,.021,rack)
        cyl('外环',(.106,-.032,z),.141,.119,'回头灯  /  低光边',26,rack,(0,90,0),.008)
        short=group('侧向喇叭口',(.148,-.032,z),(-3,0,80.),rack)
        sleeve=cowl(short);sleeve.scale=(.879,.818,.899)
        cyl('黑玻璃',(0.,.006,0.),.125,.009,BLACK,28,short,(90.,0.,0.))
        if i in (1,2,3):
            # Rolled lip of the return hood. The trim follows the same bowed
            # spur as the shell and has a separate narrow specular return.
            def flange(t):
                x,v=cos(t),sin(t)
                old=.273*min(1.,max(.26,.66+.68*v+.15*x*x))
                k=smooth(.731,.943,-x)
                new=.287-.119*(v-.038)**2
                return old+(new-old)*k
            sleeve.scale.y=.965
            for d0 in range(64):
                h=flange(math.tau*d0/64.)
                for ix in (1,2,3,4):
                    sleeve.data.vertices[d0*6+ix].co.y=-h+(.009 if ix in (1,4) else 0.)
            sleeve.data.update()
            arc=[]
            for span in range(21):
                t=rad(162.+span*1.927);x,z1=cos(t),sin(t)
                arc.append((.136*x,-.007-.969*flange(t),.1385*z1))
            curve('侧檐切线',arc,.0027,line if i==2 else shield,short,soft=True)
        if i==0:
            # Studs lie directly on the curved wall of the visor. Heights are
            # evaluated from the same cross-section as the cowl.
            p=group('反光阵列',p=short,sz=.037)
            p.scale=sleeve.scale
            vs=[];quads=[]
            for j in range(17):
                for k in range(17):
                    a=rad(132.+j*6.)
                    depth=.014+(k+.5*(j%2))*.01491
                    radius=.155
                    if depth>=.273*min(1.,max(.26,.66+.68*sin(a)+.15*cos(a)**2))-.012:continue
                    if abs(j-8)*.016>.063+(.21-depth)*.22:continue
                    o=len(vs)
                    for h in range(8):
                        u=math.tau*h/8
                        t=a+.048*cos(u)
                        vs.append((radius*cos(t),-.007-depth+.00719*sin(u),radius*sin(t)))
                    quads.append(tuple(range(o,o+8)))
            mesh('镀层点',vs,quads,warm,p)
            zone=sleeve.data;zone.materials.append(apron)
            for k,poly in enumerate(zone.polygons):
                if k%5==0 and 24<=k//5<=40:poly.material_index=1
        rod('斜锁',(-.2,-.021,z-.079),(-.064,.083,z+.073),.019,CASE,10,rack)
    # Upper angled lens peeks out behind the bright collar.
    g=group('俯角灯',(.041,-.041,.456),(16.,-27.,-51.),rack)
    box('箱体',(0,.133,0),(.331,.25,.341),CASE,.024,g)
    cyl('背板',(0,.02,0),.141,.039,BLACK,27,g,(90,0,0))
    helix_leds(g,top);sleeve=cowl(g);sleeve.scale=(.901,.722,.93)
    box('遮光叶',(0,-.047,.044),(.279,.011,.213),CASE,.006,g)
