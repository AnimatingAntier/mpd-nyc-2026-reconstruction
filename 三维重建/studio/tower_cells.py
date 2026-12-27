"""37 / Procedural screen print on solid moving signs. Cycles nodes, no images.
One shared camera grid and one keyed, object-space transfer per physical sign.
"""
from rig import *
import math
# keyed gain is linear before development. Arrival and retreat travel along each substrate.
EARLY=[(1186,.813),(1188,.608),(1189,.094),(1192,.057),(1195,.067),(1198,.288),(1201,.765),(1204,1.288),(1209,.801),(1214,.788),(1219,.495)]
RISE=[(1208,2.241),(1212,3.426),(1217,3.978),(1220,2.142),(1223,.806),(1225,.369),(1227,.238),(1229,.588),(1233,1.026),(1236,1.123)]
HOLD=[(1210,1.28),(1213,2.21),(1216,1.213),(1218,.576),(1219,.503),(1221,.158),(1224,.031),(1227,.024),(1229,.072),(1233,.748),(1234,.872),(1237,.851),(1240,.781),(1244,.653),(1250,.46)]
# The higher blade catches the grazing source one turn ahead of its lower neighbour.
ROLL_LIGHT=[(1210,1.28),(1213,2.43),(1216,1.475),(1217,1.399),(1218,1.169),(1219,.681),
            (1220,.341),(1221,.163),(1222,.119),(1223,.067),(1225,.017),(1227,.028),
            (1229,.081),(1232,.568),(1234,1.332),(1237,.954),(1240,1.334),(1242,.773),(1245,.49)]
# (enter, cover, start peeling, off, brightness, propagation)
TABLE={
'L1':(1177,1185,1205,1211,EARLY,1.),
'L2':(1178,1185,1207,1214,EARLY,.97),
'L3':(1180,1186,1210,1216,EARLY,.88),
'L5':(1180,1186,1210,1217,EARLY,.92),
'L4':(1180,1186,1213,1221,EARLY,.91),
'R1':(1206,1210,1232.947,1237.152,RISE,-1.),
'R2':(1211,1216,1240,1244,ROLL_LIGHT,-.77),
'R3':(1217,1222,1242,1248,HOLD,-.64),
'W0':(1183,1186,1196,1200,[(1186,.827),(1189,.978),(1194,1.257),(1197,1.915),(1200,.657),(1208,3.609),(1212,1.793),(1216,2.132),(1219,1.37),(1224,.467)],1.),
'W1':(1209,1213,1225,1230,[(1212,1.44),(1214,2.237),(1216,1.996),(1219,1.831),(1222,2.584),(1226,1.073),(1232,.34)],1.)}
def nodegraph(label,outputs):
    tree=bpy.data.node_groups.new(label,'ShaderNodeTree')
    for n in outputs:tree.interface.new_socket(name=n,in_out='OUTPUT',socket_type='NodeSocketFloat')
    return tree
class Nodes:
    def __init__(self,tree):
        self.tree=tree
    def add(self,typ,label,x,y):
        n=self.tree.nodes.new(typ);n.name=label;n.label=label;n.location=(x,y);return n
    def link(self,val,socket):
        if isinstance(val,(int,float,tuple,list)):socket.default_value=val
        else:self.tree.links.new(val,socket)
    def scalar(self,n,v,x,y):
        a=self.add('ShaderNodeValue',n,x,y);o=a.outputs[0]
        if isinstance(v,list):key(o,'default_value',v)
        else:o.default_value=float(v)
        return o
    def op(self,kind,u,v,label,x,y):
        n=self.add('ShaderNodeMath',label,x,y);n.operation=kind;self.link(u,n.inputs[0])
        if v is not None:self.link(v,n.inputs[1])
        n.hide=True
        return n.outputs[0]
def master_grid():
    """Square pitch is shared across viewing angles. The subcells carry their own halftone."""
    t=nodegraph('37  ·  基准网格与微孔   /   Register',['格色','孔隙','细格散布','格内高光','行','列'])
    a=Nodes(t);N=a.add;op=a.op;L=a.link
    g=N('ShaderNodeTexCoord','相机窗口',-1760,255)
    r=N('ShaderNodeVectorMath','全画幅像素',-1540,225);r.operation='MULTIPLY'
    L(g.outputs['Window'],r.inputs[0]);L((1920.,-867.,0.),r.inputs[1])
    v=N('ShaderNodeVectorMath','上下遮幅位置',-1330,225);v.operation='ADD'
    L(r.outputs[0],v.inputs[0]);L((0.,974.,0.),v.inputs[1])
    pitch=a.scalar('格距  /  在 1920 宽度上',42.,-1470,-104)
    div=op('DIVIDE',4.,pitch,'四级细分',-1245,-102)
    p=N('ShaderNodeVectorMath','细格空间',-1100,224);p.operation='SCALE'
    L(v.outputs[0],p.inputs[0]);L(div,p.inputs['Scale'])
    cell=N('ShaderNodeVectorMath','格点采样',-870,520);cell.operation='FLOOR';L(p.outputs[0],cell.inputs[0])
    rnd=N('ShaderNodeTexWhiteNoise','细格偏移',-606,547);rnd.noise_dimensions='2D';L(cell.outputs[0],rnd.inputs['Vector'])
    chk=N('ShaderNodeTexChecker','双相网版',-818,228);L(p.outputs[0],chk.inputs[0]);chk.inputs['Scale'].default_value=.25
    sp=N('ShaderNodeSeparateXYZ','相位',-830,-89);L(p.outputs[0],sp.inputs[0])
    s=N('ShaderNodeVectorMath','小网点',-809,-286);s.operation='FRACTION';L(p.outputs[0],s.inputs[0])
    l=N('ShaderNodeVectorMath','圆形孔心',-608,-279);l.operation='DISTANCE'
    L(s.outputs[0],l.inputs[0]);L((.5,.5,0.),l.inputs[1])
    dot=N('ShaderNodeMapRange','压印半径',-390,-240)
    L(l.outputs['Value'],dot.inputs[0])
    for i,x in enumerate([.057,.177,.037,1.]):L(x,dot.inputs[i+1])
    spot=N('ShaderNodeTexNoise','乳剂颗粒',-540,-650);spot.noise_dimensions='2D';L(p.outputs[0],spot.inputs[0]);L(6.1,spot.inputs['Scale']);L(2.,spot.inputs['Detail'])
    out=N('NodeGroupOutput','印网',55,358)
    for i,y in enumerate([chk.outputs['Fac'],dot.outputs[0],rnd.outputs['Value'],spot.outputs[0],sp.outputs['Y'],sp.outputs['X']]):L(y,out.inputs[i])
    return t
def laminate(name,root,w,h):
    if name not in TABLE:return
    t0,t1,t2,t3,power_keys,flow=TABLE[name]
    g=nodegraph('37  ·  '+name+'  /  流动覆膜',['覆盖','显影'])
    a=Nodes(g);N=a.add;L=a.link;op=a.op
    coords=N('ShaderNodeTexCoord','牌面参考系',-1960,569);coords.object=root
    xyz=N('ShaderNodeSeparateXYZ','沿牌长与牌高',-1760,586);L(coords.outputs['Object'],xyz.inputs[0])
    U=op('MULTIPLY',xyz.outputs[0],flow/w,'纵向行程',-1520,620)
    V=op('MULTIPLY',xyz.outputs[2],dict(R1=-.834,R2=-.52,R3=.62).get(name,-.31)/h,'偏移斜率',-1520,542)
    along=op('ADD',U,V,'涂层行程',-1300,587)
    grid=N('ShaderNodeGroup','印版 · 42 / 10.5',-1940,139)
    grid.node_tree=G.register;grid.width=190
    bit,dot,rand,dust,row,col=grid.outputs
    jitter=op('MULTIPLY',op('SUBTRACT',rand,.5,'抽样偏差',-1650,350),.67,'松边',-1430,345)
    front=op('ADD',along,jitter,'方格边缘',-1083,508)
    run=[(t0,-1.36),(t0+1,-.45),(t1-1,.65),(t1,1.36)]
    if name=='R2':run=[(1211,-.729),(1212,-.471),(1213,-.184),(1214,.126),(1215,.534),(1216,1.14)]
    cin=a.scalar('进场  /  补入格点',run,-1220,829)
    cout=a.scalar('退场  /  露出字面',[(t2,-.98),(t2+1,-.485),(t3-1,.57),(t3,.98)],-1030,1052)
    exitfront=front
    if name=='R1' or name=='R2':
        # The two fronts move independently. The stroke exposes the upper edge
        # of R1 first; on R2 the last few cells cling to its far right corner.
        ax=-.276 if name=='R1' else .91
        az=-1.08 if name=='R1' else -.758
        xe=op('MULTIPLY',xyz.outputs[0],ax/w,'揭膜行程',-1750,1472)
        ze=op('MULTIPLY',xyz.outputs[2],az/h,'揭膜斜率',-1750,1358)
        ev=op('ADD',xe,ze,'揭膜方向',-1570,1472)
        exitfront=op('ADD',ev,op('MULTIPLY',jitter,.614,'揭膜扰动',-1590,1092),'撤退毛边',-1380,1472)
        if name=='R2':
            # A horizontal run strikes the moving face and spreads out one cell at a time.
            sl=op('ABSOLUTE',op('SUBTRACT',row,51.69,'对准一行',-2025,-1097),None,'灯带距离',-1816,-1092)
            strip=op('LESS_THAN',sl,.672,'单行排字',-1592,-1091)
            strength=a.scalar('横贯',[(1212,0.),(1213,1.331),(1214,.856),(1215,0.)],-1917,-1345)
            trail=op('MULTIPLY',strip,strength,'流动光缝',-1334,-1093)
            front=op('SUBTRACT',front,trail,'初次过版',-1080,-1091)
    on=op('LESS_THAN',front,cin,'进入',-890,775);off=op('GREATER_THAN',exitfront,cout,'保留',-708,727)
    flag=op('MULTIPLY',on,off,'局部开合',-498,720)
    if name.startswith('L'):
        # Moving sweep on the first set of vanes. Preserve a few detached
        # transfer points after the main field has left the lower edges.
        if name=='L4':
            where=a.scalar('早段边缘',[(1186,-.81),(1188,-.81),(1191,-.082),(1194,-.133),(1199,-.81)],-1537,1781)
            cap=op('ADD',V,op('MULTIPLY',jitter,.824,'磨损',-1279,1831),'早段偏移',-1071,1832)
            extra=op('GREATER_THAN',cap,where,'破边保护',-862,1833)
            flag=op('MULTIPLY',flag,extra,'保留压印',-639,1834)
    if name=='W0':
        # Two bright scraps run along the turned underside of the upper arrow.
        rim=op('GREATER_THAN',op('ABSOLUTE',U,None,'两端',-1554,1772),.333,'切口',-1335,1728)
        tail=op('GREATER_THAN',V,.031,'下沿',-1157,1694)
        fleck=op('GREATER_THAN',rand,.387,'孤点',-919,1565)
        zone=op('MULTIPLY',rim,tail,'镀银边角',-915,1733)
        flag=op('MULTIPLY',flag,op('MULTIPLY',fleck,zone,'转印空缺',-689,1701),'压条上的余墨',-449,1749)
        # A reflective remnant is carried along the arrow's lower edge. Its first
        # contact leads the tip of R1 and the last scrap rides under the arrow.
        pos=a.scalar('残片沿字移动',[(1205,.166),(1208,.227),(1211,.328),(1214,.368),(1217,.311),
                           (1220,.257),(1224,.221),(1227,.194)],-1936,2694)
        breadth=a.scalar('残片宽度',[(1205,-.061),(1207,.027),(1209,.119),(1212,.033),
                           (1213,.011),(1216,.071),(1219,.064),(1221,.051),(1224,.04),(1227,-.052)],-1305,2609)
        dx=op('SUBTRACT',U,pos,'距光心',-1655,2548)
        along=op('ABSOLUTE',op('ADD',dx,op('MULTIPLY',jitter,.104,'撕口',-1730,2167),'残片边缘',-1493,2348),None,'残片范围',-1188,2161)
        catch=op('LESS_THAN',along,breadth,'沿牌传导',-983,2176)
        height=a.scalar('扫光斜度',[(1206,-.067),(1211,.021),(1215,.018),(1219,.023),(1225,.068)],-1387,3114)
        bottom=op('GREATER_THAN',V,height,'下半幅',-929,2892)
        flag=op('MAXIMUM',flag,op('MULTIPLY',catch,bottom,'过版',-607,2064),'残片转印',-214,1902)
    if name=='W1':
        # Relay the one-line glint from the left-hand sign to the next face.
        scan=op('ABSOLUTE',op('SUBTRACT',row,51.69,'字行中心',-1885,-1079),None,'单行距离',-1691,-1076)
        arc=a.scalar('接力时间',[(1210,.0),(1211,.624),(1212,.0),(1213,1.0),(1214,.772),(1215,.287),(1216,.0)],-1462,-1248)
        hair=op('LESS_THAN',scan,.618,'曝光线',-1491,-1086)
        glint=op('MULTIPLY',arc,op('GREATER_THAN',rand,.249,'空格',-1220,-1304),'闪点',-1033,-1261)
        transfer=op('MULTIPLY',hair,glint,'过片',-818,-1291)
        window=op('LESS_THAN',U,-.244,'左上角',-832,1068)
        window=op('MULTIPLY',window,op('LESS_THAN',V,-.016,'上部',-824,1141),'窗格',-615,1136)
        flag=op('MULTIPLY',flag,window,'边缘接力',-367,1121)
        flag=op('MAXIMUM',transfer,flag,'透出字面',-161,1132)
    master=a.scalar('覆盖率  /  0 为原漆',1.,-722,986)
    factor=op('MULTIPLY',flag,master,'材质混合',-238,693)
    ph=a.scalar('流速  /  牌面光波',[(1185,-13.),(1207,-3.2),(1222,4.8),(1234,9.19),(1254,20.)],-1350,175)
    a1=op('MULTIPLY',U,4.61,'沿牌面传播',-1100,149)
    val=op('SINE',op('SUBTRACT',a1,ph,'逐级相位',-910,146),None,'连续行波',-710,148)
    wave=op('ADD',op('MULTIPLY',val,.502,'振幅',-536,143),1.,'波面',-343,142)
    # Checker phase is set in window space. Fine grain and moving irradiance are separate.
    shade=.924 if name=='R2' else .91 if name=='R3' else .889
    if name=='W0':shade=.47
    if name=='W1':shade=.281
    pol=op('ADD',op('MULTIPLY',bit,shade,'黑白阶差',-1430,-139),1.-shade,'铝粉基底',-1209,-139)
    if name=='R1':
        # Light travels along the substrate. Only the register is camera-space.
        # Band width and location are keyed in fractions of the *actual* sign.
        X=op('MULTIPLY',U,-1.,'反向读数',-1541,-522)
        V0=op('MULTIPLY',V,.37,'抬头角',-1545,-607)
        u=op('ADD',X,V0,'从左到右',-1336,-530)
        sw=a.scalar('扫光位置',[(1209,-.188),(1214,.119),(1219,.091),(1222,.137),(1225,.106),(1227,.209),(1229,.118),(1232,.063),(1234,.018),(1236,.157)],-1518,-857)
        dist=op('ABSOLUTE',op('SUBTRACT',u,sw,'灯下位移',-1121,-622),None,'银粉距离',-936,-612)
        light=N('ShaderNodeMapRange','细格光带',-733,-607);light.interpolation_type='SMOOTHSTEP'
        for j,z in enumerate([dist,.068,.447,1.697,.031]):L(z,light.inputs[j])
        angle=op('ADD',op('MULTIPLY',X,28.79,'反光竖纹',-1315,-943),op('MULTIPLY',ph,.732,'错相',-1343,-1031),'连续位移',-1137,-924)
        rib=op('SINE',angle,None,'三段亮斑',-935,-929)
        rib=op('ADD',op('MULTIPLY',rib,.916,'条纹反差',-716,-974),1.,'起伏',-529,-974)
        pool=op('MULTIPLY',light.outputs[0],rib,'光带',-439,-684)
        sparse=op('ADD',op('MULTIPLY',rand,.89,'颗粒反差',-916,-1231),.562,'离散明暗',-674,-1225)
        mix=a.scalar('网纹显现',[(1209,.016),(1218,.062),(1225,.061),(1229,.23),(1232,.822),(1234,.901),(1236,.862)],-391,-1147)
        bias=op('SUBTRACT',pol,pool,'相位差',-226,-651)
        offset=op('MULTIPLY',bias,mix,'显出粗网',-15,-645)
        pair=op('ADD',pool,offset,'条纹与格色',192,-642)
        pol=op('MULTIPLY',pair,sparse,'细格反光',383,-638)
        dot=op('ADD',op('MULTIPLY',dot,.48,'细格的微孔',-781,-1553),.52,'高光透射',-568,-1542)
    gr=op('ADD',op('MULTIPLY',dust,1.32,'印刷噪声',-1400,-355),.34,'颗粒底色',-1190,-350)
    if name.startswith('L') or name in ('R2','R3'):
        # Irradiance depends both on the grain cell and the portion of foil
        # crossing it. Broad modulation continually traverses the fixed grid.
        noise=N('ShaderNodeTexNoise','纤维与反射团',-1571,-1722)
        noise.noise_dimensions='4D'
        L(coords.outputs['Object'],noise.inputs[0])
        L(op('MULTIPLY',ph,.158,'滚动进给',-1813,-1860),noise.inputs['W'])
        L(5.41,noise.inputs['Scale']);L(1.79,noise.inputs['Detail'])
        weight=N('ShaderNodeMapRange','反光起伏',-1269,-1859)
        for k,x in enumerate([noise.outputs[0],.252,.795,.134,2.189]):L(x,weight.inputs[k])
        fleck=op('ADD',op('MULTIPLY',rand,.631,'滤网起伏',-971,-1986),.684,'铝粉含量',-760,-1983)
        strips=op('MULTIPLY',weight.outputs[0],fleck,'斜照',-554,-1980)
        if name.startswith('L'):
            accent=a.scalar('折边走光',[(1186,.48),(1189,.32),(1194,.43),(1197,.741),(1203,.63),(1211,.43),(1216,.36)],-1184,-2333)
            bolt=op('MULTIPLY',accent,op('LESS_THAN',V,-.101,'亮边',-946,-2259),'斜向亮边',-714,-2302)
            strips=op('ADD',strips,bolt,'转角',-461,-2227)
        gr=op('MULTIPLY',strips,gr,'运动中的油墨',-279,-1878)
    if name=='R1':
        # The shadow of the passing blade drops diagonally through the first film.
        start=a.scalar('斜面光阑',[(1213,-.899),(1219,-.753),(1223,-.141),(1227,.057),(1232,-.187),(1235,-.042),(1239,-.282)],-943,-1728)
        lean=op('ADD',X,op('MULTIPLY',V,.902,'阴影倾角',-1109,-1694),'挡片切线',-795,-1639)
        passing=N('ShaderNodeMapRange','移动遮挡',-518,-1754)
        for k,s in enumerate([op('SUBTRACT',lean,start,'扫过',-714,-1816),-.096,.091,.014,1.241]):L(s,passing.inputs[k])
        gr=op('MULTIPLY',gr,passing.outputs[0],'上沿阴影',-292,-1709)
    paper=op('MULTIPLY',pol,gr,'油墨',-981,-144)
    ink=op('MULTIPLY',paper,dot,'微孔透射',-748,-191)
    irr=op('MULTIPLY',ink,wave,'灯带入射',-116,67)
    gain=a.scalar('显影强度  /  线性',power_keys,-318,-267)
    v=op('MULTIPLY',irr,gain,'透光量',74,12)
    if name=='R1':
        # The high return on the slim inspection strip has a separate key.
        # It never leaves the physical cap. The halftone moves underneath.
        edge=N('ShaderNodeMapRange','回光条宽度',-611,-2476)
        edge.interpolation_type='SMOOTHSTEP'
        for j,z in enumerate([X,.407,.462,.0,1.]):L(z,edge.inputs[j])
        ab=op('ABSOLUTE',V,None,'包边高度',-865,-2226)
        taper=N('ShaderNodeMapRange','短边衰减',-617,-2154)
        for j,z in enumerate([ab,.216,.358,1.,0.]):L(z,taper.inputs[j])
        release=a.scalar('标牌右端反射',[(1213,.04),(1218,.421),(1224,2.64),(1227,3.281),
                 (1230,2.63),(1233,3.16),(1236,2.464)],-343,-2761)
        nick=op('MULTIPLY',edge.outputs[0],taper.outputs[0],'卷边',-146,-2474)
        cap=op('MULTIPLY',nick,release,'镍膜反光',117,-2423)
        v=op('MAXIMUM',cap,v,'折边留白',307,-137)
    out=N('NodeGroupOutput','活版输出',585,477);L(factor,out.inputs[0]);L(v,out.inputs[1])
    return g
def printed(material0,group):
    """Attach the group to the existing BSDF. This is also applied to raised letters."""
    if group is None:return material(material0)
    raw=material(material0); name=group.name.split('/')[0].strip()+'  •  '+raw.name
    if name in G.m:return G.m[name]
    m=raw.copy();m.name=name;G.m[name]=m
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    a=Nodes(m.node_tree);N=a.add;L=a.link
    out=next(n for n in a.tree.nodes if n.type=='OUTPUT_MATERIAL')
    out.location=(1250,220)
    link=out.inputs['Surface'].links[0];normal=link.from_socket;a.tree.links.remove(link)
    glass=N('ShaderNodeGroup','动态转印  /  '+group.name,347,-445);glass.node_tree=group;glass.width=255
    energy=glass.outputs[1]
    if 'R1 ' in group.name:
        if '印墨' in raw.name or '镍丝' in raw.name:
            energy=a.op('MULTIPLY',energy,1.81,'凸字回光',703,-713)
        badge=N('ShaderNodeOutputAOV','细栅遮罩',966,-803);badge.aov_name='Fleck';L(glass.outputs[0],badge.inputs['Value'])
    if ' ·  L' in group.name and ('印墨' in raw.name or '镍层' in raw.name):
        energy=a.op('MULTIPLY',energy,.548,'底漆密度',666,-723)
    place=N('ShaderNodeEmission','反光膜',685,-143);L(energy,place.inputs['Strength'])
    mix=N('ShaderNodeMixShader','显影及底漆',951,216);L(glass.outputs[0],mix.inputs[0]);L(normal,mix.inputs[1]);L(place.outputs[0],mix.inputs[2]);L(mix.outputs[0],out.inputs['Surface'])
    op=N('ShaderNodeOutputAOV','光学印版',966,-333);op.aov_name='Grid';L(glass.outputs[0],op.inputs['Value'])
    op=N('ShaderNodeOutputAOV','曝光层',966,-577);op.aov_name='Press';L(energy,op.inputs['Value'])
    return m
def initialise():
    a=G.scene.view_layers[0].aovs.add();a.type='VALUE';a.name='Grid'
    b=G.scene.view_layers[0].aovs.add();b.type='VALUE';b.name='Press'
    c=G.scene.view_layers[0].aovs.add();c.type='VALUE';c.name='Fleck'
    G.register=master_grid()
