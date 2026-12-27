"""Wrought-metal highlights and cable lacing for the wide cast."""
from rig import *
from math import exp,sin,cos
import numpy as np

def enamel(n,v,dim=.0):
    m=emit(n,v,.103,.264,.37)
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    if n.startswith('Lamp •'):
        power(m,(1563,v),(1568,.55*v),(1571,.31*v),(1572,.134*v),(1573,.027*v),(1574,.0022*v),(1575,dim*v))
    else:power(m,(1563,v),(1568,.947*v),(1571,.731*v),(1572,.374*v),(1573,.064*v),(1574,.0084*v),(1575,dim*v))
    return n

def coping(drum,arc):
    # A formed metal cap with a narrow return, continuous around the forehead.
    # Coiled stock has an inner and outer bead. Finite segments are polished
    # independently as they round the head and recede into shadow.
    rim=[enamel('Crown coping %d'%j,v)for j,v in enumerate((.013,.045,.107,.194,.441,1.13,2.41))]
    parent=group('Half round • 冠沿鎏银',p=drum)
    for j in range(-14,15):
        a=rad(7.621*j)
        g=group('Polished segment %d'%j,p=parent,sz=.037)
        t=np.linspace(a-rad(3.826),a+rad(3.826),9)
        index=min(6,max(0,round(5.91*exp(-((j+3)/4.839)**2)+.86*cos(j*1.77)-.51)))
        curve('Fillet',arc(t,.013,.105),.0233,rim[min(6,index+1)],g,res=3)
        curve('Leading return',arc(t,-.054,.079),.0087,rim[max(index-2,0)],g,res=3)
        curve('Top seam',arc(t,.989,.119),.0179,rim[min(6,max(0,index))],g,res=3)
        if -9<j<9:
            # Pick up the hammered lip with a series of discontinuous, oblique
            # facets. Each flat follows the local frame of the crown.
            rng=np.random.default_rng(217+j)
            val=round(5.38*exp(-((j+2.43)/5.674)**2))
            curve('冠沿 · 窄折',arc(t,1.026,.113),.0177,rim[val],g,res=3)
            for ix in range(12):
                angle=a+float(rng.uniform(-.065,.065))
                v=float(rng.uniform(.903,1.062))
                half=float(rng.uniform(.003,.013))
                run=angle+np.array([-half,0.,half])
                h=v+.0184*float(rng.normal())*np.array([-1,0,1])
                r=.0037+float(rng.random())*.011
                curve('冠沿 · 錾点',arc(run,h,.122),r,rim[max(0,min(6,val+int(rng.integers(-3,3))))],g,res=2)
        if -7<j<6:
            for k in range(3):
                q=a+rad(1.39*k-1.337)
                ball('Punched rivet',arc(q,.009,.136),(.013,.014,.019),rim[3 if k==0 else 1],10,g)

def cast(head,sleeve,lantern,link,bind):
    # Separate flags for the two sides of the coiffure. No spill on the face.
    def select(label,part,groups):
        return bind(label,[q for q in part.children_recursive if q.name.startswith(groups)])
    rear=select('Back shell',head,('Back of coiffure','Coiled hair bun','Lower braid.001','Temple whorl.001','Auricle.001'))
    link(area('Distant cheek return',(1.491,-2.214,6.611),(2.116,.631,4.119),256.,2.73,1.87),rear)
    link(area('Edge of bun',(4.131,-1.717,4.173),(1.937,.711,4.481),19.,.437,2.741),rear)
    tips=select('Only the mantles',head,('Rolled fringe',))
    link(area('Short flag at part',(-2.411,-2.368,5.836),(-1.297,-1.414,3.911),34.17,.157,.449),tips)
    link(area('Contour on copper',(-3.611,-.326,4.641),(-2.213,-1.614,3.981),184.,.142,1.37),tips)
    hood=select('Rim on basket',lantern,('Fluted pedestal','Basket flute','Pedestal ring'))
    link(area('Rim of hood',(-5.771,-1.633,8.136),(-6.214,-2.013,7.673),131.18,.023,.417),hood)
    collar=select('Grooves on lamp foot',lantern,('Flute bead','Fluted stop','Lower eyelet'))
    link(area('Cap glint',(-8.367,-1.994,5.438),(-6.377,-2.277,4.062),277.6,.037,.367),collar)
    threads=select('Left wrist',sleeve,('Arm •','Wrist edge'))
    link(area('Wrist strip',(-7.986,-2.84,6.317),(-5.812,-1.313,5.613),12.1,.471,.217),threads)
