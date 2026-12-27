"""Station sequence, animated telescopic light standards and the subway mouth."""
from rig import *
from city import *
def entrance():
    s=rig('01  •  地铁入口亮灯',0,71,30,.003)
    mark(0,'Trickle');mark(12,'Raise');mark(31,'Underground');mark(42,'Contact');mark(55,'Pair')
    s['vignette']=.365;s['glare']=1.33
    mat('Dry lead',.011,.14,.49,.024,18.,spec=.162)
    section('01    ·    砖地与雨水   /   STREET')
    paving()
    drain((1.47,-3.81,.002),.73,heavy=True)
    drain((-2.16,-4.645,.002),.66,heavy=True)
    section('02    ·    地铁入口   /   SUBWAY')
    station_gate()
    section('03    ·    活字招贴   /   POSTERS')
    billboard()
    bsdf('Old print').inputs['Emission Color'].default_value=rgb(.38)
    bsdf('Old print').inputs['Emission Strength'].default_value=.021
    box('Stone backing',(-3.29,0,.089),(.19,4.201,.227),'Concrete',.01)
    section('04    ·    西侧灯笼   /   LANTERNS')
    emit('Gas',3.81,.141)
    left=[]
    for j,y in enumerate([1.94,-1.94]):
        z=4.07 if j==0 else 4.35
        pole('Lantern post %d'%j,(-3.13,y,1.72),z-2.03,.063)
        l=lantern('West lamp %d'%j,(-3.13,y,z),'Gas')
        left.append((-3.13,y,z-.31))
        point('Mantle spill',(-3.13,y,z),.22,.09)
        fx('Marker • west %d'%j,'target',(0,0,.015),l,width=.031,ink=0,label=('ID.OBJ  YY' if not j else 'ID.OBJ'),amount=[(0,0.),(3+j*6,0.),(7+j*6,1.),(18+j*3,.48),(24,.89),(71,.81)])
    section('05    ·    可伸缩路灯   /   TELESCOPES')
    paths=[[(0,2.576),(8,2.63),(15,2.91),(22,3.412),(30,4.059),(38,4.116),(46,4.097),(56,4.011),(71,4.032)],
           [(0,2.75),(5,2.77),(11,2.97),(18,3.497),(24,4.104),(33,4.405),(42,4.38),(50,4.34),(71,4.333)]]
    for j,(y,track) in enumerate(zip([1.94,-1.94],paths)):
        a=group(('NE' if not j else 'SE')+'    /    telescopic post',(3.13,y,0))
        lathe('Foot',(0,0,1.742),[(.142,.008),(.142,.071),(.086,.144),(.076,.205),(.068,.261),(.069,.374)],IRON,28,a)
        rod('Guide sleeve',(0,0,1.81),(0,0,2.18),.068,ALLOY,30,a,.005)
        pin=cyl('Moving piston',(0,0,2),.056,1,ALLOY,36,a)
        loc(pin,*[(i,(0,0,(z-.229+1.861)/2)) for i,z in track])
        scale(pin,*[(i,(1,1,z-.229-1.861)) for i,z in track])
        shade=emit(['Opal • north','Opal • south'][j],0.,.213,.39,.41)
        power(shade,*([(0,0),(44,0),(47,.017),(49,2.6),(50,.347),(52,3.65),(71,2.27)] if j==0 else [(0,0),(37,0),(40,.034),(41,2.7),(42,1.02),(44,3.5),(51,2.4),(71,2.49)]))
        lamp=globe('Globe %d'%j,(0,0,0),shade,a,.289)
        loc(lamp,*[(f,(0,0,z)) for f,z in track])
        bounce=point('Lantern reflection',(0,0,-.32),0.,.43,lamp)
        power(bounce,(36+8*(1-j),0),(43+8*(1-j),6.5),(71,5.2))
        fx('Marker • EAST %d'%j,'target',(-.16,-.037,-.375),lamp,width=.010,ink=1,label='',amount=[(33+j*1,0),(49-7*j,0),(52-7*j,1.),(71,.93)])
    def height(track,f):
        for (l,a),(r,b) in zip(track,track[1:]):
            if f<=r:return mix(a,b,(f-l)/(r-l))
        return track[-1][1]
    section('06    ·    受力悬线   /   WIRES')
    keys=[0,6,11,15,19,23,28,33,38,42,48,54,61,71]
    def endpoint(idx,f):
        if idx<2:return left[idx]
        return (3.13,(1 if idx==2 else -1)*1.94,height(paths[idx-2],f)-.38)
    for a,b,dip,off,count in [(0,1,.48,.13,3),(1,3,.92,.07,4),(0,2,.79,.13,3),(1,2,1.03,-.14,2),(2,3,.85,-.07,4),(0,3,1.17,-.05,2)]:
        for j in range(count):
            cue=[]
            for i in keys:
                x,y=endpoint(a,i),endpoint(b,i)
                fall=dip+j*.142+.123*cos(i*.146+j)*smooth(0,24,i)+.051*sin(i*.24)
                cue.append((i,x,y,fall,off-.085*j+.14*sin(j+i*.066)))
            cablekeys('Tension %d-%d • %d'%(a,b,j),cue,.0086 if j%2==0 else .0115,'Dry lead')
    for j in range(4):
        cord('West line',(-10.,-.4+.6*j,4.2+.33*j),left[j%2],1.34+.069*j,.013,off=.14*j)
    for j in range(2):cord('Loose line • west',(-9.6,.11,4.2-j*.19),left[1],1.13+j*.18,.012,CABLE)
    cablekeys('Overhead lead',[(i,endpoint(3,i),(10.,1.,6.7),1.36,.18) for i in keys],.018)
    section('07    ·    栓与街角   /   HYDRANT')
    plug=fireplug((3.66,-3.011,0),turn=-18)
    b=bin_((5.02,-6.24,0))
    garbage((4.61,-6.29,.001),1.18,seed=3)
    garbage((4.89,-6.83,.001),.81,seed=6)
    garbage((5.37,-6.83,.001),1.03,seed=1)
    section('08    ·    纸片   /   LOOSE LEAVES')
    scatter_pages(21,0,71,(-6.2,8.3,.34,4.91),seed=6321,zones=(.16,3.71),travel=(-.72,-.114,.33))
    g=newspaper('Windblown / corner',(1.81,-3.7,.06),(0,4,-6),seed=23)
    g.children[0].data.materials[0]=emit('Flash paper',.15,.67,.57)
    power('Flash paper',(0,.42),(11,.12),(24,.022),(36,.007),(71,.021))
    loc(g,(0,(2.01,-3.83,.1)),(22,(1.44,-3.56,.12)),(45,(.99,-3.28,.271)),(71,(.47,-3.54,.26)))
    rotate(g,(0,(0,5,-16)),(20,(15,11,-64)),(47,(233,-35,-134)),(71,(390,6,-221)))
    g=newspaper('Flyer in the light',(5,0,0),seed=333)
    loc(g,(0,(6.17,1.24,2.36)),(32,(6.05,.86,2.428)),(71,(5.49,-.55,1.991)))
    rotate(g,(0,(3,0,10)),(39,(35,19,-12)),(71,(78,-24,-31)))
    section('09    ·    地下室透光   /   LIGHTWELL')
    shaft=emit('White from below',0.,.035,.61,0.)
    t=shaft.node_tree;nd=t.nodes;link=t.links.new
    tex=nd.new('ShaderNodeTexCoord');tex.location=(-1000,0)
    split=nd.new('ShaderNodeSeparateXYZ');split.location=(-810,0)
    fade=nd.new('ShaderNodeMapRange');fade.location=(-609,0)
    fade.inputs['From Min'].default_value=.027;fade.inputs['From Max'].default_value=.927
    fade.inputs['To Min'].default_value=1.0;fade.inputs['To Max'].default_value=.294
    m=nd.new('ShaderNodeMath');m.operation='POWER';m.inputs[1].default_value=2.48;m.location=(-380,34)
    link(tex.outputs['Generated'],split.inputs[0]);link(split.outputs['X'],fade.inputs['Value'])
    link(fade.outputs[0],m.inputs[0]);link(m.outputs[0],bsdf(shaft).inputs['Emission Color'])
    power(shaft,(0,0),(25,0),(32,.02),(39,.35),(44,1.47),(49,2.91),(54,9.06),(59,12.32),(71,9.3))
    a=plane('Lift from below',(-.25,0,.001),5.69,3.62,shaft)
    loc(a,(0,(-.25,0,-.592)),(26,(-.25,0,-.421)),(38,(-.25,0,-.018)),(52,(-.25,0,.055)),(71,(-.25,0,.08)))
    l=area('Shaft fill',(-1.06,.1,.072),(-1.2,0,3),0,3.43,1.32)
    power(l,(0,0),(30,.01),(42,8.),(54,134),(60,206),(71,154))
    rim=area('Pole rim',(3.71,3.337,5.34),(1,0,2.4),18,3.,.61)
    power(rim,(0,5),(38,13),(51,87),(71,66))
    l=area('Overhead strip',(-2.1,-3.4,6.03),(-.6,0,1.),6.9,4.7,.28)
    area('Back edge',(-5.28,3.61,4.9),(-2.,.31,1.87),6.,3.02,.43)
    spot('Poster pool',(-5.01,-1.64,3.44),(-3.153,0,1.67),11.4,58,.22,.73)
    spot('Flyer pool',(4.54,-5.4,4.2),(2.,-4.,0.),12.,35,.26,.74)
    l=spot('Vapor counter',(6.51,-1.18,2.3),(3.507,-3.1,.334),45.,60,.2,.7)
    power(l,(0,7.),(33,12.),(49,39.),(61,88.),(71,69.))
    spot('Low grazing pool',(7.58,-2.74,2.143),(3.58,-4.46,-.13),42.,46,.36,.81)
    spot('Letter catch',(-4.754,-.41,3.2),(-3.19,.04,2.26),13.64,33,.089,.44)
    l=area('Floor return',(5.11,.71,1.49),(2.55,-4.51,.03),7.,1.52,.173)
    power(l,(0,3.6),(33,4.53),(55,12.54),(71,13.78))
    # Screen elements refer to 3D empties. Their pixels are made by the programmable compositor.
    shaftanim=[(0,0.),(30,0.),(38,.08),(44,.52),(52,.86),(58,1.46),(71,1.367)]
    fx('Vault diffusion','vapor',(-1.26,-.12,.674),w=3.04,h=1.308,seed=35,amount=shaftanim,spread=.18,speed=.29,occlusion=1.,softness=.18)
    fx('Steam • grate','vapor',(4.03,-2.21,.463),w=1.38,h=.675,seed=39,amount=[(0,.012),(33,.087),(51,.172),(66,.38),(71,.295)],spread=.57,speed=1.13,occlusion=.98)
    fx('Steam • drift','vapor',(4.78,-2.,.932),w=2.054,h=1.33,seed=367,amount=[(0,.023),(48,.05),(66,.12),(71,.18)],spread=.56,speed=.73,occlusion=.7)
    fx('Hydrant scan','target',(-.046,-.048,.614),plug,width=.033,ink=2,label='ID.OBJ',amount=[(23,0.),(33,.6),(48,.22),(56,.81),(71,.86)])
    anchor=fx('Kerb scan','target',(-.249,.229,.639),b,width=.031,ink=1,label='ID OBJ',amount=[(31,0.),(39,.45),(68,.94)])
    leader=fx('Link','link',(-2.82,-2.02,3.98),b_x=4.75,b_y=-6.0,b_z=.668,amount=[(18,0.),(24,.03),(32,.53),(43,.71),(71,.71)])
    leader['link_to']=anchor
    for j,x in enumerate([-1.56,0,1.56]):
        fx('Survey pin','pin',(x,-2.044,1.766),width=.005,ink=1,amount=[(5+j*4,0.),(12+j*4,.65),(28,.34),(48,.98)])
    fx('Shaft air','vapor',(-.251,2.46,1.12),w=4.01,h=2.59,seed=455,amount=[(0,.0),(36,.007),(58,.077),(71,.098)],spread=.34,speed=.29,occlusion=.95)
    for k,(yaw,elev,span,u,v) in enumerate([(33.04,13.12,12.8,.431,.839),(32.7,13.54,13.408,.432,.834),(32.15,14.237,14.063,.44,.825),(32.41,14.41,14.76,.443,.809)]):
        camera(yaw,elev,span,u,v,frame=[0,24,47,71][k])
    finish(frame=62)
