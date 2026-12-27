"""Develop ungraded CG, distance and optical passes from the original multi-channel EXRs."""
from project_long import *
import film,desk,cue
def develop(n):
 f=HERO[n];d=LAYERS/n;d.mkdir(exist_ok=True)
 path=CG/'renders'/n/f'F{f:04d}.exr'
 info=desk.prepare(json.loads(path.with_suffix('.json').read_text(encoding='utf8')),{})
 y,a,z,aux=film.readraw(path,aux=True)
 x=np.maximum(y,0.)*2.**info['exposure']
 direct=(x/(x+.68))**(.592*info['contrast'])
 good=np.isfinite(z)&(z>.001)&(z<500.)&(a>.02)
 lo,hi=np.percentile(z[good],[.7,99.5])
 depth=np.zeros_like(y)
 depth[good]=.05+.9*np.clip((1./z[good]-1./hi)/(1./lo-1./hi),0.,1.)**.65
 def write(key,v):
  assert v.shape==(AH,W) and np.isfinite(v).all()
  save_img(d/(key+'.png'),np.uint16(65535*np.clip(v,0,1)+.5))
 write('depth',depth);write('light',direct)
 if n=='03':
  partial={**info,'fx':[o for o in info['fx'] if o['fx_type'] in ('river_air','near_focus')],'glare':0.,'streaks':0.}
  optics=desk.trim(film.develop(y,a,z,partial,aux),partial)
 else:
  optics=desk.trim(film.develop(y,a,z,info,aux),info)
 write('optical',optics)
 out=finish.load(TEN,f+96);final=proofs.bgr8(out)
 cols=[]
 for im in (depth,direct,optics):
  g=cv2.resize(im,(444,200),interpolation=cv2.INTER_AREA)
  cols.append(cv2.cvtColor(np.uint8(255*np.clip(g,0,1)+.5),cv2.COLOR_GRAY2BGR))
 cols.append(cv2.resize(final,(444,200),interpolation=cv2.INTER_AREA))
 save_img(PROOF/f'stages{n}.jpg',np.hstack(cols))
 meta=dict(shot=n,frame=f,clip=[float(lo),float(hi)],channels=list(aux),effects=sorted(set(o['fx_type'] for o in info['fx'])),file=str(path.relative_to(CG)))
 (d/'development.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
 print('EXR',n,f,lo,hi,'aux',list(aux),flush=True)
if __name__=='__main__':
 for n in sys.argv[1:] or HERO:develop(n)
