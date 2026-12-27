"""Independent registration of the date, cross hairs and three travelling stops.

Y (in units of half a UHD pixel pair from the gate) and the face width of the
travelling stops are keyed in Blender. A constant time offset on the parent
moves the entire phrase. Individual key edits are applied in the scene clock.
"""
SIZES=(10.,10.85,13.14,14.76,14.05,11.84,10.)
BOUNCE=[
 (1612, 745.,None,None),(1613,708.,None,None),(1614,694.,None,None),
 (1615,695.,None,None),(1616,702.,745.,None),(1617,708.,708.,None),
 (1618,711.,694.,None),(1619,711.,695.,None),(1620,745.,None,None),
 (1621,695.,None,None),(1622,711.,694.,None),(1623,707.,711.,694.),
 (1624,708.,708.,708.),(1625,708.,708.,710.),(1626,708.,708.,708.)]
def table(i,f):
    if f<1612:return None
    if f>1626:return 708.
    return BOUNCE[f-1612][i+1]

def wid(i,f):
    j=f-1624-i*2
    return SIZES[j] if 0<=j<len(SIZES) else 10.

def dots():
    from rig import board
    for i in range(3):
        frames=range(1611,1628)
        board('33.%d  /  止点 %d'%(i+1,i+1),'punch',.5,.5,ordinal=i,shift_x=0.,shift_y=0.,
              spin=0.,magnify=1.,time_offset=0.,lift=1.,
              bounce=[(f,2.*((table(i,f) or 745.)-708.))for f in frames],
              face=[(f,2.*wid(i,f))for f in range(1623+i*2,1632+i*2)],
              contact=[(f,1. if table(i,f)!=None else 0.)for f in frames])

def expose(dst,f,d,key,children):
    import numpy as np,cv2
    from lockup import date_ink,apply,line,rect,schedule
    g=f-round(d.get('time_offset',.0))
    n=schedule(g)
    if n<1607 or d['amount']<=0:return
    a=np.zeros((386,901),np.uint8)
    if key in ('date','year'):
        date=key=='date'
        mask,_,_,w,h=date_ink(d['body'],166 if date else 99,40)
        # A pair of blades closes towards 12 o'clock. The numerals come from
        # opposite sides of the gate. The type continues moving behind each blade.
        x=58 if date else 696
        if n<1624:
            lo=float(np.interp(n,[1607,1608,1609,1610,1611,1612,1613,1614,1615,1616,1618,1623],
                               [4.,7.3,10.4,12.4,14.,16.,17.,18.,18.9,19.3,20.,20.]))
            dy=int(round(40-2.*lo))
            l=round(mask.shape[1]*(.68 if date else .50))
            apply(a,mask[dy:,:l],x,91)
            apply(a,mask[:-dy or None,l:],x+l,98+dy)
            a[:92]=0
            a[141:]=0
            if n==1623:
                a.fill(0)
                apply(a,mask[:,:l],x,93)
                apply(a,mask[:,l:],x+l,96)
        else:apply(a,mask,x,94)
    elif key=='leader':
        if n>=1614:
            x2=581 if n>=1624 else 556 if n>=1623 or n==1619 else 374
            line(a,337,114,x2,114,3)
        for i,x in enumerate((313,604)):
            if not i:
                rot=[-25,15,11,5,3,0][min(5,n-1607)]if n<=1613 else 15 if n==1619 else 0
                box=(1608<=n<=1612 or n==1619)
                k={1607:1.48,1608:1.415,1609:1.201,1610:1.112,1611:1.031,1619:1.423}.get(n,1.)
            else:
                if n<1609:continue
                rot=[2,4,16,23,47,-23,-15,-7,-2,0][min(9,n-1609)]
                box=1615<=n<=1619
                k={1609:.353,1610:.681,1611:.914,1612:1.247,1613:1.442,1614:1.342,1615:1.174,1616:1.052}.get(n,1.)
            q=np.zeros((120,120),np.uint8)
            if box:cv2.rectangle(q,(41,41),(79,79),255,3,cv2.LINE_AA)
            line(q,49,49,71,71,3)
            if not i or n>=1611:
                l=round(float(np.interp(n,[1611,1612,1613,1614,1615],[3.,5.,8.,11.,11.])))if i else 11
                line(q,60-l,60+l,60+l,60-l,3)
            apply(a,q,x-60*k,114.-60*k,1.,(k,k),rot)
    elif key=='ellipsis':
        for i,x in enumerate((380.5,460.5,540.5)):
            h=children.get(i,{})
            t=g-round(h.get('time_offset',.0))
            y=table(i,t)
            live=h.get('contact',float(y!=None)) if f==t else float(y!=None)
            if live<=.01:continue
            dt=2.*((y or 745.)-708.)
            r=2.*wid(i,t)
            if h:
                dt+=h['bounce']-2.*((table(i,f) or 745.)-708.)
                r+=h['face']-2.*wid(i,f)
            sz=r*h.get('magnify',1.)
            xx=x+h.get('shift_x',0.)+3840*(h.get('u',.5)-.5)
            yy=205.+h.get('lift',1.)*dt+h.get('shift_y',0.)+1734*(h.get('v',.5)-.5)
            p=np.zeros((80,80),np.uint8)
            rect(p,30,30,20,20,255)
            if sz>0.:
                s=sz/20.
                apply(a,p,xx-s*40,yy-s*40,live*h.get('amount',1.),(s,s),h.get('spin',.0))
    apply(dst,a,1440+d['shift_x']+(d['u']-.5)*3840,1211+d['shift_y']+(d['v']-.5)*1734,
          d['amount'],(d['magnify'],d['magnify']),d['spin'])
