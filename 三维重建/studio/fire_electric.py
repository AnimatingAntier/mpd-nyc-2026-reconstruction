"""05 • Transformer, lamps, security heads and four independent neon circuits."""
from rig import *
from fire_set import survey,pick
from alley import electrical,fixture,security
from rack_drive import smooth_keys

def cabinet(S):
    section('20    ·    配电与墙漆    /    Utility')
    o=electrical((0.,0.,0.));o.parent=S.door
    o.scale=(.978,1.079,.742);S.cab=o
    panel=next(a for a in o.children if a.name.startswith('Plate   /'))
    panel.scale=(.892,1.,.971)
    panel.location.z-=.047
    for k in panel.children:
        if k.name.startswith('Warning border'):k.scale=(.961,1.,1.185)
    for name in ('Peeling enamel','Paint transfer'):
        m=material(name)
        for n in m.node_tree.nodes:
            if n.type=='TEX_NOISE':n.inputs['Scale'].default_value*=1.811
            if n.type=='BUMP':n.inputs['Strength'].default_value=.571
    # Rubber seal plus handwritten inspection mark and the stencilled service label.
    for x in [-.269,.264]:
        for z in [-.388,.371]:
            torus('套圈',(x,-.177,z),.062,.0032,'Paint transfer',24,o,(90,0,0),s=5)
            cyl('检修栓',(x,-.176,z),.019,.008,'Gasket',6,o,(90,0,0))
    for j,s in enumerate(['RENDER','WAIT','SUFFER']):
        box('检修签',(-.203,-.187,.437-j*.035),(.197,.003,.034),'Ink',.001,o)
        type3('检修签 · '+s,s,(-.205,-.19,.437-j*.035),.0371,'Paper','FiraMono-Bold',o,(90,.1,0),1.09,depth=.0005)
    # Thin conduit and hooks cast a wedge-shaped shadow across the facade.
    for j in range(2):
        xy=[(.726,-.048,.706-j*.023),(1.182,-.048,.721-j*.023),(1.339,-.042,.72-j*.023),(2.441,-.046,.716-j*.023)]
        curve('沿墙馈线',xy,.011,'Gasket',S.east,res=1)
    shade=group('过线罩',(1.174,-.044,.698),p=S.east)
    box('铁护角',(.302,-.034,.041),(1.50,.082,.047),'Flint',.006,shade)
    box('窄压条',(.323,-.082,.027),(1.50,.012,.009),'Zinc sheet',.003,shade)
    for j in range(4):
        box('卡扣',(j*.317,-.073,.011),(.031,.093,.072),'Gasket',.004,shade)
    S.fixture=fixture((0.,0.,0.));S.fixture.scale=(.789,.762,.771);S.fixture.parent=S.lamp
    S.fixture.location.x=-.016
    for child in S.fixture.children:
        if child.name.startswith(('Visor','Base')):child.data.materials[0]=material('Flint')
        if child.type=='LIGHT':
            power(child,(188,.006),(195,.347),(211,1.46),(216,1.88),(225,.713),(239,.164))
        if child.name.startswith('Filament'):
            child.location.x*=.965
            child.location.y=-.223
            child.location.z+=.024
            child.scale.x=.927
    # Dense rolled louvres on the glass with a shaded sill and bracket.
    for j in range(29):
        x=-.586+j*.0421
        box('遮光栅 · 内层',(x,-.206,.003),(.0048,.006,.26),'Flint',.0012,S.fixture)
    tic=emit('Warning strip',.01,.018,.327,.669)
    power(tic,(187,.001),(191,.053),(195,.121),(202,.96),(209,2.46),(216,1.38),(223,.73),(230,.164),(239,.09))
    for x in (-.31,0.,.31):
        for i in (-1,1):
            box('发丝灯', (x+i*.034,-.193,.031),(.009,.011,.162),tic,.002,S.fixture)
    box('灯箱 · 底座',(-.01,-.066,-.191),(1.36,.219,.064),'Gasket',.006,S.fixture)
    box('灯箱 · 底座唇',(-.01,-.222,-.188),(1.389,.011,.023),'Zinc sheet',.004,S.fixture)
    foot=group('托臂',(-.597,-.119,-.214),p=S.fixture)
    for x in (.0,1.206):
        box('牛腿',(x,-.001,.052),(.083,.531,.204),'Flint',.011,foot)
        rod('灯箱立挺',(x,-.229,.016),(x,-.229,.502),.027,'Gasket',12,foot)
    for j in range(2):
        rod('灯箱引线',(-.009,-.148,.107-.062*j),(-.663,-.149,.117-.062*j),.008,'Lacquer wire',14,foot)
    # Material and the wall spill have different schedules.
    power('Backup filament',(187,.003),(189,.118),(191,1.596),(193,2.578),(198,10.7),
       (204,27.6),(210,47.8),(217,40.1),(223,17.3),(231,3.14),(236,1.75),(239,2.38))
    # Three independently timed contactors in the light box.
    banks={}
    for j,levels in enumerate([
        [.009,.139,.867,2.18,8.77,21.2,46.,34.,27.1,12.74,.021,.004],
        [.003,.134,1.45,3.017,.158,.037,.098,23.,28.,18.,8.7,6.4],
        [.011,.147,1.245,1.8,12.7,31.,41.,1.28,.021,.018,2.32,3.98]]):
        m=emit('Relay '+str(j+1),.037,.072,.271,.267)
        power(m,*zip([187,189,191,193,198,204,210,217,223,231,236,239],levels))
        banks[j]=m
    power(banks[1],(212,.286),(214,3.425))
    power(banks[0],(232,6.922),(234,.068))
    power(banks[2],(216,5.79),(219,.09),(232,.048),(234,.446))
    for child in S.fixture.children:
        if child.name.startswith('Filament'):
            x=child.location.x
            # box() instances share topology; separate lamp glasses before
            # assigning the contactor so a late bank cannot rewire the others.
            if child.data.users>1:child.data=child.data.copy()
            child.data.materials[0]=banks[0 if x<-.154 else (1 if x<.154 else 2)]
            if child.location.z<-.024:child.location.z-=.021
            if child.dimensions.z>.13:child.scale.z=1.154
        if child.name.startswith('发丝灯'):child.location.y=-.198
    for i in range(10):
        box('压纹栅片',(.372+i*.011,-.198,.022),(.006,.022,.234),'Flint',.001,S.fixture)
    from fire_surface import stencil,transform
    stencil(S)
    transform(S)
def heads(S):
    section('22    ·    监控探头    /    Observe')
    a=survey('43 · 下探头支架',None,[(187,812,275),(195,803,238),(204,786,195),(216,765,177),
                                      (227,766,164),(239,758,159)],-.53,S.far)
    S.c1=security((.009,.031,.031),-5.0,a)
    S.c1.parent.scale=(.792,.736,.679)
    # The heads tilt down together, then the lower camera pans away.
    rotate(S.c1,(187,(19,0,17)),(196,(28,0,22)),(205,(19,0,38)),(216,(21,0,68)),(226,(9,0,70)),(239,(7,0,88)))
    for i,dz in enumerate([.394,.784]):
        q=security((-.092-.112*i,.079,.014+dz),-23.,a,phase=-4)
        q.parent.scale=(.828,.619,.654)
        row=q.parent.location.copy()
        loc(q.parent,(187,row),(196-i*2,row),(204-i*2,row+V((.427,.178,-.03))),(214-i*2,row+V((1.021,.981,.0))))
        bulb=emit('Scanner lamps '+str(i),.356,.19,.24,.607)
        power(bulb,(187,3.11),(192,2.97),(199,1.37),(201,.047),(205,.001))
        ball('监控头灯',(0.,-.364,.061),.017,bulb,9,q)
        rotate(q,(187,(19,0,23)),(196,(15,0,21)),(205,(21,0,28)),(216,(22,0,76)),(239,(27,0,89)))
    rod('固定导轨',(.136,.143,-.193),(.136,.143,.511),.012,'Flint',16,a)
    for k in range(2):box('支架',(.023,.242,.312*k),(.094,.333,.086),'Flint',.007,a)
    b=survey('44 · 上探头支架',None,[(187,969,159),(195,962,116),(201,954,94),(211,934,73),
                                           (216,932,52),(225,919,31),(239,908,15)],1.91)
    S.c2=security((.01,.039,.082),-21.,b,phase=-14.)
    S.c2.parent.scale=(.691,.53,.72)
    S.c2.parent.location.x=.091
    rod('探头管架',(.017,.031,-.13),(.017,.031,2.11),.056,'Gasket',18,b)
    for i in range(3):
        box('叶片支架',(-.067,-.046,.141+.099*i),(.437,.343,.036),'Fire iron',.004,b,(16,0,-21))
        ball('状态二极管',(-.178,-.23,.151+.099*i),.0079,'Dull',10,b)
    for i,q in enumerate([S.c1,S.c2]):
        lensled=emit('Infrared '+str(i),.167,.266,.212,.367)
        power(lensled,(187,1.37),(194,2.68),(201,1.973),(208,.091),(216,.007),(239,.003))
        ball('光学镜头 · 指示灯',(-.019,-.378,.016),.0127,lensled,12,q)
    c=survey('西侧机架',None,[(187,359,394),(200,351,318),(220,331,293),(239,320,285)],2.934)
    S.c3=security((.14,.379,.061),-.55,c,phase=37.)
    box('监控头电池仓',(.005,-.016,.011),(.216,.183,.159),'Flint',.019,c)
    glow=emit('Focus led',3.,.34)
    ball('焦点指示灯',(.045,-.174,.016),.016,glow,12,c)
    ball('焦点指示灯 · 下位',(-.087,-.181,-.037),.008,glow,11,c)
    power(glow,(187,1.07),(195,1.53),(201,1.74),(209,1.231),(218,.001),(239,.034))
def handsign(S):
    section('23    ·    手势与双闪电    /    Neon')
    # Actual bent glass fixed in the wall plane. The nearer beam and grille
    # interrupt the wristband independently from the circuit power.
    p=survey('ROCK    /    霓虹灯',None,[(187,497,552),(197,489,529),(204,484,517),
       (209,482,514),(216,484,518),(228,486,524),(239,489,530)],-2.581,S.far)
    S.hand=p;atframe(216)
    loc0=p.matrix_world.translation.copy()
    def pt(x,y,d=0.):return pick(216,x,y,Y=loc0.y+d)-loc0
    power(emit('Neon palm',.001,.084,.21,.012),(187,.0),(203,.0002),(204,.212),(206,.857),(208,1.991),
            (210,4.91),(212,8.981),(214,7.443),(218,4.821),(225,7.311),(231,6.713),(237,5.211),(239,5.913))
    power(emit('Neon wrist',.001,.156,.211,.12),(187,.0),(203,.0),(204,.443),(207,1.106),(211,14.42),
            (212,15.212),(218,9.96),(225,11.341),(236,7.416),(239,5.661))
    power(emit('Neon left strike',.0,.031,.231,.15),(187,0.),(212,.0),(214,.07),(217,.469),(219,1.01),
           (222,5.33),(225,4.765),(229,6.388),(232,4.671),(234,3.811),(236,2.633),(237,1.547),(239,.987))
    power(emit('Neon right strike',.0,.031,.231,.15),(187,.0),(215,.0),(217,.279),(218,.501),(220,1.495),
           (223,6.39),(226,4.44),(229,1.496),(231,.621),(233,1.12),(235,3.906),(239,5.452))
    def glass(name,points,m='Neon palm',r=.00553,tube=True):
        coords=[pt(*q) for q in points]
        c=curve(name,coords,r,m,p,res=2,soft=tube)
        curve(name+' · 铅底',[pt(*q,.026) for q in points],r*1.683,'Flint',p,res=1,soft=tube)
        return c
    glass('拇指与食指',[(471,562),(468,552),(466,538),(462,531),(457,525),(451,519),
         (449,516),(455,511),(462,512),(469,521),(474,523),(478,514),(490,466),(492,461),
         (495,459),(498,462),(497,467),(484,520),(482,527),(486,530),(489,527)])
    glass('中指',[(484,520),(493,502),(496,497),(499,496),(503,497),(502,503),(492,527),(489,530),(486,527),(490,520)])
    glass('无名指',[(493,521),(503,503),(507,500),(511,503),(510,508),(499,526),(495,530),(491,529),(491,525)])
    glass('小指',[(509,508),(523,482),(526,479),(530,482),(528,487),(513,519),(507,536),(501,550),(498,556)])
    glass('手掌线',[(483,535),(485,540),(486,548),(481,555),(473,560)])
    glass('拇指甲',[(450,516),(454,516),(456,520)],r=.0049)
    glass('食指节',[(481,508),(484,507),(488,506)],r=.0047)
    glass('小指节',[(505,514),(510,513),(513,516)],r=.0064)
    glass('扣带',[(469,561),(465,573),(463,582),(465,584),(481,582),(498,577),(500,568),
                    (501,559),(499,557),(486,562),(472,566),(469,565)],'Neon wrist',.0074)
    for i in range(3):
        glass('扣眼 %d'%(i+1),[(472+10*i+2.79*cos(t*pi/8),575-2.249*i+3.377*sin(t*pi/8)) for t in range(18)],'Neon wrist',.00561)
    glass('闪电 · 左',[(475,510),(468,485),(465,490),(459,476),(462,504),(467,498),(475,510)],'Neon left strike',.0056,False)
    glass('闪电 · 右',[(506,494),(514,471),(517,475),(527,453),(519,482),(515,478),(506,494)],'Neon right strike',.0056,False)
    for x,y in [(459,520),(487,512),(511,515),(470,561),(495,565)]:
        rod('霓虹卡脚',pt(x,y,.021),pt(x,y,.153),.008,IRON,10,p)
    glowbase=survey('手势光 · 回照',None,[(189,497,549),(204,484,517),(216,484,518),(239,489,530)],-.306,S.far)
    spill=point('手势映光',(-.063,-.204,.067),.03,.286,glowbase)
    power(spill,(187,.0),(204,.0),(208,1.73),(212,4.53),(215,2.86),(221,2.16),(225,3.15),(239,2.02))
    # Soft secondary reflection where the tungsten light grazes the wall.
    cowl=survey('手势光 · 背板',None,[(189,512,596),(204,493,557),(216,491,555),(239,493,565)],-.488,S.far)
    small=spot('手势灯 · 背板',(-.261,-.31,.164),(.093,.359,.068),.0,39.,.087,.701,cowl)
    power(small,(187,.0),(204,.003),(209,.151),(214,.857),(220,.716),(226,.603),(234,.68),(239,.46))
    # Beam in front of the sign. Its shadow sweeps the wrist at the cut.
    c=survey('遮挡梁 · 动支座',None,[(187,478,618),(194,482,613),(201,484,556),(206,484,537),(213,484,556),
        (218,484,561),(230,484,569),(239,484,575)],2.982)
    strap=box('护栏 · 近侧遮罩',(.0,0.,0.),(3.17,.067,.073),'Gasket',.009,c)
    strap.rotation_euler.y=rad(-.64)
    strap.dimensions=(2.98,.064,.056)
    scale(strap,(187,1.02),(207,1.),(221,.968),(239,.937))
    bar=survey('竖杆 · 支座',None,[(187,500,552),(204,482,560),(213,478,573),(221,470,587),(239,455,612)],3.01)
    rod('竖撑',(0,0,-1.2),(.0,.0,.117),.023,DARK,12,bar)
def cables(S):
    section('24    ·    跨街管线    /    Lines')
    for j in range(2):
        p=survey('上引线 · %d'%j,None,[(187,603,279),(195,599,231),(209,582,192),(222,568,188),(239,548,199)],.743)
        f0=216;atframe(f0);u=p.matrix_world.translation
        def to(x,y):return pick(f0,x,y,Y=u.y)-u
        curve('跨楼缆', [to(x,y+j*(36.-max(0,x)*.016)) for x,y in [(-96,251),(285,249),(627,246),(924,252),(1371,239)]],
             .022 if j!=1 else .0091,BLACK,p,res=2,soft=True)
    for k in range(2):
        rod('深巷管线',(-9.2+k*.132,1.67,-1.),(-9.171+k*.132,1.68,15.),.065,'Flint',16)
def circuits(S):
    cabinet(S);heads(S);handsign(S);cables(S)
