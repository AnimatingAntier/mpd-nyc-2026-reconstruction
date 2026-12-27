"""Read the complete delivered file. Check time, sync and luma at every comparison frame."""
from project_long import *
import assemble,mixdown,pair
def norm(a):return np.float32(cv2.resize(a,(112,50),interpolation=cv2.INTER_AREA))
def original():
 out=[]
 with av.open(str(REF)) as c:
  for i,v in enumerate(pair.decode(c,0)):
   if i==COMPARE:break
   assert abs(v.time*24-i)<.015
   out.append(norm(pair.channel(v,0)[107:974]))
 assert len(out)==COMPARE
 data=np.stack(out)
 np.save(TEMP/'reference.npy',data)
 print('Prepared reference luma',data.shape,flush=True)
def movie(file):
 # Decode at native image precision before the verification downscale.
 cmd=[FF,'-nostdin','-hide_banner','-xerror','-v','error']
 if '--cpu' not in sys.argv:cmd+=['-c:v','hevc_cuvid','-resize','960x540']
 cmd+=['-i',str(file),'-map','0:v:0','-an','-sn','-dn','-fps_mode','passthrough','-s','960x540','-pix_fmt','gray','-f','rawvideo','pipe:1']
 job=sp.Popen(cmd,stdout=sp.PIPE,bufsize=2**21)
 src=[];dst=[];ref=[];frames=[];cur=0;st=time.monotonic()
 try:
  while True:
   data=job.stdout.read(960*540)
   if not data:break
   a=np.frombuffer(data,np.uint8).reshape(540,960)
   if OFFSET<=cur<PREFIX:src.append(norm(a[54:487]))
   if PREFIX+CREDITS<=cur<BREAK:
    ref.append(norm(a[11:266,198:762]))
    dst.append(norm(a[274:529,198:762]))
   frames.append((round(float(a.mean()),3),int(a.max())))
   cur+=1
   if cur%720==0:print(cur,'verified',round(time.monotonic()-st,1),'s',flush=True)
  assert job.wait()==0 and cur==FRAMES,cur
 finally:
  if job.poll() is None:job.terminate();job.wait()
 print('Full decode',cur,flush=True)
 np.save(TEMP/'levels.npy',np.array(frames))
 ori=np.load(TEMP/'reference.npy')
 def check(r,x):
  r=np.asarray(r);x=np.asarray(x)
  assert r.shape==x.shape==(COMPARE,50,112)
  # Normalize any full/limited range difference prior to comparison.
  print('range',np.percentile(r[::20],[1,99.99]),np.percentile(x[::20],[1,99.99]),flush=True)
  if np.percentile(r[::20],1)>12 and np.percentile(x[::20],1)<8:r=(r-16.)*255./219
  err=np.abs(x-r).mean((1,2))
  shift=[float(np.abs(r[2:-2]-x[2+h:COMPARE-2+h]).mean()) for h in (-2,-1,0,1,2)]
  res={'mae_8bit':round(float(err.mean()),3),'p99':round(float(np.percentile(err,99)),3),'worst_error':round(float(err.max()),3),'worst_frame':int(err.argmax()),'shift_test':shift}
  print(res,flush=True)
  assert np.argmin(shift)==2 and err.mean()<6 and err.max()<20,res
  return res
 tests={'original':check(ori,ref),'rebuild':check(src,dst),'frames_decoded':cur}
 print('Header and scene tails',[(k,frames[k]) for k in (0,1772,1773,1910,1911,2030,2031,3707,3708,FRAMES-1)],flush=True)
 return tests
def audio(file):
 w=mixdown.samples(BASE/'Mix_48k.wav')
 cmd=[FF,'-nostdin','-hide_banner','-xerror','-v','error','-i',str(file),'-map','0:a:0','-vn','-sn','-dn','-f','f32le','-ar','48000','-ac','2','pipe:1']
 samples=np.frombuffer(sp.check_output(cmd),dtype='<f4').reshape(-1,2)
 assert len(w)<=len(samples)<len(w)+1024 and np.isfinite(samples).all(),(len(w),len(samples))
 a=samples[:len(w)];res={'pcm_samples':len(w),'aac_extra_padding':len(samples)-len(w),'peak':float(abs(a).max())}
 for key,i,j in [('body',0,PREFIX),('credits',PREFIX,2031),('comparison',2031,BREAK),('breakdown',BREAK,FRAMES)]:
  take=slice(i*2000,j*2000,8)
  r=np.corrcoef(w[take].ravel(),a[take].ravel())[0,1];assert r>.98,(key,r)
  res[key]=round(float(r),8)
 assert res['peak']<1
 print('Audio',res,flush=True)
 return res
if __name__=='__main__':
 if 'ref' in sys.argv or not (TEMP/'reference.npy').exists():original()
 if 'ref' not in sys.argv:
  p=assemble.STAGE if assemble.STAGE.exists() else FINAL
  state=movie(p);state['audio']=audio(p)
  (BASE/'logs/decoded.json').write_text(json.dumps(state,indent=2),encoding='utf8')
  if p!=FINAL:
   assert not FINAL.exists(),FINAL
   assert json.loads((BASE/'logs/container.json').read_text('utf8'))['sha256']==assemble.digest_file(p)
   p.rename(FINAL)
   print('Published',FINAL,FINAL.stat().st_size,flush=True)
