"""02. Each lamp has a real recessed screen, a removable mask and independent
timing. Line signs are made of swept round strokes. On the alternating housings,
the same artwork is sampled by a physical array of individual LED lenses.
Edit a phase in the mesh Shape Keys or change the strokes and rebuild stage 02.
"""
from rig import *
from walk_signal import poses,clear_sign
import numpy as np
# Stroke strips use a fixed vertex count including the two round end caps.
M=12
def line_geom(lines,slots):
    a=np.zeros((slots,5))
    if lines:a[:len(lines)]=np.asarray(lines)
    a=a[:,:,None];x,y,u,v,r=[a[:,j] for j in range(5)]
    q=np.arctan2(v-y,u-x)
    z=np.linspace(-.5,.5,M)[None,:]*pi
    p1=q+z+pi;p2=q+z
    xx=np.concatenate((x+r*np.cos(p1),u+r*np.cos(p2)),axis=1)
    zz=np.concatenate((y+r*np.sin(p1),v+r*np.sin(p2)),axis=1)
    # Chisel-cut diagonal bars use a short bevel in place of a full round
    # end. Clip both blade edges independently at the glass boundary.
    for i,(x0,z0,x1,z1,h) in enumerate(lines):
        dx=x1-x0;dz=z1-z0
        if h<.044 or abs(dx*dz)<.00011 or abs(abs(dx/dz)-1.)>.34:continue
        dist=(dx*dx+dz*dz)**.5
        dx/=dist;dz/=dist
        h*=.935
        for k in range(2):
            a=np.linspace(-1.,1.,M)
            v=(a if k else -a)*h
            t=dist if k else 0.
            t=t+(1 if k else -1)*h*(.344-.21*abs(a)**7)
            x0a=x0-dz*v;z0a=z0+dx*v
            p1a=(-.412-z0a)/dz;p2a=(.412-z0a)/dz
            t=np.clip(t,np.minimum(p1a,p2a),np.maximum(p1a,p2a))
            xx[i,k*M:(k+1)*M]=x0a+t*dx
            zz[i,k*M:(k+1)*M]=z0a+t*dz
    return np.stack([np.clip(xx,-.454,.454),np.zeros_like(xx),np.clip(zz,-.427,.427)],axis=2)
def raster(lines,n,diam,core=.533):
    # Sample the strokes at the diode centres and taper the last partial LED.
    coord=(np.arange(n)+.5)/n-.5
    x,y=np.meshgrid(coord,coord);x=x.ravel();y=y.ravel()
    level=np.zeros(x.shape)
    for a,b,c,d,r in lines:
        t=np.clip(((x-a)*(c-a)+(y-b)*(d-b))/max((c-a)**2+(d-b)**2,1.e-8),0.,1.)
        dist=np.sqrt((x-a-t*(c-a))**2+(y-b-t*(d-b))**2)
        level=np.maximum(level,np.clip((r-dist)*n*2.756+.569,.0,1.))
    q=(np.arange(24)%12)[None,:]*(TAU/12)
    radius=diam*np.sqrt(np.maximum(1.e-11,level[:,None]))/n*np.repeat([1.,core],12)[None,:]
    xx=x[:,None]+np.cos(q)*radius
    zz=y[:,None]+np.sin(q)*radius
    return np.stack((xx,np.zeros_like(xx),zz),axis=-1)
def draw(p,which,j,m,dots=False,n=15,diam=.337,static=False,w=.461):
    data=[poses(j,t,which)for t in range(72,111 if not static else 73)]
    count=max(1,max(map(len,data)))
    def build(lines):
        xyz=raster(lines,n,diam,.29 if which=="top" else .562) if dots else line_geom(lines,count)
        return xyz*w
    base=build(data[0]);rows,size=base.shape[:2]
    faces=np.arange(rows*size).reshape(rows,size)
    if dots:
        # Individual annular lenses retain the dark pin in their centres.
        a=faces[:,:12];b=faces[:,12:]
        faces=np.stack((a,np.roll(a,-1,axis=1),np.roll(b,-1,axis=1),b),axis=-1).reshape(-1,4)
    name={'top':'上窗 • 信号组','walk':'下窗 • 行走','return':'后排 • 行走','standing':'后排 • 站立'}[which]
    obj=mesh(name+'   /   '+('LED' if dots else '实线'),base.reshape((-1,3)).tolist(),faces.tolist(),m,p)
    obj.visible_diffuse=False;obj.visible_glossy=False;obj.visible_shadow=False
    obj['lamp_count']=rows if dots else 0;obj['channels']=which
    if not static:
        ob=obj.shape_key_add(name='F0072');keys=obj.data.shape_keys;keys.use_relative=False
        ob.interpolation='KEY_LINEAR'
        for j,lines in enumerate(data[1:],1):
            block=obj.shape_key_add(name='F%04d'%(72+j),from_mix=False)
            block.interpolation='KEY_LINEAR'
            block.data.foreach_set('co',np.asarray(build(lines),dtype='f',order='C').ravel())
        key(keys,'eval_time',[(72+i,i*10.)for i in range(len(data))])
    return obj
def probe(p,j,m):
    a=raster(clear_sign(.0,.0,.9),15,.244,.56)*.466
    a[:,:,1]=-.001
    if j==0:a[a[:,0,2]>.147,:,2]=.163
    v=np.arange(a.shape[0]*24).reshape(-1,24)
    k=v[:,:12];d=v[:,12:]
    faces=np.stack((k,np.roll(k,-1,axis=1),np.roll(d,-1,axis=1),d),axis=-1).reshape(-1,4)
    o=mesh('边缘试灯 / Address loop',a.reshape(-1,3).tolist(),faces.tolist(),m,p)
    o.visible_diffuse=False;o.visible_glossy=False;o.visible_shadow=False
    return o

def reflector(p,n,w,m):
    key0=('Lamp grid',n,w,m)
    if key0 not in G.mesh:
        verts=[];faces=[]
        for i in range(n):
            for j in range(n):
                x=((j+.5)/n-.5)*w;z=((i+.5)/n-.5)*w
                idx=len(verts)
                for u in range(8):
                    a=u*TAU/8;r=.407*w/n
                    verts.append((x+cos(a)*r,0.,z+sin(a)*r))
                faces.append(tuple(range(idx,idx+8)))
        G.mesh[key0]=meshdata('Inset cell cups',verts,faces,m)
    return create('Inset cell cups',G.mesh[key0],(0,.004,0),p=p)
