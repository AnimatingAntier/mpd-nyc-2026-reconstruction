"""37 / Compact street-light casting and its fluted refractor.
The shade, rolled skirt, shoulder clamp, screw, seams and glass can move independently.
"""
from corona import *
import tower_motion as tm
def glimmer(n,points,albedo=.173):
    m=emit(n,0.,albedo,.263,.743);power(m,*points)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return m
def fixture(n,j,p,centre,glass,a):
    angle=(.55,-3.4 if j==0 else -1.82,.4)
    h=group('灯壳 '+n,centre,angle,p,sz=.156)
    key='37 casting'
    if key not in G.mesh:
        mat('灯壳  /  磷化层',.092,.479,.557,.069,48.,grain=.815)
        # x, breadth, rolled crown height, skirt datum
        bends=[(-.361,.074,.046,.011),(-.347,.078,.064,.01),(-.311,.091,.073,.003),(-.13,.138,.079,-.04),
            (-.018,.168,.082,-.058),(.131,.188,.084,-.061),(.205,.187,.078,-.064),
            (.276,.167,.073,-.064),(.322,.141,.062,-.058),(.35,.109,.056,-.054),(.38,.064,.035,-.035),(.384,.007,.003,.003)]
        verts=[];faces=[];N=36
        def power0(x,e):return math.copysign(abs(x)**e,x)
        for l,(x,r,hi,lo) in enumerate(bends):
            for k in range(N):
                a0=2*pi*k/N
                v=sin(a0);q=cos(a0)
                verts.append((x,r*power0(q,.786),.5*(hi+lo)+.5*(hi-lo)*power0(v,.747)))
                if l:
                    f=l*N;u=(k+1)%N
                    faces.append((f-N+k,f-N+u,f+u,f+k))
        faces+=[tuple(range(N-1,-1,-1)),tuple(range(len(verts)-N,len(verts)))]
        G.mesh[key]=meshdata(key,verts,faces,'灯壳  /  磷化层',smooth='sides')
    create('铸件外壳',G.mesh[key],p=h)
    neck=glimmer('颈圈 / '+n,[(a,.107),(a+4,.273),(a+11,.152),(a+22,.259),(1253,.276)])
    edge=glimmer('灯盘边  /  '+n,[(a,.136),(a+3,.538),(a+12,.812),(a+17,1.08),(1253,1.257)])
    seam=glimmer('压紧条  /  '+n,[(a,.019),(a+4,.067),(a+11,.237),(a+21,.084),(1253,.182)])
    rod('接环',(-.512,0,.026),(-.351,0,.027),.039,LUG,22,h,bevel=.002)
    cyl('锁颈',(-.356,0,.027),.061,.014,neck,18,h,(0,90.,0.),.003)
    rod('接缝',(-.351,-.068,.018),(-.178,-.116,.031),.0031,CASE,11,h)
    for m in (-1.,1.):
        curve('压紧条',[(-.349,.074*m,.023),(-.24,.108*m,-.009),(-.032,.161*m,-.041),(.131,.179*m,-.059),(.256,.166*m,-.056),(.346,.102*m,-.033),(.381,.009*m,-.012)],.005,seam,h,soft=True)
        box('锁扣',(.21,m*.181,-.014),(.043,.018,.036),EDGE,.0019,h)
    ring=torus('碗口',(.127,0,-.058),.171,.009,EDGE,40,h,s=6);ring.scale.x=1.193
    # Only the leading part of the beaded lip takes a near-white highlight.
    pts=[(.127+.213*cos(rad(u)),.166*sin(rad(u)),-.059+.006*sin(rad(u)))for u in range(-67,91,4)]
    curve('肋线',pts,.0091,edge,h,soft=True)
    bowl=lathe('菱形棱镜',(.127,0,-.056),[(.001,-.09),(.069,-.087),(.107,-.079),(.127,-.062),(.14,-.04),(.144,-.011),(.144,.004)],glass,48,h)
    bowl.scale.x=1.223
    for k in range(3):
        rib=torus('折射带',(.127,0,-.089-.012*k),.141-.006*k,.0013,'Prism detail',44,h,s=6);rib.scale.x=1.22
    h.scale=(1.016 if j==0 else .992,1.169,1.217 if j==0 else 1.351)
    return h
