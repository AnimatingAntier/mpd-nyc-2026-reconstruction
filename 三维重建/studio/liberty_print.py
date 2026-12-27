"""Weathered paper on the modelled cheek, in each sheet's own UV space.
Cut the deckle into the physical edge, lift the corners, wear away ink and
pick out the small ridges where two layers of paper meet."""
from rig import *
import numpy as np

def diecut(t,q,u,v,idx,layer):
    # Radius and direction are independent of the size of the whole label.
    rng=np.random.default_rng(79331+layer)
    n=t.shape[0]
    phase=layer*.716
    fuzz=rng.standard_normal((n,n))
    d=np.maximum(abs(t),abs(q))
    final=np.clip((d-.7)*3.333,0.,1.)**2
    bump=.047*np.sin(19.*t+5.*q+phase)+.033*np.cos(23.*q-9.*t)+.043*fuzz
    if idx==2:
        bump-=.463*np.exp(-((q-.726)/.316)**2-((t+.817)/.47)**2)
    if idx==5:
        bump-=.201*np.exp(-((t-.514)/.219)**2-((q-.791)/.443)**2)
    if idx==1:bump*=.386
    shrink=np.minimum(.053,np.maximum(-.231,bump))*final
    if idx==2:
        shrink-=.083*np.exp(-((t+.147)/.24)**2-.5*((q+.931)/.201)**2)
    # The coordinates remain ordered. Heavy tears are separate missing
    # quads rather than an inversion of the paper mesh.
    u=u*(1.+.433*shrink);v=v*(1.+.468*shrink)
    corners=(d[1:,1:]+d[1:,:-1]+d[:-1,1:]+d[:-1,:-1])*.25
    keep=(corners+.044*fuzz[:-1,:-1])<1.041
    if idx==5:
        keep&=(q[:-1,:-1]<.719+.291*fuzz[:-1,:-1])|(t[:-1,:-1]<-.17)
    elif idx==2:
        keep&=(t[:-1,:-1]-.926*q[:-1,:-1]+.18*fuzz[:-1,:-1])<1.06
    return u,v,keep.reshape(-1)

def size(idx,j,x,z,w,h,r):
    # Translation, stretch and skew on the local tangent, in head space.
    offsets=[(-.071,.066,.773,1.191,-29.1),(-.031,.026,.913,1.039,9.7),
        (-.082,.023,.961,1.171,63.),(-.073,-.006,.747,.837,-17.),
        (-.029,.042,.836,.633,7.),(-.048,-.053,.793,.917,-6.),
        (-.026,-.022,1.037,1.046,17.),(-.061,-.024,.819,1.107,-9.),
        (-.081,-.026,.887,.826,-13.),(-.163,.067,1.149,1.161,-5.),
        (-.107,.034,1.114,1.298,7.3)]
    dx,dz,sx,sy,angle=offsets[j]
    return x+dx,z+dz,w*sx,h*sy,r+angle

def transfer(o,idx,j):
    m=o.data.materials[0].copy()
    m.name='传印磨损 %02d  /  '%j+o.name.replace('Cheek • ','')
    o.data.materials[0]=m
    b=bsdf(m);nt=m.node_tree;connect=nt.links.new
    def new(t,x,y):
        ob=nt.nodes.new('ShaderNode'+t);ob.location=(x,y);return ob
    def pigment(noise,x,y,levels):
        lut=new('ValToRGB',x,y);r=lut.color_ramp
        r.elements.remove(r.elements[1])
        for i,(position,val) in enumerate(levels):
            entry=r.elements.new(position) if i else r.elements[0]
            entry.position=position;entry.color=rgb(val)
        connect(noise,lut.inputs[0]);return lut.outputs[0]
    a=new('TexCoord',-1727,1153)
    def fibers(x,y,f,detail):
        n=new('TexNoise',x,y)
        n.noise_dimensions='4D'
        n.inputs['W'].default_value=3.14+.671*j
        n.inputs['Scale'].default_value=f
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.703
        connect(a.outputs['UV'],n.inputs['Vector'])
        return n.outputs['Fac']
    paper=fibers(-1465,1187,7.41,5.631)
    burr=fibers(-1473,1653,27.713,3.731)
    lost=pigment(paper,-1173,1023,[(.201,.031),(.419,.234),(.459,.751),(.52,.976),(.684,1.131)])
    ridge=pigment(burr,-1162,1679,[(.287,.392),(.449,.85),(.603,1.153),(.717,1.811)])
    ink=b.inputs['Base Color'].links[0].from_socket
    grey=[.027,.549,.074,.744,.811,.957,.798,.721,.714,.811,.907][j]
    mul=new('MixRGB',-742,1374);mul.blend_type='MULTIPLY'
    mul.inputs['Fac'].default_value=1.
    connect(lost,mul.inputs[1]);connect(ridge,mul.inputs[2])
    mix=new('MixRGB',-466,1096);mix.blend_type='MIX'
    mix.inputs[0].default_value=grey
    mix.inputs[1].default_value=rgb([.049,.43,.22,.134,.147,.106,.341,.11,.177,.161,.276][j])
    connect(ink,mix.inputs[2])
    if idx==6:
        # Circular adhesive stain with a raised paper ring. The ink is worn
        # away on this label except for a faint trace of the original number.
        d=new('VectorMath',-1347,702);d.operation='DISTANCE'
        connect(a.outputs['UV'],d.inputs[0]);d.inputs[1].default_value=(.5,.5,0.)
        radius=pigment(d.outputs['Value'],-1017,734,[(.201,.003),(.289,.071),(.361,.317),(.496,.157)])
        connect(radius,mix.inputs[1])
    inked=new('MixRGB',-229,1161);inked.blend_type='MULTIPLY';inked.inputs[0].default_value=.88
    connect(mix.outputs[0],inked.inputs[1]);connect(mul.outputs[0],inked.inputs[2])
    connect(inked.outputs[0],b.inputs['Base Color'])
    # Layer very fine fibres over the large-scale hammer marks.
    q=new('Bump',187,969)
    q.inputs['Distance'].default_value=.00197
    q.inputs['Strength'].default_value=.464
    connect(paper,q.inputs['Height'])
    if b.inputs['Normal'].links:connect(b.inputs['Normal'].links[0].from_socket,q.inputs['Normal'])
    connect(q.outputs[0],b.inputs['Normal'])
    connect(inked.outputs[0],b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=[.183,.344,.093,.283,.421,.314,.438,.183,.177,.494,.456][j]
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    b.inputs['Specular IOR Level'].default_value=.166 if j in (0,2,7) else .312
