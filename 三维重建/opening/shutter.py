"""Opening shutter. One rotating sector, two blade geometries and
adjustable winding, rack and electronic persistence in the film gate.
Rows are scored in aperture coordinates before registration and drift.
"""
from math import sin,cos,pi,ceil,floor
import numpy as np,cv2
from impression import noise
from die_timing import ease

# at, travel, tail, head, baseline, separation, head roll, jaw spread,
# angle, forward arc, peak, duration of attack and fall.
strips=[
 (9.49,  1,694.,1306.,346., 34.,-19., .32, .014, .25,1., 2.04,2.09),
 (13.38,-1,1321.,758.,473., 48., 16., .74,-.013, .16,1., 1.91,1.74),
 (17.86, 1,700.,1268.,590., 39., 13., .46,-.006, .11,1., 1.62,1.92),
 (19.22, 1,891.,1143.,573., 83., 6., .94, .042,1.,.88, 1.,1.11),
 (77.93,-1,1249.,909.,633., 39.,-11., .93, .004, .14,.81,1.77,2.29),
 (80.62, 1,711.,1327.,472.,45., 23., .49,-.016, .08,1.,2.23,2.09),
 (82.13,-1,1211.,737.,348.,36.,-10., .91, .018, .32,.74,1.37,1.67)
]
def ease_photo(x):
    k=x.clip(.0,1.)
    return k*k*(3.-2.*k)
def lay(dst,f,S,ev,e,strip):
    at,d,b,x,y,h,roll,taper,slope,fan,peak,pre,post=strip
    k=f-at
    u=ease(-pre,-.31,k)*ease(post,.31,k)
    if u<.0001:return
    # The first and last edges have different path lengths and inertia.
    length=abs(b-x)
    b+=d*length*(.67*ease(.02,post,k)-.107*ease(-.13,-pre,k))
    x-=d*length*(.71*ease(.16,-pre,k)-.02*ease(-.12,post,k))
    y+=k*roll*.39
    r=max(2.,h*(.13+.87*u))
    L=max(0,floor((min(x,b)-87.)*S));R=min(dst.shape[1],ceil((max(x,b)+87.)*S))
    T=max(0,floor((y-h*1.87)*S));B=min(dst.shape[0],ceil((y+h*1.87)*S))
    w=R-L;a=B-T
    rng=np.random.default_rng(21197+e*977+int(f*10.))
    def rumble(v,u):return noise(rng,(a,w),(S*v,S*u))
    grain=rumble(.61,1.11)
    gate=rumble(1.11,109.)*.77
    serration=rumble(6.,1.31)*.579
    Y,X=np.ogrid[T:B,L:R]
    v=Y.astype('f')/S-y
    z=d*(X.astype('f')/S-b)
    span=max(7.,abs(x-b))
    t=np.clip(z/span,0.,1.)
    # Slit height describes an iris at an oblique angle, two separated
    # rails and the curved radius of an optical wiper.
    dt=t*(1.-t)
    y0=v+grain*.59+serration-slope*z-.087*roll*np.sin(3.14159*t)
    curve=t*t*(.72+.28*t)
    hi=.56*r*(.97-taper*(1.-t))+.37*fan*curve*r
    lo=.44*r*(.93-.72*taper*(1.-t))+.89*r*fan*curve
    y0-=fan*r*(.48*curve-.91*dt)
    vis=ease_photo((hi+y0)*.49)*ease_photo((lo-y0)*.53)
    # Paper chatter has a stationary edge and a travelling roll-off.
    angle=.11+.45*taper
    left=z+gate*2.13+(.33*roll/r)*y0
    round_end=r*(.39+.69*fan)
    right=span-z+gate*1.37-(y0/r)**2*round_end*.66+y0*angle*(1.-fan)
    left+=np.minimum(.0,(v/r-.31))*np.minimum(span*.43,32.)
    tail=ease_photo((left+11.)/21.3)
    nose=ease_photo((right+2.1)/3.47)
    phase=y0/(lo+hi)
    flash=np.exp(-((phase+.28)*6.3)**2)
    dens=(.96+gate*.067+grain*.043+.067*flash)
    if e in (0,4,5):
        dens-=(.173+.071*rumble(.61,9.))*np.exp(-((phase+.094)*7.31)**2)
        dens+=.091*np.sin(t*11.+f*.117)*ease_photo((phase+.072)*7.)
    else:
        dens-=.26*ease_photo((phase-.061)*8.)*t+.098*np.cos(3.7*z)*np.clip(phase+.21,.0,1.)
    exp=vis*tail*nose*dens
    # Secondary exposure of the sweep at the edge of the blade.
    tooth=(z+gate*4.9)/span
    sub=np.exp(-((phase-.411+.096*t)*7.)**2)
    sub+=np.exp(-((phase+.613-.097*t)*26.)**2)
    sub*=ease_photo((tooth+.071)*13.3)*ease_photo((1.093-tooth)*23.1)
    sub*=.21+.14*rumble(1.47,89.)
    exp=np.maximum(exp,sub)
    row=dst[T:B,L:R]
    # Shutter is optically added so dark scan lines cannot erase print.
    exp*=ev*peak*u**.73
    np.maximum(row,exp,out=row)
def cut(dst,c,f,S):
    state=c.get('scan',{})
    t=f-state.get('time_offset',.0);ev=state.get('amount',1.)
    if ev<=.00001:return
    for e,s in enumerate(strips):lay(dst,t,S,ev,e,s)
