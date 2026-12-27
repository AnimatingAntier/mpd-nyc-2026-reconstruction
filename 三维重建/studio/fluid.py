"""Offline GPU fluid cache for the portal smoke in 07, 08 and 09, the shoulder of the road in 21 and the signal island in 42, the streets of 41 and 45.
Use the JSON anchors written by bake.py --meta; rendering the geometry is not required.
The grid is continuous across edits. Run the whole solve from the initial state when
any emitter changes. A density field and world transform are kept per frame.
"""
from pathlib import Path
import json,time,argparse,sys,os
from atmosphere import context,shader,flow_noise,ROOT,np
class Fluid:
    def __init__(self,h=.042,steps=3,pressure=14,corner=(-14.142,-4.127,-.763),extent=(15.019,7.136,5.691),*,liberty=False):
        import moderngl as gl
        self.ctx=c=context()
        self.delta=h;self.dt=1./(24*steps);self.steps=steps;self.pressure=pressure
        self.corner=corner
        self.res=shape=tuple(int(np.ceil(t/h/8)*8) for t in extent)
        self.size=tuple(n*h for n in shape)
        self.groups=tuple(int(n/m) for n,m in zip(shape,(8,8,4)))
        print('Steam volume •',shape,'cell',h,'m',flush=True)
        def alloc(comp):
            a=c.texture3d(shape,comp,bytes(np.prod(shape)*comp*2),dtype='f2')
            a.repeat_x=False;a.repeat_y=False;a.repeat_z=False
            a.filter=(gl.LINEAR,gl.LINEAR)
            return a
        self.a=alloc(4);self.b=alloc(4);self.p=alloc(1);self.q=alloc(1)
        self.div=alloc(1);self.curl=alloc(4);self.dye=alloc(1)
        flow_noise().use(1)
        self.prog=g=shader('liberty_steam' if liberty else 'steam')
        g['corner'].value=self.corner
        g['dx'].value=h;g['dt'].value=self.dt
        self.prev=None
    def pass_(self,stage,state,vector,pressure,scalar):
        g=self.prog
        state.use(0);pressure.use(2);self.div.use(3);self.curl.use(4)
        vector.bind_to_image(0,read=False,write=True)
        scalar.bind_to_image(1,read=False,write=True)
        g['stage'].value=stage
        g.run(*self.groups);self.ctx.memory_barrier()
    def evolve(self,f,fx,settings):
        g=self.prog;u=settings.get('advect',1.)
        jets=[d for d in fx if d['fx_type']=='steam']
        row=np.zeros((32,3,4),np.float32)
        if len(jets)>32:raise ValueError('Increase jet buffer size in Python and GLSL')
        for j,d in enumerate(jets):
            row[j,0,:3]=d['origin']
            row[j,0,3]=d.get('scale',1.)*d['radius']
            row[j,1]=d['vx'],d['vy'],d['vz'],max(0.,d['amount'])
            row[j,2,0]=d.get('chaos',1.)
        last=self.prev if self.prev is not None else row
        self.prev=row
        g['wind'].value=settings.get('wind',(.03*u if f<342 else .623*u,-.089*u,.041))
        g['shift'].value=tuple(np.array(settings.get('offset',(0.,0.,0.)))/self.steps)
        g['fade_extra'].value=float(settings.get('dissipation',0.))
        if 'curb_drag' in g:g['curb_drag'].value=float(settings.get('curb_drag',0.))
        for k in range(self.steps):
            t=(k+1)/self.steps
            jets=last*(1.-t)+row*t
            on=jets[:,1,3]>.001
            jets[:np.count_nonzero(on)]=jets[on]
            g['count'].value=int(np.count_nonzero(on))
            g['jets'].write(jets.tobytes())
            g['time'].value=(f+t)/24.
            self.pass_(0,self.a,self.b,self.p,self.dye)
            self.pass_(1,self.b,self.curl,self.p,self.div)
            for _ in range(self.pressure):
                self.pass_(2,self.b,self.a,self.p,self.q)
                self.p,self.q=self.q,self.p
            self.pass_(3,self.b,self.a,self.p,self.dye)
        self.pass_(4,self.a,self.b,self.p,self.dye)
    def save(self,path):
        a=np.frombuffer(self.dye.read(),dtype=np.float16).reshape(self.res[::-1]).astype(np.float32)
        if not np.isfinite(a).all():raise ArithmeticError('non-finite density')
        # Lossless crop after quantisation, in ZYX order. Origins below are XYZ in metres.
        a=np.uint16(np.clip(a*11029.,0,65535)+.5)
        slices=[]
        for j in range(3):
            q=a.max(axis=tuple(i for i in range(3) if i!=j))
            b=np.where(q>0)[0]
            slices.append(slice(max(0,int(b[0])-3),min(len(q),int(b[-1])+4)) if len(b) else slice(0,4))
        xyz=np.array([s.start for s in slices[::-1]])
        origin=np.array(self.corner)+xyz*self.delta
        crop=a[tuple(slices)]
        tmp=path.with_suffix('.tmp.npz')
        np.savez_compressed(tmp,origin=origin,spacing=self.delta,field=crop,unit=1./11029.)
        tmp.replace(path)
        return float(crop.max()/11029.),np.count_nonzero(crop)
def run(args):
    if args.chapter=='portrait':
        sim=Fluid(args.cell,args.steps,args.pressure,(-7.684,-4.891,-.416),(9.231,6.151,3.231),liberty=True)
        first,last,preroll=1434,1459,21
    elif args.chapter=='liberty':
        sim=Fluid(args.cell,args.steps,args.pressure,(-21.716,-10.923,-.456),(22.936,13.218,3.975),liberty=True)
        first,last,preroll=1511,1575,28
    elif args.chapter=='corner':
        sim=Fluid(args.cell,args.steps,args.pressure,(-6.36,4.312,-.387),(13.403,4.631,2.868))
        first,last,preroll=1460,1479,27
    elif args.chapter=='taxi':
        sim=Fluid(args.cell,args.steps,args.pressure,(-6.24,-5.83,-.441),(12.613,9.428,4.486))
        first,last,preroll=736,813,13
    else:
        sim=Fluid(args.cell,args.steps,args.pressure)
        first,last,preroll=264,395,0
    target=args.dest;target.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    for f in range(first-preroll,(args.end or last)+1):
        folder='07' if f<312 else '08' if f<348 else '09' if first==264 else '21' if first==736 else '42' if first==1460 else '41' if first==1434 else '45'
        meta=args.meta/(args.prefix+folder)/('F%04d.json'%max(first,f))
        info=json.loads(meta.read_text(encoding='utf-8'))
        settings=next(d for d in info['fx'] if d['fx_type']=='steam_settings')
        sim.evolve(f,info['fx'],settings)
        if f<first:continue
        peak,n=sim.save(target/('S%04d.npz'%f))
        if f%6==0 or f==(args.end or last):print(f,'peak %.4f'%peak,'active',n,'%.2fs'%(time.perf_counter()-start),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--meta',type=Path,default=ROOT/'renders')
    ap.add_argument('--dest',type=Path,default=ROOT/'renders'/'steam')
    ap.add_argument('--prefix',default='')
    ap.add_argument('--chapter',choices=['station','taxi','corner','portrait','liberty'],default='station')
    ap.add_argument('--end',type=int,default=0)
    ap.add_argument('--cell',type=float,default=.034)
    ap.add_argument('--steps',type=int,default=3)
    ap.add_argument('--pressure',type=int,default=17)
    run(ap.parse_args())
