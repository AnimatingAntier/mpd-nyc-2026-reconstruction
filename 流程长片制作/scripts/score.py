"""Sample-accurate offline print. There is no media player or sound device here."""
from project_long import *
from breakdown import MARKS,WIDTHS
from scipy.signal import butter,sosfilt,fftconvolve
import mixdown
from math import pi
R=48000;F=R//FPS
def tm(seconds):return np.arange(round(seconds*R))/R
def bell(t,d=.15,a=.002):
 return -np.expm1(-t/a)*np.exp(-t/d)
def ramp(x):
 x=np.clip(x,0.,1.);return x*x*(3-2*x)
def sine(freq,t,phi=0):
 return np.sin(2*pi*(t*freq+phi))
def osc(freq):return np.sin(2*pi*np.cumsum(freq)/R)
def db(v):return round(float(20*np.log10(max(v,1e-12))),3)
def stats(a):return {'rms_db':db(np.mean(a*a)**.5),'peak_db':db(np.max(abs(a)))}
def process_music(j,n):
 rng=np.random.default_rng(200620+j)
 note=[36.708,43.654,32.703,36.708][j]
 size=(MOTION+14)*F
 score=np.zeros((size,2))
 def band(t,lo,hi):
  a=sosfilt(butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),rng.normal(size=len(t)))
  return a/np.std(a)
 def place(k,x,gain=1.,pan=0.):
  i=int(k*F);length=min(len(x),len(score)-i)
  if length<=0:return
  if np.ndim(pan):pan=pan[:length]
  score[i:i+length,0]+=x[:length]*np.sqrt(1.-pan)*gain
  score[i:i+length,1]+=x[:length]*np.sqrt(1.+pan)*gain
 t=np.arange(size)/R
 for side in [-1,1]:
  u=ramp(t/.52)*ramp((9.45-t)/1.)*(.75+.17*np.cos(2*pi*t*.75)+.10*np.cos(2*pi*t/4+side))
  color=band(t,75,400)+.41*band(t,450,1250)+.16*band(t,2700,6800)
  tone=sum(sine(note*f*(1.+side*.0018),t,side*.03)*g for f,g in [(1,.88),(2,.96),(3,.64),(4.00,.38),(5.993,.14),(8.988,.094)])
  place(0,(.21*tone+.052*color)*u,.42,.59*side)
 # The eight-frame interval follows the actual object collection exposures.
 for i in range(14):
  k=16*i;t=tm(.78)
  snd=osc(note*1.19+61*np.exp(-t*37)+260*np.exp(-t*193))*bell(t,.169,.0036)
  snd+=.27*band(t,114,684)*bell(t,.048)+.075*band(t,760,7100)*bell(t,.013)
  place(k,snd,[.48,.27,.34,.244][i%4]*(1. if i<5 else .61))
 for i in range(9):
  k=i*8;t=tm(1.5)
  f=note*[4,8,6,4,6,12,8,12,16][i]*[1.,1.5,2.,.75][j]
  basic=band(t,944,5800)*bell(t,.022,.00055)+.31*band(t,80,1160)*bell(t,.053)
  for ratio,w,d in [(1,.82,.24),(2.013,.45,.172),(2.79,.25,.19),(5.801,.142,.069)]:
   basic+=sine(f*ratio,t,rng.uniform())*w*bell(t,d*[1,.65,.75,1.7][j],.00072)
  gain=[.22,.16,.19,.13][i%4];pan=.37*math.sin(i*1.83+j)
  place(k,basic,gain,pan)
  if j in (1,2):
   for step in [1.27,2.98,5.4]:
    place(k+step,band(t,2520,9350)*bell(t,.009,.00034),gain*.31,-pan)
 # Direction follows the wipe. Delayed latch on the receiving side.
 for i,(k,l) in enumerate(zip(MARKS[1:],WIDTHS[1:])):
  t=tm(l/FPS);p=t*FPS/l;v=ramp(p);direction=1 if i%2==0 else -1
  air=band(t,398,3120)*.31+band(t,73,475)*.66+.12*band(t,2830,7470)
  glide=osc((2.8+6.8*(v if direction>0 else 1.-v))*note)
  u=(.64*air+.54*glide)*np.sin(pi*p)**1.42
  place(k,u,.209,direction*(v-.5)*1.4)
  t=tm(.87)
  latch=(band(t,350,6200)*bell(t,.013,.00036)+sine(note*5.99,t)*bell(t,.236)+.32*sine(note*11.99,t)*bell(t,.147))
  place(k+l-1,latch,.178,.33*direction)
 # Short plate reflections fill the gaps between mechanical movements.
 for side in [0,1]:
  t=tm(.82)
  ir=band(t,164,4220)*bell(t,.12,.036)
  ir*=.18/np.sqrt(np.sum(ir*ir))
  score[:,side]+=fftconvolve(score[:,1-side],ir)[:size]
 s=sosfilt(butter(2,29,fs=R,btype='highpass',output='sos'),score,axis=0)
 v=np.tanh(1.22*s);v*=.83/np.max(abs(v))
 t=np.arange(size)/R
 return v*ramp(t/.01)[:,None]*ramp((size/R-t)/.5)[:,None]
def main():
 src=mixdown.samples(CG/'audio/02_Mix.wav');assert len(src)==2031*F
 comp=src[OFFSET*F:PREFIX*F].copy()
 mix=np.zeros((FRAMES*F,2))
 mix[:len(src)]=src
 # Reverse pickup from the prologue eases the transition into the single comparison mix.
 pickup=round(.238*R)
 mix[len(src)-pickup:len(src)]+=.83*src[OFFSET*F-pickup:OFFSET*F]*ramp(np.arange(pickup)/(.040*R))[:,None]
 mix[len(src):BREAK*F]=comp
 tail=src[PREFIX*F:(PREFIX+31)*F].copy()
 tail*=ramp(1.-np.arange(len(tail))/len(tail))[:,None]
 mix[BREAK*F:BREAK*F+len(tail)]=tail
 k=BREAK
 stats0={'body':stats(src),'pair':stats(comp)}
 for j,n in enumerate(HERO):
  a=process_music(j,n);stats0[n+'-score']=stats(a)
  if j==0:a[:30*F]*=ramp(np.arange(30*F)/(30*F))[:,None]
  mix[k*F:k*F+len(a)]+=a
  start=(k+MOTION)*F;end=(k+DUR[n])*F
  first=(SPANS[n][0]+OFFSET)*F
  transition=4*F
  sound=src[first-transition:first+end-start].copy()
  sound[:transition]*=ramp(np.arange(transition)/transition)[:,None]
  sound*=.79 if n!='45' else .88
  out=round(R*(.165 if n!='45' else 1.17))
  sound[-out:]*=ramp(np.arange(out,0,-1)/out)[:,None]
  mix[start-transition:end]+=sound
  stats0[n+'-scene']=stats(sound)
  k+=DUR[n]
 assert k==FRAMES
 # Soft headroom only for overlapped cues.
 w=mix[BREAK*F:];hot=np.abs(w)>.73
 w[hot]=np.sign(w[hot])*(.73+.117*np.tanh((np.abs(w[hot])-.73)/.117))
 assert np.max(abs(mix))<.87 and np.isfinite(mix).all()
 stats0['all']=stats(mix);stats0['samples']=len(mix)
 mixdown.pcm24(BASE/'Mix_48k.wav',mix)
 (BASE/'logs/sound.json').write_text(json.dumps(stats0,indent=2),encoding='utf8')
 print(stats0,flush=True)
if __name__=='__main__':main()
