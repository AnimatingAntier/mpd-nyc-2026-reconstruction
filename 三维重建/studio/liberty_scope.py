"""Registration mechanics for the scaffold in 41. Anchor, scale, ink colour,
phase, wording, movement and opacity are editable in the locator objects.
"""
def index(d,f,x,y,s,ink,gray,white,dark,line,rect,box,cross,tri,q):
    from telemetry import label
    age=int(f-d.get('cue',1437))
    if age<0:return
    a=x-.29*s*min(age,23)
    b=y+max(.0,age-8.)*.574*s
    # The latch, movable box and small cross switch on in succession.
    if age>=1:
        h=min(1.,age*.57)
        box(a-4.9*s,b+21*s,a+4.9*s,b+(21+44*h)*s,ink,.832)
        rect(a-6*s,b+20*s,a+6*s,b+(21+44*h)*s,(.418,.195,.276))
    if age>=7:
        div=1. if age>=15 else .0
        px=a+(8.-7.*div)*s;py=b+(-14.+14.*div)*s
        radius=(18.6 if age<15 else 15.3)*s
        if age<9 or age>=12:rect(px-radius,py-radius,px+radius,py+radius,gray)
        rect(px-7*s,py-7*s,px+7*s,py+7*s,(.578,.565,.56))
        if age<12:cross(px,py,3.1*s,white,True)
        else:
            box(px-3.83*s,py-3.83*s,px+3.83*s,py+3.83*s,ink)
            cross(px,py,2.47*s,(.457,.201,.217),True)
    if age<4:course=(-121.,)
    elif age<8:course=(-121.,-106.,-91.)
    elif age<12:course=(-91.,-76.,-62.)
    elif age<16:course=(-64.,-52.)
    else:course=(-44.,)
    for i,dy in enumerate(course):
        tri(a+(6.-.44*i)*s,b+dy*s,ink)
    if age>=9:
        bx=a+26*s;by=b-43*s
        if age not in [13,14,15]:
            rect(bx,by,bx+41*s,by+24*s,(.329,.559,.479) if age not in [18,19] else gray)
        n=max(0,min(16,2+max(0,age-12)*2))
        text=d.get('label','').replace('\\n','\n')
        for i,row in enumerate(text[:n].split('\n')):
            if row:label(q,row,bx+4*s,by+(3+i*10)*s,white,8.04*s,.946,.051)
        if age>=14:
            n=1+max(0,age-15)*2
            for i,row in enumerate(d.get('aux','')[:n].split('\n')):
                if row:label(q,row,a+11*s,b+(24+13*i)*s,white,9.68*s,.947,.061)
def staff(d,f,x,y,s,gray,white,line,q):
    from telemetry import label
    phase=int(f-d.get('cue',1444))
    if phase<0:return
    for i,off in enumerate([-144,-64,16,99,167]):
        if phase<i//2:continue
        t=y+off*s
        line(x,t,x+(17 if i!=4 else 11)*s,t,white if i in [0,1,2]else gray,1.23)
    if phase>5:label(q,d.get('label','LO'),x,y-136*s,white,9.2*s,.931,.048)
    if phase>=6:
        clip=1+max(0,phase-8)*3
        for i,tx in enumerate(d.get('aux','')[:clip].split('\n')):
            if tx:label(q,tx,x,y+(24+12*i)*s,white,9.6*s,.927,.051)

def trace(rgb,d,info):
    """A mechanical rangefinder, dark glass, two telescoping diagonals and
    the small echo of a focus mark. The four anchors live in the set."""
    import numpy as np
    from telemetry import PALETTE,stroke
    f=info['frame']; t=f-d.get('cue',1438)
    a=d['amount'];mode=d['mode']
    if a<.001 or t<0 or mode==16:return
    h,w=rgb.shape[:2];s=w/1920.
    def at(el):return np.array((el['u']*1920.,el['v']*h/s))
    c=at(d);x,y=c
    def get(m):
        return next((el for el in info['fx'] if el['fx_type']=='survey' and el['mode']==m),None)
    def line(p,q,k=.969,col=None,amp=1.):
        stroke(rgb,np.array(p)*s,np.array(q)*s,col if col else (.858,.851,.852),k*s,a*amp)
    def square(cx,cy,r,k=.691,alpha=.859,cut=0.,col=None):
        for ex in [-1.,1.]:
            for ey in [-1.,1.]:
                orig=(cx+ex*r,cy+ey*r)
                line(orig,(cx+ex*cut,cy+ey*r),k,col,alpha)
                line(orig,(cx+ex*r,cy+ey*cut),k,col,alpha)
    def fill(cx,cy,r,col,alpha=1.):
        u,v=int(max(0,(cx-r)*s)),int(max(0,(cy-r)*s))
        p=rgb[v:round((cy+r)*s),u:round((cx+r)*s)]
        if p.size:p+=(np.asarray(col,'float32')-p)*a*alpha
    ink=PALETTE[1];green=PALETTE[2]
    if mode==14:
        z=d['width']*960.*d['scale']
        if t<2:return
        if t<11:square(x,y,z,2.94*d.get('weight',1.),.978)
        else:
            square(x,y,z*.796,.939,.87)
            u=x+32.;v=y-36.
            radius=z*(.907 if t<14 else 1.214)
            fill(u,v,radius,(.69,.684,.689),.431)
            if t<16:fill(u+.5*radius,v-.5*radius,radius*.49,(.046,.042,.044),.26)
            square(u,v,radius,.821,.884)
            if t>=15:
                fill(x+10,y-9,4.636,ink);square(x+10,y-9,7.351,.693,.81)
            if t>=16:
                for j in range(3):line((u+j*4-9,v-10),(u+j*4-7,v-13),1.114)
            if t>=17:
                fill(u+5,v-5,4.29,ink,.837)
            if t>=21:fill(u+radius,v-radius,2.,green,.943)
    if mode==15:
        head=get(6);base=get(16)
        if not head or not base:return
        left=(at(base)-c)*d['reach'];right=(at(head)-c)*d['extend']
        line(c,c+left,.96)
        if d['extend']>.0002:line(c,c+right,.982)
        r=d['width']*960.*d['scale']
        square(x,y,r,.649,.51 if t<14 else .317,r*.19)
        if t>3:fill(x,y,2.177,ink,.838)
        if 12<=t<14:fill(x,y+19.,2.37,ink,.527)
        if t>=4:
            v=c+left*(.783-.0143*t)
            ex=left/max(1,np.linalg.norm(left));ey=np.array((-ex[1],ex[0]))
            for j in [-1.,1.]:
                line(v-7.*ex+3.61*j*ey,v,.984,green if t>=11 else None)
    if mode==17:
        if t not in (0,1,4,6,7,9,12,13,14,15,16,17,18):return
        div=float(np.interp(t,[0,1,4,6,7,13,18],[29,26,-35,-17,-41,88,77]))
        dx=float(np.interp(t,[0,6,13,18],[19,5,-28,-43]))
        r=d['width']*960.*d['scale']
        line((x+dx-r,y+div),(x+dx+r,y+div),2.44)
        if t in (6,7):line((x+dx-r,y+div+67),(x+dx+r,y+div+67),1.449,None,.51)
