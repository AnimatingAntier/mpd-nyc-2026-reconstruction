"""02 / The three pickups are attached to the cabinet empties.
A second circuit scans the same walking / standing strokes as the lamps.
Aperture, line hold, horizontal drag and timing are independently adjustable.
All coordinates below are fractions of one projected glass, not video crops.
"""
import cv2
import numpy as np
from walk_body import smooth as S
from walk_pickup import readout as drags

def lens(y,z,d,f):
    from film import blur,resize,clip
    amp=d['amount']
    h,w=y.shape;s=w/1920.
    a=min(w,1440);b=round(h*a/w)
    sub=resize(y,a,b,cv2.INTER_AREA)
    v,u=np.ogrid[0:1:b*1j,0:1:a*1j]
    v=v.astype('f');u=u.astype('f')
    # Rear banks recede diagonally into a haze, while the hinges remain crisp.
    west=clip((.218-u)*4.78)**1.33
    east=clip((u-.597)*2.27)**1.61
    defocus=clip(west*(.387+.381*v)+east*.481+.329*clip((v-.717)*4.))
    soft=blur(sub,max(.55,a*d['feather']*.679))
    detail=sub-soft
    y-=resize(detail*defocus*d['soft']*2.644,w,h)
    # Illumination in the lens is driven only by the generated frame.
    g=np.maximum(sub-.322,0.)
    b1=blur(g,a*.00761);b2=blur(g,a*.03844)
    fog=.043*np.exp(-((u-.219)/.264)**2-((v-.754)/.421)**2)
    veil=.152*b1+.449*b2+fog*(.187+b2*1.72)
    dark=clip((v-.442)*2.6)*clip((u-.321)*3.4)
    ghost=blur(g,a*.011)
    top_left=np.exp(-((u-.079)/.213)**2-((v-.171)/.309)**2)
    veil+=.017*top_left+.084*ghost
    correction=amp*d['hot']*veil*(.954-.733*sub)-.229*dark*sub
    # Flare is scattered toward the open end of the gallery. The dark
    # vanes mask the vertical return under the central set of lamps.
    wash=clip((.253-u)*5.4)*clip((v-.318)*2.36)
    source=blur(np.maximum(sub-.084,.0),a*.047)
    back=clip((v-.404)*3.1)*np.exp(-((u-.392)/.189)**2)
    correction+=wash*(.168*source+.319*b1+.004*amp)*(.913-.667*sub)
    correction+=top_left*(.019+amp*.0167)*clip(1.-sub*1.7)
    correction+=back*(.062*source+.037*b2)*(.852-.4*sub)
    correction-=.34*sub*clip((u-.328)*7.1)*clip((v-.703)*7.51)
    # Veiling glare in the open left rail is diffuse, while the return
    # apertures are shielded by the drum below eye level.
    correction-=.091*sub*clip((v-.422)*2.95)*clip((u-.044)*5.7)*clip((.636-u)*6.1)
    correction+=.14*b1*(.313+.687*amp)
    # Lift high spatial frequencies in the rollers before scattering the
    # highlights. The tiny edge roll-off is relative to the camera gate.
    correction+=.069*detail*clip(1.-v*1.7)
    correction-=.015*clip((u-.163)*8.)*clip((.63-v)*4.7)*clip((sub-.013)*6.21)
    y+=resize(correction,w,h)
    y+=.171*(blur(y,.00069*w)-y)
    roll=d.get('rolloff',.081)
    y*=1.-roll*clip((y-.42)*2.03)
    # The flare attenuates as the last lamps swing away.
    linger=1.-(.071*S(94.,102.,f)+.021*S(104.,109.,f))
    y*=linger
    y*=1.-.136*S(89.,99.,f)*resize(clip((u-.271)*4.)*clip((v-.778)*4.71),w,h)
    # A split strip behind the drum catches only the small high-value
    # reflections under the left row. Restore contrast locally after
    # diffusion, then protect the highlights at the output shoulder.
    left=clip((.317-u)*6.8);right=clip((u-.471)*6.35)
    lower=clip((v-.333)*3.83)
    lit=S(82.,97.,f); end=S(96.,109.,f)
    c=resize(left*lower,w,h)
    r=resize(right*lower,w,h)
    lift=resize((1.-right)*lower,w,h)
    hif=clip((y-.41)*2.63)
    y+=resize(detail*((.042+.192*lit)*left+.34*end*lower*(1.-right)),w,h)
    y+=hif*(.051*c+.038*lift+.046*(1.-lit)+.071*r)
    y+=.047*lift*clip(y-.32)
    y-=r*np.minimum(np.maximum(y*.397,.0),.119)*(1.-hif)
    y-=.007*clip((y-.007)*43.)*(1.-hif)
    y+=.034*clip((.084-y)*11.)*lift*lit
    y-=.671*np.maximum(y-.875,.0)
    y+=.219*c*(blur(y,.00137*w)-y)
    y+=resize(.513*left*lower*b2+.013*left*(1.-lower)+.052*(1.-right)*lower*b1,w,h)*(.871-.597*y)
