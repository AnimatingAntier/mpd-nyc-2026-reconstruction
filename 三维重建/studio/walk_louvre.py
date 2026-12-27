"""02 · Return channel. The shade passes in front of both windows and
leaves only the outline lamps or the feet visible as the bank turns away.
ELEVATION is an independent fine adjustment on the moving eccentric,
in metres. The apertures are evaluated in the case coordinate system.
"""
from rig import *
TICKS=(72,77,82,86,90,94,98,102,106,110)
# Each unit has its own cam under the guide rail.
ELEVATION={
 -5:(.02,.05,.076,.14,.257,.341,.373,.387,.303,.19),
 -4:(.02,.05,.088,.18,.251,.319,.341,.299,.237,.139),
 -3:(.04,.052,.042,.047,.121,.204,.253,.271,.133,.052),
 -2:(.012,.008,-.031,.049,.158,.212,.228,.183,.221,.231),
 -1:(.047,.058,.079,.135,.221,.337,.284,.144,.046,-.023),
  0:(-.031,-.021,-.023,-.019,.042,.053,.051,.084,.162,.162),
  1:(.002,.063,-.003,.027,.033,.084,.042,.057,.022,-.064),
  2:(-.099,-.079,-.133,-.151,-.083,-.121,-.089,.041,.028,.068),
  3:(.037,.036,.047,.061,.129,.123,.101,.075,.065,.064)}
def shift(j,f):
    if j>=4:return .039 if j<7 else .0
    return ELEVATION[j][TICKS.index(f)]
# Phase on the cam face. At 0 the full figure shows, then a diagonal
# crescent at 1, the tips of the shoes at 2 and the final LEDs at 3.
PHASE={
 -5:(-.2,-.23,-.26,-.28,-.31,-.32,-.16,.044,.103,.16),
 -4:(-.1,-.1,-.16,-.16,-.157,-.11,-.04,.067,.211,.408),
 -3:(-.2,-.14,-.111,-.11,-.085,-.077,-.06,.14,.4,.73),
 -2:(1.729,1.677,1.012,.438,.126,.041,.109,.343,.71,1.251),
 -1:(1.288,1.374,1.167,.721,.163,.191,.476,.891,1.38,2.25),
  0:(.44,.477,.523,.518,.634,.746,1.095,1.51,2.126,3.26),
  1:(.661,.761,.84,1.01,1.137,1.679,1.851,2.273,2.83,3.57),
  2:(1.31,1.396,1.69,1.87,2.01,2.503,2.766,3.113,3.621,3.844),
  3:(2.159,2.311,2.455,2.503,2.68,2.974,3.036,3.571,3.886,4.32)}
def make_steel():
    # Recessed directional coating on the two faces of the iris.
    for name,high,base in [('Mask • return',.128,.075),('Passage • return',.033,.014),
                           ('Moulding • return',.18,.127),('Rim • aperture',.098,.116)]:
        m=mat(name,base,.341,.414,.057,77,grain=.469)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        bs=bsdf(m);tr=m.node_tree
        tex=tr.nodes.new('ShaderNodeTexCoord');tex.location=(-1171,-671)
        nr=tr.nodes.new('ShaderNodeTexNoise');nr.location=(-948,-635)
        nr.inputs['Scale'].default_value=167.;nr.inputs['Roughness'].default_value=.757
        tr.links.new(tex.outputs['Object'],nr.inputs[0])
        r=tr.nodes.new('ShaderNodeMapRange');r.location=(-652,-661)
        r.inputs['From Min'].default_value=.166;r.inputs['From Max'].default_value=.834
        r.inputs['To Min'].default_value=.56;r.inputs['To Max'].default_value=1.372
        tr.links.new(nr.outputs['Fac'],r.inputs['Value'])
        tr.links.new(r.outputs[0],bs.inputs['Emission Color'])
        power(m,*[(f,high*q) for f,q in zip(TICKS,(.003,.009,.033,.149,.614,.996,1.083,1.014,.947,.667))])

def adjust(j,d,lit,z):
    if j==-2:
        rod('Return cue / 末轨信标',(-.08,-.122,-.138),(-.046,-.122,.132),.023,'Return code • first key',16,d)
    # A row of physical diodes around the return icon. The cutout is
    # slanted on the leading edge and almost vertical on the reverse.
    if j< -2:return
    if j>=0:
        # Slender third filament between the legs of the partially exposed return.
        rod('Heel tracer',(-.024,-.016,-.143),(-.031,-.016,-.036),.0127,lit,12,d)
    for k in range(12):
        ball('Pilot cell / 返灯',(.067 if j<=0 else .051 if j==1 else .021,-.017,-.157+.026*k),.0121,lit,10,d)
    ball('Pilot cell / 返灯',(-.134,-.012,-.113),.0197,lit,12,d)
    a=group('Travel • 斜切挡光片',p=d,sz=.051)
    b=group('Travel • 收光侧翼',p=d,sz=.051)
    # Physical stop behind the sheet: the rear edge cannot travel out of
    # the front of the box. The span of the moving leaf is adjustable.
    visor=[(-.245,-.204),(-.172,-.138),(-.113,-.117),(-.07,-.097),
        (-.03,-.071),(.018,-.011),(.055,.064),(.103,.135),(.15,.178),
        (.184,.197),(.236,.203),(.236,.224),(-.245,.224)]
    # Each leaf changes profile as it retracts into the hood. The rigid
    # frame and guide pin remain outside the travel of the lit figure.
    def projection(phase):
        level=.209-.161*bound(phase,0.,1.)-.162*bound((phase-1.)/1.53)
        slope=.437+.915*smooth(-.2,.721,phase)-.977*smooth(1.17,2.67,phase)
        return level,slope
    def contour(phase):
        level,slope=projection(phase)
        out=[]
        for x,h in visor[:-2]:
            q=bound((level+slope*h+.222)/.442)
            if phase>2.55:q*=1.-smooth(2.55,3.23,phase)
            out.append((x,q*.438-.219))
        return out+visor[-2:]
    shape=plate('Oblique • 折光板',contour(PHASE[j][0]),.009,'Mask • return',a,(0.,-.053,0.),b=.0028)
    # The second leaf lies at a different depth, close to the LED lenses.
    def passage(t):
        x=.165-.066*smooth(.011,.63,t)-.031*smooth(.73,2.57,t)-.181*smooth(2.61,3.161,t)
        return [(x,-.219),(.242,-.219),(.242,.224),(x+.007,.224),(x+.006,.067),(x,-.011)]
    guard=plate('Turn • 窗侧遮片',passage(PHASE[j][0]),.009,'Passage • return',b,(.0,-.067,0.),b=.0027)
    for o,fn in [(shape,contour),(guard,passage)]:
        keys=zip(TICKS,PHASE[j])
        for i,(f,phase) in enumerate(keys):
            part=o.shape_key_add(name='Return • %04d'%f,from_mix=False)
            if not i:o.data.shape_keys.use_relative=False
            part.interpolation='KEY_LINEAR'
            face=fn(phase)
            # positive XZ signed area, matching the order in rig.plate
            for k,(u,v) in enumerate(face):
                for l in [k,k+len(face)]:
                    part.data[l].co.x=u;part.data[l].co.z=v
        key(o.data.shape_keys,'eval_time',[(f,i*10.) for i,f in enumerate(TICKS)])
    # The small pilot lamps are wired along the free edge. They move with
    # the guard and are isolated from the larger array on the rear plate.
    if -2<=j<=3:
        lip=group('Read edge / 检修灯列',p=b,sz=.032)
        loc(lip,*[(f,(passage(v)[0][0]-.022,-.098,-.161))for f,v in zip(TICKS,PHASE[j])])
        rod('Light carrier',(.0,.011,-.003),(.0,.011,.324),.012,'Passage • return',12,lip)
        for k in range(12):
            led=ball('Index filament',(.0,-.006,k*.0272),.0123,lit,10,lip)
            led.visible_diffuse=False;led.visible_glossy=False;led.visible_shadow=False
            scale(led,*[(f,max(.0001,smooth(-.16,.451,v)*
                (1.-smooth(2.741,3.164,v))*
                (1.-smooth(.68,1.34,k*.107+.415*max(.0,v-.75))))) for f,v in zip(TICKS,PHASE[j])])
    rod('Stop rim',(-.226,-.079,-.141),(-.226,-.079,.164),.0068,'Moulding • return',14,d)
    for zz in (-.137,.087):cyl('Leaf screw',(-.223,-.081,zz),.009,.012,'Rim • aperture',10,d,(90,0,0))

def shoulder(r,j):
    if j< -2:return
    plate('Cold-rolled return',rounded(.107,1.047,.046,12),.147,'Mask • return',r,(-.232,-.152,.0),b=.018)
    rim('Housing trim',(-.23,-.227,.0),.099,1.037,.043,.0071,'Rim • aperture',r,N=8)
    for sign in (-1,1):
        z=sign*.139
        cyl('Cut pin',(-.246,-.241,z),.011,.017,'Mast collar',12,r,(90,0,0))
    curve('Sill',[(-.273,-.226,-.336),(-.274,-.226,-.447),(-.255,-.225,-.493),
           (-.204,-.223,-.533),(-.121,-.222,-.533),(-.018,-.214,-.533)],.0149,'Moulding • return',r,res=3,soft=True)
