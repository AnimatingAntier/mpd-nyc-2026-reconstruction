"""Proportions for the lifted arm, in statue space. Z is height in metres.
Adjust wrist, forearm and elbow independently on the cast itself in Blender.
The rails and the thumb are sweeps of closed sections, in torch space.
"""
import numpy as np
from liberty_crown import extrude,polyline,grid,rad,formkey,forge,transit
RIGHT_ARM=[
    # x, y, z, depth, radius across
    (-2.48,0.42,-1.631,0.88,0.86),
    (-3.2433,0.36,-0.381,1.1223,1.1205),
    (-3.5834,0.194,0.469,1.0491,1.0567),
    (-3.9139,-0.019,1.087,1.0084,0.9917),
    (-4.2115,-0.163,1.631,0.94,0.9225),
    (-4.5185,-0.265,2.239,0.8779,0.855),
    (-4.8279,-0.411,2.881,0.8322,0.8024),
    (-5.045,-0.65,3.357,0.7926,0.7418),
    (-5.2264,-0.915,3.781,0.7201,0.6683),
    (-5.4047,-1.087,4.127,0.6733,0.6177),
    (-5.6294,-1.294,4.571,0.5935,0.5494),
    (-5.8132,-1.556,4.947,0.5721,0.4985),
    (-6.0294,-1.74,5.367,0.5271,0.4784),
    (-6.2613,-1.816,5.81,0.5134,0.4743),
    (-6.4442,-1.813,6.138,0.5296,0.4745),
    (-6.6937,-1.801,6.49,0.4083,0.3793),
    (-6.861,-1.757,6.791,0.265,0.251),
    (-6.946,-1.73,6.974,0.086,0.073)]
def cast_arm(sp,material,p):
    # Transport each oval section, then model the dorsal ridge, the radial
    # tendon and the soft groove between the two bones of the wrist.
    def shape(delta=0.,level=0.,length=1.):
        pts=np.array(sp,dtype=float)
        pts[:,3:5]*=(1.+delta*np.exp(-((pts[:,2:3]-level)/length)**2))
        a=extrude(pts,(0,-1,0),152,89,rad(24),.0051,7)
        spine=polyline(pts,152)[:,None,:3]
        disp=a-spine
        turn=np.linspace(0,np.pi*2,89,endpoint=False)[None,:]+np.linspace(0.,rad(24),152)[:,None]
        def sector(phi,width):
            return np.exp(-2*(1.-np.cos(turn-phi))/width**2)
        z=spine[:,:,2]
        wrist=np.exp(-((z-5.41)/.98)**2)
        muscle=np.exp(-((z-3.04)/1.53)**2)
        ridges=.034*sector(-.46-.11*(z-5.),.17)*wrist-.018*sector(-.79,.158)*wrist
        ridges+=.024*sector(.48,.19)*wrist+.036*sector(.44+.173*(z-2.8),.48)*muscle
        ridges-=.023*sector(1.18,.281)*muscle+.009*sector(-.049,.21)*muscle
        return a+disp*ridges[...,None]
    v=shape()
    q=grid('Arm • repoussé',v,material,p,close=True)
    q.shape_key_add(name='Raised arm  /  举臂')
    for label,amp,mid,w in [('Wrist  /  腕围',.19,5.42,.884),
                           ('Forearm  /  小臂宽度',.242,3.59,1.349),
                           ('Elbow  /  袖口上臂',.208,1.814,1.077)]:
        formkey(q,label,v,shape(amp,mid,w)-v)
    forge(q,.0063,.057,2)
    return q,v
# The folds of the flame are closed, non-circular sections. Each row is
# height, centre, half span, depth offset and half thickness, in metres.
TONGUES=(
 ((.20,-.26,.537,.081,.496),(.62,-.31,.881,.086,.637),(1.01,-.34,.988,.055,.71),
  (1.48,-.39,.77,.043,.613),(1.99,-.409,.342,.006,.453),(2.123,-.398,.176,.0,.267),
  (2.247,-.349,.087,-.01,.154),(2.304,-.332,.026,-.019,.048)),
 ((.263,-.173,.433,-.05,.411),(.704,.024,.523,-.081,.618),(.977,.069,.50,-.129,.638),
  (1.414,.094,.437,-.202,.476),(1.826,.147,.348,-.23,.417),(2.013,.193,.328,-.241,.312),
  (2.226,.231,.351,-.237,.32),(2.356,.298,.336,-.213,.274),(2.572,.397,.31,-.179,.213),
  (2.788,.513,.232,-.17,.196),(2.994,.611,.157,-.144,.163),(3.166,.649,.126,-.142,.123),
  (3.416,.691,.092,-.117,.094),(3.551,.702,.069,-.099,.08),(3.646,.683,.041,-.08,.042),
  (3.706,.633,.011,-.061,.013)),
 ((.416,-.801,.399,.042,.319),(.805,-1.097,.381,.018,.42),(1.042,-1.147,.424,-.032,.43),
  (1.366,-1.163,.413,-.051,.393),(1.581,-1.114,.391,-.053,.357),(1.813,-1.03,.324,-.081,.301),
  (2.009,-.942,.267,-.098,.243),(2.232,-.886,.149,-.107,.154),(2.352,-.831,.087,-.106,.097),
  (2.455,-.801,.029,-.091,.046),(2.471,-.793,.013,-.086,.021)),
 ((.422,-.418,.43,-.512,.249),(.958,-.469,.439,-.607,.33),(1.413,-.522,.354,-.611,.341),
  (1.731,-.412,.311,-.726,.284),(1.963,-.211,.196,-.658,.182),(2.065,-.107,.139,-.566,.151),
  (2.154,-.071,.046,-.487,.102),(2.208,-.011,.018,-.442,.039)))
def copper_fire(p,material,groove):
    from liberty_crown import profiles,curve
    a=rad(14.13)
    for j,sp in enumerate(TONGUES):
        z,t=np.mgrid[sp[0][0]:sp[-1][0]:107j,0.:1.:97j]
        z,t=z[:,:-1],t[:,:-1]*2*np.pi
        cx,w,cy,h=profiles(sp,z)
        theta=t+.51*np.sin(z*1.82+j*.51)
        d=1.-.038*np.cos(theta*5+z*.42)-.023*np.sin(theta*3.-z*2.47)
        x=cx+w*np.cos(t)*d
        y=cy+h*np.sin(t)*d-.074*w*np.exp(-((np.sin(theta-.62))/.19)**2)
        lift=z+.032*w*np.sin(t*3.01+z*2.)
        v=np.stack([np.cos(a)*x+np.sin(a)*lift,y,np.cos(a)*lift-np.sin(a)*x],-1)
        obj=grid('Flame leaf %02d'%(j+1),v,material,p,close=True)
        forge(obj,.007,.113)
        curve('Fold',v[8:-8,70+j],.0062,groove,p,res=1)
    return p
def hand_lighting(arm,torch,restrict,beam_on,lights):
    from liberty_crown import area
    lights(('Upper arm contour','Sleeve at wrist','Arm edge east'),.486)
    lights(('Nail light','Palm glint','Slide along thumb','Thumb return'),.43)
    lights(('Arm bounce','Cuff uplight','Sleeve contour'),.712)
    lights(('Stem • fine vertical','Lantern • eastern rim','Basket rim'),2.41)
    lights(('Fingertip edge',),1.71)
    lights(('Grille right','Grille left','Basket • thin'),.764)
    lights(('Edge • thumb and thenar',),.347)
    core=restrict('Radius',[o for o in arm.children_recursive if o.name.startswith('Arm •')])
    beam_on(area('Long soft return',(-5.429,-4.12,4.24),(-5.342,-.736,3.579),6.4,1.44,3.46),core)
    thumb=restrict('First metacarpal',[o for o in torch.children_recursive if o.name.startswith('Thumb ')])
    beam_on(area('Thumb • grazed from below',(-7.046,-2.673,5.085),(-7.217,-2.366,6.54),4.79,.704,.111),thumb)
    edge=restrict('First knuckle',[o for o in torch.children_recursive if o.name.startswith(('Finger casting','Nail')) and o.parent.name.startswith('Forefinger')])
    beam_on(area('Knuckle rim',(-9.16,-.771,6.62),(-7.88,-1.71,6.574),19.4,.137,.246),edge)
    glint=restrict('Thenar ridge',[o for o in torch.children_recursive if o.name.startswith('Thenar')])
    beam_on(area('Fine edge at palm',(-5.416,.291,7.312),(-6.615,-1.727,6.229),83.,.037,.941),glint)
    details=restrict('Ferrule and raised flutes',[o for o in torch.children_recursive if o.name.startswith(('Pedestal ring','Flute bead','Fluted stop','Vertical flute','Fluted pedestal','Inner cove'))])
    beam_on(area('Ferrule • along the handle',(-8.466,-2.551,4.032),(-6.421,-2.099,4.61),99.,.087,1.931),details)
    beam_on(area('Flutes • under the hood',(-5.344,-1.99,7.267),(-7.02,-1.828,7.61),54.,.091,.3),details)
