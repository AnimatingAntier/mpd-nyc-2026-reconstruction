"""The glazing, formed arch mouldings and pierced reinforcement of the
wide Liberty crown. All units in statue space, with separate materials on
the seat, rolled flashing, cut edges and each of the twenty-five panes."""
import numpy as np
from rig import *
from liberty_inlay import enamel

def peened(m,j):
    # Avoid an even diffuser: a very lightly hammered surface grazes the
    # beam at its entrance to the arch. Coordinates follow the local glass.
    t=m.node_tree;make=t.nodes.new;wire=t.links.new
    b=bsdf(m);target=b.inputs['Emission Color'];orig=target.links[0].from_socket
    def node(typ,x,y):
        q=make('ShaderNode'+typ);q.location=(x,y);return q
    tc=node('TexCoord',-1210,-788)
    n=node('TexNoise',-973,-796)
    n.noise_dimensions='4D'
    n.inputs['W'].default_value=2.31+j*.473
    n.inputs['Scale'].default_value=21.376
    n.inputs['Detail'].default_value=4.88
    n.inputs['Roughness'].default_value=.676
    wire(tc.outputs['Object'],n.inputs['Vector'])
    a=node('MapRange',-726,-787)
    a.inputs[1].default_value=.211
    a.inputs[2].default_value=.746
    a.inputs[3].default_value=.677
    a.inputs[4].default_value=1.297
    wire(n.outputs['Fac'],a.inputs[0])
    mod=node('MixRGB',-18,-341);mod.blend_type='MULTIPLY'
    mod.inputs['Fac'].default_value=1.
    wire(orig,mod.inputs[1]);wire(a.outputs[0],mod.inputs[2]);wire(mod.outputs[0],target)
    bump=node('Bump',-347,-786);bump.inputs['Strength'].default_value=.347
    bump.inputs['Distance'].default_value=.0121
    wire(n.outputs['Fac'],bump.inputs['Height']);wire(bump.outputs[0],b.inputs['Normal'])
    b.location=(218,39)

def enamelled():
    return [enamel('Diadem • curved metal %02d'%j,v)for j,v in enumerate(
        (.001,.013,.027,.047,.083,.163,.286,.527,.841,1.361,2.133,3.732))]
def mount(home,arc,j,x,z,pitch,metals):
    if not -7<=j<=10:return
    # Secondary glass rebate: the far side of the lip is in the direct
    # beam. Only short sections of the bevel return light to the camera.
    columns=group('拱窗压条 %02d'%(13+j),p=home,sz=.046)
    level=round(5.67*exp(-((j+2.1)/2.478)**2)+5.03*exp(-((j-3.742)/3.257)**2))
    def stock(v):return metals[min(11,max(0,v))]
    a=arc(x,z,.067)
    curve('铸铜窗肩',a,.0116,stock(level-1),columns,res=3)
    b=arc(x,z,.071)
    curve('拱券 · 返边',b[17:-16],.0097,stock(level-1),columns,res=2)
    t=np.linspace(.042,.972,27)
    alpha=np.full_like(t,j*pitch-.492*pitch)
    d=arc(alpha,t,.048)
    curve('窄窗肋',d,.0286,stock(level-2),columns,res=3)
    if j>7:return
    g=np.random.default_rng(6872+j)
    for q in range(4):
        i=round(4+q*5.26);k=.004*float(g.random())
        curve('折光 · %02d'%q,arc(x[i:i+5]+k,z[i:i+5],.078),.0062+.0044*float(g.random()),stock(level+int(g.integers(-2,3))),columns,res=2)
    if -6<j<7:
        for k in range(6):
            i=int(g.integers(17,45))
            q=arc(x[i]+.003*float(g.normal()),z[i]+.011*float(g.normal()),.093)
            r=.008+.0108*float(g.random())
            ball('铸点',q,(r,r*.731,r*.889),stock(level+int(g.integers(-2,4))),8,columns)

def edge(parent,v,index):
    # Long tapered relief set just proud of the broad facet.
    rng=np.random.default_rng(412+index)
    value=(.23,.089,.231,.342,.671,1.53,2.669)[index]
    hot=enamel('Oxide • polished edge %d'%index,value)
    cold=enamel('Oxide • ray slip %d'%index,.11*value)
    # The two broad facets of the folded sheet meet at the raised rib.
    def line(i,h):
        return v[2,i]+h*(v[3,i]-v[2,i])
    for j in range(3):
        a=(6 if index<5 else 6 if index==5 else 1)+j-1
        i=a%8;k=(a+1)%8
        for u in range(5):
            t=.027+u*.131+float(rng.random())*.081
            w=.031+float(rng.random())*.125
            l=int(rng.integers(1,6))
            side=.0117*l
            pts=[line(i,y)*(1.-side)+line(k,y)*side for y in [t,t+w*.41,t+w]]
            curve('压痕',pts,.004+float(rng.random())*.0093,hot if l==1 else cold,parent,res=2)
