"""Solder, cold-worked scales and crease highlights on two independent
strips of the folded copper. The local surface follows both tapered sweeps."""
import numpy as np
from rig import *
def chasing(v,seed,p,wide):
    rng=np.random.default_rng(seed+39803)
    def samples(k,u,offset):
        # Work on the closed section as a rolled strip. The polygon normal
        # turns outwards, so the tiny rivets are lifted off the skin.
        a=np.floor(k).astype(int);b=np.floor(u).astype(int)
        w=(u-b)[...,None];s=(k-a)[...,None]
        def line(a):
            return (1.-w)*v[a,b%112]+w*v[a,(b+1)%112]
        q=line(a)*(1.-s)+line(a+1)*s
        n=q-((1.-s)*v[a].mean(axis=-2)+s*v[a+1].mean(axis=-2))
        return q+offset*n/np.maximum(.00001,np.linalg.norm(n,axis=-1,keepdims=True))
    # Individual chips are fixed to the object rather than sampled per frame.
    group0=group('包边与錾纹  %02d'%seed,p=p,sz=.039)
    mats=[]
    for i,k in enumerate((.001,.016,.055,.141,.313,.548,1.07,1.89)):
        name='Rain on copper %02d • %02d'%(seed,i)
        m=emit(name,k,.047,.117,.88)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        if wide:power(m,(1563,k),(1568,.387*k),(1571,.941*k),(1573,.124*k),(1575,.0))
        mats.append(name)
    def stock(i):return mats[min(7,max(0,int(i)))]
    if seed==92:
        k=np.linspace(9.,51.,119)
        t=np.interp(k,[9,14,25,28,36,44,52],[17.,18.,19.,17.,13.,14.7,13.4])
        angle=t+.331*np.sin(k*1.134)+.141*np.sin(k*3.1)
        curve('Hair • folded edge',samples(k,angle,.009),.0101,stock(0),group0,res=3)
        curve('Hair • inside braze',samples(k,angle+.63,.009),.0043,stock(2),group0,res=2)
        for ix in range(54):
            j=int(rng.integers(0,len(k)-4));a=slice(j,j+int(rng.integers(2,5)))
            angle0=angle[a]-.741+float(rng.uniform(-.43,.61))
            pts=samples(k[a],angle0,.0083)
            curve('Short silver crease',pts,float(rng.uniform(.0017,.0062)),stock(rng.integers(1,5)),group0,res=2)
    # Short flattened facets follow a helix over the upper part of the roll.
    # Two groups of tool marks, with tapered mouths and raised edges.
    N=468 if not wide else 217
    if seed==90:N//=5
    theta=np.arange(7)*TAU/7
    a=np.linspace(.0,1.,3)[:,None]
    taps=[];faces=[];idx=[]
    for j in range(N):
        xi=float(rng.uniform(9.7,36.7 if seed==90 else 33.4))
        phi=float(rng.uniform(-8.9,17.9) if seed==92 else rng.uniform(5,21))
        r=float(rng.uniform(.03,.19 if seed==92 else .151))*(1.279 if wide else 1.)
        turn=float(rng.uniform(-.87,.78))
        k=xi+r*np.cos(theta+turn)+a*.067
        u=phi+r*(2.679*np.sin(theta+turn)+.72*np.cos(theta))-.013*a
        amount=float(rng.uniform(.004,.014))
        pos=samples(k,u,.0031+amount*a[...,None])
        pos[1]=(pos[1]-pos[1].mean(0))*.817+pos[1].mean(0)
        pos[2]=(pos[2]-pos[2].mean(0))*.487+pos[2].mean(0)
        taps.append(pos.reshape(-1,3))
        mx=(6.04 if seed==92 else 5.83)*np.exp(-((xi-(16.7 if seed==92 else 21.3))/9.65)**2)
        value=min(7,max(0,round(mx+rng.uniform(-2.26,1.66))))
        for ring in range(2):
            for i in range(7):
                j0=j*21+ring*7+i;j1=j*21+ring*7+(i+1)%7
                faces.append((j0,j1,j1+7,j0+7))
                idx.append(value if i in [1,2,3] and ring else max(0,value-2))
        faces.append(tuple(range(j*21+14,j*21+21)));idx.append(0 if j%5 else value)
    o=mesh('铜皮 · 凿孔与亮边',np.vstack(taps).tolist(),faces,mats[0],group0)
    for mat0 in mats[1:]:o.data.materials.append(material(mat0))
    o.data.polygons.foreach_set('material_index',np.asarray(idx,dtype=np.int32))
