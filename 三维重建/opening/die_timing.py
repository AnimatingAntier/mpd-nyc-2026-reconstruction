"""Title choreography in 24 fps. t=1 is the first frame of the prologue.
A full contact is held for a little over two seconds. Each entry, catch,
unlatch and return is measured separately for each die.
"""
from math import sin,cos,exp,pi
def ease(a,b,t):
    u=min(1.,max(.0,(t-a)/(b-a)))
    return u*u*(3.-2.*u)
def times(r,c):
    return (
        [(6.0,13.9,79.14,85.3),(7.11,14.6,78.16,85.01),(8.21,15.76,77.82,84.19),(9.12,16.5,77.37,83.69)],
        [(10.23,16.18,78.47,84.28),(10.81,17.78,77.79,83.97),(11.18,17.39,77.31,83.41),
         (11.88,18.56,76.7,83.04),(12.49,18.79,76.37,82.841),(12.87,19.31,75.9,82.32),
         (13.28,19.09,75.6,81.76),(13.31,20.27,75.21,81.44)],
        [(14.06,21.85,75.81,82.49),(15.03,22.71,75.34,81.87),
         (16.1,23.6,74.61,81.2),(16.74,24.11,73.83,80.76)]
    )[r][c]
def motion(r,c,t):
    a,b,z,d=times(r,c)
    out=t>z
    p=ease(a,b,t)*ease(d,z,t)
    # Cam, latch and counterweight. Overshoot on impact decays rapidly.
    tr=t-b
    kick=(sin(2.023*tr)*exp(-.811*tr) if .0<tr<6. else .0)
    k=max(.0,min(1.,1.-p))
    q=k**1.32
    n=1. if (r+c)%2 else -1.
    drift=-1. if r==1 else 1.
    dir=(-1. if out else 1.)
    if r==0:
        angles=(-1.227*dir*q+.068*kick,n*.41*q,-n*.109*q)
    elif r==1:
        angles=(n*.394*q,n*(1.417*q*dir-.094*kick),.111*dir*q)
    else:
        angles=(1.369*q*dir-.101*kick,n*.313*q,.099*n*q)
    # The transfer bed also moves. Its translation is independent of
    # rotation about the shaft and is recorded from Blender at print time.
    dx=drift*dir*q*(34.+8.1*(c%4))+kick*1.9*n
    dy=(r-1.)*k*(29.+9.*(c%3))+kick*2.01*dir
    dz=k*(9.+2.1*c)+kick*2.9
    engaged=ease(.023,.584,p)
    return p,(dx,dy,dz),angles,engaged
