"""02 • Rolled sill on each slider. A separate dimmable strip reflects on
the small-radius bottom turn and falls off smoothly up the face."""
from rig import *
def foil(name,high,stage=.0,spread=.39):
    m=mat(name,.116,.558,.321,.074,63,grain=.47)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    bs=bsdf(m);tr=m.node_tree
    def add(t,x,y):
        v=tr.nodes.new('ShaderNode'+t);v.location=(x,y);return v
    uv=add('TexCoord',-1476,-778)
    split=add('SeparateXYZ',-1293,-779)
    tr.links.new(uv.outputs['Generated'],split.inputs[0])
    gz=add('MapRange',-1096,-826)
    tr.links.new(split.outputs['Z'],gz.inputs['Value'])
    gz.clamp=True;gz.interpolation_type='SMOOTHSTEP'
    gz.inputs['From Min'].default_value=spread;gz.inputs['From Max'].default_value=.009
    gz.inputs['To Min'].default_value=.077
    gx=add('MapRange',-1092,-561)
    tr.links.new(split.outputs['X'],gx.inputs['Value'])
    gx.inputs['From Min'].default_value=.627;gx.inputs['From Max'].default_value=.03
    gx.inputs['To Min'].default_value=.367
    mult=add('Math',-752,-621);mult.operation='MULTIPLY'
    for i,g in enumerate((gx,gz)):tr.links.new(g.outputs[0],mult.inputs[i])
    tr.links.new(mult.outputs[0],bs.inputs['Emission Color'])
    v=[(72,.013),(77,.103),(81,.236),(85,.478),(90,.89),(94,1.),(98,.991),(105,.976),(110,.64)]
    power(m,*[(f+stage,w*high)for f,w in v])
    return m.name
def nickel():
    foil('West • enamel',1.661,1.3,.309)
    foil('Centre • enamel',1.893,.0,.263)
    foil('East • enamel',1.817,.85,.233)
    foil('Rear • enamel',1.061,.611,.194)
    foil('East • bead',.191,1.233,.407)
    foil('Sleeve • steel',1.861,.811,.117)
    foil('Tongue • narrow',.337,.16,.136)
    m=emit('Knee • glint',1.1,.027,.34,.645)
    power(m,(72,.046),(80,.228),(85,.391),(92,1.521),(101,1.676),(105,1.574),(110,1.479))
    m=emit('Return code • first key',3.17,.006,.317,.27)
    power(m,(72,4.9),(77,5.43),(81,5.16),(84,4.83),(86,1.658),(89,.081),(92,.002))
    m=emit('Mast • side glint',.1,.016,.266,.78)
    power(m,(72,.002),(80,.047),(87,.116),(93,.273),(101,.211),(110,.16))
def draw(t,q,j):
    if j< -2 or j>9:return
    x0=-.007 if j<=3 else -.036
    y0=-.228 if j<=1 else -.212 if j==2 else -.164 if j==3 else -.291
    a=group('Sleeve body • 套壳 %02d'%(6+j),(x0,y0,.0),(0.,0.,64.-3.*j),q)
    z=-.279 if j==1 else -.237 if j==2 else -.251
    if j>3:z+=.063
    k='West' if j<1 else 'Centre' if j<3 else 'East' if j<=5 else 'Rear'
    width=.089 if j<2 else .124 if j<4 else .143 if j<=5 else .122
    m=k+' • enamel'
    if j==-2:
        for z0 in (.0,.504):
            rod('Station 04 / 脉冲条',(-.011,-.088,z0-.137),(-.011,-.088,z0+.142),.024,'Return code • first key',18,a)
    # The folded left lip, bead, pin hinge and lower reflection are distinct.
    plate('Turned base',rounded(width,.829,.039,12),.084,m,a,(.0,-.027,z+.402),b=.013)
    for s in [-1,1]:
        u=s*(width*.5-.018)
        rod('Chamfer pin',(u,-.061,z+.14),(u,-.061,z+.724),.011,'Mast collar',14,a)
        cyl('Bush',(u,-.061,z+.318),.018,.037,'Walk pin',16,a,b=.003)
    u=width*.5
    curve('Tight fold',[(-u,-.063,z+.086),(-u,-.067,z+.03),(-u+.014,-.068,z+.008),
            (-u+.049,-.069,z+.004),(u-.026,-.068,z+.004),(u-.013,-.065,z+.019)],.0058,m,a,res=3,soft=True)
    if j>=4:
        # A separate front leaf is visible only between the columns.
        panel=plate('Front ferrule',rounded(.198,1.094,.07,9),.072,'Sleeve • steel',a,(.087,-.089,z+.578+.027*min(3,j-4)),b=.016)
        for k in ([-.33,.197] if j<6 else [.136]):
            plate('Slot cover',rounded(.085,.117,.011,5),.016,'Pencil enamel',panel,(.0,-.04,k),b=.003)
            rim('Slot flange',(.0,-.051,k), .097,.129,.016,.0034,'Mast collar',panel)
        for s in [-1,1]:
            rod('Edge pin',(s*.075,-.038,-.47),(s*.075,-.038,.47),(.0029 if j<7 else .0023),'Mast collar',10,panel)
    if j<=3:
        # The elbow moves with the sleeve and continues on the long mast.
        turn=.096 if j<2 else .018 if j==2 else -.095
        tube=[(.044,-.037,z-.009),(.044,-.037,z-.101),(.068+turn,-.037,z-.16),
              (.179+turn,-.037,z-.221),(.204+turn,-.037,z-.261)]
        curve('Crank',tube,.031,'Mast collar',a,soft=True,res=3)
        curve('Crank • silver',[(xx,yy-.031,zz-.011) for xx,yy,zz in tube],.0058,'Knee • glint',a,soft=True,res=3)
    if 1<=j<=6:
        v=group('Auxiliary pole • 双柱',(.057,.131,.0),(0.,0.,55.),t)
        rad1=.018 if j<=2 else .059 if j<=4 else .045
        cyl('Steel shaft',(.0,.0,-1.627),rad1,3.587,'Machine black',24,v,b=.007)
        for h in [-.591,-.843,-1.346,-1.633]:
            cyl('Pull band',(0.,0.,h),rad1+.004,.037,'Pencil enamel',20,v,b=.003)
            cyl('Single lathe score',(0.,0.,h+.017),rad1+.006,.004,'Mast collar',20,v)
        rod('Piercing',(-rad1*.842,-rad1*.559,-.361),(-rad1*.842,-rad1*.559,-2.777),.004,'Press steel',10,v)
