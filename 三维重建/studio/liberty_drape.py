"""Cast shoulder: a continuous warped sheet in three dimensions, a scalloped
cap, two pressed welts, seam returns and separate turned-back flutes. The
bright edge follows the moving camera and is part of the casting in Cycles.
"""
from liberty_crown import *
def royal(p):
    from liberty_arm import SLEEVE,FOLD,STEM,dew
    a=group('铜衣表层  /  drapery edge',p=p)
    wide=G.lo==1511
    # Metal over the muscle wraps back behind the forearm at the wrist end.
    profile=[
       (0.,-4.731,-.887,3.549),(.043,-4.533,-1.083,3.473),
       (.075,-4.398,-1.189,3.313),(.132,-4.179,-1.257,3.047),
       (.178,-3.998,-1.395,3.021),(.204,-3.921,-1.432,2.947),
       (.241,-3.808,-1.419,2.776),(.277,-3.614,-1.445,2.729),
       (.344,-3.387,-1.453,2.576),(.423,-3.056,-1.378,2.173),
       (.485,-2.863,-1.381,1.642),(.558,-2.649,-1.298,1.161),
       (.621,-2.396,-1.284,.982),(.681,-2.231,-1.439,.819),
       (.739,-2.047,-1.411,.804),(.811,-1.783,-1.362,.906),
       (.843,-1.611,-1.323,.897),(.916,-1.317,-1.21,.724),
       (1.,-.802,-1.16,.513)]
    if wide:
        profile=[(u,x+.552-.163*u-.212*exp(-((u-.027)/.314)**2),y-.033-.106*u,z-.164-.109*(1.-u)-.245*exp(-((u-.029)/.3)**2))for u,x,y,z in profile]
    vv,u=np.mgrid[0:1:211j,0:1:319j]
    xt,yt,zt=profiles(profile,u);t=vv
    low=-4.727 if not wide else -4.466
    foot=low+u*(3.867 if not wide else 4.237)
    x=foot*(1.-t)+xt*t
    if wide:x+=.381*transit((.291-u)/.19)
    else:x-=.097*t*transit((.561-u)/.36)+(.159*t-.298*(1.-t))*np.exp(-(u/.362)**2)
    # Compressed, asymmetric flutes run from the low anchorage to the gather.
    # Blending by arc length keeps their width when the shoulder rolls away.
    phase=u+.039*np.sin(t*1.917+.57)*np.exp(-1.83*u)
    phase-=(.089*np.sin(t*2.352)+.117*t)*np.exp(-4.141*u)
    tight=np.exp(-((u-.266)/.221)**2)
    short=.711+.289*transit((.742-t)*2.67)
    theta=phase*70.54+.038*np.sin(phase*27.137)
    depth=.116*(np.sin(theta)-.294*np.cos(2.*theta+.771)-.121*np.sin(3.*theta-.217))
    folds=depth*short*tight
    folds+=.029*np.sin(u*28.51+2.7*t+1.)+.036*np.sin(u*19.61-1.3*t)
    # Angular lip in the lower left. All three ridges have individual returns.
    x+=(.016 if wide else .112)*np.sin(t*2.863)*tight+(.051 if wide else -.074)*tight*np.sin(2.73*t+.169)
    z=-.717+(zt+.717)*t+.031*np.sin(47.*u)*t**9+.014*np.sin(97.*u+1.18)*t**7
    if not wide:
        z-=.209*np.exp(-(u/.197)**2)*t**5+.116*np.exp(-((u-.381)/.121)**2)*t**7
        z+=.173*np.exp(-((u-.11)/.138)**2)*t**3+.137*np.exp(-((u-.883)/.12)**2)*t**4
        x-=.099*np.sin(3.04*t)*np.exp(-((u-.206)/.187)**2)
        x-=.296*transit((.763-t)/.544)*np.exp(-((u-.136)/.311)**2)
        x+=.117*np.sin(t*3.13)*np.exp(-((u-.087)/.215)**2)
        x-=.159*np.exp(-((u-.498)/.146)**2)*t**4
        x+=.124*np.exp(-((u-.484)/.169)**2)*t**4
        x+=.104*np.exp(-((u-.113)/.131)**2)*t**4
        z+=.074*np.exp(-((u-.436)/.106)**2)*t**7
        z+=.097*np.exp(-((u-.261)/.139)**2)*t**6+.133*np.exp(-((u-.65)/.127)**2)*t**6
        x-=.044*np.exp(-((u-.654)/.262)**2)*t**4
    y=(-1.537-.134*np.sin(u*3.73))*(1.-t)+yt*t-.097-.411*np.sin(2.847*t)+folds*(1.-t**11)
    y+=.068*t**8+.023*np.sin(34.*u+3.117)*t**12
    if not wide:
        # The turned crest recedes just before the tight bundle of folds.
        cuff=t**7
        turn=np.exp(-((u-.826)/.069)**2)
        x-=.111*turn*cuff
        z+=cuff*(.053*np.exp(-((u-.667)/.054)**2)-.071*turn+.082*np.exp(-((u-.947)/.106)**2))
    v=np.stack([x,y,z],axis=-1)
    q=grid('Diagonal folds   /   迎光面',v,SLEEVE,a,loop=False)
    q.shape_key_add(name='Form   /   铜衣')
    off=np.zeros_like(v);off[:,:,1]=depth*tight*(1.-t**11)
    formkey(q,'Fluting   /   衣褶起伏',v,off)
    off=np.zeros_like(v);off[:,:,0]=.223*tight*(1.-t)
    formkey(q,'Sweep   /   褶脚偏角',v,off)
    forge(q,.016,.026,3)
    solid=q.modifiers.new('Repoussé sheet','SOLIDIFY');solid.thickness=.112;solid.offset=-1.
    # The back of the fold: it rolls into the arm at a variable angle.
    rim=v[-1].copy();s=np.linspace(0.,1.,len(rim))
    roll=[]
    for k in range(41):
        b=k/40.
        ledge=rim.copy()
        ledge[:,0]-=.216*b+.069*np.sin(s*14.+.516)*b
        ledge[:,1]+=b*(.831+.231*np.sin(s*4.314))+.011*np.sin(143.*s+11.*b)
        ledge[:,2]+=.105*np.sin(b*pi)-.411*b*b+.028*np.sin(44*s+3.6*b)
        roll.append(ledge)
    q=grid('Cuff turned over',np.stack(roll),FOLD,a,loop=False,flip=False)
    forge(q,.041,.041,2)
    from liberty_sheen import hem
    hem(q,wide)
    curve('Sewn edge',rim,.037,FOLD,a,res=3)
    for j in [20,53,74,119,161,243]:
        curve('Seam',v[5:176,j],.0026,COLD,a,res=1)
    for j in [1,5,8,18]:curve('Raised hem',roll[j],.008 if j!=1 else .018,FOLD,a,res=2)
    # Larger metal relief behind the edge throws a sharp, interrupted shadow.
    for j in range(11):
        v0=roll[3+j%4]
        start=6+25*j
        pts=[]
        for z0 in np.linspace(0,1,18):
            vi=start+round(z0*27)
            u1=v0[vi].copy();u1[1]-=.012+.021*sin(z0*pi)
            u1[2]+=(.022+.014*cos(j*6.9))*sin(z0*pi)
            pts.append(u1)
        curve('Pressed rim %02d'%j,pts,.028 if j%2 else .041,SLEEVE,a,res=2)
    # The rolled, polished crest has a thin shoulder, a deep slot and a dark
    # groove. Each seam is a real model component, never a line in the image.
    for j,foot_u in enumerate([.041,.122,.196,.271]):
        t=np.linspace(.039,.918-j*.043,126)
        row=np.rint(t*210.).astype('i')
        u=foot_u+.127*t+.068*t**2-.024*np.sin(t*4.61+.035)
        col=np.rint(u*318.).astype('i')
        center=v[row,col].copy();center[:,1]-=.11
        center[:,0]+=.024*np.cos(t*5.65+j*.697)
        center[:,2]+=.014*np.sin(t*7.1+j*1.31)
        env=transit(t/.18)*transit((t[-1]-t)/.349)
        r=.017+.124*env*(1.+.037*np.sin(t*11.61))
        if not wide:
            # A long diagonal gather. Four separate raised ribs narrow and
            # roll back into the surface at the top, just below the shoulder.
            theta=np.linspace(0.,1.,len(t))
            alt=-.279+theta*[2.667,2.559,2.373,1.991][j]
            sweep=transit((theta-.925)/.075)
            xx=[-4.672,-4.521,-4.345,-4.057][j]+alt*[.254,.259,.266,.267][j]
            xx+=.014*np.sin(alt*2.98+j*.731)
            front=-2.319-.066*np.sin(alt*1.54)-.022*j
            rail=np.stack([xx,front,alt],-1)
            center=rail*(1.-sweep[:,None])+center*sweep[:,None]
            r=(.024+[.098,.125,.151,.217][j]*transit(theta/.256))*transit((1.-theta)/.339)
            r+=.0037
        # Pinch the outer edge, preserving the folded return to the sheet.
        shape=[]
        for g in np.linspace(0,2*pi,34,endpoint=False):
            val=1.+.037*np.cos(3*g+.214*t)
            shape.append(center+np.stack([((.519 if j<3 else .691) if not wide else .474)*r*np.sin(g)*val,-r*np.cos(g)*val,
                         -.217*r*np.sin(g)],1))
        x0=grid('Flute %02d   /   斜向卷褶'%j,np.stack(shape,axis=1),FOLD,a,close=True)
        forge(x0,.012,.03)
        if not wide:
            from liberty_sheen import gather
            gather(x0,j)
    dew(v,a,611,True)
    dew(np.stack(roll),a,1173,True)
    return a
