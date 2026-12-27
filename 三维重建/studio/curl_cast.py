"""33  /  Rolled octagonal shafts, a wide-foot inspection door and printed marks."""
from street_forge import *
from curl_layout import *
import street_silver as silver
from tower_cells import Nodes

def zinc(name,grey,mix0,face):
    m=mat(name,grey,.736,.341,.103,71.,grain=.897)
    silver.pearl(m,mix0,face)
    n=Nodes(m.node_tree);N=n.add;L=n.link;op=n.op
    tex=N('ShaderNodeTexCoord','局部坐标',-1679,769)
    c=N('ShaderNodeVectorMath','轧纹',-1451,758);c.operation='MULTIPLY'
    L(tex.outputs['Object'],c.inputs[0]);L((1.,1.,.571),c.inputs[1])
    dust=N('ShaderNodeTexNoise','镀层起皮',-1173,766)
    L(c.outputs[0],dust.inputs[0]);L(119.,dust.inputs['Scale'])
    L(5.,dust.inputs['Detail']);L(.82,dust.inputs['Roughness'])
    ramp=N('ShaderNodeMapRange','嵌屑',-917,793)
    for j,y in enumerate([dust.outputs[0],.624,.774,.0,.489]):L(y,ramp.inputs[j])
    b=bsdf(m);src=b.inputs['Emission Color'].links[0].from_socket
    xy=N('ShaderNodeSeparateXYZ','上沿受光',-1463,1157);L(tex.outputs['Object'],xy.inputs[0])
    ramp2=N('ShaderNodeMapRange','沿杆的掠射光',-1108,1183)
    level=1. if '基座' in name else .354 if '工字' in name else .843 if '中层' in name else .661
    peak=1. if '基座' in name else 1.559 if '工字' in name else .846
    for j,y in enumerate([xy.outputs['Z'],.47,4.177,level,peak]):L(y,ramp2.inputs[j])
    chrome=op('MULTIPLY',src,ramp2.outputs[0],'反光漆',-742,1077)
    # Regular rolling marks broken up by larger mill flecks.
    mill=N('ShaderNodeTexNoise','蚀斑',-872,1547)
    L(c.outputs[0],mill.inputs[0]);L(23.,mill.inputs['Scale']);L(.766,mill.inputs['Roughness'])
    stain=N('ShaderNodeMapRange','油污',-651,1581)
    for j,y in enumerate([mill.outputs[0],.326,.669,.733,1.194]):L(y,stain.inputs[j])
    speck=op('MULTIPLY',ramp.outputs[0],stain.outputs[0],'亮斑',-413,855)
    flare=op('MULTIPLY',speck,ramp2.outputs[0],'细粒反光',-196,1054)
    src1=op('MULTIPLY',chrome,stain.outputs[0],'粗锌',-371,1245)
    q=op('ADD',src1,flare,'镍层',36,875)
    L(q,b.inputs['Emission Color'])
    return m
def finish_casting():
    zinc('斜杆  /  下层铸钢',.16,.751,.463)
    zinc('斜杆  /  中层铝板',.231,.921,.486)
    zinc('斜杆  /  工字高光',.353,3.784,.619)
    zinc('斜杆  /  基座',.144,.914,.469)
    zinc('斜杆  /  后排',.153,1.267,.576)
    zinc('斜杆  /  镍边',.194,1.018,.549)
    mat('老化贴纸',.261,.174,.493,.091,73.,grain=.88)
    mat('旧油墨',.027,.107,.518,.059,64.,grain=.861)
    for name,v in [('老化贴纸',.436),('旧油墨',.134),('支点轴承',.071)]:
        b=bsdf(name);b.inputs['Emission Color'].default_value=rgb(1.)
        if hasattr(material(name).cycles,'emission_sampling'):material(name).cycles.emission_sampling='NONE'
        power(material(name),(1110,.037*v),(1113,.829*v),(1117,1.261*v),(1121,1.113*v),(1127,1.314*v))
    e=emit('反光涂料',.21,.387,.4,.31)
    if hasattr(e.cycles,'emission_sampling'):e.cycles.emission_sampling='NONE'
    power(e,(1110,.003),(1113,.321),(1118,.774),(1122,.681),(1127,.427))
def offset(panel,phi,travel,r):
    o=group('平面印刷位',(0.,0.,travel),rot=(.0,.0,phi),p=panel,sz=.053)
    return group('铭牌',(0.,-r*.92388-.0016,0.),p=o,sz=.037)
def decal(panel,phi,t,r,unit,kind=0,j=0):
    w=offset(panel,phi,t,r)
    w.scale=(unit,1.,unit);w.rotation_euler.y=rad(-4.+7.33*(j%3))
    mi='旧油墨';hi='反光涂料';si='老化贴纸'
    if kind==0:
        cyl('老贴纸',(0,-.0004,0),.055,.002,si,28,w,(90,0,0))
        torus('印刷边线',(0,-.0019,0),.045,.0041,mi,30,w,(90,0,0),s=4)
        torus('外圈残墨',(0,-.0019,0),.053,.0018,hi,24,w,(90,0,0),s=4)
        for k in (-1,1):cyl('眼睛',(.014*k,-.002,.013),.0061,.002,mi,11,w,(90.,0.,0.))
        curve('微笑',[(-.029,-.003,-.003),(-.014,-.003,-.024),(0.,-.003,-.025),(.027,-.003,-.013)],.0037,mi,w,soft=True)
        type3('数字','042',(.043,-.002,-.032),.023,hi,'FiraMono-Bold',w,depth=.00046)
    elif kind==1:
        box('号码纸',(0.,0.,.0),(.074,.001,.141),si,.00046,w)
        type3('编号','NYC',(-.003,-.001,.009),.055,mi,'FiraSans-Heavy',w,rot=(90.,-90.,0.),stretch=1.11,depth=.0005)
        for k in range(6):
            box('撕边',(.023,-.0015,.061-.008*k),(.023*(.3+.71*float(k%2)),.0006,.0031),hi,.0002,w)
        box('短杠',(-.018,-.0014,-.049),(.042,.0006,.0098),mi,.0002,w)
    elif kind==2:
        rim('检修章',(0.,-.001,.0),.086,.133,.021,.0031,mi,w,N=4)
        type3('街区编号','18',(.0,-.001,.017),.078,hi,'FiraSans-Bold',w,depth=.00042)
        for j0 in range(6):
            box('条码',(-.031+j0*.011,-.0012,-.034),(.0031+.002*(j0%2),.001,.04),mi,.00042,w)
        rod('划痕',(-.061,-.003,-.067),(.036,-.003,.061),.0024,hi,5,w)
    else:
        for k in range(4):
            c=mi if k%3 else hi
            box('残墨',(.016-.011*k,-.0006,.013*math.cos(14.1*k)),(.0043,.0009,.042+.031*math.cos(3.68*k)),c,.0003,w)
def shaft(p,i,details):
    capture=i<5
    foot=lathe('柱脚',(.0,.0,-1.927),[(.341,.0),(.341,1.813),(.344,1.822),(.344,1.891),(.337,1.917),(.237,1.949),(.224,1.967),(.213,1.999)],'斜杆  /  基座',8,p,smooth=False)
    section=lathe('拉伸八角铝杆',(.0,.0,.0),[(.219,.022),(.218,.087),(.212,.153),(.208,.18),(.195,5.213),(.179,6.814 if not i else 6.587),(.176,11.47 if not i else 6.783+.886*max(0.,1.-i/3.))],'斜杆  /  下层铸钢',8,p,smooth=False)
    if len(section.data.materials)==1:
        section.data.materials.append(material('斜杆  /  中层铝板'))
        section.data.materials.append(material('斜杆  /  工字高光'))
        for j,poly in enumerate(section.data.polygons):
            if j<48:poly.material_index=2 if j%8==6 else (1 if j%8 in (5,7) else 0)
    if capture:
        for v,h in [(-.031,.014),(.089,.009),(.157,.011),(3.747,.017),(3.881,.022),(4.501,.016),(4.644,.014),(5.187,.016),(5.702,.013)]:
            r=.349 if v<.0 else .223 if v<.17 else .1975+(5.226-v)*.0031
            lathe('镍带',(0.,0.,v),[(r-.001,0.),(r,h*.114),(r,h*.788),(r-.002,h)],'支点轴承',8,p,smooth=False)
        if i==0:
            o=offset(p,-22.5,-.421,.347)
            panel=box('检修盖',(0.,0.,0.),(.221,.011,.63),'斜杆  /  基座',.005,o)
            silver.response(panel,[(1110,.026),(1113,.097),(1117,.227),(1127,.426)])
            rim('阴刻槽',(0.,-.005,.0),.221,.646,.019,.0049,'旧油墨',o,N=5)
            for x in (-1,1):
                for z in (-1,1):cyl('盖板螺栓',(.092*x,-.008,.291*z),.0088,.011,STEEL,6,o,(90.,0.,0.))
            cover=offset(p,-67.5,-.404,.343)
            rim('转角缝',(0,-.003,.0),.197,.572,.017,.0051,'支点轴承',cover,N=4)
        for k,(phi,t,sc,kind) in enumerate([(-22.5,.084,1.044,2),(-22.5,.179,1.117,0),(-22.5,.267,1.05,2),(-67.5,.445,1.13,3),(-22.5,.962,1.027,1),(-22.5,.437,.839,2),(-22.5,.367,.814,3),(22.5,.34,.71,2),(22.5,.161,.847,3)]):
            if i>0 and (k>2 or k==0 or i>1 and k==2 or (i>1 and k==1)):continue
            ta=t+.109*((i*37)%3)
            decal(p,phi,ta*5.235,.208-.013*ta,sc,kind,k)
            if i==0 or (i==1 and k==1):decal(p,phi,ta*5.235+.052,.209-.013*ta,sc*.91,3,k+1)
        if 0<i<5:
            for k in range(4):
                ta=.093+.088*k+.041*math.cos(i*1.736+k*7.317)
                decal(p,(-22.5 if k%3 else 22.5),ta*5.235,.208-.013*ta,.873+.216*sin(i*91.73+3.6*k),3 if k%2 else 2,k+1)
    if details:
        for k in range(9):
            ta=.061+.092*k
            decal(p,22.5 if k%3 else -67.5,ta*5.235,.208-.013*ta,.71+.203*math.sin(7.21*k),3,k)
    return foot,section
def path(lens,i,f):
    near=NEAR+.696*i;far=FAR+.507*i
    if i==0:
        x,y,xx,yy,phi=main(f)
    else:
        xx,yy,angle=shoulder(i,f)
        approach=smooth(0.,3.,i)
        xx-=19.*approach;yy-=6.*approach
        angle+=.971*smooth(0.,2.,i)+1.441*math.sin(i*.39)
        angle+=1.11*smooth(3.,8.,i)
        length=1173.-241.*smooth(1.,7.,i)-229.*smooth(7.,19.,i)
        x=xx-length*math.cos(rad(angle));y=yy-length*math.sin(rad(angle))
        phi=25.31+.72*i+1.337*sin(i*.719)
    x0=lens.ray(f,x,y,near-lens.dist)
    x1=lens.ray(f,xx,yy,far-lens.dist)
    return x0,x1,phi
def distress(spin,i):
    """Extruded edge line and small fractures of the zinc surface. Each plane
    follows the taper. Clusters follow the mill rather than screen coordinates."""
    import random
    rnd=random.Random(3321133+i*71)
    for j,(phi,lo,hi,r0,r1) in enumerate([(-22.5,.196,2.981,.208,.201),(22.5,.196,3.761,.208,.199),(-22.5,-.932,-.107,.341,.341),(22.5,-.881,-.127,.341,.341)]):
        if i>1 and j>1:break
        face=group('锌屑     /    %d·%d'%(i+1,j+1),p=spin,rot=(0.,0.,phi),sz=.024)
        def rad0(z):
            return .92388*mix(r0,r1,(z-lo)/(hi-lo))
        points=[[],[]];polys=[[],[]]
        for part in range(46 if j<2 else 47):
            z=rnd.uniform(lo,hi)
            x0=rnd.uniform(-.344,.344)*r0
            if j<2 and rnd.random()<.631:
                z=rnd.choice((.457,.987,1.33,2.24))+.141*rnd.gauss(0.,1.)
            for chip in range(rnd.randrange(4,22)):
                x=x0+rnd.gauss(0.,.013);t=z+rnd.gauss(0.,.053)
                if not lo<=t<=hi or abs(x)>.368*rad0(t):continue
                w=rnd.uniform(.00074,.00306)
                h=rnd.uniform(.00087,.00577)
                skew=rnd.uniform(-.003,.003)
                c=int(rnd.random()<.484)
                P=points[c];g=len(P)
                for u,v in [(-1,-.7),(.8,-.97),(1.,.89),(-.31,1.)]:
                    P.append((x+w*u+skew*v,-rad0(t+v*h)-.0017,t+v*h))
                polys[c].append((g,g+1,g+2,g+3))
        for m in range(2):
            if not polys[m]:continue
            q=mesh('掉漆' if m else '镀层星点',points[m],polys[m],MASK if m else '亮镍  /  抱箍',face)
            if not m:
                r=1.051 if j!=1 else 1.041
                if j>=2:r=.149
                silver.response(q,[(1110,.006),(1113,r*1.54),(1116,r*1.291),(1121,.651*r),(1125,.923*r),(1127,r*1.386 if j<2 else 2.717)])
def install(lens,p,i):
    n='%02d'%(i+1)
    body=group('卷扬塔  /  '+n,p=p,sz=.128)
    pole=group('杆轴  /  '+n,p=body,sz=.079)
    spin=group('八角面  /  '+n,p=pole,sz=.051)
    foot,bar=shaft(spin,i,i<3)
    if i<5:distress(spin,i)
    if i:
        for k,m in enumerate(('斜杆  /  后排','斜杆  /  后排','斜杆  /  镍边')):
            slot=bar.material_slots[k];slot.link='OBJECT';slot.material=material(m)
    edge=rod('从杆脚到肩口的抛光边',(.148,-.148,.161),(.138,-.138,5.207),.0021,'亮镍  /  抱箍',6,spin)
    edgeA=rod('长侧棱',(.0,-.209,.171),(.0,-.196,5.229),.00181,'亮镍  /  抱箍',5,spin)
    slopes=[];lights=[];base=[]
    for f in range(1109,1129):
        a,b,phi=path(lens,i,f)
        angle=math.degrees(math.atan2(a.z-b.z,b.x-a.x))
        length=(b-a).length
        radius=1. if not i else (.942-.027*min(i,10))
        mount(pole,a,b,unit(angle+90.),f,(radius,radius,length/5.235))
        rotate(spin,(f,(0.,0.,phi)))
        # Bright line climbs the shafts in order and recedes into the tube.
        passing=smooth(1111.3+.37*i,1117.11+.43*i,f)
        stripe=math.exp(-((i-.631*(f-1117.))*.614)**2)
        energy=.007+(.004+.207*passing+.059*stripe)*math.exp(-.193*i)
        band=math.exp(-((i-.97*(f-1110.)-4.)/2.07)**2)
        slopes.append((f,.012+.616*band+(.019+.491*passing)*math.exp(-i*.194)+.786*stripe))
        energy+=.081*band+.141*math.exp(-((i-.669*(f-1112.))/1.813)**2)
        if i:energy*=(1.49-.163*smooth(1.,5.,i))*(1.+.296*smooth(1119.,1126.,f))
        if not i:energy*=(1.281+.457*smooth(1118.,1127.,f))*(.373+.627*smooth(1110.,1113.,f))
        lights.append((f,energy));base.append((f,.006+passing*.217+.143*smooth(1122.,1127.,f)))
    silver.response(edge,slopes);silver.response(edgeA,[(f,.174*h)for f,h in slopes])
    silver.response(foot,base);silver.response(bar,lights)
    return body,pole
