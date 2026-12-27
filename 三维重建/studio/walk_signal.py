"""02 • Two independent drums behind each pair of hoods.
Schedules use the film's frame numbers. Position, gait, lamps and shutter
are independent of the pendulum. Stroke units are fractions of the display.
"""
from math import sin,cos,pi
from walk_body import strokes, mark, smooth
# Start square / first pulsed crown / first crossing tip / stand transition
# The last column catches the previous circuit as it turns out of view.
CUES={
 -5:(87,94,100,110),-4:(86,92,99,109),-3:(84,90,97,108),
 -2:(82,90,95,107),-1:(82,88,93,106),0:(80,86,92,105),
 1:(78,84,89,104),2:(76,82,87,103),3:(74,80,86,102),
 4:(90,96,99,108),5:(97,103,107,115)}
# The tape winds past several crossing marks, then stops on a person.
# Offsets expressed in the height of the glass. Values > 1 advance to
# the next mark. Easing and reverse are keyed individually.
TURN={
 -4:(106,[.0,.23,.41,.21]),
 -3:(104,[.0,.18,.43,.7]),
 -2:(103,[.0,.17,.78,1.29]),
 -1:(102,[.0,.43,.877,1.313]),
  0:(100,[.0,.11,.397,.792,1.267]),
  1:(99,[.0,.228,.513,.778,.829]),
  2:(98,[.0,.308,.584,.733,.952]),
  3:(96,[.0,.428,.659,.896,1.385,1.616])}
def schedule(j):
    return CUES[min(5,max(-5,j))]
def point_at(t,values):
    if t<=values[0][0]:return values[0][1]
    for (a,x),(b,y) in zip(values,values[1:]):
        if t<=b:return x+(y-x)*(t-a)/(b-a)
    return values[-1][1]
def write(out,points,dx=.0,dz=.0,scale=1.,stretch=1.):
    for a,b,r in points:
        out.append((a[0]*scale*stretch+dx,a[1]*scale+dz,b[0]*scale*stretch+dx,b[1]*scale+dz,r*scale))

def clear_sign(x=.0,y=.0,weight=1.):
    out=[]
    write(out,strokes('box'),x,y,.998)
    return [(a,b,c,d,e*weight) for a,b,c,d,e in out]

def caution(size=1.,thin=False):
    return [((-.043,.366),(-.019,.351),.011),((-.018,.349),(.067,.342),.009),
            ((.068,.337),(.059,.317),.007),((-.009,.272),(.0,.251),.055), ((.0,.181),(.0,-.073),.057),
            ((-.014,.188),(-.107,.129),.029), ((.014,.188),(.107,.129),.029),
            ((-.106,.131),(-.106,-.033),.022), ((.106,.131),(.106,-.033),.022),
            ((-.036,-.059),(-.036,-.342),.031), ((.036,-.059),(.036,-.342),.031)]
def special(j,f):
    # Ignition of a single arm is deliberately quicker than the sweep
    # across the glass. The two diagonal strokes grow from opposite ends.
    first,pulse,dash,stop=schedule(j)
    r=[]
    ux=[.083,.01,-.046,-.009,.012,.043,.013,-.011,-.056,-.077][max(0,min(j+4,9))]
    uy=-.018-.038*min(1.,max(0.,j))
    if f<first:
        if j in (-1,-2) and 74<=f<=81:
            r+=[(-.09,.434,-.032,.39,.009),(-.032,.39,-.039,-.409,.008)]
        return r
    if f<=pulse+4 and f<dash:
        n=f-pulse
        x=-.079 if j==2 and f<79 else .006 if j in [1,2] else .001
        if n!=3 or j==2:
            r.extend(clear_sign(x,uy,.93 if f==first else 1.11))
        if n in (0,2,3,4):
            write(r,[(a,b,t*1.33) for a,b,t in strokes('crown')[4:]],x,uy-.009,.971)
        return r
    if f<dash:return r
    if f<stop:
        k=f-dash
        if k<6:
            # One tip becomes a small diamond, two arms meet as a V,
            # the remaining tips continue until a complete cross forms.
            s=[.021,.059,.113,.217,.409,.677,1.]
            if j in (2,3):s=[.089,.146,.328,.581,.811,.952,1.]
            if j==0:s=[.011,.023,.042,.413,.79,.961,1.]
            if j<0:s=[.016,.061,.129,.312,.682,.941,1.]
            x1=.23;z1=.245
            for sign in [1,-1]:
                first_arm=(sign==1) if j>=0 else (sign<0)
                if not first_arm and k<1:continue
                a=s[k] if first_arm else s[k if k>=4 else max(0,k-1)]
                thick=.071*(.059+.941*smooth(-.3,3.27,k))
                along=max(.0,a-.011)
                r.append((ux+sign*x1,uy+z1,ux+sign*x1*(1.-2.*along),uy+z1*(1.-2.*along),thick))
        else:
            start,slide=TURN.get(j,(stop-4,[.0,.236,.43,.69]))
            offset=point_at(f,[(start+i,t) for i,t in enumerate(slide)])
            for i in range(-1,4):
                dz=offset-i*.862
                if abs(dz)<.772:
                    write(r,mark('cross'),ux,uy+dz*.746,.968,.965)
    else:
        dx=ux-.01
        if f==stop:
            write(r,mark('cross'),ux,uy+.341,.929,.963)
            write(r,caution(),dx,uy-.386,.916,.814)
        else:
            if j>=0:dx-=.032*smooth(stop+2,stop+5,f)
            write(r,caution(),dx,uy-.008+.012*sin(.647*(f-stop)),1.013,.793)
    return r

def gait(t,static=False):
    # The foot in the air flexes and the other rolls through its toe.
    # Keep the weight on the planted foot as the hips cross.
    q=(t-94.27)*pi/12.78
    c=cos(q);s=sin(q)
    span=.894+.106*cos(q*2.)
    rise=.018*(1.-c*c)
    hip=(-.013+.014*s,-.031+rise)
    shoulder=(.017,.151+rise)
    head=(.046+.012*c*c,.286+rise)
    a=[(head,(head[0]+.001,head[1]-.019),.0493),
       ((head[0]-.063,head[1]+.081),(head[0]-.057,head[1]+.066),.009),
       ((head[0]-.047,head[1]+.063),(head[0]+.018,head[1]+.063),.009),
       ((head[0]+.018,head[1]+.063),(head[0]+.02,head[1]+.042),.0071),
       ((.024,.214+rise),(.04,.264+rise),.028),
       (hip,shoulder,.049),(shoulder,(.034,.201+rise),.045)]
    for k in [-1,1]:
        v=hip[0]+k*c*.168*span
        lift=max(0.,-k*s)**2
        ankle=(v-.076*lift,-.322+.096*lift)
        knee=(.004+.086*k*c+.054*lift,-.176+.072*lift)
        a.extend([(hip,knee,.036),(knee,ankle,.027),
                  (ankle,(ankle[0]+.042-.009*lift,ankle[1]-.017-.04*lift),.023)])
        elbow=(-.009-.102*k*c,.092-.029*k*c+rise)
        wrist=(elbow[0]+.016-.069*k*c,-.012-.041*k*c+rise)
        a.extend([(shoulder,elbow,.031),(elbow,wrist,.023)])
    return a
# Horizontal and vertical components of the carriage behind the aperture.
# At the end, the replacement strip enters at the opposite edge.
CYCLE={
 -4:(-4.,-.107,-.061),-3:(-3.1,-.022,-.017),-2:(-2.2,-.032,-.031),
 -1:(-1.04,-.001,-.024),0:(.0,-.043,-.068),1:(1.57,.004,-.088),
  2:(3.2,.061,-.129),3:(4.26,.083,-.151),4:(-1.,.18,-.134)}
def walker(j,f):
    delay,phase,y=CYCLE[max(-4,min(4,j))]
    t=f+delay
    if j<=-5 and f>103.:
        r=[];write(r,caution(),.01,.007,.935,.937);return r
    if t<82. or (j==4 and f<98) or j>=5 or (j<=-4 and f<90) or (j<0 and f<=85):return []
    # Apparent stall as the legs part, then acceleration to the next exposure.
    x=point_at(t,[(82.,-.533),(85.,-.419),(88.,-.265),(90.,-.172),(94.,-.076),
        (98.,-.067),(100.,-.037),(102.,.076),(104.,.183),(106.,.255),(108.,.354),(109.,.431),(110.,.644),(111.,.783),(114.,.889)])
    x+=phase
    if j==0:x-=.072*(1.-smooth(94.,101.,f))
    if j==-1:x+=-.027-.072*smooth(101.,106.,f)+.133*smooth(106.,110.,f)
    if j==-2:x+=.031+.021*smooth(102.,106.,f)+.358*smooth(106.,110.,f)
    if j==1:x+=.043-.047*smooth(95.,103.,f)+.072*smooth(102.,107.,f)
    if j==3:x+=.064-.159*smooth(93.,101.,f)
    if j==2:x-=.019+.053*smooth(101.,106.,f)
    if j==4:
        if f>=100:return []
        x-=.331
    if j==-4:x+=.463*smooth(102.,110.,f)
    if j==-3:x+=.327*smooth(105.,110.,f)
    if j==-2:x+=.137*smooth(105.,110.,f)
    if j==-1:x+=.384*smooth(106.,110.,f)
    if j==0:x-=.046*smooth(103.,106.,f)+.019*smooth(108.,110.,f)
    if j==1:x+=.019*smooth(101.,106.,f)-.202*smooth(106.,110.,f)
    if j==2:x-=.067*smooth(104.,108.,f)
    if j==3:x-=.167*(1.-smooth(94.,100.,f))+.021*smooth(95.,105.,f)
    if j==2:x+=.014+.052*smooth(95.,103.,f)
    y-=.346*(1.-smooth(87.11,90.,t))
    y-=.139*(1.-smooth(86.,90.,f))
    if j>=2:y+=.071*(1.-smooth(87.,91.,t))
    if j<=0:y+=.014*smooth(100.,106.,f)
    y+=.009*smooth(97.,104.,f)-(.069 if j in (-1,-2,-3,-4) else .019)*smooth(106.,110.,f)
    r=[]
    for n in [0,1]:
        u=x-.932*n
        if u<-.682 or u>.701:continue
        write(r,gait(t+.473*n),u,y,.946,.927)
    return r
def back(j):
    r=[]
    write(r,gait(93.48,True),.027,-.019,1.023,.917)
    return r
def poses(j,f,which):
    if which=='top':return special(j,int(f))
    if which=='walk':return walker(j,int(f))
    return back(j)
