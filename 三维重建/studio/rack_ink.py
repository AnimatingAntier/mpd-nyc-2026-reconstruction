"""Title exposure sheet. The 23 adjustable letters keep separate time,
rotation, ink and aspect, including the intermittent and half-struck forms.
Coordinates are physical stops in a 1920 unit gate. Draw twice that size.
"""
from lockup import master,cut_type,apply,blur,shade,sm,pulse
import rack_strike,rack_bursts
from math import cos,sin,radians,pi
import cv2,numpy as np
def rng(n):return np.random.default_rng(75321+n)
def rect(a,x,y,w,h,c=255):
    cv2.rectangle(a,(round(2*x),round(2*y)),(round(2*(x+w))-1,round(2*(y+h))-1),int(c),-1,cv2.LINE_AA)
def ln(a,x,y,u,v,w=1,c=255):
    cv2.line(a,(round(x*16),round(y*16)),(round(u*16),round(v*16)),int(c),max(1,round(2*w)),cv2.LINE_AA,3)
def shape(a,pts,c=255):
    cv2.fillPoly(a,[np.rint(np.asarray(pts)*16.).astype(np.int32)],int(c),cv2.LINE_AA,3)
def arc(a,x,y,rx,ry,start,end,w,c=255):
    t=np.linspace(np.deg2rad(start),np.deg2rad(end),115)
    points=[np.stack((x+(rx+j*w*.5)*np.cos(t),y+(ry+j*w*.5)*np.sin(t)),1) for j in [1,-1]]
    shape(a,np.concatenate((points[0],points[1][::-1])),c)
def slide(tile,dx,dy,amt=1.):
    h,w=tile.shape;out=np.zeros_like(tile);apply(out,tile,dx*2,dy*2,amt);return out
def serrate(mask,amount,seed,sign=1.):
    h,w=mask.shape
    r=rng(seed)
    y,x=np.mgrid[:h,:w].astype(np.float32)
    t=(x*.095+y*.056)*sign
    # Slanted scan teeth, misregister and thin dark lines.
    rem=t-np.floor(t)
    jitter=(rem-.5)*13.1+4.16*np.sin(y*.461+x*.041)+r.normal(0,1.03,(h,1)).astype(np.float32)
    mask=cv2.remap(mask,x+amount*jitter*.502,y+amount*jitter,cv2.INTER_LINEAR)
    return cv2.convertScaleAbs(mask*(.974+.078*np.sin(x*1.77)+.112*r.standard_normal((h,w),dtype=np.float32)))
def ridged(mask,x0,x1,seed,phase=0.):
    r=rng(seed);a=mask[:,round(2*x0):round(2*x1)]
    yy,xx=np.mgrid[:a.shape[0],:a.shape[1]].astype(np.float32)
    freq=xx*1.414+.19*yy+phase
    a[:]=a*(.837+.114*np.sin(freq)+r.uniform(-.098,.088,a.shape))
def soft_echo(plate,shape,x,y,dx,dy,n,amount,decay=.74):
    for z in range(1,n+1):
        apply(plate,shape,2*(x+z*dx),2*(y+z*dy),amount*decay**(z-1))
def stamp(dst,info,board,letters,flux,c):
    f=info['frame']-round(board.get('time_offset',0.))
    smear=c['letter_memory']*c['echo_gain'];drag=c['line_drag']
    jit=board['jitter']
    for i,u in sorted(letters.items()):
        if u['amount']<=0.:continue
        g=f-round(u.get('time_offset',.0))
        shape0,ox,oy,w,h=master(i,u['letter'])
        px=720.+(ox+2.)*.5;py=242.+(oy+2.)*.5
        # Each lead-in is drawn in a local, hinged printing surface.
        tile=np.zeros((442,538),np.uint8)
        X=75.;Y=63.
        def block(x,y,b,h,c=255):rect(tile,X+x,Y+y,b,h,c)
        def poly(data,c=255):shape(tile,[(X+x,Y+y)for x,y in data],c)
        def bow(x,y,r,a,b,d,c=255):arc(tile,x+X,y+Y,r,r,a,b,d,c)
        def full(x=0.,y=0.,W=None,H=None,alpha=1.,mask=None):
            layer=mask if mask is not None else shape0
            k=2.*W/w if W is not None else 1.
            l=2.*H/h if H is not None else 1.
            apply(tile,layer,2.*(X+x)-2.*k,2.*(Y+y)-2.*l,alpha,(k,l))
        def pix(bit_w,bit_h,seed,D=.17):
            s=cv2.resize(tile,(round(269/bit_w),round(221/bit_h)),interpolation=cv2.INTER_AREA)
            s=cv2.convertScaleAbs(s*rng(seed).uniform(1.-D,1.15,s.shape))
            tile[:]=cv2.resize(s,(538,442),interpolation=cv2.INTER_NEAREST)
        def ghost(dx,dy,n,amount=.38,decay=.74):
            if not smear:return
            original=tile.copy()
            soft_echo(tile,original,0,0,dx,dy,n,amount*smear,decay)
        def tremor(k=.187):tile[:]=serrate(tile,k*jit,g*10+i)
        # Central motto is stable after its type goes home.
        if i==0 and g<1611:
            if g<1594:continue
            px=[633,633,677,680,385,386,710,710,719,719,724,724,727,727,728,730,748][g-1594]
            py=241 if g<1600 or g in (1602,1603) else (247 if g<1609 else 249 if g==1609 else 262)
            if g<1602:
                H=90 if g<1596 else 84 if g<1600 else 78
                poly([(0,0),(18,0),(55,50),(44,67),(18,32),(18,H),(0,H)])
                if g<1596:
                    poly([(-28,16),(-19,16),(-9,43),(-1,50),(-1,73),(-16,73),(-27,55)],136)
                    block(-7,11,7,3,155)
                if g<1596:
                    tile[round((Y+6)*2):round((Y+61)*2),:round(X*2)]=np.uint8(.236*tile[round((Y+6)*2):round((Y+61)*2),:round(X*2)])
                    block(-54,21,19.,9.,129)
                    block(-50,19,17.,5.,141)
                    poly([(-28,61),(-1,61),(-1,79),(-13,79)])
                if 1595<g<1600:ghost(-1.426,-.1,3,.246,.73)
                ln(tile,X+.3,Y+3,X+13,Y+21,.72,127)
            elif g<1604:
                poly([(0.,6.),(16.,6.),(39.,36.),(59.,.0),(80.,.0),(80.,90.),(60.,90.),(60.,31.),(39.,66.),(16.,34.),(16.,81.),(0.,81.)])
                tile[round((Y+74)*2):,round((X+60)*2):]=255*(tile[round((Y+74)*2):,round((X+60)*2):]>124)
            else:full(W=75 if g<1610 else 67,H=78 if g<1610 else 67)
        elif i==1 and g<1611:
            if g<1599:continue
            if g<1602:
                px=1125 if g==1599 else 825;py=215
                bow(2.,40.,31.4,-92,90,16.4)
                bow(8.,100.,31.9,5,175,16.25)
                if g==1601:ghost(-1.,-1.,3,.245)
            elif g<1608:
                px=802 if g<1604 else 807 if g<1606 else 810;py=241
                bow(37.,40.,31.,-153,27,16.6)
                bow(39.,54.,32.3,3,174,16.)
                poly([(63.,54.),(71.,54.),(77.,65.),(60.,64.)])
            else:
                px=810 if g==1608 else (812 if g==1609 else 824)
                py=248 if g<=1609 else 261;full(W=79 if g<1610 else 71,H=76 if g<1610 else 70)
        elif i==2 and g<1613:
            if g<1600:continue
            px=892 if g<1606 else 895 if g<1608 else 889 if g<1610 else 896
            py=247 if g<1609 else 249 if g<1610 else 261
            if g<1604:
                block(4.,0.,51.,1.7,238);block(37.,0.,19.,17.)
            else:
                block(.0,.0,56. if g<1608 else 61. if g<1610 else 55.,17. if g<1610 else 15.)
                if g in (1604,1605,1608,1609,1610,1611,1612):block(0.,-2.,57.,1.,181)
            if g>=1608:block(21. if g<1610 else 20.,26. if g<1610 else 24.,16.4 if g<1610 else 15.,58. if g<1610 else 52.)
        elif i==3 and g<1611:
            if g<1608:continue
            px,py=(957.,249.) if g<1610 else (957.,262.)
            full(W=17 if g<1610 else 16,H=74 if g<1610 else 67)
        elif i==4 and g<1611:
            if g<1603:continue
            px=985 if g==1603 else 990 if g<1608 else 987
            py=256 if g<1608 else 250 if g<1610 else 262
            if g<1608:
                bow(30,24,26.9,-182,1,12.9)
                bow(31,27,12,11,172,5.,224)
                rack_bursts.screen(tile,X,Y,g,i,4.64,.917*jit,4.96,.573,.361*smear)
                if g>=1605:
                    ghost(-3.7,0.,6,.477,.813)
                    block(-4.,2.,24.,22.,206);block(16.,7.,48.,13.,173)
            else:
                w1,h1=(69.,73.) if g<1610 else (62.,67.)
                def squircle(width,height,value):
                    ang=np.linspace(0.,2.*pi,104)
                    def q(x):return np.sign(x)*np.power(abs(x),.755)
                    poly(zip(w1*.5+width*.5*q(np.cos(ang)),h1*.5+height*.5*q(np.sin(ang))),value)
                squircle(w1-2.,h1-1.,243)
                squircle(w1-28.,h1-29.,0)
                rack_bursts.screen(tile,X,Y,g,i,6.44,jit,6.14,.593,.297*smear)
                tile[round(2*Y+h1):]=np.uint8(tile[round(2*Y+h1):]*.839)
                if g==1608:
                    ghost(-3.1,0.,4,.463,.868)
                    block(-20.,5.,59.,19.,206)
                    block(22.,13.,62.,16.,221)
                    rack_bursts.screen(tile,X,Y,g,i,3.72,.87*jit,3.13,.77,.23*smear)
        elif i==5 and g<1611:
            if g<1601:continue
            px=(1059 if g==1601 else 1066 if g==1602 else 1061) if g<1604 else 1066 if g<1606 else 1069 if g<1610 else 1060;py=249 if g<1609 else 251 if g==1609 else 262
            if g<1609:
                block(0.,19. if g==1601 else 17. if g==1602 else 0.,9. if g<=1602 else 17.,28. if g<1603 else 55. if g<1605 else 74.)
                if g==1602:block(1.,48.,8.,6.)
                if 1603<=g<=1604:block(0.,62.,17.,12.)
                if g>=1605:
                    poly([(-16.,1.),(3.,1.),(.0,20.),(-29.,34.)])
                    ghost(-5.3,0.,9,.102,.706)
            else:
                h0=73. if g==1609 else 67.
                w0=65. if g==1609 else 60.
                px=1069 if g==1609 else 1058
                block(w0-13.,0.,13.,h0,205);block(w0-23.,.0,9.,h0*.55,91)
                for j in range(4):
                    block(11.+j*(w0-30.)/3.,6.+j*13.68,14.,16.,193+j%2*43)
                rack_bursts.screen(tile,X,Y,g,i,6.4,.648*jit,6.9,.62,.21*smear)
                block(w0-10.,0.,10.,h0,217)
                block(0.,0.,16. if g==1609 else 15.,h0)
        elif 6<=i<=9 and g<1614:
            dx=611 if g<1598 else 620 if g<1600 else 658 if g<1602 else 686 if g<1604 else 702 if g<1606 else 712 if g<1608 else 719 if g<1609 else 722 if g<1610 else 745 if g==1610 else 747 if g<1613 else 750
            sw=1.104 if g<1609 else 1.08 if g==1609 else .992
            px=dx+sw*(ox-60.)*.5;py=356 if g<1609 else 357 if g==1609 else 360
            if i==6:
                if g<1594:continue
                if g<1600:
                    py=375
                    if g>=1596:block(0.,0.,17.,74.)
                    bow(31.,5.8,10.7,3,95,7.)
                    block(22.,12.,9.,7.5)
                    if g>=1598:
                        bow(31.,10.,9.4,-113.,-29.,5.)
                        block(24.,-1.,6.,3.,177)
                elif g<1606:
                    py=349. if g<1604 else 353.
                    block(.0,.0,16.,74.);bow(33.,32.,17.1,-91.,92.,13.);block(15.,44.,19.,14.);block(18.,8.,16.,14.)
                    poly([(44,32),(59,32),(53,46),(45,49)])
                else:full(W=sw*w*.5,H=sw*h*.5)
            elif i==7:
                if g<1594:continue
                if g<1600:
                    px=675 if g<1598 else 685;py=415
                    block(.0,.0,38.,14.5)
                    if g<1596:
                        block(-94,-124,16,10,154);poly([(-76,-58),(-58,-52),(-51,-42),(-64,-42)])
                else:
                    full(W=sw*w*.5,H=sw*h*.5)
                    if g<1602:
                        tile[round(Y*2):round((Y+56.)*2),round((X+13)*2):round((X+51)*2)]=np.uint8(np.clip(rng(g//2).normal(.98,.18,(112,1))*np.interp(np.arange(76),[0,15,27,41,75],[255.,247.,206.,76.,.0])*smear,0,255))
                        block(7,3,7,7,147)
            elif i==8:
                if g<1599:continue
                if g<1602:
                    px=772 if g<1600 else 797;py=356
                    block(16.,.0,17.,48.);bow(.7,42.,24.,0.,91.,16.)
                    if g>=1600:
                        block(16.,.0,17.,48.);bow(.7,42.,24.,0.,91.,16.)
                        if g==1601:ghost(-2.38,-.04,11,.535,.941)
                    if g==1600:
                        poly([(-9,21),(10,33),(18,50),(-9,45)],151)
                        ghost(-3.1,-.04,12,.156,.965)
                else:full(W=sw*w*.5,H=sw*h*.5)
            else:
                if g<1596:continue
                if g<1604:
                    px=801 if g<1598 else 810 if g<1600 else 847 if g<1602 else 874
                    py=318 if g<1600 else 344
                    rack_strike.die(tile,X,Y,g,c,jit,smear,lambda w,h:full(W=w,H=h))
                    if g==1603:block(16.,-29.,16.,54.)
                else:
                    py=355 if g<1610 else 358
                    if g<1606:
                        rack_strike.die(tile,X,Y,g,c,jit,smear,lambda w,h:full(W=w,H=h))
                        block(16.,-48.,17.,55.)
                    else:
                        full(W=sw*w*.5,H=sw*h*.5)
                        if g<1608:block(10.,-48.,17.,55.)
        elif 10<=i<16 and g<1618:
            if g<1603:continue
            wide=g<1610
            if g>=1614:
                if i==13:
                    if g==1617:continue
                    full(-5.,3.,17.,56.,alpha=.943 if g==1614 else .343 if g==1615 else .092)
                    ghost(-2.53,.71,2,.615,.689)
                    rack_bursts.dissolve(tile,X,Y,g,i,smear,1.23*jit)
                else:
                    if i==14:
                        block(-4.,7.,18.,17.,119)
                        full(-6.,-3.,76.,76.)
                        block(46.,-1.,16.,7.,205)
                        ghost(-2.04,0.,2,.311 if g==1614 else .139)
                        rack_bursts.screen(tile,X,Y,g,i,3.291,.312*jit,4.28,.71,.41*smear)
                    else:
                        full()
                        if i==10 and g<1617:
                            block(-1.,-5.+g-1614,17.,76.-(g-1614)*2.)
            elif i==10:
                if g<1609:continue
                px=725 if g==1609 else 743 if g<1611 else 746 if g==1611 else 750
                py=424 if g<1610 else 420
                block(20.,0.,12.,15.);bow(29.,39.,31.,-93.,.0,15.)
                if g<1612:
                    block(.0,10.,31.,108.,116);block(.0,44.,16.,36.,224);block(.0,80.,16.,38.,182)
                    block(16.,46.,15.,34.,144);block(16.,80.,15.,38.,84)
                    ridged(tile,X,X+31,g)
                    rack_bursts.screen(tile,X,Y,g,i,2.298,.261*jit,2.614,.8,.616*smear)
                else:block(0.,34. if g==1612 else 29.,16.,70. if g==1612 else 80.)
            elif i==11:
                if g<1605:continue
                px=1119 if g<1608 else 1116 if g<1609 else 806 if g<1610 else 818 if g<1611 else 820
                py=460 if g<1610 else 456
                if g<1613:
                    top=58. if g<1608 else 21. if g==1608 else 0.
                    block(0.,top,55. if wide else 49.,76.-top if wide else 66.-top,109)
                    block(.0,top,16. if wide else 14.,76.-top if wide else 66.-top,240)
                    block(0.,max(top,58. if wide else 49.),42. if wide else 35.,17.,224)
                    if g<1607:
                        tile[:,:round(2*(X+(27. if g==1605 else 14.)))]=0
                        if g==1606:block(15.,43.,12.,19.,169)
                    if g>=1607:block(14.,max(0.,top-1.) if g!=1607 else 41.,37.,16.,178 if g!=1607 else 79)
                    if g>=1609:block(13.,17.,35.,30.,89)
                    ridged(tile,X+1,X+61,g)
                    rack_bursts.screen(tile,X,Y,g,i,1.93,.534*jit,2.573,.67,.17*smear)
                    if g==1608:ghost(0.,-6.,3,.287,.7)
                else:full()
                if g>=1608:
                    bow(31. if wide else 32.,58. if wide else 48.,30.,0.,91.,14.)
            elif i==12:
                if g<1608:continue
                px=1194 if g==1608 else 883 if g==1609 else 890
                py=484 if g<1610 else 475
                full(W=23. if wide else 21.,H=30. if wide else 27.)
            elif i==13:
                if g!=1613:continue
                full(-5.,1.,16.,54.);ghost(2.94,0.,20,.317,.992)
                rack_bursts.dissolve(tile,X,Y,g,i,smear,1.353*jit)
            elif i==14:
                if g<1605:continue
                px=1271 if g==1605 else 1267 if g<1609 else 952 if g<1610 else 955
                py=460 if g<1610 else 454
                block(.0,.0,72. if wide else 64.,17. if wide else 14.)
                block(.0,16. if wide else 14.,29.,15.,169)
                block(30.,16.,41.,7.,90)
                if g==1613:
                    block(30.,.0,42.,64.);ghost(-2.1,0.,17,.54,.937)
                    rack_bursts.dissolve(tile,X,Y,g,i,smear,.711*jit)
                else:
                    block(.0,25.,26.,9.,146)
                    ridged(tile,X,X+31,g)
                    rack_bursts.screen(tile,X,Y,g,i,3.77,.624*jit,3.33,.712,.28*smear)
            else:
                px=1049 if g==1603 else 1353 if g<=1605 else 1349 if g<1609 else 1036 if g==1609 else 1030
                py=462 if g<=1609 else 456
                if g<1606:
                    block(0.,0.,16.,18. if g<=1604 else 36.)
                    block(0.,40.,16.,35.)
                elif g<1611:
                    if g>=1609:
                        for j in range(5):block(13.+8.28*j,7.+11.53*j,11.,13.6,154 if j<3 else 101)
                        rack_bursts.screen(tile,X,Y,g,i,8.,jit,8.,.746,.112*smear)
                    block(.0,.0,16. if wide else 15.,74. if wide else 66.)
                else:full()
        elif 16<=i<=22 and g<1627:
            if g<1609:continue
            n=g if g!=1620 and g!=1621 and g!=1622 else {1620:1612,1621:1615,1622:1618}[g]
            first=(1609,1609,1610,1613,1615,1617,1623)[i-16]
            if n<first:continue
            if n==1609 and i==16:
                px,py=752.,564.
                for k in range(4):block(9*k,13*k,7.+2.*(k==3),8.+2.*(k==3),242.)
                rack_bursts.screen(tile,X,Y,g,i,1.4,.293,1.5,.9,.37*smear)
            elif n==1609 and i==17:
                full(14.,.0,53.,49.)
                block(14.,4.,11.,44.,216)
                rack_bursts.screen(tile,X,Y,g,i,2.81,.631,2.53,.91,.488*smear)
            elif n==1610 and i==18:
                for k,j in [(1,0),(0,2),(1,4),(2,3),(3,1),(2,0),(0,4),(3,2),(4,0),(5,0)]:
                    block(k*10.,j*10.,7.35,9.,204 if j<4 else 227)
                for k in range(0,38,2):block(0.,k,65.,.5,11)
            else:
                full()
                rack_bursts.arrival(tile,X,Y,n,i,n-first,jit,smear)
        else:full()
        tx=2.*px-2.*X*u['stretch_x']+u['shift_x']+3840.*(u['u']-.5)
        ty=2.*py-2.*Y*u['stretch_y']+u['shift_y']+1734.*(u['v']-.5)
        if abs(u['spin'])>.0001:
            mat=cv2.getRotationMatrix2D((2*X+w/2,2*Y+h/2),-u['spin'],1.)
            tile=cv2.warpAffine(tile,mat,(tile.shape[1],tile.shape[0]),flags=cv2.INTER_CUBIC)
        apply(dst,tile,tx,ty,u['amount'],(u['stretch_x'],u['stretch_y']))
    if flux['amount']>0:sweep(dst,f,flux,smear,drag,jit,c)

def sweep(dst,f,d,smear,drag,jitter,c):
    g=f-round(d.get('time_offset',.0))
    if not (1594<=g<=1614 or g==1619):return
    a=np.zeros((1398,2910),np.uint8)
    def fan(x,y,L=128.,D=24.,c=255,sign=1.):
        shape(a,[(x,y),(x+L,y),(x+L-D*.88,y+D),(x+D*.816,y+D)],c)
        if smear:
            for j in range(17):
                yy=y+1.13*j+D
                ln(a,x+15,yy,x+L-21,yy,.666,smear*188*(1-j/17)**1.8)
    def echo(x,y,span,drop,decay=.92,c=141):
        if smear<=0:return
        for j in range(drop):
            v=1.06*j
            ln(a,x+v*.366,y+v,x+span-v*.58,y+v,1.44,smear*c*decay**j*(.89+.093*sin(.39*j)))
    if 1596<=g<=1601:
        if g<=1599:
            block=np.zeros((182,188),np.uint8)
            shape(block,[(11,49),(32,21),(78,53),(56,81)])
            soft_echo(a,block,665 if g<1598 else 675,311,.756,-1.034,12,.727*smear,.927)
            apply(a,block,2*(665 if g<1598 else 675),622)
            rack_strike.texture(a,(662.,318.,99.,76.),g,.723*jitter,.17,smear)
        if g<1598:
            fan(651 if g==1596 else 675,252,139 if g==1596 else 111,29)
            if g==1597:fan(827,252,139,29)
            for base in ([651,827] if g==1597 else [651]):
                if base==651 and g==1597:
                    echo(738,299,117,24,.971,91)
                shape(a,[(base,253),(base+29,253),(base+15,277),(base+3,276)],184)
                rect(a,base+55,245,32,20,7)
                rect(a,base+54,266,36,18,221)
                shape(a,[(base+26,270),(base+9,292),(base+35,292),(base+35,274)],183)
                echo(base+53,281,41,14,.94,138)
                shape(a,[(base+97,270),(base+100,284),(base+110,300),(base+93,297),(base+80,276)],146)
            x=742 if g==1596 else 913
            shape(a,[(x,302),(x+94,302),(x+112,313),(x+93,319),(x+14,319)])
            echo(x+18,321,89,6,.72)
        elif g<1600:
            rack_strike.slit(a,g,jitter,smear,drag,c)
        else:
            fan(718,252,106.,27.,211)
            rect(a,719,245,50,18,18)
            if g==1600:
                fan(880,251,137.,29.,236)
                rect(a,936,247,25.,20.,21)
                echo(884.,267.,82.,8,.986,226)
                rect(a,893,253,43,21,233)
                for j in range(37):ln(a,935+j*.599,279+j,986+j*.63,279+j,1.,116*smear*(.929-.013*j))
            for j in range(42):ln(a,740+j*.673,274+j,792+j*.507,274+j,1.,(132-1.78*j)*smear)
            echo(896,276,106,11,.962,125)
            if g==1600:
                shape(a,[(770.,390.),(783.,379.),(811.,388.),(810.,413.)],140)
            if g==1601:
                # Concave sector shutter. Top and outer edges have a short
                # woolly halation before the flux snaps to the next letter.
                t=np.linspace(0,1,36)
                shape(a,[(834.,293.),(850.,281.),(1072.,282.)]+[(1072.-27.*z**1.77,282.+140.*z)for z in t]+
                    [(1045.-183.*z,422.-71.*(1.-(1.-z)**2.17))for z in t]+[(864.,327.),(835.,301.)])
                ln(a,848,280,1066,280,6.,216)
                for j in range(21):
                    ln(a,851,279-j,1073,279-j,2.,round((216-9*j)*smear))
                echo(756,362,84,42,.981,169)
                shape(a,[(757,388),(781,363),(836,401),(809,428)],232)
    if 1602<=g<=1607:
        for i in range(31):
            v=161.-abs(i-16)*9.8
            ln(a,798,268+i,1071,270+i,1.38,v*(.813+.123*sin(i*1.76))*smear)
        if g==1602:
            rect(a,1052,481,8,9,225)
            rect(a,1052,500,8,18,225)
        if g<1606:
            shape(a,[(929,300),(957,300),(964,319),(949,319)],202)
            shape(a,[(1031,300),(1056,301),(1065,319),(1044,320)],131)
        if g>1604:
            fan(956 if g<1607 else 982,255,113. if g<1607 else 83.,28.,199)
            shape(a,[(967,253),(992,253),(1017,272),(984,275)],222)
            for j in range(27):ln(a,1027+.723*j,285.+j,1102+.66*j,285.+j,.8,132*smear-.813*j)
            if g==1605:fan(1038,304,97.,11.,216)
    if 1604<=g<=1608:
        if g<1607:arc(a,410.,440.,33.,33.,-27.,87.,15.,255)
        ya=[583.,578.,565.,556.,555.][g-1604]
        for t in reversed(range(max(1,g-1603))):
            theta=min(91.,max(.0,(g-1604-t)*15.7))
            arc(a,1190.,ya+t*8.,33.,33.,92.-theta,181.-theta,15.,(255 if t==0 else 191*smear*.762**t)*(1. if g<1608 else .578))
        if g==1605:
            for t in range(23):
                h=13.+4.51*sin(3.784*t)
                ln(a,994+3.71*t,460.-h*.5,994+3.71*t,460.+h*.5,.998,(97.+53.*sin(t*2.1)+t*2.61)*smear)
    if 1606<=g<=1608:
        # A shifting slit with two independently exposed passes. The curved
        # tip locks into the upper right arc of the descending D.
        rack_strike.slit(a,g,jitter,smear,drag,c)
        if g>1606:
            shape(a,[(830.,598.),(1043.,598.),(1099.,602.),(1062.,610.),(838.,610.)])
            rect(a,750,563,11,11)
            for i in range(16):
                u=765.+i*4.44;yy=577.+i*1.93
                ln(a,u,yy,u+29.,yy,1.376,202.-i*4.)
                ln(a,874,567.+i*1.81,891,567.+i*1.81,.55,128.-i*4.)
                ln(a,955,567.+i*1.81,1014,567.+i*1.81,.55,127.-i*4.)
            for k in range(7):
                ln(a,754+3*k,577.,754+3*k,609.,.53,121-k*7)
            for i in range(3):ln(a,1004+i*3,602+i*.89,1115.,602+i*.91,2.,175.-i*62.)
            # The falloff of the bottom line is much longer than the upper one.
            a[1191:1230,1991:2292]=(a[1191:1230,1991:2292]*np.linspace(1.,.0,301)[None,:]).astype('B')
    if g==1613:
        for i in range(28):ln(a,943,479+i,1109,479+i,1.,smear*(65.-i*.72))
    if g==1619:
        echo(785.,598.,264.,15,.986,162)
        shape(a,[(781,597),(1052,598),(1083,607),(1033,613),(832,612),(800,607)],233)
        ln(a,754.,581.,992.,581.,2.,177)
    if 1596<=g<=1619:
        # Scan noise is sampled along the printing slit.
        H,W=a.shape
        def tr(a,lo,hi,y0,y1):
            p=a[lo:hi,y0:y1];h,w=p.shape
            yy,xx=np.ogrid[:h,:w];xx=xx.astype('f');yy=yy.astype('f');rnd=rng(g*13+lo)
            k=(.191+jitter*.81)*drag
            old=p.copy()
            dy=np.sin(xx*.721)*(.99 if g<1601 else .417)+rnd.normal(0,1.08,(1,w))
            dx=rnd.normal(0,4.747,(h,1))+1.51*np.sin(yy*2.054)
            p[:]=cv2.remap(old,(xx+dx*k).astype('f'),(yy+dy*k).astype('f'),cv2.INTER_LINEAR)
            for i in range(2):
                m=blur(np.roll(p,(-5+i*16),axis=0),5.31+3.5*i)
                p[:]=np.maximum(p,m*(.54-.19*i)*smear)
            p[:]=np.maximum(p,np.roll(old,4,axis=0)*.311*smear)
        if 1596<=g<=1608 and g not in (1598,1599):
            if g>=1600:tr(a,376,800,1240,2490)
            texture_amt=(1.22 if g<1602 else 1.56 if g<1606 else 1.13)*jitter
            rack_strike.texture(a,(550.,229.,661.,99.),g,texture_amt,.201,smear)
        if g in (1607,1608):
            tr(a,1098,1272,1522,1736)
            # The small lettering disintegrates horizontally. The lower
            # highlight hits later than the upper registration dot.
            a[1100:1195,1720:2070:1][::3]=0
            a[1100:1195,1720:2070:1][1::3]=0
            a[1194:1224,1639:2149]=0
            shape(a,[(825.,600.),(1069.,600.),(1088.,605.),(1074.,611.),(833.,611.)],237)
            a[1192:1226,2050:2207]=(a[1192:1226,2050:2207]*np.linspace(1.,.0,157)[None,:]).astype('B')
            a[1151:1194,1480:1652:1][1::3]=0
        if g==1619:
            tr(a,1101,1247,1400,2304)
            region=a[1115:1228,2050:2242]
            region[:]=np.uint8(region*np.linspace(1.,0.,region.shape[1])[None,:])
        a=cv2.GaussianBlur(a,(5,5),.638 if g!=1601 else 1.0)
    apply(dst,a,d['shift_x']+3840*(d['u']-.5),d['shift_y']+1734*(d['v']-.5),d['amount'],(d['magnify'],d['magnify']),d['spin'])

def corner(dst,f,d,upper,sensor):
    g=f-round(d.get('time_offset',0.))
    if g<1612 or d['amount']<=0:return
    keys=[1612,1613,1614,1615,1616,1617,1618,1619,1620,1621,1622,1623,1624,1625,1626,1628,1643,1662,1677]
    def travel(p):return float(np.interp(g,keys,p))
    x=travel([-188,-22,20,57,86,114,134,152,164,176,185,190,194,259,275,287,294,302,309])
    y=travel([-169,2,35,52,64,74,80,86,90,93,96,99,101,103,103,104,107,111,113])
    u=travel([150,157,159,182,206,224,238,249,258,265,271,276,279,284,285,287,294,302,309])
    v=travel([-143,-111,-90,-57,-26,-15,-8,-1,4,8,11,14,17,79,94,104,107,111,113])
    if not upper:
        u,x,y,v=1911-u,1913-x+22.*(1.-sm(1624.,1625.,g)),864-y,864-v
        y+=6.*(1.-sm(1615.,1623.,g))
    m=d['magnify']*(1.036-.083*sm(1617.,1666.,g))
    for xx,yy,w,h in [(x,y,151,29),(u,v,29,151)]:
        a=np.zeros((332,508),np.uint8);r=254.;s=166.
        cv2.rectangle(a,(round(r-w*.5),round(s-h*.5)),(round(r+w*.5),round(s+h*.5)),255,-1,cv2.LINE_AA)
        if g<1625:
            streak=sensor['line_drag']*sensor['letter_memory']*sensor['echo_gain']
            if h<w:
                grad=1.-sm(1616.,1626.,g)
                y1,x1=np.mgrid[:332,:508].astype('f')
                p=np.exp(-(((x1-254.)/(102.+41.*grad))**2+((y1-166.)/28.)**2))
                # The two arms remain separate until their one-frame snap.
                run=1.-sm(1613.,1621.,g)
                if upper and run>0:
                    a=cv2.resize(a,None,fx=1.+run*1.18,fy=1.+run*1.56,interpolation=cv2.INTER_LINEAR)
                    h0,w0=a.shape[:2]
                    a=a[h0//2-166:h0//2+166,w0//2-254:w0//2+254].copy()
                    a=cv2.GaussianBlur(a,(0,0),max(.18,5.27*run))
                if not upper:
                    p+=.526*np.exp(-(((x1-333.)/82.)**2+((y1-166.)/42.)**2))
                    a=cv2.GaussianBlur(a,(0,0),max(.42,16.1*grad),sigmaY=max(.51,6.4*grad))
                    a=np.maximum(a,np.minimum(255.,p*streak*(237.+11.*grad))).astype('B')
                else:
                    a[:,143:244]=(a[:,143:244]*np.linspace(0.,1.,101)).astype('B')
                    a=np.maximum(a,p*81.*streak).astype('B')
            else:
                a=np.maximum(a,cv2.GaussianBlur(a,(0,0),12.)*streak*.72).astype('B')
        apply(dst,a,xx*2-r*m+d['shift_x']+(d['u']-.5)*3840,yy*2-s*m+d['shift_y']+(d['v']-.5)*1734,d['amount']*sensor['corners']*(1.-.071*sm(1649.,1664.,g)),(m,m),d['spin'])
