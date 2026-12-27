"""Secondary steelwork on the street ensemble, in local frame coordinates.
All stays terminate on another tube or on their own fastening.
"""
from cycle_mobile import *

def housing(b,r):
    # The right-most bicycle carries a folded chain guard following the chain line.
    wing=group('加宽后罩   /   Pressed skirt',p=b,sz=.056)
    plate('Chain skirt',[(-.532,-.061),(-.587,-.022),(-.584,.028),(-.49,.088),
          (-.321,.184),(-.199,.167),(-.108,.079),(-.038,-.024),(-.085,-.081),(-.188,-.063)],
          .037,DARK,wing,(0.,-.077,.0),b=.012)
    for j,h in enumerate([0.,.059]):
        path=[(-.586,-.117,.016+h),(-.514,-.116,.044+h),(-.421,-.117,.054+h),
              (-.331,-.114,.089+h),(-.273,-.118,.102+h),(-.208,-.113,.082+h)]
        curve('Fold',path,.006 if j==1 else .0049,TWIST if j==1 else WIRE,wing,soft=True)
    for j in (-1.,1.):
        curve('Carrier',[(-.535,j*.062,.0),(-.402,j*.083,.29),(-.273,j*.089,.344),
             (-.156,j*.091,.381),(-.053,.047*j,.197),(-.045,.014*j,.121)],.0147,INK,wing,soft=True)
    curve('Top lip',[(-.411,-.089,.299),(-.271,-.095,.357),(-.169,-.098,.369),
          (-.083,-.067,.259)],.0071,ENAMEL,wing,soft=True)
    rod('Upright',(-.167,-.076,.379),(-.162,.077,.379),.0126,PANEL,17,wing)
    box('Pannier',(-.338,.069,.241),(.341,.193,.159),PANEL,.043,wing,(4.,-14.,-7.),seg=4)
    rod('Rack strap',(-.471,-.116,.192),(-.396,-.07,.311),.0147,INK,16,wing)
    curve('Support',[(-.463,-.097,.209),(-.511,-.299,.156),(-.419,-.234,-.019),
              (-.339,-.209,.096),(-.31,-.116,.21)],.0114,PANEL,wing,soft=True)
    iron.split_rim(r,INK,INK)
    accent(r,72.,141.,TWIST,-1.,.327,.0037)
    # Angular black riser and a short lever catch.
    rod('Kicker',(-.182,-.076,.364),(-.221,-.119,.402),.0187,INK,17,wing)
    rod('Kicker end',(-.221,-.119,.402),(-.252,-.179,.394),.0132,INK,16,wing)

def lower_crank(b):
    g=group('链盘护盖   /   Circular plate',(-.017,-.131,.004),(21.2,14.8,1.9),b,sz=.067)
    pd.spin_parts('Protective cover','y',(.0,.0,.0),.079,.032,DARK,g,44)
    pd.spin_parts('Black ring','y',(.0,-.024,.0),.064,.016,PANEL,g,40)
    accent(g,53.,251.,MID,-1.,.074,.0046)
    accent(g,111.,153.,SILVER,-1.,.075,.0037)
    pd.spin_parts('Stainless centre','y',(.0,-.037,.0),.014,.017,ENAMEL,g,7)
    for j in [-1.,1.]:
        curve('Roof of strut',[(-.539,.055*j,.068),(-.463,.048*j,.418),
            (-.393,.034*j,.512),(-.164,.041*j,.411),(.02,.05*j,.165),(.044,.099*j,.014)],
              .0173,DARK,b,soft=True)
    rod('Weld',(-.44,-.057,.44),(-.159,-.072,.412),.012,WIRE,15,b)
    rod('Brazed rod',(-.167,-.087,.417),(-.086,-.134,.171),.0096,TWIST,13,b)
    rod('Outer channel',(-.022,-.117,.018),(-.349,-.085,.244),.019,INK,13,b)
    rod('Seat change',(-.079,-.016,-.047),(-.012,-.142,.019),.0341,PANEL,15,b)
    curve('Tandem bar',[(-.039,-.149,.062),(.039,-.139,.123),(.129,-.122,.172),
             (.284,-.132,.172),(.371,-.134,.216),(.399,-.145,.257),(.407,-.061,.377)],.0157,INK,b,soft=True)
    curve('Trim',[(-.031,-.162,.068),(.069,-.152,.151),(.165,-.145,.181),(.239,-.146,.178)],.0044,ENAMEL,b,soft=True)
    for j in range(2):
        rod('Short stay',(-.348,-.062,.132+.087*j),(-.106,-.124,.009+.064*j),.0057,WIRE,13,b)

def large_fork(b):
    shaft=group('粗前叉   /   Shoulder',p=b,sz=.071)
    for a in [-1.,1.]:
        end=(.666,.111*a,.057)
        curve('Fork sleeve',[(-.081,-.173+.047*a,-.077),(.062,-.103+.039*a,.008),
              (.371,-.057+.058*a,.067),(.578,-.033+.091*a,.05),end],.033,INK,shaft,soft=True)
        rod('Nickel crown',(.642,.111*a,.052),(.683,.109*a,.064),.0346,MID,19,shaft,.007)
        rod('Bolt',(.669,.109*a,.057),(.688,.121*a,.081),.0296,STEEL,7,shaft)
        curve('Retaining plate',[(.64,.112*a,.051),(.689,.107*a,.127),
             (.705,.033*a,.165),(.685,.005*a,.171)],.0151,ENAMEL,shaft,soft=True)
    rod('Crown bar',(.674,-.137,.071),(.671,.136,.071),.0169,SILVER,15,shaft)
    rod('Leading edge',(.311,-.148,.071),(.644,-.137,.063),.0073,TWIST,14,shaft)
    for i in range(5):
        pd.spin_parts('Collar','y',(.675,-.117+.021*i,.067),.019,.013,SILVER,shaft,13)
    a=group('反光座  /  Bracket',(.688,-.124,.128),(13.,-7.4,31.),shaft,sz=.067)
    box('Lamp body',(.0,.0,.0),(.132,.104,.119),PANEL,.024,a)
    rim('Keeper',(.0,-.052,.0),.117,.106,.013,.0062,MID,a)
    rod('Glass',(-.03,-.055,.034),(.021,-.055,.034),.0074,TWIST,12,a)

def saddle_finish(b,tag):
    saddle=next(q for q in b.children if q.name.startswith('Saddle /'))
    remove_group(saddle,('Leather edge','Saddle skirt'))
    cushion=group('软垫   /   Curved seat',p=saddle,sz=.072)
    # Rounded leather cover, thicker at the rear where the two springs meet.
    verts=[];faces=[]
    profile=[(-.162,.011,.087,.052),(-.153,.062,.102,.031),(-.121,.101,.122,.021),
             (-.082,.101,.118,.031),(-.031,.077,.119,.036),(.03,.049,.127,.047),(.095,.027,.131,.093),(.123,.012,.119,.103)]
    n=22
    for i,(x,w,up,lo) in enumerate(profile):
        for j in range(n):
            t=TAU*j/n;verts.append((x,w*cos(t),.5*(up+lo)+.5*(up-lo)*sin(t)))
            if i:
                a=i*n+j;b1=i*n+(j+1)%n;faces.append((a-n,b1-n,b1,a))
    faces.extend((list(range(n-1,-1,-1)),list(range(len(verts)-n,len(verts)))))
    mesh('Leather',verts,faces,'Saddle leather',p=cushion,smooth=True)
    curve('Edge',[(x,-w*.89,up*.93)for x,w,up,lo in profile],.0037,MID,cushion,soft=True)
    curve('Toe',[(x,-w*.81,up-.019)for x,w,up,lo in profile[:4]],.0062,TWIST if tag=='port' else SILVER,cushion,soft=True)
    ball('Shiny rivet',(-.14,-.071,.077),(.022,.016,.018),WHITE,16,cushion)
    for j in [-1.,1.]:
        rod('Support',(-.091,.046*j,.011),(.084,.012*j,.089),.0081,INK,14,cushion)

def finish(tag,w):
    b,t,f,r,c=w
    if tag in ('foot','port','wall'):saddle_finish(b,tag)
    if tag=='foot':
        remove_group(b,('Chain cover','Step-through','Main rail'))
        rod('Tray tube',(-.106,-.037,-.074),(.268,.0,.212),.032,PANEL,21,b)
        rod('Frame tube',(.268,.0,.212),(.431,.0,.398),.026,INK,21,b)
        rod('Frame link',(-.198,.0,.427),(.396,.0,.528),.015,PANEL,17,b)
        rod('Pipe',(-.201,.0,.566),(.401,.0,.526),.0114,MID,16,b)
        for j in (-1.,1.):
            rod('Chrome foot',(-.535,.068*j,.0),(-.357,.044*j,.241),.0069,WIRE,14,b)
            pd.spin_parts('Axle cover','y',(-.535,.079*j,.0),.0261,.0149,ENAMEL,b,14)
            pd.spin_parts('Central lock','y',(-.535,.089*j,.0),.0121,.0114,TWIST,b,8)
            # The polished rim highlights are attached to the non-spinning axle.
            g=group('轮圈反光   /   Rear bead',(-.535,.0,.0),p=b,sz=.055)
            g.scale=(table.SIZES[tag][1],)*3
            accent(g,-95.,-17.,TWIST,j,.321,.0041)
            if j<0:accent(g,71.,138.,WHITE,j,.341,.0044)
            h=group('轮圈反光   /   Front bead',(.551,.0,.0),p=f.parent,sz=.053)
            h.scale=(table.SIZES[tag][2],)*3
            accent(h,10.,69.,SILVER,j,.319,.0046)
        rod('Shoulder',(-.235,-.036,.52),(-.221,-.041,.41),.0167,MID,18,b)
        rod('Shoulder lip',(-.226,-.046,.51),(-.216,-.052,.47),.0148,WHITE,17,b)
        g=group('倾斜小架    /   Rear extension',(-.499,-.092,.489),(-6.,-9.4,-13.),b,sz=.067)
        rim('Rear hoop',(.0,.0,.0),.267,.111,.041,.007,WIRE,g,(90,0,0))
        rod('Hoop',(0.,0.,0.),(.225,.016,.057),.0113,DARK,14,g)
        rod('Bright stay',(-.499,-.092,.49),(-.317,-.064,.577),.0097,TWIST,15,b)
        rod('Cross bar',(-.321,-.066,.576),(.026,-.056,.122),.0229,PANEL,18,b)
        rod('Carrier tube',(-.245,-.128,.389),(.326,-.07,.156),.0182,INK,17,b)
        rod('Shift cover',(-.213,-.064,.412),(.327,-.076,.164),.0131,INK,17,b)
        rod('Edge',(-.286,-.087,.434),(-.213,-.074,.333),.0084,SILVER,15,b)
        rod('Bright pedal',(-.127,-.082,-.083),(-.051,-.082,-.069),.0114,TWIST,15,b)
    if tag=='port':
        for k in [-1.,1.]:
            rod('Lower carrier',(-.536,.071*k,.0),(-.464,.101*k,.132),.0182,DARK,15,b)
            rod('Lower carrier sleeve',(-.465,.103*k,.124),(-.25,.077*k,.461),.0139,MID,16,b)
            pd.spin_parts('Axle block','y',(-.535,.063*k,.0),.027,.04,TWIST,b,14)
        kick=group('钢圈反射   /   Rim flash',(-.535,.0,.0),p=b)
        accent(kick,115.,151.,WHITE,-1.,.349,.0053)
        accent(kick,7.,54.,WIRE,-1.,.32,.0033)
        rod('Welded cap',(-.143,-.119,.126),(-.073,-.071,-.042),.0116,MID,15,b)
        rod('Tie',(-.143,-.119,.126),(-.458,-.109,.133),.0136,ENAMEL,13,b)
        curve('Extra sheath',[(.345,-.193,.585),(.195,-.267,.712),(.193,-.34,.691),
                (.245,-.266,.547),(.337,-.074,.417),(.431,-.037,.353)],.0043,INK,b,soft=True)
        livery(f.parent,[(('Head stem','Raised bar','Stem neck'),MID)],True)
        rod('Long down tube',(-.281,-.044,.396),(-.073,-.047,.296),.0122,WIRE,17,b)
        rod('Upright',(-.074,-.048,.291),(.397,.028,.486),.0149,INK,16,b)
        rod('White trim',(.068,-.108,.593),(.398,.027,.486),.0076,SILVER,14,b)
        rod('White stay',(-.014,-.011,.019),(.401,.029,.49),.0093,TWIST,16,b)
        rod('D-rim',(-.309,-.141,.531),(-.269,-.038,.409),.0096,TWIST,11,b)
        remove_group(b,('Bridge','Cable'))
        livery(b,[(('Top tube','Pump body'),WIRE)])
    if tag=='under':
        lower_crank(b)
        remove_group(b,('Folding frame','Roof of strut','Outer channel'))
        rod('Crownstay',(-.186,-.19,.54),(.166,-.166,.556),.0128,MID,15,b)
        rod('Pendant',(-.18,-.18,.546),(-.149,-.046,.418),.0116,WIRE,14,b)
        rod('Neck',(.171,-.173,.556),(.394,.0,.441),.0111,MID,14,b)
        rod('Catch',(-.149,-.047,.419),(-.151,-.018,.273),.0178,INK,14,b)
        rod('Crown',(-.151,-.018,.273),(.037,-.064,.132),.0159,DARK,16,b)
        rod('Chrome',(-.14,-.072,.418),(-.133,-.038,.273),.0048,TWIST,12,b)
        accent(r,69.,153.,TWIST,-1.,.317,.0041)
        lamp=group('Sidewall flash',(-.535,.0,.0),p=b)
        lamp.scale=(table.SIZES['under'][1],)*3
        accent(lamp,-53.,61.,TWIST,-1.,.312,.0043)
    if tag=='flare':
        # The two tubes bend below the crank, just inside the bright ellipse.
        for m,q,z in [(ENAMEL,.0141,.073),(TWIST,.0097,.111)]:
            curve('Lower sweep',[(-.552,-.033,.014),(-.452,-.031,z),(-.384,-.027,z+.033),
               (-.182,-.031,z-.053),(-.093,-.026,-.024)],q,m,b,soft=True)
    if tag=='blade':large_fork(b)
    if tag=='road':
        housing(b,r)
        rod('Brake grip',(.248,.088,.794),(.279,.096,.781),.0092,TWIST,12,f.parent)
        accent(f,-32.,34.,WIRE,-1.,.327,.0031)
    if tag=='wall':
        lid=next(o for o in f.parent.children if o.name.startswith('横梁后开口'))
        rim('Steel lid',(.0,-.012,.0),.443,.285,.017,.0087,TWIST,lid,(90,0,0))
        remove_group(b,('Seat stay',))
        for j in [-1,1]:
            rod('Bridge',(-.534,.059*j,.0),(-.223,.018*j,.477),.0132,DARK,16,b)
            rod('Bridge highlight',(-.446,.078*j,.13),(-.211,.031*j,.477),.0063,MID,16,b)
        rod('Seat bracket',(-.227,.0,.472),(-.336,.0,.482),.018,INK,16,b)
        rod('Upper post',(.042,.031,.049),(-.052,-.059,.445),.0271,INK,19,b)
        rod('Cross tube',(.028,.013,.164),(-.106,.027,.388),.0137,MID,17,b)
        remove_group(b,('Seat clamp','Seat tube','Main rail'))
        rod('Reinforcement',(-.525,-.008,.0),(.021,-.003,.039),.021,INK,18,b)
        rod('Front lip',(.768,-.062,.611),(.373,-.028,.729),.0121,WIRE,14,f.parent)
    if tag=='inner':
        for i in [-1.,1.]:
            curve('U-brace',[(-.534,.048*i,.0),(-.432,.093*i,.297),(-.231,.093*i,.427),
                 (-.078,.052*i,.678),(-.061,.052*i,.937)],.0233,INK,b,soft=True)
            rod('Half chrome',(-.061,.052*i,.934),(-.038,.179*i,.538),.0104,TWIST,13,b)
        rod('Bridge',(-.218,.41,-.056),(.043,.279,.003),.0138,INK,14,b)
        rod('Lower leg',(-.218,.41,-.056),(-.534,.076,.002),.018,INK,14,b)
        rod('Axle rail',(-.192,.075,.491),(-.242,.386,-.188),.0172,TWIST,16,b)
        rod('Lamp post clip',(-.242,.386,-.188),(-.218,.41,-.056),.0172,INK,16,b)
        pd.spin_parts('Brake cover','y',(-.532,-.039,.0),.102,.043,INK,b,39)
        livery(b,[(('Rear fender','Rear rack'),INK)],True)
    if tag=='crankhigh':
        rod('Leading rail',(-.222,-.031,.554),(.412,-.016,.369),.0132,WIRE,16,b)
        for j in [-1,1]:
            rod('Leg',(.552,.039*j,.0),(.442,.039*j,.384),.018,INK,17,f.parent)
            rod('Fork edge',(.549,.058*j,.114),(.432,.058*j,.353),.0091,TWIST,13,f.parent)
    if tag=='baskets':
        # Thin extra wire handles over the dark crates.
        for q in list(b.children_recursive):
            if q.name.startswith(('货箱与灯线','前筐  /  Parcel')):
                curve('Tilting handle',[(-.136,.0,.078),(-.124,.0,.172),(-.077,.0,.209),
                        (.086,.0,.209),(.126,.0,.177),(.136,.0,.078)],.0065,ENAMEL,q,soft=True)
                for j in range(6):
                    rod('Tie rail',(-.114,.058-j*.024,.01),(.114,.058-j*.024,.01),.0031,MID,9,q)
        for j in [-1.,1.]:
            rod('Brace',(.39,.06*j,.56),(.494,.12+.041*j,.704),.0168,MID,14,f.parent)
            rod('Mudguard stay',(.55,.063*j,.0),(.757,-.149+.096*j,.429),.0081,MID,12,f.parent)
    if tag=='roof':
        rod('Glint',(.43,-.081,.401),(.262,-.117,.687),.0167,ENAMEL,15,f.parent)
        for j in [-1.,1.]:
            rod('Cable rail',(.384,j*.067,.461),(.221,j*.144,.97),.0113,SILVER,16,f.parent)
            pd.spin_parts('Rivet','y',(.221,j*.144,.97),.018,.03,WIRE,b,7)
        # The polished diagonal thin wheel is in front of the second ladder.
        livery(f,[(('32 × crossed','Hub core','Axle nut','End bolt'),TWIST)],True)

def inserts(root):
    section('13    ·    穿插与支撑   /   Cross braces')
    for n,(co,tilt,size,kind,turn) in enumerate([
        ((.893,1.794,3.23),(14.,21.,177.),1.078,9,36.),
        ((.731,.792,3.654),(-31.,-77.,36.),.821,5,-31.),
        ((.243,-.418,2.302),(43.,168.,-16.),.737,6,51.),
        ((-.913,.281,2.571),(-61.,-31.,102.),.734,9,33.),
        ((.919,.173,2.341),(-36.,134.,162.),.819,5,-19.)]):
        kit=pd.bike('纵向交叉    /   %02d'%(n+1),co,tilt,root,idx=kind,speed=-.63+.266*n)
        b,t,f,r,c=kit;b.scale=(size,)*3;t.rotation_euler.z=rad(turn)
        bare(kit,True,True,n!=0)
        black(kit,DARK,INK,INK if n<2 else SPOKE)
        livery(b,[(('Rim seam','Spring','Seat clamp','Carrier','Head tube','Blade','Hand grip','Chain','Grip'),DARK)],True)
        if n in (0,1):
            remove_group(b,('Seat tube','Seat clamp','Saddle /'))
            iron.split_rim(r,INK,DARK)
            fork=f.parent
            remove_group(fork,('Front wheel','Front fender'))
            for i in (-1,1):
                rod('Box side',(-.527,.066*i,.0),(-.304,.046*i,.533),.019,INK,17,b)
            if n==0:
                box('Folding basket',(.436,.0,.311),(.284,.26,.17),DARK,.038,fork,(.0,23.,-13.))
        else:
            remove_group(b,('Rear fender',))
            if n==2:
                accent(r,89.,212.,SILVER,-1.,.309,.004)
                livery(b,[(('Top tube','Seat tube','Chain ring'),MID)],True)
                remove_group(f.parent,('Front wheel','Front fender'))
            if n==3:
                accent(f,36.,134.,WIRE,1.,.321,.0046)
            if n==4:
                pd.spin_parts('Lock','y',(-.535,-.021,.0),.089,.083,DARK,b,32)
        volumes.pair(b,1.,.46 if n<2 else .81)
