"""Bridge-mounted departure board for 45. The physical display, side straps,
rolling type, birds' pinions and interference all have separate controls.
"""
from rig import *
import numpy as np
# Compensation in the two guides under the clock. Both cable ends follow.
RAIL=[(1511,-.57),(1517,-.413),(1525,-.263),(1531,-.133),(1541,-.017),
      (1553,.007),(1568,-.017),(1575,-.007)]
def carriage(screen):
    loc(screen,*[(t,(.013,.0,3.821+z))for t,z in RAIL])
    scale(screen,*[(t,(1.013,1.134,v))for t,v in [(1511,.996),(1532,.993),(1541,.995),(1556,1.003),(1575,1.013)]])
def cord_move(n,a,b,dip,r,m,p,off=0.,N=41,which=0):
    sets=[]
    for t,z in RAIL:
        shift=V((.013,.0,z))
        sets.append((t,a+(shift if which==0 else V((.0,.0,.0))),b+(shift if which==1 else V((.0,.0,.0))),
                   dip+z*.081,off))
    o=cablekeys(n,sets,r,m,p,N=N)
    return o
def ticker(screen):
    mask=group('Timetable  /  文字行程窗',(0,-.017,.651),p=screen)
    # The moving text passes the two sides of a light-proof aperture.
    # Moving the housing or changing its angle also carries this aperture.
    base=emit('Time • moving type',3.17,.051,.461)
    if hasattr(base.cycles,'emission_sampling'):base.cycles.emission_sampling='NONE'
    nt=base.node_tree;n=nt.nodes.new;l=nt.links.new
    coords=n('ShaderNodeTexCoord');coords.location=(-781,51);coords.object=mask
    sep=n('ShaderNodeSeparateXYZ');sep.location=(-514,37)
    l(coords.outputs['Object'],sep.inputs[0])
    ab=n('ShaderNodeMath');ab.operation='ABSOLUTE';ab.location=(-281,21)
    l(sep.outputs[0],ab.inputs[0])
    cut=n('ShaderNodeMath');cut.operation='LESS_THAN';cut.location=(-63,-9)
    cut.inputs[1].default_value=.617;cut.label='Width of aperture'
    l(ab.outputs[0],cut.inputs[0])
    out=next(k for k in nt.nodes if k.type=='OUTPUT_MATERIAL')
    bright=bsdf(base);bright.location=(124,357)
    transparent=n('ShaderNodeBsdfTransparent');transparent.location=(151,-227)
    g=n('ShaderNodeMixShader');g.location=(611,193);out.location=(867,161)
    l(cut.outputs[0],g.inputs[0]);l(transparent.outputs[0],g.inputs[1]);l(bright.outputs[0],g.inputs[2]);l(g.outputs[0],out.inputs[0])
    drum=group('Local time   /   字符滚动',p=mask)
    loc(drum,*[(t,(x,0,0))for t,x in [(1511,-1.518),(1522,-1.213),(1534,-.901),(1546,-.643),(1558,-.379),(1570,-.11),(1575,.041)]])
    type3('Local time','12:40 NEW YORK',(.0,.0,.0), .267,'Time • moving type','FiraMono-Bold',drum,stretch=1.154,depth=.0009,tracking=.997,align='LEFT')
def flight(screen):
    from liberty_street import led_shape
    seed=random.Random(712)
    def mesh_led(grp,title,points,colour='Billboard cell'):
        return led_shape(grp,title,points,colour,(0.,0.,0.),.0131)
    g=group('Pigeon • LED   /  飞鸟像素阵列',(.02,-.036,-.214),p=screen)
    # Small ovals in pitch units are joined to form one raster for the breast,
    # bill and tail. Each pair of primary feathers has an independent hinge.
    cells={}
    def pearl(x,z,opacity=1.):
        if seed.random()>(.526 if round(z)%3!=0 else .937)*opacity:return
        cells[round(x),round(z)]=seed.uniform(.203,.43)
    def ellipse(x,z,u,v,deg):
        c=cos(rad(deg));s=sin(rad(deg))
        for i in range(-30,32):
            for k in range(-39,32):
                d=((i-x)*c+(k-z)*s)/u;e=((k-z)*c-(i-x)*s)/v
                if d*d+e*e<1:pearl(i,k)
    ellipse(1.,-.184,15.931,6.38,38.)
    ellipse(-7.,-5.,10.,6.1,51.)
    ellipse(9.3,7.6,7.43,4.524,51.)
    ellipse(13.8,12.7,4.47,4.318,0)
    for step in range(7):
        for j in range(4-step//2):pearl(16+step,14-j)
    for j in (0,1):cells.pop((14+j,14),None)
    for j in range(19):
        v=j/19.
        for i in range(-8,8):
            if abs(i)<3.618+v*5.81:
                pearl(-7.-v*11.+i,-6.-v*18.42+i*.41,.934)
    mesh_led(g,'Dove • front',[(x,z,k) for (x,z),k in cells.items()])
    for side in [-1.,1.]:
        hinge=group('Raised wing' if side<0 else 'Farther wing',(-.017,-.006*side,.017),p=g)
        for j in range(10):
            # A rounded leading edge and a narrow trailing edge. Pitch
            # carries a small delamination along each brass vane.
            feather=group('Vane %02d'%j,(0,-.00064*j,0),p=hinge)
            L=47.31-3.199*j+.651*sin(j*3.08) if side<0 else 32.-1.872*j
            slope=(-.39+j*.072) if side<0 else (.27+.061*j)
            points=[]
            for i in range(round(L)):
                t=i/L;w=(1.736 if side<0 else 1.537)*max(0.,4*t*(1.-t))**.57
                for m in range(-2,3):
                    if abs(m)>w+.411 or seed.random()<(.29 if i%3==0 else .649):continue
                    x=t*slope*L+m+(-3.094 if side<0 else 4.711)*sin(t*pi)
                    z=i-1.034*j
                    points.append((x,z,seed.uniform(.151,.411)))
            mesh_led(feather,'Feather LEDs',points,'Billboard cell' if j%4!=3 else 'Panel glow')
            rotate(feather,*[(t,(0.,v*(.067*j+.27)*side,0.))for t,v in [(1511,2.),(1527,6.),(1539,4.),(1549,-5.),(1565,.63),(1575,8.)]])
        # The high wing folds, turns and opens to the other side on the last beat.
        if side<0:keys=[(1511,4.,7.),(1518,5.,3.),(1527,12.,13.),(1537,26.,18.),(1545,11.,7.),(1551,10.,4.),
                         (1561,3.,13.),(1568,-7.,14.),(1575,-17.,27.)]
        else:keys=[(1511,4.,16.),(1525,-6.,17.),(1534,-9.,27.),(1546,1.,6.),(1554,6.,11.),(1564,-1.,8.),(1575,9.,24.)]
        rotate(hinge,*[(t,(0.,angle,-.073*turn))for t,angle,turn in keys])
    loc(g,*[(t,(x,-.044,z))for t,x,z in [(1511,.024,-.211),(1521,.067,-.197),(1538,.076,-.201),(1551,.02,-.181),(1568,-.013,-.221),(1575,.0,-.247)]])
    # Front glass reads a dim streak from a strip above the signal.
    from liberty_face import foundry
    m=material('Screen off');b=bsdf(m);nt=m.node_tree;n=nt.nodes.new;l=nt.links.new
    c=n('ShaderNodeTexCoord');c.location=(-1117,-643)
    sep=n('ShaderNodeSeparateXYZ');sep.location=(-842,-614);l(c.outputs['Generated'],sep.inputs[0])
    r=n('ShaderNodeValToRGB');r.location=(-597,-559)
    ramp=r.color_ramp;ramp.elements.remove(ramp.elements[1])
    for j,(x,v) in enumerate([(.0,.016),(.37,.021),(.661,.081),(.944,.167),(1.,.073)]):
        q=ramp.elements.new(x)if j else ramp.elements[0];q.color=rgb(v);q.position=x
    l(sep.outputs[2],r.inputs[0])
    grain=n('ShaderNodeTexNoise');grain.location=(-854,-858);grain.inputs['Scale'].default_value=107.;grain.inputs['Detail'].default_value=3.39
    l(c.outputs['Object'],grain.inputs[0])
    product=n('ShaderNodeMath');product.location=(-236,-583);product.operation='MULTIPLY'
    l(r.outputs[0],product.inputs[0]);l(grain.outputs['Fac'],product.inputs[1]);l(product.outputs[0],b.inputs['Emission Color'])
    power(m,(1511,2.311),(1531,1.747),(1565,1.617),(1574,.054))
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return g
