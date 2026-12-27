"""Horizontal shutter and lead-type registration for the street credit.
Valves for stretch, drag and the two type measures live on the credit Empty.
No cards, external plates or pixel sources are used.
"""
import numpy as np, cv2
from telemetry import glyph,stamp

def ramp(a,b,t):
    u=min(1.,max(0.,(t-a)/(b-a)))
    return u*u*(3.-2.*u)

def typeface(string,heavy,H,W,track):
    if not string:return np.zeros((H,W),np.float32)
    font='FiraSans-Bold' if heavy else 'FiraSans-Regular'
    mask=glyph(string,163,font,track*(.782 if heavy else 1.))
    i,j,w,h=cv2.boundingRect((mask>.151).astype('uint8'))
    return cv2.resize(mask[j:j+h,i:i+w],(W,H),interpolation=cv2.INTER_AREA)

def strips(t,heavy,h,w,track,press,drag,split,grain,f,s):
    A=max(round(w),1);H=max(round(h),1)
    source=typeface(t,heavy,H,A,track)
    gutter=round(38*s)
    plate=np.pad(source,((0,0),(gutter,gutter)))
    if not press and not drag and not split:return plate,gutter
    rng=np.random.default_rng((202606+f)*3+int(heavy))
    y,x=np.indices(plate.shape,dtype=np.float32)
    u=(x-gutter)/A;v=y/H
    # Progressive arrival, timed per letter. During the first exposure only
    # the last heavy stroke and the apex of the second letter catch the light.
    if not heavy and f<1518:
        q=np.clip(.721+(f-1512)*.266+np.cos((u-.303)*10.7)*.736-.388*v,0.,1.)
        plate*=q
    if heavy and f<1515:
        plate*=np.clip(np.cos(u*2*np.pi)*.61+.57*(f-1512)-.374+u*.611,0.,1.)
    if not heavy and 1515<=f<1518:
        edge=gutter+round(A*.195)
        # First D shears into a little open aperture, then locks in.
        z=plate[:,:edge]
        flap=typeface('N',False,H,edge-gutter,.01)
        z[:,gutter:]=np.maximum(z[:,gutter:]*.68,np.roll(flap,round((1516.7-f)*s*6),axis=1)*.97)
    if not heavy and 1518<=f<=1522:
        # The terminal E remains under the second shutter a beat longer.
        t1=.888-.094*ramp(1517,1520,f)
        pos=np.float32([0.,.167,.39,.592,t1,1.])
        tex=np.float32([0.,.19,.42,.63,.866,1.])
        coord=np.interp(u,pos,tex).astype('float32')
        plate=cv2.remap(plate,gutter+A*coord,y,cv2.INTER_LINEAR)*np.float32((u>=0.)&(u<=1.))
    if press or drag or split:
        db=rng.standard_normal((H,1),np.float32)
        grit=rng.standard_normal(plate.shape,np.float32)
        gradient=1. if heavy else np.clip(1.037-u*.279,0.,1.)
        slip=press*gradient*s
        if not heavy and f<1522:
            slip=slip*(1.-.887*ramp(1516,1519,f)*np.clip((u-.796)*12.,0.,1.))
        # Integrate two offset slits in the horizontal shutter. The rear
        # curtain changes direction as the camera starts accelerating.
        mist=plate*.0
        taps=15 if press+drag>6 else 7
        reverse=1 if heavy or f>1550 else -1
        for k in range(taps):
            q=(k+.5)/taps
            breadth=(q-.224)*1.81 if f<1569 else (q-.57)*1.15
            z=slip*(breadth+.073*db+.127*grit*(1.-q))*reverse
            if split:
                z=z+split*(.027*grit+.24*db+.787*(q-.43)*np.sin(u*37.+k*.162))*s*5.
            if drag:
                z=z+s*drag*(q*1.61-.683)*(.622+.268*u)
            mist+=cv2.remap(plate,np.float32(x-z),y,cv2.INTER_LINEAR)
        mist/=taps
        ink=min(.982,.101*press+.031*drag+split*.411)
        if heavy:ink*=.751 if f>=1520 else .55
        plate=(1.-ink)*plate+ink*mist*(1.+.54*ink)
        if drag and heavy:
            # Tapered right echoes end on a thin clean cap.
            for c,wgt in ((.683,.216),(1.345,.119),(1.924,.063)):
                plate+=np.roll(plate,round(c*drag*s),axis=1)*wgt*np.minimum(1.,drag*.22)
        if f<1525:
            lift=(.094*db+.407*grit+.076*rng.standard_normal((1,plate.shape[1]),np.float32))
            plate=plate*(1.+grain*lift)
            if not heavy and f<1519:plate*=np.clip(.644+.471*(f-1514)+.341*np.sin(13.*u+f),.311,.84)
    return np.clip(plate,0.,1.),gutter

def print_type(surface,p,x,y,amp,f,s):
    scale=max(.05,p.get('scale',1.))*s
    h=p['cap_height']*scale
    a=p['thin_width']*scale;b=p['bold_width']*scale
    gap=p['between']*scale
    left=x*s-.5*(a+b+gap)
    seed=p['smear'];q=p['pull'];drag=p['drag']
    track=p['tracking']
    for strong,t,w,dx in [(0,p['name_a'],a,0.),(1,p['name_b'],b,a+gap)]:
        if not t:continue
        if strong:
            press=seed*(.107 if f<=1519 else .34) if f<1569 else seed*.87+1.61*ramp(1569,1572,f)
            pull=q*.056
            art=drag
            weight=.994 if f>1513 else (3.79 if f==1512 else 1.377)
            noise=.314*q
        else:
            press=seed*(1.91 if f>=1571 else 1.)+2.14*ramp(1568,1572,f)
            pull=q
            art=0.
            weight=.987
            noise=min(1.,.51*q+.059*seed)
        mask,pad=strips(t,strong,h,w,track,press,art,pull,noise,f,scale)
        tint=(.998,.991,.982) if strong else (.964,.961,.95)
        stamp(surface,mask,left+dx-pad,y*s,tint,min(.987,amp*weight),'LC')
