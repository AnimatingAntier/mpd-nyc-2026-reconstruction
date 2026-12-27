"""37 · Individual embossed inspection decals for the two arrow signs."""
from rig import *

def postmark(name,p,w,h,ink,dark,coat):
    # Thin stamped foil extending over the rim. The triangular fold picks up
    # the bar of light before the soft varnish of the road sign.
    n=group('折角标记  /  '+name,(-.408*w,-.0141,h*.109),p=p,rot=(0.,-4.74,0.),sz=.019)
    t=mat('有孔锌纸  /  '+name,.059,.496,.467,.03,91.,grain=.94)
    bsdf(t).inputs['Emission Color'].default_value=rgb(.963)
    values=[(1186,.006),(1195,.016),(1198,.072),(1201,.194),(1205,.673),(1209,3.63),
            (1212,6.724),(1217,4.512),(1221,.94),(1225,.144),(1231,.034),(1246,.024),(1253,.016)]
    power(t,*[(f,(1. if name=='W0' else .051)*v) for f,v in values])
    if hasattr(t.cycles,'emission_sampling'):t.cycles.emission_sampling='NONE'
    paper=coat(t)
    # Thin foil layers overlap at the crease, with a worn asymmetric lip.
    hull=[(-.119,-.079),(-.11,-.036),(-.078,.064),(-.042,.079),(.067,.072),(.102,.053),(.119,-.025),(.042,-.041),(-.083,-.073)]
    plate('反光纸',hull,.0014,paper,n,b=.00025)
    plate('翻折三角',[(-.102,-.063),(-.063,.059),(.044,-.026)],.0011,paper,n,(0.,-.0016,0.))
    for j in range(9):
        x=-.089+.0117*j
        rod('折纹',(x,-.0026,-.055+.0031*j),(x+.005,-.0026,.038-.011*j),.00121,dark,5,n)
    for j in range(3):
        delta=.0053*j
        rod('折缝',(-.071+delta,-.0028,.064),(.032+delta,-.0028,-.024),.0026,dark if j==1 else ink,5,n)
    for j in range(4):
        rod('背胶印记',(.011,-.0026,.034-j*.012),(.08-.013*(j%2),-.0026,.021-j*.012),.0019,dark,5,n)
    mark=group('小型标签  /  '+name,(.321*w,-.0128,-.007),rot=(0.,-11.,0.),p=p,sz=.012)
    plate('方戳',[(-.031,-.033),(.036,-.032),(.033,.033),(-.034,.027)],.0014,dark,mark)
    for j in range(3):
        z=-.023+.009*j
        rod('编号横线',(-.024,-.0016,z),(.026-.004*j,-.0016,z+.001),.00114,ink,5,mark)
    for j in range(2):
        torus('号孔',(.012-.024*j,-.0016,.012),.00851,.0025,ink,13,mark,(90.,0.,0.),s=3)
