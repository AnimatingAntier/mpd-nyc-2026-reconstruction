"""05 • Letterpress stencils, cast iron pitting and etched zinc.
The paint is built in the wall tangent plane, in front of the mortar.
"""
from rig import *
from fire_set import pick

def patina():
    # Two scales of roughness for the old block work. Object coordinates
    # keep both the specular lobe and the chips stable during the pan.
    for name in ('Limestone','Spalling','Grit','Ash wet','Concrete','Washed ink','Peeling enamel',
                 'Weather chalk','Marker soot','Weather wash','Weather shadow','Zinc sheet','Fire iron','Gasket'):
        if name not in G.m:continue
        m=material(name);t=m.node_tree;nodes=t.nodes;links=t.links.new
        bs=bsdf(m)
        for n in nodes:
            if n.type=='BUMP':
                n.inputs['Strength'].default_value=.594
                n.inputs['Distance'].default_value*=1.73
            if n.type=='TEX_NOISE':
                n.inputs['Detail'].default_value=6.74
                n.inputs['Roughness'].default_value=.772
        tc=nodes.new('ShaderNodeTexCoord');tc.location=(-1054,-497)
        noise=nodes.new('ShaderNodeTexNoise');noise.location=(-821,-515)
        noise.inputs['Scale'].default_value=81.7
        noise.inputs['Detail'].default_value=3.44
        noise.inputs['Roughness'].default_value=.633
        links(tc.outputs['Object'],noise.inputs['Vector'])
        contrast=nodes.new('ShaderNodeMapRange');contrast.location=(-519,-568)
        for tag,number in zip(('From Min','From Max','To Min','To Max'),(.324,.555,.294,1.136)):
            contrast.inputs[tag].default_value=number
        links(noise.outputs['Fac'],contrast.inputs[0])
        scale=nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.location=(-223,-514)
        col=bs.inputs['Base Color']
        if col.links:links(col.links[0].from_socket,scale.inputs[0])
        else:scale.inputs[0].default_value=col.default_value[:3]
        links(contrast.outputs[0],scale.inputs['Scale'])
        links(scale.outputs[0],col)
    # Modulate the luminous highlight by the finish of the metal.
    for name in ['High-voltage streak','Hot foot','Steel wet edge','Zinc sheen','Grate chase',
          'Travelling lift','Lift edge','Last step','Cantilever','West crossbeam','Side swage']+['Blade bank '+str(j)for j in range(6)]:
        if name not in G.m:continue
        m=material(name);t=m.node_tree;nodes=t.nodes;links=t.links.new
        bs=bsdf(m)
        tc=nodes.new('ShaderNodeTexCoord');tc.location=(-1088,-401)
        tex=nodes.new('ShaderNodeTexNoise');tex.location=(-834,-402)
        tex.inputs['Scale'].default_value=48.
        tex.inputs['Detail'].default_value=4.03
        tex.inputs['Roughness'].default_value=.735
        links(tc.outputs['Object'],tex.inputs[0])
        cl=nodes.new('ShaderNodeValToRGB');cl.location=(-545,-404)
        a,b=cl.color_ramp.elements
        a.position=.293;b.position=.589
        a.color=rgb(.008);b.color=rgb(1.)
        links(tex.outputs['Fac'],cl.inputs[0])
        links(cl.outputs['Color'],bs.inputs['Emission Color'])

def stencil(S):
    """Masonry lettering over the transformer, including a small subway car.
    Solid raised letters, offset shadow, windows and pinstripes remain editable.
    """
    section('21    ·    墙画与雨蚀    /    Painted relief')
    mat('Weather chalk',.339,.096,.721,.438,16.,grain=.94)
    mat('Weather wash',.187,.102,.682,.466,15.1,grain=.86)
    mat('Weather shadow',.089,.151,.584,.432,13.22,grain=.829)
    mat('Ditch',.008,.065,.658,.356,24.5,grain=.828)
    a=S.paint;atframe(239)
    inv=a.matrix_world.inverted()
    def vertex(u,v,d=0.):return inv@pick(239,u,v,Y=-.013-d)
    def line(name,p,m='Weather shadow',r=.0039,d=.001,loop=False):
        o=curve(name,[vertex(*q,d) for q in p],r,m,a,res=1,cyclic=loop)
        o.visible_shadow=False;return o
    def shape(name,p,m,d=.0):
        v=[vertex(*q,d)for q in p]
        o=plate(name,[(q.x,q.z)for q in v],.00027,m,a,(0.,v[0].y,0.))
        o.visible_shadow=False;return o
    for j,(text,px,z,h,stretch,ang) in enumerate([('MOTION',1558,284,.348,.976,-3.18),
                                            ('PLUS+',1612,322,.305,1.084,-3.1)]):
        for n,(dx,dy,d,m) in enumerate([(7.,3.8,.001,'Weather shadow'),(-2.1,-2.6,.0024,'Weather wash'),(0.,0.,.0039,'Weather chalk')]):
            pos=vertex(px+dx,z+dy,d)
            # Sheared display face; preserve live text for both lines.
            o=type3('漆字 · %d · '%(1+n)+text,text,pos,h,m,'Montserrat-Black',a,
                    (90,ang,0),stretch,depth=.00057,tracking=.887)
            o.visible_shadow=False
    pts=[(1375,381),(1377,377),(1421,355),(1459,342),(1466,345),
         (1471,422),(1454,437),(1405,452),(1383,448)]
    roof=[(1377,377),(1413,342),(1439,330),(1457,328),(1466,333),(1459,342),(1421,355)]
    shape('地铁 · 车身',pts,'Weather wash',.004)
    shape('地铁 · 车顶',roof,'Weather wash',.005)
    shape('地铁 · 车厢',[(1459,342),(1472,328),(1481,403),(1471,422),(1466,345)],'Weather shadow',.005)
    line('地铁 · 车体线',pts,'Weather shadow',.0034,.006,True)
    line('地铁 · 车顶线',roof,'Weather shadow',.0031,.006,True)
    for j,(x,y,w,h) in enumerate([(1383,390,11,26),(1400,382,17,24),(1423,373,15,25),(1441,366,16,23)]):
        glass=[(x,y),(x+w,y-w*.407),(x+w+2,y+h-w*.407),(x+2,y+h)]
        shape('地铁 · 车窗 %d'%j,glass,'Weather shadow',.007)
        line('地铁 · 车窗压条',glass,'Weather chalk',.00238,.008,True)
        if j in (1,2):line('地铁 · 门边',[(x-2,y-5),(x+1,y+52),(x+w+3,y+46),(x+w,y-11)],'Weather chalk',.00197,.0076)
    for x,y in ((1392,432),(1454,411)):
        line('地铁 · 尾灯',[(x+3.67*cos(i*.392699),y+4.86*sin(i*.392699)) for i in range(16)],'Weather shadow',.00262,.009,True)
    line('地铁 · 编号牌',[(1404,371),(1417,365),(1418,370),(1404,375)],'Weather shadow',.00279,.007,True)
    rng=random.Random(374)
    for i in range(175):
        x=rng.uniform(1368,1773)
        y=rng.uniform(343,493)-.412*(x-1370.)
        w=rng.uniform(1.2,11.26);h=rng.uniform(-7.,-1.51)
        line('墙绘 · 漆屑',[(x,y),(x+w*.5,y+.61*h-1.11),(x+w,y+h)],
             rng.choice(['Grit','Washed ink','Weather wash','Weather chalk','Weather shadow']),
             rng.uniform(.0007,.0042),.0112)
    # Upper inset conduit and the old cement bed that holds it.
    line('涂层 · 上缘',[(1405,247),(1407,261),(1591,187),(1775,118)],'Weather shadow',.0071,.024)
    pts=[vertex(u,v,.046) for u,v in [(1401,236),(1406,253),(1447,239),(1891,72)]]
    curve('走线 · 完整管',pts,.011,'Fire iron',a,res=2)
    for i in range(23):
        u=1439+i*17.46;v=242-i*6.789
        w=rng.uniform(.0017,.0048)
        line('线槽 · 渗水',[(u,v),(u+1,v+11),(u+.4,v+rng.uniform(17.,61.))],
             rng.choice(['Weather shadow','Rising damp','Grit']),w,.007)

    # The extreme right edge reveals part of a second, older painting.
    # These chipped brush strokes extend beyond the camera gate.
    for j in range(36):
        u=rng.uniform(-3.8,4.6)
        line('右墙 · 旧涂鸦',[(x+u+rng.uniform(-1.8,1.8),y+1.04*j)
              for x,y in [(1791,513),(1803,525),(1813,532),(1828,528),(1852,511),(1879,508),
                          (1911,512),(1931,531),(1948,541)]],
               rng.choice(['Weather chalk','Weather wash','Spalling']),rng.uniform(.003,.011),.017)
    for j in range(17):
        r=rng.uniform(86.,95.)
        line('右墙 · 底纹',[(1968+r*cos(.272*i),664+137*sin(.272*i)) for i in range(25)],
               rng.choice(['Weather wash','Limestone','Marker soot','Rising damp']),rng.uniform(.002,.007),.018)
    for j in range(6):
        x=1842+rng.uniform(-7,7)
        line('右墙 · 笔画',[(x,527),(x+5,557),(x+14,686),(x+21,711),(x+32,733)],'Weather chalk',.011,.0132)
    for j in range(4):
        x=1892+21*j
        line('右墙 · 斜字',[(x,570),(x+11,582),(x+49,576),(x+4,589),(x+19,628)],
              rng.choice(['Weather shadow','Weather wash','Weather chalk']),.009,.016)
    # Hard aperture across the top wall and small service nicks.
    cable=[vertex(x,y,.083) for x,y in [(1221,289),(1453,265),(1716,244),(2081,212)]]
    track=curve('东楼 · 横线',cable,.0101,'Gasket',a,res=2,soft=True)
    loc(track,(187,(.0,.0,-.146)),(193,(.0,.0,-.095)),(199,(.0,.0,.009)),(211,(.0,.0,.19)),(221,(.0,.0,.322)),(239,(.0,.0,.601)))
    line('配电箱 · 黑线',[(1462,754),(1453,699),(1473,727),(1487,778)],'Weather shadow',.004,.012)

def transform(S):
    p=S.cab
    for o in list(p.children_recursive):
        if o.name.startswith(('Scratch','Chipped edge','Pencil trace','Old campaign sticker','Flaking paint','Blue pencil','Flash','Warning border','Foundation','Black border','Subheading','Header')):
            o.visible_shadow=False
        if o.name.startswith('Flaking paint'):o.scale=(.56,1.,.458)
        if o.name.startswith('Scratch'):
            o.data.bevel_depth*=.857
        if o.name.startswith('Warning border'):o.data.bevel_depth*=.942
        if o.name.startswith('Header') and o.type=='FONT':o.scale.x*=.943
        if o.name.startswith('Flash'):o.scale=(.878,1.,1.147)
    # Small arrows and a manufacturer's mark. Keep each as a text object.
    for label,mark,x,z,h,r,st in [('危险标识','Ctr',.273,-.167,.026,1.,1.08),
       ('警告贴','BREAK',.084,-.349,.029,-23.,1.04),('扳手标','U.S.',-.224,-.309,.021,-27.,1.04),
       ('柜体字','R',.149,.34,.044,13.,1.)]:
        o=type3(label,mark,(x,-.192,z),h,'Paper','FiraSans-Heavy',p,(90.,r,0.),st,depth=.0005)
        o.visible_shadow=False
    for x,z in [(.228,-.183),(.215,-.173),(.229,-.164),(.137,-.357)]:
        curve('记号 · 铅笔',[(x-.019,-.194,z+.051),(x,-.194,z+.01),(x+.001,-.194,z-.023)],
              .0022,'Paper',p,res=1)
    for x,z in [(.163,-.382),(.186,-.363)]:
        curve('双箭头',[(x-.035,-.194,z-.027),(x+.024,-.194,z+.011),(x+.014,-.194,z+.016)],.0033,'Paper',p,res=1)
