"""Fluid simulation in translating voxel windows for the rooftop lamps.
The grid follows the hub. Offset compensates for the moving reference frame.
"""
from pathlib import Path
import argparse,sys,os,json,time
import numpy as np
from fluid import Fluid,ROOT
def solve(slot,meta,dest,res,sub,pressure,end):
    if slot==0:first,last,stage=1301,1364,'39'
    else:first,last,stage=1365,1433,'40'
    if end:last=min(end,last)
    size,origin=[
        ((4.471,2.114,2.253),(-2.271,-1.047,-.827)),
        ((6.711,2.511,2.716),(-5.291,-1.217,-1.041)),
        ((6.614,2.841,2.816),(-1.571,-1.411,-1.417)),
        ((5.441,2.639,3.737),(-2.737,-1.441,-1.374))
    ][slot]
    spacing=res or [.0141,.0191,.0211,.0231][slot]
    a=Fluid(spacing,sub,pressure,origin,size)
    prev=None;start=time.perf_counter()
    dest.mkdir(exist_ok=True,parents=True)
    for f in range(first-(0 if not slot else 9),last+1):
        d=json.loads((meta/stage/('F%04d.json'%max(f,first))).read_text(encoding='utf-8'))
        jet=[item for item in d['fx'] if item['fx_type']=='roof_jet' and item['slot']==slot]
        center=np.array(next(item for item in d['fx'] if item['fx_type']=='roof_plume' and item['slot']==slot)['origin'])
        if prev is None:prev=center
        delta=center-prev
        prev=center
        for j,item in enumerate(jet):
            item['fx_type']='steam'
            item['origin']=np.array(item['origin'])-center
            item['radius']*=1.193 if slot==0 else 1.087
            item['vx']+=[-.274,-3.673,2.713,-.217][slot]
            if slot==3:item['vz']+=1.317
            if slot==2:item['vz']-=.717
            if slot==0:item['vz']-=.463
            if j==2 and slot==0:
                # The front spindle spits a short-lived ribbon into the downdraft.
                item['vz']=-.614 if 1333<=f<=1349 else .614
                item['vx']=.473
        adh=[.297,.77,.679,.677][slot]
        drift=[(-.173,.037,-1.341),(-4.071,.0,-1.04),(2.731,.0,-1.837),(.111,.0,-.743)][slot]
        cfg={'offset':np.clip(adh*delta,-.177,.177),'wind':drift,'dissipation':[2.637,1.041,1.347,1.471][slot]}
        a.evolve(f,jet,cfg)
        if f<first:continue
        peak,n=a.save(dest/('T%d_%04d.npz'%(slot,f)))
        if f%12==0 or f==last:print(slot,f,'peak %.2f'%peak,'active',n,'%.1f s'%(time.perf_counter()-start),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--meta',type=Path,default=ROOT/'renders')
    ap.add_argument('--dest',type=Path,default=ROOT/'renders'/'steam')
    ap.add_argument('--slots',nargs='+',type=int,default=[0,1,2,3])
    ap.add_argument('--cell',type=float,default=0.)
    ap.add_argument('--end',type=int,default=0)
    ap.add_argument('--steps',type=int,default=3)
    ap.add_argument('--pressure',type=int,default=19)
    a=ap.parse_args()
    for slot in a.slots:solve(slot,a.meta,a.dest,a.cell,a.steps,a.pressure,a.end)
