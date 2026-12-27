"""Screened intermediate type. Printed on each glyph's own adjustable bed.
The drum is quantised by pitch before its two adjacent impressions are exposed.
"""
import numpy as np
import cv2

def coarse(image,pitch,step,rng):
    h,w=image.shape
    m=cv2.resize(image,(round(w/(pitch*2)),round(h/(step*2))),interpolation=cv2.INTER_AREA)
    m=np.uint8(np.clip(m*rng.uniform(.824,1.54,m.shape),0,255))
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_NEAREST)

def screen(tile,x,y,n,i,pitch,amount=1.,step=None,hold=.31,ghost=.25,attack=1.):
    if not amount:return
    x,y=round(x*2),round(y*2)
    frame=tile[y-27:y+239,x-41:x+236]
    rng=np.random.default_rng(i*127+n*7+1321)
    h,w=frame.shape
    Y,X=np.mgrid[:h,:w].astype('f')
    scan=.86+.125*np.sin(.908*X+.045*Y)+.12*np.cos(1.613*Y+.16*X)
    # The seven teeth mesh in a slightly offset phase, so the first impression
    # overruns on one side and the second picks up weakly underneath.
    dy=step or pitch
    mask=coarse(frame,pitch,dy,rng)
    pattern=coarse(frame,pitch*.823,dy*.987,rng)
    aux=cv2.dilate(frame,cv2.getStructuringElement(cv2.MORPH_RECT,(3,3)))
    cov=np.maximum(mask,pattern*.515)
    ink=np.maximum(cov*.923,frame*hold)
    ink=np.maximum(ink,np.roll(cov,(0,-4),axis=(0,1))*.71)
    ink=np.maximum(ink,np.roll(aux,(-1,6),axis=(0,1))*.767)
    strip=rng.normal(0.,1.79,(h,1)).astype('f')
    pos=X+.971*strip+np.sin(Y*.383)
    low=cv2.remap(ink.astype('f'),pos,Y+.73*np.sin(X*1.27),cv2.INTER_LINEAR)
    s=rng.uniform(.877,1.12,(h,1))
    out=(ink*.812+low*.212)*scan*s
    out=np.maximum(out,ghost*np.roll(out,(2,-7),axis=(0,1)))
    if attack<1.:
        dwell=np.mod((Y+3.)/(2*dy),1.)
        out*=np.where(dwell>attack,.157,1.)
    a=min(1.,amount)
    frame[:]=np.uint8(np.clip(out*a+frame*(1.-a),0,255))

def arrival(tile,x,y,n,i,charge,jit,ghost):
    if not jit:return
    r=np.random.default_rng(331*i+n*3)
    if i==16:
        if n in (1610,1611,1612):
            screen(tile,x,y,n,i,1.45,.36*jit,step=1.61,hold=.61,ghost=.12*ghost)
        return
    if i==17:
        if n in (1610,1611,1612):
            screen(tile,x,y,n,i,1.39,.57*jit,step=1.46,hold=.67,ghost=.15*ghost)
        return
    if i==18:
        if n>=1611 and n<1623:
            screen(tile,x,y,n,i,1.41,(.793 if n<1616 else .473 if n<=1618 else .17)*jit,1.32,.8,.27*ghost)
        return
    # Right-hand letters break in on their own teeth. A second strike is still
    # visible while the neighbouring letter is finding its final position.
    if charge>=3 and not (i==20 and charge<=4):return
    if charge<0:return
    pitch=4.29 if i==22 or i==21 and n<1620 else 3.62 if i==19 else 3.23
    z=3.66 if i!=19 else 3.03
    mix=np.interp(charge,[0,1,2,3,4],[1.,.996,.749,.575,.501])
    screen(tile,x,y,n,i,pitch,mix*jit,z,.853,.462*ghost)
    X0,Y0=round(x*2),round(y*2)
    p=tile[Y0-14:Y0+130,X0-24:X0+145]
    h,w=p.shape
    a=p.copy()
    if charge==0:
        if i==20:
            s=np.maximum(np.roll(p,5,axis=1),np.roll(p,-6,axis=1))
            p[:]=np.uint8(np.maximum(p*.45,s*.42))
            p[17:26]=np.maximum(p[17:26],a[17:26])
            p[101:110]=np.maximum(p[101:110],a[101:110])
        if i==21:
            p[:]=np.uint8(np.minimum(255,p*r.uniform(.011,.236,(h,1))))
            return
        if i==22:
            p[:]=np.uint8(p*.56)
    rows=[]
    for j in range(0,h,2):
        roll=r.integers(-2,3)
        if r.random()<.119:roll+=r.integers(-5,7)
        p[j:j+2]=np.roll(p[j:j+2],roll,axis=1)
        if charge==0 and i in (19,20) and r.random()<.36:rows+=[j]
    if i==19 and charge==0:
        rows.extend(range(59,134))
    if i==20 and charge==0:
        rows.extend(range(29,47));rows.extend(range(78,99))
    if i==21 and charge==1:
        rows.extend(range(35,49));rows.extend(range(91,98))
    if rows:
        p[rows]=np.uint8(p[rows]*.107)
    if charge==1 and i==21:
        p[:,72:]=np.uint8(p[:,72:]*.5)
    if charge==1 and i==19:
        p[60:]=np.uint8(p[60:]*.283)
    if charge>=1:
        p[:]=np.maximum(p,(a*(.299 if charge==1 else .734)).astype('B'))
    if i in (19,20) and charge>=2:
        p[:]=np.maximum(p,np.roll(a,2,axis=1))
    if i==19 and charge==0:
        p.fill(0)
        for x1,y1 in ((3,5),(30,1),(11,17),(21,17)):
            p[14+2*y1:25+2*y1,24+2*x1:39+2*x1]=203
        p[::4]=np.uint8(.5*p[::4])
def dissolve(tile,x,y,n,i,exposure,k):
    if k<=0.:return
    h,w=tile.shape
    u,v=round(x*2),round(y*2)
    p=tile[max(0,v-46):min(h,v+231),max(0,u-103):min(w,u+244)]
    h,w=p.shape
    a=p.copy()
    rng=np.random.default_rng(1341+n+i)
    dy,dx=np.mgrid[:h,:w].astype('f')
    m=rng.normal(0.,3.46,(h,1)).astype('f')+3.32*np.sin(.21*dy+.041*dx)
    b=cv2.remap(p,dx+k*m,dy+k*(np.cos(dx*.514)*3.31+np.sin(dy*.336)*2.61),cv2.INTER_LINEAR)
    c=cv2.GaussianBlur(b,(17,11),3.27)
    z=np.maximum(.78*b,c)*rng.uniform(.682,1.24,b.shape)
    z=np.maximum(z,np.roll(c,(-3,-9),axis=(0,1))*.691*exposure)
    z=np.maximum(z,np.roll(c,(11,5),axis=(0,1))*.643*exposure)
    p[:]=np.uint8(np.clip(z,0,255))
