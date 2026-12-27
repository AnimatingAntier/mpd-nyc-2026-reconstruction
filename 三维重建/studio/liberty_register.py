"""Instruments for the street. Individual pens follow editable 3-D Empties.
Instrument width, opacity, ink, screen offset, type, endpoint, phase and travel
are independent of the camera. All transition intervals are in source frames.
"""
from math import atan2,pi,sin,cos
import numpy as np
from liberty_plotter import Pen,PAPER,FINE,ROSE,MINT,CHARCOAL
from liberty_cues import LINKS
from liberty_billing import print_type

def leaders(p):
    # The signal lead enters the road sign at a corner. The other leads
    # terminate on physical features of the lamp and the LED display.
    for name,(first,last,*_)in LINKS.items():
        p.go(name)
        if p.opacity<=.002 or first not in p.poses or last not in p.poses:continue
        x,y,r,_=p.pose(first);u,v,t,_=p.pose(last)
        amount=p.d.get('travel',1.)
        if amount<=.001:continue
        arrow=name=='Walking path'
        if arrow:
            x-=r;y+=r;u-=t;v-=t
        if name=='Display • meter':
            u-=t;v-=t
        dx=u-x;dy=v-y;theta=atan2(dy,dx)
        # The drafted tail rings down into a tight straight line.
        m=np.linspace(0.,amount,32)
        wave=4.16*(1.-amount)**.74*np.sin(14.*m+.91*p.f)*np.sin(pi*m/amount)
        a=x+m*dx-sin(theta)*wave;b=y+m*dy+cos(theta)*wave
        p.path(np.stack((a,b),axis=1),PAPER,.94 if arrow else 1.12,.68 if arrow else .814)
        if arrow and p.d.get('arrow'):
            k=p.d.get('arrow_phase',.705)
            if k<=amount:
                xx=x+k*dx;yy=y+k*dy
                wing=13.7*(r/53)**.64
                for sign in (-1.,1.):
                    m=theta+.366*sign
                    p.line(xx,yy,xx-wing*cos(m),yy-wing*sin(m),p.ink,1.27,.907)

def credit(p):
    q=p.rise
    x,y,_,a=p.go('Danae Gosset')
    if a>.001:print_type(p.surface,p.d,x,y,a,p.f,p.s)
    x,y,r,a=p.go('Credit underline')
    dx=p.pose('Joint')[0]-x
    if dx<6. or dx>108.:dx=62.
    lead=x-dx+3.
    p.cross(lead,y,3.14,p.ink,1.,.657,0.)
    p.cross(lead,y,2.25,PAPER,.89,.812,0.)
    k=q(1526,1531)
    if k>.04:
        b=lead+6.24;end=b+(2*dx-15.65)*k
        p.line(b,y,end,y,p.ink,2.42,.906)
        if k>.282:p.line(b,y,b+(end-b)*q(1527,1531),y,PAPER,3.21,1.12)
    x,y,_,a=p.go('Joint')
    r=p.keyval((1530,1.3),(1536,2.56),(1541,4.17),(1546,2.92),(1552,3.18),(1564,3.59),(1575,1.78))
    p.dot(x,y,r,v=1.13)
    p.dot(x,y,r*.63,(.716,.957,.852),.47)
    x,y,_,a=p.go('Lantern node')
    p.dot(x,y,4.33,v=1.09)

def meters(p):
    q=p.rise;k=p.keyval;f=p.f
    x,y,r,a=p.go('Meter tracking')
    p.box(x,y,r,FINE,1.,.502)
    p.tri(x-r*(1.-q(1521,1535)),y-r-15.,5.57,pi*k((1517,-.47),(1521,-1.),(1527,-1.),(1531,-1.52),(1544,-1.5)),1.117)
    move=k((1530,2.),(1539,12.),(1546,23.),(1557,46.),(1567,63.))
    for sign in (1,-1):
        dy=y-r+move+5*(sign<0)
        p.line(x+sign*r-3.,dy,x+sign*r+3.,dy,PAPER,1.12,.717*q(1538,1542)*(1.-q(1543,1547)))
    x,y,r,a=p.go('Meter tracking high')
    box=1.-q(1534,1537)+q(1542,1545)-q(1548,1550)+q(1550,1554)
    p.box(x,y,r,FINE,1.,.786*box)
    p.dot(x-r,y-r,2.16,MINT,q(1532,1537)*1.12)
    p.dot(x-r,y-r,1.35,PAPER,q(1534,1539)*.752)
    p.cross(x-r+7.6,y-r+10.5+(.0 if f<1545 else 28.1*q(1545,1573)),3.87,FINE,1.14,q(1540,1544)*.987)
    phase=q(1543,1546)
    if phase>.01:p.line(x,y+r+4.4,x+r*.91*phase,y+r+4.4,MINT,1.51,1.)
    p.caption(x-.5,y+r+6.75,q(1548,1555),.92,condensed=.892)
    x,y,r,a=p.go('Pull ring')
    phase=q(1525,1533);angle=-.83+.87*phase
    p.arc(x,y,r,p.ink,1.97,.243+.086*q(1557,1574),angle,2*pi*phase)
    p.arc(x,y,r+1.76,p.ink,.633,.117,angle+.015,2*pi*phase)
    show=1.-q(1571,1572)
    p.box(x,y,r*k((1524,.19),(1528,.254),(1531,.289),(1534,.329),(1548,.316),(1560,.286),(1574,.306)),p.ink,1.,show,True)
    spin=k((1536,.25),(1544,.25),(1548,0.),(1551,-.031),(1555,-.25),(1566,-.25),(1570,-.5))
    p.cross(x,y,5.47,CHARCOAL,1.39,show*q(1536,1539)*1.146,spin*pi)
    p.cross(x,y,4.27,PAPER,1.15,show*q(1562,1566)*(1.-q(1566,1570)),spin*pi)

def traffic(p):
    q=p.rise;k=p.keyval;f=p.f
    x,y,r,a=p.go('TRFF.LGHS_02')
    u=x-r;v=y-r
    p.box(x,y,r,FINE,1.14,.885)
    p.dot(u,v,5.37*(r/53.)**.712,p.ink,q(1525,1528)*1.05)
    p.cross(u+15.*(r/53.),v+2.*r*k((1531,.098),(1536,.274),(1541,.678),(1545,.83),(1553,.884)),
         8.61*r/53.,PAPER,1.64,q(1529,1534)*(1.-q(1545,1549)),pi*(.25+.5*q(1542,1546)))
    m=q(1522,1526)
    if m>.001:p.line(x,y+r+11.57,x+.893*m*r,y+r+11.57,MINT,2.87,1.017)
    p.caption(x-1.,y+r+17.69,q(1529,1539),1.,px=p.d.get('font_px',14.1)*(.53+.47*r/53.),condensed=1.033)
    x,y,r,a=p.go('TRFF.LGHS_01')
    p.box(x,y,r,PAPER,1.12,.98)
    p.tri(x-r*(1.-q(1527,1535)),y-r-k((1521,24.),(1530,24.),(1536,16.),(1541,17.),(1568,16.)),5.83,
         pi*k((1518,-.5),(1523,-1.),(1530,-1.),(1535,-1.56),(1542,-1.5)),1.05)
    u,v=x-r+.33*r,y-r+.34*r
    p.dot(u,y-r+.838*r,2.48,MINT,1.17*q(1536,1540))
    p.box(u,v,.203*r*q(1534,1538),MINT,1.,1.111,True)
    p.cross(u,v,3.82,CHARCOAL,1.17,1.14*q(1547,1551),(1.+q(1552,1557)+q(1559,1563))*pi*.25)
    p.caption(x-r-1.5,y+r+3.73,q(1523,1527),1.08,condensed=.987)
    x,y,r,a=p.go('TRFF.LGHS_03')
    p.box(x,y,r,FINE,.81,.784)
    p.dot(x-r,y-r,1.91,p.ink,q(1532,1535))
    m=q(1533,1537)
    if m>.01:p.line(x,y+r+4.56,x+r*.886*m,y+r+4.56,MINT,1.3,1.)
    p.caption(x,y+r+6.47,q(1537,1543),.67)
    u,v,_,_=p.go('Walk overlay')
    p.cross(u,v-9.46+27.61*q(1542,1564),3.75,PAPER,1.13,.96*q(1533,1536))
    x,y,r,a=p.go('Road sign')
    p.box(x,y,r,FINE,.86,.775)
    m=q(1532,1539)
    if m>.01:p.line(x-.87*r,y+.776*r,x-.87*r+.93*r*m,y+.776*r,ROSE,1.61,1.)
    p.box(x-.637*r,y+.427*r,4.2,ROSE,1.,q(1536,1539),True)
    p.cross(x+r*(-.563+1.125*q(1535,1542)),y+r*(-.452+1.04*q(1545,1563)),
         4.83,PAPER,1.13,q(1532,1537),pi*(.25+.25*q(1541,1545)+.25*q(1548,1551)))
    p.caption(x-r-2.3,y+r+5.3,q(1540,1543),.246+.711*q(1540,1544),condensed=.971)
    x,y,r,a=p.go('Bollard')
    p.box(x,y,r,FINE,.971,.812)
    p.box(x,y,r*.498,PAPER,.91,.829)
    p.dot(x,y,r*.168,MINT,k((1519,1.02),(1522,.0),(1538,.0),(1541,.773),(1543,.71),(1545,.0)))
    p.cross(x+75.,y+28.,2.88,PAPER,1.,.806)

def scaffold(p):
    q=p.rise;k=p.keyval;f=p.f
    x,y,r,a=p.go('Deck mark')
    glow=q(1534,1537)*(1.-q(1572,1574))
    p.box(x,y,r,FINE,1.1,.913*glow)
    p.box(x,y,r*.529,FINE,.88,.817*glow)
    p.box(x,y,6.11,p.ink,1.,.863*(1.-q(1572,1573)),True)
    p.cross(x,y,3.98,PAPER if 1551<=f<=1554 else CHARCOAL,1.12,1.07*glow,
        pi*(.25+.25*q(1538,1542)+.25*q(1542,1545)))
    lead=q(1538,1544)
    if lead>.001:p.line(x-9.8,y+21.83,x-9.8+20.*lead,y+21.83,ROSE,1.7,.935*(1.-q(1573,1574)))
    x,y,r,a=p.go('Structural centres')
    for t,start,end,factor in [(1.,1521,1531,1.),(.584,1519,1528,.493)]:
        m=q(start,end)
        p.arc(x,y,r*t,p.ink,1.964 if t==1. else 1.13,.593*factor*(1.-.76*q(1571,1576)),pi*(.968-.13*m),pi*2*m)
    x,y,r,a=p.go('Tower foot')
    p.cross(x,y,4.47,p.ink,1.31,1.02,tilt=0.)
    x,y,r,a=p.go('Level ladder')
    for i in range(3):
        j=y+i*17.35
        p.line(x-7.,j,x+7.,j,PAPER,1.55,q(1513+i*2,1515+i*2)*1.051)
    for i,j in [(98.,-104.),(94.,15.)]:
        p.line(x+i-6.7,y+j,x+i+6.7,y+j,PAPER,1.53,q(1517,1519)*1.047)
    for key in ('Upper triangle','Lower triangle'):
        x,y,_,a=p.go(key)
        p.tri(x,y,5.8,.5*pi+.202*(1.-q(1525,1536)),1.171)
    x,y,r,a=p.go('Registration')
    p.box(x,y,r,FINE,.957,.741)
    p.box(x,y,r*.596,PAPER,.873,.821*q(1521,1524))
    p.caption(x-r-5.7,y+r+4.66,q(1516,1523),.916,condensed=.895)
    if f<1521 or f>1542:p.line(x+r-7.,y+r-5.,x+r+6.8,y+r-5.,PAPER,1.44,.887)
    x,y,r,a=p.go('Truss point')
    p.box(x,y,r,p.ink,1.,.941,True)
    angle=k((1539,.25),(1541,.25),(1545,-.047),(1547,-.021),(1552,-.25))
    p.cross(x,y,6.67,CHARCOAL,1.62,1.15*q(1536,1540),pi*angle)

def draw(rgb,info):
    meta={d['role']:d for d in info['fx']if 'timing'in d and 'role'in d}
    p=Pen(rgb,meta,info['frame'])
    leaders(p);credit(p);meters(p);traffic(p);scaffold(p)
