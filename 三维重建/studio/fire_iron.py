"""05 • Wall construction and two functional steel landings.
The near roof, swing flight, slats, brackets, pipework and railings belong
to different parents. The corner light and edge catches are actual BSDFs.
"""
from rig import *
from fire_set import survey
from alley import wall
I='Fire iron';Zn='Zinc sheet';D='Flint'
def strap(n,a,b,w,h,m,o,r=.003):return beam(n,a,b,w,h,m,r,o)
def pin(n,x,y,z,p,r=.015):
    cyl(n,(x,y,z),r,r*.91,Zn,6,p,rot=(90,0,0),b=r*.116)
def blocks(S):
    rnd=random.Random(1056)
    section('02    ·    东楼    /    Facing')
    # Courses with a continuous wall behind the open joints.
    base=S.east
    box('转角墙面',(2.387,.214,2.79),(4.762,.37,11.67),'Concrete',.011,base)
    box('侧墙阴面',(.14,5.657,2.52),(.22,11.17,13.2),'Ash wet',.011,base)
    rows=[-3.271,-2.162,-1.212,-.128,.515,1.399,2.381,3.273,4.17,5.308,6.31,7.51,8.7]
    for i,(z0,z1) in enumerate(zip(rows,rows[1:])):
        cols=[0.,.288,1.916,3.312,4.74] if i%2==0 else [0.,1.738,3.134,4.74]
        for x0,x1 in zip(cols,cols[1:]):
            m=rnd.choice(['Limestone','Grit','Spalling','Limestone'])
            box('旧水泥 · 砌块',((x0+x1)*.5,.042+rnd.uniform(-.002,.002),(z0+z1)*.5),
                (x1-x0-.004,.084,z1-z0-.0097),m,.003,base,seg=1)
            for _ in range(3):
                x=rnd.uniform(x0+.026,x1-.032);h=rnd.uniform(.04,.36)
                curve('砂眼与流痕',[(x,-.002,z1),(x+rnd.uniform(-.008,.007),-.002,z1-.69*h),
                   (x+rnd.uniform(-.004,.008),-.003,z1-h)],rnd.uniform(.001,.005),'Rising damp',base,res=0)
        if -.5<z0<2.7:
            for j in range(68):
                x=rnd.uniform(.017,2.54);w=rnd.uniform(.003,.046)
                curve('缝边风化',[(x,-.005,z0+rnd.uniform(-.004,.004)),
                   (x+w*.8,-.005,z0-rnd.uniform(.004,.016)),(x+w*1.04,-.005,z0-.003)],rnd.uniform(.001,.005),rnd.choice(['Ash wet','Concrete','Limestone','Rising damp']),base,res=0)
    for x in (1.854,2.162):
        y=-.044
        rod('立管',(x,y,-2.3),(x,y,6.782),.038,'Gasket',22,base)
        for z in [-.68,.512,1.781,3.]:
            cyl('管箍',(x,y,z),.049,.072,Zn,22,base,b=.003)
    for k in range(119):
        x=rnd.uniform(.14,2.39);z=rnd.uniform(-.4,2.)
        size=rnd.uniform(.001,.016)
        curve('雨锈',[(x,-.003,z),(x+size*.5,-.004,z-.014),(x+size*.8,-.003,z-rnd.uniform(.027,.245))],
                rnd.uniform(.0008,.003),rnd.choice(['Ash wet','Concrete','Grit','Spalling']),base,res=0)
    section('03    ·    西楼    /    Light well')
    b=S.far
    w=wall('远墙 · 灰泥',-8.78,0.,0.,-7.3,9.1,1.654,1.115,86);w.parent=b
    box('侧面转角',(-.111,4.289,-.12),(.205,8.483,17.375),'Marker soot',.016,b)
    for x in (-.081,-.192,-.375,-3.74,-4.18,-4.36):
        size=rnd.uniform(.008,.027)
        cyl('沿墙管',(x,-.06,.022),size,14.95,BLACK,18,b)
        for z in [-3.11,-1.42,.321,2.197,4.2,6.]:cyl('沿墙管箍',(x,-.061,z),size*1.31,.061,STEEL,18,b,b=.005)
    for x in [-5.01,-2.778,-1.322]:
        for z in [-5.31,-3.315,4.847]:
            box('窗台底板',(x,-.037,z),(1.262,.063,1.944),D,.014,b)
            box('窗玻璃',(x,-.087,z),(1.062,.084,1.741),GLASS,.01,b)
            for i in (0,1):
                box('窗楣',(x,-.137,z-.937+1.875*i),(1.326,.231,.114),'Concrete',.013,b)
                box('立框',(x-.412+.813*i,-.132,z),(.043,.069,1.87),I,.004,b)
            for v in (-.534,0,.534):box('横档',(x,-.147,z+v),(1.03,.057,.037),BLACK,.003,b)
    for z in (-2.306,-.514,2.647):
        box('墙体分界',(-2.635,-.017,z),(5.262,.043,.054),'Ash wet',.007,b)
    # The recess between buildings remains a genuine opening.
    box('暗巷尽头',(-6.3,19.6,4.8),(15.9,.21,26.3),DARK)
    for x in [-7.72,-5.735,-4.23,-3.214]:
        z=3.3
        box('纵梁',(x,11.,z),(.314,.611,22.),D,.022)
def west(S):
    section('11    ·    远处栈桥    /    Grille')
    p=S.west
    rail=mat('Dark rails',.018,.594,.608,.083,37.,grain=.8)
    shade=mat('Smoked plate',.008,.19,.62,.093,26.,grain=.82)
    # Landing recedes to the wall. Three distinct layers of crossbars.
    width=4.048;depth=1.826
    grille=emit('Return grille',.017,.072,.471,.774)
    power(grille,(187,.019),(193,.026),(201,.042),(214,.036),(227,.049),(239,.043))
    for j in range(34):
        x=-.048-j*width/34.
        strap('西平台格栅',(x,-.015,-.019),(x,depth,-.252),.048,.044,D,p,.0024)
        if j<13:strap('格条 · 反面溢光',(x,.014,-.044),(x,depth-.09,-.274),.029,.009,grille,p,.001)
    for x in [0,-.059,-1.542,-2.794,-4.064]:
        strap('槽钢',(x,-.075,-.041),(x,depth,-.289),.119,.106,D,p,.009)
    for y in [-.035,1.769]:
        z=-.037-.126*y
        box('西平台边梁',(-2.018,y,z),(4.162,.104,.138),I,.009,p)
    for k,h in enumerate((.471,.816,1.185)):
        r=.0152 if k<2 else .025
        rod('西侧扶手',(-4.056,-.023,h),(0,-.023,h),r,rail,16,p)
        rod('西侧回栏',(0,-.023,h),(.063,1.778,h-.217),r,rail,16,p)
        rod('背侧栏边',(-4.046,1.752,h-.217),(.063,1.778,h-.217),r,shade,14,p)
    for x in [-4.03,-3.287,-2.03,-1.07,-.054,.0]:
        rod('立柱',(x,-.022,0.),(x,-.022,1.209),.021,rail,14,p)
        cyl('焊座',(x,-.022,.051),.036,.071,I,16,p,b=.007)
    for y in [1.002,1.763]:
        rod('立柱',(.043,y,-.14*y),(.043,y,1.193-.122*y),.022,rail,14,p)
    for x in [-.051,-2.17,-4.014]:
        strap('支座',(x,-.013,-.074),(x,2.041,-1.468),.085,.131,I,p,.008)
        box('墙靴',(x,1.993,-1.037),(.137,.182,1.641),D,.012,p)
        for i in range(5):pin('墙面螺钉',x,1.896,-.394-i*.319,p,.031)
    # Salt, soot, chipped edges and traces of water on the brickwork.
    rng=random.Random(6243)
    for j in range(71):
        x=rng.uniform(-3.65,-.046);z=rng.choice([1.608,1.632,1.657,1.692,1.741,2.103])
        r=rng.uniform(.008,.071);dz=rng.uniform(.045,.241)
        curve('雨渍',[(x-r,-.023,z),(x,-.024,z+.006),(x+.005,-.022,z-dz)],rng.uniform(.001,.009),
             rng.choice(['Ash wet','Marker soot','Grit','Limestone','Rising damp']),S.far,res=0)
    # Dark stair disappearing under the landing on the left.
    for k in range(11):
        x=-2.723-.21*k;z=-.436-.139*k
        box('背楼台阶',(x,1.158,z),(.243,1.342,.056),shade,.005,p)
    for y in [.425,1.86]:
        strap('梯梁',(-2.722,y,-.455),(-5.033,y,-1.939),.064,.131,shade,p,.006)
    for x in [-3.955,-4.115]:
        rod('排水', (x,.757,-4.4),(x,.757,6.488),.074,I,24,p)
    # Inner beam behind the neon glass.
    q=survey('西楼 · 内层槽钢',None,[(187,523,584),(198,506,526),(205,501,487),(216,497,444),
        (225,496,421),(239,499,407)],1.686,p)
    tide=emit('West crossbeam',.023,.066,.584,.228)
    power(tide,(187,.079),(195,.081),(205,.065),(216,.047),(227,.045),(239,.051))
    box('槽钢覆板',(-.039,.091,-.045),(3.312,.069,.393),tide,.003,q)
    for i in range(8):
        x=-1.511+i*.391
        pin('压接铆钉',x,.042,-.181,q,.019)
    for z in (.164,-.216):
        box('槽钢压边',(0.,.021,z),(3.376,.129,.062),I,.004,q)
        box('槽钢刮痕',(0.,-.039,z-.031),(3.387,.006,.014),Zn,.001,q)
    # Lower deck just grazing the bottom of the frame.
    lower=group('西层 · 下平台',(-.203,.0,-3.668),p=p)
    for j in range(22):
        y=2.08*j/22
        box('檐下格条',(-1.931,y,-.017-.082*y),(3.6,.047,.053),I,.004,lower)
    for y in (0,1.95):
        box('檐口',(-1.912,y,-.048),(3.711,.156,.141),D,.011,lower)
def east(S):
    section('12    ·    近处栈桥    /    East')
    p=S.front;h=S.handrail
    # The lift extends slightly while it enters the shot. Measured on the
    # eyeline at x = 1170 in the layout camera, then solved back to Z.
    scale(h,(187,(.985,1,.92)),(193,(1.,1,.942)),(200,(1.,1,.962)),(205,(1.,1,.976)),
        (211,(1.,1,.996)),(216,(1.,1,1.003)),(223,(.995,1,.999)),(239,(.986,1,1.004)))
    edge=emit('Steel wet edge',.0,.265,.209,.875)
    power(edge,(187,.009),(191,.163),(194,.406),(204,.806),(212,1.577),(220,1.913),(224,1.124),(230,.895),(239,.754))
    foot=emit('Hot foot',.13,.285,.23,.87)
    power(foot,(186,.71),(191,1.17),(196,1.76),(204,.817),(211,.461),(219,.119),(225,.507),(231,.973),(240,1.367))
    splay=emit('Grate chase',.0,.321,.242,.682)
    power(splay,(186,.0),(190,.008),(193,.067),(202,.112),(209,.205),(213,.234),(215,.047),(220,.071),(224,.191),(230,.23),(239,.245))
    w=1.435;depth=2.052
    for i in range(21):
        y=.025+.097*i
        box('东侧格板',(w*.5,y,-.038),(w-.022,.057,.046),I,.002,p)
        box('踏板反光压边',(w*.5,y-.025,-.061),(w-.038,.012,.008),splay,.002,p)
    for x in (.041,w-.024):
        box('檐底钢梁',(x,depth*.5,-.079),(.041,depth,.054),D,.003,p)
    box('槽钢 · 面板',(w*.5,-.007,-.049),(w,.079,.093),I,.005,p)
    box('槽钢 · 亮唇',(w*.5,-.056,-.005),(w+.008,.033,.019),Zn,.003,p)
    box('槽钢 · 踢板',(w*.5,-.048,-.087),(w+.006,.027,.027),Zn,.004,p)
    box('槽钢 · 正面',(w*.5,-.051,-.041),(w-.001,.008,.039),ALLOY,.001,p)
    for i in range(16):pin('浮铆钉',.039+i*.087,-.061,-.05,p,.0062)
    # Thin balusters and rolled catch strip along each rail.
    for x in (.0,1.339):
        box('直通立挺',(x,-.021,.388),(.024 if x<1 else .064,.04,.797),I,.003,h)
        rod('立挺 · 包边',(x+.011,-.041,.012),(x+.011,-.041,.784),.0042 if x<1 else .0063,edge,10,h)
        for z in (.016,.763):
            box('钢扣',(x,-.048,z),(.071,.046,.061),Zn,.004,h)
            pin('紧固栓',x,-.076,z,h,.011)
    for j,z in enumerate([.348,.553,.784]):
        r=.0152 if j==2 else .0096
        rod('扶手 · 东侧 %d'%j,(.0,-.019,z),(1.446,-.019,z),r,I,20,h)
        rod('扶手亮缘 %d'%j,(.007,-.027,z-r*.68),(1.456,-.027,z-r*.68),r*.548,edge,12,h)
        rod('侧回栏',(.0,-.02,z),(-.003,.486,z),r*.63,D,16,h)
        rod('后栏',(.0,1.921,z),(1.337,1.921,z),r*.837,D,14,h)
    for y in [1.864]:
        x=.02
        box('侧挺',(x,y,.362),(.029,.029,.756),I,.003,h)
    for i in range(6):
        x=.07+i*.21
        rod('导轨',(x,1.941,.006),(x,1.941,.734),.012,D,12,h)
        if i:rod('折角斜撑',(x-.207,1.941,.666),(x,1.941,.083),.019,I,12,h)
    # Main stringer with discontinuous light spill on its girder and top bead.
    rib=emit('Zinc sheen',.0,.188,.31,.789)
    power(rib,(187,.524),(191,.571),(194,.594),(200,.476),(206,.282),(212,.008),
          (217,.051),(224,.181),(230,.232),(239,.281))
    box('受光槽钢',(.753,-.061,-.083),(1.385,.014,.033),rib,.003,p)
    box('梁鼻',(.753,-.061,-.022),(1.385,.016,.009),rib,.003,p)
    pinstripe=emit('High-voltage streak',.0,.178,.257,.827)
    power(pinstripe,(187,7.19),(191,6.63),(197,6.3),(207,5.37),(212,4.35),(216,4.831),(221,5.372),(229,6.371),(239,6.844))
    # The two bright lower rails share a bearing but sit at distinct depths.
    for k,z in enumerate([-.111,-.06]):
        y0=.075+.018*k;xx=.387+.022*k
        strap('檐下斜撑',(xx,y0,z),(xx,2.14,z-.033),.046,.041,Zn,p,.003)
        strap('檐下双光轨',(xx-.031,y0,z-.013),(xx-.031,2.14,z-.039),.021,.037,foot if k else pinstripe,p,.002)
        strap('沿边',(xx-.011,y0,z-.024),(xx-.011,2.14,z-.057),.032,.01,rib,p,.001)
    for k in range(10):
        yy=.056+.173*k
        box('光轨固定环',(.396,yy,-.089-.002*k),(.035,.013,.032),I,.004,p)
        pin('方孔',.341,yy-.011,-.131-.003*k,p,.0061)
    # Back of a louvred stair, seen only through the thin handrails.
    # The four banks pick up the search light one after the other.
    for j in range(6):
        x=1.422-.022*j
        q=group('后排扁铁 %d'%(j+1),(-.084,.139+.003*j,.052+.115*j),p=p)
        gl=emit('Blade bank '+str(j),.001,.037,.281,.734)
        power(gl,(187,.0),(191,.0004),(198,.017),(200+j,.061),(203+j,.183+.005*j),
           (207+j,.007),(211+j,.001),(232,.0004),(239,.001))
        for a in range(3):
            z=.028*a
            box('水平百叶',(x*.5,.014,z),(x,.030,.014),'Ditch',.0015,q)
            box('底亮边',(x*.5,-.017,z-.008),(x,.011,.0047),gl,.001,q)
        for col in (.287,.706,1.069):pin('片间固定',col,.003,.045,q,.009)
    for j in range(3):
        q=group('立挺 · 托架 %02d'%j,(.359+.324*j,.064,.076),p=p)
        strap('下背带',(0,0,.01),(.20,.001,.115),.019,.021,I,q)
        strap('直撑',(.194,.007,.017),(.194,.007,.253),.017,.023,I,q)
        box('方角',(.194,.006,.031),(.043,.013,.042),I,.004,q)
    lip=emit('Side swage',.01,.13,.367,.775)
    power(lip,(187,.001),(195,.013),(201,.048),(207,.179),(215,.346),(223,.511),(231,.097),(239,.089))
    for j in range(3):
        x=.27+j*.356
        strap('坎肩 · 斜撑',(x,.026,.251),(x+.259,.025,.023),.024,.012,I,p,.001)
        strap('坎肩 · 细线',(x,.021,.239),(x+.259,.019,.011),.008,.005,lip,p,.001)
    # The underside of the upper flight slides across the glass in the
    # first half of the shot before another flight takes over above.
    v=survey('接板 · 贴墙端',None,[(187,1381,141),(193,1371,192),(199,1372,183),
       (204,1362,203),(211,1355,216),(216,1344,220),(223,1339,226),(231,1322,233),(239,1308,234)],-.063,p)
    bright=emit('Travelling lift',.0,.251,.244,.704)
    power(bright,(187,0.),(190,.285),(194,2.61),(198,2.016),(203,1.47),
        (209,.119),(217,.031),(228,.012),(239,.009))
    frontglow=emit('Lift edge',.001,.156,.217,.838)
    power(frontglow,(187,.006),(190,.235),(194,2.47),(199,3.42),(205,2.411),(209,1.893),(215,1.764),(220,1.973),(239,2.63))
    frame=group('接板 · 层架',(.017,.021,.043),p=v)
    loc(frame,(187,(.071,-.051,.046)),(200,(.0,.008,.06)),(216,(.0,.023,.04)),(239,(.0,.051,.023)))
    for i in range(5):
        z=.083*i+.066
        box('上层梁底 · 窄板',(-.094,.339,z),(.203,.062,.027),I,.003,frame)
    for j in range(3):
        y=.051-.071*j
        box('端梁托板',(.0,y,.577),(.047,.044,1.133),I,.004,v)
        strap('端面亮缘',(.028,y-.021,.033),(.028,y-.021,1.113),.018,.033,frontglow,v)
    # Cantilever plates, facing the other way in depth.
    face=emit('Cantilever',.0,.052,.359,.783)
    power(face,(187,.0),(192,.035),(194,.102),(197,.137),(202,.241),(211,.036),
             (217,.019),(225,.011),(239,.013))
    # A slaved carriage rolls out and folds upward behind the fixed
    # standard. Both exposed edges change foreshortening under the lamp.
    tray=group('悬板 · 转盘',p=v)
    rotate(tray,(187,(8.,2.,-1.)),(193,(8.,2.,-1.)),(199,(4.,1.,1.)),
           (207,(1.,0.,4.)),(211,(.1,.6,6.)),(216,(1.,4.,9.)),
           (221,(.5,19.,13.)),(226,(-6.,29.,16.)),(239,(-12.,36.,18.)))
    loc(tray,(187,(-.017,.064,.0)),(193,(-.017,.064,.0)),(199,(-.024,.011,-.028)),
        (207,(-.028,.026,-.041)),(214,(-.041,.031,-.021)),
        (220,(-.059,.033,.082)),(226,(-.091,.076,.169)),(239,(-.132,.097,.361)))
    for j in range(8):
        z=.02+j*.088
        q=group('悬板 %02d'%j,(-.032,.014,z),p=tray)
        strap('上层梁底 · 拐角',(0,0,0),(-.301,-.792,-.026),.056,.063,I,q,.004)
        strap('上层梁底 · 锌板',(.026,-.052,.014),(-.289,-.826,-.011),.008,.054,face,q,.001)
        strap('上层梁底 · 侧翼',(.033,-.068,-.024),(-.284,-.858,-.055),.014,.019,bright,q,.002)
        pin('悬板螺栓',-.29,-.841,-.015,q,.009)
    # The end of the lift catches a different light at the cut.
    lip=emit('Last step',.003,.082,.334,.709)
    power(lip,(187,.0),(203,.005),(212,.118),(222,.033),(229,.311),(236,1.41),(239,1.761))
    for j in range(5):
        z=.112*j+.057
        x=-.674-j*.038
        strap('升降梯 · 灯缝',(x,-.098,z),(x-.562,-.109,z+.026),.047,.046,D,v)
        strap('升降梯 · 细边',(x,-.124,z-.024),(x-.562,-.137,z-.004),.013,.009,lip,v,.001)
    strap('斜拉 · 低位',(-.794,-.109,.081),(-1.201,-.114,-.237),.052,.044,ALLOY,v)
    strap('斜拉 · 亮边',(-.797,-.136,.073),(-1.201,-.141,-.242),.012,.008,lip,v,.001)
    box('托板 · 下缘',(-.041,-.057,.019),(.227,.261,.046),I,.003,v)
    box('托板 · 前沿',(-.161,-.11,.014),(.253,.064,.044),frontglow,.004,v)
    for i in range(3):pin('托板铆钉',-.256+i*.073,-.147,.015,v,.013)
    # Telescoping stair and guard above the landing, dark through the lead-in.
    section('13    ·    上层梯段    /    Lift')
    u=survey('升降梯 · 滑座',None,[(185,1283,303),(188,1224,248),(193,1164,176),
        (199,1141,107),(204,1094,82),(211,1021,64),(218,961,78),(225,965,91),(233,975,70),(241,994,53)],.267)
    S.flight=u
    rotate(u,(187,(0,-1.6,-4)),(207,(0,0,0)),(239,(0,1.1,1.4)))
    tread=emit('Step glint',.001,.267,.212,.84)
    power(tread,(187,.0),(192,.023),(199,.19),(203,.121),(209,.064),(216,.07),(224,.31),(231,.631),(239,.932))
    for j in range(12):
        y=.139*j
        z=.138*j
        box('钢踏板',( .456,y,z),(1.129,.142,.044),I,.005,u)
        box('防滑铜条',(.459,y-.062,z-.016),(1.129,.016,.016),tread,.003,u)
        for xx in [.072,.15,.477,.886,1.112]:
            cyl('踏板栓',(xx,y-.058,z-.021),.014,.022,Zn,8,u)
        if j%3==0:box('立板',(.638,y,z+.059),(1.181,.022,.097),D,.003,u)
    for x in [0,.824,1.212]:
        strap('上层梯梁',(x,-.034,-.079),(x,1.741,1.633),.071,.116,I,u,.007)
        strap('连接翼',(x,-.033,-.109),(x,1.609,-.125),.052,.113,Zn,u,.004)
        if x<.9:
            for j in range(17):
                yy=.096*j
                box('底层扁钢',(x+.214,yy,-.083),(.428,.039,.018),I,.002,u)
    for x in [0.]:
        strap('回转撑脚',(x,.021,-.078),(x-.624,.021,-.577),.042,.049,I,u,.003)
        strap('铝包边',(x,.018,-.103),(x-.624,.021,-.598),.018,.012,Zn,u,.002)
    for x in [.0,.104]:
        for j in range(22):
            y=.073*j
            pin('双列铆钉',x,y,-.166,u,.011)
    for k in range(7):
        x=.037+k*.083
        strap('上檐压条',(1.327-x,.283,-.179),(1.327-x,1.168,-.137),.043,.043,I,u,.003)
    # A second flight is visible through the open rails. Corner-mounted
    # double stringers catch the travelling light through the framing.
    v=group('背向折梯',(.011,.171,.092),p=p)
    for i in range(10):
        x=.087+i*.119;z=.068+i*.102
        box('窄踏步',(x,.825,z),(.132,.427,.018),I,.002,v)
        box('防滑筋',(x-.061,.823,z-.012),(.011,.431,.008),Zn,.001,v)
    for y in (1.116,):
        strap('内斜撑',(.076,y,-.031),(1.278,y,1.011),.046,.069,I,v,.005)
        rod('内斜栏',(0.,y,.379),(1.287,y,1.51),.006,D,12,v)
        for i in range(5):
            x=.112+.231*i;z=.076+.198*i
            rod('小立柱',(x,y,z-.04),(x,y,z+.415),.011,I,12,v)
    # Lower return and recessed grate, partially obscured below the service pipe.
    section('14    ·    下层支架    /    Return')
    low=group('近侧 · 下行梯',(-.397,1.103,-.151),p=p)
    for j in range(14):
        x=.11-j*.177;z=-.113*j
        box('下行板',(x,.187,z),(.191,.766,.031),D,.002,low)
        box('下行板鼻口',(x,.185,z-.018),(.016,.773,.012),Zn,.002,low)
    for y in [-.176,.562]:
        strap('下行槽钢',(.299,y,-.021),(-2.264,y,-1.55),.112,.054,I,low,.006)
def architecture(S):
    blocks(S);west(S);east(S)
