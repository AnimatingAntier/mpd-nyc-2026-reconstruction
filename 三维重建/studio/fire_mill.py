"""05 · Separate steel aprons, screened return light and rain-washed masonry.
All dimensions are local to the original support, in metres.
"""
from rig import *
from fire_set import survey,pick
from scribe import pen,pin

def carriage(S):
    v=bpy.data.objects['接板 · 贴墙端']
    section('15    ·    梯板与折光筋    /    Upper flight')
    # Each tread catches the same line source at a different phase.
    for j in range(8):
        q=bpy.data.objects['悬板 %02d'%j]
        joint=group('踏面 · 摆臂 %d'%(j+1),p=q)
        rotate(joint,(187,(1.,-2.,0.)),(197,(2.1,-1.,-1.)),
             (207,(.4,1.,.3)),(219,(-3.,1.8,.8)),(239,(-.3,.8,.4)))
        g=emit('滑槽前缘 · %02d'%j,.0,.177,.296,.662)
        t=j*.618
        power(g,(187,.0),(190+t,.005),(193+t,1.63 if j<1 else .013),
              (195+t,1.89 if j<1 else .023),(198+t,1.49),(203+t,1.252),
              (208+t,.205),(214+t,.06),(219+t,.015),(224+t,.0),(233+t,.0))
        def local(t,y=0.,z=0.):
            return (.031-.319*t,-.093-.793*t+y,-.021-.023*t+z)
        # The arc is polished in the middle but has an unpolished last third.
        # Segment the machining pass at the cut-out and the end stops.
        for i,(s,t,width) in enumerate([(.0,.41,.05),(.412,.588,.036),(.59,.741,.019)]):
            a,b=local(s),local(t)
            o=beam('踏板 · 反光翼',a,b,width,.014,g,.002,joint)
            o.visible_diffuse=False;o.visible_shadow=False;o.visible_glossy=False
        rod('踏板 · 卡销',local(.712,0.,.016),local(.782,0.,.015),.012,STEEL,10,joint)
        rod('踏板 · 加固条',local(.042,.01,.062),local(1.,.01,.038),.008,IRON,10,joint)
    c=group('踏板锁扣',p=v)
    for i in range(4):
        blade=emit('收光缝 %d'%i,.004,.125,.347,.781)
        power(blade,(195,.0),(204,.019),(210,.111),(217,.561),(221,1.229),(227,1.413),(236,.91),(239,.831))
        p=bpy.data.objects['升降梯 · 滑座']
        beam('上平台 · 薄镀层',(0.,.029+i*.226,.014),(.794,.069+i*.226,-.017),.012,.016,blade,.003,p)
    for y in (-.059,-.012):
        beam('锁扣立板',(.013,y,-.007),(.006,y,.597),.021,.023,STEEL,.003,c)
    for j in range(6):rod('过渡销',(-.034,-.088,.055*j),(.034,-.088,.055*j),.009,CHROME,9,c)
    rim=emit('铬内缘',0.,.264,.221,.804)
    power(rim,(187,.0),(190,.016),(192,1.111),(198,1.352),(204,1.082),(212,.561),(217,.343),(225,1.028),(239,2.4))
    beam('压条 · 直',(.022,-.152,.037),(.022,-.152,.391),.012,.02,rim,.002,c)
    beam('压条 · 横',(-.189,-.143,.019),(.026,-.143,.019),.03,.036,rim,.003,c)
    # Narrow contact lip running under the emergency sign.
    badge=group('托臂前扣',p=S.fixture)
    beam('灯箱 · 窄口',(-.639,-.383,-.167),(-.637,-.362,.126),.013,.022,rim,.003,badge)
    beam('灯箱 · 亮端',(-.816,-.383,-.159),(-.538,-.383,-.159),.035,.023,rim,.002,badge)
    for x in [-.779,-.614]:
        cyl('灯箱 · 小锁扣',(x,-.4,-.161),.013,.034,BLACK,8,badge,(90.,.0,.0))
    for i in (0,1):
        beam('托臂 · 钢板',(-.61,-.348,-.151+i*.032),(-.735,-.068,.112+i*.034),.043,.026,STEEL,.004,badge)
    for j in range(3):
        g=material('Relay '+str(j+1))
        x=(j-1)*.31
        for dx in [-.053,0.,.053]:
            box('中栅', (x+dx,-.227,.007),(.009,.013,.134),BLACK,.001,S.fixture)
        box('灯箱 · 管脚',(x,-.229,-.077),(.236,.006,.024),g,.002,S.fixture)
    # Returning tread shadow across the upper corner.
    t=bpy.data.objects['悬板 · 转盘']
    beam('悬板 · 轮轴',(-.298,-.863,-.057),(-.298,-.863,.771),.032,.056,'Flint',.006,t)
    for j in range(10):
        cyl('悬板 · 暗扣',(-.296,-.886,.066*j),.011,.013,STEEL,8,t,rot=(90.,0.,0.))
    for x in [-.156,-.014]:
        cyl('联接螺栓',(x,-.158,.022),.012,.026,BLACK,6,c,(90.,0.,0.))
    # A bent metal lip subdivides the three reflectors.
    front=S.fixture
    shell=emit('镜面 · 下回光',0.,.124,.158,.925)
    power(shell,(189,.0),(193,.061),(199,.261),(206,.724),(213,.936),(220,.711),(227,.376),(236,.063),(239,.024))
    for j in range(16):
        x=-.548+.0685*j
        if j in (4,7,12):continue
        box('灯箱 · 卷边',(x,-.227,-.135),(.066,.024,.011 if j%5 else .019),shell,.003,front)
    for i in range(17):
        x=-.518+i*.064
        box('灯箱 · 遮条',(x,-.214,-.001),(.006,.022,.191),BLACK,.001,front)
    for i in range(2):
        x=-.583+i*1.196
        box('灯箱 · 前缘直角板',(x,-.335,-.041),(.028,.096,.353),IRON,.004,front)
        box('灯箱 · 翼',(x,-.341,-.214),(.211,.119,.039),STEEL,.003,front)
    # Rotating slot light, mostly masked at the end of the shot.
    s=area('17 · 梯板擦光',(.334,-.619,.09),(-.03,-.511,.114),1.77,.213,.669,v)
    power(s,(187,.003),(193,.053),(199,.068),(205,.089),(210,.076),(216,.031),(223,.039),(239,.01))

def grate(S):
    section('16    ·    西楼暗部    /    Shaded landing')
    w=S.west
    catch=emit('西栅下 · 冷反射',.02,.117,.425,.646)
    power(catch,(187,.081),(193,.169),(200,.186),(206,.195),(215,.263),(224,.223),(239,.244))
    # A broad reflected panel just above the grate is visible only through
    # the apertures. The rods remain true silhouettes against it.
    plate=box('冷凝板 · 集水盘',(-.68,.827,-.046),(1.356,1.594,.015),catch,.002,w,rot=(-7.75,.0,.0))
    plate.location.z=-.052;plate.visible_diffuse=False;plate.visible_glossy=False
    plate.visible_shadow=False
    frame=group('西平台 · 托架',p=w)
    for x in (-.046,-1.648):
        beam('暗侧槽钢',(x,.023,-.087),(x,1.692,-.931),.063,.119,BLACK,.004,frame)
        rod('小支架',(x,1.263,-.21),(x,1.639,-.911),.021,IRON,10,frame)
    rail=bpy.data.objects['西楼 · 内层槽钢']
    mat=emit('巷口漫反射',.024,.124,.51,.489)
    power(mat,(187,.019),(199,.023),(207,.033),(216,.029),(229,.034),(239,.027))
    box('雨挡 · 背板',(-.168,-.063,.124),(3.947,.08,.279),mat,.004,rail)
    for i in range(13):
        x=-1.51+i*.247
        if not i%3:box('雨挡 · 钢片',(x,-.125,.13),(.021,.058,.303),IRON,.004,rail)
        box('雨挡 · 竖缝',(x,-.114,.116),(.009,.013,.261),'Gasket',.001,rail)
    for z in (.267,-.033):
        box('雨挡 · 下唇',(-.171,-.113,z),(3.954,.066,.034),BLACK,.003,rail)
    # Staggered service walkway across the opening just under the diagram.
    b=survey('回梯 · 支架',None,[(187,1042,676),(193,1057,709),(200,1063,745),
               (207,1061,770),(220,1038,802),(239,987,823)],.475,S.front)
    side=group('回梯 · 支撑',p=b)
    mat=emit('回梯 · 金属余光',.0,.088,.39,.63)
    power(mat,(187,.013),(191,.012),(198,.013),(205,.009),(214,.005),(227,.004),(239,.006))
    for j in range(15):
        y=-.311+j*.054
        box('回梯 · 格板',(.021,y,-.009),(.567,.029,.018),mat,.002,side)
    for x in (-.262,.297):
        box('回梯 · 纵向梁',(x,.058,-.027),(.036,.932,.094),'Flint',.005,side)
        beam('回梯 · 拉杆',(x,.335,.18),(x,-.433,-.032),.044,.057,IRON,.004,side)
    under=group('回梯 · 下挂',p=S.front)
    for j in range(6):
        y=.061+j*.158
        beam('支架阴影',(.063,y,-.115),(.872,y,-1.33),.027,.055,'Smoked plate',.004,under)
        box('扣点',(.513,y,-.704),(.096,.065,.093),'Zinc sheet',.007,under)
    # Raking light in front of the old neon, interrupted by the braces.
    p=bpy.data.objects['手势光 · 回照']
    s=area('18 · 反光檐下',(-.331,-1.104,.113),(.396,.249,.021),6.2,2.714,1.327,p)
    power(s,(187,3.4),(195,4.77),(205,16.83),(214,19.13),(223,17.77),(239,14.9))
    # Small keyhole on the unlit column, almost gone in the final pan.
    point0=survey('西楼 · 钥匙孔',None,[(187,349,407),(194,337,377),(202,325,326),
                (218,312,299),(239,312,246)],2.1)
    spark=emit('锁孔 · 亮边',.115,.18,.195,.773)
    power(spark,(187,.23),(194,.77),(202,1.29),(211,.353),(219,.0),(239,.0))
    for x,z,s0 in [(0.,0.,1.),(-.243,-.033,.58)]:
        box('小灯 · 亮点',(x,0.,z),(.021*s0,.03,.067*s0),spark,.006,point0)
    point('小灯 · 溢光',(.021,-.056,.0),.29,.187,point0)

def stains(S):
    """Correlated flow down adjoining mortar beds. No bitmaps."""
    section('17    ·    水渍与破损    /    Wear')
    rng=random.Random(796)
    from collections import defaultdict
    for name,support,x0,x1,heights,amt in [('东墙',S.east,.011,2.41,[-.128,.515,1.399,2.381],1.),
                  ('西墙',S.far,-4.01,-.012,[-.031,1.21,2.536,3.345],1.46)]:
        polys=defaultdict(list)
        for z in heights:
            for j in range(18):
                x=rng.uniform(x0,x1);b=rng.uniform(.022,.094)*amt
                for i in range(rng.randint(2,7)):
                    a=x+rng.uniform(-.84,.84)*b
                    length=rng.uniform(.03,.441)*amt*(.3+.7*(1.-abs(x-a)/b))
                    size=rng.uniform(.0014,.0097)*amt
                    y=-.004-rng.uniform(.0003,.001)
                    start=z+rng.uniform(-.01,.04)
                    edge=rng.choice(['Rising damp','Grit','Ash wet','Weather shadow','Washed ink'])
                    paths=[[],[]]
                    for k in range(8):
                        t=k/7.;left=a+rng.uniform(-.231,.231)*size+t*size*.41
                        w=size*(1.-.941*t)**.88*rng.uniform(.543,1.761)
                        for side,sign in enumerate((-1,1)):
                            paths[side].append((left+sign*w,y,start-t*length))
                    polys[(edge,z)].append(paths[0]+paths[1][::-1])
        for (edge,z),frags in polys.items():
            v=[];faces=[]
            for q in frags:
                n=len(v);v+=q
                faces.extend((n+i,n+i+1,n+14-i,n+15-i) for i in range(7))
            o=mesh('%s · 渗痕 %.2f'%(name,z),v,faces,edge,p=support)
            o.visible_shadow=False
    m=area('19 · 远楼擦光',(-3.71,-1.392,2.418),(-1.271,.031,2.546),2.,2.116,.421,S.far)
    power(m,(187,.1),(195,4.7),(204,12.21),(216,38.6),(227,86.),(239,163.))
def mill(S):
    carriage(S);grate(S);stains(S)
