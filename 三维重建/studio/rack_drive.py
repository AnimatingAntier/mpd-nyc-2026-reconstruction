"""The continuous retreat through shots 46–48. Early bearing track and camera controls.
Each file shares the same extended take, with its own start, end and display frame.
Frame numbers in the source are the original editorial numbers, not local Blender frames.
"""
from rig import *
from scribe import pen,pin
import finale

# Measurements in the unletterboxed 1920-wide design gate. Columns are the
# west middle lip and the displacement to the next lip, not matte vertices.
#       F,   W x, y,   dx,  dy,   E x,  y,   stagger, roll W
TRAVEL=[
 (1574, 77,235,148,612, 1930,367, 116, 7.2),
 (1575,239,264,110,534, 1713,384, 101, 6.9),
 (1576,388,289, 88,451, 1567,399,  83, 6.6),
 (1577,484,297, 74,383, 1446,412,  70, 6.0),
 (1578,576,287, 62,342, 1350,410,  59, 5.5),
 (1579,644,278, 55,310, 1282,406,  53, 5.1),
 (1580,696,271, 48,284, 1228,404,  48, 4.6),
 (1581,741,266, 43,262, 1184,403,  43, 4.1),
 (1582,775,261, 38,242, 1146,401,  36, 3.6),
 (1583,804,257, 34,225, 1112,399,  32, 3.1),
 (1584,827,254, 30,211, 1086,394,  29, 2.6),
 (1585,846,251, 27,197, 1064,386,  26, 2.1),
 (1586,863,248, 23,185, 1042,377,  23, 1.7),
 (1587,877,245, 20,174, 1025,367,  21, 1.2),
 (1588,888,242, 17,164, 1009,357,  18,  .7),
 (1590,904,237, 12,147,  981,334,  14, -.3),
 (1592,915,230,  6,134,  958,310,   8,-1.7),
 (1594,922,222,  1,125,  941,289,   1,-2.6),
 (1596,927,210,  0,117,  936,282,   0,-3.0)]
def spline(data,x):
    """Shape preserving non-uniform cubic. Never stops at an internal cue
    unless an axis reverses, and never overshoots a change of direction."""
    i=0
    while i<len(data)-2 and data[i+1][0]<x:i+=1
    a,b=data[i:i+2];h=b[0]-a[0]
    u=bound((x-a[0])/h)
    def one(j):
        def delta(k):return (data[k+1][j]-data[k][j])/(data[k+1][0]-data[k][0])
        def deriv(k):
            if k==0 or k==len(data)-1:return delta(i)
            l,r=delta(k-1),delta(k)
            if l*r<=0:return 0.
            h0=data[k][0]-data[k-1][0];h1=data[k+1][0]-data[k][0]
            return 3*(h0+h1)/((2*h1+h0)/l+(h1+2*h0)/r)
        return mix(a[j],b[j],u*u*(3.-2.*u))+h*u*(1.-u)*((1.-u)*deriv(i)-u*deriv(i+1))
    return tuple(one(j) for j in range(1,len(a)))
def mech(n):return bpy.data.objects[n]
def part(i,side):
    if i<0:return mech('Head return %02d    /    '%(-i)+side)
    if i<2:return mech('Split head    /    '+'NS'[i]+side)
    return mech('Transfer %02d  |  '%(i-1)+side)
def pipe(i,side):
    if i<0:return part(i,side)
    if i<2:return mech('Main shaft    /    '+'NS'[i]+side)
    return mech('Valve %02d    /    '%(i-1)+side)
def smooth_keys(o):
    """Set C1 tangent handles explicitly, incl. the shutter samples adjacent
    to the cut. The editor still exposes the full position/rotation curves."""
    a=o.animation_data.action
    for layer in a.layers:
        for strip in layer.strips:
            for slot in a.slots:
                bag=strip.channelbag(slot)
                if not bag:continue
                for fc in bag.fcurves:
                    points=fc.keyframe_points
                    co=[tuple(q.co) for q in points]
                    for i,p in enumerate(points):
                        t,y=co[i];u,z=co[max(i-1,0)];v,w=co[min(i+1,len(co)-1)]
                        k=(w-z)/max(1.e-6,v-u)
                        dl=(t-u if i else v-t)/3.;dr=(v-t if i+1<len(co) else t-u)/3.
                        p.handle_left_type=p.handle_right_type='FREE'
                        p.handle_left=(t-dl,y-dl*k);p.handle_right=(t+dr,y+dr*k)
                    fc.update()
def keypose(o,keys):
    o.animation_data_clear()
    o.rotation_mode='QUATERNION';prev=None
    for f,p,r,s in keys:
        if prev is not None and prev.dot(r)<0.:r.negate()
        o.location=p;o.rotation_quaternion=r;o.scale=s;prev=r
        for k in ('location','rotation_quaternion','scale'):o.keyframe_insert(data_path=k,frame=local(f))
    smooth_keys(o)

def head(t,i,side,cam,d,travel):
    xw,yt,dx,dy,xe,ye,offset,sw=travel
    sx=-1 if side=='W' else 1
    tail=max(0,i-1)
    dz=mix(.063,1.015,smooth(1577,1594,t))
    depth=d+tail*dz+max(0,1-i)*.137
    # Rows leave the front plane progressively. The denominator gives
    # increasingly tight spacing further along the return track.
    dr=1.+tail*(.019+.031*smooth(1585,1593,t))
    tilt=rad(mix(25.,14.,smooth(1576,1593,t)))
    scale_y=.845+.265*smooth(1576,1583,t)-.112*smooth(1585,1594,t)
    sxlen=.792+.167*smooth(1584,1594,t)
    r=.585*scale_y
    if side=='W':
        tx=xw+dx*max(-4.,min(2.53,(i-1)/dr)) + (i%2)*.37
        ty=yt+(i-1)*dy/dr
        cx=tx+2400*(.034+r*sin(rad(sw)))/depth
        cy=ty+2400*r/depth
        slope=rad(sw+(2.5 if i<1 else -3.75)+.225*min(tail,3))
        skew=.018-.014*smooth(1581,1589,t)
    else:
        cx=xe-(offset if i%2==0 else 0.)+.9*tail
        cy=ye+(i-1)*dy/dr-(20.*smooth(1581,1585,t) if i<1 else 0.)+65.*smooth(1576,1578,t)*(1.-smooth(1585,1593,t))*min(1.,tail)
        slope=rad((2.3 if i<1 else -2.75)+1.65*smooth(1581,1593,t)+3.1*min(1,tail))
        skew=-.026+.016*smooth(1580,1587,t)
    # Local bearing axis crosses the viewing ray close to 90 degrees.
    # A fraction of an oblique end cap remains on the silver side.
    def ray(x,y):return V(((x-960.)/2400.,(433.5-y)/2400.,-1.))
    q=ray(cx,cy)
    X=V((1.,tan(slope),q.x+q.y*tan(slope)+skew)).normalized()
    Y=X.cross(q).normalized()
    Z=X.cross(Y).normalized()
    orient=Matrix((X,Y,Z)).transposed()@Matrix.Rotation(-tilt,3,'X')
    if side=='W':
        # The top strip is the tracking datum. Place the actual metal
        # circumference here, allowing the camera to carry the perspective.
        apex=orient@V((-.037*sxlen,r*cos(tilt),r*sin(tilt)))
        p=ray(tx,ty)*(depth-apex.z)-apex
    else:p=q*depth
    scales=V((sxlen,scale_y,scale_y))
    if i<0:scales.x*=sx
    return cam@p,cam.to_quaternion()@orient.to_quaternion(),scales
def practicals():
    # Broad source for the housing, masked grazing strips for the plungers.
    finale.lighting()
    for name,w in [('01   Counter light',.21),('02   Highlight chase',.38),('03   Travelling bounce',.535),
                   ('04   Rim',.33),('05   Low edge',.34),('06   Central fillet',.4),
                   ('07   Blade reflection',.83),('08   Return teeth',.77)]:
        o=mech(name);a=o.data.animation_data.action
        for layer in a.layers:
            for strip in layer.strips:
                bag=strip.channelbag(a.slots[0])
                if not bag:continue
                for fc in bag.fcurves:
                    if fc.data_path=='energy':
                        for p in fc.keyframe_points:
                            f=G.lo+p.co.x-1
                            p.co.y*=mix(w,1.,smooth(1588,1594,f))
                        fc.update()
    for sx,side in ((-1,'W'),(1,'E')):
        finale.flag('Zinc edge · '+side,3.6,.155,[
            (1574,2.,(sx*4.,3.4,1.73),(sx*3.,-.51,.1),-.5),
            (1578,28. if sx<0 else 11.,(sx*3.7,3.2,2.05),(sx*2.9,0,0),-1.7),
            (1582,46. if sx<0 else 26.,(sx*3.3,3.7,1.84),(sx*2.4,.52,0.),.23),
            (1586,41.,(sx*2.76,4.5,2.07),(sx*2.4,.85,-.1),-.6),
            (1590,23.,(sx*2.9,5.1,1.6),(sx*2.7,1.12,-.18),2.),
            (1594,0.,(sx*3.26,6.8,2.2),(sx*2.5,1.69,-.28),1.2)])
def writing():
    from rack_trace import lights
    lights()
def dive():sequence('46')

def sequence(shot):
    import rack_fold,rack_carriage,rack_detail,rack_exposure
    label,lo,hi,pick={
        '46':('机械阵列',1576,1593,1586),
        '47':('主标题组字',1594,1626,1608),
        '48':('主标题定格',1627,1676,1636)}[shot]
    s=rig(shot+'  •  '+label,lo,hi,96,.0089,63)
    s.cycles.seed=967;s.cycles.adaptive_min_samples=11
    s.cycles.adaptive_threshold=.029
    s['grain']=.413;s['glare']=.50;s['vignette']=.066
    s['lead_exposures']=lo-1576
    s['pullback']='同一段回拉，保留相邻镜头动作。全局 1576–1676。'
    finale.machine()
    cases=rack_fold.animate()
    practicals()
    rack_carriage.mechanism(cases)
    rack_detail.machine_trim()
    import rack_shield
    rack_shield.build(cases)
    finale.typography()
    import rack_caption
    rack_caption.dots()
    for k in ('register','precursor'):prop(mech('00    /    Title'),k,1.,0.,3.)
    board('46    /    Silver gate','press_gate',.5,.5,afterglow=1.,bloom=1.,cove=1.,return_light=1.,specular=1.,diffusion=1.,handoff=1.,scoops=1.,slats=1.,clevis=1.,spill=1.,spindles=1.,grit=1.)
    board('47    /    Time exposure','time_gate',.5,.5,shaft_lips=1.,rod_trails=1.,yoke_sheen=1.,vanes=1.,upper_lamp=1.,
          lower_lamp=1.,echo_gain=1.,echo_decay=1.,echo_span=7.,opening=1.,travel=1.,corners=1.,letter_memory=1.,line_drag=1.,escapement=1.,recoil=1.,fresnel=1.,
          die_open=1.,die_teeth=1.,iris_hold=1.,brass=1.,field_grain=1.,skirt=1.,return_vane=1.,shield=1.)
    writing()
    rack_exposure.build()
    import rack_comb
    rack_comb.build(cases)
    import rack_ferrule
    rack_ferrule.add()
    for t,n in [(1576,'预行程'),(1579,'跳光'),(1582,'跨接'),(1585,'线框'),(1586,'回扫'),(1588,'显影'),(1591,'折角'),(1593,'反射入画'),
           (1594,'卷边过门'),(1598,'横扫'),(1601,'扇扫'),(1605,'底轴回升'),(1608,'余光'),(1611,'斜撑叠影'),(1615,'剪叉合拢'),(1619,'横撑落位'),
           (1622,'上梁回摆'),(1626,'对位'),(1627,'继续后拉'),(1639,'消振'),(1651,'灯架转暗'),(1665,'十字尾光'),(1676,'熄灯')]:
        if lo<=t<=hi:mark(t,n)
    finish(frame=pick)
