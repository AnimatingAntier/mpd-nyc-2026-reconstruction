"""02 • Moving sky panel reflected along the individually spun brows.
The material applies only to the outside of the curved sheet. In the local
coordinates of the mesh the reflection stays attached to its rolled lip.
"""
from rig import *
def enamel(j,lower):
    # Power of the little banks of fluorescent tubes at each station
    frames=[72,75,77,79,81,83,85,87,90,94,99,102,104,106,110]
    curve={
      -4:[0,0,0,0,0,.014,.034,.144,.521,.64,.384,.021,.041,.131,.213],
      -3:[0,0,0,0,0,.016,.056,.288,.66,.587,.21,.117,.13,.21,.23],
      -2:[0,0,0,0,0,.059,.491,.778,.393,.042,.271,.483,.447,.743,.114],
      -1:[0,0,0,0,.0,.069,.617,.943,.384,.031,.41,.814,.703,1.036,.24],
       0:[0,0,0,.003,.534,1.013,1.414,1.616,.088,.197,.83,.793,.729,.261,.211],
       1:[0,.0,.0,.957,1.521,1.696,1.87,.93,.041,.158,.661,.708,.34,.217,.14],
       2:[0,.14,.733,1.31,1.573,1.53,1.24,.083,.211,.174,.447,.381,.271,.156,.06],
       3:[0,.374,.987,1.03,1.22,1.04,.03,.023,.21,.13,.188,.179,.079,.04,.0],
       4:[0,.0,.0,.0,.0,.0,.0,.0,.016,.063,.058,.061,.071,.016,.0]}
    if lower:
        ray=[.0,.0,.0,.0,.0,.0,.004,.036,.046,.236,.437,.438,.314,.241,.166]
        scale={-4:.33,-3:.31,-2:.53,-1:.92,0:1.4,1:1.11,2:.86,3:.73,4:.257}.get(j,.0)
        ray=[x*scale for x in ray]
    else:ray=curve.get(j,[0.]*len(frames))
    n='Brushed hood / %+.2d • %s'%(j,'下' if lower else '上')
    m=emit(n,.0,.024,.247,.64)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    p=bsdf(m);tr=m.node_tree
    def node(kind,x,y):
        v=tr.nodes.new('ShaderNode'+kind);v.location=(x,y);return v
    def wire(a,t,i=0):
        tr.links.new(a,t.inputs[i]);return t
    def math0(kind,x,y,a,b):
        k=node('Math',x,y);k.operation=kind
        wire(a,k)
        if isinstance(b,(float,int)):k.inputs[1].default_value=b
        else:wire(b,k,1)
        return k.outputs[0]
    def field(val,s,t,x,y):
        a=node('MapRange',x,y);wire(val,a)
        a.inputs['From Min'].default_value=s;a.inputs['From Max'].default_value=t
        a.clamp=True;a.interpolation_type='SMOOTHSTEP';return a.outputs[0]
    v=node('TexCoord',-1822,-742)
    c=wire(v.outputs['Generated'],node('SeparateXYZ',-1622,-743))
    clamp=node('Value',-1613,-891);clamp.label='Sky strip centre'
    key(clamp.outputs[0],'default_value',[(72,.762),(81,.59),(86,.431),(94,.293),(101,.173),(106,.36),(110,.621)])
    dx=math0('SUBTRACT',-1427,-706,c.outputs['X'],clamp.outputs[0])
    ab=math0('ABSOLUTE',-1231,-766,dx,.0)
    atten=field(ab,.404,.0,-1011,-744)
    vtop=field(c.outputs['Z'],.691,.889,-1177,-1051)
    yfront=field(c.outputs['Y'],1.,.276,-1392,-973)
    curve1=math0('MULTIPLY',-811,-921,atten,vtop)
    edge=math0('MULTIPLY',-624,-896,curve1,yfront)
    wire(edge,p,'Emission Color')
    power(m,*[(t,e*(1.473 if lower else 1.146))for t,e in zip(frames,ray)])
    return m
def flash(parent,home,j):
    if j==0:
        m=emit('Edge catch / home',.003,.188,.173,.61)
        power(m,(72,.0),(74,1.37),(77,1.96),(79,1.234),(82,.041),(85,.0))
        # Two traces with the spring left unlit in the middle.
        curve('Vertical limb',[(-.262,-.151,.277),(-.285,-.151,.261),(-.286,-.151,-.157)],.0043,m,home)
        curve('Spring edge',[(-.284,-.151,-.196),(-.282,-.151,-.21),(-.264,-.151,-.236)],.0029,m,home)
    if -3<=j<=3:
        for side in [-1,1]:
            x=side*.284
            cord('Braided supply',(x,.105,.229),(x,.117,-.302),.0,.007,'Galvanised ridge',home,side*.057)
        cord('Fuse line',(.073,.222,.377),(.282,.233,-.013),.121,.008,'Mast collar',home,.174)
        for z in (.15,-.18):
            box('Switch latch',(.257,.155,z),(.061,.079,.143),'Machine black',.016,home)
