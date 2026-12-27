"""37 • Pivoting enameled street names and one-way arrows.
Blade, bracket, screws, ink, type and abrasion are live Blender objects.
"""
from corona import *
from tower_motion import val,RIGHT,LEFT,HIGH,blade_pose,PX
import tower_cells as cells
INK_LIGHT={
    'W0':[(1186,.011),(1193,.034),(1197,.719),(1199,1.487),(1206,2.781),(1216,2.85),(1229,1.198),(1235,.743),(1246,.426),(1253,.227)],
    'W1':[(1186,.017),(1193,.014),(1197,.132),(1200,.304),(1206,.131),(1214,.098),(1233,.074),(1253,.098)],
    'W2':[(1197,.011),(1214,.041),(1226,.032),(1248,.017)],
    'W3':[(1193,.021),(1213,.031),(1227,.06),(1253,.038)],
    'W4':[(1187,.013),(1201,.048),(1211,.55),(1225,1.63),(1253,1.83)],
    'W5':[(1191,.011),(1202,.052),(1216,.497),(1232,.633),(1253,.69)],
    'W7':[(1186,.001),(1211,.001),(1217,.014),(1227,.013),(1237,.009),(1253,.013)],
    'W6':[(1186,.016),(1209,.051),(1225,.435),(1241,.537)],
    'L1':[(1186,.17),(1208,1.23),(1214,1.04),(1226,.38),(1235,.617),(1253,.306)],
    'L2':[(1186,.03),(1201,.15),(1214,.087),(1237,.154),(1253,.158)],
    'L5':[(1186,.013),(1216,.043),(1236,.101),(1253,.048)],
    'L4':[(1186,.013),(1207,.033),(1221,.013),(1236,.018),(1253,.035)],
    'L3':[(1186,.017),(1207,.035),(1221,.067),(1236,.236),(1253,.19)],
    'R0':[(1186,.012),(1219,.016),(1222,.4),(1225,3.71),(1228,4.061),(1234,3.616),(1245,2.951),(1253,2.517)],
    'R1':[(1186,.001),(1207,.023),(1211,.28),(1222,1.91),(1227,.297),(1232,1.34),(1235,2.643),(1241,2.319),(1246,1.454),(1253,.768)],
    'R2':[(1186,.001),(1198,.001),(1200,1.131),(1203,2.161),(1206,2.216),(1211,2.727),(1213,4.86),(1214,1.347),(1217,.027),(1237,.012),(1245,.002),(1253,.002)],
    'R3':[(1186,.011),(1193,.023),(1195,.691),(1197,1.379),(1200,2.213),(1203,1.829),(1205,.265),(1207,.023),(1211,.001),(1253,.002)],
    'R4':[(1186,.002),(1190,.011),(1192,.17),(1194,.637),(1195,.859),(1196,.641),(1197,.307),(1199,.072),(1201,.001)],
    'R5':[(1186,.002),(1190,.006),(1195,.002)],
    'R6':[(1186,.003),(1190,.001)]}
def paint(name,gain,base=.28):
    n='印墨   /   '+name
    m=mat(n,base,.21,.438,.023,107.,grain=.78)
    b=bsdf(m);b.inputs['Emission Color'].default_value=rgb(1.)
    power(m,*gain)
    # Travelling specular band on the beaded lettering.
    node=cells.Nodes(m.node_tree);L=node.link;N=node.add;op=node.op
    tc=N('ShaderNodeTexCoord','字模坐标',-1440,-793)
    co=N('ShaderNodeSeparateXYZ','字宽与字高',-1216,-793)
    L(tc.outputs['Generated'],co.inputs[0])
    xx=co.outputs[0];yy=co.outputs[1]
    if name=='R0':
        drift=[(1204,-.29),(1222,.63),(1234,.583),(1253,.487)]
    elif name=='R1':
        drift=[(1186,1.64),(1208,1.133),(1218,.685),(1234,.647),(1240,.524),(1246,.357),(1253,.297)]
    elif name=='R2':
        drift=[(1195,-.46),(1200,.328),(1203,.618),(1206,.728),(1209,.806),(1212,.977),(1216,1.23),(1220,1.69)]
    elif name=='R3':
        drift=[(1191,-.91),(1195,.436),(1198,.797),(1201,.901),(1204,1.139),(1207,1.27),(1211,1.69)]
    elif name in ('R4','R5','R6'):
        drift=[(1186,1.29),(1193,1.021),(1195,.969),(1200,1.478)]
    else:drift=[(1186,-.32),(1207,.266),(1219,.43),(1253,1.37)]
    sw=node.scalar('扫光位置',drift,-1281,-1131)
    center=op('ADD',xx,op('MULTIPLY',yy,(.09 if name=='R1' else .19),'方向',-954,-921),'方向合成',-762,-945)
    d=op('ABSOLUTE',op('SUBTRACT',center,sw,'距离',-562,-953),None,'绝对距离',-382,-957)
    falloff=N('ShaderNodeMapRange','反光漆',-138,-909)
    strong=name.startswith('R')
    for i,x in enumerate([d,.037,.731 if strong else .72,1.,.011 if strong else .275]):L(x,falloff.inputs[i])
    L(falloff.outputs[0],b.inputs['Emission Color'])
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return m
def decals(parent,side,w,h,ink,dark,name):
    a=group('防伪章 / '+name,(w*side,-.010,h*.16),(0,-16.47,0),parent,sz=.013)
    box('邮戳底片',(0,0,0),(.146,.001,.12),dark,.00035,a)
    q=torus('街区标记',(0,-.002,0),.044,.0028,ink,22,a,(90,0,0),s=3)
    q.scale.x=1.324
    t=type3('识别码','NYC',(0,-.002,0),.046,ink,'FiraSans-Heavy',a,tracking=.89,depth=.00053)
    for j in range(5):rod('防伪线',(-.081,-.0019,.034+j*.006),(.053,-.0019,.034-j*.002),.0011,ink,5,a)
def streak(n):
    # Reflective microbeads in the substrate turn white in the travelling key.
    # Positions here are fractions of each individual sign width.
    path={
        'R0':[(1220,-.487,.018),(1227,.31,.56),(1233,.369,.917),(1238,.427,1.77),(1253,.333,.96)],
        'R1':[(1207,.14,.01),(1234,.898,.01),(1236,.482,.413),(1241,.476,.357),(1253,.422,.161)],
        'R2':[(1199,.156,.38),(1204,.349,.44),(1207,.362,.779),(1210,.393,.381),(1213,.709,.039),(1217,1.31,.019)],
        'R3':[(1193,.311,.061),(1195,.434,1.6),(1197,.548,2.3),(1199,.611,1.641),(1202,.708,.727),(1205,.969,.031),(1210,1.39,.003)]}.get(n)
    if path is None:return '路漆  /  炭黑'
    a=mat('玻璃珠反光漆  /  '+n,.024,.38,.376,.076,149.,grain=.816)
    if hasattr(a.cycles,'emission_sampling'):a.cycles.emission_sampling='NONE'
    power(a,*[(k,q)for k,u,q in path])
    node=cells.Nodes(a.node_tree);L=node.link;N=node.add;op=node.op
    coord=N('ShaderNodeTexCoord','底片',-1416,-703)
    st=N('ShaderNodeSeparateXYZ','漆面坐标',-1175,-603)
    L(coord.outputs['Generated'],st.inputs[0])
    c=node.scalar('亮边',[(f,u)for f,u,q in path],-1175,-841)
    d=op('ABSOLUTE',op('SUBTRACT',c,st.outputs[0],'相对运动',-931,-818),None,'到窄光源的距离',-745,-804)
    lo=N('ShaderNodeMapRange','条形光源',-516,-751)
    for j,x in enumerate([d,.013,.259 if n in ('R0','R1') else .171,1.,0.]):L(x,lo.inputs[j])
    dot=N('ShaderNodeTexNoise','银粉亮度',-1114,-1231)
    L(coord.outputs['Object'],dot.inputs[0]);L(136.,dot.inputs['Scale']);L(2.87,dot.inputs['Detail'])
    p=op('MULTIPLY',dot.outputs[0],lo.outputs[0],'闪光',-263,-683)
    L(p,bsdf(a).inputs['Emission Color'])
    return a
def face(n,body,w,h,way=False,stamp=False):
    film=cells.laminate(n,body,w,h)
    import tower_finish
    gleam=tower_finish.mask(n,body,w,h)
    def coat(m):
        coating=tower_finish.varnish(m,gleam)
        if n=='W7' and '镍丝' not in coating.name:
            b=bsdf(coating)
            for index in ['Base Color','Roughness']:
                for v in list(b.inputs[index].links):coating.node_tree.links.remove(v)
            b.inputs['Roughness'].default_value=.65;b.inputs['Base Color'].default_value=rgb(.002)
            b.inputs['Specular IOR Level'].default_value=.037
        return cells.printed(coating,film)
    key=paint(n,INK_LIGHT.get(n,[(1186,.017),(1202,.081),(1224,.018)]),.266 if way else .349)
    ink=coat(key);shadow=coat(streak(n));edge=coat('刀锋  /  镍层')
    if n.startswith('R'):
        # A separate polished wire catches the grazing light on the curved lower lip.
        gains=INK_LIGHT[n]
        metal=emit('镍丝高光  /  '+n,.153,.817,.214,.487)
        power(metal,*[(k,v*(.021 if n=='R1' else .211 if n=='R0' else .497)) for k,v in gains])
        if hasattr(metal.cycles,'emission_sampling'):metal.cycles.emission_sampling='NONE'
        gloss=coat(metal)
    elif n in ('W0','W1'):
        # A rolled wire stands proud of the arrow. It still catches a
        # highlight after the lettering falls into the column's shadow.
        metal=emit('单行道压边  /  '+n,.133,.179,.261,.425)
        levels=[(1186,.001),(1196,.029),(1201,.623),(1206,.912),(1210,1.916),(1217,1.174),(1223,1.347),(1232,.167),(1237,.034),(1253,.051)]
        power(metal,*[(f,v*(.986 if n=='W0'else .12))for f,v in levels])
        if hasattr(metal.cycles,'emission_sampling'):metal.cycles.emission_sampling='NONE'
        gloss=cells.printed(metal,film)
    elif n=='W7':
        metal=emit('镍丝高光  /  '+n,.153,.817,.214,.487)
        power(metal,(1186,.002),(1211,.011),(1217,.007),(1222,.009),(1227,.022),(1231,.686),(1234,2.37),(1240,3.896),(1253,3.729))
        if hasattr(metal.cycles,'emission_sampling'):metal.cycles.emission_sampling='NONE'
        gloss=coat(metal)
    else:gloss=edge
    plate('冲压背板   /   '+n,rounded(w+.004,h+.004,.021,5),.012,edge,body,(0,.0026,0),b=.00155)
    plate('搪瓷表面   /   '+n,rounded(w,h,.02,6),.0038,shadow,body,(0,-.004,0),b=.0012)
    rim('边界压条',(0,-.0065,0),w-.008,h-.009,.016,.0029,gloss,body,N=5)
    if way:
        rim('白框',(0,-.007,0),w-.018,h-.018,.014,.0022,ink,body,N=4)
        profile=[(-.43,-.239),(.184,-.239),(.184,-.371),(.447,0),(.184,.371),(.184,.239),(-.43,.239)]
        plate('箭头铝箔',[(x*w,z*h)for x,z in profile],.0028,ink,body,pos=(0,-.0076,0),b=.0007)
        t=type3('路向  /  '+n,'ONE WAY',(-.112*w,-.011,0),h*.506,shadow,'FiraSans-Medium',body,tracking=1.066,depth=.00082)
        t.scale.x=.816 if n in ("W0","W1")else .853;t.scale.y=1.126
    else:
        t=type3('街名  /  '+n,'GREENE ST',(0,-.009,-h*.058),h*1.047,ink,'FiraSans-Bold',body,tracking=1.086,depth=.00068)
        t.scale.x=1.021;t.scale.y=1.29
        if n in ('R0','R1','R2','R3','R4'):
            t.location.x=.028*w
        if n in ('R1','R2'):
            t.scale.y=1.492 if n=='R1' else 1.412
            t.location.z=-.119*h
            t.location.x=.039*w
        if n=='R0':
            t.scale.y=1.454
            t.location.z=-.088*h
        type3('区名  /  '+n,'CITY OF NEW YORK   /   MANHATTAN',(0,-.0086,.384*h),h*.112,ink,'FiraMono-Bold',body,tracking=1.02,depth=.00048)
        box('细反光丝带',(0,-.008,.307*h),(w*.937,.0014,.0019),ink,.0005,body)
    for j in [-1,1]:
        cyl('防拆螺母',(j*w*.467,-.008,.0),.0061,.011,edge,8,body,(90,0,0))
    if n in ("W0","W1"):
        from tower_stamps import postmark
        postmark(n,body,w,h,ink,shadow,coat)
    elif stamp:decals(body,-.389 if way else .391,w,h,ink,shadow,n)
    if n in ('R1','R2','R3','R4'):
        # Rolled white city seal crops the last letter.
        b=group('市政印章  /  '+n,(.463*w,-.0131,.011*h),(0,-4.3,0),body,sz=.009)
        foil=ink
        if n=='R1':
            seal=emit('斜牌右端  /  浮银戳',.096,.73,.229,.518)
            if hasattr(seal.cycles,'emission_sampling'):seal.cycles.emission_sampling='NONE'
            power(seal,(1186,.011),(1208,.012),(1217,.347),(1226,1.698),(1233,1.51),(1236,2.109),(1241,1.762),(1249,1.677),(1253,.839))
            foil=coat(seal)
        plate('标贴底铅',[(-.021,-.062),(.024,-.066),(.024,.051),(-.023,.065)],.0012,foil,b)
        for p in (-.03,.013):
            t=torus('戳记',(0.,-.0018,p),.016,.0018,shadow,18,b,(90,0,0),s=4)
            t.scale.x=.829
        for j in range(4):
            rod('邮戳线',(-.021,-.003,.034+.005*j),(.022,-.003,.049+.004*j),.00085,shadow,4,b)
    for j in [-1.,1.]:
        box('燕尾边条',(j*w*.303,.016,0),(.029,.017,h*.822),LUG,.004,body)
        for b in [-1,1]:
            cyl('铆钉',(j*w*.303,.025,h*b*.29),.0062,.021,EDGE,7,body,(90,0,0))
def blade(n,spec,p):
    w,h,y,pivot,path=spec;w/=PX;h/=PX
    rail=group('升降滑座  /  '+n,p=p,sz=.098)
    joint=group('路牌转轴  /  '+n,p=rail,sz=.071)
    cyl('轴颈',(0,.062,0),.0324,h*.985,LUG,18,joint,b=.002)
    for j in [-1,1]:
        cyl('滚圈',(0,.062,h*.42*j),.039,.016,EDGE,24,joint,b=.002)
        box('片簧',(-pivot*w,.034,h*.317*j),(w*.818,.0186,.022),LUG,.0014,joint)
        rod('压板',(0,.071,h*.317*j),(-pivot*w*.33,.033,h*.317*j),.014,CASE,10,joint)
    rod('背向滑臂',(0,.039,0),(0,-y/PX+.016,0),.027,CASE,18,rail)
    box('滑套',(0,-y/PX-.147,0),(.094,.344,.124),LUG,.007,rail)
    card=group('牌面  /  '+n,(-pivot*w,0,0),p=joint,sz=.052)
    face(n,card,w,h,n.startswith('W'),n in ('W0','W1','W3','L1','L2'))
    for k,_,_,_,_ in path:
        pos,ang=blade_pose(spec,k)
        if n.startswith('R'):
            withdraw=1.-smooth(-108.,-94.,ang[2])*smooth(82.,59.,ang[2])
            if n=='R0':withdraw=max(withdraw,1.-smooth(1214.,1222.,k))
            pos=(pos[0],pos[1]*(1.-.89*withdraw),pos[2])
        if n=='W7':pos=(pos[0],pos[1]*(.047+.953*smooth(1209.,1214.,k)),pos[2])
        loc(rail,(k,pos));rotate(joint,(k,ang))
        if n.startswith('R'):
            # Sliding leaf retracts into the hub outside the forward viewing arc.
            opening=smooth(-109.,-94.,ang[2])*smooth(81.,59.,ang[2])
            if n=='R0':opening*=smooth(1214.,1221.,k)
            scale(joint,(k,(max(.004,opening),1.,.074+.926*opening)))
        elif n=='W7':
            scale(joint,(k,max(.001,smooth(1206.,1214.,k))))
    return card
def install(mast):
    cells.initialise()
    mat('路漆  /  炭黑',.010,.14,.47,.072,101.,grain=.78)
    mat('刀锋  /  镍层',.391,.886,.318,.049,73.,grain=.571)
    blades={}
    for title,specs in [('16    ·    右侧街名牌与流动网点',RIGHT),('17    ·    单行道牌',LEFT),('18    ·    高位回转叶片',HIGH)]:
        section(title)
        for n,spec in specs.items():blades[n]=blade(n,spec,mast)
    section('19    ·    低位路牌与背扣')
    for j in range(6):
        yaw=-35+j*17
        low=(257,89,-107,0,[(1186,yaw,-17,131+103*j,-1.),(1201,yaw+14,7,238+101*j,-1.7),(1228,yaw+31,25,340+110*j,-.97)])
        blade('Wb'+str(j+1),low,mast)
    return blades
