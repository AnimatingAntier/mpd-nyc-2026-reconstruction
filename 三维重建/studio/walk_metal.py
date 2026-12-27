"""02 · Sculpted lips: the anodised lower casting and rolled visor.
The moving highlight uses an independent light return on each casting.
The four lower ribs remain in the geometry when the source is turned off.
"""
from rig import *
def finish_metal(label,keys,j):
    m=emit(label,.5,.174,.291,.579)
    a=bsdf(m);tr=m.node_tree
    n=tr.nodes.new('ShaderNodeNewGeometry');n.location=(-1037,-611)
    u=tr.nodes.new('ShaderNodeVectorMath');u.operation='DOT_PRODUCT';u.location=(-811,-612)
    tr.links.new(n.outputs['Normal'],u.inputs[0]);u.inputs[1].default_value=(.091,-.087,-1.)
    v=tr.nodes.new('ShaderNodeMapRange');v.location=(-582,-619)
    v.inputs['From Min'].default_value=.068;v.inputs['From Max'].default_value=.89
    v.inputs['To Min'].default_value=.161
    tr.links.new(u.outputs['Value'],v.inputs['Value'])
    last=v.outputs[0]
    if j>=2:
        uv=tr.nodes.new('ShaderNodeTexCoord');uv.location=(-1398,-877)
        c=tr.nodes.new('ShaderNodeSeparateXYZ');c.location=(-1148,-887)
        tr.links.new(uv.outputs['Generated'],c.inputs[0])
        for i,(lo,hi) in enumerate([(.871,.682),(.017,.208)]):
            r=tr.nodes.new('ShaderNodeMapRange');r.location=(-868+i*217,-914)
            r.inputs['From Min'].default_value=lo+(2-j)*.017
            r.inputs['From Max'].default_value=hi
            r.inputs['To Min'].default_value=.121 if j==2 else .019
            tr.links.new(c.outputs['X'],r.inputs['Value'])
            mul=tr.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.location=(-405+i*178,-701)
            tr.links.new(last,mul.inputs[0]);tr.links.new(r.outputs[0],mul.inputs[1]);last=mul.outputs[0]
    tr.links.new(last,a.inputs['Emission Color'])
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    power(m,*keys)
    return m.name
def glint(j):
    amp=(.111,.443,.728,1.221,1.34,1.196,.947,.743,.334,.133)
    i=int(bound(j+4,0,9))
    q=amp[i]
    if j<-1:q*=.477
    if j<-4:
        w=.99 if j>=-7 else .174
        return [(72,.002),(81,.013),(85,.473*w),(91,1.663*w),(95,2.217*w),(104,1.971*w),(110,1.281*w)]
    if j>5:return [(72,.008),(88,.031),(94,.047),(107,.044),(110,.023)]
    if j>=3:q*=.187
    if j<=-2:q*=1.282
    peak=(.993,1.233,1.066,.901,.944,.911,.956,.997,.923,.786)[i]
    t=1.02*(j-2) if j>=2 else 0.
    if j<-1:peak*=1.732
    if j==-4:q*=1.71
    return [(72,.667*q),(77,1.119*q),(81,1.151*q),(84,.662*q+(.241 if j< -1 else .05)*peak),
            (87,.361*q+(.584 if j< -1 else .284)*peak),(91,.171*q+.73*peak),(94+t*.37,1.12*peak),
            (98+t,.952*peak),(103+t*.51,1.017*peak),(107,.972*peak),(110,.821*peak)]
def foot(home,j):
    if j is None:
        curve('Weak lip',[(x,-.133,z)for x,z in rounded(.528,1.043,.086,9)[20:]],.009,'Press steel',home)
        return
    key='Downlight / %+.2d'%j
    m=finish_metal(key,glint(j),j)
    a=group('Water break • 铸造滴水边',(0.,0.,0.),p=home,sz=.069)
    # Cross-section in depth, two small fillets and three grooves.
    profile=[(-.151,.031),(-.156,.028),(-.156,.018),(-.148,.007),(-.129,.004),
        (-.1,.004),(-.075,.003),(-.068,.009),(-.061,.003),(-.011,.002),
        (-.003,.009),(.003,.002),(.043,.002),(.05,.014),(.059,.002),
        (.099,.005),(.121,.009),(.13,.022),(.132,.057)]
    P=[];F=[];T=[]
    length=len(profile)
    xs=rounded(.567,1.079,.096,18)[38:]
    for i,(x,z) in enumerate(xs):
        u=bound((z+.5415)/.096)
        for k,(y,d) in enumerate(profile):
            P.append((x*(1.-d*u*1.64),y,z+d*(1.-u)))
            if i and k:
                v=i*length+k
                F.append((v-length-1,v-length,v,v-1))
                T.append(int(k in (14,)))
    q=mesh('返光翅片  /  Cast channels',P,F,m,a,smooth=True)
    q.data.materials.append(material('Mast collar'))
    for f,k in zip(q.data.polygons,T):f.material_index=k
    curve('Fine trim',[(x,-.152,z+.034)for x,z in xs],.0032,'Pencil enamel',a)
    curve('Outer lip',[(x,-.157,z+.011)for x,z in xs],.0043,m,a)
    curve('Drop ridge',[(x,-.127,z+.002)for x,z in xs],.0023,m,a)
    for i in range(3):
        box('Fold',(0.,-.079+.066*i,-.531),(.403,.055,.016),m,.0064,a)
    for side in [-1,1]:
        cyl('Spring clip',(side*.234,-.129,-.471),.009,.013,'End stop',16,a,(90,0,0))

def shade(p,depth,wide=.491,fall=.082):
    # The hood's side returns are drawn further back toward the foot and
    # rolled in at the front. Its elliptical roof is not a flat wedge.
    w=wide;h=.487;r=.083
    def side(k):
        return [(k*w*.5,v)for v in [-.196,-.168,-.142,-.113,-.072,-.017,.059,.113]]
    samples=side(-1)+list(reversed(rounded(w,h,r,16)[:34]))+list(reversed(side(1)))
    pts=[];faces=[];ids=[]
    for i,(x,z) in enumerate(samples):
        q=bound((z+h*.476)/h)
        t=depth*(.089+.616*sqrt(q)+.295*(1.-(1.-q)**4.8))
        if z<-.13:t*=.28+.72*sqrt(bound((z+.196)/.066))
        profile=[(.002,1.),(.211,1.006),(.501,1.014),(.748,1.022),(.912,1.031),
                 (.975,1.032),(.998,1.027),(1.,1.013),(.998,.992),(.97,.986),(.718,.978),(.417,.969),(.024,.958)]
        n=len(profile)
        for k,(f,scale) in enumerate(profile):
            tilt=f**1.37*q**1.47
            pts.append((x*scale,-f*t,z*scale-fall*tilt+.013*sin(f*pi)*q**1.97))
            if i and k:
                a=i*n+k
                faces.append((a-n,a,a-1,a-n-1));ids.append(1 if 6<=k<=8 else 2 if k>8 else 0)
    o=mesh('Cowl   /   外翻遮光罩',pts,faces,'Sleeve gloss',p,smooth=True)
    o.data.materials.append(material('Hat brim'));o.data.materials.append(material('Machine black'))
    for face,k in zip(o.data.polygons,ids):face.material_index=k
    curve('Spun edge',pts[7::n],.0031,'Hat brim',p,res=1)
    return o
