"""Editable rail, pivot and counterweighted arm of the east light.
World-space keys use source frame numbers, with continuous curve handles.
"""
from rig import scale,rotate,loc
from math import degrees,hypot,atan2
# source frame, yaw, elevation, visible width, principal point u,v, focus distance
WIDE_TRACK=[
    (1511,0,-3.4328419,30.5942065,0.7022183,0.6761565,41.82162),
    (1516,0,-3.4328419,31.0968652,0.6997522,0.6784179,42.4714973),
    (1521,0,-3.4328419,31.5534883,0.6976568,0.680429,43.1602409),
    (1526,0,-3.4328419,31.9729097,0.695821,0.6822139,43.7357972),
    (1531,0,-3.4328419,32.3703125,0.6941723,0.6837919,44.2073835),
    (1536,0,-3.4328419,32.7464143,0.6927201,0.6852806,44.8239851),
    (1541,0,-3.4328419,33.0970011,0.6914226,0.6866761,45.3091601),
    (1546,0,-3.4328419,33.4313036,0.6902419,0.6880185,45.8252627),
    (1551,0,-3.4328419,33.7565188,0.6891436,0.6892175,46.3009701),
    (1556,0,-3.4328419,34.0708433,0.6881203,0.6903959,46.7613245),
    (1561,0,-3.4328419,34.3731504,0.6871707,0.6915243,47.1976017),
    (1566,0,-3.4328419,34.6954995,0.6862441,0.692531,47.8262041),
    (1570,0,-3.4328419,34.8640805,0.6856828,0.6932525,48.7013072),
    (1572,0,-3.4328419,35.0608229,0.6850999,0.6939047,49.3004219),
    (1573,0,-3.4328419,35.2732423,0.6844654,0.6946098,49.7929328),
    (1574,0,-3.4328419,35.6885241,0.6832224,0.6959848,50.4657034),
    (1575,0,-3.4328419,36.3481306,0.6812795,0.6981418,51.2272949)]
# Point of suspension, relative to the pole. The connecting arm follows
# this trajectory, including the foreshortening as the lamp swings away.
SWING=[
    (1511,-3.72236,-4.78737,10.47799),
    (1516,-4.24596,-4.0473,10.49909),
    (1521,-4.76112,-3.18626,10.50757),
    (1526,-5.27095,-2.49355,10.48302),
    (1531,-5.73515,-1.78044,10.45236),
    (1536,-6.11908,-0.99663,10.41229),
    (1541,-6.38967,0.04368,10.43827),
    (1546,-6.53452,0.98692,10.41238),
    (1551,-6.59615,2.04625,10.45531),
    (1556,-6.56428,3.55131,10.5829),
    (1561,-6.4868,4.92816,10.67684),
    (1566,-6.40148,6.1244,10.77543),
    (1570,-6.33622,6.97303,10.82379),
    (1572,-6.31148,7.27107,10.8655),
    (1575,-6.20524,7.45413,11.15381)]
def cantilever(boom,box):
    loc(box,*[(f,(x,y,z)) for f,x,y,z in SWING])
    rotate(boom,*[(f,(0,0,degrees(atan2(-y,-x)))) for f,x,y,z in SWING])
    scale(boom,*[(f,(hypot(x,y)/6.967,1.,(z-8.68+.201)/1.84)) for f,x,y,z in SWING])
    rotate(box,(1511,(0,0,-11.)),(1536,(0,0,-4.)),(1552,(0,0,7.3)),(1575,(0,0,18.75)))
# An upward, diagonal truck. Anchor the head, not the street surface.
CLOSE_TRACK=[
    (1434,1.2509542,-4.3209364,12.9342581,0.5624073,0.3607771,15.0223389,-0.2077863),
    (1439,0.775234,-3.6614576,12.9038902,0.5621456,0.3610897,14.9944856,-0.1125136),
    (1445,0.1018145,-2.8024015,12.8594582,0.5618235,0.3617525,14.963728,0),
    (1451,-0.6834832,-1.8695109,12.8063092,0.5614927,0.3627288,14.9358794,0.1105351),
    (1455,-1.2691697,-1.2065647,12.7660337,0.5612673,0.363554,14.9189297,0.1831259),
    (1459,-1.9045799,-0.5108032,12.721884,0.5610379,0.3645186,14.9032729,0.2548374)]
def depth_stage(arm,lamp,meter):
    """Depth blocking in the portrait camera. Keep the neck in its socket.
    The far side of the sleeve clears the cheek and has its own reflectors.
    """
    from rig import V,G,group
    eye=V((-0.821505,-14.905148,0.882576))
    k=1.389
    joint=group('Far shoulder   /   远肩与火炬',p=arm.parent)
    joint.location=(1.-k)*eye
    joint.scale=(k,k,k)
    for piece in list(arm.children):
        if piece.name=='Neck':piece.parent=arm.parent
    arm.parent=joint;lamp.parent=joint
    for q in G.lights.objects:
        if q.type!='LIGHT' or not q.name.startswith(('Sleeve •','Arm edge east','Arm bounce','Upper arm contour','Shoulder light',
                     'Rain bounce on folds','Top of fabric','Dew glints','Diagonal fold','Edge of fabric','Fold • glittering edge',
                     'Rim needle','Needle •','Grazing stripe under sleeve','Wet crease','Thread of light')):continue
        if q.parent is None:
            q.location=eye+k*(q.location-eye)
            q.data.energy*=k*k
            if q.data.type=='AREA':q.data.size*=k;q.data.size_y*=k
    # Keep the chain link behind the raised shoulder. Move it with
    # its ground posts so the weave does not run across the foreground cloth.
    for panel in [o for o in meter.parent.children if o.name.startswith('Chain link')]:
        panel.location=eye+1.35*(panel.location-eye)+V((.129,0,-.141))
        panel.scale*=1.35
    # The street meter is ahead of the pedestal. Its thin mast and counter
    # share the same object-space origin and move with the plate.
    mk=.867
    offset=V((-.076,.0,-.237))
    for q in (meter,)+tuple(o for o in meter.parent.children if o.name in ('Meter mast','Meter head')):
        q.location=eye+mk*(q.location-eye)+offset
        q.scale*=mk
        if q==meter:
            q.location.x-=.102;q.location.z+=.051
            q.scale.x*=.891
            for child in q.children:
                if child.name.split('.')[0]=='Key':
                    child.scale=(1.569,1.,1.593)
                    child.location.z+=.059
                elif child.name=='Light':
                    child.scale=(.711,.794,2.11);child.location.z+=.078
                elif child.name=='P':child.hide_render=True
    from rig import box,emit,bsdf,material
    glow=emit('Coin slit reflection',1.236,.11,.227,.51)
    if hasattr(glow.cycles,'emission_sampling'):glow.cycles.emission_sampling='NONE'
    for j in range(2):
        box('Read head',(-.021+j*.012,-.137,1.571+j*.116),
            (.041 if j==0 else .068,.017,.031 if j==0 else .019),'Coin slit reflection',.006,meter)
