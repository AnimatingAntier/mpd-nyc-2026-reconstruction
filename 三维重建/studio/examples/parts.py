"""Regenerate breakdown stills for the offline production guide."""
from pathlib import Path
import sys,json,copy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import runenv
from proofs import *
import desk
DEST=REVIEW/'example'
def gray(a):return np.uint8(np.clip(a*255.+.5,0.,255.))
def write(key,a):
    save(DEST/(key+'.jpg'),gray(a),1920,97)
def opening_layers():
    f=42
    back,graphics,tags=opening.render(ART/'opening'/'renders',f,2,export_masks='components',control=cue.title_control(f-1,{}))
    write('bell_lit',back[TOP:TOP+ACTIVE])
    write('bell_art',graphics[TOP:TOP+ACTIVE]*.83+.084)
def stage(n):
    f=hero(n)
    path=ART/'renders'/n/f'F{f:04d}.exr'
    lum,alpha,z=film.readraw(path)
    data=desk.prepare(cue.baseline(n,shot_frame(n,f)),{})
    x=np.maximum(lum,0.)*2.**data['exposure']
    direct=(x/(x+.68))**(.592*data['contrast'])
    # Debug displays, not inputs to the final composition.
    good=np.isfinite(z)&(z>.001)&(z<500.)
    near,far=np.percentile(z[good],[.75,99])
    dist=np.zeros_like(z)
    dist[good]=.065+.90*np.clip((1./z[good]-1./far)/(1./near-1./far),0.,1.)**.51
    write(n+'_z',dist)
    write(n+'_light',direct)
    print(n,f,near,far,flush=True)
    before=copy.deepcopy(data)
    before['fx']=[a for a in before['fx'] if a['fx_type'] not in ('steam','steam_settings','vapor','shaft','roof_plume','roof_jet')]
    write(n+'_dry',desk.trim(film.develop(lum,alpha,z,before),before))
    write(n+'_lit',desk.trim(film.develop(lum,alpha,z,data),data))
if __name__=='__main__':
    for n in sys.argv[1:] or ['00','21','45']:
        if n=='00':opening_layers()
        else:stage(n)
