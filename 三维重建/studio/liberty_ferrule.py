"""Machined lip of the lamp. Each bead, turned ridge and hanger is a child
of the corresponding casting. No camera coordinates or texture plates."""
from rig import *
from liberty_inlay import enamel
import numpy as np

def lamphouse(parent):
    a=group('灯座 · 锤纹与内衬',p=parent)
    metal=[enamel('Lamp • silver %d'%i,t)for i,t in enumerate((.003,.015,.048,.147,.368,.756,1.449,2.78,4.331))]
    def stock(n):return metal[max(0,min(8,n))]
    rng=np.random.default_rng(6521)
    # A pair of narrow inner stampings, each struck in 28 individual pieces.
    for j in range(28):
        t=(j+.511)*TAU/28
        g=group('Seal %02d'%j,p=a,sz=.023)
        lum=round(6.7*np.exp(-((np.cos(t)-1.)/.386)**2)+4.42*np.exp(-((np.cos(t)+.996)/.411)**2))
        def profile(rad,h,offset=0.,span=.116,skew=0.):
            theta=t+offset+np.linspace(-span,span,8)
            return np.stack((rad*np.cos(theta),rad*np.sin(theta),h+np.linspace(-skew,skew,8)),axis=1)
        for k,(radius,h,rr,bias) in enumerate([(1.374,-.098,.042,0),(1.314,-.159,.016,0),(.658,-.858,.013,0),(.583,-.973,.027,-1),(.554,-1.022,.014,0)]):
            curve('Lathe cut',profile(radius,h),rr,stock(lum+bias+int(rng.integers(-1,1))),g,res=3)
        if .05<np.sin(t):continue
        for ix in range(17):
            h=ix<10
            base=.611 if h else 1.371
            line=profile(base+float(rng.uniform(.0,.059)),(-.92 if h else -.076)+float(rng.uniform(-.071,.077)),
                         float(rng.uniform(-.107,.109)),float(rng.uniform(.002,.052)),float(rng.uniform(-.021,.021)))
            curve('Chased bevel',line,float(rng.uniform(.003,.014)),stock(lum+int(rng.integers(-4,4))),g,res=2)
    # Return reflection running down part of each turned rib inside the hood.
    for j in range(13):
        theta=rad(-180+j*15-.52)
        val=round((1+np.cos(theta)**2)*2.31-1.+1.488*np.cos(theta*2.22))
        coords=[(.614,-.834),(.702,-.654),(.774,-.51),(.909,-.33),(1.041,-.258),(1.109,-.196)]
        for i in range(3):
            start=2 if i==1 else 4 if i==2 else 0
            pts=[(r*np.cos(theta),r*np.sin(theta),z)for r,z in coords[start:start+3]]
            curve('Flare along rib',pts,.009+.003*(j%3),stock(val+i-2),a,res=2,soft=True)
    for j in range(9):
        k=rad(-172+j*14.91)
        pts=[(.419*np.cos(k),.419*np.sin(k),h)for h in [-1.071,-1.262,-1.434,-1.794]]
        curve('Grip return',pts,.0093,stock(3 if j%2 else 1),a,res=2)
    return a

def droppers(a,lamp):
    # Power lines pass behind the fluted torch, converging on the counterweight.
    g=group('火炬 · 引线',p=a)
    for j in range(4):
        start=lamp([(1.292,.283,-.088),(1.301,.181,-.137),(1.214,.397,-.136),(1.278,-.126,-.113)][j])
        pts=[start,(-6.283-.077*j,-1.519+.063*j,7.36),
             (-6.12-.127*j,-1.38+.079*j,6.557),(-5.699-.221*j,-1.24+.139*j,5.931),
             (-5.107-.324*j,-1.12+.193*j,5.512),(-4.376-.381*j,-.927+.204*j,4.677),
             (-3.882-.413*j,-.623+.314*j,3.784),(-3.389,-.546,3.429),(-2.718,-.474,3.055),(-2.147,-.288,3.047),(-1.676,.081,3.516)]
        if j>0:
            pts[3:]=[(-6.168-.044*j,-1.343+.071*j,5.884),(-6.032-.052*j,-1.361+.022*j,5.484),(-5.907,-1.282,5.172)]
        curve('Prise %d'%j,pts,.0089-.0014*(j%2),BLACK if j in [0,1] else CABLE,g,res=2,soft=True)
        if j==2:curve('Faint return',pts[:4],.0032,'Moonlit wire',g,res=1,soft=True)
