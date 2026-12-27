"""Final small planes cut into the continuous cast. All profiles are in
head coordinates. The two cameras share these sections and the eyelid fit.
"""
import numpy as np
# Height, projection from the face, crest width, softness, shoulder fraction
BONE=[
 (-.941,0.,.084,1.981,.218),(-.883,.029,.104,2.027,.198),
 (-.831,.118,.113,2.036,.193),(-.783,.286,.143,2.029,.174),
 (-.739,.466,.166,2.01,.143),(-.677,.659,.189,2.081,.145),
 (-.61,.784,.21,2.137,.169),(-.545,.831,.218,2.19,.168),
 (-.481,.844,.209,2.383,.164),(-.369,.791,.187,2.623,.224),
 (-.136,.694,.185,2.719,.247),(.061,.638,.191,2.771,.319),
 (.293,.561,.209,2.651,.377),(.421,.417,.236,2.364,.389),
 (.531,.241,.256,2.166,.41),(.711,.086,.238,2.04,.415),
 (.911,.027,.221,2.,.42),(1.134,0.,.193,2.,.4)]
def planes(x,z,profiles,transit,orbit,ridge,cheek):
    a=np.abs(x)
    def oval(p,q,w,h,s=0.):
        return np.exp(-((a-p)/w)**2-((z-q-s*(a-p))/h)**2)
    def side(p,q,w,h,s=0.):
        return np.exp(-((x-p)/w)**2-((z-q-s*(x-p))/h)**2)
    high,width,power,blend=profiles(BONE,z)
    core=np.exp(-(a/width)**power)
    pad=np.exp(-(a/(width*1.8))**1.83)
    nose=high*((1.-blend)*core+blend*pad)
    # Two channels separate the tip from the ala, then meet the undercut.
    nose+=.146*oval(.204,-.294,.136,.471,.081)
    nose+=.288*oval(.315,-.442,.153,.127,.461)
    nose+=.104*oval(.302,-.497,.156,.07,.536)
    nose-=.023*oval(.199,-.623,.045,.129,.078)
    nose-=.046*oval(.441,-.661,.048,.126,.497)
    nose-=.079*oval(.258,-.535,.118,.034,.449)
    nose+=.034*oval(.056,-.838,.078,.111)
    nose-=.024*oval(.104,-.797,.05,.083)
    # Turn the far jaw, draw in the muzzle, and divide the red line
    # of the lips from the small, two-sided return below the nose.
    cheek-=.137*side(-.762,-.756,.592,.819,-.331)
    cheek-=.097*side(-1.084,-.21,.514,.526,.207)
    cheek-=.105*side(-.13,-1.24,.781,.417,.092)
    cheek-=.135*side(-.428,-1.576,.688,.469,.129)
    cheek-=.047*side(.511,-1.251,.431,.184)
    cheek+=.018*side(.036,-1.521,.463,.091)
    cheek+=.043*oval(.097,-.946,.061,.131,.236)
    cheek-=.063*oval(.0,-.966,.059,.103)
    # Vary the two brow arches in plan, leaving a small upper orbital rim.
    ridge-=.102*side(-.976,.67,.449,.216)
    ridge-=.067*side(.944,.619,.436,.226)
    ridge+=.043*side(.331,.723,.178,.29,.413)
    orbit-=.044*side(-.483,.272,.293,.167)
    cheek-=.082*side(-.78,-.971,.67,.361,-.08)
    cheek+=.049*side(-.481,-.61,.336,.289,-.24)
    cheek+=.069*side(-.419,-1.21,.253,.122,-.12)
    ridge+=.039*side(-.388,.635,.59,.137,-.081)
    cheek+=.303*side(-.949,-.775,.467,.384,-.11)
    cheek+=.058*side(-1.036,-.392,.267,.298)
    cheek+=.074*side(-.708,-.925,.381,.29)
    cheek+=.021*side(-.011,-.929,.364,.101)
    nose-=.048*oval(.171,-.74,.131,.071,.161)
    nose+=.046*oval(.076,-.284,.131,.359,.127)
    ridge+=.073*side(-.861,.606,.531,.119)
    # A broad return behind the far eye stops the lower lid from merging
    # into the small flat on the nose. The lower jaw rolls back underneath.
    ridge+=.098*side(-.742,.684,.397,.201,-.051)
    ridge+=.037*side(.581,.594,.387,.167,-.097)
    cheek+=.117*side(-.916,-.247,.371,.397,.249)
    cheek+=.061*side(-.818,-.383,.28,.514,-.49)
    cheek-=.089*side(-.416,-1.742,.531,.431)
    cheek-=.052*side(.023,-1.45,.397,.067)
    cheek+=.043*side(-.173,-1.367,.284,.117)
    nose+=.024*oval(.067,-.194,.112,.389)
    nose-=.051*oval(.278,-.678,.189,.067,.382)
    nose+=.043*oval(.032,-.538,.093,.322)
    nose-=.039*oval(.331,-.493,.147,.071,.321)
    cheek-=.099*side(-.519,-1.416,.391,.517,.179)
    cheek+=.043*side(-.196,-.987,.193,.204)
    ridge+=.039*side(-.397,.684,.378,.133,-.044)
    ridge+=.086*side(1.012,.537,.338,.117,-.206)
    ridge+=.047*side(.737,.663,.461,.157,-.083)
    orbit+=.051*side(-.752,.056,.413,.116,.227)
    cheek+=.024*side(-.996,-.11,.181,.696,-.613)
    nose+=.029*oval(.064,-.594,.117,.107,-.167)
    nose+=.016*oval(.11,.034,.123,.423)
    return orbit,ridge,cheek,nose
