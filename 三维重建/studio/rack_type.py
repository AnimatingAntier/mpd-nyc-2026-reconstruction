"""The six successive strikes of the small title, then the lead of the large M.
These are vector constructions in 1920-gate units. Rendering is at 3840.
"""
import numpy as np,cv2
from lockup import apply

def engrave(dst,f,letters,ed,knobs):
    if f<1586:return
    # This local die includes extra clearance for the serrated S and the
    # overrun on the right of the white line.
    plate=np.zeros((392,1224),np.uint8)
    ox,oy=534,211
    def point(x,y):return (int(round(2*(x-ox))),int(round(2*(y-oy))))
    def cut(pts,c=255):
        cv2.fillPoly(plate,[np.array([point(x,y) for x,y in pts],np.int32)],int(c),cv2.LINE_AA)
    def line(p,q,w,c=255):cv2.line(plate,point(*p),point(*q),int(c),int(round(w*2)),cv2.LINE_AA)
    def box(x,y,w,h,c=255):cv2.rectangle(plate,point(x,y),point(x+w,y+h),int(c),-1,cv2.LINE_AA)
    def arc(x,y,r,a,b,t,c=255):
        cv2.ellipse(plate,point(x,y),(round(r*2),round(r*2)),0.,a,b,int(c),max(1,round(2*t)),cv2.LINE_AA)
    def blot(x,y,w,h,seed,amount=.98):
        x0,y0=point(x,y)
        a=plate[y0:y0+h*2,x0:x0+w*2]
        if not a.size:return
        rng=np.random.default_rng(seed)
        yy,xx=np.mgrid[:a.shape[0],:a.shape[1]].astype(np.float32)
        jitter=float(amount)*knobs.get('jitter',1.)
        xx+=jitter*(rng.normal(0.,1.25,a.shape)+rng.normal(0.,1.67,(a.shape[0],1)))
        yy+=jitter*rng.normal(0.,1.45,a.shape)
        d=cv2.remap(a,xx,yy,cv2.INTER_LINEAR)
        np.maximum(np.uint8(a*.852),d,out=a)
    def press(control,gain=1.):
        x,y=control.get('shift_x',0.),control.get('shift_y',0.)
        x+=(control.get('u',.5)-.5)*3840;y+=(control.get('v',.5)-.5)*1734
        sx=control.get('magnify',1.)*control.get('stretch_x',1.)
        sy=control.get('magnify',1.)*control.get('stretch_y',1.)
        apply(dst,plate,ox*2+x,oy*2+y,gain*control['amount'],(sx,sy),control.get('spin',0.))
        plate.fill(0)
    # Large first stem. It is the only stroke in the main lettering
    # already visible at the cut. All other letters start on the next shot.
    stem=letters.get(0)
    if stem:
        t=f-round(stem.get('time_offset',0.))
        if 1590<=t<=1593:
            i=0 if t<1592 else (4 if t==1592 else 3)
            cut([(591+i,241),(611+i,272),(611+i,330),(591+i,330)])
            if t==1593:
                cut([(594,241),(615,241),(650,296),(640,311),(607,266)])
                cut([(611,265),(625,288),(619,311),(611,315)],167)
                cut([(575,261),(595,258),(595,270),(575,268)],248)
            press(stem)
    t=f-round(ed.get('time_offset',0.))
    grid=knobs.get('register',1.)
    if 1590<=t<=1593:
        for a,b in [((688,254),(701,254)),((701,254),(701,267)),((701,267),(688,267)),((688,267),(688,254))]:
            line(a,b,.49,61)
        box(693.6,259.3,2.,2.,186)
        if t<=1591:line((605,246),(606,246),.81,159)
        if t>=1592:
            cut([(567,305),(589,305),(594,313),(594,322),(581,319)],197)
            cut([(646,305),(679,305),(687,312),(668,322),(652,318)],91)
            blot(555,298,142,32,649+t,2.85)
            plate[:]=cv2.GaussianBlur(plate,(0,0),2.57)
        press(ed,grid)
    if not 1586<=t<=1591:return
    ox,oy=685,431
    rng=np.random.default_rng(18627+t)
    lead=3 if t in (1589,1590) else 0
    def serif(x,y):
        cut([(x,y+4),(x+10,y+4),(x+10,y),(x+17,y),(x+26,y+14),
             (x+26,y+5),(x+47,y+5),(x+39,y+14),(x+31,y+13),
             (x+25,y+24),(x+14,y+10),(x+14,y+29),(x+8,y+29),(x+8,y+14)])
    def bowl(x,y):
        arc(x,y,9.,-89,90,5.7)
        arc(x+4.,y+19,10.,12,166,5.5)
    def flake(x,y,opacity=255):
        cut([(x,y+3),(x+22,y+3),(x+22,y+6),(x+31,y+6),(x+31,y+2),(x+50,y+2),
             (x+42,y+11),(x+13,y+14),(x+5,y+10)],opacity)
        cut([(x+28,y+12),(x+41,y+11),(x+48,y+21),(x+68,y+21),(x+64,y+26),(x+30,y+25)],int(.7*opacity))
    def letter_s(px,py):
        # Two disconnected strokes of the rubbed-through terminal.
        arc(px,py+8.,7.6,-207,17,5.72)
        line((px-5,py+6),(px-1,py+10),5.)
        line((px,py+20),(px+6,py+24),6.25)
        arc(px,py+25.,8.55,-6,135,6.21)
        line((px-10,py+31),(px-6,py+29),5.7)
        blot(px-17,py-7,36,49,t,1.739)
    if t<=1590:
        if t<=1588:serif(863,490)
        if t<=1587:
            cut([(890,508),(925,513),(934,510),(934,516),(894,516)])
            if t==1586:box(955,511,13,4,108)
            else:flake(926,491)
        else:
            serif(763,490)
            flake(983,491,208)
        x=849+lead
        box(x,537,5.2,25.2)
        arc(x+9.5,537.7,4.,-16,111,2.54)
        box(x+22.,550.,13.9,5.15)
        cut([(x+32,521),(x+46,530),(x+39,541),(x+23,531)])
        letter_s(x+77,521)
        if t==1590:
            line((914,531),(914,549),5.3);arc(906,548,7,2,83,5.3)
            line((880,545),(880,560),.66,191)
        if 1588<=t<=1590:
            stop={1588:1033,1589:1027,1590:1022}[t]
            cut([(780,497),(814,497),(890,496),(974,494),(stop,494),
                  (stop-9,508),(975,509),(899,512),(791,512),(780,507)])
            box(774,497,stop-783,2.3,222)
            for j in range(10):
                y=496+j*1.8;step=int(rng.integers(11,83));x=774+(j*91)%211
                line((x,y),(x+step,y-.25),.55,226)
            if t==1590:bowl(1029.,495.)
    else:
        serif(874,491)
        flake(947,492,226);bowl(925,495)
        box(865,527,5.1,25.2);arc(875,540,7.5,-105,102,5.8)
        box(888,535,9.,26.);box(892,556,14.,6.)
        box(891,522,1.,46.)
        box(923,534,5.,17.);arc(918,550,7.,-22,107,6.)
        letter_s(944,528)
        box(933,560,19.,4.,165)
        blot(912,552,48,25,t,3.01)
    blot(740,484,318,37,758+t,.631)
    plate[:]=cv2.GaussianBlur(plate,(0,0),.91)
    press(ed,knobs.get('precursor',1.)*.961)
