"""33 · Contact, iris, release and the anti-phase bank of the lamp coil."""
from street_forge import *
from curl_layout import tip,TOP
from tower_cells import Nodes
import street_silver as silver
import street_glass
# Source-frame offsets at the crown. The mechanical followers are not synchronized.
DELAY=(.375,.364,.361,.309)
def drive(j,i,t,f,cue):
    u=f-cue+(.077,-.216,-.177,-.133)[j]
    # The pilot spark leads the hot column by about one image. The arc broadens
    # inside the glass, without scaling the entire fixture or blurring a plate.
    iris=val([(-2.,-.2),(-.79,-.091),(-.46,.039),(-.24,.089),(.12,.189),
              (.77,.332),(1.39,.549),(2.064,.793),(3.381,1.137)],u)
    ion=val([(-1.5,.021),(-1.,.127),(-.51,1.96),(.0,3.66),
             (.7,5.831),(1.64,9.714),(3.2,16.12),(5.,17.1)],u)
    base=1.
    if j==0:
        heat=val([(-1.31,.094),(-.61,.91),(.29,1.),(1.11,.872),(1.81,.392),(3.,.311),(6.,.273),(11.,.089)],u)
        base=val([(0.,.696),(2.,.787),(3.,.651),(4.,.029),(5.,.009),(6.,.006)],i)
    if j==1:
        heat=val([(1121.,1.),(1122.7,.83),(1123.97,.651),(1124.93,.063),(1125.848,.0051),(1127.,.0047)],f-.044*i)
        base=val([(0.,1.131),(1.,1.413),(3.,1.283),(4.,.653),(5.,.016),(6.,.008)],i)
    if j==2:
        heat=val([(1122.,1.),(1123.51,.753),(1124.71,.384),(1125.29,.214),(1126.,.109),(1127.,.021)],f-.146*i)
        base=val([(0.,1.544),(1.,1.282),(2.,1.117),(4.,.913),(5.,.833),(7.,.719)],i)
    if j==3:
        heat=val([(1123.,1.),(1125.,.923),(1126.,.826),(1127.,.464)],f-.179*i)
        base=val([(0.,.561),(1.,.576),(3.,.562),(4.,.431)],i)
    z=base*heat
    if j==0 and i<=4:z*=1.216
    if j==3:z*=.904
    aperture=min(iris,.149+1.211*math.sqrt(z))
    if j==1 and i<4:aperture=min(1.22,aperture*(1.+.207*smooth(1.,2.6,u)))
    if j==2:aperture*=1.-.133*smooth(2.1,4.7,i)*(1.-smooth(1119.,1122.,f))
    # The leading fixtures turn away, leaving a broad and quiet afterimage.
    off=smooth(1124.,1127.,f)
    if j==2:aperture=mix(aperture,1.171-.093*t,.786*off)
    if j==1:aperture=mix(aperture,.961,.731*off)
    if j==3:aperture=mix(aperture,.891,.443*off)
    # Reflected light travels across the bowl shortly after contact.
    shoulder=smooth(.37,1.32,u)*(1.-smooth(1.52,3.02,u))
    aperture+=shoulder*(.028,.188,.039,.17)[j]
    if j==2:aperture+=.16*smooth(2.,3.31,u)*smooth(1124.81,1127.,f)
    intensity=ion*z*(.981+.061*math.sin(11.31*i-.64*j))
    if j==2:
        intensity*=1.-.413*off
        intensity*=1.-.546*(1.-smooth(.75,3.4,i))*smooth(1123.,1125.,f)
    if j==3:intensity*=.917+.238*smooth(1125.,1127.,f)
    intensity*=1.-.192*math.exp(-((f-1124.)/1.47)**2)
    if j==1:intensity*=1.-.467*off
    arc=23.1*math.exp(-((u+.36)/.546)**2)+6.6*math.exp(-((u-.411)/.97)**2)
    arc+=.729*intensity
    arc+=smooth(1123.,1127.,f)*(.241+11.182*math.exp(-((j-2.)/.583)**2))
    skin=(.013+.086*smooth(-1.431,.381,u))*(.174+.291*heat)
    edge=(.011+.183*smooth(-2.6,.9,u))*(.437+.609*heat)*(1.-.279*smooth(1118.,1127.,f))
    return aperture,intensity,arc,skin,edge
def filament(a,cues):
    m=emit('启弧触点  /  '+a.name,.037,.019,.286,.137)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    power(m,*cues)
    for e in [-1,1]:
        pin=cyl('双极触点',(.127+e*.014,-.014,-.145),.0093,.0041,m,14,a.shade,b=.0017)
        pin.scale=(1.,1.31,1.)
def glint(bracket,shine):
    # A narrow rolled edge under the die-cast housing catches the grazing window.
    edge=rod('壳缘反光',(-.249,.073,-.043),(-.035,.171,-.031),.0105,'亮镍  /  抱箍',9,bracket.shade)
    silver.response(edge,shine)
    silver.accent(bracket.shade,'Rib','亮镍  /  抱箍',[(f,h*.246) for f,h in shine])
def graze():
    # The elbow catches the travelling window. The horizontal neck is darker.
    mat0=material('长臂  /  侧反光');b=bsdf(mat0)
    a=Nodes(mat0.node_tree);N=a.add;L=a.link;op=a.op
    coords=N('ShaderNodeTexCoord','侧窗入光',-1516,-1807)
    u=N('ShaderNodeSeparateXYZ','侧窗标尺',-1283,-1791)
    L(coords.outputs['Window'],u.inputs[0])
    slope=op('MULTIPLY',u.outputs['Y'],.0927,'入射角',-1067,-1804)
    axis=op('SUBTRACT',u.outputs['X'],slope,'纵深',-847,-1784)
    roll=a.scalar('反光位移',[(1110,.263),(1114,.231),(1118,.216),(1124,.204),(1127,.211)],-824,-1646)
    dist=op('SUBTRACT',axis,roll,'横截面',-601,-1817)
    slit=N('ShaderNodeMapRange','柔光带',-387,-1646);slit.interpolation_type='SMOOTHSTEP'
    for j,y in enumerate([dist,-.083,.047,.236,1.411]):L(y,slit.inputs[j])
    n=next(i for i in mat0.node_tree.nodes if i.label=='聚光边界')
    n.inputs[1].default_value=.246;n.inputs[3].default_value=.437
    z=b.inputs['Emission Color'].links[0].from_socket
    L(op('MULTIPLY',z,slit.outputs[0],'弯管入光',16,-1213),b.inputs['Emission Color'])
    b.inputs['Specular IOR Level'].default_value=.028
    b.inputs['Metallic'].default_value=.049
    b.inputs['Roughness'].default_value=.516
def after(lens,p):
    # Receding fixtures are distinct objects further round the same coil.
    # They only pick up the return from the forward emission.
    section('15    ·    逆程  /  未通电的晶碗')
    for j in (2,3):
        row=group(('上环' if j==2 else '下环')+'  /  余光',p=p)
        for i in range(6 if j==2 else 4):
            t=i/(TOP[j][1]-1.)
            tag=('E' if j==2 else 'F')+'-%02d'%(1+i)
            o=Bracket(tag,row,r=.019,detail=False,squeeze=.861)
            iris=[];shell=[];rail=[];flux=[]
            for f in range(1109,1129):
                z=smooth(1119.,1127.,f)
                x,y=tip(j,t,f);x-=31.+37.*z+8.*t;y+=(21.+21.*z if j==2 else 23.+51.*z)
                d=3.437+.267*i
                a=lens.ray(f,718.-166.*t-8.*(f-1117.),98.+(j-2)*136.+291.*t,d+1.727)
                b=lens.ray(f,x,y,d)
                c=a+unit(-104.-6.*t)*(.431*(a-b).length)
                q=basis_x(184.4+4.1*z-7.*t,-43.-8.*t,-14.)
                v=(77.-6.*t)/lens.px(f,d)/.421
                m=smooth(1115.,1120.,f)
                o.pose(f,a,c,b,q,v*(.666+.334*m),.439*(a-b).length,.364+.621*m)
                h=val([(1110,.0001),(1117,.0006),(1119,.013),(1121,.051),(1124,.093),(1127,.079)],f-.237*i-(j-2)*1.53)
                shell.append((f,h*.84));rail.append((f,h*1.31));flux.append((f,h*2.689));iris.append((f,1.142))
            silver.illuminate(o,shell,rail);silver.accent(o.shade,'Retaining lip','亮镍  /  抱箍',shell)
            street_glass.light(o,iris,flanged=True);o.lamp(flux)
